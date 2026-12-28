use pyo3::{prelude::*, types::PyModule};

const MODULE_DOC: &str = "Legacy utilities module, to be removed in v1.";

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let utils = PyModule::new(module.py(), "langgraph.utils")?;
    utils.setattr("__doc__", MODULE_DOC)?;
    module.add_submodule(&utils)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::{MODULE_DOC, register};

    #[test]
    fn legacy_utils_package_keeps_its_documentation_and_empty_surface() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let utils = extension.getattr("utils")?;
            assert_eq!(
                utils.getattr("__name__")?.extract::<String>()?,
                "langgraph.utils"
            );
            assert_eq!(utils.getattr("__doc__")?.extract::<String>()?, MODULE_DOC);
            assert!(utils.getattr("__all__").is_err());
            Ok(())
        })
        .expect("the legacy utility namespace should retain its docstring only");
    }
}
