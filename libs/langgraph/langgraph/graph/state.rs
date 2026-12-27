use pyo3::{
    exceptions::PyIndexError,
    prelude::*,
    types::{PyAny, PyModule, PyTuple},
};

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

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(state_field_table, module)?)?;
    module.add_function(wrap_pyfunction!(state_unwrap_required_annotation, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::FieldTable;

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
}
