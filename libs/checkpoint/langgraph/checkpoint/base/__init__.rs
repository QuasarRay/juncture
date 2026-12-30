#![allow(dead_code)] // This module is also a standalone package root.

use pyo3::{
    exceptions::PyKeyError,
    prelude::*,
    types::{PyAny, PyDict, PyList, PyTuple},
};

#[path = "id.rs"]
mod id;

pub mod cache {
    pub mod base {
        include!("../../cache/base/__init__.rs");
    }

    pub mod memory {
        include!("../../cache/memory/__init__.rs");
    }
}

fn required_item<'py>(checkpoint: &Bound<'py, PyDict>, field: &str) -> PyResult<Bound<'py, PyAny>> {
    checkpoint
        .get_item(field)?
        .ok_or_else(|| PyKeyError::new_err(field.to_owned()))
}

/// Copies the checkpoint record with LangGraph's shallow-copy semantics.
#[pyfunction]
fn checkpoint_record_copy<'py>(
    py: Python<'py>,
    checkpoint: Bound<'py, PyDict>,
) -> PyResult<Bound<'py, PyDict>> {
    let copied = PyDict::new(py);
    for field in ["v", "ts", "id"] {
        copied.set_item(field, required_item(&checkpoint, field)?)?;
    }

    for field in ["channel_values", "channel_versions"] {
        let value = required_item(&checkpoint, field)?;
        copied.set_item(field, value.call_method0("copy")?)?;
    }

    let versions_seen = required_item(&checkpoint, "versions_seen")?;
    let copied_versions_seen = PyDict::new(py);
    for item in versions_seen.call_method0("items")?.try_iter()? {
        let item = item?;
        let pair = item.cast::<PyTuple>()?;
        let node = pair.get_item(0)?;
        let versions = pair.get_item(1)?;
        copied_versions_seen.set_item(node, versions.call_method0("copy")?)?;
    }
    copied.set_item("versions_seen", copied_versions_seen)?;

    let default_pending_sends = PyList::empty(py);
    let pending_sends = checkpoint.call_method1("get", ("pending_sends", default_pending_sends))?;
    copied.set_item("pending_sends", pending_sends.call_method0("copy")?)?;
    copied.set_item(
        "updated_channels",
        checkpoint.call_method1("get", ("updated_channels", py.None()))?,
    )?;

    Ok(copied)
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(checkpoint_record_copy, module)?)?;
    id::register(module)?;
    Ok(())
}
