use std::collections::{HashMap, HashSet};

use pyo3::{
    prelude::*,
    types::{PyAny, PyList, PyTuple, PyType},
};

fn message_id<'py>(
    message: &Bound<'py, PyAny>,
    uuid4: &Bound<'py, PyAny>,
    string_type: &Bound<'py, PyType>,
) -> PyResult<String> {
    let identifier = message.getattr("id")?;
    if identifier.is_none() {
        let generated = string_type.call1((uuid4.call0()?,))?;
        message.setattr("id", &generated)?;
        return generated.extract();
    }
    identifier.extract()
}

#[pyfunction]
fn add_messages_merge<'py>(
    left: Bound<'py, PyAny>,
    right: Bound<'py, PyAny>,
    remove_message: Bound<'py, PyType>,
    remove_all: Bound<'py, PyAny>,
    uuid4: Bound<'py, PyAny>,
    string_type: Bound<'py, PyType>,
    value_error: Bound<'py, PyType>,
) -> PyResult<Py<PyAny>> {
    let left = left.cast::<PyList>()?;
    let right = right.cast::<PyList>()?;
    let remove_all_id = remove_all.extract::<String>()?;
    let mut remove_all_index = None;

    for (index, message) in right.iter().enumerate() {
        let identifier = message_id(&message, &uuid4, &string_type)?;
        if message.is_instance(&remove_message)? && identifier == remove_all_id {
            remove_all_index = Some(index);
        }
    }

    if let Some(index) = remove_all_index {
        for message in left.iter() {
            message_id(&message, &uuid4, &string_type)?;
        }
        let result = PyList::empty(left.py());
        for message in right.iter().skip(index + 1) {
            result.append(message)?;
        }
        return Ok(result.into_any().unbind());
    }

    let merged = PyList::empty(left.py());
    let mut index = HashMap::with_capacity(left.len() + right.len());
    for message in left.iter() {
        let identifier = message_id(&message, &uuid4, &string_type)?;
        index.insert(identifier, merged.len());
        merged.append(message)?;
    }

    let mut ids_to_remove = HashSet::new();
    for message in right.iter() {
        let identifier = message_id(&message, &uuid4, &string_type)?;
        if let Some(existing_index) = index.get(&identifier).copied() {
            if message.is_instance(&remove_message)? {
                ids_to_remove.insert(identifier);
            } else {
                ids_to_remove.remove(&identifier);
                merged.set_item(existing_index, &message)?;
            }
        } else if message.is_instance(&remove_message)? {
            let error = format!(
                "Attempting to delete a message with an ID that doesn't exist ('{identifier}')"
            );
            return Err(PyErr::from_type(value_error.clone(), (error,)));
        } else {
            index.insert(identifier, merged.len());
            merged.append(message)?;
        }
    }

    if !ids_to_remove.is_empty() {
        let remaining = PyList::empty(left.py());
        for message in merged.iter() {
            let identifier = message_id(&message, &uuid4, &string_type)?;
            if !ids_to_remove.contains(&identifier) {
                remaining.append(message)?;
            }
        }
        return Ok(remaining.into_any().unbind());
    }

    Ok(merged.into_any().unbind())
}

fn is_remove_message<'py>(
    message: &Bound<'py, PyAny>,
    remove_message: &Bound<'py, PyType>,
) -> PyResult<bool> {
    message.is_instance(remove_message)
}

fn dict_get<'py>(
    dict: &Bound<'py, PyAny>,
    key: &Bound<'py, PyAny>,
) -> PyResult<Option<Bound<'py, PyAny>>> {
    let value = dict.call_method1("get", (key,))?;
    if value.is_none() {
        Ok(None)
    } else {
        Ok(Some(value))
    }
}

fn set_contains<'py>(set: &Bound<'py, PyAny>, value: &Bound<'py, PyAny>) -> PyResult<bool> {
    set.call_method1("__contains__", (value,))?.extract()
}

fn set_add<'py>(set: &Bound<'py, PyAny>, value: &Bound<'py, PyAny>) -> PyResult<()> {
    set.call_method1("add", (value,))?;
    Ok(())
}

fn set_discard<'py>(set: &Bound<'py, PyAny>, value: &Bound<'py, PyAny>) -> PyResult<()> {
    set.call_method1("discard", (value,))?;
    Ok(())
}

fn object_id<'py>(
    id_function: &Bound<'py, PyAny>,
    value: &Bound<'py, PyAny>,
) -> PyResult<Bound<'py, PyAny>> {
    id_function.call1((value,))
}

struct MessageContext<'py> {
    remove_message: Bound<'py, PyType>,
    remove_all: Bound<'py, PyAny>,
    uuid4: Bound<'py, PyAny>,
    string_type: Bound<'py, PyType>,
    value_error: Bound<'py, PyType>,
    coerce_to_messages: Bound<'py, PyAny>,
    id_function: Bound<'py, PyAny>,
}

