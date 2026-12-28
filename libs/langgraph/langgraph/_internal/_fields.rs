use std::sync::OnceLock;

use pyo3::{
    exceptions::{PyAttributeError, PyKeyError, PyTypeError},
    prelude::*,
    types::{PyDict, PyList, PyModule, PyTuple},
};

static ANNOTATED_KEYS_CACHE: OnceLock<Py<PyAny>> = OnceLock::new();

fn is_optional_type(py: Python<'_>, type_: &Bound<'_, PyAny>) -> PyResult<bool> {
    if type_.is_none() {
        return Ok(true);
    }

    let types = PyModule::import(py, "types")?;
    let none = py.None();
    let none_type = none.bind(py).get_type();
    if type_.is_instance(&types.getattr("UnionType")?)? {
        for arg in type_.getattr("__args__")?.try_iter()? {
            let arg = arg?;
            if arg.is_none() || arg.is(&none_type) || is_optional_type(py, &arg)? {
                return Ok(true);
            }
        }
        return Ok(false);
    }

    if type_.hasattr("__origin__")? && type_.hasattr("__args__")? {
        let typing = PyModule::import(py, "typing")?;
        let origin = typing.getattr("get_origin")?.call1((type_,))?;
        if origin.is(&typing.getattr("Optional")?) {
            return Ok(true);
        }
        if origin.is(&typing.getattr("Union")?) {
            for arg in type_.getattr("__args__")?.try_iter()? {
                let arg = arg?;
                if arg.is_none() || arg.is(&none_type) || is_optional_type(py, &arg)? {
                    return Ok(true);
                }
            }
            return Ok(false);
        }
        if origin.is(&typing.getattr("Annotated")?) {
            return is_optional_type(py, &type_.getattr("__args__")?.get_item(0)?);
        }
        return Ok(origin.is_none());
    }

    if type_.hasattr("__bound__")? {
        let bound = type_.getattr("__bound__")?;
        if !bound.is_none() {
            return is_optional_type(py, &bound);
        }
    }

    Ok(type_.is_none())
}

fn required_type(py: Python<'_>, type_: &Bound<'_, PyAny>) -> PyResult<Option<bool>> {
    let typing = PyModule::import(py, "typing")?;
    let origin = typing.getattr("get_origin")?.call1((type_,))?;
    if origin.is(&typing.getattr("Required")?) {
        return Ok(Some(true));
    }
    if origin.is(&typing.getattr("NotRequired")?) {
        return Ok(Some(false));
    }
    let origin_has_args = !origin.is_none()
        && origin.hasattr("__args__")?
        && origin.getattr("__args__")?.is_truthy()?;
    if origin.is(&typing.getattr("Annotated")?) || origin_has_args {
        return required_type(py, &type_.getattr("__args__")?.get_item(0)?);
    }
    Ok(None)
}

fn readonly_type(py: Python<'_>, type_: &Bound<'_, PyAny>) -> PyResult<bool> {
    let typing = PyModule::import(py, "typing")?;
    let origin = typing.getattr("get_origin")?.call1((type_,))?;
    if origin.is(&typing.getattr("Annotated")?) {
        return readonly_type(py, &type_.getattr("__args__")?.get_item(0)?);
    }
    let typing_extensions = PyModule::import(py, "typing_extensions")?;
    Ok(origin.is(&typing_extensions.getattr("ReadOnly")?))
}

fn is_suppressed_field_error(py: Python<'_>, error: &PyErr) -> bool {
    error.is_instance_of::<PyAttributeError>(py)
        || error.is_instance_of::<PyKeyError>(py)
        || error.is_instance_of::<PyTypeError>(py)
}

#[pyfunction(name = "_is_optional_type")]
fn cache_is_optional_type(py: Python<'_>, type_: Bound<'_, PyAny>) -> PyResult<bool> {
    is_optional_type(py, &type_)
}

#[pyfunction(name = "_is_required_type")]
fn cache_is_required_type(py: Python<'_>, type_: Bound<'_, PyAny>) -> PyResult<Py<PyAny>> {
    match required_type(py, &type_)? {
        Some(value) => Ok(value.into_pyobject(py)?.to_owned().into_any().unbind()),
        None => Ok(py.None()),
    }
}

#[pyfunction(name = "_is_readonly_type")]
fn cache_is_readonly_type(py: Python<'_>, type_: Bound<'_, PyAny>) -> PyResult<bool> {
    readonly_type(py, &type_)
}

