#[path = "any_value.rs"]
mod any_value;
#[path = "base.rs"]
mod base;
#[path = "binop.rs"]
mod binop;
#[path = "delta.rs"]
mod delta;
#[path = "ephemeral_value.rs"]
mod ephemeral_value;
#[path = "named_barrier_value.rs"]
mod named_barrier_value;
#[path = "topic.rs"]
mod topic;
#[path = "transcript.rs"]
mod transcript;
#[path = "untracked_value.rs"]
mod untracked_value;

use pyo3::prelude::*;

pub(crate) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    base::register(module)?;
    ephemeral_value::register(module)?;
    untracked_value::register(module)?;
    topic::register(module)?;
    transcript::register(module)?;
    binop::register(module)?;
    named_barrier_value::register(module)?;
    any_value::register(module)?;
    delta::register(module)?;
    Ok(())
}
