# Interrupt ID parity — pair `0c5b477`

## Scope and pinned owners

This closes Roadmap item 11.5 for the pinned LangGraph source at
`2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

- Candidate pair: `0c5b477b7059a0dbcb4b801427e646cfa0c421cc`, tree
  `bdcfe20b9b7fdfb70b0ab46895bef8060271148b`.
- Candidate source: `a0a4aca5148d7f7919e6b3d68de866d0f279dfbd`.
- Native source: `2c9c1031bd7caf64d7d71716160199b0b368e92a`, tree
  `26cb014cd6740d7eb71ff5a883ded2eeca099558`.
- The pair's second parent is the native source, and its sole `Native-Source`
  trailer names that full SHA. `parity/pair.py inspect` and `verify` both pass.
- Exact Python owner: `A06326` in `F0434`,
  `libs/langgraph/langgraph/types.py::_interrupt_id`.

The upstream operation hashes UTF-8 bytes from the bare namespace when
`answered == 0`, and from `namespace + NS_SEP + answered` otherwise. Rust now
uses `xxhash-rust::xxh3::xxh3_128` at the matching `types.rs` projection. The
Python signature and module exports are unchanged. The candidate API/layout
check reports 0 differences.

## Expected and observed behavior

The pinned LangGraph function and the paired native implementation return the
same outputs for a non-ASCII namespace:

| Namespace | Answered | Expected and observed ID |
| --- | ---: | --- |
| `task:é` | 0 | `430125ce1de6e84b7b3e34af47fcc8e3` |
| `task:é` | 2 | `b1af105f4fbddce42d509cf8cc576b28` |

A CPython 3.12 probe replaced the Python digest function with a function that
raises. Both `_interrupt_id` calls still returned the expected values, proving
that the installed paired extension handled them. A configured nonexistent
native payload raises `ImportError`. Exact selectors P3445–P3447 pass once on
both the candidate pair and pinned reference, preserving legacy and complex
persisted IDs.

## Verification

- Rust: `cargo fmt --all -- --check`, Clippy with warnings denied, and
  `cargo doc --workspace --no-deps --locked` pass. The serial full workspace
  test command passes **55 tests**:
  `cargo test --workspace --all-targets --locked -- --test-threads=1`.
- Exact upstream selectors P3445, P3446 and P3447 each pass once through
  `parity/run.py` on the candidate and pinned reference, using CPython 3.12.16.
  Candidate receipts: [P3445](P3445-run.json), [P3446](P3446-run.json),
  [P3447](P3447-run.json). Reference receipts: [P3445](P3445-reference-run.json),
  [P3446](P3446-reference-run.json), [P3447](P3447-reference-run.json). Candidate
  event records sit beside the candidate receipts.
- The unchanged `test_interrupt_migration.py` passes **3/3**. The unchanged
  `test_interruption.py -k 'not postgres'` selection passes **45** memory and
  SQLite cases. PostgreSQL parametrizations were not available in this local
  run because no database service was running; they remain open in the full
  service matrix.
- A default parallel `cargo test --workspace --all-targets --locked` run had
  one failure in the existing
  `constants::tests::deprecated_type_aliases_warn_and_return_the_types_module_value`
  warning-category assertion. That test passes alone and the complete serial
  suite passes. The parallel shared-interpreter issue remains a separate Rust
  test-harness risk.

The exact CPython 3.12 build receipt is
[pair-build-cp312.json](pair-build-cp312.json). It records artifact SHA-256
`2f25f292321c4020b905c5ce31b520feb698eaba280938dd6d839509106f13da` and the
candidate/native commits above.

## Remaining gates

This closes only 11.5. The paired native layout audit still reports **148
missing required Rust paths** and one workspace-membership mismatch (**51 of
199 projection paths present**). The full LangGraph, SDK, CLI, conformance,
service, platform and benchmark matrices have not been rerun on this pair;
earlier-pair passes remain historical evidence. Other open interrupt items
remain in 11.1–11.4 and 11.6–11.9.