#[pyfunction]
fn get_field_default<'py>(
    py: Python<'py>,
    name: String,
    type_: Bound<'py, PyAny>,
    schema: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let empty = PyModule::import(py, "builtins")?.getattr("Ellipsis")?;
    let default_keys = PyModule::import(py, "builtins")?
        .getattr("frozenset")?
        .call0()?;
    let optional_keys = match schema.getattr("__optional_keys__") {
        Ok(keys) => keys,
        Err(error) if error.is_instance_of::<PyAttributeError>(py) => default_keys,
        Err(error) => return Err(error),
    };
    let required = required_type(py, &type_)?;
    if optional_keys
        .call_method1("__contains__", (&name,))?
        .is_truthy()?
    {
        return if required == Some(true) {
            Ok(empty.unbind())
        } else {
            Ok(py.None())
        };
    }
    if let Some(is_required) = required {
        return if is_required {
            Ok(empty.unbind())
        } else {
            Ok(py.None())
        };
    }

    let dataclasses = PyModule::import(py, "dataclasses")?;
    if dataclasses
        .getattr("is_dataclass")?
        .call1((schema.clone(),))?
        .is_truthy()?
    {
        let missing = dataclasses.getattr("MISSING")?;
        for field in dataclasses
            .getattr("fields")?
            .call1((schema,))?
            .try_iter()?
        {
            let field = field?;
            if field.getattr("name")?.extract::<String>()? != name {
                continue;
            }
            let default = field.getattr("default")?;
            if !default.is(&missing) && !default.is(&empty) {
                return Ok(default.unbind());
            }
            let factory = field.getattr("default_factory")?;
            if !factory.is(&missing) {
                return Ok(factory.call0()?.unbind());
            }
        }
    }

    if is_optional_type(py, &type_)? {
        Ok(py.None())
    } else {
        Ok(empty.unbind())
    }
}

#[pyfunction]
fn get_enhanced_type_hints<'py>(py: Python<'py>, r#type: Bound<'py, PyAny>) -> PyResult<Py<PyAny>> {
    let typing = PyModule::import(py, "typing")?;
    let hints = typing.getattr("get_type_hints")?.call1((r#type.clone(),))?;
    let rows = PyList::empty(py);
    for item in hints.call_method0("items")?.try_iter()? {
        let pair = item?.cast_into::<PyTuple>()?;
        let name = pair.get_item(0)?.extract::<String>()?;
        let annotation = pair.get_item(1)?;
        let mut default = py.None().into_bound(py);
        let mut description = py.None().into_bound(py);

        let pydantic_result = (|| -> PyResult<()> {
            if r#type.hasattr("model_fields")? {
                let model_fields = r#type.getattr("model_fields")?;
                if model_fields
                    .call_method1("__contains__", (&name,))?
                    .is_truthy()?
                {
                    let field = model_fields.get_item(&name)?;
                    if field.hasattr("description")? {
                        let value = field.getattr("description")?;
                        if !value.is_none() {
                            description = value;
                        }
                    }
                    if field.hasattr("default")? {
                        let value = field.getattr("default")?;
                        if !value.is_none()
                            && value.get_type().getattr("__name__")?.extract::<String>()?
                                != "PydanticUndefinedType"
                        {
                            default = value;
                        }
                    }
                }
            }
            Ok(())
        })();
        if let Err(error) = pydantic_result
            && !is_suppressed_field_error(py, &error)
        {
            return Err(error);
        }

        let class_attribute_result = (|| -> PyResult<()> {
            if r#type.hasattr("__dict__")? {
                let type_dict = r#type.getattr("__dict__")?;
                if type_dict
                    .call_method1("__contains__", (&name,))?
                    .is_truthy()?
                {
                    default = type_dict.get_item(&name)?;
                }
            }
            Ok(())
        })();
        if let Err(error) = class_attribute_result
            && !is_suppressed_field_error(py, &error)
        {
            return Err(error);
        }

        rows.append(PyTuple::new(
            py,
            [
                name.into_pyobject(py)?.into_any(),
                annotation,
                default,
                description,
            ],
        )?)?;
    }
    Ok(PyModule::import(py, "builtins")?
        .getattr("iter")?
        .call1((rows,))?
        .unbind())
}

