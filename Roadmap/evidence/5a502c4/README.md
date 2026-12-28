# Incremental native managed-value evidence: 5a502c4

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact pair

- Pair commit: `5a502c4b019479af1f1767e35791830dab91d26b`
- Candidate source commit: `e49e761e8f7314b6f548775c843c189789c89bc4`
- Candidate tree: `e7367f1ad492dff277859fcc2ffacd74f30bab33`
- Native source commit: `2827438c57b99e2787955d5ccf9e0225408239b4`
- Native source tree: `7d06b9fefc1b1a07169a7e2d7e4f339b68a35e55`

The pair has the required `Native-Source` trailer and unchanged candidate tree. Its CPython 3.12.16 `langgraph` extension was built from the staged paired workspace with Rust 1.97.0. The [build receipt](pair-build-cp312.json) independently verifies artifact SHA-256 `cf0aef3df2a3ac4bfd9b216d76b97e7b1630d898aaf73566d3c6d3225228d8d7`.

## Work completed

`managed/base.rs` implements managed-value class checks through PyO3 and Python's `inspect.isclass` and `issubclass` behavior. `last_value.rs` registers the helper on the existing private extension. `managed/base.py` loads the extension during schema discovery and dispatches the existing `is_managed_value` operation without changing its source-visible declaration.

## Verification

- `cargo fmt --all -- --check` passed.
- `cargo test --workspace --locked --offline` passed 13 tests, with 0 failures.
- `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` passed.
- The exact-pair staged build and independent receipt verification passed.
- The paired-build harness tests pass: 3 passed.
- Upstream `tests/test_managed_values.py` passed: 1 test.
- An instrumented `StateGraph` schema-discovery probe observed two calls to the Rust helper.
- The full no-service `libs/langgraph/tests` suite passed on CPython 3.12.16: **3,524 passed, 43 skipped, 354 warnings**, with all **58 snapshots passed** and zero failures or errors. See the [JUnit report](test-langgraph-nodocker-cp312.xml).
- Static candidate declarations and paths report 0 differences. The native projection audit has 175 missing paths, 0 extra paths and one workspace-membership mismatch; the complete 199-path projection remains open. See the [identity audit](identity-audit.md).

This is one native schema-discovery slice. It does not establish full LangGraph test, native API or repository parity. Service-backed lanes and the remaining cross-interpreter checks have not been rerun on this pair.
