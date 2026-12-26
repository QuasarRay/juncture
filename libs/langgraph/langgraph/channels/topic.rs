use pyo3::{
    prelude::*,
    types::{PyAny, PyList, PyType},
};

use super::record_operation;

#[pyfunction]
fn topic_update<'py>(
    current: Bound<'py, PyAny>,
    values: Bound<'py, PyAny>,
    accumulate: bool,
) -> PyResult<(Py<PyAny>, bool)> {
    record_operation();

    let current = current.cast::<PyList>()?;
    let flattened = PyList::empty(values.py());
    for item in values.try_iter()? {
        let item = item?;
        if item.is_instance_of::<PyList>() {
            flattened.call_method1("extend", (item,))?;
        } else {
            flattened.append(item)?;
        }
    }

    let current_has_values = !current.is_empty();
    let flat_has_values = !flattened.is_empty();
    if accumulate {
        if flat_has_values {
            current.call_method1("extend", (flattened,))?;
        }
        return Ok((current.clone().into_any().unbind(), flat_has_values));
    }

    Ok((
        flattened.into_any().unbind(),
        current_has_values || flat_has_values,
    ))
}

#[pyfunction]
fn topic_get<'py>(
    values: Bound<'py, PyAny>,
    empty_channel_error: Bound<'py, PyType>,
) -> PyResult<Py<PyAny>> {
    record_operation();

    let values = values.cast::<PyList>()?;
    if values.is_empty() {
        return Err(PyErr::from_type(empty_channel_error, ()));
    }

    let copy = PyList::empty(values.py());
    copy.call_method1("extend", (values,))?;
    Ok(copy.into_any().unbind())
}

#[pyfunction]
fn topic_is_available(values: Bound<'_, PyAny>) -> PyResult<bool> {
    record_operation();
    Ok(values.len()? != 0)
}

#[pyfunction]
fn topic_checkpoint(values: Bound<'_, PyAny>) -> Py<PyAny> {
    record_operation();
    values.unbind()
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(topic_update, module)?)?;
    module.add_function(wrap_pyfunction!(topic_get, module)?)?;
    module.add_function(wrap_pyfunction!(topic_is_available, module)?)?;
    module.add_function(wrap_pyfunction!(topic_checkpoint, module)?)?;
    Ok(())
}
