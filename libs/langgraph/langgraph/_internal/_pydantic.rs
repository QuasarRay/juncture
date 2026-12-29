use pyo3::{exceptions::PyAttributeError, prelude::*, types::PyModule};

/// Checks whether a class is a dataclass, Pydantic model, or supported TypedDict.
#[pyfunction]
fn internal_pydantic_is_supported(type_: Bound<'_, PyAny>) -> PyResult<bool> {
    let py = type_.py();
    let dataclasses = PyModule::import(py, "dataclasses")?;
    if dataclasses
        .getattr("is_dataclass")?
        .call1((&type_,))?
        .is_truthy()?
    {
        return Ok(true);
    }

    let builtins = PyModule::import(py, "builtins")?;
    if type_.is_instance(&builtins.getattr("type")?)?
        && builtins
            .getattr("issubclass")?
            .call1((
                &type_,
                PyModule::import(py, "pydantic")?.getattr("BaseModel")?,
            ))?
            .is_truthy()?
    {
        return Ok(true);
    }

    let orig_bases = match type_.getattr("__orig_bases__") {
        Ok(orig_bases) => orig_bases,
        Err(error) if error.is_instance_of::<PyAttributeError>(py) => return Ok(false),
        Err(error) => return Err(error),
    };
    let typed_dict_extensions = PyModule::import(py, "typing_extensions")?.getattr("TypedDict")?;
    let typed_dict = PyModule::import(py, "typing")?.getattr("TypedDict")?;
    let version = PyModule::import(py, "sys")?.getattr("version_info")?;
    let major = version.get_item(0)?.extract::<u8>()?;
    let minor = version.get_item(1)?.extract::<u8>()?;
    let supports_builtin_typed_dict = major > 3 || (major == 3 && minor >= 12);

    for base in orig_bases.try_iter()? {
        let base = base?;
        if base.is(&typed_dict_extensions) || (supports_builtin_typed_dict && base.is(&typed_dict))
        {
            return Ok(true);
        }
    }

    Ok(false)
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(internal_pydantic_is_supported, module)?)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::register;

    #[test]
    fn supported_schema_detection_matches_python_rules() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let fixture = PyModule::from_code(
                py,
                c"import dataclasses, typing, typing_extensions, pydantic\n@dataclasses.dataclass\nclass Data: value: int\nclass ExtensionTypedDict(typing_extensions.TypedDict): value: int\nclass BuiltinTypedDict(typing.TypedDict): value: int\nclass Plain: value: int\nclass Model(pydantic.BaseModel): value: int",
                c"_pydantic.py",
                c"pydantic_tests",
            )?;
            let check = extension.getattr("internal_pydantic_is_supported")?;
            for (name, expected) in [
                ("Data", true),
                ("ExtensionTypedDict", true),
                ("Plain", false),
                ("Model", true),
            ] {
                let result = check
                    .call1((fixture.getattr(name)?,))?
                    .extract::<bool>()?;
                assert_eq!(result, expected, "unexpected support for {name}");
            }

            let builtin_typed_dict = check
                .call1((fixture.getattr("BuiltinTypedDict")?,))?
                .extract::<bool>()?;
            let version = PyModule::import(py, "sys")?.getattr("version_info")?;
            let major = version.get_item(0)?.extract::<u8>()?;
            let minor = version.get_item(1)?.extract::<u8>()?;
            assert_eq!(
                builtin_typed_dict,
                major > 3 || (major == 3 && minor >= 12),
                "builtin TypedDict support must follow the Python version"
            );

            let dataclass_instance = fixture.getattr("Data")?.call1((1,))?;
            assert!(check
                .call1((dataclass_instance,))?
                .extract::<bool>()?);
            Ok(())
        })
        .expect("Pydantic schema support test failed");
    }
}
