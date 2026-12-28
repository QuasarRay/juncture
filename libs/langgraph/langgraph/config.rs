use pyo3::{prelude::*, types::PyModule};

#[pyfunction]
fn config_get_config(var_child_runnable_config: Bound<'_, PyAny>) -> PyResult<Py<PyAny>> {
    let config = var_child_runnable_config.call_method0("get")?;
    if config.is_truthy()? {
        Ok(config.unbind())
    } else {
        Err(pyo3::exceptions::PyRuntimeError::new_err(
            "Called get_config outside of a runnable context",
        ))
    }
}

fn runtime<'py>(
    config: &Bound<'py, PyAny>,
    conf_key: &str,
    runtime_key: &str,
) -> PyResult<Bound<'py, PyAny>> {
    let configurable = config.get_item(conf_key)?;
    configurable.get_item(runtime_key)
}

#[pyfunction]
fn config_get_store<'py>(
    config: Bound<'py, PyAny>,
    conf_key: &str,
    runtime_key: &str,
) -> PyResult<Py<PyAny>> {
    Ok(runtime(&config, conf_key, runtime_key)?
        .getattr("store")?
        .unbind())
}

#[pyfunction]
fn config_get_stream_writer<'py>(
    config: Bound<'py, PyAny>,
    conf_key: &str,
    runtime_key: &str,
) -> PyResult<Py<PyAny>> {
    Ok(runtime(&config, conf_key, runtime_key)?
        .getattr("stream_writer")?
        .unbind())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(config_get_config, module)?)?;
    module.add_function(wrap_pyfunction!(config_get_store, module)?)?;
    module.add_function(wrap_pyfunction!(config_get_stream_writer, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyDict, types::PyModule};

    use super::{config_get_config, config_get_store, config_get_stream_writer};

    fn context_var(py: Python<'_>) -> PyResult<Bound<'_, PyAny>> {
        PyModule::from_code(
            py,
            c"from contextvars import ContextVar\nvar_child_runnable_config = ContextVar('config', default=None)",
            c"config_test.py",
            c"config_test",
        )?
        .getattr("var_child_runnable_config")
    }

    #[test]
    fn get_config_preserves_context_value_and_empty_context_error() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let context = context_var(py)?;
            for value in [py.None().into_bound(py), PyDict::new(py).into_any()] {
                context.call_method1("set", (&value,))?;
                let error = config_get_config(context.clone())
                    .expect_err("empty runnable config values are not active contexts");
                assert!(error.is_instance_of::<pyo3::exceptions::PyRuntimeError>(py));
                assert_eq!(
                    error.value(py).str()?.extract::<String>()?,
                    "Called get_config outside of a runnable context"
                );
            }

            let config = PyDict::new(py);
            config.set_item("configurable", 1)?;
            context.call_method1("set", (&config,))?;
            assert!(config_get_config(context)?.bind(py).is(&config));
            Ok(())
        })
        .expect("get_config should preserve its contextvar contract");
    }

    #[test]
    fn store_and_writer_access_use_config_keys_and_runtime_attributes() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"class Runtime: pass\nruntime = Runtime()\nruntime.store = object()\nruntime.stream_writer = object()",
                c"config_runtime_test.py",
                c"config_runtime_test",
            )?;
            let runtime = values.getattr("runtime")?;
            let config = PyDict::new(py);
            let configurable = PyDict::new(py);
            configurable.set_item("runtime_key", &runtime)?;
            config.set_item("conf_key", &configurable)?;

            assert!(config_get_store(config.clone().into_any(), "conf_key", "runtime_key")?
                .bind(py)
                .is(runtime.getattr("store")?));
            assert!(config_get_stream_writer(
                config.clone().into_any(),
                "conf_key",
                "runtime_key",
            )?
            .bind(py)
            .is(runtime.getattr("stream_writer")?));

            let missing = config_get_store(PyDict::new(py).into_any(), "conf_key", "runtime_key")
                .expect_err("the original key lookup failure must propagate");
            assert!(missing.is_instance_of::<pyo3::exceptions::PyKeyError>(py));
            Ok(())
        })
        .expect("store and stream writer access should preserve the config contract");
    }
}
