use pyo3::{
    exceptions::{PyIndexError, PyValueError},
    prelude::*,
    types::{PyAny, PyList, PyModule, PyString, PyTuple},
};
use std::collections::HashSet;

#[derive(Debug, PartialEq, Eq)]
enum VisibleChannelNames {
    Root,
    Fields(Vec<String>),
}

fn project_visible_channel_names(
    fields: Vec<String>,
    managed_fields: &HashSet<String>,
    root: &str,
) -> VisibleChannelNames {
    if fields.len() == 1 && fields[0] == root {
        return VisibleChannelNames::Root;
    }

    VisibleChannelNames::Fields(
        fields
            .into_iter()
            .filter(|field| !managed_fields.contains(field))
            .collect(),
    )
}

struct FieldTable<T> {
    fields: Vec<T>,
    changed: Vec<bool>,
}

impl<T> FieldTable<T> {
    fn new(fields: Vec<T>) -> Self {
        Self {
            changed: vec![false; fields.len()],
            fields,
        }
    }

    fn mark_changed(&mut self, index: usize) -> bool {
        let Some(changed) = self.changed.get_mut(index) else {
            return false;
        };
        let was_unchanged = !*changed;
        *changed = true;
        was_unchanged
    }

    fn changed_indices(&self) -> impl Iterator<Item = usize> + '_ {
        self.changed
            .iter()
            .enumerate()
            .filter_map(|(index, changed)| changed.then_some(index))
    }
}

#[pyfunction]
fn state_field_table<'py>(
    fields: Bound<'py, PyAny>,
    changed_indices: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let py = fields.py();
    let fields = fields
        .try_iter()?
        .map(|field| field.map(Bound::unbind))
        .collect::<PyResult<Vec<_>>>()?;
    let mut table = FieldTable::new(fields);

    for changed_index in changed_indices.try_iter()? {
        let index = changed_index?.extract::<usize>()?;
        if !table.mark_changed(index) && index >= table.fields.len() {
            return Err(PyIndexError::new_err(format!(
                "field index {index} is out of range for {} fields",
                table.fields.len()
            )));
        }
    }

    let ordered = PyTuple::new(py, table.fields.iter().map(|field| field.bind(py)))?;
    let changed_fields = table
        .changed_indices()
        .map(|index| table.fields[index].bind(py))
        .collect::<Vec<_>>();
    let changed = PyTuple::new(py, changed_fields)?;
    Ok(PyTuple::new(py, [ordered.into_any(), changed.into_any()])?
        .into_any()
        .unbind())
}

#[pyfunction]
fn state_unwrap_required_annotation<'py>(
    annotation: Bound<'py, PyAny>,
    required: Bound<'py, PyAny>,
    not_required: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    if annotation.hasattr("__origin__")? {
        let origin = annotation.getattr("__origin__")?;
        if origin.is(&required) || origin.is(&not_required) {
            return Ok(annotation.getattr("__args__")?.get_item(0)?.unbind());
        }
    }

    Ok(annotation.unbind())
}

fn select_managed_value<'py>(
    annotation: Bound<'py, PyAny>,
    get_origin: &Bound<'py, PyAny>,
    get_args: &Bound<'py, PyAny>,
    is_managed_value: &Bound<'py, PyAny>,
) -> PyResult<Option<Bound<'py, PyAny>>> {
    if annotation.hasattr("__metadata__")? {
        let metadata = annotation.getattr("__metadata__")?;
        let metadata_len = metadata.len()?;
        if metadata_len > 0 {
            let raw_decoration = metadata.get_item(metadata_len - 1)?;
            let origin = get_origin.call1((&raw_decoration,))?;
            let decoration = if origin.is_truthy()? {
                origin
            } else {
                raw_decoration
            };
            if is_managed_value.call1((&decoration,))?.is_truthy()? {
                return Ok(Some(decoration));
            }
        }
    }

    let origin = get_origin.call1((&annotation,))?;
    if !origin.is_none() {
        let args = get_args.call1((&annotation,))?;
        if args.len()? > 0 {
            let inner_type = args.get_item(0)?;
            if inner_type.is_truthy()? {
                return select_managed_value(inner_type, get_origin, get_args, is_managed_value);
            }
        }
    }

    Ok(None)
}

/// Finds a managed-value class in an annotated or Required-wrapped field type.
#[pyfunction]
fn state_select_managed_value<'py>(
    annotation: Bound<'py, PyAny>,
    get_origin: Bound<'py, PyAny>,
    get_args: Bound<'py, PyAny>,
    is_managed_value: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let py = annotation.py();
    match select_managed_value(annotation, &get_origin, &get_args, &is_managed_value)? {
        Some(manager) => Ok(manager.unbind()),
        None => Ok(py.None()),
    }
}

