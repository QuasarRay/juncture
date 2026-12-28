# Incremental native managed-value evidence: 5a502c4

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact pair

- Pair commit: `5a502c4b019479af1f1767e35791830dab91d26b`
- Candidate source commit: `e49e761e8f7314b6f548775c843c189789c89bc4`
- Candidate tree: `e7367f1ad492dff277859fcc2ffacd74f30bab33`
- Native source commit: `2827438c57b99e2787955d5ccf9e0225408239b4`
- Native source tree: `7d06b9fefc1b1a07169a7e2d7e4f339b68a35e55`

The pair has the required `Native-Source` trailer and unchanged candidate tree. Its `langgraph` extensions were built from the staged paired workspace with Rust 1.97.0 on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10. The [3.11](pair-build-cp311.json), [3.12](pair-build-cp312.json), [3.13](pair-build-cp313.json) and [3.14](pair-build-cp314.json) build receipts independently verify their matching artifact digests.

## Work completed

`managed/base.rs` implements managed-value class checks through PyO3 and Python's `inspect.isclass` and `issubclass` behavior. `last_value.rs` registers the helper on the existing private extension. `managed/base.py` loads the extension during schema discovery and dispatches the existing `is_managed_value` operation without changing its source-visible declaration.

## Verification

- `cargo fmt --all -- --check` passed.
- `cargo test --workspace --locked --offline` passed 13 tests, with 0 failures.
- `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` passed.
- The exact-pair staged builds and independent receipt verification passed on all four supported CPython versions.
- The paired-build harness tests pass: 3 passed.
- Upstream `tests/test_managed_values.py` passed on each interpreter: 1 test per version.
- An instrumented `StateGraph` schema-discovery probe observed two calls to the Rust helper.
- The full no-service `libs/langgraph/tests` suite passed on all four interpreters: **3,524 passed, 43 skipped and all 58 snapshots** on each. CPython 3.12.16 reported 354 warnings; 3.11.18, 3.13.18 and 3.14.10 reported 358 each. All runs had zero failures or errors. See the [CPython 3.11](test-langgraph-nodocker-cp311.xml), [3.12](test-langgraph-nodocker-cp312.xml), [3.13](test-langgraph-nodocker-cp313.xml) and [3.14](test-langgraph-nodocker-cp314.xml) JUnit reports.
- Static candidate declarations and paths report 0 differences. The native projection audit has 175 missing paths, 0 extra paths and one workspace-membership mismatch; the complete 199-path projection remains open. See the [identity audit](identity-audit.md).

This is one native schema-discovery slice. It does not establish full LangGraph test, native API or repository parity. Service-backed and downstream lanes have not been rerun on this pair.
