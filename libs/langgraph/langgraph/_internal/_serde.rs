use pyo3::{exceptions::PyTypeError, prelude::*, types::PyModule};

fn seen_by_identity(
    py: Python<'_>,
    value: &Bound<'_, PyAny>,
    seen_ids: &Bound<'_, PyAny>,
) -> PyResult<bool> {
    let id = PyModule::import(py, "builtins")?
        .getattr("id")?
        .call1((value,))?;
    if seen_ids.call_method1("__contains__", (&id,))?.is_truthy()? {
        return Ok(true);
    }
    seen_ids.call_method1("add", (&id,))?;
    Ok(false)
}

/// Mirrors the schema walk's hashable-value and identity fallback check.
#[pyfunction]
fn internal_serde_already_seen(
    py: Python<'_>,
    value: Bound<'_, PyAny>,
    seen: Bound<'_, PyAny>,
    seen_ids: Bound<'_, PyAny>,
) -> PyResult<bool> {
    match seen.call_method1("__contains__", (&value,)) {
        Ok(is_seen) if is_seen.is_truthy()? => return Ok(true),
        Ok(_) => {}
        Err(error) if error.is_instance_of::<PyTypeError>(py) => {
            return seen_by_identity(py, &value, &seen_ids);
        }
        Err(error) => return Err(error),
    }

    match seen.call_method1("add", (&value,)) {
        Ok(_) => Ok(false),
        Err(error) if error.is_instance_of::<PyTypeError>(py) => {
            seen_by_identity(py, &value, &seen_ids)
        }
        Err(error) => Err(error),
    }
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(internal_serde_already_seen, module)?)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::register;

    #[test]
    fn schema_walk_seen_check_matches_hash_and_identity_rules() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let fixture = PyModule::from_code(
                py,
                c"hashable = (1, 2)\nunhashable = [1]\nunhashable_again = [1]",
                c"_serde.py",
                c"serde_seen_tests",
            )?;
            let check = extension.getattr("internal_serde_already_seen")?;
            let builtins = PyModule::import(py, "builtins")?;
            let seen = builtins.getattr("set")?.call0()?;
            let seen_ids = builtins.getattr("set")?.call0()?;

            let hashable = fixture.getattr("hashable")?;
            assert!(
                !check
                    .call1((&hashable, &seen, &seen_ids))?
                    .extract::<bool>()?
            );
            assert!(
                check
                    .call1((&hashable, &seen, &seen_ids))?
                    .extract::<bool>()?
            );

            let unhashable = fixture.getattr("unhashable")?;
            assert!(
                !check
                    .call1((&unhashable, &seen, &seen_ids))?
                    .extract::<bool>()?
            );
            assert!(
                check
                    .call1((&unhashable, &seen, &seen_ids))?
                    .extract::<bool>()?
            );
            let unhashable_again = fixture.getattr("unhashable_again")?;
            assert!(
                !check
                    .call1((&unhashable_again, &seen, &seen_ids))?
                    .extract::<bool>()?
            );
            Ok(())
        })
        .expect("schema walk seen checks should preserve Python set and identity rules");
    }
}
