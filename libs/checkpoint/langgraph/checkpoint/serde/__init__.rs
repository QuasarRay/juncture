use pyo3::{prelude::*, types::PyModule};

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let serde = PyModule::new(module.py(), "langgraph.checkpoint.serde")?;
    module.add_submodule(&serde)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::register;

    #[test]
    fn checkpoint_serde_package_is_an_empty_namespace_owner() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let serde = extension.getattr("serde")?;
            assert_eq!(
                serde.getattr("__name__")?.extract::<String>()?,
                "langgraph.checkpoint.serde"
            );
            assert!(serde.getattr("__all__").is_err());
            Ok(())
        })
        .expect("the checkpoint serde parent module should export no names");
    }
}
