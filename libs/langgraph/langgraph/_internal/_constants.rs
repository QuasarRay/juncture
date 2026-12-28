use pyo3::{
    prelude::*,
    types::{PyFrozenSet, PyModule, PyTuple},
};

const INTERNED: &[(&str, &str)] = &[
    ("INPUT", "__input__"),
    ("INTERRUPT", "__interrupt__"),
    ("RESUME", "__resume__"),
    ("ERROR", "__error__"),
    ("ERROR_SOURCE_NODE", "__error_source_node__"),
    ("NO_WRITES", "__no_writes__"),
    ("TASKS", "__pregel_tasks"),
    ("RETURN", "__return__"),
    ("PREVIOUS", "__previous__"),
    ("SNAPSHOT_BUMPS", "__snapshot_bumps__"),
    ("CACHE_NS_WRITES", "__pregel_ns_writes"),
    ("CONFIG_KEY_SEND", "__pregel_send"),
    ("CONFIG_KEY_READ", "__pregel_read"),
    ("CONFIG_KEY_READ_STATE", "__pregel_read_state"),
    ("CONFIG_KEY_CALL", "__pregel_call"),
    ("CONFIG_KEY_CHECKPOINTER", "__pregel_checkpointer"),
    ("CONFIG_KEY_STREAM", "__pregel_stream"),
    ("CONFIG_KEY_CACHE", "__pregel_cache"),
    ("CONFIG_KEY_RESUMING", "__pregel_resuming"),
    ("CONFIG_KEY_REPLAY_STATE", "__pregel_replay_state"),
    ("CONFIG_KEY_TASK_ID", "__pregel_task_id"),
    ("CONFIG_KEY_THREAD_ID", "thread_id"),
    ("CONFIG_KEY_CHECKPOINT_MAP", "checkpoint_map"),
    ("CONFIG_KEY_CHECKPOINT_ID", "checkpoint_id"),
    ("CONFIG_KEY_CHECKPOINT_NS", "checkpoint_ns"),
    ("CONFIG_KEY_NODE_FINISHED", "__pregel_node_finished"),
    (
        "CONFIG_KEY_TIMED_ATTEMPT_OBSERVER",
        "__pregel_timed_attempt_observer",
    ),
    ("CONFIG_KEY_SCRATCHPAD", "__pregel_scratchpad"),
    ("CONFIG_KEY_RUNNER_SUBMIT", "__pregel_runner_submit"),
    ("CONFIG_KEY_DURABILITY", "__pregel_durability"),
    ("CONFIG_KEY_RUNTIME", "__pregel_runtime"),
    ("CONFIG_KEY_RESUME_MAP", "__pregel_resume_map"),
    ("CONFIG_KEY_STRICT_RESUME", "__pregel_strict_resume"),
    (
        "CONFIG_KEY_STREAM_MESSAGES_V2",
        "__pregel_stream_messages_v2",
    ),
    ("CONFIG_KEY_NODE_ERROR", "__pregel_node_error"),
    ("PUSH", "__pregel_push"),
    ("PULL", "__pregel_pull"),
    ("ROOT", "__root__"),
    ("NS_SEP", "|"),
    ("NS_END", ":"),
    ("CONF", "configurable"),
    ("NULL_TASK_ID", "00000000-0000-0000-0000-000000000000"),
    ("OVERWRITE", "__overwrite__"),
    ("_TAG_HIDDEN", "langsmith:hidden"),
];

const CHECKPOINT_COORDINATE_KEYS: &[&str] = &[
    "CONFIG_KEY_THREAD_ID",
    "CONFIG_KEY_CHECKPOINT_NS",
    "CONFIG_KEY_CHECKPOINT_ID",
    "CONFIG_KEY_CHECKPOINT_MAP",
];

