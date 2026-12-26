use pyo3::{
    prelude::*,
    types::{PyAny, PyType},
};

use super::record_operation;

#[pyfunction]
fn ephemeral_value_update<'py>(
    value: Bound<'py, PyAny>,
    values: Bound<'py, PyAny>,
    missing: Bound<'py, PyAny>,
    guard: bool,
    invalid_update_error: Bound<'py, PyType>,
    error_message: String,
) -> PyResult<(Py<PyAny>, bool)> {
    record_operation();

    let update_count = values.len()?;
    if update_count == 0 {
        if value.is(&missing) {
            return Ok((value.unbind(), false));
        }
        return Ok((missing.unbind(), true));
    }

    if guard && update_count != 1 {
        return Err(PyErr::from_type(invalid_update_error, (error_message,)));
    }

    Ok((values.get_item(-1)?.unbind(), true))
}

#[pyfunction]
fn ephemeral_value_get<'py>(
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

#[pyfunction]
fn ephemeral_value_is_available(value: Bound<'_, PyAny>, missing: Bound<'_, PyAny>) -> bool {
    record_operation();
    !value.is(&missing)
}

#[pyfunction]
fn ephemeral_value_checkpoint(value: Bound<'_, PyAny>) -> Py<PyAny> {
    record_operation();
    value.unbind()
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(ephemeral_value_update, module)?)?;
    module.add_function(wrap_pyfunction!(ephemeral_value_get, module)?)?;
    module.add_function(wrap_pyfunction!(ephemeral_value_is_available, module)?)?;
    module.add_function(wrap_pyfunction!(ephemeral_value_checkpoint, module)?)?;
    Ok(())
}
