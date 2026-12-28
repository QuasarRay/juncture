use pyo3::{prelude::*, types::PyDict, types::PyModule, types::PyTuple};

const EXPORTED_NAMES: [&str; 6] = [
    "StateT",
    "StateT_co",
    "StateT_contra",
    "InputT",
    "OutputT",
    "ContextT",
];

fn type_var<'py>(
    py: Python<'py>,
    constructor: &Bound<'py, PyAny>,
    name: &str,
    bound: Option<&Bound<'py, PyAny>>,
    covariant: bool,
    contravariant: bool,
    default: Option<&Bound<'py, PyAny>>,
) -> PyResult<Py<PyAny>> {
    let kwargs = PyDict::new(py);
    if let Some(bound) = bound {
        kwargs.set_item("bound", bound)?;
    }
    if covariant {
        kwargs.set_item("covariant", true)?;
    }
    if contravariant {
        kwargs.set_item("contravariant", true)?;
    }
    if let Some(default) = default {
        kwargs.set_item("default", default)?;
    }

    let value = constructor.call((name,), Some(&kwargs))?;
    value.setattr("__module__", "langgraph.typing")?;
    Ok(value.unbind())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = module.py();
    let state_like = PyModule::import(py, "langgraph._internal._typing")?.getattr("StateLike")?;
    register_with_state_like(module, state_like)
}

