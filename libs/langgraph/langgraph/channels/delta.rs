use pyo3::{
    prelude::*,
    types::{PyAny, PyList, PyType},
};

fn sequence_to_list<'py>(
    py: Python<'py>,
    values: &Bound<'py, PyAny>,
) -> PyResult<Bound<'py, PyList>> {
    let list = PyList::empty(py);
    for item in values.try_iter()? {
        list.append(item?)?;
    }
    Ok(list)
}

#[pyfunction]
#[expect(
    clippy::too_many_arguments,
    reason = "The private PyO3 bridge mirrors the channel operation's inputs."
)]
fn delta_update<'py>(
    channel: Bound<'py, PyAny>,
    values: Bound<'py, PyAny>,
    reducer: Bound<'py, PyAny>,
    get_overwrite: Bound<'py, PyAny>,
    copy_value: Bound<'py, PyAny>,
    typ: Bound<'py, PyAny>,
    missing: Bound<'py, PyAny>,
    invalid_update_error: Bound<'py, PyType>,
    error_message: String,
) -> PyResult<bool> {
    let update_count = values.len()?;
    if update_count == 0 {
        return Ok(false);
    }

    let mut overwrite_value = None;
    for index in 0..update_count {
        let value = values.get_item(index)?;
        let result = get_overwrite.call1((&value,))?;
        let is_overwrite: bool = result.get_item(0)?.extract()?;
        if is_overwrite {
            if overwrite_value.is_some() {
                return Err(PyErr::from_type(invalid_update_error, (error_message,)));
            }
            overwrite_value = Some(result.get_item(1)?);
        }
    }

    if let Some(value) = overwrite_value {
        let replacement = if value.is_none() {
            typ.call0()?
        } else {
            copy_value.call1((&value,))?
        };
        channel.setattr("value", &replacement)?;
        return Ok(true);
    }

    let current = channel.getattr("value")?;
    let base = if current.is(&missing) {
        typ.call0()?
    } else {
        current
    };
    let batch = sequence_to_list(values.py(), &values)?;
    let result = reducer.call1((&base, &batch))?;
    channel.setattr("value", &result)?;
    Ok(true)
}

#[pyfunction]
fn delta_replay_writes<'py>(
    channel: Bound<'py, PyAny>,
    writes: Bound<'py, PyAny>,
    reducer: Bound<'py, PyAny>,
    get_overwrite: Bound<'py, PyAny>,
    copy_value: Bound<'py, PyAny>,
    typ: Bound<'py, PyAny>,
) -> PyResult<()> {
    let values = PyList::empty(writes.py());
    for item in writes.try_iter()? {
        let write = item?;
        values.append(write.get_item(2)?)?;
    }
    if values.is_empty() {
        return Ok(());
    }

    let mut base = channel.getattr("value")?;
    let mut start = 0;
    for index in 0..values.len() {
        let value = values.get_item(index)?;
        let result = get_overwrite.call1((&value,))?;
        let is_overwrite: bool = result.get_item(0)?.extract()?;
        if is_overwrite {
            let overwrite_value = result.get_item(1)?;
            base = if overwrite_value.is_none() {
                typ.call0()?
            } else {
                copy_value.call1((&overwrite_value,))?
            };
            start = index + 1;
        }
    }

    let remaining = PyList::empty(writes.py());
    for index in start..values.len() {
        remaining.append(values.get_item(index)?)?;
    }
    if remaining.is_empty() {
        channel.setattr("value", &base)?;
        return Ok(());
    }

    let result = reducer.call1((&base, &remaining))?;
    channel.setattr("value", &result)?;
    Ok(())
}

#[pyfunction]
fn delta_get<'py>(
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
fn delta_is_available(value: Bound<'_, PyAny>, missing: Bound<'_, PyAny>) -> bool {
    !value.is(&missing)
}

#[pyfunction]
fn delta_checkpoint(missing: Bound<'_, PyAny>) -> Py<PyAny> {
    missing.unbind()
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(delta_update, module)?)?;
    module.add_function(wrap_pyfunction!(delta_replay_writes, module)?)?;
    module.add_function(wrap_pyfunction!(delta_get, module)?)?;
    module.add_function(wrap_pyfunction!(delta_is_available, module)?)?;
    module.add_function(wrap_pyfunction!(delta_checkpoint, module)?)?;
    Ok(())
}
