use pyo3::{
    prelude::*,
    types::{PyByteArray, PyBytes},
};

/// Encodes the standalone None value using LangGraph's typed tag.
#[pyfunction]
fn checkpoint_serde_dump_null<'py>(py: Python<'py>) -> (String, Bound<'py, PyBytes>) {
    ("null".to_owned(), PyBytes::new(py, &[]))
}

/// Encodes standalone bytes without changing their type or payload.
#[pyfunction]
fn checkpoint_serde_dump_bytes<'py>(value: Bound<'py, PyBytes>) -> (String, Bound<'py, PyBytes>) {
    ("bytes".to_owned(), value)
}

/// Encodes standalone bytearray without changing its type or payload.
#[pyfunction]
fn checkpoint_serde_dump_bytearray<'py>(
    value: Bound<'py, PyByteArray>,
) -> (String, Bound<'py, PyByteArray>) {
    ("bytearray".to_owned(), value)
}

/// Decodes the standalone None tag. The upstream format ignores its payload.
#[pyfunction]
fn checkpoint_serde_load_null(py: Python<'_>, _data: Bound<'_, PyAny>) -> Py<PyAny> {
    py.None()
}

/// Decodes the standalone bytes tag without changing its type or payload.
#[pyfunction]
fn checkpoint_serde_load_bytes<'py>(data: Bound<'py, PyBytes>) -> Bound<'py, PyBytes> {
    data
}

/// Decodes the standalone bytearray tag into a fresh Python bytearray.
#[pyfunction]
fn checkpoint_serde_load_bytearray<'py>(
    py: Python<'py>,
    data: Bound<'py, PyAny>,
) -> PyResult<Bound<'py, PyByteArray>> {
    let bytes = data.extract::<Vec<u8>>()?;
    Ok(PyByteArray::new(py, &bytes))
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(checkpoint_serde_dump_null, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_load_null, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_dump_bytes, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_load_bytes, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_dump_bytearray, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_load_bytearray, module)?)?;
    Ok(())
}
