use pyo3::{
    prelude::*,
    types::{PyDict, PyList, PyModule, PyTuple},
};

#[pyfunction]
fn pregel_read_task_statuses<'py>(
    py: Python<'py>,
    pending_writes: Bound<'py, PyAny>,
    task_status: Bound<'py, PyAny>,
    null_task_id: Bound<'py, PyAny>,
    interrupt_channel: Bound<'py, PyAny>,
    error_channel: Bound<'py, PyAny>,
    control_writes: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let sequence = PyModule::import(py, "collections.abc")?.getattr("Sequence")?;
    let outputs = PyDict::new(py);
    let interrupts = PyDict::new(py);
    let errors = PyDict::new(py);

    for entry in pending_writes.try_iter()? {
        let (task_id, channel, value) = entry?.extract::<(Py<PyAny>, Py<PyAny>, Py<PyAny>)>()?;
        let task_id = task_id.bind(py);
        let channel = channel.bind(py);
        let value = value.bind(py);

        if task_id.eq(&null_task_id)? {
            continue;
        }

        if !outputs.contains(task_id)? {
            outputs.set_item(task_id, PyList::empty(py))?;
        }

        if channel.eq(&interrupt_channel)? {
            if !interrupts.contains(task_id)? {
                interrupts.set_item(task_id, PyList::empty(py))?;
            }
            let task_interrupts = interrupts.get_item(task_id)?.ok_or_else(|| {
                pyo3::exceptions::PyRuntimeError::new_err("missing interrupt list")
            })?;
            if value.is_instance(&sequence)? {
                for interrupt in value.try_iter()? {
                    task_interrupts.call_method1("append", (interrupt?,))?;
                }
            } else {
                task_interrupts.call_method1("append", (value,))?;
            }
        } else if channel.eq(&error_channel)? {
            if !errors.contains(task_id)? {
                errors.set_item(task_id, value)?;
            }
        } else if !control_writes.contains(channel)? {
            let task_output = outputs
                .get_item(task_id)?
                .ok_or_else(|| pyo3::exceptions::PyRuntimeError::new_err("missing output list"))?;
            let pair = PyTuple::new(py, [channel.clone(), value.clone()])?;
            task_output.call_method1("append", (pair,))?;
        }
    }

    let tuple = PyModule::import(py, "builtins")?.getattr("tuple")?;
    let statuses = PyDict::new(py);
    for (task_id, task_output) in outputs.iter() {
        let task_interrupts = match interrupts.get_item(&task_id)? {
            Some(values) => tuple.call1((values,))?,
            None => PyTuple::empty(py).into_any(),
        };
        let error = errors
            .get_item(&task_id)?
            .unwrap_or_else(|| py.None().into_bound(py));
        let kwargs = PyDict::new(py);
        kwargs.set_item("output", tuple.call1((task_output,))?)?;
        kwargs.set_item("interrupts", task_interrupts)?;
        kwargs.set_item("error", error)?;
        statuses.set_item(&task_id, task_status.call((), Some(&kwargs))?)?;
    }

    Ok(statuses.into_any().unbind())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(pregel_read_task_statuses, module)?)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::pregel_read_task_statuses;

    #[test]
    fn task_statuses_match_recorded_write_contract() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let fixture = PyModule::from_code(
                py,
                c"from dataclasses import dataclass\n@dataclass(frozen=True)\nclass TaskStatus:\n    output: tuple = ()\n    interrupts: tuple = ()\n    error: object = None\nNULL_TASK_ID = 'null'\nINTERRUPT = '__interrupt__'\nRESUME = '__resume__'\nERROR = '__error__'\nERROR_SOURCE_NODE = '__error_source_node__'\nNO_WRITES = '__no_writes__'\nCONTROL_WRITES = frozenset((ERROR, ERROR_SOURCE_NODE, INTERRUPT, RESUME))\na1 = object()\na2 = object()\nb = object()\nerror = ValueError('first')\nerror2 = ValueError('second')\nwrites = [('finished', INTERRUPT, (a1,)), ('finished', RESUME, ['yes']), ('finished', 'log', ['a:yes']), ('paused', INTERRUPT, (a2,)), ('paused', RESUME, ['one']), ('no_output', INTERRUPT, (b,)), ('no_output', RESUME, ['ok']), ('no_output', NO_WRITES, None), ('returned_none', '__return__', None), ('failed', ERROR, error), ('failed', ERROR, error2), (NULL_TASK_ID, RESUME, 'global')]\nexpected = {'finished': TaskStatus((('log', ['a:yes']),), (a1,), None), 'paused': TaskStatus((), (a2,), None), 'no_output': TaskStatus((('__no_writes__', None),), (b,), None), 'returned_none': TaskStatus((('__return__', None),), (), None), 'failed': TaskStatus((), (), error)}",
                c"task_status.py",
                c"task_status_test_fixture",
            )?;

            let result = pregel_read_task_statuses(
                py,
                fixture.getattr("writes")?,
                fixture.getattr("TaskStatus")?,
                fixture.getattr("NULL_TASK_ID")?,
                fixture.getattr("INTERRUPT")?,
                fixture.getattr("ERROR")?,
                fixture.getattr("CONTROL_WRITES")?,
            )?;
            assert!(result.bind(py).eq(fixture.getattr("expected")?)?);
            Ok(())
        })
        .expect("task status should follow the recorded write contract");
    }
}
