use pyo3::{
    prelude::*,
    types::{PyAny, PyDict, PyList, PyTuple, PyType},
};

#[pyfunction]
fn config_has_explicit_checkpoint_coordinate<'py>(
    configurable: Bound<'py, PyAny>,
    coordinate_keys: Bound<'py, PyAny>,
) -> PyResult<bool> {
    for key in coordinate_keys.try_iter()? {
        let value = configurable.call_method1("get", (key?,))?;
        if value.is_none() {
            continue;
        }
        if value.is_instance_of::<PyDict>()
            || value.is_instance_of::<PyList>()
            || value.is_instance_of::<PyTuple>()
        {
            if value.len()? > 0 {
                return Ok(true);
            }
        } else {
            return Ok(true);
        }
    }
    Ok(false)
}

#[pyfunction]
fn config_merge_tags<'py>(
    base_tags: Option<Bound<'py, PyAny>>,
    new_tags: Bound<'py, PyAny>,
    inherited_tags: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let py = new_tags.py();
    let merged = PyList::empty(py);
    if let Some(base_tags) = base_tags {
        for tag in base_tags.try_iter()? {
            merged.append(tag?)?;
        }
    }
    for tag in new_tags.try_iter()? {
        let tag = tag?;
        if !inherited_tags
            .call_method1("__contains__", (&tag,))?
            .is_truthy()?
        {
            merged.append(tag)?;
        }
    }
    Ok(merged.into_any().unbind())
}

#[pyfunction]
fn config_merge_configurable<'py>(
    base: Option<Bound<'py, PyAny>>,
    new: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let merged = PyDict::new(new.py());
    if let Some(base) = base {
        merged.call_method1("update", (base,))?;
    }
    merged.call_method1("update", (new,))?;
    Ok(merged.into_any().unbind())
}

#[pyfunction]
fn config_merge_callback_lists<'py>(
    base: Bound<'py, PyAny>,
    new: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let merged = PyList::empty(new.py());
    for callback in base.try_iter()? {
        merged.append(callback?)?;
    }
    for callback in new.try_iter()? {
        merged.append(callback?)?;
    }
    Ok(merged.into_any().unbind())
}

#[pyfunction]
fn config_merge_callback_list_into_manager<'py>(
    base: Bound<'py, PyAny>,
    new: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let manager = new.call_method0("copy")?;
    let kwargs = PyDict::new(new.py());
    kwargs.set_item("inherit", true)?;
    for callback in base.try_iter()? {
        manager.call_method("add_handler", (callback?,), Some(&kwargs))?;
    }
    Ok(manager.unbind())
}

#[pyfunction]
fn config_merge_callback_manager_with_list<'py>(
    base: Bound<'py, PyAny>,
    new: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let manager = base.call_method0("copy")?;
    let kwargs = PyDict::new(new.py());
    kwargs.set_item("inherit", true)?;
    for callback in new.try_iter()? {
        manager.call_method("add_handler", (callback?,), Some(&kwargs))?;
    }
    Ok(manager.unbind())
}

#[pyfunction]
fn config_merge_callback_managers<'py>(
    base: Bound<'py, PyAny>,
    new: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    Ok(base.call_method1("merge", (new,))?.unbind())
}

fn extend_tags<'py>(list: &Bound<'py, PyList>, tags: &Bound<'py, PyAny>) -> PyResult<()> {
    for tag in tags.try_iter()? {
        list.append(tag?)?;
    }
    Ok(())
}

fn callback_manager_for_config<'py>(
    config: Bound<'py, PyAny>,
    tags: Option<Bound<'py, PyAny>>,
    callback_manager: Bound<'py, PyType>,
    tracing_metadata_defaults: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    let py = config.py();
    let config_tags = config.call_method1("get", ("tags",))?;
    let all_tags = if let Some(tags) = tags {
        let all_tags = PyList::empty(py);
        if !config_tags.is_none() {
            extend_tags(&all_tags, &config_tags)?;
        }
        extend_tags(&all_tags, &tags)?;
        all_tags.into_any()
    } else {
        config_tags
    };

    let callbacks = config.call_method1("get", ("callbacks",))?;
    if callbacks.is_truthy()? && callbacks.is_instance(&callback_manager)? {
        if all_tags.is_truthy()? {
            callbacks.call_method1("add_tags", (&all_tags,))?;
        }
        let metadata = config.call_method1("get", ("metadata",))?;
        if metadata.is_truthy()? {
            callbacks.call_method1("add_metadata", (&metadata,))?;
        }
        return Ok(callbacks.unbind());
    }

    let kwargs = PyDict::new(py);
    kwargs.set_item("inheritable_callbacks", callbacks)?;
    kwargs.set_item("inheritable_tags", all_tags)?;
    kwargs.set_item(
        "inheritable_metadata",
        config.call_method1("get", ("metadata",))?,
    )?;
    kwargs.set_item(
        "langsmith_inheritable_metadata",
        tracing_metadata_defaults.call1((&config,))?,
    )?;
    Ok(callback_manager
        .call_method("configure", (), Some(&kwargs))?
        .unbind())
}

#[pyfunction]
fn get_callback_manager_for_config<'py>(
    config: Bound<'py, PyAny>,
    tags: Option<Bound<'py, PyAny>>,
    callback_manager: Bound<'py, PyType>,
    tracing_metadata_defaults: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    callback_manager_for_config(config, tags, callback_manager, tracing_metadata_defaults)
}

#[pyfunction]
fn get_async_callback_manager_for_config<'py>(
    config: Bound<'py, PyAny>,
    tags: Option<Bound<'py, PyAny>>,
    async_callback_manager: Bound<'py, PyType>,
    tracing_metadata_defaults: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    callback_manager_for_config(
        config,
        tags,
        async_callback_manager,
        tracing_metadata_defaults,
    )
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(
        config_has_explicit_checkpoint_coordinate,
        module
    )?)?;
    module.add_function(wrap_pyfunction!(config_merge_tags, module)?)?;
    module.add_function(wrap_pyfunction!(config_merge_configurable, module)?)?;
    module.add_function(wrap_pyfunction!(config_merge_callback_lists, module)?)?;
    module.add_function(wrap_pyfunction!(
        config_merge_callback_list_into_manager,
        module
    )?)?;
    module.add_function(wrap_pyfunction!(
        config_merge_callback_manager_with_list,
        module
    )?)?;
    module.add_function(wrap_pyfunction!(config_merge_callback_managers, module)?)?;
    module.add_function(wrap_pyfunction!(get_callback_manager_for_config, module)?)?;
    module.add_function(wrap_pyfunction!(
        get_async_callback_manager_for_config,
        module
    )?)?;
    Ok(())
}