#[pyfunction]
fn get_update_as_tuples<'py>(
    py: Python<'py>,
    input: Bound<'py, PyAny>,
    keys: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let pydantic = PyModule::import(py, "pydantic")?;
    let is_model = input.is_instance(&pydantic.getattr("BaseModel")?)?;
    let missing = super::typing::missing(py)?.into_bound(py);
    let keep = if is_model {
        input.getattr("model_fields_set")?
    } else {
        py.None().into_bound(py)
    };
    let defaults = PyDict::new(py);
    if is_model {
        let model_fields = input.get_type().getattr("model_fields")?;
        for item in model_fields.call_method0("items")?.try_iter()? {
            let pair = item?.cast_into::<PyTuple>()?;
            defaults.set_item(pair.get_item(0)?, pair.get_item(1)?.getattr("default")?)?;
        }
    }

    let builtins = PyModule::import(py, "builtins")?;
    let result = PyList::empty(py);
    for item in keys.try_iter()? {
        let key = item?;
        let value = builtins
            .getattr("getattr")?
            .call1((input.clone(), &key, &missing))?;
        if value.is(&missing) {
            continue;
        }
        let default = defaults.get_item(&key)?.unwrap_or_else(|| missing.clone());
        let explicitly_set =
            !keep.is_none() && keep.call_method1("__contains__", (&key,))?.is_truthy()?;
        if !value.is_none() || !default.is_none() || explicitly_set {
            result.append(PyTuple::new(py, [key, value])?)?;
        }
    }
    Ok(result.into_any().unbind())
}

#[pyfunction]
fn get_cached_annotated_keys<'py>(py: Python<'py>, obj: Bound<'py, PyAny>) -> PyResult<Py<PyAny>> {
    let cache = ANNOTATED_KEYS_CACHE
        .get()
        .expect("annotated-key cache initialized by module registration")
        .bind(py);
    if cache
        .call_method1("__contains__", (obj.clone(),))?
        .is_truthy()?
    {
        return Ok(cache.call_method1("__getitem__", (obj,))?.unbind());
    }

    let builtins = PyModule::import(py, "builtins")?;
    let type_type = builtins.getattr("type")?;
    if !obj.is_instance(&type_type)? {
        let actual_type = type_type.call1((obj,))?;
        return Err(PyTypeError::new_err(format!(
            "Expected a type, got {}. ",
            actual_type.str()?.to_string_lossy()
        )));
    }

    let reversed_mro = builtins
        .getattr("reversed")?
        .call1((obj.getattr("__mro__")?,))?;
    let get_attribute = builtins.getattr("getattr")?;
    let annotations = PyList::empty(py);
    let descriptor_type = PyModule::import(py, "types")?.getattr("GetSetDescriptorType")?;
    for item in reversed_mro.try_iter()? {
        let base = item?;
        let namespace = base.getattr("__dict__")?;
        let mut ann = namespace.call_method1("get", ("__annotations__",))?;
        if ann.is_none() {
            ann = get_attribute.call1((base, "__annotations__", py.None()))?;
        }
        if ann.is_none() || ann.is_instance(&descriptor_type)? {
            continue;
        }
        for key in ann.call_method0("keys")?.try_iter()? {
            annotations.append(key?)?;
        }
    }

    let result = PyTuple::new(py, annotations)?;
    cache.call_method1("__setitem__", (obj, &result))?;
    Ok(result.into_any().unbind())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = module.py();
    let fields = PyModule::new(py, "langgraph._internal._fields")?;
    let typing = PyModule::import(py, "typing")?;
    let typing_extensions = PyModule::import(py, "typing_extensions")?;
    fields.add("dataclasses", PyModule::import(py, "dataclasses")?)?;
    fields.add("types", PyModule::import(py, "types")?)?;
    fields.add("weakref", PyModule::import(py, "weakref")?)?;
    fields.add("Generator", typing.getattr("Generator")?)?;
    fields.add(
        "Sequence",
        PyModule::import(py, "collections.abc")?.getattr("Sequence")?,
    )?;
    for name in [
        "Annotated",
        "Any",
        "NotRequired",
        "Optional",
        "Required",
        "Union",
    ] {
        fields.add(name, typing.getattr(name)?)?;
    }
    fields.add("ReadOnly", typing_extensions.getattr("ReadOnly")?)?;
    fields.add("get_origin", typing.getattr("get_origin")?)?;
    fields.add("get_type_hints", typing.getattr("get_type_hints")?)?;
    fields.add(
        "BaseModel",
        PyModule::import(py, "pydantic")?.getattr("BaseModel")?,
    )?;
    fields.add(
        "_DEFAULT_KEYS",
        PyModule::import(py, "builtins")?
            .getattr("frozenset")?
            .call0()?,
    )?;
    fields.add("MISSING", super::typing::missing(py)?)?;
    if ANNOTATED_KEYS_CACHE.get().is_none() {
        let cache = PyModule::import(py, "weakref")?
            .getattr("WeakKeyDictionary")?
            .call0()?
            .unbind();
        let _ = ANNOTATED_KEYS_CACHE.set(cache);
    }
    fields.add(
        "ANNOTATED_KEYS_CACHE",
        ANNOTATED_KEYS_CACHE
            .get()
            .expect("annotated-key cache initialized")
            .clone_ref(py),
    )?;
    fields.add_function(wrap_pyfunction!(cache_is_optional_type, &fields)?)?;
    fields.add_function(wrap_pyfunction!(cache_is_required_type, &fields)?)?;
    fields.add_function(wrap_pyfunction!(cache_is_readonly_type, &fields)?)?;
    fields.add_function(wrap_pyfunction!(get_field_default, &fields)?)?;
    fields.add_function(wrap_pyfunction!(get_enhanced_type_hints, &fields)?)?;
    fields.add_function(wrap_pyfunction!(get_update_as_tuples, &fields)?)?;
    fields.add_function(wrap_pyfunction!(get_cached_annotated_keys, &fields)?)?;
    module.add_submodule(&fields)
}

