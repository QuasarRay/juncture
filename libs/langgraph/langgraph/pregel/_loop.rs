use pyo3::{
    prelude::*,
    types::{PyDict, PyModule, PyType},
};

fn sorted<'py>(py: Python<'py>, value: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
    PyModule::import(py, "builtins")?
        .getattr("sorted")?
        .call1((value,))
}

fn unknown_interrupt_error<'py>(
    py: Python<'py>,
    error_type: &Bound<'py, PyType>,
    message: &str,
    reason: &str,
    interrupt_ids: Option<&Bound<'py, PyAny>>,
    pending_ids: &Bound<'py, PyAny>,
) -> PyResult<PyErr> {
    let kwargs = PyDict::new(py);
    kwargs.set_item("reason", reason)?;
    if let Some(interrupt_ids) = interrupt_ids {
        kwargs.set_item("interrupt_ids", interrupt_ids)?;
    }
    kwargs.set_item("pending_ids", pending_ids)?;
    let exception = error_type.call((message,), Some(&kwargs))?;
    Ok(PyErr::from_value(exception))
}

#[pyfunction]
fn pregel_validate_strict_resume_map(
    py: Python<'_>,
    resume: Bound<'_, PyAny>,
    pending: Bound<'_, PyAny>,
    error_type: Bound<'_, PyType>,
) -> PyResult<()> {
    if resume.len()? == 0 {
        let pending_ids = sorted(py, &pending)?;
        return Err(unknown_interrupt_error(
            py,
            &error_type,
            "The resume map names no interrupt",
            "empty_map",
            None,
            &pending_ids,
        )?);
    }

    let keys = resume.call_method0("keys")?;
    let unknown = keys.call_method1("__sub__", (&pending,))?;
    let unknown = sorted(py, &unknown)?;
    if unknown.len()? > 0 {
        let first = unknown.get_item(0)?.extract::<String>()?;
        let pending_ids = sorted(py, &pending)?;
        return Err(unknown_interrupt_error(
            py,
            &error_type,
            &format!("Unknown or already-consumed interrupt: {first}"),
            "not_pending",
            Some(&unknown),
            &pending_ids,
        )?);
    }

    Ok(())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(pregel_validate_strict_resume_map, module)?)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::pregel_validate_strict_resume_map;

    fn fixture(py: Python<'_>) -> PyResult<Bound<'_, PyModule>> {
        PyModule::from_code(
            py,
            c"class UnknownInterruptError(Exception):\n    def __init__(self, message, *, reason, interrupt_ids=(), pending_ids=()):\n        super().__init__(message)\n        self.reason = reason\n        self.interrupt_ids = tuple(interrupt_ids)\n        self.pending_ids = tuple(pending_ids)\npending = {'00000000000000000000000000000002', '00000000000000000000000000000001'}\nvalid = '00000000000000000000000000000001'\nstale = 'ffffffffffffffffffffffffffffffff'",
            c"strict_resume_map_test.py",
            c"strict_resume_map_test",
        )
    }

    #[test]
    fn strict_resume_map_rejects_stale_id_before_accepting_valid_sibling() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = fixture(py)?;
            let resume = PyModule::import(py, "builtins")?
                .getattr("dict")?
                .call1((vec![
                    (values.getattr("valid")?, "answer"),
                    (values.getattr("stale")?, "stale answer"),
                ],))?;
            let error = pregel_validate_strict_resume_map(
                py,
                resume,
                values.getattr("pending")?,
                values.getattr("UnknownInterruptError")?.cast_into()?,
            )
            .expect_err("a stale key must invalidate the entire map");
            let value = error.value(py);
            assert_eq!(value.getattr("reason")?.extract::<String>()?, "not_pending");
            assert_eq!(
                value.getattr("interrupt_ids")?.extract::<Vec<String>>()?,
                vec!["ffffffffffffffffffffffffffffffff"]
            );
            assert_eq!(
                value.getattr("pending_ids")?.extract::<Vec<String>>()?,
                vec![
                    "00000000000000000000000000000001",
                    "00000000000000000000000000000002"
                ]
            );
            assert_eq!(
                value.str()?.to_str()?,
                "Unknown or already-consumed interrupt: ffffffffffffffffffffffffffffffff"
            );
            Ok(())
        })
        .expect("a stale id must reject a mixed map with the upstream error shape");
    }

    #[test]
    fn strict_resume_map_accepts_pending_subset_and_rejects_empty_map() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = fixture(py)?;
            let valid = PyModule::import(py, "builtins")?
                .getattr("dict")?
                .call1((vec![(values.getattr("valid")?, "answer")],))?;
            pregel_validate_strict_resume_map(
                py,
                valid,
                values.getattr("pending")?,
                values.getattr("UnknownInterruptError")?.cast_into()?,
            )?;

            let empty = PyModule::import(py, "builtins")?.getattr("dict")?.call0()?;
            let error = pregel_validate_strict_resume_map(
                py,
                empty,
                values.getattr("pending")?,
                values.getattr("UnknownInterruptError")?.cast_into()?,
            )
            .expect_err("an empty resume map must be refused");
            let value = error.value(py);
            assert_eq!(value.getattr("reason")?.extract::<String>()?, "empty_map");
            assert_eq!(
                value.getattr("pending_ids")?.extract::<Vec<String>>()?,
                vec![
                    "00000000000000000000000000000001",
                    "00000000000000000000000000000002"
                ]
            );
            Ok(())
        })
        .expect("strict resume map validation should preserve empty-map behavior");
    }
}
