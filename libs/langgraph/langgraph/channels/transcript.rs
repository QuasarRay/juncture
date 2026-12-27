use pyo3::{
    exceptions::{PyException, PyValueError},
    prelude::*,
    types::{PyAny, PyBool, PyDict, PyList, PyTuple, PyType},
};
use std::collections::HashSet;

#[pyfunction]
fn transcript_first_change<'py>(
    old: Bound<'py, PyAny>,
    new: Bound<'py, PyAny>,
    is_identical: Bound<'py, PyAny>,
    differs: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let old = old.cast::<PyList>()?;
    let new = new.cast::<PyList>()?;
    let py = old.py();
    let resent = PyList::empty(py);
    let shared_len = old.len().min(new.len());

    for index in 0..shared_len {
        let before = old.get_item(index)?;
        let after = new.get_item(index)?;
        let same: bool = is_identical.call1((&before, &after))?.extract()?;
        if same {
            continue;
        }

        let changed: bool = differs.call1((&before, &after))?.extract()?;
        if changed {
            let first_change = Some(index).into_pyobject(py)?.into_any();
            return Ok(PyTuple::new(py, [first_change, resent.into_any()])?
                .into_any()
                .unbind());
        }
        let index = index.into_pyobject(py)?.into_any();
        resent.append(PyTuple::new(
            py,
            [index, before.into_any(), after.into_any()],
        )?)?;
    }

    let first_change = if old.len() == new.len() {
        None
    } else {
        Some(shared_len)
    };
    let first_change = first_change.into_pyobject(py)?.into_any();
    Ok(PyTuple::new(py, [first_change, resent.into_any()])?
        .into_any()
        .unbind())
}

#[pyfunction]
fn transcript_first_changed_in_place<'py>(
    log: Bound<'py, PyAny>,
    copies: Bound<'py, PyAny>,
    written: Bound<'py, PyAny>,
    differs: Bound<'py, PyAny>,
    object_id: Bound<'py, PyAny>,
) -> PyResult<Option<usize>> {
    let log = log.cast::<PyList>()?;
    let copies = copies.cast::<PyDict>()?;
    let written = written.cast::<PyDict>()?;
    let mut changed = HashSet::new();

    for (key, message) in written.iter() {
        if copies.contains(&key)? {
            let key = key.extract::<usize>()?;
            let is_changed: bool = differs.call1((&message, &message))?.extract()?;
            if is_changed {
                changed.insert(key);
            }
        }
    }

    for index in 0..log.len() {
        let message = log.get_item(index)?;
        let key = object_id.call1((message,))?.extract::<usize>()?;
        if changed.contains(&key) {
            return Ok(Some(index));
        }
    }

    Ok(None)
}

#[pyfunction]
fn transcript_written<'py>(
    values: Bound<'py, PyAny>,
    get_overwrite: Bound<'py, PyAny>,
    list_type: Bound<'py, PyType>,
    object_id: Bound<'py, PyAny>,
) -> PyResult<Py<PyDict>> {
    let py = values.py();
    let written = PyDict::new(py);

    for value in values.try_iter()? {
        let value = value?;
        let overwrite_result = get_overwrite.call1((&value,))?;
        let overwrite = overwrite_result.cast::<PyTuple>()?;
        let is_overwrite: bool = overwrite.get_item(0)?.extract()?;
        let value = if is_overwrite {
            overwrite.get_item(1)?
        } else {
            value
        };

        if value.is_instance(&list_type)? {
            for message in value.try_iter()? {
                let message = message?;
                let key = object_id.call1((&message,))?;
                written.set_item(key, &message)?;
            }
        } else {
            let key = object_id.call1((&value,))?;
            written.set_item(key, &value)?;
        }
    }

    Ok(written.unbind())
}

#[pyfunction]
fn transcript_recorded<'py>(
    copies: Bound<'py, PyAny>,
    message: Bound<'py, PyAny>,
    object_id: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let copies = copies.cast::<PyDict>()?;
    let key = object_id.call1((&message,))?;
    let Some(recorded) = copies.get_item(&key)? else {
        return Ok(message.unbind());
    };
    let recorded = recorded.cast::<PyTuple>()?;
    Ok(recorded.get_item(1)?.unbind())
}

#[pyfunction]
fn transcript_differs<'py>(
    old: Bound<'py, PyAny>,
    new: Bound<'py, PyAny>,
    recorded: Bound<'py, PyAny>,
    getattr_fn: Bound<'py, PyAny>,
    not_equal: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let py = old.py();
    let before = recorded.call1((&old,))?;
    let before_id = before.getattr("id")?;
    let new_id = getattr_fn.call1((&new, "id", py.None()))?;
    let id_changed: bool = not_equal.call1((&before_id, &new_id))?.extract()?;
    if id_changed {
        return Ok(PyBool::new(py, true).to_owned().into_any().unbind());
    }

    match not_equal.call1((&before, &new)) {
        Ok(differs) => Ok(differs.unbind()),
        Err(error) if error.is_instance_of::<PyException>(py) => {
            Ok(PyBool::new(py, true).to_owned().into_any().unbind())
        }
        Err(error) => Err(error),
    }
}

