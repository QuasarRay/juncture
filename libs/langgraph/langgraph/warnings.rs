use pyo3::{
    prelude::*,
    types::{PyDict, PyModule, PyTuple},
};

fn warning_init<'py>(
    py: Python<'py>,
    instance: Bound<'py, PyAny>,
    message: Bound<'py, PyAny>,
    args: Bound<'py, PyTuple>,
    since: Bound<'py, PyAny>,
    expected_removal: Bound<'py, PyAny>,
) -> PyResult<()> {
    let mut init_args = vec![instance.clone(), message.clone()];
    for arg in args.try_iter()? {
        init_args.push(arg?);
    }
    PyModule::import(py, "builtins")?
        .getattr("DeprecationWarning")?
        .getattr("__init__")?
        .call1(PyTuple::new(py, init_args)?)?;

    instance.setattr("message", message.call_method1("rstrip", (".",))?)?;
    instance.setattr("since", since.clone())?;
    let expected_removal = if expected_removal.is_none() {
        PyTuple::new(
            py,
            [
                since.get_item(0)?.call_method1("__add__", (1,))?,
                0_i64.into_pyobject(py)?.into_any(),
            ],
        )?
        .into_any()
    } else {
        expected_removal
    };
    instance.setattr("expected_removal", expected_removal)?;
    Ok(())
}

#[pyfunction]
fn native_warning_init<'py>(
    py: Python<'py>,
    instance: Bound<'py, PyAny>,
    message: Bound<'py, PyAny>,
    args: Bound<'py, PyTuple>,
    since: Bound<'py, PyAny>,
    expected_removal: Bound<'py, PyAny>,
) -> PyResult<()> {
    warning_init(py, instance, message, args, since, expected_removal)
}

#[pyfunction]
fn native_warning_fixed_init<'py>(
    py: Python<'py>,
    instance: Bound<'py, PyAny>,
    message: Bound<'py, PyAny>,
    args: Bound<'py, PyTuple>,
    versions: (i64, i64, i64, i64),
) -> PyResult<()> {
    let (since_major, since_minor, removal_major, removal_minor) = versions;
    let since = PyTuple::new(py, [since_major, since_minor])?;
    let expected_removal = PyTuple::new(py, [removal_major, removal_minor])?;
    warning_init(
        py,
        instance,
        message,
        args,
        since.into_any(),
        expected_removal.into_any(),
    )
}

#[pyfunction]
fn native_warning_str(instance: Bound<'_, PyAny>) -> PyResult<String> {
    let message = instance
        .getattr("message")?
        .str()?
        .to_string_lossy()
        .into_owned();
    let since = instance.getattr("since")?;
    let expected_removal = instance.getattr("expected_removal")?;
    Ok(format!(
        "{message}. Deprecated in LangGraph V{}.{} to be removed in V{}.{}.",
        since.get_item(0)?.str()?.to_string_lossy(),
        since.get_item(1)?.str()?.to_string_lossy(),
        expected_removal.get_item(0)?.str()?.to_string_lossy(),
        expected_removal.get_item(1)?.str()?.to_string_lossy(),
    ))
}