#[pyfunction]
fn state_select_binop_reducer<'py>(annotation: Bound<'py, PyAny>) -> PyResult<Py<PyAny>> {
    let py = annotation.py();
    if !annotation.hasattr("__metadata__")? {
        return Ok(py.None());
    }

    let metadata = annotation.getattr("__metadata__")?;
    let metadata_len = metadata.len()?;
    if metadata_len == 0 {
        return Ok(py.None());
    }

    let reducer = metadata.get_item(metadata_len - 1)?;
    if !reducer.is_callable() {
        return Ok(py.None());
    }

    let inspect = PyModule::import(py, "inspect")?;
    let signature = inspect.getattr("signature")?.call1((&reducer,))?;
    let parameters = signature.getattr("parameters")?.call_method0("values")?;
    let parameter_type = inspect.getattr("Parameter")?;
    let positional_only = parameter_type.getattr("POSITIONAL_ONLY")?;
    let positional_or_keyword = parameter_type.getattr("POSITIONAL_OR_KEYWORD")?;
    let mut positional_count = 0;
    for parameter in parameters.try_iter()? {
        let parameter = parameter?;
        let kind = parameter.getattr("kind")?;
        if kind.is(&positional_only) || kind.is(&positional_or_keyword) {
            positional_count += 1;
        }
    }

    if positional_count != 2 {
        let signature = signature.str()?.extract::<String>()?;
        return Err(PyValueError::new_err(format!(
            "Invalid reducer signature. Expected (a, b) -> c. Got {signature}"
        )));
    }

    Ok(reducer.unbind())
}

#[pyfunction]
fn state_dataclass_field_default<'py>(
    name: &str,
    schema: Bound<'py, PyAny>,
) -> PyResult<(bool, Py<PyAny>)> {
    let py = schema.py();
    let dataclasses = PyModule::import(py, "dataclasses")?;
    let fields = dataclasses.getattr("fields")?.call1((&schema,))?;
    let missing = dataclasses.getattr("MISSING")?;
    let ellipsis = PyModule::import(py, "builtins")?.getattr("Ellipsis")?;

    for field in fields.try_iter()? {
        let field = field?;
        if field.getattr("name")?.extract::<String>()? != name {
            continue;
        }

        let default = field.getattr("default")?;
        if !default.is(&missing) && !default.is(&ellipsis) {
            return Ok((true, default.unbind()));
        }

        let default_factory = field.getattr("default_factory")?;
        if !default_factory.is(&missing) {
            return Ok((true, default_factory.call0()?.unbind()));
        }

        return Ok((false, py.None()));
    }

    Ok((false, py.None()))
}

#[pyfunction]
fn state_pydantic_json_schema(schema: Bound<'_, PyAny>) -> PyResult<Py<PyAny>> {
    Ok(schema.call_method0("model_json_schema")?.unbind())
}

#[pyfunction]
fn state_schema_is_valid(schema: Bound<'_, PyAny>) -> PyResult<bool> {
    let py = schema.py();
    let builtins = PyModule::import(py, "builtins")?;
    if schema.is_instance(&builtins.getattr("type")?)? {
        return Ok(true);
    }

    let typing = PyModule::import(py, "typing")?;
    let args = typing.getattr("get_args")?.call1((schema,))?;
    Ok(args.len()? != 0)
}

/// Rejects graph edges and branches that originate at an undeclared node.
#[pyfunction]
fn state_validate_sources(
    nodes: Bound<'_, PyAny>,
    sources: Bound<'_, PyAny>,
    start: Bound<'_, PyAny>,
) -> PyResult<()> {
    for source in sources.try_iter()? {
        let source = source?;
        if !nodes.contains(&source)? && !source.eq(&start)? {
            let source = source.str()?.extract::<String>()?;
            return Err(PyValueError::new_err(format!(
                "Found edge starting at unknown node '{source}'"
            )));
        }
    }

    Ok(())
}

/// Requires the graph to have an edge or branch originating at START.
#[pyfunction]
fn state_validate_entrypoint(sources: Bound<'_, PyAny>, start: Bound<'_, PyAny>) -> PyResult<()> {
    if !sources.contains(&start)? {
        return Err(PyValueError::new_err(
            "Graph must have an entrypoint: add at least one edge from START to another node",
        ));
    }

    Ok(())
}

/// Rejects conditional branch destinations that are not declared graph nodes.
#[pyfunction]
fn state_validate_branch_targets(
    nodes: Bound<'_, PyAny>,
    source: Bound<'_, PyAny>,
    condition: Bound<'_, PyAny>,
    branch_ends: Bound<'_, PyAny>,
    end: Bound<'_, PyAny>,
) -> PyResult<()> {
    let source_name = source.str()?.extract::<String>()?;
    let condition_name = condition.str()?.extract::<String>()?;
    let ends = branch_ends.call_method0("values")?;
    for target in ends.try_iter()? {
        let target = target?;
        if !nodes.contains(&target)? && !target.eq(&end)? {
            let target_name = target.str()?.extract::<String>()?;
            return Err(PyValueError::new_err(format!(
                "At '{source_name}' node, '{condition_name}' branch found unknown target '{target_name}'"
            )));
        }
    }

    Ok(())
}

