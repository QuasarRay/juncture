use std::collections::{HashMap, HashSet};

use pyo3::{
    prelude::*,
    types::{PyAny, PyList, PyType},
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

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(add_messages_merge, module)?)?;
    Ok(())
}