pub(crate) fn register(parent: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = parent.py();
    let warnings = PyModule::new(py, "langgraph.warnings")?;
    warnings.setattr("__doc__", "LangGraph specific warnings.")?;
    let classes = PyModule::from_code(
        py,
        c"from __future__ import annotations\n\nclass LangGraphDeprecationWarning(DeprecationWarning):\n    message: str\n    since: tuple[int, int]\n    expected_removal: tuple[int, int]\n\n    def __init__(self, message: str, *args: object, since: tuple[int, int], expected_removal: tuple[int, int] | None = None) -> None:\n        _native_warning_init(self, message, args, since, expected_removal)\n\n    def __str__(self) -> str:\n        return _native_warning_str(self)\n\nclass LangGraphDeprecatedSinceV05(LangGraphDeprecationWarning):\n    def __init__(self, message: str, *args: object) -> None:\n        _native_warning_fixed_init(self, message, args, (0, 5, 2, 0))\n\nclass LangGraphDeprecatedSinceV10(LangGraphDeprecationWarning):\n    def __init__(self, message: str, *args: object) -> None:\n        _native_warning_fixed_init(self, message, args, (1, 0, 2, 0))\n\nclass LangGraphDeprecatedSinceV11(LangGraphDeprecationWarning):\n    def __init__(self, message: str, *args: object) -> None:\n        _native_warning_fixed_init(self, message, args, (1, 1, 3, 0))\n\nclass LangGraphDeprecatedSinceV13(LangGraphDeprecationWarning):\n    def __init__(self, message: str, *args: object) -> None:\n        _native_warning_fixed_init(self, message, args, (1, 3, 1, 4))\n",
        c"warnings.py",
        c"langgraph_warnings_methods",
    )?;
    classes.add_function(wrap_pyfunction!(native_warning_init, &classes)?)?;
    classes.add_function(wrap_pyfunction!(native_warning_fixed_init, &classes)?)?;
    classes.add_function(wrap_pyfunction!(native_warning_str, &classes)?)?;
    let globals = classes
        .getattr("LangGraphDeprecationWarning")?
        .getattr("__init__")?
        .getattr("__globals__")?
        .cast_into::<PyDict>()?;
    globals.set_item(
        "_native_warning_init",
        classes.getattr("native_warning_init")?,
    )?;
    globals.set_item(
        "_native_warning_fixed_init",
        classes.getattr("native_warning_fixed_init")?,
    )?;
    globals.set_item(
        "_native_warning_str",
        classes.getattr("native_warning_str")?,
    )?;

    let docs = [
        (
            "LangGraphDeprecationWarning",
            "A LangGraph specific deprecation warning.\n\nAttributes:\n    message: Description of the warning.\n    since: LangGraph version in which the deprecation was introduced.\n    expected_removal: LangGraph version in what the corresponding functionality expected to be removed.\n\nInspired by the Pydantic \u{0060}PydanticDeprecationWarning\u{0060} class, which sets a great standard\nfor deprecation warnings with clear versioning information.\n",
        ),
        (
            "LangGraphDeprecatedSinceV05",
            "A specific \u{0060}LangGraphDeprecationWarning\u{0060} subclass defining functionality deprecated since LangGraph v0.5.0",
        ),
        (
            "LangGraphDeprecatedSinceV10",
            "A specific \u{0060}LangGraphDeprecationWarning\u{0060} subclass defining functionality deprecated since LangGraph v1.0.0",
        ),
        (
            "LangGraphDeprecatedSinceV11",
            "A specific \u{0060}LangGraphDeprecationWarning\u{0060} subclass defining functionality deprecated since LangGraph v1.1.0",
        ),
        (
            "LangGraphDeprecatedSinceV13",
            "A specific \u{0060}LangGraphDeprecationWarning\u{0060} subclass defining functionality deprecated since LangGraph v1.3.0",
        ),
    ];

    let names = [
        "LangGraphDeprecationWarning",
        "LangGraphDeprecatedSinceV05",
        "LangGraphDeprecatedSinceV10",
        "LangGraphDeprecatedSinceV11",
        "LangGraphDeprecatedSinceV13",
    ];
    for name in names {
        let class = classes.getattr(name)?;
        class.setattr("__module__", "langgraph.warnings")?;
        class
            .getattr("__init__")?
            .setattr("__module__", "langgraph.warnings")?;
        if name == "LangGraphDeprecationWarning" {
            class
                .getattr("__str__")?
                .setattr("__module__", "langgraph.warnings")?;
        }
        let doc = docs
            .iter()
            .find(|(doc_name, _)| *doc_name == name)
            .expect("all warning classes have docs")
            .1;
        class.setattr("__doc__", doc)?;
        warnings.add(name, class)?;
    }
    warnings.add("__all__", PyTuple::new(py, names)?)?;
    parent.add_submodule(&warnings)
}

