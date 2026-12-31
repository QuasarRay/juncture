use pyo3::{
    prelude::*,
    types::{PyAny, PyTuple, PyType},
};

#[path = "__init__.rs"]
mod channels;
#[path = "../../../checkpoint/langgraph/cache/redis/__init__.rs"]
mod checkpoint_cache_redis;
// This shared module carries the complete checkpoint cache contract. LangGraph
// uses its synchronous cache operations here; the checkpoint crate owns the
// remaining serializer and async methods.
#[allow(dead_code)]
mod checkpoint_cache {
    pub mod base {
        include!(concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../checkpoint/langgraph/cache/base/__init__.rs"
        ));
    }
    pub mod memory {
        include!(concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../checkpoint/langgraph/cache/memory/__init__.rs"
        ));
    }
}
#[path = "../../../checkpoint/langgraph/checkpoint/base/__init__.rs"]
mod checkpoint_record;
#[path = "../../../checkpoint/langgraph/checkpoint/serde/jsonplus.rs"]
mod checkpoint_serde;
#[path = "../../../checkpoint/langgraph/checkpoint/serde/__init__.rs"]
mod checkpoint_serde_owner;
#[path = "../_internal/_config.rs"]
mod config;
#[path = "../constants.rs"]
mod constants;
#[path = "../_internal/__init__.rs"]
mod internal;
#[path = "../_internal/_cache.rs"]
mod internal_cache;
#[path = "../_internal/_constants.rs"]
mod internal_constants;
#[path = "../_internal/_fields.rs"]
mod internal_fields;
#[path = "../_internal/_future.rs"]
mod internal_future;
#[path = "../_internal/_pydantic.rs"]
mod internal_pydantic;
#[path = "../_internal/_serde.rs"]
mod internal_serde;
#[path = "../managed/is_last_step.rs"]
mod managed;
#[path = "../managed/base.rs"]
mod managed_base;
#[path = "../graph/message.rs"]
mod message;
#[path = "../pregel/debug.rs"]
mod pregel_debug;
#[path = "../pregel/_log.rs"]
mod pregel_log;
#[path = "../pregel/_loop.rs"]
mod pregel_loop;
#[path = "../pregel/_task_status.rs"]
mod pregel_task_status;
#[path = "../pregel/_utils.rs"]
mod pregel_utils;
#[path = "../config.rs"]
mod public_config;
#[path = "../errors.rs"]
mod public_errors;
#[path = "../typing.rs"]
mod public_typing;
#[path = "../_internal/_queue.rs"]
mod queue;
#[path = "../_internal/_replay.rs"]
mod replay;
#[path = "../_internal/_retry.rs"]
mod retry;
#[path = "../_internal/_runnable.rs"]
mod runnable;
#[path = "../_internal/_scratchpad.rs"]
mod scratchpad;
#[path = "../graph/state.rs"]
mod state;
#[path = "../_internal/_timeout.rs"]
mod timeout;
#[path = "../types.rs"]
mod types;
#[path = "../_internal/_typing.rs"]
mod typing;
#[path = "../utils/__init__.rs"]
mod utils;
#[path = "../version.rs"]
mod version;
#[path = "../warnings.rs"]
mod warnings;

mod cache_memory_bridge {
    use std::{collections::HashMap, error::Error};

    use pyo3::{
        exceptions::PyRuntimeError,
        prelude::*,
        types::{PyBytes, PyDict, PyTuple},
    };

    use super::checkpoint_cache::{
        base::{BaseCache, FullKey, Namespace, SerializerProtocol},
        memory::InMemoryCache,
    };

    #[derive(Default)]
    struct PythonSerializer {
        serde: Option<Py<PyAny>>,
    }

    impl SerializerProtocol<Py<PyAny>> for PythonSerializer {
        type Error = PyErr;

        fn dumps_typed(&self, value: &Py<PyAny>) -> Result<(String, Vec<u8>), Self::Error> {
            let Some(serde) = &self.serde else {
                return Err(PyRuntimeError::new_err(
                    "cache serializer is not configured",
                ));
            };
            Python::attach(|py| {
                serde
                    .bind(py)
                    .call_method1("dumps_typed", (value.bind(py),))?
                    .extract()
            })
        }

        fn loads_typed(&self, encoding: &str, value: &[u8]) -> Result<Py<PyAny>, Self::Error> {
            let Some(serde) = &self.serde else {
                return Err(PyRuntimeError::new_err(
                    "cache serializer is not configured",
                ));
            };
            Python::attach(|py| {
                let data = PyTuple::new(
                    py,
                    [
                        encoding.into_pyobject(py)?.into_any(),
                        PyBytes::new(py, value).into_any(),
                    ],
                )?;
                Ok(serde
                    .bind(py)
                    .call_method1("loads_typed", (data,))?
                    .unbind())
            })
        }
    }

