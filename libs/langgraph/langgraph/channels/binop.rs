use pyo3::{
    prelude::*,
    types::{PyAny, PyType},
};

use super::record_operation;

#[pyfunction]
fn binary_operator_update<'py>(
    channel: Bound<'py, PyAny>,
    values: Bound<'py, PyAny>,
    operator: Bound<'py, PyAny>,
    get_overwrite: Bound<'py, PyAny>,
    missing: Bound<'py, PyAny>,
    invalid_update_error: Bound<'py, PyType>,
    error_message: String,
) -> PyResult<bool> {
    record_operation();

    let update_count = values.len()?;
    if update_count == 0 {
        return Ok(false);
    }

    let mut current = channel.getattr("value")?;
    let mut first_index = 0;
    if current.is(&missing) {
        current = values.get_item(0)?;
        channel.setattr("value", &current)?;
        first_index = 1;
    }

    let mut seen_overwrite = false;
    for index in first_index..update_count {
        let value = values.get_item(index)?;
        let overwrite = get_overwrite.call1((&value,))?;
        let is_overwrite: bool = overwrite.get_item(0)?.extract()?;
        if is_overwrite {
            if seen_overwrite {
                return Err(PyErr::from_type(invalid_update_error, (error_message,)));
            }
            current = overwrite.get_item(1)?;
            channel.setattr("value", &current)?;
            seen_overwrite = true;
        } else if !seen_overwrite {
            current = operator.call1((&current, &value))?;
            channel.setattr("value", &current)?;
        }
    }

    Ok(true)
}

#[pyfunction]
fn binary_operator_get<'py>(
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
fn binary_operator_is_available(value: Bound<'_, PyAny>, missing: Bound<'_, PyAny>) -> bool {
    record_operation();
    !value.is(&missing)
}

#[pyfunction]
fn binary_operator_checkpoint(value: Bound<'_, PyAny>) -> Py<PyAny> {
    record_operation();
    value.unbind()
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(binary_operator_update, module)?)?;
    module.add_function(wrap_pyfunction!(binary_operator_get, module)?)?;
    module.add_function(wrap_pyfunction!(binary_operator_is_available, module)?)?;
    module.add_function(wrap_pyfunction!(binary_operator_checkpoint, module)?)?;
    Ok(())
}
