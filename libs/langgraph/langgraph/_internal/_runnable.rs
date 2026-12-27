use pyo3::prelude::*;
use pyo3::pyclass::CompareOp;
use pyo3::types::{PyAny, PyDict, PyList, PyModule, PyTuple};

#[pyfunction]
fn runnable_select_injected_arguments<'py>(
    parameters: Bound<'py, PyAny>,
    config_keys: Bound<'py, PyAny>,
    valid_kinds: Bound<'py, PyAny>,
    any_type: Bound<'py, PyAny>,
    parameter_empty: Bound<'py, PyAny>,
) -> PyResult<(Py<PyAny>, Py<PyAny>)> {
    let py = parameters.py();
    let func_accepts = PyDict::new(py);
    let invalid_config_annotations = PyList::empty(py);

    for spec in config_keys.try_iter()? {
        let spec = spec?;
        let keyword = spec.get_item(0)?.extract::<String>()?;
        let expected_types = spec.get_item(1)?;
        let runtime_key = spec.get_item(2)?;
        let default = spec.get_item(3)?;

        let parameter = parameters.call_method1("get", (&keyword,))?;
        if parameter.is_none() {
            continue;
        }

        let kind = parameter.getattr("kind")?;
        if !valid_kinds
            .call_method1("__contains__", (&kind,))?
            .is_truthy()?
        {
            continue;
        }

        let annotation = parameter.getattr("annotation")?;
        let accepts_any = expected_types.len()? == 1 && expected_types.get_item(0)?.is(&any_type);
        let annotation_matches = accepts_any
            || expected_types
                .call_method1("__contains__", (&annotation,))?
                .is_truthy()?;

        if !annotation_matches {
            if keyword == "config"
                && annotation
                    .rich_compare(&parameter_empty, CompareOp::Ne)?
                    .is_truthy()?
            {
                invalid_config_annotations.append(annotation)?;
            }
            continue;
        }

        func_accepts.set_item(keyword, PyTuple::new(py, [runtime_key, default])?)?;
    }

    Ok((
        func_accepts.into_any().unbind(),
        invalid_config_annotations.into_any().unbind(),
    ))
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(
        runnable_select_injected_arguments,
        module
    )?)?;
    Ok(())
}
