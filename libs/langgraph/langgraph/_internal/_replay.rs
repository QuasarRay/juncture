use pyo3::{
    prelude::*,
    types::{PyDict, PyModule},
};

#[pyfunction]
fn native_replay_init(
    py: Python<'_>,
    instance: Bound<'_, PyAny>,
    checkpoint_id: Bound<'_, PyAny>,
) -> PyResult<()> {
    let visited = PyModule::import(py, "builtins")?.getattr("set")?.call0()?;
    instance.setattr("checkpoint_id", checkpoint_id)?;
    instance.setattr("_visited_ns", visited)?;
    Ok(())
}

#[pyfunction]
fn native_replay_is_first_visit(
    instance: Bound<'_, PyAny>,
    checkpoint_ns: Bound<'_, PyAny>,
) -> PyResult<bool> {
    let has_task_suffix = checkpoint_ns
        .call_method1("__contains__", (":",))?
        .is_truthy()?;
    let stable_ns = if has_task_suffix {
        checkpoint_ns
            .call_method1("rsplit", (":", 1))?
            .get_item(0)?
    } else {
        checkpoint_ns
    };
    let visited = instance.getattr("_visited_ns")?;
    if visited
        .call_method1("__contains__", (stable_ns.clone(),))?
        .is_truthy()?
    {
        return Ok(false);
    }
    visited.call_method1("add", (stable_ns,))?;
    Ok(true)
}

#[pyfunction]
fn native_replay_get_checkpoint<'py>(
    py: Python<'py>,
    instance: Bound<'py, PyAny>,
    checkpoint_ns: Bound<'py, PyAny>,
    checkpointer: Bound<'py, PyAny>,
    checkpoint_config: Bound<'py, PyAny>,
) -> PyResult<Py<PyAny>> {
    if native_replay_is_first_visit(instance.clone(), checkpoint_ns)? {
        let configurable = PyDict::new(py);
        configurable.set_item("checkpoint_id", instance.getattr("checkpoint_id")?)?;
        let before = PyDict::new(py);
        before.set_item("configurable", configurable)?;
        let kwargs = PyDict::new(py);
        kwargs.set_item("before", before)?;
        kwargs.set_item("limit", 1)?;
        let saved = checkpointer.call_method("list", (checkpoint_config,), Some(&kwargs))?;
        let builtins = PyModule::import(py, "builtins")?;
        let iterator = builtins.getattr("iter")?.call1((saved,))?;
        return Ok(builtins
            .getattr("next")?
            .call1((iterator, py.None()))?
            .unbind());
    }

    Ok(checkpointer
        .call_method1("get_tuple", (checkpoint_config,))?
        .unbind())
}