fn right_matches_index<'py>(
    merged: &Bound<'py, PyList>,
    right: &Bound<'py, PyList>,
    index: &Bound<'py, PyAny>,
    obj_ids: &Bound<'py, PyAny>,
    context: &MessageContext<'py>,
) -> PyResult<bool> {
    let mut pending_new = HashSet::new();
    for message in right.iter() {
        let identifier = message_id(&message, &context.uuid4, &context.string_type)?;
        let index_key = identifier.as_str().into_pyobject(message.py())?.into_any();
        if let Some(existing_index) = dict_get(index, &index_key)? {
            let existing_index = existing_index.extract::<usize>()?;
            let existing_message = merged.get_item(existing_index)?;
            let existing_id = existing_message.getattr("id")?.extract::<String>()?;
            if existing_id != identifier {
                return Ok(false);
            }
        } else if is_remove_message(&message, &context.remove_message)? {
            if !pending_new.contains(&identifier) {
                return Ok(false);
            }
        } else {
            let identity = object_id(&context.id_function, &message)?;
            if set_contains(obj_ids, &identity)? {
                return Ok(false);
            }
            pending_new.insert(identifier);
        }
    }
    Ok(true)
}

fn apply_right_indexed<'py>(
    mut merged: Bound<'py, PyList>,
    right: &Bound<'py, PyList>,
    index: &Bound<'py, PyAny>,
    update_index: bool,
    obj_ids: Option<&Bound<'py, PyAny>>,
    context: &MessageContext<'py>,
) -> PyResult<Bound<'py, PyList>> {
    let mut ids_to_remove = HashSet::new();
    let mut min_removed_index = None;

    for message in right.iter() {
        let identifier = message_id(&message, &context.uuid4, &context.string_type)?;
        let index_key = identifier.as_str().into_pyobject(message.py())?.into_any();
        if let Some(existing_index) = dict_get(index, &index_key)? {
            let existing_index = existing_index.extract::<usize>()?;
            if is_remove_message(&message, &context.remove_message)? {
                ids_to_remove.insert(identifier);
                min_removed_index = Some(
                    min_removed_index
                        .map_or(existing_index, |current: usize| current.min(existing_index)),
                );
            } else {
                ids_to_remove.remove(&identifier);
                if let Some(obj_ids) = obj_ids {
                    let old = merged.get_item(existing_index)?;
                    if !old.is(&message) {
                        let identity = object_id(&context.id_function, &old)?;
                        set_discard(obj_ids, &identity)?;
                        let identity = object_id(&context.id_function, &message)?;
                        set_add(obj_ids, &identity)?;
                    }
                }
                merged.set_item(existing_index, &message)?;
            }
        } else if is_remove_message(&message, &context.remove_message)? {
            let error = format!(
                "Attempting to delete a message with an ID that doesn't exist ('{identifier}')"
            );
            return Err(PyErr::from_type(context.value_error.clone(), (error,)));
        } else {
            index.call_method1("__setitem__", (&index_key, merged.len()))?;
            merged.append(&message)?;
            if let Some(obj_ids) = obj_ids {
                let identity = object_id(&context.id_function, &message)?;
                set_add(obj_ids, &identity)?;
            }
        }
    }

    if !ids_to_remove.is_empty() {
        let remove_last = if update_index && ids_to_remove.len() == 1 {
            let last = merged.get_item(merged.len() - 1)?;
            let last_id = last.getattr("id")?.extract::<String>()?;
            ids_to_remove.contains(&last_id)
        } else {
            false
        };

        if remove_last {
            let removed = merged.call_method0("pop")?;
            let identifier = removed.getattr("id")?;
            index.call_method1("__delitem__", (&identifier,))?;
            if let Some(obj_ids) = obj_ids {
                let identity = object_id(&context.id_function, &removed)?;
                set_discard(obj_ids, &identity)?;
            }
        } else {
            if update_index {
                for identifier in &ids_to_remove {
                    let index_key = identifier.as_str().into_pyobject(merged.py())?.into_any();
                    let removed_index = index.call_method1("pop", (&index_key,))?;
                    if !removed_index.is_none()
                        && let Some(obj_ids) = obj_ids
                    {
                        let removed = merged.get_item(removed_index.extract::<usize>()?)?;
                        let identity = object_id(&context.id_function, &removed)?;
                        set_discard(obj_ids, &identity)?;
                    }
                }
            }

            let remaining = PyList::empty(merged.py());
            for message in merged.iter() {
                let identifier = message.getattr("id")?.extract::<String>()?;
                if !ids_to_remove.contains(&identifier) {
                    remaining.append(&message)?;
                }
            }
            merged = remaining;

            if update_index {
                let start = min_removed_index.unwrap_or(0);
                for position in start..merged.len() {
                    let message = merged.get_item(position)?;
                    let identifier = message.getattr("id")?;
                    index.call_method1("__setitem__", (&identifier, position))?;
                }
            }
        }
    }

    Ok(merged)
}

