use pyo3::{
    exceptions::{PyAssertionError, PyAttributeError, PyTypeError},
    prelude::*,
    types::{PyCFunction, PyDict, PyModule, PyTuple},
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

#[pyfunction]
fn future_chain<'py>(
    py: Python<'py>,
    source: Bound<'py, PyAny>,
    destination: Bound<'py, PyAny>,
) -> PyResult<()> {
    let asyncio = PyModule::import(py, "asyncio")?;
    let source_is_asyncio = asyncio
        .getattr("isfuture")?
        .call1((source.clone(),))?
        .is_truthy()?;
    let concurrent_futures = PyModule::import(py, "concurrent.futures")?;
    let concurrent_future = concurrent_futures.getattr("Future")?;
    if !source_is_asyncio && !source.is_instance(&concurrent_future)? {
        return Err(PyTypeError::new_err(
            "A future is required for source argument",
        ));
    }

    let destination_is_asyncio = asyncio
        .getattr("isfuture")?
        .call1((destination.clone(),))?
        .is_truthy()?;
    if !destination_is_asyncio && !destination.is_instance(&concurrent_future)? {
        return Err(PyTypeError::new_err(
            "A future is required for destination argument",
        ));
    }

    let source_loop = if source_is_asyncio {
        Some(future_get_loop(py, source.clone())?)
    } else {
        None
    };
    let destination_loop = if destination_is_asyncio {
        Some(future_get_loop(py, destination.clone())?)
    } else {
        None
    };
    let asyncio: Py<PyAny> = asyncio.into_any().unbind();

    let asyncio_for_set_state = asyncio.clone_ref(py);
    let set_state = PyCFunction::new_closure(
        py,
        Some(c"_future_set_state"),
        None,
        move |arguments: &Bound<'_, PyTuple>,
              _kwargs: Option<&Bound<'_, PyDict>>|
              -> PyResult<()> {
            let py = arguments.py();
            let future = arguments.get_item(0)?;
            let other = arguments.get_item(1)?;
            let is_asyncio_future = asyncio_for_set_state
                .bind(py)
                .getattr("isfuture")?
                .call1((future.clone(),))?
                .is_truthy()?;
            if is_asyncio_future {
                future_copy_state(py, other, future)?;
            } else {
                future_set_concurrent_state(py, future, other)?;
            }
            Ok(())
        },
    )?;
    let set_state: Py<PyAny> = set_state.into_any().unbind();

    let source_for_check = source.clone().unbind();
    let source_loop_for_check = source_loop.as_ref().map(|value| value.clone_ref(py));
    let destination_loop_for_check = destination_loop.as_ref().map(|value| value.clone_ref(py));
    let check_cancel = PyCFunction::new_closure(
        py,
        Some(c"_future_check_cancel"),
        None,
        move |arguments: &Bound<'_, PyTuple>,
              _kwargs: Option<&Bound<'_, PyDict>>|
              -> PyResult<()> {
            let py = arguments.py();
            let destination = arguments.get_item(0)?;
            if destination.call_method0("cancelled")?.is_truthy()? {
                let same_loop = source_loop_for_check
                    .as_ref()
                    .zip(destination_loop_for_check.as_ref())
                    .is_some_and(|(source_loop, destination_loop)| {
                        source_loop.bind(py).is(destination_loop.bind(py))
                    });
                if source_loop_for_check.is_none() || same_loop {
                    source_for_check.bind(py).call_method0("cancel")?;
                } else if let Some(source_loop) = source_loop_for_check.as_ref() {
                    let cancel = source_for_check.bind(py).getattr("cancel")?;
                    source_loop
                        .bind(py)
                        .call_method1("call_soon_threadsafe", (cancel,))?;
                }
            }
            Ok(())
        },
    )?;
    let check_cancel: Py<PyAny> = check_cancel.into_any().unbind();

    let destination_for_state = destination.clone().unbind();
    let destination_loop_for_state = destination_loop.as_ref().map(|value| value.clone_ref(py));
    let source_loop_for_state = source_loop.as_ref().map(|value| value.clone_ref(py));
    let set_state_for_call = set_state.clone_ref(py);
    let call_set_state = PyCFunction::new_closure(
        py,
        Some(c"_future_call_set_state"),
        None,
        move |arguments: &Bound<'_, PyTuple>,
              _kwargs: Option<&Bound<'_, PyDict>>|
              -> PyResult<()> {
            let py = arguments.py();
            let source = arguments.get_item(0)?;
            let destination = destination_for_state.bind(py);
            if destination.call_method0("cancelled")?.is_truthy()?
                && let Some(destination_loop) = destination_loop_for_state.as_ref()
                && destination_loop
                    .bind(py)
                    .call_method0("is_closed")?
                    .is_truthy()?
            {
                return Ok(());
            }

            let same_loop = source_loop_for_state
                .as_ref()
                .zip(destination_loop_for_state.as_ref())
                .is_some_and(|(source_loop, destination_loop)| {
                    source_loop.bind(py).is(destination_loop.bind(py))
                });
            if destination_loop_for_state.is_none() || same_loop {
                set_state_for_call.bind(py).call1((destination, source))?;
            } else if let Some(destination_loop) = destination_loop_for_state.as_ref() {
                if destination_loop
                    .bind(py)
                    .call_method0("is_closed")?
                    .is_truthy()?
                {
                    return Ok(());
                }
                destination_loop.bind(py).call_method1(
                    "call_soon_threadsafe",
                    (set_state_for_call.bind(py), destination, source),
                )?;
            }
            Ok(())
        },
    )?;
    let call_set_state: Py<PyAny> = call_set_state.into_any().unbind();

    destination.call_method1("add_done_callback", (check_cancel.bind(py),))?;
    source.call_method1("add_done_callback", (call_set_state.bind(py),))?;
    Ok(())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(future_get_loop, module)?)?;
    module.add_function(wrap_pyfunction!(future_convert_exception, module)?)?;
    module.add_function(wrap_pyfunction!(future_set_concurrent_state, module)?)?;
    module.add_function(wrap_pyfunction!(future_copy_state, module)?)?;
    module.add_function(wrap_pyfunction!(future_chain, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use pyo3::{
        exceptions::{PyAssertionError, PyTypeError},
        prelude::*,
        types::PyModule,
    };

    use super::{
        future_chain, future_convert_exception, future_copy_state, future_get_loop,
        future_set_concurrent_state,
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

    #[test]
    fn chains_async_and_concurrent_futures_across_loops_and_cancellation() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let values = PyModule::from_code(
                py,
                c"import asyncio, concurrent.futures\nloop = asyncio.new_event_loop()\nsource_loop = asyncio.new_event_loop()\ndestination_loop = asyncio.new_event_loop()\nclosed_destination_loop = asyncio.new_event_loop()\nsame_source = loop.create_future()\nsame_destination = loop.create_future()\ncross_source = source_loop.create_future()\ncross_destination = destination_loop.create_future()\nconcurrent_source = concurrent.futures.Future()\nconcurrent_destination = destination_loop.create_future()\ncancel_source = source_loop.create_future()\ncancel_destination = destination_loop.create_future()\nclosed_source = source_loop.create_future()\nclosed_destination = closed_destination_loop.create_future()\ninvalid = object()\ndef drain(event_loop):\n    event_loop.run_until_complete(asyncio.sleep(0))",
                c"_future_chain_test.py",
                c"_future_chain_test",
            )?;

            future_chain(
                py,
                values.getattr("same_source")?,
                values.getattr("same_destination")?,
            )?;
            future_chain(
                py,
                values.getattr("cross_source")?,
                values.getattr("cross_destination")?,
            )?;
            future_chain(
                py,
                values.getattr("concurrent_source")?,
                values.getattr("concurrent_destination")?,
            )?;
            future_chain(
                py,
                values.getattr("cancel_source")?,
                values.getattr("cancel_destination")?,
            )?;
            future_chain(
                py,
                values.getattr("closed_source")?,
                values.getattr("closed_destination")?,
            )?;

            let invalid_source = future_chain(
                py,
                values.getattr("invalid")?,
                values.getattr("same_destination")?,
            )
            .expect_err("a non-future source must be rejected");
            assert!(invalid_source.is_instance_of::<PyTypeError>(py));
            assert_eq!(
                invalid_source.value(py).str()?.to_str()?,
                "A future is required for source argument"
            );
            let invalid_destination = future_chain(
                py,
                values.getattr("same_source")?,
                values.getattr("invalid")?,
            )
            .expect_err("a non-future destination must be rejected");
            assert!(invalid_destination.is_instance_of::<PyTypeError>(py));
            assert_eq!(
                invalid_destination.value(py).str()?.to_str()?,
                "A future is required for destination argument"
            );

            values
                .getattr("same_source")?
                .call_method1("set_result", ("same loop",))?;
            values
                .getattr("cross_source")?
                .call_method1("set_result", ("cross loop",))?;
            values
                .getattr("concurrent_source")?
                .call_method1("set_result", ("concurrent to asyncio",))?;
            values
                .getattr("cancel_destination")?
                .call_method0("cancel")?;
            values
                .getattr("closed_destination_loop")?
                .call_method0("close")?;
            values
                .getattr("closed_source")?
                .call_method1("set_result", ("closed destination",))?;

            let drain = values.getattr("drain")?;
            drain.call1((values.getattr("loop")?,))?;
            drain.call1((values.getattr("source_loop")?,))?;
            drain.call1((values.getattr("destination_loop")?,))?;
            drain.call1((values.getattr("source_loop")?,))?;
            drain.call1((values.getattr("destination_loop")?,))?;
            assert_eq!(
                values
                    .getattr("same_destination")?
                    .call_method0("result")?
                    .extract::<String>()?,
                "same loop"
            );
            assert_eq!(
                values
                    .getattr("cross_destination")?
                    .call_method0("result")?
                    .extract::<String>()?,
                "cross loop"
            );
            assert_eq!(
                values
                    .getattr("concurrent_destination")?
                    .call_method0("result")?
                    .extract::<String>()?,
                "concurrent to asyncio"
            );
            assert!(values
                .getattr("cancel_source")?
                .call_method0("cancelled")?
                .is_truthy()?);
            assert!(!values
                .getattr("closed_destination")?
                .call_method0("done")?
                .is_truthy()?);
            for name in ["loop", "source_loop", "destination_loop"] {
                values.getattr(name)?.call_method0("close")?;
            }
            Ok(())
        })
        .expect("future chaining should preserve asyncio and concurrent future behavior");
    }
}
