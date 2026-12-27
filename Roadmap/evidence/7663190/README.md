# Conditional branch target validation

Candidate `7663190911d87139f94d8ed5ef9155428fb85b54` is paired with native source `bb6d562ba5438bf79899484e0f5728ba6ce8f619`. Their candidate and native trees are `0a9d97f355fc6ac3e4242ab4eb9a9320e9d62fb0` and `e052641c2b6dcee000f72138374b51ab1402bbec`. Pair inspection and the CPython 3.12.16 build receipt pass. The native binary SHA-256 is `eeb7240f14db3b64e4a1d3876fb7b7e3753bc23b98ac2c757114face682ba683`.

This partial Roadmap 03.6 pair added the source-specific error for an undeclared conditional branch target. `StateGraph.validate()` delegates the target membership check to a private Rust helper and preserves the source string and validation position. Later pairs extend validation to static edge targets and declared Command destinations.

## Verification

- The branch-target native regression and the two upstream graph validation tests pass **5 tests**. Report: [graph validation](graph-validation-cp312.xml).
- The full native contract and unchanged upstream `tests/test_utils.py` pass **108 tests**, with one pytest compatibility warning. Report: [native and utilities](native-utils-cp312.xml).
- The complete no-service upstream `tests/test_pregel.py` module passes **485 tests**, with **40 snapshots passed** and 28 warnings. Report: [Pregel module](pregel-no-service-cp312.xml).
- Rust format, unit tests (**3 passed**), and Clippy with warnings denied pass. Ruff check and format pass for the changed Python wrapper and native contract.
- The extension was rebuilt from the paired native revision for CPython 3.12.16. [Build receipt](pair-build-cp312.json) links the output bytes to the exact pair.

This intermediate pair did not cover static targets, declared Command destinations, reserved names, post-compile warnings, the full core suite or service lanes. It does not establish full parity.
