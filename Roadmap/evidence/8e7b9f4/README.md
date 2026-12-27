# State graph source and entrypoint validation

Candidate `8e7b9f457665315d208eb0fd3e4a52a6c1830186` is paired with native source `b21108beac364eba2d86df1ddd68005303fc659c`. Their candidate and native trees are `6dfd231a19c2447dbcd1b7de3d4d249746a8f373` and `dc4afd21318ac96b9a88f9eee687291a5f4bcb49`. Pair inspection and the CPython 3.12.16 build receipt pass. The native binary SHA-256 is `7f21927d9863e5abe0d7bc5f16124b3319d14f2a258718364731cf36cb676e15`.

This remains a partial implementation of Roadmap 03.6. `StateGraph.validate()` delegates two checks to private Rust helpers: unknown edge sources and a missing START entrypoint. Both preserve the upstream `ValueError` class, text and order. The Python graph API and method signatures are unchanged. Edge and branch targets, declared Command destinations, reserved names and post-compile warnings remain open.

## Verification

- The native contract and upstream `test_graph_validation` / `test_graph_validation_with_command` cases pass **4 tests**. This includes a local regression for a missing entrypoint, since the pinned upstream module does not have a dedicated no-entrypoint case. Report: [graph validation](graph-validation-cp312.xml).
- The full native contract and unchanged upstream `tests/test_utils.py` pass **107 tests**, with one pytest compatibility warning. Report: [native and utilities](native-utils-cp312.xml).
- The complete no-service upstream `tests/test_pregel.py` module passes **485 tests**, with **40 snapshots passed** and 28 warnings. It ran with `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`. Report: [Pregel module](pregel-no-service-cp312.xml).
- `cargo fmt --all -- --check`, `cargo test -p langgraph --locked` (**3 passed**), and `cargo clippy -p langgraph --locked --all-targets -- -D warnings` pass. Ruff check and format pass for the changed Python wrapper and native contract.
- The extension was rebuilt from the paired native revision for CPython 3.12.16. [Build receipt](pair-build-cp312.json) links the output bytes to the exact pair; `parity/pair.py verify` passes.

The full core suite, service lanes, other supported Python versions, and the remaining 03.6 validation cases were not rerun or implemented here. This evidence does not establish full LangGraph test, API or repository parity.