#[cfg(test)]
mod tests {
    use pyo3::{
        prelude::*,
        types::{PyDict, PyList, PyModule},
    };

    use super::register;

    #[test]
    fn field_type_markers_and_defaults_match_typing_and_dataclass_rules() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let fields = extension.getattr("_fields")?;
            let fixture = PyModule::from_code(
                py,
                c"import dataclasses\nfrom typing import Annotated, NotRequired, Required, TypedDict\nfrom typing_extensions import ReadOnly\nclass TotalOptional(TypedDict, total=False):\n    maybe: int | None\n    required: Required[str | None]\n    absent: NotRequired[int]\nclass Markers(TypedDict):\n    readonly: Annotated[ReadOnly[int], 'metadata']\n@dataclasses.dataclass\nclass Defaults:\n    required: int\n    factory: list[int] = dataclasses.field(default_factory=list)\n    maybe: int | None = None",
                c"_fields.py",
                c"field_tests",
            )?;
            let optional = fields.getattr("_is_optional_type")?;
            let annotations = fixture
                .getattr("TotalOptional")?
                .getattr("__annotations__")?;
            let maybe_type = annotations.get_item("maybe")?;
            let required_type = annotations.get_item("required")?;
            let absent_type = annotations.get_item("absent")?;
            let maybe_optional = optional.call1((&maybe_type,))?;
            assert!(
                maybe_optional.is_truthy()?,
                "optional check failed for {} ({}) with result {}",
                maybe_type.repr()?.to_string_lossy(),
                maybe_type.get_type().getattr("__name__")?.extract::<String>()?,
                maybe_optional.repr()?.to_string_lossy()
            );
            assert!(!optional.call1((&required_type,))?.is_truthy()?);

            let required = fields.getattr("_is_required_type")?;
            assert!(required.call1((&required_type,))?.is_truthy()?);
            assert!(!required.call1((&absent_type,))?.is_truthy()?);
            assert!(required.call1((&maybe_type,))?.is_none());

            let readonly = fields.getattr("_is_readonly_type")?;
            let annotated_readonly = fixture
                .getattr("Markers")?
                .getattr("__annotations__")?
                .get_item("readonly")?;
            assert!(readonly.call1((annotated_readonly,))?.is_truthy()?);

            let get_default = fields.getattr("get_field_default")?;
            let schema = fixture.getattr("TotalOptional")?;
            assert!(get_default
                .call1(("maybe", &maybe_type, &schema))?
                .is_none());
            assert!(get_default
                .call1(("required", &required_type, &schema))?
                .is(PyModule::import(py, "builtins")?.getattr("Ellipsis")?.as_any()));
            assert!(get_default
                .call1(("absent", &absent_type, &schema))?
                .is_none());

