use pyo3::{
    prelude::*,
    types::{PyAny, PyTuple, PyType},
};

fn decode_overwrite<'py>(
    value: &Bound<'py, PyAny>,
    overwrite_type: &Bound<'py, PyType>,
    dict_type: &Bound<'py, PyType>,
    overwrite_key: &Bound<'py, PyAny>,
) -> PyResult<(bool, Py<PyAny>)> {
    if value.is_instance(overwrite_type)? {
        return Ok((true, value.getattr("value")?.unbind()));
    }

    if value.is_instance(dict_type)? {
        let is_single_overwrite = value.len()? == 1
            && value
                .call_method1("__contains__", (overwrite_key,))?
                .is_truthy()?;
        if is_single_overwrite {
            return Ok((
                true,
                value
                    .call_method1("__getitem__", (overwrite_key,))?
                    .unbind(),
            ));
        }

        let kind = value.call_method1("get", ("type",))?;
        if kind.eq(overwrite_key)?
            && value
                .call_method1("__contains__", ("value",))?
                .is_truthy()?
        {
            return Ok((
                true,
                value.call_method1("__getitem__", ("value",))?.unbind(),
            ));
        }
    }

    Ok((false, value.py().None()))
}

#[pyfunction]
fn binary_operator_get_overwrite<'py>(
    value: Bound<'py, PyAny>,
    overwrite_type: Bound<'py, PyType>,
    dict_type: Bound<'py, PyType>,
    overwrite_key: Bound<'py, PyAny>,
) -> PyResult<(bool, Py<PyAny>)> {
    decode_overwrite(&value, &overwrite_type, &dict_type, &overwrite_key)
}

#[pyfunction]
fn binary_operator_update<'py>(
    channel: Bound<'py, PyAny>,
    values: Bound<'py, PyAny>,
    operator: Bound<'py, PyAny>,
    overwrite_helpers: Bound<'py, PyTuple>,
    missing: Bound<'py, PyAny>,
    invalid_update_error: Bound<'py, PyType>,
    error_message: String,
) -> PyResult<bool> {
    let overwrite_type = overwrite_helpers.get_item(0)?.cast_into::<PyType>()?;
    let dict_type = overwrite_helpers.get_item(1)?.cast_into::<PyType>()?;
    let overwrite_key = overwrite_helpers.get_item(2)?;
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
    let py = channel.py();
    for index in first_index..update_count {
        let value = values.get_item(index)?;
        let (is_overwrite, overwrite_value) =
            decode_overwrite(&value, &overwrite_type, &dict_type, &overwrite_key)?;
        if is_overwrite {
            if seen_overwrite {
                return Err(PyErr::from_type(invalid_update_error, (error_message,)));
            }
            current = overwrite_value.into_bound(py);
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
    if value.is(&missing) {
        return Err(PyErr::from_type(empty_channel_error, ()));
    }
    Ok(value.unbind())
}

#[pyfunction]
fn binary_operator_is_available(value: Bound<'_, PyAny>, missing: Bound<'_, PyAny>) -> bool {
    !value.is(&missing)
}

#[pyfunction]
fn binary_operator_checkpoint(value: Bound<'_, PyAny>) -> Py<PyAny> {
    value.unbind()
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(binary_operator_get_overwrite, module)?)?;
    module.add_function(wrap_pyfunction!(binary_operator_update, module)?)?;
    module.add_function(wrap_pyfunction!(binary_operator_get, module)?)?;
    module.add_function(wrap_pyfunction!(binary_operator_is_available, module)?)?;
    module.add_function(wrap_pyfunction!(binary_operator_checkpoint, module)?)?;
    Ok(())
}
