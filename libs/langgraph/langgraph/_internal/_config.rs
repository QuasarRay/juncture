use pyo3::{
    prelude::*,
    types::{PyAny, PyDict, PyList, PyType},
};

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
    module.add_function(wrap_pyfunction!(get_callback_manager_for_config, module)?)?;
    module.add_function(wrap_pyfunction!(
        get_async_callback_manager_for_config,
        module
    )?)?;
    Ok(())
}
