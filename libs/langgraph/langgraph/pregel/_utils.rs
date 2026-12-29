use pyo3::{prelude::*, types::PyAny};

/// Checks the upstream xxh3 digest pattern without changing Python's regex semantics.
#[pyfunction]
fn pregel_is_xxh3_128_hexdigest(value: Bound<'_, PyAny>) -> PyResult<bool> {
    let py = value.py();
    let regex = PyModule::import(py, "re")?;
    regex
        .getattr("fullmatch")?
        .call1(("[0-9a-f]{32}", value))?
        .is_truthy()
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(pregel_is_xxh3_128_hexdigest, module)?)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::pregel_is_xxh3_128_hexdigest;

    #[test]
    fn xxh3_hex_digest_validation_matches_the_upstream_pattern() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let valid = [
                "00000000000000000000000000000000",
                "0123456789abcdef0123456789abcdef",
                "ffffffffffffffffffffffffffffffff",
            ];
            let invalid = [
                "",
                "0123456789abcdef0123456789abcde",
                "0123456789abcdef0123456789abcdef0",
                "0123456789abcdef0123456789abcdeg",
                "0123456789ABCDEF0123456789ABCDEF",
            ];

            for value in valid {
                assert!(pregel_is_xxh3_128_hexdigest(
                    value.into_pyobject(py)?.as_any().clone()
                )?);
            }
            for value in invalid {
                assert!(!pregel_is_xxh3_128_hexdigest(
                    value.into_pyobject(py)?.as_any().clone()
                )?);
            }

            let reference = PyModule::import(py, "re")?.getattr("fullmatch")?;
            let non_string = py.None().into_bound(py);
            let native_error = pregel_is_xxh3_128_hexdigest(non_string.clone()).unwrap_err();
            let reference_error = reference.call1(("[0-9a-f]{32}", non_string)).unwrap_err();
            let native_type = native_error.get_type(py);
            let reference_type = reference_error.get_type(py);
            assert!(native_type.is(&reference_type));
            Ok(())
        })
        .expect("digest checks should match Python regular-expression behavior");
    }
}
