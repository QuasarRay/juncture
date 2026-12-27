use pyo3::{
    prelude::*,
    types::{PyAny, PyTuple, PyType},
};

#[path = "any_value.rs"]
mod any_value;
#[path = "base.rs"]
mod base;
#[path = "binop.rs"]
mod binop;
#[path = "../../../checkpoint/langgraph/cache/redis/__init__.rs"]
mod checkpoint_cache_redis;
#[path = "../../../checkpoint/langgraph/checkpoint/base/__init__.rs"]
mod checkpoint_record;
#[path = "../../../checkpoint/langgraph/checkpoint/serde/jsonplus.rs"]
mod checkpoint_serde;
#[path = "../_internal/_config.rs"]
mod config;
#[path = "delta.rs"]
mod delta;
#[path = "ephemeral_value.rs"]
mod ephemeral_value;
#[path = "../graph/message.rs"]
mod message;
#[path = "named_barrier_value.rs"]
mod named_barrier_value;
#[path = "../_internal/_runnable.rs"]
mod runnable;
#[path = "../graph/state.rs"]
mod state;
#[path = "topic.rs"]
mod topic;
#[path = "transcript.rs"]
mod transcript;
#[path = "untracked_value.rs"]
mod untracked_value;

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
    base::register(module)?;
    ephemeral_value::register(module)?;
    untracked_value::register(module)?;
    topic::register(module)?;
    transcript::register(module)?;
    binop::register(module)?;
    named_barrier_value::register(module)?;
    any_value::register(module)?;
    delta::register(module)?;
    message::register(module)?;
    state::register(module)?;
    config::register(module)?;
    runnable::register(module)?;
    checkpoint_serde::register(module)?;
    checkpoint_cache_redis::register(module)?;
    checkpoint_record::register(module)?;
    Ok(())
}
