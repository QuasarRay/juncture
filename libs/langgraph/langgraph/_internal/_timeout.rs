use pyo3::{prelude::*, types::PyModule};

const SYNC_TIMEOUT_PREFIX: &str = "Node timeouts are only supported for async nodes because sync Python execution cannot be safely cancelled in-process.";

#[pyfunction]
fn coerce_timeout_policy(value: Bound<'_, PyAny>) -> PyResult<Py<PyAny>> {
    let py = value.py();
    Ok(PyModule::import(py, "langgraph.types")?
        .getattr("TimeoutPolicy")?
        .call_method1("coerce", (value,))?
        .unbind())
}

#[pyfunction(signature = (name, *, kind="Node"))]
fn sync_timeout_unsupported<'py>(
    py: Python<'py>,
    name: Bound<'py, PyAny>,
    kind: &str,
) -> PyResult<Py<PyAny>> {
    let builtins = PyModule::import(py, "builtins")?;
    let message = format!(
        "{SYNC_TIMEOUT_PREFIX} {kind} {} is sync.",
        builtins
            .getattr("repr")?
            .call1((name,))?
            .extract::<String>()?
    );
    Ok(builtins.getattr("ValueError")?.call1((message,))?.unbind())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = module.py();
    let timeout = PyModule::new(py, "langgraph._internal._timeout")?;
    timeout.add("_SYNC_TIMEOUT_PREFIX", SYNC_TIMEOUT_PREFIX)?;
    timeout.add_function(wrap_pyfunction!(coerce_timeout_policy, &timeout)?)?;
    timeout.add_function(wrap_pyfunction!(sync_timeout_unsupported, &timeout)?)?;
    module.add_submodule(&timeout)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyDict, types::PyModule};

    use super::{coerce_timeout_policy, register, sync_timeout_unsupported};

    #[test]
    fn timeout_helpers_delegate_coercion_and_build_canonical_errors() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let fixture = PyModule::from_code(
                py,
                c"class TimeoutPolicy:\n    @classmethod\n    def coerce(cls, value):\n        if value is None:\n            return None\n        return ('coerced', value)",
                c"types.py",
                c"timeout_tests.types",
            )?;
            let parent = PyModule::new(py, "langgraph")?;
            parent.add("types", &fixture)?;
            let sys = PyModule::import(py, "sys")?;
            let modules = sys.getattr("modules")?.cast_into::<PyDict>()?;
            let old_langgraph = modules.get_item("langgraph")?;
            let old_types = modules.get_item("langgraph.types")?;
            modules.set_item("langgraph", &parent)?;
            modules.set_item("langgraph.types", &fixture)?;

            let result = (|| -> PyResult<()> {
                assert!(coerce_timeout_policy(py.None().into_bound(py))?.bind(py).is_none());
                let value = 2.5_f64.into_pyobject(py)?.into_any();
                let coerced = coerce_timeout_policy(value.clone())?;
                assert!(coerced.bind(py).get_item(0)?.eq("coerced")?);
                assert!(coerced.bind(py).get_item(1)?.is(&value));

                let default_error = sync_timeout_unsupported(
                    py,
                    "worker".into_pyobject(py)?.into_any(),
                    "Node",
                )?;
                assert_eq!(
                    default_error
                        .bind(py)
                        .getattr("args")?
                        .get_item(0)?
                        .extract::<String>()?,
                    "Node timeouts are only supported for async nodes because sync Python execution cannot be safely cancelled in-process. Node 'worker' is sync."
                );
                let task_error = sync_timeout_unsupported(
                    py,
                    7_i64.into_pyobject(py)?.into_any(),
                    "Task",
                )?;
                assert_eq!(
                    task_error
                        .bind(py)
                        .getattr("args")?
                        .get_item(0)?
                        .extract::<String>()?,
                    "Node timeouts are only supported for async nodes because sync Python execution cannot be safely cancelled in-process. Task 7 is sync."
                );

                let extension = PyModule::new(py, "_langgraph_native")?;
                register(&extension)?;
                let owner = extension.getattr("_timeout")?;
                assert_eq!(
                    owner.getattr("__name__")?.extract::<String>()?,
                    "langgraph._internal._timeout"
                );
                assert_eq!(
                    owner
                        .getattr("_SYNC_TIMEOUT_PREFIX")?
                        .extract::<String>()?,
                    "Node timeouts are only supported for async nodes because sync Python execution cannot be safely cancelled in-process."
                );
                Ok(())
            })();

            if let Some(old_langgraph) = old_langgraph {
                modules.set_item("langgraph", old_langgraph)?;
            } else {
                modules.del_item("langgraph")?;
            }
            if let Some(old_types) = old_types {
                modules.set_item("langgraph.types", old_types)?;
            } else {
                modules.del_item("langgraph.types")?;
            }
            result
        })
        .expect("timeout helpers should delegate coercion and preserve canonical errors");
    }
}
