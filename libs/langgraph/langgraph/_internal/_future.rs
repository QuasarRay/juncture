use pyo3::{exceptions::PyAttributeError, prelude::*, types::PyModule, types::PyTuple};

#[pyfunction]
fn future_get_loop<'py>(py: Python<'py>, future: Bound<'py, PyAny>) -> PyResult<Py<PyAny>> {
    match future.getattr("get_loop") {
        Ok(get_loop) => Ok(get_loop.call0()?.unbind()),
        Err(error) if error.is_instance_of::<PyAttributeError>(py) => {
            Ok(future.getattr("_loop")?.unbind())
        }
        Err(error) => Err(error),
    }
}

fn construct_exception(
    py: Python<'_>,
    module: &str,
    name: &str,
    args: Bound<'_, PyTuple>,
) -> PyResult<Py<PyAny>> {
    Ok(PyModule::import(py, module)?
        .getattr(name)?
        .call1(args)?
        .unbind())
}

#[pyfunction]
fn future_convert_exception<'py>(
    py: Python<'py>,
    exception: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let concurrent_futures = PyModule::import(py, "concurrent.futures")?;
    let exception_type = exception.get_type();
    let args = exception.getattr("args")?.cast_into::<PyTuple>()?;

    if exception_type.is(concurrent_futures.getattr("CancelledError")?) {
        construct_exception(py, "asyncio", "CancelledError", args)
    } else if exception_type.is(concurrent_futures.getattr("TimeoutError")?) {
        construct_exception(py, "builtins", "TimeoutError", args)
    } else if exception_type.is(concurrent_futures.getattr("InvalidStateError")?) {
        construct_exception(py, "asyncio", "InvalidStateError", args)
    } else {
        Ok(exception.unbind())
    }
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(future_get_loop, module)?)?;
    module.add_function(wrap_pyfunction!(future_convert_exception, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::{future_convert_exception, future_get_loop};

    #[test]
    fn get_loop_calls_the_method_and_falls_back_only_when_the_attribute_is_missing() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"class Modern:\n    def get_loop(self): return 'modern'\nclass Legacy:\n    _loop = 'legacy'\nclass LegacyProperty:\n    @property\n    def get_loop(self): raise AttributeError('unavailable')\n    _loop = 'fallback'\nclass NonCallable:\n    get_loop = None\n",
                c"_future_loop_test.py",
                c"_future_loop_test",
            )?;
            assert_eq!(
                future_get_loop(py, values.getattr("Modern")?.call0()?)?
                    .bind(py)
                    .extract::<String>()?,
                "modern"
            );
            assert_eq!(
                future_get_loop(py, values.getattr("Legacy")?.call0()?)?
                    .bind(py)
                    .extract::<String>()?,
                "legacy"
            );
            assert_eq!(
                future_get_loop(py, values.getattr("LegacyProperty")?.call0()?)?
                    .bind(py)
                    .extract::<String>()?,
                "fallback"
            );
            let error = future_get_loop(py, values.getattr("NonCallable")?.call0()?)
                .expect_err("a non-callable get_loop must propagate its call error");
            assert!(error.is_instance_of::<pyo3::exceptions::PyTypeError>(py));
            Ok(())
        })
        .expect("future loop lookup should preserve the Python contract");
    }

    #[test]
    fn converts_only_exact_concurrent_future_exception_types_and_preserves_args() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"import asyncio, concurrent.futures\nsource_cancelled = concurrent.futures.CancelledError('cancelled', 7)\nsource_timeout = concurrent.futures.TimeoutError('late', 8)\nsource_invalid = concurrent.futures.InvalidStateError('bad state', 9)\nclass DerivedCancelled(concurrent.futures.CancelledError): pass\nderived = DerivedCancelled('derived')\ncustom = RuntimeError('custom')",
                c"_future_conversion_test.py",
                c"_future_conversion_test",
            )?;
            let asyncio = PyModule::import(py, "asyncio")?;
            let converted_cancelled =
                future_convert_exception(py, values.getattr("source_cancelled")?)?;
            assert!(converted_cancelled
                .bind(py)
                .get_type()
                .is(asyncio.getattr("CancelledError")?));
            assert_eq!(
                converted_cancelled
                    .bind(py)
                    .getattr("args")?
                    .str()?
                    .to_str()?,
                "('cancelled', 7)"
            );

            let converted_timeout =
                future_convert_exception(py, values.getattr("source_timeout")?)?;
            assert!(converted_timeout
                .bind(py)
                .get_type()
                .is(PyModule::import(py, "builtins")?.getattr("TimeoutError")?));
            assert_eq!(
                converted_timeout
                    .bind(py)
                    .getattr("args")?
                    .str()?
                    .to_str()?,
                "('late', 8)"
            );

            let converted_invalid =
                future_convert_exception(py, values.getattr("source_invalid")?)?;
            assert!(converted_invalid
                .bind(py)
                .get_type()
                .is(asyncio.getattr("InvalidStateError")?));
            assert_eq!(
                converted_invalid
                    .bind(py)
                    .getattr("args")?
                    .str()?
                    .to_str()?,
                "('bad state', 9)"
            );

            for name in ["derived", "custom"] {
                let source = values.getattr(name)?;
                let converted = future_convert_exception(py, source.clone())?;
                assert!(converted.bind(py).is(&source));
            }
            Ok(())
        })
        .expect("future exception conversion should preserve Python semantics");
    }
}
