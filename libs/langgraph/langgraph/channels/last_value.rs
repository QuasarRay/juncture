use std::sync::atomic::{AtomicU64, Ordering};

use pyo3::{
    prelude::*,
    types::{PyAny, PyType},
};

static OPERATION_COUNT: AtomicU64 = AtomicU64::new(0);

fn record_operation() {
    OPERATION_COUNT.fetch_add(1, Ordering::Relaxed);
}

#[pyfunction]
fn last_value_update<'py>(
    current: Bound<'py, PyAny>,
    values: Bound<'py, PyAny>,
    invalid_update_error: Bound<'py, PyType>,
    error_message: String,
) -> PyResult<(Py<PyAny>, bool)> {
    record_operation();

    let update_count = values.len()?;
    match update_count {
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
    record_operation();

    if value.is(&missing) {
        return Err(PyErr::from_type(empty_channel_error, ()));
    }

    Ok(value.unbind())
}

#[pymodule]
fn _langgraph_native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(last_value_update, module)?)?;
    module.add_function(wrap_pyfunction!(last_value_get, module)?)?;
    Ok(())
}

#[unsafe(no_mangle)]
pub extern "C" fn juncture_native_operation_count() -> u64 {
    OPERATION_COUNT.load(Ordering::Relaxed)
}
