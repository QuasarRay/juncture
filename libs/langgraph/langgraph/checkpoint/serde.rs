use pyo3::{prelude::*, types::PyBytes};

/// Encodes the standalone None value using LangGraph's typed tag.
#[pyfunction]
fn checkpoint_serde_dump_null<'py>(py: Python<'py>) -> (String, Bound<'py, PyBytes>) {
    ("null".to_owned(), PyBytes::new(py, &[]))
}

/// Decodes the standalone None tag. The upstream format ignores its payload.
#[pyfunction]
fn checkpoint_serde_load_null(py: Python<'_>, _data: Bound<'_, PyAny>) -> Py<PyAny> {
    py.None()
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(checkpoint_serde_dump_null, module)?)?;
    module.add_function(wrap_pyfunction!(checkpoint_serde_load_null, module)?)?;
    Ok(())
}