#[pyfunction]
fn transcript_after_put<'py>(
    channel: Bound<'py, PyAny>,
    reference: Bound<'py, PyAny>,
    not_equal: Bound<'py, PyAny>,
) -> PyResult<()> {
    let py = channel.py();
    let log_value = channel.getattr("_log")?;
    let log = log_value.cast::<PyList>()?;
    let transcript_id = channel.getattr("_transcript_id")?;
    let head = log.len();
    let head_object = head.into_pyobject(py)?.into_any();
    let expected = PyTuple::new(py, [transcript_id.clone(), head_object])?;
    let pointer_changed: bool = not_equal.call1((&reference, &expected))?.extract()?;
    if pointer_changed {
        let key = channel.getattr("key")?.str()?.to_str()?.to_owned();
        let transcript_id = transcript_id.repr()?.to_str()?.to_owned();
        let reference = reference.str()?.to_str()?.to_owned();
        return Err(PyValueError::new_err(format!(
            "Channel '{key}' points at {transcript_id} through {head}, not at {reference}"
        )));
    }

    let referenced_id = reference.getattr("transcript_id")?;
    let saved_id = channel.getattr("_saved_id")?;
    let id_changed: bool = not_equal.call1((&referenced_id, &saved_id))?.extract()?;
    if id_changed {
        channel.setattr("_has_later_entries", false)?;
    }
    channel.setattr("_saved_id", reference.getattr("transcript_id")?)?;
    channel.setattr("_base", reference.getattr("head")?)?;
    Ok(())
}

#[pyfunction]
fn transcript_fork_plan<'py>(
    k: usize,
    base: usize,
    has_later_entries: Bound<'py, PyAny>,
    transcript_id: Bound<'py, PyAny>,
    saved_id: Bound<'py, PyAny>,
    less_than: Bound<'py, PyAny>,
    equal: Bound<'py, PyAny>,
) -> PyResult<(bool, Option<usize>)> {
    let moves_base: bool = less_than.call1((k, base))?.extract()?;
    let later_entry_conflict = if moves_base {
        false
    } else if has_later_entries.is_truthy()? {
        equal.call1((&transcript_id, &saved_id))?.extract()?
    } else {
        false
    };

    if moves_base || later_entry_conflict {
        Ok((true, Some(k.min(base))))
    } else {
        Ok((transcript_id.is_none(), None))
    }
}

#[pyfunction]
fn transcript_record<'py>(
    log: Bound<'py, PyAny>,
    copies: Bound<'py, PyAny>,
    new: Bound<'py, PyAny>,
    k: isize,
    resent: Bound<'py, PyAny>,
    written: Bound<'py, PyAny>,
    callbacks: Bound<'py, PyAny>,
) -> PyResult<Py<PyList>> {
    let log = log.cast::<PyList>()?;
    let copies = copies.cast::<PyDict>()?;
    let new = new.cast::<PyList>()?;
    let resent = resent.cast::<PyList>()?;
    let written = written.cast::<PyDict>()?;
    let callbacks = callbacks.cast::<PyTuple>()?;
    let recorded = callbacks.get_item(0)?;
    let deepcopy = callbacks.get_item(1)?;
    let object_id = callbacks.get_item(2)?;
    let py = log.py();
    let next_copies = PyDict::new(py);
    let dropped = PyList::empty(py);
    let log_start = slice_start(log.len(), k);
    let new_start = slice_start(new.len(), k);

    // Messages from the old suffix leave the copy index unless a resent equal
    // message below takes over their saved copy.
    for index in log_start..log.len() {
        dropped.append(log.get_item(index)?)?;
    }

    // Equal replacements before k keep the copy that was recorded for the
    // replaced message, so later in-place edits remain detectable.
    for item in resent.try_iter()? {
        let item = item?;
        let (index, replaced, message): (isize, Bound<'py, PyAny>, Bound<'py, PyAny>) =
            item.extract()?;
        if index >= k {
            continue;
        }

        let key = object_id.call1((&message,))?;
        let previous = recorded.call1((&replaced,))?;
        let entry = PyTuple::new(py, [&message, &previous])?;
        next_copies.set_item(&key, entry)?;
        dropped.append(replaced)?;
    }

    // Messages in the new suffix retain their old saved copy unless this update
    // wrote the message again; newly written messages get a fresh deep copy.
    for index in new_start..new.len() {
        let message = new.get_item(index)?;
        let key = object_id.call1((&message,))?;
        let keep_saved = !written.contains(&key)?;
        let saved = if keep_saved {
            copies.get_item(&key)?
        } else {
            None
        };
        let entry = match saved {
            Some(saved) if !saved.is_none() => saved,
            _ => {
                let snapshot = deepcopy.call1((&message,))?;
                PyTuple::new(py, [&message, &snapshot])?.into_any()
            }
        };
        next_copies.set_item(&key, &entry)?;
    }

    let next_log = PyList::empty(py);
    for index in 0..new.len() {
        next_log.append(new.get_item(index)?)?;
    }

    for item in dropped.try_iter()? {
        let message = item?;
        let key = object_id.call1((&message,))?;
        if copies.contains(&key)? {
            copies.del_item(&key)?;
        }
    }
    for (key, entry) in next_copies.iter() {
        copies.set_item(&key, &entry)?;
    }

    Ok(next_log.unbind())
}

fn slice_start(len: usize, index: isize) -> usize {
    if index < 0 {
        len.saturating_sub(index.unsigned_abs())
    } else {
        (index as usize).min(len)
    }
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(transcript_first_change, module)?)?;
    module.add_function(wrap_pyfunction!(transcript_first_changed_in_place, module)?)?;
    module.add_function(wrap_pyfunction!(transcript_written, module)?)?;
    module.add_function(wrap_pyfunction!(transcript_recorded, module)?)?;
    module.add_function(wrap_pyfunction!(transcript_differs, module)?)?;
    module.add_function(wrap_pyfunction!(transcript_after_put, module)?)?;
    module.add_function(wrap_pyfunction!(transcript_fork_plan, module)?)?;
    module.add_function(wrap_pyfunction!(transcript_record, module)?)?;
    Ok(())
}