#[cfg(test)]
mod tests {
    use pyo3::{
        prelude::*,
        types::{PyDict, PyList, PyModule, PyTuple},
    };

    use super::register;

    #[test]
    fn warning_types_keep_versions_extra_args_and_string_format() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let warnings = extension.getattr("warnings")?;
            let base = warnings.getattr("LangGraphDeprecationWarning")?;
            let kwargs = PyDict::new(py);
            kwargs.set_item("since", PyTuple::new(py, [1_i64, 3_i64])?)?;
            let base_warning = base.call(("example.", "extra"), Some(&kwargs))?;
            assert!(base_warning.is_instance(&base)?);
            assert_eq!(
                base_warning.getattr("message")?.extract::<String>()?,
                "example"
            );
            assert_eq!(base_warning.getattr("args")?.len()?, 2);
            assert_eq!(
                base_warning
                    .getattr("expected_removal")?
                    .extract::<(i64, i64)>()?,
                (2, 0)
            );
            assert_eq!(
                base_warning.str()?.to_string_lossy(),
                "example. Deprecated in LangGraph V1.3 to be removed in V2.0."
            );

            let list_kwargs = PyDict::new(py);
            let since = PyList::new(py, [2_i64, 6_i64])?;
            let removal = PyList::new(py, [3_i64, 1_i64])?;
            list_kwargs.set_item("since", &since)?;
            list_kwargs.set_item("expected_removal", &removal)?;
            let list_warning = base.call(("list metadata",), Some(&list_kwargs))?;
            assert!(list_warning.getattr("since")?.is(&since));
            assert!(list_warning.getattr("expected_removal")?.is(&removal));
            assert_eq!(
                list_warning.str()?.to_string_lossy(),
                "list metadata. Deprecated in LangGraph V2.6 to be removed in V3.1."
            );

            for (name, since, removal) in [
                ("LangGraphDeprecatedSinceV05", (0, 5), (2, 0)),
                ("LangGraphDeprecatedSinceV10", (1, 0), (2, 0)),
                ("LangGraphDeprecatedSinceV11", (1, 1), (3, 0)),
                ("LangGraphDeprecatedSinceV13", (1, 3), (1, 4)),
            ] {
                let class = warnings.getattr(name)?;
                let warning = class.call1(("deprecated", "extra"))?;
                assert!(warning.is_instance(&base)?);
                assert_eq!(warning.getattr("since")?.extract::<(i64, i64)>()?, since);
                assert_eq!(
                    warning
                        .getattr("expected_removal")?
                        .extract::<(i64, i64)>()?,
                    removal
                );
                assert_eq!(warning.getattr("args")?.len()?, 2);
            }
            assert_eq!(
                warnings.getattr("__doc__")?.extract::<String>()?,
                "LangGraph specific warnings."
            );
            assert_eq!(
                base.getattr("__doc__")?.extract::<String>()?,
                "A LangGraph specific deprecation warning.\n\nAttributes:\n    message: Description of the warning.\n    since: LangGraph version in which the deprecation was introduced.\n    expected_removal: LangGraph version in what the corresponding functionality expected to be removed.\n\nInspired by the Pydantic `PydanticDeprecationWarning` class, which sets a great standard\nfor deprecation warnings with clear versioning information.\n"
            );
            assert_eq!(base.getattr("__module__")?.extract::<String>()?, "langgraph.warnings");
            assert_eq!(
                base.getattr("__init__")?.getattr("__annotations__")?.get_item("since")?.extract::<String>()?,
                "tuple[int, int]"
            );
            assert_eq!(warnings.getattr("__all__")?.len()?, 5);
            Ok(())
        })
        .expect("warning subclasses should preserve version metadata and exceptions");
    }
}