fn register_with_state_like(
    module: &Bound<'_, PyModule>,
    state_like: Bound<'_, PyAny>,
) -> PyResult<()> {
    let py = module.py();
    let typing_extensions = PyModule::import(py, "typing_extensions")?;
    let type_var_constructor = typing_extensions.getattr("TypeVar")?;
    let none_type = PyModule::import(py, "types")?.getattr("NoneType")?;
    let optional_state_like = state_like.call_method1("__or__", (&none_type,))?;

    let public = PyModule::new(py, "langgraph.typing")?;
    public.setattr("__package__", "langgraph")?;
    public.add("__all__", PyTuple::new(py, EXPORTED_NAMES)?)?;
    public.setattr("TypeVar", &type_var_constructor)?;
    public.setattr("StateLike", &state_like)?;

    let state_t = type_var(
        py,
        &type_var_constructor,
        "StateT",
        Some(&state_like),
        false,
        false,
        None,
    )?;
    let state_t_co = type_var(
        py,
        &type_var_constructor,
        "StateT_co",
        Some(&state_like),
        true,
        false,
        None,
    )?;
    let state_t_contra = type_var(
        py,
        &type_var_constructor,
        "StateT_contra",
        Some(&state_like),
        false,
        true,
        None,
    )?;
    let context_t = type_var(
        py,
        &type_var_constructor,
        "ContextT",
        Some(&optional_state_like),
        false,
        false,
        Some(&py.None().into_bound(py)),
    )?;
    let context_t_contra = type_var(
        py,
        &type_var_constructor,
        "ContextT_contra",
        Some(&optional_state_like),
        false,
        true,
        Some(&py.None().into_bound(py)),
    )?;
    let input_t = type_var(
        py,
        &type_var_constructor,
        "InputT",
        Some(&state_like),
        false,
        false,
        Some(state_t.bind(py)),
    )?;
    let output_t = type_var(
        py,
        &type_var_constructor,
        "OutputT",
        Some(&state_like),
        false,
        false,
        Some(state_t.bind(py)),
    )?;
    let node_input_t = type_var(
        py,
        &type_var_constructor,
        "NodeInputT",
        Some(&state_like),
        false,
        false,
        None,
    )?;
    let node_input_t_contra = type_var(
        py,
        &type_var_constructor,
        "NodeInputT_contra",
        Some(&state_like),
        false,
        true,
        None,
    )?;

    for (name, value) in [
        ("StateT", state_t),
        ("StateT_co", state_t_co),
        ("StateT_contra", state_t_contra),
        ("ContextT", context_t),
        ("ContextT_contra", context_t_contra),
        ("InputT", input_t),
        ("OutputT", output_t),
        ("NodeInputT", node_input_t),
        ("NodeInputT_contra", node_input_t_contra),
    ] {
        public.setattr(name, value)?;
    }

    module.add_submodule(&public)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule, types::PyTuple};

    use super::{EXPORTED_NAMES, register_with_state_like};

    fn make_state_like(py: Python<'_>) -> PyResult<Bound<'_, PyAny>> {
        PyModule::from_code(
            py,
            c"class StateLike: pass",
            c"_typing_test.py",
            c"_typing_test",
        )?
        .getattr("StateLike")
    }

    #[test]
    fn typing_module_preserves_typevar_exports_bounds_variance_and_defaults() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let state_like = make_state_like(py)?;
            let extension = PyModule::new(py, "_langgraph_native")?;
            register_with_state_like(&extension, state_like.clone())?;
            let typing = extension.getattr("typing")?;

            assert_eq!(
                typing.getattr("__name__")?.extract::<String>()?,
                "langgraph.typing"
            );
            assert_eq!(
                typing.getattr("__package__")?.extract::<String>()?,
                "langgraph"
            );
            assert!(typing.getattr("StateLike")?.is(&state_like));
            assert!(
                typing
                    .getattr("TypeVar")?
                    .is(PyModule::import(py, "typing_extensions")?.getattr("TypeVar")?)
            );

            let exports = typing.getattr("__all__")?.cast_into::<PyTuple>()?;
            let actual_exports = exports
                .iter()
                .map(|name| name.extract::<String>())
                .collect::<PyResult<Vec<_>>>()?;
            assert_eq!(actual_exports, EXPORTED_NAMES);

            for name in [
                "StateT",
                "StateT_co",
                "StateT_contra",
                "ContextT",
                "ContextT_contra",
                "InputT",
                "OutputT",
                "NodeInputT",
                "NodeInputT_contra",
            ] {
                let type_var = typing.getattr(name)?;
                assert_eq!(type_var.getattr("__name__")?.extract::<String>()?, name);
                assert_eq!(
                    type_var.getattr("__module__")?.extract::<String>()?,
                    "langgraph.typing"
                );
            }

            for name in [
                "StateT",
                "StateT_co",
                "StateT_contra",
                "InputT",
                "OutputT",
                "NodeInputT",
                "NodeInputT_contra",
            ] {
                assert!(typing.getattr(name)?.getattr("__bound__")?.is(&state_like));
            }

            assert!(
                !typing
                    .getattr("StateT")?
                    .getattr("__covariant__")?
                    .extract::<bool>()?
            );
            assert!(
                typing
                    .getattr("StateT_co")?
                    .getattr("__covariant__")?
                    .extract::<bool>()?
            );
            assert!(
                typing
                    .getattr("StateT_contra")?
                    .getattr("__contravariant__")?
                    .extract::<bool>()?
            );
            assert!(
                typing
                    .getattr("ContextT_contra")?
                    .getattr("__contravariant__")?
                    .extract::<bool>()?
            );
            assert!(
                typing
                    .getattr("NodeInputT_contra")?
                    .getattr("__contravariant__")?
                    .extract::<bool>()?
            );

            let optional_bound = state_like.call_method1(
                "__or__",
                (PyModule::import(py, "types")?.getattr("NoneType")?,),
            )?;
            for name in ["ContextT", "ContextT_contra"] {
                assert!(
                    typing
                        .getattr(name)?
                        .getattr("__bound__")?
                        .eq(&optional_bound)?
                );
                assert!(typing.getattr(name)?.getattr("__default__")?.is_none());
            }
            for name in ["InputT", "OutputT"] {
                assert!(
                    typing
                        .getattr(name)?
                        .getattr("__default__")?
                        .is(typing.getattr("StateT")?)
                );
            }
            let no_default = PyModule::import(py, "typing_extensions")?.getattr("NoDefault")?;
            for name in [
                "StateT",
                "StateT_co",
                "StateT_contra",
                "NodeInputT",
                "NodeInputT_contra",
            ] {
                assert!(
                    typing
                        .getattr(name)?
                        .getattr("__default__")?
                        .is(&no_default)
                );
            }

            assert!(!typing.hasattr("_type_var")?);
            Ok(())
        })
        .expect("the Rust typing owner should match langgraph.typing");
    }
}