    #[pyclass(module = "langgraph.cache.memory", name = "_NativeInMemoryCache")]
    struct NativeInMemoryCache {
        inner: InMemoryCache<Py<PyAny>, PythonSerializer>,
    }

    #[pymethods]
    impl NativeInMemoryCache {
        #[new]
        fn new(serde: Py<PyAny>) -> Self {
            Self {
                inner: InMemoryCache::new(Some(PythonSerializer { serde: Some(serde) })),
            }
        }

        fn get(&self, py: Python<'_>, keys: Vec<FullKey>) -> PyResult<Py<PyAny>> {
            let values = self.inner.get(&keys).map_err(cache_error)?;
            let result = PyDict::new(py);
            for ((namespace, key), value) in values {
                let namespace = PyTuple::new(py, namespace)?;
                let full_key = PyTuple::new(
                    py,
                    [namespace.into_any(), key.into_pyobject(py)?.into_any()],
                )?;
                result.set_item(full_key, value.bind(py))?;
            }
            Ok(result.into_any().unbind())
        }

        fn set(&self, pairs: Bound<'_, PyAny>) -> PyResult<()> {
            let items = pairs.call_method0("items")?;
            let mut parsed: HashMap<FullKey, (Py<PyAny>, Option<i64>)> = HashMap::new();
            for item in items.try_iter()? {
                let (key, value): (FullKey, (Py<PyAny>, Option<i64>)) = item?.extract()?;
                parsed.insert(key, value);
            }
            self.inner.set(&parsed).map_err(cache_error)
        }

        fn clear(&self, namespaces: Option<Vec<Namespace>>) -> PyResult<()> {
            self.inner.clear(namespaces.as_deref()).map_err(cache_error)
        }
    }

    fn cache_error(error: Box<dyn Error + Send + Sync>) -> PyErr {
        match error.downcast::<PyErr>() {
            Ok(error) => *error,
            Err(error) => PyRuntimeError::new_err(error.to_string()),
        }
    }

    pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
        module.add_class::<NativeInMemoryCache>()
    }
}
#[pyfunction]
fn last_value_update<'py>(
    current: Bound<'py, PyAny>,
    values: Bound<'py, PyAny>,
    invalid_update_error: Bound<'py, PyType>,
    error_message: String,
) -> PyResult<(Py<PyAny>, bool)> {
    match values.len()? {
        0 => Ok((current.unbind(), false)),
        1 => Ok((values.get_item(-1)?.unbind(), true)),
        _ => Err(PyErr::from_type(invalid_update_error, (error_message,))),
    }
}

#[pyfunction]
fn last_value_get<'py>(
    value: Bound<'py, PyAny>,
    missing: Bound<'py, PyAny>,
    empty_channel_error: Bound<'py, PyType>,
) -> PyResult<Py<PyAny>> {
    if value.is(&missing) {
        return Err(PyErr::from_type(empty_channel_error, ()));
    }

    Ok(value.unbind())
}

#[pyfunction]
fn last_value_after_finish_update<'py>(
    value: Bound<'py, PyAny>,
    finished: bool,
    values: Bound<'py, PyAny>,
) -> PyResult<(Py<PyAny>, bool, bool)> {
    if values.is_empty()? {
        return Ok((value.unbind(), finished, false));
    }

    Ok((values.get_item(-1)?.unbind(), false, true))
}

#[pyfunction]
fn last_value_after_finish_consume<'py>(
    value: Bound<'py, PyAny>,
    finished: bool,
    missing: Bound<'py, PyAny>,
) -> (Py<PyAny>, bool, bool) {
    if finished {
        (missing.unbind(), false, true)
    } else {
        (value.unbind(), finished, false)
    }
}

#[pyfunction]
fn last_value_after_finish_finish<'py>(
    value: Bound<'py, PyAny>,
    finished: bool,
    missing: Bound<'py, PyAny>,
) -> (bool, bool) {
    if finished || value.is(&missing) {
        (finished, false)
    } else {
        (true, true)
    }
}

#[pyfunction]
fn last_value_after_finish_get<'py>(
    value: Bound<'py, PyAny>,
    finished: bool,
    missing: Bound<'py, PyAny>,
    empty_channel_error: Bound<'py, PyType>,
) -> PyResult<Py<PyAny>> {
    if value.is(&missing) || !finished {
        return Err(PyErr::from_type(empty_channel_error, ()));
    }

    Ok(value.unbind())
}

