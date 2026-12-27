# State graph source validation

Candidate `cd4b5c68543c8d5e5a51503654d89813d182336b` is paired with native source `63c5c278b4de63858e15c294e06b1e3c630c41b4`. Their candidate and native trees are `85d21d66559798acfb562eb22c8c09c040676dd5` and `db458641e25c5f125d210307883b1a15d0412be7`. Pair inspection and the CPython 3.12.16 build receipt pass. The native binary SHA-256 is `83656a953c7cba27b58aad099b39a9db781da1fc0a1560df2e6cc01b678d0ec6`.

This is a partial implementation of Roadmap 03.6. `StateGraph.validate()` now delegates the unknown-edge-source check to a private Rust helper and preserves the upstream `ValueError` message. The Python graph API and method signature are unchanged. Entrypoint and edge target validation, branch target validation, declared Command destinations, reserved names and post-compile warnings remain open.

## Verification

- The regression was first run against the previous pair: the upstream error still occurred, but the native dispatch assertion failed as expected. With the new pair, the native contract plus the unchanged upstream `test_graph_validation` and `test_graph_validation_with_command` pass **3 tests**. Report: [graph validation](graph-validation-cp312.xml).
- The full native contract and unchanged upstream `tests/test_utils.py` pass **106 tests**, with one pytest compatibility warning. Report: [native and utilities](native-utils-cp312.xml).
- The complete no-service upstream `tests/test_pregel.py` module passes **485 tests**, with **40 snapshots passed** and 28 warnings. It ran with `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`. Report: [Pregel module](pregel-no-service-cp312.xml).
- `cargo fmt --all -- --check`, `cargo test -p langgraph --locked` (**3 passed**), and `cargo clippy -p langgraph --locked --all-targets -- -D warnings` pass. Ruff check and format pass for the changed Python wrapper and native contract.
- The extension was rebuilt from the paired native revision for CPython 3.12.16. [Build receipt](pair-build-cp312.json) links the output bytes to the exact pair; `parity/pair.py verify` passes.

An initial broad `test_pregel.py` attempt omitted `NO_DOCKER=true`, so it selected unavailable PostgreSQL and Redis fixtures. It reported 225 PostgreSQL setup errors and four failures before interruption. That run is not counted; the complete supported no-service rerun above passes.

The full core suite, service lanes, other supported Python versions, and the remaining 03.6 validation cases were not rerun or implemented here. This evidence does not establish full LangGraph test, API or repository parity.
