use pyo3::{
    prelude::*,
    types::{PyAny, PyType},
};

use super::record_operation;

#[pyfunction]
fn any_value_update<'py>(
    current: Bound<'py, PyAny>,
    values: Bound<'py, PyAny>,
    missing: Bound<'py, PyAny>,
) -> PyResult<(Py<PyAny>, bool)> {
    record_operation();

    let update_count = values.len()?;
    if update_count == 0 {
        if current.is(&missing) {
            return Ok((current.unbind(), false));
        }
        return Ok((missing.unbind(), true));
    }

    Ok((values.get_item(-1)?.unbind(), true))
}

#[pyfunction]
fn any_value_get<'py>(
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
fn any_value_is_available(value: Bound<'_, PyAny>, missing: Bound<'_, PyAny>) -> bool {
    record_operation();
    !value.is(&missing)
}

#[pyfunction]
fn any_value_checkpoint(value: Bound<'_, PyAny>) -> Py<PyAny> {
    record_operation();
    value.unbind()
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(any_value_update, module)?)?;
    module.add_function(wrap_pyfunction!(any_value_get, module)?)?;
    module.add_function(wrap_pyfunction!(any_value_is_available, module)?)?;
    module.add_function(wrap_pyfunction!(any_value_checkpoint, module)?)?;
    Ok(())
}