            let dataclass = fixture.getattr("Defaults")?;
            let dataclass_annotations = dataclass.getattr("__annotations__")?;
            let factory_type = dataclass_annotations.get_item("factory")?;
            let dataclass_optional_type = dataclass_annotations.get_item("maybe")?;
            let dataclass_required_type = dataclass_annotations.get_item("required")?;
            let factory = get_default.call1(("factory", &factory_type, &dataclass))?;
            assert!(factory.eq(PyModule::import(py, "builtins")?.getattr("list")?.call0()?)?);
            let maybe = get_default.call1(("maybe", &dataclass_optional_type, &dataclass))?;
            assert!(maybe.is_none());
            let required_default =
                get_default.call1(("required", &dataclass_required_type, &dataclass))?;
            assert!(required_default
                .is(PyModule::import(py, "builtins")?.getattr("Ellipsis")?.as_any()));
            Ok(())
        })
        .expect("field helpers should preserve typing markers and default resolution");
    }

    #[test]
    fn enhanced_hints_updates_and_annotated_key_cache_preserve_python_order() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let fields = extension.getattr("_fields")?;
            let fixture = PyModule::from_code(
                py,
                c"from dataclasses import dataclass, field\nfrom pydantic import BaseModel, Field\nclass Parent:\n    first: int\n@dataclass\nclass Child(Parent):\n    second: str = 'child'\nclass Model(BaseModel):\n    value: int = 1\n    nullable: int | None = None\n    described: str = Field(default='text', description='A description')\nmodel = Model()",
                c"_fields_hints.py",
                c"field_hints_tests",
            )?;

            let builtins = PyModule::import(py, "builtins")?;
            let enhanced = fields.getattr("get_enhanced_type_hints")?;
            let hints = builtins
                .getattr("list")?
                .call1((enhanced.call1((fixture.getattr("Child")?,))?,))?
                .cast_into::<pyo3::types::PyList>()?;
            assert_eq!(hints.len(), 2);
            assert_eq!(
                hints.get_item(0)?.get_item(0)?.extract::<String>()?,
                "first"
            );
            assert_eq!(
                hints.get_item(1)?.get_item(0)?.extract::<String>()?,
                "second"
            );
            assert_eq!(hints.get_item(1)?.get_item(2)?.extract::<String>()?, "child");
            let keyword = PyDict::new(py);
            keyword.set_item("type", fixture.getattr("Child")?)?;
            let keyword_result = builtins
                .getattr("list")?
                .call1((enhanced.call((), Some(&keyword))?,))?
                .cast_into::<PyList>()?;
            assert_eq!(keyword_result.len(), 2);

            let model_hints = builtins
                .getattr("list")?
                .call1((enhanced.call1((fixture.getattr("Model")?,))?,))?
                .cast_into::<PyList>()?;
            let described = model_hints
                .try_iter()?
                .find_map(|row| {
                    let row = row.ok()?;
                    (row.get_item(0).ok()?.extract::<String>().ok()? == "described")
                        .then_some(row)
                })
                .expect("Pydantic description row should exist");
            assert_eq!(described.get_item(2)?.extract::<String>()?, "text");
            assert_eq!(
                described.get_item(3)?.extract::<String>()?,
                "A description"
            );

            let model = fixture.getattr("model")?;
            let keys = PyList::new(py, ["value", "nullable", "missing"])?;
            let updates = fields
                .getattr("get_update_as_tuples")?
                .call1((&model, &keys))?
                .cast_into::<pyo3::types::PyList>()?;
            assert_eq!(updates.len(), 1);
            assert_eq!(updates.get_item(0)?.get_item(0)?.extract::<String>()?, "value");
            model.setattr("nullable", py.None())?;
            let updates = fields
                .getattr("get_update_as_tuples")?
                .call1((&model, &keys))?
                .cast_into::<pyo3::types::PyList>()?;
            assert_eq!(updates.len(), 2);
            assert!(updates.get_item(1)?.get_item(1)?.is_none());

            let annotated = fields.getattr("get_cached_annotated_keys")?;
            let child = fixture.getattr("Child")?;
            let first = annotated.call1((&child,))?;
            let second = annotated.call1((&child,))?;
            assert!(first.is(&second));
            assert_eq!(first.get_item(0)?.extract::<String>()?, "first");
            assert_eq!(first.get_item(1)?.extract::<String>()?, "second");
            assert!(fields
                .getattr("ANNOTATED_KEYS_CACHE")?
                .call_method1("__contains__", (&child,))?
                .is_truthy()?);
            Ok(())
        })
        .expect("field hint extraction and state updates should preserve source semantics");
    }
}