pub(crate) fn register(parent: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = parent.py();
    let replay = PyModule::new(py, "langgraph._internal._replay")?;
    replay.setattr(
        "__doc__",
        "Replay state for subgraph checkpoint loading during time-travel.",
    )?;
    let code = std::ffi::CString::new(
        r#"from __future__ import annotations

class ReplayState:
    """Tracks which subgraphs have already loaded their pre-replay checkpoint.

    During a parent replay, each subgraph's first invocation should restore the
    checkpoint from before the replay point. Subsequent invocations of the same
    subgraph (e.g. in a loop) should use normal checkpoint loading so they pick
    up freshly created checkpoints.

    The single `ReplayState` instance is shared by reference across all derived
    configs within one parent execution.
    """

    __slots__ = ("checkpoint_id", "_visited_ns")

    def __init__(self, checkpoint_id: str) -> None:
        _native_replay_init(self, checkpoint_id)

    def _is_first_visit(self, checkpoint_ns: str) -> bool:
        """Return True the first time a subgraph namespace is seen.

        The task-id suffix is stripped so that the same logical subgraph
        (e.g. ``"sub_node"``) is recognized across loop iterations even though each
        iteration has a different task id.
        """
        return _native_replay_is_first_visit(self, checkpoint_ns)

    def get_checkpoint(
        self,
        checkpoint_ns: str,
        checkpointer: BaseCheckpointSaver,
        checkpoint_config: RunnableConfig,
    ) -> CheckpointTuple | None:
        """Load the right checkpoint for a subgraph during replay.

        On the first call for a given subgraph namespace, returns the latest
        checkpoint created *before* the replay point. On subsequent calls
        (e.g. the same subgraph in a later loop iteration), falls back to
        normal latest-checkpoint loading.
        """
        return _native_replay_get_checkpoint(
            self, checkpoint_ns, checkpointer, checkpoint_config
        )

    async def aget_checkpoint(
        self,
        checkpoint_ns: str,
        checkpointer: BaseCheckpointSaver,
        checkpoint_config: RunnableConfig,
    ) -> CheckpointTuple | None:
        """Async version of `get_checkpoint`."""
        if self._is_first_visit(checkpoint_ns):
            async for saved in checkpointer.alist(
                checkpoint_config,
                before={"configurable": {"checkpoint_id": self.checkpoint_id}},
                limit=1,
            ):
                return saved
            return None
        return await checkpointer.aget_tuple(checkpoint_config)
"#,
    )?;
    let classes = PyModule::from_code(
        py,
        code.as_c_str(),
        c"_replay.py",
        c"langgraph_replay_methods",
    )?;
    classes.add_function(wrap_pyfunction!(native_replay_init, &classes)?)?;
    classes.add_function(wrap_pyfunction!(native_replay_is_first_visit, &classes)?)?;
    classes.add_function(wrap_pyfunction!(native_replay_get_checkpoint, &classes)?)?;
    let globals = classes
        .getattr("ReplayState")?
        .getattr("__init__")?
        .getattr("__globals__")?
        .cast_into::<PyDict>()?;
    for (global_name, function_name) in [
        ("_native_replay_init", "native_replay_init"),
        (
            "_native_replay_is_first_visit",
            "native_replay_is_first_visit",
        ),
        (
            "_native_replay_get_checkpoint",
            "native_replay_get_checkpoint",
        ),
    ] {
        globals.set_item(global_name, classes.getattr(function_name)?)?;
    }
    let replay_state = classes.getattr("ReplayState")?;
    replay_state.setattr("__module__", "langgraph._internal._replay")?;
    for name in [
        "__init__",
        "_is_first_visit",
        "get_checkpoint",
        "aget_checkpoint",
    ] {
        replay_state
            .getattr(name)?
            .setattr("__module__", "langgraph._internal._replay")?;
    }
    replay.add("ReplayState", replay_state)?;
    parent.add_submodule(&replay)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::register;

    #[test]
    fn replay_state_strips_task_ids_and_selects_pre_replay_checkpoints() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let replay = extension.getattr("_replay")?;
            let replay_state = replay.getattr("ReplayState")?;
            assert_eq!(
                replay.getattr("__doc__")?.extract::<String>()?,
                "Replay state for subgraph checkpoint loading during time-travel."
            );
            assert_eq!(
                PyModule::import(py, "inspect")?
                    .getattr("getdoc")?
                    .call1((replay_state.clone(),))?
                    .extract::<String>()?,
                "Tracks which subgraphs have already loaded their pre-replay checkpoint.\n\nDuring a parent replay, each subgraph's first invocation should restore the\ncheckpoint from before the replay point. Subsequent invocations of the same\nsubgraph (e.g. in a loop) should use normal checkpoint loading so they pick\nup freshly created checkpoints.\n\nThe single `ReplayState` instance is shared by reference across all derived\nconfigs within one parent execution."
            );
            assert_eq!(
                replay_state.getattr("__module__")?.extract::<String>()?,
                "langgraph._internal._replay"
            );
            assert_eq!(
                PyModule::import(py, "inspect")?
                    .getattr("getdoc")?
                    .call1((replay_state.getattr("_is_first_visit")?,))?
                    .extract::<String>()?,
                "Return True the first time a subgraph namespace is seen.\n\nThe task-id suffix is stripped so that the same logical subgraph\n(e.g. ``\"sub_node\"``) is recognized across loop iterations even though each\niteration has a different task id."
            );
            let state = replay_state.call1(("replay-point",))?;
            assert!(state.call_method1("_is_first_visit", ("subgraph:task-a",))?.is_truthy()?);
            assert!(!state.call_method1("_is_first_visit", ("subgraph:task-b",))?.is_truthy()?);
            assert!(state.call_method1("_is_first_visit", ("subgraph:other:task",))?.is_truthy()?);
            assert_eq!(state.getattr("checkpoint_id")?.extract::<String>()?, "replay-point");
            assert!(replay_state.getattr("__slots__")?.eq(("checkpoint_id", "_visited_ns"))?);

            let fixtures = PyModule::from_code(
                py,
                c"class Saver:\n    def __init__(self):\n        self.saved = object()\n        self.latest = object()\n        self.list_args = None\n        self.latest_config = None\n    def list(self, config, *, before, limit):\n        self.list_args = (config, before, limit)\n        return [self.saved]\n    def get_tuple(self, config):\n        self.latest_config = config\n        return self.latest\n",
                c"replay_fixtures.py",
                c"replay_fixtures",
            )?;
            let saver = fixtures.getattr("Saver")?.call0()?;
            let config = PyModule::from_code(
                py,
                c"config = {'configurable': {'thread_id': 'thread'}}",
                c"replay_config.py",
                c"replay_config",
            )?
            .getattr("config")?;
            let first = state.call_method1("get_checkpoint", ("first:task-1", &saver, &config))?;
            assert!(first.is(&saver.getattr("saved")?));
            let list_args = saver.getattr("list_args")?;
            assert!(list_args.get_item(0)?.is(&config));
            assert_eq!(list_args.get_item(1)?.get_item("configurable")?.get_item("checkpoint_id")?.extract::<String>()?, "replay-point");
            assert_eq!(list_args.get_item(2)?.extract::<usize>()?, 1);

            let second = state.call_method1("get_checkpoint", ("first:task-2", &saver, &config))?;
            assert!(second.is(&saver.getattr("latest")?));
            assert!(saver.getattr("latest_config")?.is(&config));
            Ok(())
        })
        .expect("ReplayState should select the first pre-replay checkpoint per namespace");
    }

    #[test]
    fn replay_state_async_lookup_uses_alist_then_latest_tuple() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let extension = PyModule::new(py, "_langgraph_native")?;
            register(&extension)?;
            let replay = extension.getattr("_replay")?;
            let state = replay.getattr("ReplayState")?.call1(("replay-point",))?;
            let fixtures = PyModule::from_code(
                py,
                c"import asyncio\nclass Saver:\n    def __init__(self):\n        self.saved = object()\n        self.latest = object()\n        self.list_args = None\n        self.latest_config = None\n    async def alist(self, config, *, before, limit):\n        self.list_args = (config, before, limit)\n        yield self.saved\n    async def aget_tuple(self, config):\n        self.latest_config = config\n        return self.latest\nasync def run(state, saver, config):\n    first = await state.aget_checkpoint('child:task-1', saver, config)\n    second = await state.aget_checkpoint('child:task-2', saver, config)\n    return first, second\ndef execute(coro):\n    return asyncio.run(coro)\n",
                c"async_replay_fixtures.py",
                c"async_replay_fixtures",
            )?;
            let saver = fixtures.getattr("Saver")?.call0()?;
            let config = PyModule::from_code(
                py,
                c"config = {'configurable': {'thread_id': 'thread'}}",
                c"replay_config.py",
                c"replay_config",
            )?
            .getattr("config")?;
            let results = fixtures
                .getattr("execute")?
                .call1((fixtures.getattr("run")?.call1((&state, &saver, &config))?,))?;
            assert!(results.get_item(0)?.is(&saver.getattr("saved")?));
            assert!(results.get_item(1)?.is(&saver.getattr("latest")?));
            assert!(saver.getattr("latest_config")?.is(&config));
            assert_eq!(saver.getattr("list_args")?.get_item(2)?.extract::<usize>()?, 1);
            Ok(())
        })
        .expect("ReplayState async lookup should preserve pre-replay then latest behavior");
    }
}
