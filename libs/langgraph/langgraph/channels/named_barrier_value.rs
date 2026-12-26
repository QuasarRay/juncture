use pyo3::{
    basic::CompareOp,
    prelude::*,
    types::{PyAny, PyTuple, PyType},
};

use super::record_operation;

fn sets_equal(seen: &Bound<'_, PyAny>, names: &Bound<'_, PyAny>) -> PyResult<bool> {
    Ok(seen.rich_compare(names, CompareOp::Eq)?.is_truthy()?)
}

#[pyfunction]
fn named_barrier_update<'py>(
    channel: Bound<'py, PyAny>,
    values: Bound<'py, PyAny>,
    names: Bound<'py, PyAny>,
    invalid_update_error: Bound<'py, PyType>,
) -> PyResult<bool> {
    record_operation();

    let seen = channel.getattr("seen")?;
    let key: String = channel.getattr("key")?.extract()?;
    let mut updated = false;
    for item in values.try_iter()? {
        let value = item?;
        let allowed: bool = names.call_method1("__contains__", (&value,))?.extract()?;
        if !allowed {
            let value_text = value.str()?.to_str()?.to_owned();
            let names_text = names.str()?.to_str()?.to_owned();
            let message = format!("At key '{key}': Value {value_text} not in {names_text}");
            return Err(PyErr::from_type(invalid_update_error, (message,)));
        }

        let already_seen: bool = seen.call_method1("__contains__", (&value,))?.extract()?;
        if !already_seen {
            seen.call_method1("add", (&value,))?;
            updated = true;
        }
    }
    Ok(updated)
}

#[pyfunction]
fn named_barrier_checkpoint(seen: Bound<'_, PyAny>) -> Py<PyAny> {
    record_operation();
    seen.unbind()
}

#[pyfunction]
fn named_barrier_after_finish_checkpoint<'py>(
    seen: Bound<'py, PyAny>,
    finished: bool,
) -> PyResult<Py<PyAny>> {
    record_operation();
    let py = seen.py();
    let finished_value = finished.into_pyobject(py)?.to_owned().into_any();
    Ok(PyTuple::new(py, [seen, finished_value])?
        .into_any()
        .unbind())
}

#[pyfunction]
fn named_barrier_get<'py>(
    seen: Bound<'py, PyAny>,
    names: Bound<'py, PyAny>,
    finished: bool,
    require_finish: bool,
    empty_channel_error: Bound<'py, PyType>,
) -> PyResult<Py<PyAny>> {
    record_operation();
    if (require_finish && !finished) || !sets_equal(&seen, &names)? {
        return Err(PyErr::from_type(empty_channel_error, ()));
    }
    Ok(seen.py().None())
}

#[pyfunction]
fn named_barrier_is_available(
    seen: Bound<'_, PyAny>,
    names: Bound<'_, PyAny>,
    finished: bool,
    require_finish: bool,
) -> PyResult<bool> {
    record_operation();
    Ok((!require_finish || finished) && sets_equal(&seen, &names)?)
}

#[pyfunction]
fn named_barrier_consume<'py>(
    channel: Bound<'py, PyAny>,
    names: Bound<'py, PyAny>,
    require_finish: bool,
) -> PyResult<bool> {
    record_operation();
    let seen = channel.getattr("seen")?;
    let ready = (!require_finish || channel.getattr("finished")?.extract::<bool>()?)
        && sets_equal(&seen, &names)?;
    if !ready {
        return Ok(false);
    }

    let empty = pyo3::types::PySet::empty(seen.py())?;
    channel.setattr("seen", empty)?;
    if require_finish {
        channel.setattr("finished", false)?;
    }
    Ok(true)
}

#[pyfunction]
fn named_barrier_finish<'py>(
    channel: Bound<'py, PyAny>,
    names: Bound<'py, PyAny>,
) -> PyResult<bool> {
    record_operation();
    let finished: bool = channel.getattr("finished")?.extract()?;
    if finished || !sets_equal(&channel.getattr("seen")?, &names)? {
        return Ok(false);
    }
    channel.setattr("finished", true)?;
    Ok(true)
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(named_barrier_update, module)?)?;
    module.add_function(wrap_pyfunction!(named_barrier_checkpoint, module)?)?;
    module.add_function(wrap_pyfunction!(
        named_barrier_after_finish_checkpoint,
        module
    )?)?;
    module.add_function(wrap_pyfunction!(named_barrier_get, module)?)?;
    module.add_function(wrap_pyfunction!(named_barrier_is_available, module)?)?;
    module.add_function(wrap_pyfunction!(named_barrier_consume, module)?)?;
    module.add_function(wrap_pyfunction!(named_barrier_finish, module)?)?;
    Ok(())
}
