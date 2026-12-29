use pyo3::{
    prelude::*,
    types::{PyAny, PyModule},
};
use xxhash_rust::xxh3::xxh3_128;

#[pyfunction]
fn types_interrupt_id<'py>(
    ns: &str,
    answered: Bound<'py, PyAny>,
    ns_sep: &str,
) -> PyResult<String> {
    let source = if answered.is_truthy()? {
        let format = PyModule::import(answered.py(), "builtins")?.getattr("format")?;
        let suffix = format.call1((answered, ""))?.extract::<String>()?;
        format!("{ns}{ns_sep}{suffix}")
    } else {
        ns.to_owned()
    };

    Ok(format!("{:032x}", xxh3_128(source.as_bytes())))
}

#[pyfunction]
fn types_validate_resume<'py>(
    py: Python<'py>,
    adapter: Bound<'py, PyAny>,
    value: Bound<'py, PyAny>,
    validation_error_type: Bound<'py, PyAny>,
    mark_invalid_resume: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    match adapter.call_method1("validate_python", (value,)) {
        Ok(result) => Ok(result.unbind()),
        Err(error) if error.is_instance(py, &validation_error_type) => {
            mark_invalid_resume.call1((error.value(py),))?;
            Err(error)
        }
        Err(error) => Err(error),
    }
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(types_interrupt_id, module)?)?;
    module.add_function(wrap_pyfunction!(types_validate_resume, module)?)
}

#[cfg(test)]
mod tests {
    use pyo3::prelude::*;

    use super::{types_interrupt_id, types_validate_resume};

    #[test]
    fn interrupt_id_uses_the_legacy_namespace_hash_without_answers() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let answered = 0_i64.into_pyobject(py)?.into_any();
            assert_eq!(
                types_interrupt_id("task:é", answered, "|")?,
                "430125ce1de6e84b7b3e34af47fcc8e3",
            );
            Ok(())
        })
        .expect("an unanswered interrupt should retain its legacy ID");
    }

    #[test]
    fn interrupt_id_includes_the_namespace_separator_and_answer_count() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let answered = 2_i64.into_pyobject(py)?.into_any();
            assert_eq!(
                types_interrupt_id("task:é", answered, "|")?,
                "b1af105f4fbddce42d509cf8cc576b28",
            );
            Ok(())
        })
        .expect("the answered count should identify the next interrupt");
    }

    #[test]
    fn resume_validation_preserves_results_and_marks_only_validation_errors() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let fixture = PyModule::from_code(
                py,
                c"class ValidationError(Exception): pass\nclass Adapter:\n    def validate_python(self, value):\n        if value == 'invalid':\n            raise ValidationError('bad resume')\n        if value == 'other':\n            raise ValueError('other error')\n        return ('accepted', value)\ndef mark(error):\n    error._langgraph_invalid_resume = True\nadapter = Adapter()\ndef mark_invalid_resume(error):\n    mark(error)",
                c"types_resume_validation_test.py",
                c"types_resume_validation_test",
            )?;
            let validation_error_type = fixture.getattr("ValidationError")?;
            let marker = fixture.getattr("mark_invalid_resume")?;

            let accepted = types_validate_resume(
                py,
                fixture.getattr("adapter")?,
                "valid".into_pyobject(py)?.into_any(),
                validation_error_type.clone(),
                marker.clone(),
            )?;
            let expected = PyModule::import(py, "builtins")?
                .getattr("tuple")?
                .call1((vec!["accepted", "valid"],))?;
            assert!(accepted.bind(py).eq(expected)?);

            let error = types_validate_resume(
                py,
                fixture.getattr("adapter")?,
                "invalid".into_pyobject(py)?.into_any(),
                validation_error_type.clone(),
                marker.clone(),
            )
            .expect_err("schema validation should preserve its original exception");
            assert!(error.is_instance(py, &validation_error_type));
            let value = error.value(py);
            assert_eq!(value.str()?.to_str()?, "bad resume");
            assert!(value
                .getattr("_langgraph_invalid_resume")?
                .is(pyo3::types::PyBool::new(py, true)));

            let unrelated = types_validate_resume(
                py,
                fixture.getattr("adapter")?,
                "other".into_pyobject(py)?.into_any(),
                validation_error_type,
                marker,
            )
            .expect_err("unrelated errors must propagate");
            assert!(unrelated.is_instance(py, &py.get_type::<pyo3::exceptions::PyValueError>()));
            assert!(!unrelated
                .value(py)
                .hasattr("_langgraph_invalid_resume")?);
            Ok(())
        })
        .expect("resume validation should preserve upstream exception behavior");
    }
}