fn indexed_result<'py>(
    py: Python<'py>,
    merged: Bound<'py, PyAny>,
    index: Option<Bound<'py, PyAny>>,
    obj_ids: Option<Bound<'py, PyAny>>,
) -> PyResult<Py<PyAny>> {
    let none = py.None().into_bound(py);
    let index = index.unwrap_or_else(|| none.clone());
    let obj_ids = obj_ids.unwrap_or(none);
    Ok(PyTuple::new(py, [merged, index, obj_ids])?
        .into_any()
        .unbind())
}

#[pyfunction]
fn add_messages_indexed<'py>(
    left: Bound<'py, PyAny>,
    right: Bound<'py, PyList>,
    cached: Option<Bound<'py, PyAny>>,
    helpers: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let py = right.py();
    let helpers = helpers.cast::<PyTuple>()?;
    let context = MessageContext {
        remove_message: helpers.get_item(0)?.cast_into::<PyType>()?,
        remove_all: helpers.get_item(1)?,
        uuid4: helpers.get_item(2)?,
        string_type: helpers.get_item(3)?.cast_into::<PyType>()?,
        value_error: helpers.get_item(4)?.cast_into::<PyType>()?,
        coerce_to_messages: helpers.get_item(5)?,
        id_function: py.import("builtins")?.getattr("id")?,
    };
    let remove_all_id = context.remove_all.extract::<String>()?;
    let mut remove_all_index = None;
    for (position, message) in right.iter().enumerate() {
        let identifier = message_id(&message, &context.uuid4, &context.string_type)?;
        if is_remove_message(&message, &context.remove_message)? && identifier == remove_all_id {
            remove_all_index = Some(position);
        }
    }

    if let Some(cached) = cached {
        if let Some(position) = remove_all_index {
            let result = PyList::empty(py);
            for message in right.iter().skip(position + 1) {
                result.append(message)?;
            }
            return indexed_result(py, result.into_any(), None, None);
        }
        if right.is_empty() {
            return Ok(cached.unbind());
        }

        let cache = cached.cast::<PyTuple>()?;
        let merged = cache.get_item(0)?.cast_into::<PyList>()?;
        let index = cache.get_item(1)?;
        let obj_ids = cache.get_item(2)?;
        if right_matches_index(&merged, &right, &index, &obj_ids, &context)? {
            let merged =
                apply_right_indexed(merged, &right, &index, true, Some(&obj_ids), &context)?;
            return indexed_result(py, merged.into_any(), Some(index), Some(obj_ids));
        }
    }

    let left_list = if left.is_instance_of::<PyList>() {
        left
    } else {
        PyList::new(py, [left])?.into_any()
    };
    let left = context
        .coerce_to_messages
        .call1((left_list,))?
        .cast_into::<PyList>()?;

    if let Some(position) = remove_all_index {
        for message in left.iter() {
            let identifier = message.getattr("id")?;
            if identifier.is_none() {
                message_id(&message, &context.uuid4, &context.string_type)?;
            }
        }
        let result = PyList::empty(py);
        for message in right.iter().skip(position + 1) {
            result.append(message)?;
        }
        return indexed_result(py, result.into_any(), None, None);
    }

    let merged = PyList::empty(py);
    let index = py.import("builtins")?.getattr("dict")?.call0()?;
    for message in left.iter() {
        merged.append(&message)?;
    }
    for (position, message) in merged.iter().enumerate() {
        let identifier = message_id(&message, &context.uuid4, &context.string_type)?;
        let index_key = identifier.as_str().into_pyobject(py)?.into_any();
        index.call_method1("__setitem__", (&index_key, position))?;
    }
    let has_duplicates = index.call_method0("__len__")?.extract::<usize>()? < merged.len();
    let obj_ids = if has_duplicates {
        None
    } else {
        let obj_ids = py.import("builtins")?.getattr("set")?.call0()?;
        for message in merged.iter() {
            let identity = object_id(&context.id_function, &message)?;
            set_add(&obj_ids, &identity)?;
        }
        Some(obj_ids)
    };
    let merged = apply_right_indexed(
        merged,
        &right,
        &index,
        !has_duplicates,
        obj_ids.as_ref(),
        &context,
    )?;
    indexed_result(
        py,
        merged.into_any(),
        if has_duplicates { None } else { Some(index) },
        obj_ids,
    )
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(add_messages_merge, module)?)?;
    module.add_function(wrap_pyfunction!(add_messages_indexed, module)?)?;
    Ok(())
}