#[pyfunction]
fn last_value_after_finish_is_available(
    value: Bound<'_, PyAny>,
    finished: bool,
    missing: Bound<'_, PyAny>,
) -> bool {
    finished && !value.is(&missing)
}

#[pyfunction]
fn last_value_after_finish_checkpoint<'py>(
    value: Bound<'py, PyAny>,
    finished: bool,
    missing: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    if value.is(&missing) {
        return Ok(missing.unbind());
    }

    let py = value.py();
    let finished_value = finished.into_pyobject(py)?.to_owned().into_any();
    Ok(PyTuple::new(py, [value, finished_value])?
        .into_any()
        .unbind())
}

#[pymodule]
fn _langgraph_native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(last_value_update, module)?)?;
    module.add_function(wrap_pyfunction!(last_value_get, module)?)?;
    module.add_function(wrap_pyfunction!(last_value_after_finish_update, module)?)?;
    module.add_function(wrap_pyfunction!(last_value_after_finish_consume, module)?)?;
    module.add_function(wrap_pyfunction!(last_value_after_finish_finish, module)?)?;
    module.add_function(wrap_pyfunction!(last_value_after_finish_get, module)?)?;
    module.add_function(wrap_pyfunction!(
        last_value_after_finish_is_available,
        module
    )?)?;
    module.add_function(wrap_pyfunction!(
        last_value_after_finish_checkpoint,
        module
    )?)?;
    channels::register(module)?;
    message::register(module)?;
    state::register(module)?;
    config::register(module)?;
    internal_constants::register(module)?;
    internal_fields::register(module)?;
    internal_pydantic::register(module)?;
    internal_serde::register(module)?;
    internal_future::register(module)?;
    pregel_debug::register(module)?;
    pregel_utils::register(module)?;
    pregel_loop::register(module)?;
    types::register(module)?;
    pregel_task_status::register(module)?;
    retry::register(module)?;
    replay::register(module)?;
    queue::register(module)?;
    scratchpad::register(module)?;
    internal_cache::register(module)?;
    pregel_log::register(module)?;
    version::register(module)?;
    timeout::register(module)?;
    runnable::register(module)?;
    checkpoint_serde::register(module)?;
    checkpoint_serde_owner::register(module)?;
    checkpoint_cache_redis::register(module)?;
    cache_memory_bridge::register(module)?;
    checkpoint_record::register(module)?;
    managed::register(module)?;
    managed_base::register(module)?;
    utils::register(module)?;
    typing::register(module)?;
    warnings::register(module)?;
    constants::register(module)?;
    public_config::register(module)?;
    public_errors::register(module)?;
    public_typing::register(module)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyList, types::PyModule, types::PyType};

    use super::{
        last_value_after_finish_checkpoint, last_value_after_finish_consume,
        last_value_after_finish_finish, last_value_after_finish_get,
        last_value_after_finish_is_available, last_value_after_finish_update, last_value_get,
        last_value_update,
    };

    fn error_types(py: Python<'_>) -> PyResult<(Bound<'_, PyType>, Bound<'_, PyType>)> {
        let errors = PyModule::from_code(
            py,
            c"class InvalidUpdateError(Exception): pass\nclass EmptyChannelError(Exception): pass",
            c"last_value_errors.py",
            c"last_value_errors",
        )?;
        let invalid_update = errors
            .getattr("InvalidUpdateError")?
            .cast_into::<PyType>()?;
        let empty_channel = errors.getattr("EmptyChannelError")?.cast_into::<PyType>()?;
        Ok((invalid_update, empty_channel))
    }

    fn missing_sentinel(py: Python<'_>) -> PyResult<Bound<'_, PyAny>> {
        let module = PyModule::from_code(
            py,
            c"MISSING = object()",
            c"last_value_test.py",
            c"last_value_test",
        )?;
        module.getattr("MISSING")
    }

    #[test]
    fn last_value_update_preserves_empty_single_and_invalid_update_behavior() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let (invalid_update, empty_channel) = error_types(py)?;
            let missing = missing_sentinel(py)?;
            let initial = 10_i64.into_pyobject(py)?.into_any();

            let (unchanged, wrote) = last_value_update(
                initial.clone(),
                PyList::empty(py).into_any(),
                invalid_update.clone(),
                "more than one value".to_owned(),
            )?;
            assert!(!wrote);
            assert!(unchanged.bind(py).is(&initial));

            let updates = PyList::new(py, [11_i64])?.into_any();
            let (updated, wrote) = last_value_update(
                initial,
                updates,
                invalid_update.clone(),
                "more than one value".to_owned(),
            )?;
            assert!(wrote);
            assert_eq!(updated.bind(py).extract::<i64>()?, 11);
            assert_eq!(
                last_value_get(
                    updated.bind(py).clone(),
                    missing.clone(),
                    empty_channel.clone(),
                )?
                .bind(py)
                .extract::<i64>()?,
                11
            );

            let updates = PyList::new(py, [12_i64, 13_i64])?.into_any();
            let error = last_value_update(
                updated.bind(py).clone(),
                updates,
                invalid_update.clone(),
                "more than one value".to_owned(),
            )
            .expect_err("concurrent updates must be rejected");
            assert!(error.is_instance(py, invalid_update.as_any()));
            assert_eq!(
                error.value(py).str()?.extract::<String>()?,
                "more than one value",
            );

            let error = last_value_get(missing.clone(), missing, empty_channel.clone())
                .expect_err("an empty channel must reject reads");
            assert!(error.is_instance(py, empty_channel.as_any()));
            Ok(())
        })
        .expect("LastValue transitions should match the Python channel owner");
    }

    #[test]
    fn last_value_after_finish_requires_finish_then_clears_on_consume() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let (_, empty_channel) = error_types(py)?;
            let missing = missing_sentinel(py)?;

            let (unchanged, finished, changed) = last_value_after_finish_update(
                missing.clone(),
                false,
                PyList::empty(py).into_any(),
            )?;
            assert!(unchanged.bind(py).is(&missing));
            assert!(!finished);
            assert!(!changed);

            let updates = PyList::new(py, [21_i64])?.into_any();

            let (value, finished, changed) =
                last_value_after_finish_update(missing.clone(), false, updates)?;
            assert!(changed);
            assert!(!finished);
            assert!(!last_value_after_finish_is_available(
                value.bind(py).clone(),
                finished,
                missing.clone(),
            ));

            let error = last_value_after_finish_get(
                value.bind(py).clone(),
                finished,
                missing.clone(),
                empty_channel.clone(),
            )
            .expect_err("the value is unavailable until finish");
            assert!(error.is_instance(py, empty_channel.as_any()));

            let (finished, changed) =
                last_value_after_finish_finish(value.bind(py).clone(), finished, missing.clone());
            assert!(finished);
            assert!(changed);
            let (finished, changed) =
                last_value_after_finish_finish(value.bind(py).clone(), finished, missing.clone());
            assert!(finished);
            assert!(!changed);
            assert!(last_value_after_finish_is_available(
                value.bind(py).clone(),
                finished,
                missing.clone(),
            ));
            assert_eq!(
                last_value_after_finish_get(
                    value.bind(py).clone(),
                    finished,
                    missing.clone(),
                    empty_channel.clone(),
                )?
                .bind(py)
                .extract::<i64>()?,
                21,
            );
            assert_eq!(
                last_value_after_finish_checkpoint(
                    value.bind(py).clone(),
                    finished,
                    missing.clone(),
                )?
                .bind(py)
                .extract::<(i64, bool)>()?,
                (21, true),
            );

            let updates = PyList::new(py, [22_i64])?.into_any();
            let (value, finished, changed) =
                last_value_after_finish_update(value.bind(py).clone(), finished, updates)?;
            assert!(changed);
            assert!(!finished);
            assert_eq!(value.bind(py).extract::<i64>()?, 22);
            let error = last_value_after_finish_get(
                value.bind(py).clone(),
                finished,
                missing.clone(),
                empty_channel.clone(),
            )
            .expect_err("a new update clears the finished state");
            assert!(error.is_instance(py, empty_channel.as_any()));

            let (finished, changed) =
                last_value_after_finish_finish(value.bind(py).clone(), finished, missing.clone());
            assert!(finished);
            assert!(changed);

            let (consumed, finished, changed) =
                last_value_after_finish_consume(value.bind(py).clone(), finished, missing.clone());
            assert!(consumed.bind(py).is(&missing));
            assert!(!finished);
            assert!(changed);
            assert!(!last_value_after_finish_is_available(
                consumed.bind(py).clone(),
                finished,
                missing.clone(),
            ));

            let (finished, changed) = last_value_after_finish_finish(
                consumed.bind(py).clone(),
                finished,
                missing.clone(),
            );
            assert!(!finished);
            assert!(!changed);
            let error = last_value_after_finish_get(
                consumed.bind(py).clone(),
                finished,
                missing.clone(),
                empty_channel.clone(),
            )
            .expect_err("a consumed channel must be empty");
            assert!(error.is_instance(py, empty_channel.as_any()));

            let checkpoint = last_value_after_finish_checkpoint(
                consumed.bind(py).clone(),
                finished,
                missing.clone(),
            )?;
            assert!(checkpoint.bind(py).is(&missing));

            Ok(())
        })
        .expect("LastValueAfterFinish transitions should match the Python channel owner");
    }
}
