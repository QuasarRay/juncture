use pyo3::{prelude::*, types::PyModule};

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = module.py();
    let logging = PyModule::import(py, "logging")?;
    let logger_module = PyModule::new(py, "langgraph.pregel._log")?;
    logger_module.add("logging", logging.clone())?;
    logger_module.add(
        "logger",
        logging.getattr("getLogger")?.call1(("langgraph",))?,
    )?;
    module.add_submodule(&logger_module)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::register;

    #[test]
    fn logger_owner_exports_the_shared_langgraph_logger() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let parent = PyModule::new(py, "_langgraph_native")?;
            register(&parent)?;
            let logger_module = parent.getattr("_log")?;
            assert_eq!(
                logger_module.getattr("__name__")?.extract::<String>()?,
                "langgraph.pregel._log"
            );

            let logging = PyModule::import(py, "logging")?;
            assert!(logger_module.getattr("logging")?.is(&logging));
            let logger = logger_module.getattr("logger")?;
            assert_eq!(logger.getattr("name")?.extract::<String>()?, "langgraph");
            assert!(logger.is(&logging.getattr("getLogger")?.call1(("langgraph",))?));
            Ok(())
        })
        .expect("the logger module should match its pinned owner");
    }
}