const RESERVED: &[&str] = &[
    "_TAG_HIDDEN",
    "INPUT",
    "INTERRUPT",
    "RESUME",
    "ERROR",
    "ERROR_SOURCE_NODE",
    "NO_WRITES",
    "SNAPSHOT_BUMPS",
    "CONFIG_KEY_SEND",
    "CONFIG_KEY_READ",
    "CONFIG_KEY_CHECKPOINTER",
    "CONFIG_KEY_STREAM",
    "CONFIG_KEY_CHECKPOINT_MAP",
    "CONFIG_KEY_RESUMING",
    "CONFIG_KEY_REPLAY_STATE",
    "CONFIG_KEY_TASK_ID",
    "CONFIG_KEY_CHECKPOINT_ID",
    "CONFIG_KEY_CHECKPOINT_NS",
    "CONFIG_KEY_TIMED_ATTEMPT_OBSERVER",
    "CONFIG_KEY_RESUME_MAP",
    "CONFIG_KEY_STRICT_RESUME",
    "CONFIG_KEY_STREAM_MESSAGES_V2",
    "PUSH",
    "PULL",
    "NS_SEP",
    "NS_END",
    "CONF",
];

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = module.py();
    let constants = PyModule::new(py, "langgraph._internal._constants")?;
    constants.setattr("__doc__", "Constants used for Pregel operations.")?;

    let sys = PyModule::import(py, "sys")?;
    constants.add("sys", sys.clone())?;
    let intern = sys.getattr("intern")?;
    for (name, value) in INTERNED {
        constants.add(*name, intern.call1((*value,))?)?;
    }

    let typing = PyModule::import(py, "typing")?;
    constants.add("Literal", typing.getattr("Literal")?)?;
    constants.add("cast", typing.getattr("cast")?)?;

    let coordinate_values = CHECKPOINT_COORDINATE_KEYS
        .iter()
        .map(|name| constants.getattr(*name))
        .collect::<PyResult<Vec<_>>>()?;
    constants.add(
        "_CHECKPOINT_COORDINATE_KEYS",
        PyTuple::new(py, coordinate_values)?,
    )?;

    let reserved_values = RESERVED
        .iter()
        .map(|name| constants.getattr(*name))
        .collect::<PyResult<Vec<_>>>()?;
    constants.add("RESERVED", PyFrozenSet::new(py, reserved_values)?)?;

    module.add_submodule(&constants)
}

#[cfg(test)]
mod tests {
    use pyo3::{prelude::*, types::PyModule};

    use super::{CHECKPOINT_COORDINATE_KEYS, INTERNED, RESERVED, register};

    #[test]
    fn constants_keep_values_interning_coordinate_order_and_reserved_membership() {
        Python::initialize();
        Python::attach(|py| -> PyResult<()> {
            let parent = PyModule::new(py, "_langgraph_native")?;
            register(&parent)?;
            let constants = parent.getattr("_constants")?;
            assert_eq!(
                constants.getattr("__name__")?.extract::<String>()?,
                "langgraph._internal._constants"
            );

            let sys = PyModule::import(py, "sys")?;
            let intern = sys.getattr("intern")?;
            for (name, value) in INTERNED {
                let constant = constants.getattr(*name)?;
                assert_eq!(constant.extract::<String>()?, *value);
                assert!(constant.is(&intern.call1((*value,))?));
            }

            let coordinate_values = CHECKPOINT_COORDINATE_KEYS
                .iter()
                .map(|name| constants.getattr(*name)?.extract::<String>())
                .collect::<PyResult<Vec<_>>>()?;
            let projected_coordinates = constants
                .getattr("_CHECKPOINT_COORDINATE_KEYS")?
                .extract::<Vec<String>>()?;
            assert_eq!(projected_coordinates, coordinate_values);

            let reserved = constants.getattr("RESERVED")?;
            assert_eq!(reserved.len()?, RESERVED.len());
            for name in RESERVED {
                let value = constants.getattr(*name)?;
                assert!(
                    reserved
                        .call_method1("__contains__", (value,))?
                        .is_truthy()?
                );
            }
            let non_reserved = constants.getattr("CONFIG_KEY_READ_STATE")?;
            assert!(
                !reserved
                    .call_method1("__contains__", (non_reserved,))?
                    .is_truthy()?
            );
            Ok(())
        })
        .expect("native Pregel constants should match the pinned owner");
    }
}