/// Rejects static and declared Command destinations outside the graph.
#[pyfunction]
fn state_validate_edge_targets(
    nodes: Bound<'_, PyAny>,
    targets: Bound<'_, PyAny>,
    end: Bound<'_, PyAny>,
) -> PyResult<()> {
    for target in targets.try_iter()? {
        let target = target?;
        if !nodes.contains(&target)? && !target.eq(&end)? {
            let target = target.str()?.extract::<String>()?;
            return Err(PyValueError::new_err(format!(
                "Found edge ending at unknown node `{target}`"
            )));
        }
    }

    Ok(())
}

/// Rejects graph node names that conflict with topology sentinels or separators.
#[pyfunction]
fn state_validate_node_name(
    node: &str,
    start: &str,
    end: &str,
    namespace_separator: &str,
    namespace_end: &str,
) -> PyResult<()> {
    if node == start || node == end {
        return Err(PyValueError::new_err(format!("Node `{node}` is reserved.")));
    }

    for character in [namespace_separator, namespace_end] {
        if node.contains(character) {
            return Err(PyValueError::new_err(format!(
                "'{character}' is a reserved character and is not allowed in the node names."
            )));
        }
    }

    Ok(())
}

/// Selects ordered public channel names for graph output and stream projection.
#[pyfunction]
fn state_visible_channel_names<'py>(
    fields: Bound<'py, PyAny>,
    managed_fields: Bound<'py, PyAny>,
    root: &str,
) -> PyResult<Py<PyAny>> {
    let py = fields.py();
    let fields = fields
        .try_iter()?
        .map(|field| field?.extract::<String>())
        .collect::<PyResult<Vec<_>>>()?;
    let managed_fields = managed_fields
        .try_iter()?
        .map(|field| field?.extract::<String>())
        .collect::<PyResult<HashSet<_>>>()?;

    match project_visible_channel_names(fields, &managed_fields, root) {
        VisibleChannelNames::Root => Ok(PyString::new(py, root).into_any().unbind()),
        VisibleChannelNames::Fields(fields) => Ok(PyList::new(py, fields)?.into_any().unbind()),
    }
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(state_field_table, module)?)?;
    module.add_function(wrap_pyfunction!(state_unwrap_required_annotation, module)?)?;
    module.add_function(wrap_pyfunction!(state_select_managed_value, module)?)?;
    module.add_function(wrap_pyfunction!(state_select_binop_reducer, module)?)?;
    module.add_function(wrap_pyfunction!(state_dataclass_field_default, module)?)?;
    module.add_function(wrap_pyfunction!(state_pydantic_json_schema, module)?)?;
    module.add_function(wrap_pyfunction!(state_schema_is_valid, module)?)?;
    module.add_function(wrap_pyfunction!(state_validate_sources, module)?)?;
    module.add_function(wrap_pyfunction!(state_validate_entrypoint, module)?)?;
    module.add_function(wrap_pyfunction!(state_validate_branch_targets, module)?)?;
    module.add_function(wrap_pyfunction!(state_validate_edge_targets, module)?)?;
    module.add_function(wrap_pyfunction!(state_validate_node_name, module)?)?;
    module.add_function(wrap_pyfunction!(state_visible_channel_names, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::{FieldTable, VisibleChannelNames, project_visible_channel_names};
    use std::collections::HashSet;

    #[test]
    fn field_changes_are_not_limited_to_one_machine_word() {
        let fields = (0..1200)
            .map(|index| format!("field_{index}"))
            .collect::<Vec<_>>();
        let mut table = FieldTable::new(fields);

        assert_eq!(table.fields[0], "field_0");
        assert_eq!(table.fields[63], "field_63");
        assert_eq!(table.fields[64], "field_64");
        assert_eq!(table.fields[1199], "field_1199");

        assert!(table.mark_changed(64));
        assert!(!table.mark_changed(64));
        assert!(!table.mark_changed(1200));
        assert_eq!(table.changed_indices().collect::<Vec<_>>(), vec![64]);
    }

    #[test]
    fn visible_channel_projection_preserves_order_and_excludes_managed_fields() {
        let fields = vec![
            "public_a".to_owned(),
            "private".to_owned(),
            "public_b".to_owned(),
        ];
        let managed_fields = HashSet::from(["private".to_owned()]);

        assert_eq!(
            project_visible_channel_names(fields, &managed_fields, "__root__"),
            VisibleChannelNames::Fields(vec!["public_a".to_owned(), "public_b".to_owned()])
        );
    }

    #[test]
    fn visible_single_root_channel_keeps_scalar_projection() {
        let fields = vec!["__root__".to_owned()];
        let managed_fields = HashSet::new();

        assert_eq!(
            project_visible_channel_names(fields, &managed_fields, "__root__"),
            VisibleChannelNames::Root
        );
    }
}
