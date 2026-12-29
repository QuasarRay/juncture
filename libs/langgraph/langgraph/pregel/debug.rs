use pyo3::{
    prelude::*,
    types::{PyDict, PyList},
};

fn is_multiple_channel_write(value: &Bound<'_, PyAny>) -> PyResult<bool> {
    let builtins = PyModule::import(value.py(), "builtins")?;
    if !value.is_instance(&builtins.getattr("dict")?)? {
        return Ok(false);
    }
    if !value
        .call_method1("__contains__", ("$writes",))?
        .is_truthy()?
    {
        return Ok(false);
    }
    let writes = value.get_item("$writes")?;
    writes.is_instance(&builtins.getattr("list")?)
}

#[pyfunction]
fn pregel_is_multiple_channel_write(value: Bound<'_, PyAny>) -> PyResult<bool> {
    is_multiple_channel_write(&value)
}

#[pyfunction]
fn pregel_map_task_result_writes(py: Python<'_>, writes: Bound<'_, PyAny>) -> PyResult<Py<PyAny>> {
    let result = PyDict::new(py);
    for entry in writes.try_iter()? {
        let (channel, value) = entry?.extract::<(Py<PyAny>, Py<PyAny>)>()?;
        let channel = channel.bind(py);
        let value = value.bind(py);

        if let Some(existing) = result.get_item(channel)?
            && !existing.is_none()
        {
            let channel_writes = if is_multiple_channel_write(&existing)? {
                existing.get_item("$writes")?
            } else {
                PyList::new(py, [existing])?.into_any()
            };
            channel_writes.call_method1("append", (value,))?;
            let grouped = PyDict::new(py);
            grouped.set_item("$writes", channel_writes)?;
            result.set_item(channel, grouped)?;
            continue;
        }

        result.set_item(channel, value)?;
    }
    Ok(result.into_any().unbind())
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(pregel_is_multiple_channel_write, module)?)?;
    module.add_function(wrap_pyfunction!(pregel_map_task_result_writes, module)?)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::{pregel_is_multiple_channel_write, pregel_map_task_result_writes, register};

    #[test]
    fn debug_write_helpers_match_python_grouping_and_mutation_rules() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let fixture = PyModule::from_code(
                py,
                c"writes = [('x', 1), ('x', 2), ('none', None), ('none', 3), ('existing', {'$writes': [7]}), ('existing', 8)]",
                c"debug.py",
                c"pregel_debug_tests",
            )?;

            let result = pregel_map_task_result_writes(py, fixture.getattr("writes")?)?;
            let expected = PyModule::from_code(
                py,
                c"expected = {'x': {'$writes': [1, 2]}, 'none': 3, 'existing': {'$writes': [7, 8]}}\nexpected_writes = [7, 8]",
                c"debug.py",
                c"pregel_debug_expected",
            )?;
            assert!(result.bind(py).eq(expected.getattr("expected")?)?);
            let seed = fixture.getattr("writes")?.get_item(4)?.get_item(1)?;
            assert!(seed
                .get_item("$writes")?
                .eq(expected.getattr("expected_writes")?)?);

            let ordinary = PyModule::from_code(
                py,
                c"value = {'$writes': ()}",
                c"debug.py",
                c"pregel_debug_ordinary",
            )?;
            assert!(!pregel_is_multiple_channel_write(ordinary.getattr("value")?)?);
            let grouped = PyModule::from_code(
                py,
                c"value = {'$writes': [1]}",
                c"debug.py",
                c"pregel_debug_grouped",
            )?;
            assert!(pregel_is_multiple_channel_write(grouped.getattr("value")?)?);
            let non_dict = PyModule::from_code(
                py,
                c"value = [('$writes', [1])]",
                c"debug.py",
                c"pregel_debug_non_dict",
            )?;
            assert!(!pregel_is_multiple_channel_write(non_dict.getattr("value")?)?);
            Ok(())
        })
        .expect("debug writes should preserve Python grouping and mutation behavior");
    }
}
