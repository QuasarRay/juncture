use pyo3::{
    exceptions::{PyAssertionError, PyAttributeError},
    prelude::*,
    types::{PyModule, PyTuple},
};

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

#[pyfunction]
fn future_set_concurrent_state<'py>(
    py: Python<'py>,
    concurrent: Bound<'py, PyAny>,
    source: Bound<'py, PyAny>,
) -> PyResult<()> {
    if !source.getattr("done")?.call0()?.is_truthy()? {
        return Err(PyAssertionError::new_err(()));
    }
    if source.getattr("cancelled")?.call0()?.is_truthy()? {
        concurrent.call_method0("cancel")?;
    }
    if !concurrent
        .call_method0("set_running_or_notify_cancel")?
        .is_truthy()?
    {
        return Ok(());
    }
    let exception = source.call_method0("exception")?;
    if !exception.is_none() {
        let converted = future_convert_exception(py, exception)?;
        concurrent.call_method1("set_exception", (converted.bind(py),))?;
    } else {
        let result = source.call_method0("result")?;
        concurrent.call_method1("set_result", (result,))?;
    }
    Ok(())
}

#[pyfunction]
fn future_copy_state<'py>(
    py: Python<'py>,
    source: Bound<'py, PyAny>,
    destination: Bound<'py, PyAny>,
) -> PyResult<()> {
    if destination.getattr("done")?.call0()?.is_truthy()? {
        return Ok(());
    }
    if !source.getattr("done")?.call0()?.is_truthy()? {
        return Err(PyAssertionError::new_err(()));
    }
    if destination.getattr("cancelled")?.call0()?.is_truthy()? {
        return Ok(());
    }
    if source.getattr("cancelled")?.call0()?.is_truthy()? {
        destination.call_method0("cancel")?;
    } else {
        let exception = source.call_method0("exception")?;
        if !exception.is_none() {
            let converted = future_convert_exception(py, exception)?;
            destination.call_method1("set_exception", (converted.bind(py),))?;
        } else {
            let result = source.call_method0("result")?;
            destination.call_method1("set_result", (result,))?;
        }
    }
    Ok(())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(future_get_loop, module)?)?;
    module.add_function(wrap_pyfunction!(future_convert_exception, module)?)?;
    module.add_function(wrap_pyfunction!(future_set_concurrent_state, module)?)?;
    module.add_function(wrap_pyfunction!(future_copy_state, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{exceptions::PyAssertionError, prelude::*, types::PyModule};

    use super::{
        future_convert_exception, future_copy_state, future_get_loop, future_set_concurrent_state,
    };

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

    #[test]
    fn copies_completed_future_results_exceptions_and_cancellation_to_concurrent_future() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"import asyncio, concurrent.futures\nloop = asyncio.new_event_loop()\nsource_result = asyncio.Future(loop=loop)\nsource_result.set_result({'value': 7})\nsource_exception = asyncio.Future(loop=loop)\nsource_exception.set_exception(concurrent.futures.CancelledError('cancelled', 3))\nsource_cancelled = asyncio.Future(loop=loop)\nsource_cancelled.cancel()\nsource_pending = asyncio.Future(loop=loop)\ndestination_result = concurrent.futures.Future()\ndestination_exception = concurrent.futures.Future()\ndestination_cancelled = concurrent.futures.Future()\ndestination_cancelled.cancel()\ndestination_for_cancelled_source = concurrent.futures.Future()",
                c"_future_state_test.py",
                c"_future_state_test",
            )?;
            let destination_result = values.getattr("destination_result")?;
            future_set_concurrent_state(
                py,
                destination_result.clone(),
                values.getattr("source_result")?,
            )?;
            assert_eq!(
                destination_result
                    .call_method0("result")?
                    .get_item("value")?
                    .extract::<i64>()?,
                7
            );

            let destination_exception = values.getattr("destination_exception")?;
            future_set_concurrent_state(
                py,
                destination_exception.clone(),
                values.getattr("source_exception")?,
            )?;
            let converted = destination_exception.call_method0("exception")?;
            assert!(converted.get_type().is(PyModule::import(py, "asyncio")?.getattr("CancelledError")?));
            assert_eq!(
                converted.getattr("args")?.str()?.to_str()?,
                "('cancelled', 3)"
            );

            let destination_cancelled = values.getattr("destination_cancelled")?;
            future_set_concurrent_state(
                py,
                destination_cancelled.clone(),
                values.getattr("source_result")?,
            )?;
            assert!(destination_cancelled.call_method0("cancelled")?.is_truthy()?);

            let destination_for_cancelled_source =
                values.getattr("destination_for_cancelled_source")?;
            future_set_concurrent_state(
                py,
                destination_for_cancelled_source.clone(),
                values.getattr("source_cancelled")?,
            )?;
            assert!(destination_for_cancelled_source
                .call_method0("cancelled")?
                .is_truthy()?);

            let error = future_set_concurrent_state(
                py,
                values.getattr("destination_for_cancelled_source")?,
                values.getattr("source_pending")?,
            )
            .expect_err("a pending source must trigger the source assertion");
            assert!(error.is_instance_of::<PyAssertionError>(py));
            Ok(())
        })
        .expect("concurrent future state copying should match Python semantics");
    }

    #[test]
    fn copies_async_future_results_exceptions_and_cancellation_with_python_shortcuts() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"import asyncio, concurrent.futures\nloop = asyncio.new_event_loop()\nsource_result = asyncio.Future(loop=loop)\nsource_result.set_result({'value': 11})\nsource_exception = asyncio.Future(loop=loop)\nsource_exception.set_exception(concurrent.futures.CancelledError('cancelled', 5))\nsource_cancelled = asyncio.Future(loop=loop)\nsource_cancelled.cancel()\nsource_pending = asyncio.Future(loop=loop)\ndestination_result = asyncio.Future(loop=loop)\ndestination_exception = asyncio.Future(loop=loop)\ndestination_cancelled = asyncio.Future(loop=loop)\ndestination_cancelled.cancel()\ndestination_done = asyncio.Future(loop=loop)\ndestination_done.set_result('keep')\ndestination_pending = asyncio.Future(loop=loop)\ndestination_assertion_pending = asyncio.Future(loop=loop)",
                c"_future_copy_state_test.py",
                c"_future_copy_state_test",
            )?;

            let destination_result = values.getattr("destination_result")?;
            future_copy_state(
                py,
                values.getattr("source_result")?,
                destination_result.clone(),
            )?;
            assert_eq!(
                destination_result
                    .call_method0("result")?
                    .get_item("value")?
                    .extract::<i64>()?,
                11
            );

            let destination_exception = values.getattr("destination_exception")?;
            future_copy_state(
                py,
                values.getattr("source_exception")?,
                destination_exception.clone(),
            )?;
            let converted = destination_exception.call_method0("exception")?;
            assert!(converted.get_type().is(PyModule::import(py, "asyncio")?.getattr("CancelledError")?));
            assert_eq!(
                converted.getattr("args")?.str()?.to_str()?,
                "('cancelled', 5)"
            );

            let destination_from_cancelled = values.getattr("destination_pending")?;
            future_copy_state(
                py,
                values.getattr("source_cancelled")?,
                destination_from_cancelled.clone(),
            )?;
            assert!(destination_from_cancelled
                .call_method0("cancelled")?
                .is_truthy()?);

            let destination_done = values.getattr("destination_done")?;
            future_copy_state(
                py,
                values.getattr("source_pending")?,
                destination_done.clone(),
            )?;
            assert_eq!(
                destination_done.call_method0("result")?.extract::<String>()?,
                "keep"
            );

            let destination_cancelled = values.getattr("destination_cancelled")?;
            future_copy_state(
                py,
                values.getattr("source_result")?,
                destination_cancelled.clone(),
            )?;
            assert!(destination_cancelled
                .call_method0("cancelled")?
                .is_truthy()?);

            let error = future_copy_state(
                py,
                values.getattr("source_pending")?,
                values.getattr("destination_assertion_pending")?,
            )
            .expect_err("a pending source and destination must trigger the assertion");
            assert!(error.is_instance_of::<PyAssertionError>(py));
            Ok(())
        })
        .expect("async future state copying should match Python semantics");
    }
}
