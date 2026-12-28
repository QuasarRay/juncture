use std::ffi::CStr;

use pyo3::{
    exceptions::{PyAttributeError, PyModuleNotFoundError},
    prelude::*,
    types::{PyDict, PyModule, PyTuple},
};

const CONSTANTS_SOURCE: &CStr = cr#"
from __future__ import annotations

import sys
from typing import Any
from warnings import warn

__all__ = (
    "TAG_NOSTREAM",
    "TAG_HIDDEN",
    "START",
    "END",
    "CONF",
    "TASKS",
    "CONFIG_KEY_CHECKPOINTER",
)

TAG_NOSTREAM = sys.intern("nostream")
TAG_HIDDEN = sys.intern("langsmith:hidden")
END = sys.intern("__end__")
START = sys.intern("__start__")
CONF = sys.intern("configurable")
TASKS = sys.intern("__pregel_tasks")
CONFIG_KEY_CHECKPOINTER = sys.intern("__pregel_checkpointer")
"#;

const GETATTR_SOURCE: &CStr = cr#"
from __future__ import annotations

from typing import Any
from warnings import warn

def __getattr__(name: str) -> Any:
    if name in ["Send", "Interrupt"]:
        warn(
            f"Importing {name} from langgraph.constants is deprecated. "
            f"Please use 'from langgraph.types import {name}' instead.",
            _deprecated_since_v10,
            stacklevel=2,
        )

        from importlib import import_module

        module = import_module("langgraph.types")
        return getattr(module, name)

    try:
        attr = getattr(_private_constants, name)
        warn(
            f"Importing {name} from langgraph.constants is deprecated. "
            "This constant is now private and should not be used directly. "
            "Please let the LangGraph team know if you need this value.",
            _deprecated_since_v10,
            stacklevel=2,
        )
        return attr
    except AttributeError:
        pass

    raise AttributeError(f"module has no attribute '{name}'")
"#;

fn warning_category<'py>(
    py: Python<'py>,
    parent: &Bound<'py, PyModule>,
    public_constants: &Bound<'py, PyModule>,
) -> PyResult<Bound<'py, PyAny>> {
    match public_constants.getattr("LangGraphDeprecatedSinceV10") {
        Ok(warning_class) => Ok(warning_class),
        Err(error) if error.is_instance_of::<PyAttributeError>(py) => {
            match PyModule::import(py, "langgraph.warnings") {
                Ok(public_warnings) => public_warnings.getattr("LangGraphDeprecatedSinceV10"),
                Err(error) if error.is_instance_of::<PyModuleNotFoundError>(py) => parent
                    .getattr("warnings")?
                    .getattr("LangGraphDeprecatedSinceV10"),
                Err(error) => Err(error),
            }
        }
        Err(error) => Err(error),
    }
}

