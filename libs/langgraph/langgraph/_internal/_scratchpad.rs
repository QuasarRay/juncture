use pyo3::{
    prelude::*,
    types::{PyDict, PyList, PyModule, PyTuple},
};

fn callable_type<'py>(
    py: Python<'py>,
    callable: &Bound<'py, PyAny>,
    parameters: &Bound<'py, PyAny>,
    result: &Bound<'py, PyAny>,
) -> PyResult<Bound<'py, PyAny>> {
    callable.get_item(PyTuple::new(py, [parameters.clone(), result.clone()])?)
}

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = module.py();
    let scratchpad = PyModule::new(py, "langgraph._internal._scratchpad")?;
    let dataclasses = PyModule::import(py, "dataclasses")?;
    let typing = PyModule::import(py, "typing")?;
    let collections_abc = PyModule::import(py, "collections.abc")?;
    let builtins = PyModule::import(py, "builtins")?;
    let int_type = builtins.getattr("int")?;
    let any_type = typing.getattr("Any")?;
    let bool_type = builtins.getattr("bool")?;

    let no_args = PyList::empty(py).into_any();
    let one_bool_arg = PyList::new(py, [bool_type])?.into_any();
    let callable = collections_abc.getattr("Callable")?;
    let call_counter = callable_type(py, &callable, &no_args, &int_type)?;
    let interrupt_counter = callable_type(py, &callable, &no_args, &int_type)?;
    let get_null_resume = callable_type(py, &callable, &one_bool_arg, &any_type)?;
    let subgraph_counter = callable_type(py, &callable, &no_args, &int_type)?;
    let resume = builtins.getattr("list")?.get_item(any_type.clone())?;

    let annotations = PyDict::new(py);
    annotations.set_item("step", int_type.clone())?;
    annotations.set_item("stop", int_type)?;
    annotations.set_item("call_counter", call_counter)?;
    annotations.set_item("interrupt_counter", interrupt_counter)?;
    annotations.set_item("get_null_resume", get_null_resume)?;
    annotations.set_item("resume", resume)?;
    annotations.set_item("subgraph_counter", subgraph_counter)?;

    let namespace = PyDict::new(py);
    namespace.set_item("__module__", "langgraph._internal._scratchpad")?;
    namespace.set_item("__annotations__", &annotations)?;
    let class = builtins.getattr("type")?.call1((
        "PregelScratchpad",
        PyTuple::new(py, [builtins.getattr("object")?])?,
        namespace,
    ))?;

    let options = PyDict::new(py);
    options.set_item("kw_only", true)?;
    options.set_item("slots", true)?;
    options.set_item("frozen", true)?;
    let class = dataclasses
        .getattr("dataclass")?
        .call((class,), Some(&options))?;
    let dataclass_options = PyDict::new(py);
    dataclass_options.set_item("kw_only", true)?;
    dataclass_options.set_item("slots", true)?;
    dataclass_options.set_item("frozen", true)?;

    scratchpad.add("dataclasses", dataclasses)?;
    scratchpad.add("Callable", callable)?;
    scratchpad.add("Any", any_type)?;
    scratchpad.add("_DC_KWARGS", dataclass_options)?;
    scratchpad.add("PregelScratchpad", class)?;

    PyModule::import(py, "sys")?
        .getattr("modules")?
        .set_item("langgraph._internal._scratchpad", &scratchpad)?;
    module.add_submodule(&scratchpad)
}

#[cfg(test)]
mod tests {
    use pyo3::{
        prelude::*,
        types::{PyDict, PyList, PyModule, PyTuple},
    };

    use super::register;

    #[test]
    fn scratchpad_is_the_frozen_keyword_only_slotted_dataclass() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let owner = extension.getattr("_scratchpad")?;
            assert_eq!(
                owner.getattr("__name__")?.extract::<String>()?,
                "langgraph._internal._scratchpad"
            );
            let class = owner.getattr("PregelScratchpad")?;
            assert!(
                PyModule::import(py, "dataclasses")?
                    .getattr("is_dataclass")?
                    .call1((&class,))?
                    .is_truthy()?
            );
            let expected_slots = PyTuple::new(
                py,
                [
                    "step",
                    "stop",
                    "call_counter",
                    "interrupt_counter",
                    "get_null_resume",
                    "resume",
                    "subgraph_counter",
                ],
            )?;
            assert!(class.getattr("__slots__")?.eq(expected_slots)?);
            assert_eq!(class.getattr("__match_args__")?.len()?, 0);
            assert_eq!(
                class.getattr("__module__")?.extract::<String>()?,
                "langgraph._internal._scratchpad"
            );

            let fixture = PyModule::from_code(
                py,
                c"def counter():\n    return 3\ndef get_null_resume(consume):\n    return consume",
                c"scratchpad_test.py",
                c"scratchpad_test",
            )?;
            let kwargs = PyDict::new(py);
            kwargs.set_item("step", 1)?;
            kwargs.set_item("stop", 9)?;
            kwargs.set_item("call_counter", fixture.getattr("counter")?)?;
            kwargs.set_item("interrupt_counter", fixture.getattr("counter")?)?;
            kwargs.set_item("get_null_resume", fixture.getattr("get_null_resume")?)?;
            kwargs.set_item("resume", PyList::empty(py))?;
            kwargs.set_item("subgraph_counter", fixture.getattr("counter")?)?;
            let scratchpad = class.call((), Some(&kwargs))?;
            assert_eq!(scratchpad.getattr("step")?.extract::<i64>()?, 1);
            assert_eq!(scratchpad.getattr("stop")?.extract::<i64>()?, 9);
            assert_eq!(
                scratchpad
                    .getattr("call_counter")?
                    .call0()?
                    .extract::<i64>()?,
                3
            );
            assert!(
                scratchpad
                    .getattr("get_null_resume")?
                    .call1((true,))?
                    .is_truthy()?
            );
            assert!(
                scratchpad
                    .repr()?
                    .to_string_lossy()
                    .starts_with("PregelScratchpad(step=1, stop=9,")
            );
            assert!(class.call1((1, 9)).is_err());
            assert!(scratchpad.setattr("step", 2).is_err());
            Ok(())
        })
        .expect("PregelScratchpad should preserve dataclass constructor and immutability");
    }
}
