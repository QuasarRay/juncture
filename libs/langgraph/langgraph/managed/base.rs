use pyo3::{prelude::*, types::PyAny};

/// Checks a managed-value class with the source-visible Python contract.
#[pyfunction]
fn managed_is_value<'py>(
    value: Bound<'py, PyAny>,
    managed_value: Bound<'py, PyAny>,
) -> PyResult<bool> {
    let py = value.py();
    let inspect = PyModule::import(py, "inspect")?;
    if !inspect.getattr("isclass")?.call1((&value,))?.is_truthy()? {
        return Ok(false);
    }

    PyModule::import(py, "builtins")?
        .getattr("issubclass")?
        .call1((value, managed_value))?
        .is_truthy()
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(managed_is_value, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::managed_is_value;

    #[test]
    fn managed_value_check_matches_python_class_and_subclass_rules() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let definitions = PyModule::from_code(
                py,
                c"class ManagedValue: pass\nclass Concrete(ManagedValue): pass\ninstance = Concrete()",
                c"managed_values.py",
                c"managed_values",
            )?;
            let managed_value = definitions.getattr("ManagedValue")?;
            let concrete = definitions.getattr("Concrete")?;
            let instance = definitions.getattr("instance")?;

            assert!(managed_is_value(concrete, managed_value.clone())?);
            assert!(!managed_is_value(instance, managed_value)?);
            Ok(())
        })
        .expect("managed value checks should follow Python class semantics");
    }
}