pub(crate) fn register(parent: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = parent.py();
    let warning_class = match PyModule::import(py, "langgraph.constants") {
        Ok(public_constants) => warning_category(py, parent, &public_constants)?,
        Err(error) if error.is_instance_of::<PyModuleNotFoundError>(py) => parent
            .getattr("warnings")?
            .getattr("LangGraphDeprecatedSinceV10")?,
        Err(error) => return Err(error),
    };
    let constants = PyModule::from_code(
        py,
        CONSTANTS_SOURCE,
        c"constants.py",
        c"langgraph.constants",
    )?;
    constants.setattr("__package__", "langgraph")?;
    constants.setattr("LangGraphDeprecatedSinceV10", warning_class.clone())?;

    let lookup = PyModule::from_code(
        py,
        GETATTR_SOURCE,
        c"constants_lookup.py",
        c"_langgraph_native.constants_lookup",
    )?;
    let globals = lookup
        .getattr("__getattr__")?
        .getattr("__globals__")?
        .cast_into::<PyDict>()?;
    globals.set_item("_private_constants", parent.getattr("_constants")?)?;
    globals.set_item("_deprecated_since_v10", warning_class)?;
    let getattr = lookup.getattr("__getattr__")?;
    getattr.setattr("__module__", "langgraph.constants")?;
    constants.setattr("__getattr__", getattr)?;

    let exports = constants.getattr("__all__")?.cast_into::<PyTuple>()?;
    if exports.len() != 7 {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "langgraph.constants must expose seven public constants",
        ));
    }
    parent.add_submodule(&constants)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyDict, types::PyList, types::PyModule, types::PyTuple};

    use super::register;

    fn initialized_extension(py: Python<'_>) -> PyResult<Bound<'_, PyModule>> {
        let parent = PyModule::new(py, "_langgraph_native")?;
        super::super::internal_constants::register(&parent)?;
        super::super::warnings::register(&parent)?;
        register(&parent)?;
        Ok(parent)
    }

    #[test]
    fn public_constants_keep_values_exports_and_legacy_private_lookup() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = initialized_extension(py)?;
            let constants = extension.getattr("constants")?;
            assert_eq!(
                constants.getattr("__name__")?.extract::<String>()?,
                "langgraph.constants"
            );
            assert_eq!(constants.getattr("TAG_NOSTREAM")?.extract::<String>()?, "nostream");
            assert_eq!(
                constants.getattr("TAG_HIDDEN")?.extract::<String>()?,
                "langsmith:hidden"
            );
            assert_eq!(constants.getattr("START")?.extract::<String>()?, "__start__");
            assert_eq!(constants.getattr("END")?.extract::<String>()?, "__end__");
            let sys = PyModule::import(py, "sys")?;
            for (name, value) in [
                ("TAG_NOSTREAM", "nostream"),
                ("TAG_HIDDEN", "langsmith:hidden"),
                ("START", "__start__"),
                ("END", "__end__"),
                ("CONF", "configurable"),
                ("TASKS", "__pregel_tasks"),
                ("CONFIG_KEY_CHECKPOINTER", "__pregel_checkpointer"),
            ] {
                assert!(constants.getattr(name)?.is(&sys.getattr("intern")?.call1((value,))?));
            }
            assert_eq!(
                constants.getattr("CONF")?.extract::<String>()?,
                "configurable"
            );
            assert_eq!(
                constants.getattr("TASKS")?.extract::<String>()?,
                "__pregel_tasks"
            );
            assert_eq!(
                constants
                    .getattr("CONFIG_KEY_CHECKPOINTER")?
                    .extract::<String>()?,
                "__pregel_checkpointer"
            );
            assert!(constants.hasattr("LangGraphDeprecatedSinceV10")?);
            assert!(!constants.hasattr("_private_constants")?);
            assert!(!constants.hasattr("_deprecated_since_v10")?);

            let exports = constants.getattr("__all__")?.cast_into::<PyTuple>()?;
            let names = exports.extract::<Vec<String>>()?;
            assert_eq!(
                names,
                [
                    "TAG_NOSTREAM",
                    "TAG_HIDDEN",
                    "START",
                    "END",
                    "CONF",
                    "TASKS",
                    "CONFIG_KEY_CHECKPOINTER",
                ]
            );

            let captured = PyList::empty(py);
            let capture_module = PyModule::from_code(
                py,
                c"def capture_warning(*args, **kwargs):\n    calls.append((args, kwargs))\n",
                c"constants_test.py",
                c"_langgraph_native.constants_test",
            )?;
            capture_module
                .getattr("capture_warning")?
                .getattr("__globals__")?
                .cast_into::<PyDict>()?
                .set_item("calls", &captured)?;
            constants
                .getattr("__getattr__")?
                .getattr("__globals__")?
                .cast_into::<PyDict>()?
                .set_item("warn", capture_module.getattr("capture_warning")?)?;
            let previous = constants.getattr("PREVIOUS")?;
            assert_eq!(previous.extract::<String>()?, "__previous__");
            assert_eq!(captured.len(), 1);
            let warning = captured.get_item(0)?.cast_into::<PyTuple>()?;
            let args = warning.get_item(0)?.cast_into::<PyTuple>()?;
            let kwargs = warning.get_item(1)?.cast_into::<PyDict>()?;
            let warning_class = constants.getattr("LangGraphDeprecatedSinceV10")?;
            let actual_category = args.get_item(1)?;
            assert_eq!(
                (
                    actual_category
                        .getattr("__module__")?
                        .extract::<String>()?,
                    actual_category
                        .getattr("__qualname__")?
                        .extract::<String>()?,
                ),
                (
                    warning_class.getattr("__module__")?.extract::<String>()?,
                    warning_class
                        .getattr("__qualname__")?
                        .extract::<String>()?,
                ),
                "the warning category should have the public LangGraph deprecation type"
            );
            assert_eq!(
                args.get_item(0)?
                    .str()?
                    .to_string_lossy()
                    .as_ref(),
                "Importing PREVIOUS from langgraph.constants is deprecated. This constant is now private and should not be used directly. Please let the LangGraph team know if you need this value."
            );
            assert_eq!(kwargs.get_item("stacklevel")?.unwrap().extract::<usize>()?, 2);
            Ok(())
        })
        .expect("public constants should preserve the LangGraph module contract");
    }

    #[test]
    fn unknown_constant_attribute_raises_the_original_module_error() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = initialized_extension(py)?;
            let constants = extension.getattr("constants")?;
            let error = constants
                .getattr("NOT_A_LANGGRAPH_CONSTANT")
                .expect_err("unknown constants should not be exported");
            assert!(
                error
                    .to_string()
                    .contains("module has no attribute 'NOT_A_LANGGRAPH_CONSTANT'")
            );
            Ok(())
        })
        .expect("unknown constants should use the original error shape");
    }

    #[test]
    fn warning_category_survives_partial_public_constants_initialization() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let parent = PyModule::new(py, "_langgraph_native")?;
            super::super::warnings::register(&parent)?;
            let partial_constants = PyModule::new(py, "langgraph.constants")?;
            let actual = super::warning_category(py, &parent, &partial_constants)?;
            let expected = match PyModule::import(py, "langgraph.warnings") {
                Ok(public_warnings) => public_warnings.getattr("LangGraphDeprecatedSinceV10")?,
                Err(error)
                    if error.is_instance_of::<pyo3::exceptions::PyModuleNotFoundError>(py) =>
                {
                    parent
                        .getattr("warnings")?
                        .getattr("LangGraphDeprecatedSinceV10")?
                }
                Err(error) => return Err(error),
            };
            assert!(actual.is(&expected));
            Ok(())
        })
        .expect("a partially initialized public constants module must retain its warning type");
    }

    #[test]
    fn deprecated_type_aliases_warn_and_return_the_types_module_value() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = initialized_extension(py)?;
            let constants = extension.getattr("constants")?;
            let sys = PyModule::import(py, "sys")?;
            let modules = sys.getattr("modules")?.cast_into::<PyDict>()?;
            let old_langgraph = modules.get_item("langgraph")?;
            let old_types = modules.get_item("langgraph.types")?;

            let langgraph = PyModule::new(py, "langgraph")?;
            langgraph.setattr("__path__", pyo3::types::PyList::empty(py))?;
            let types = PyModule::new(py, "langgraph.types")?;
            let send = PyModule::import(py, "builtins")?.getattr("object")?.call0()?;
            types.add("Send", &send)?;
            modules.set_item("langgraph", &langgraph)?;
            modules.set_item("langgraph.types", &types)?;

            let warning_module = PyModule::import(py, "warnings")?;
            let catch_kwargs = PyDict::new(py);
            catch_kwargs.set_item("record", true)?;
            let catcher = warning_module
                .getattr("catch_warnings")?
                .call((), Some(&catch_kwargs))?;
            let records = catcher.call_method0("__enter__")?;
            warning_module.call_method1("simplefilter", ("always",))?;
            let resolved_send = constants.getattr("Send")?;
            catcher.call_method1("__exit__", (py.None(), py.None(), py.None()))?;

            if let Some(old_langgraph) = old_langgraph {
                modules.set_item("langgraph", old_langgraph)?;
            } else {
                modules.del_item("langgraph")?;
            }
            if let Some(old_types) = old_types {
                modules.set_item("langgraph.types", old_types)?;
            } else {
                modules.del_item("langgraph.types")?;
            }

            assert!(resolved_send.is(&send));
            assert_eq!(records.len()?, 1);
            let warning = records.get_item(0)?;
            assert!(warning
                .getattr("category")?
                .is(&constants.getattr("LangGraphDeprecatedSinceV10")?));
            assert!(warning
                .getattr("message")?
                .str()?
                .to_string_lossy()
                .starts_with("Importing Send from langgraph.constants is deprecated. Please use 'from langgraph.types import Send' instead."));
            Ok(())
        })
        .expect("deprecated type aliases should preserve their warning and value");
    }
}
