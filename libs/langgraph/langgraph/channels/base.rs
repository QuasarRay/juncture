use pyo3::{
    prelude::*,
    types::{PyAny, PyType},
};

#[pyfunction]
fn base_channel_copy<'py>(channel: Bound<'py, PyAny>) -> PyResult<Py<PyAny>> {
    let checkpoint = channel.call_method0("checkpoint")?;
    Ok(channel
        .call_method1("from_checkpoint", (checkpoint,))?
        .unbind())
}

#[pyfunction]
fn base_channel_checkpoint<'py>(
    channel: Bound<'py, PyAny>,
    missing: Bound<'py, PyAny>,
    empty_channel_error: Bound<'py, PyType>,
) -> PyResult<Py<PyAny>> {
    let py = channel.py();
    match channel.call_method0("get") {
        Ok(value) => Ok(value.unbind()),
        Err(error) if error.is_instance(py, &empty_channel_error) => Ok(missing.unbind()),
        Err(error) => Err(error),
    }
}

#[pyfunction]
fn base_channel_is_available(
    channel: Bound<'_, PyAny>,
    empty_channel_error: Bound<'_, PyType>,
) -> PyResult<bool> {
    let py = channel.py();
    match channel.call_method0("get") {
        Ok(_) => Ok(true),
        Err(error) if error.is_instance(py, &empty_channel_error) => Ok(false),
        Err(error) => Err(error),
    }
}

#[pyfunction]
fn base_channel_noop() -> bool {
    false
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(base_channel_copy, module)?)?;
    module.add_function(wrap_pyfunction!(base_channel_checkpoint, module)?)?;
    module.add_function(wrap_pyfunction!(base_channel_is_available, module)?)?;
    module.add_function(wrap_pyfunction!(base_channel_noop, module)?)?;
    Ok(())
}
