use pyo3::{prelude::*, types::PyBool, types::PyModule};

#[pyfunction]
fn errors_create_error_message(
    py: Python<'_>,
    message: Bound<'_, PyAny>,
    error_code: Bound<'_, PyAny>,
) -> PyResult<String> {
    let format = py.import("builtins")?.getattr("format")?;
    let message = format.call1((&message, ""))?.extract::<String>()?;
    let value = error_code.getattr("value")?;
    let error_code = format.call1((&value, ""))?.extract::<String>()?;
    Ok(format!(
        "{message}\nFor troubleshooting, visit: https://docs.langchain.com/oss/python/langgraph/errors/{error_code}"
    ))
}

#[pyfunction]
fn errors_mark_invalid_resume(error: Bound<'_, PyAny>) -> PyResult<()> {
    error.setattr("_langgraph_invalid_resume", true)
}

#[pyfunction]
fn errors_is_invalid_resume<'py>(error: Bound<'py, PyAny>) -> PyResult<bool> {
    let py = error.py();
    let marker = py.import("builtins")?.getattr("getattr")?.call1((
        &error,
        "_langgraph_invalid_resume",
        false,
    ))?;
    Ok(marker.is(PyBool::new(py, true)))
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(errors_create_error_message, module)?)?;
    module.add_function(wrap_pyfunction!(errors_mark_invalid_resume, module)?)?;
    module.add_function(wrap_pyfunction!(errors_is_invalid_resume, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::{
        errors_create_error_message, errors_is_invalid_resume, errors_mark_invalid_resume,
    };

    #[test]
    fn invalid_resume_marker_requires_the_true_singleton() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"class Error(Exception): pass\nclass EqualMarker:\n    def __eq__(self, other): return True\nplain = Error()\nmarked = Error()\nmarked._langgraph_invalid_resume = True\ninteger = Error()\ninteger._langgraph_invalid_resume = 1\nequal = Error()\nequal._langgraph_invalid_resume = EqualMarker()",
                c"errors_invalid_resume_test.py",
                c"errors_invalid_resume_test",
            )?;

            assert!(!errors_is_invalid_resume(values.getattr("plain")?)?);
            assert!(errors_is_invalid_resume(values.getattr("marked")?)?);
            assert!(!errors_is_invalid_resume(values.getattr("integer")?)?);
            assert!(!errors_is_invalid_resume(values.getattr("equal")?)?);

            let newly_marked = values.getattr("plain")?;
            errors_mark_invalid_resume(newly_marked.clone())?;
            assert!(errors_is_invalid_resume(newly_marked)?);
            Ok(())
        })
        .expect("invalid-resume marker should require the Python True singleton");
    }

    #[test]
    fn error_message_uses_python_formatting_and_the_canonical_troubleshooting_url() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"class ErrorCode: value = 'INVALID_GRAPH_NODE_RETURN_VALUE'\nclass Message:\n    def __format__(self, spec):\n        assert spec == ''\n        return 'formatted message'\nclass MissingCode: pass\nerror_code = ErrorCode()\nmessage = Message()\nmissing_code = MissingCode()",
                c"errors_message_test.py",
                c"errors_message_test",
            )?;

            let message = errors_create_error_message(
                py,
                values.getattr("message")?,
                values.getattr("error_code")?,
            )?;
            assert_eq!(
                message,
                "formatted message\nFor troubleshooting, visit: https://docs.langchain.com/oss/python/langgraph/errors/INVALID_GRAPH_NODE_RETURN_VALUE"
            );

            let missing = errors_create_error_message(
                py,
                "message".into_pyobject(py)?.into_any(),
                values.getattr("missing_code")?,
            )
            .expect_err("missing .value must preserve the Python AttributeError");
            assert!(missing.is_instance_of::<pyo3::exceptions::PyAttributeError>(py));
            Ok(())
        })
        .expect("error message formatting should match its Python contract");
    }
}
