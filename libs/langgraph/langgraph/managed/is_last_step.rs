use pyo3::{prelude::*, types::PyAny};

/// Evaluates the upstream `IsLastStepManager.get` expression for a scratchpad.
#[pyfunction]
fn managed_is_last_step(scratchpad: Bound<'_, PyAny>) -> PyResult<Py<PyAny>> {
    let py = scratchpad.py();
    let step = scratchpad.getattr("step")?;
    let stop = scratchpad.getattr("stop")?;
    let operator = PyModule::import(py, "operator")?;
    let remaining = operator.getattr("sub")?.call1((stop, 1))?;
    Ok(operator.getattr("eq")?.call1((step, remaining))?.unbind())
}

/// Evaluates the upstream `RemainingStepsManager.get` expression for a scratchpad.
#[pyfunction]
fn managed_remaining_steps(scratchpad: Bound<'_, PyAny>) -> PyResult<Py<PyAny>> {
    let py = scratchpad.py();
    let stop = scratchpad.getattr("stop")?;
    let step = scratchpad.getattr("step")?;
    let operator = PyModule::import(py, "operator")?;
    Ok(operator.getattr("sub")?.call1((stop, step))?.unbind())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(managed_is_last_step, module)?)?;
    module.add_function(wrap_pyfunction!(managed_remaining_steps, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::{managed_is_last_step, managed_remaining_steps};

    #[test]
    fn managed_step_operations_match_python_integer_semantics() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let scratchpad = PyModule::new(py, "scratchpad")?;
            scratchpad.setattr("step", 8)?;
            scratchpad.setattr("stop", 9)?;

            let is_last = managed_is_last_step(scratchpad.as_any().clone())?;
            assert!(is_last.bind(py).extract::<bool>()?);
            let remaining = managed_remaining_steps(scratchpad.as_any().clone())?;
            assert_eq!(remaining.bind(py).extract::<i64>()?, 1);

            scratchpad.setattr("step", 2_i64.pow(60))?;
            scratchpad.setattr("stop", 2_i64.pow(60) + 1)?;
            let is_last = managed_is_last_step(scratchpad.as_any().clone())?;
            assert!(is_last.bind(py).extract::<bool>()?);
            let remaining = managed_remaining_steps(scratchpad.as_any().clone())?;
            assert_eq!(remaining.bind(py).extract::<i64>()?, 1);
            Ok(())
        })
        .expect("managed operations should preserve Python integer semantics");
    }
}
