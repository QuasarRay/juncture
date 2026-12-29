use pyo3::{
    prelude::*,
    types::{PyAny, PyModule},
};
use xxhash_rust::xxh3::xxh3_128;

#[pyfunction]
fn types_interrupt_id<'py>(
    ns: &str,
    answered: Bound<'py, PyAny>,
    ns_sep: &str,
) -> PyResult<String> {
    let source = if answered.is_truthy()? {
        let format = PyModule::import(answered.py(), "builtins")?.getattr("format")?;
        let suffix = format.call1((answered, ""))?.extract::<String>()?;
        format!("{ns}{ns_sep}{suffix}")
    } else {
        ns.to_owned()
    };

    Ok(format!("{:032x}", xxh3_128(source.as_bytes())))
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(types_interrupt_id, module)?)
}

#[cfg(test)]
mod tests {
    use pyo3::prelude::*;

    use super::types_interrupt_id;

    #[test]
    fn interrupt_id_uses_the_legacy_namespace_hash_without_answers() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let answered = 0_i64.into_pyobject(py)?.into_any();
            assert_eq!(
                types_interrupt_id("task:é", answered, "|")?,
                "430125ce1de6e84b7b3e34af47fcc8e3",
            );
            Ok(())
        })
        .expect("an unanswered interrupt should retain its legacy ID");
    }

    #[test]
    fn interrupt_id_includes_the_namespace_separator_and_answer_count() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let answered = 2_i64.into_pyobject(py)?.into_any();
            assert_eq!(
                types_interrupt_id("task:é", answered, "|")?,
                "b1af105f4fbddce42d509cf8cc576b28",
            );
            Ok(())
        })
        .expect("the answered count should identify the next interrupt");
    }
}
