# State graph validation parity

Candidate `3cabda8081b1af73aa5f6ccc6a5c012bc397d134` is paired with native source `555f31dd91e6772c921e90ac550927e0b8ecfb64`. Their candidate and native trees are `e8cd7cdcc2eff7d190681a48ca4cdd76871675b3` and `488a77b7efefeb854ae2006b088526581698b01e`. Pair inspection and the CPython 3.12.16 build receipt pass. The native binary SHA-256 is `45821818759696f88d290a138438a8e3d65afc562a725ce79a4cdb629b8d8ba6`.

Roadmap 03.6 is complete on this pair. Private Rust helpers now validate reserved node names, unknown edge sources and targets, missing START entrypoints, conditional branch targets, and destinations declared by `Command[Literal[...]]`. `StateGraph.validate()` and `StateGraph.add_node()` keep their upstream signatures and error behavior. Mutations after compilation continue to emit the original logger warnings.

## Verification

- Seven native contract cases and the upstream `test_graph_validation` / `test_graph_validation_with_command` cases pass **9 tests**. This includes START and END, both reserved namespace separators, branch and edge targets, declared Command destinations and post-compile node/edge/branch warnings. Report: [graph validation](graph-validation-cp312.xml).
- The full native contract and unchanged upstream `tests/test_utils.py` pass **112 tests**, with one pytest compatibility warning. Report: [native and utilities](native-utils-cp312.xml).
- The complete no-service upstream `tests/test_pregel.py` module passes **485 tests**, with **40 snapshots passed** and 28 warnings. It ran with `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`. Report: [Pregel module](pregel-no-service-cp312.xml).
- `cargo fmt --all -- --check`, `cargo test -p langgraph --locked` (**3 passed**), and `cargo clippy -p langgraph --locked --all-targets -- -D warnings` pass. Ruff check and format pass for the changed Python wrapper and native contract.
- The extension was rebuilt from the paired native revision for CPython 3.12.16. [Build receipt](pair-build-cp312.json) links the output bytes to the exact pair; `parity/pair.py verify` passes.

The full core suite, service lanes, other supported Python versions, and the remaining LangGraph roadmap steps were not rerun here. Completing 03.6 does not establish full test, API or repository parity.
