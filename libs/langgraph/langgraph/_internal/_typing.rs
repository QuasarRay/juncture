use std::sync::OnceLock;

use pyo3::{
    prelude::*,
    types::{PyAny, PyModule},
};

static MISSING: OnceLock<Py<PyAny>> = OnceLock::new();

pub(crate) fn missing(py: Python<'_>) -> PyResult<Py<PyAny>> {
    if let Some(missing) = MISSING.get() {
        return Ok(missing.clone_ref(py));
    }
    let value = PyModule::import(py, "builtins")?
        .getattr("object")?
        .call0()?
        .unbind();
    let _ = MISSING.set(value);
    Ok(MISSING
        .get()
        .expect("MISSING sentinel initialized")
        .clone_ref(py))
}

/// Checks the source-visible MISSING sentinel by object identity.
#[pyfunction]
fn is_missing(value: Bound<'_, PyAny>, missing: Bound<'_, PyAny>) -> bool {
    value.is(&missing)
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = module.py();
    let typing = PyModule::new(py, "langgraph._internal._typing")?;
    typing.add("MISSING", missing(py)?)?;
    module.add_submodule(&typing)?;
    module.add_function(wrap_pyfunction!(is_missing, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::is_missing;

    #[test]
    fn missing_check_uses_identity_for_values_and_unserializable_objects() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"MISSING = object()\nnone = None\nfalse = False\nzero = 0\npayload = b'payload'\nvalue = object()\nother = object()\nclass EqualObject:\n    def __eq__(self, other):\n        return True\nequal_value = EqualObject()",
                c"_typing.py",
                c"typing_identity_tests",
            )?;
            let missing = values.getattr("MISSING")?;
            assert!(is_missing(missing.clone(), missing.clone()));

            for name in ["none", "false", "zero", "payload", "value", "equal_value"] {
                assert!(!is_missing(values.getattr(name)?, missing.clone()));
            }

            let value = values.getattr("value")?;
            assert!(is_missing(value.clone(), value.clone()));
            assert!(!is_missing(value, values.getattr("other")?));
            Ok(())
        })
        .expect("MISSING checks should use Python object identity");
    }
}
