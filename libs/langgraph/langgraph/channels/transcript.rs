use pyo3::{
    prelude::*,
    types::{PyAny, PyDict, PyList, PyTuple},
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

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(transcript_first_change, module)?)?;
    module.add_function(wrap_pyfunction!(transcript_first_changed_in_place, module)?)?;
    Ok(())
}
