use pyo3::{prelude::*, types::PyModule, types::PyTuple};

fn package_version(py: Python<'_>, package: &str) -> PyResult<String> {
    let metadata = PyModule::import(py, "importlib.metadata")?;
    match metadata.getattr("version")?.call1((package,)) {
        Ok(version) => version.extract::<String>(),
        Err(error) => {
            let package_not_found = metadata.getattr("PackageNotFoundError")?;
            let missing = error.is_instance(py, &package_not_found);
            if missing {
                Ok(String::new())
            } else {
                Err(error)
            }
        }
    }
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = module.py();
    let version = PyModule::new(py, "langgraph.version")?;
    version.setattr("__package__", "langgraph")?;
    version.add("__all__", PyTuple::new(py, ["__version__"])?)?;
    let package_version = package_version(py, "langgraph")?;
    version.setattr("__version__", package_version)?;
    module.add_submodule(&version)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule, types::PyTuple};

    use super::{package_version, register};

    #[test]
    fn version_module_matches_importlib_metadata_and_only_exports_version() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let parent = PyModule::new(py, "_langgraph_native")?;
            register(&parent)?;
            let version = parent.getattr("version")?;
            assert_eq!(
                version.getattr("__name__")?.extract::<String>()?,
                "langgraph.version"
            );
            assert_eq!(
                version.getattr("__package__")?.extract::<String>()?,
                "langgraph"
            );
            let exports = version.getattr("__all__")?.cast_into::<PyTuple>()?;
            assert_eq!(exports.len(), 1);
            assert_eq!(exports.get_item(0)?.extract::<String>()?, "__version__");
            assert_eq!(
                version.getattr("__version__")?.extract::<String>()?,
                package_version(py, "langgraph")?
            );
            assert!(!version.hasattr("metadata")?);
            Ok(())
        })
        .expect("the version module should match importlib.metadata behavior");
    }
}
