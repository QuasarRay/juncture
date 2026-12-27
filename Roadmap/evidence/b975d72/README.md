# State graph endpoint validation

Candidate `b975d72331314dbeb20ae26f14bf76f249538f74` is paired with native source `cb73f21c295247fb5d5eaa91f56a991be9c6b031`. Their candidate and native trees are `073df56e12dbbf9a906c396781c4b79d301600a1` and `9584171354c6a2cefaefb02cfa68851fecf98daf`. Pair inspection and the CPython 3.12.16 build receipt pass. The native binary SHA-256 is `19e19dea5f22371d62495437ee4891cedd82f025ba84d490e37755183d25c73f`.

This remains a partial implementation of Roadmap 03.6. `StateGraph.validate()` now delegates these checks to private Rust helpers: unknown edge sources, missing START entrypoints, unknown conditional branch targets, unknown static edge targets, and destinations declared by `Command[Literal[...]]`. Error classes, messages and validation order match the source behavior. The Python graph API and method signatures are unchanged. Reserved node names and post-compile warnings remain open.

## Verification

- Five native regressions plus the upstream `test_graph_validation` and `test_graph_validation_with_command` cases pass **7 tests**. Reports: [graph validation](graph-validation-cp312.xml).
- The full native contract and unchanged upstream `tests/test_utils.py` pass **110 tests**, with one pytest compatibility warning. Report: [native and utilities](native-utils-cp312.xml).
- The complete no-service upstream `tests/test_pregel.py` module passes **485 tests**, with **40 snapshots passed** and 28 warnings. It ran with `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`. Report: [Pregel module](pregel-no-service-cp312.xml).
- `cargo fmt --all -- --check`, `cargo test -p langgraph --locked` (**3 passed**), and `cargo clippy -p langgraph --locked --all-targets -- -D warnings` pass. Ruff check and format pass for the changed Python wrapper and native contract.
- The extension was rebuilt from the paired native revision for CPython 3.12.16. [Build receipt](pair-build-cp312.json) links the output bytes to the exact pair; `parity/pair.py verify` passes.

The full core suite, service lanes, other supported Python versions, and the remaining reserved-name and post-compile warning cases were not rerun or implemented here. This evidence does not establish full LangGraph test, API or repository parity.
