# Response schema validation — pair `340afed`

## Scope and pinned owners

This evidence closes the selected Roadmap 11.8 slice against LangGraph
`2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

- Pair commit: `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b`; tree
  `907ee769f22ef7ca917fbc84e5379bd7123ee043`.
- Candidate source: `7a62e2483574c51133cebdad4c5762c3e5e735ca`.
- Native source: `559c0cefffb58fff6bdabcf52ff7747bfccd9444`; tree
  `beeed66df1696416e73838cb9e612f167cf63903`.
- Python owner `A06391` / `F0434` is
  `libs/langgraph/langgraph/types.py::_validate_resume`.
- Rust owner is `libs/langgraph/langgraph/types.rs::types_validate_resume`.
- Exact upstream owners are P3743, P3748 and P3646 in
  `libs/langgraph/tests/test_interruption.py`.

`parity/pair.py inspect` and build-receipt verification pass. Candidate,
native and reference tree and lock pins verify. The CPython 3.12.16 paired
extension SHA-256 is
`cdc40166eb44a7efd3f9724dc75281fa8abe12f58d882a353974c054981cd4e5`; the
wheel SHA-256 is
`aad4fe0f73c4d53213eb66de03feb44af7418a0f5979426dab24864fb25e642b`.
See [pair inspection](pair-inspect.json), [build receipt](pair-build-cp312.json),
[receipt verification](pair-verify.json), [wheel receipt](langgraph-wheel-cp312.json),
and [pin verification](pins-verified.txt).

## Expected and observed behavior

| Check | Expected | Observed |
| --- | --- | --- |
| P3743, invalid answer with a parallel valid answer | Preserve the invalid task's pending state and error classification while allowing an eligible peer answer to complete. | Passed once on candidate and once on reference. |
| P3748, invalid resume classification | Recognize only the upstream invalid-resume validation error; unrelated errors stay unrelated. | Passed once on candidate and once on reference. |
| P3646, response schema | Validate the answer against the Pydantic response schema and preserve the upstream result. | Passed once on candidate and once on reference. |
| Direct adapter probe | Return valid parsed values, mark Pydantic `ValidationError`, and propagate unrelated exceptions without marking them. | Candidate and reference agree on all outputs and classifications. The candidate calls the paired helper three times; the reference has no native helper. |

The Python wrapper keeps the upstream signature
`(adapter: TypeAdapter[Any], value: Any) -> Any`. It calls the paired helper
only when the native module is loaded and keeps the original Python fallback.
The Rust helper delegates to `adapter.validate_python`, calls the supplied
marker only for the supplied Pydantic `ValidationError` class, and returns the
same error. Other exceptions propagate unchanged. The direct probe wraps only
the private native function to count calls; it uses the real adapter and
validation errors. Its source, candidate observation, reference observation,
and comparison are [probe source](response-validation-probe.py),
[candidate result](clean/response-probe-candidate.json),
[reference result](clean/response-probe-reference.json), and
[clean comparison](clean/response-validation-compare.json).

Exact test receipts, event records and logs are available for both sides:

- P3743: [candidate](clean/P3743-candidate-py312-clean.json),
  [reference](clean/P3743-reference-py312-clean.json).
- P3748: [candidate](clean/P3748-candidate-py312-clean.json),
  [reference](clean/P3748-reference-py312-clean.json).
- P3646: [candidate](clean/P3646-candidate-py312-clean.json),
  [reference](clean/P3646-reference-py312-clean.json).

## Verification

- `cargo fmt --all -- --check` passes.
- `cargo test --workspace --all-targets --locked -- --test-threads=1` passes
  **58 Rust tests**.
- `cargo clippy --workspace --all-targets --all-features --locked -- -D warnings`
  passes.
- `cargo doc --workspace --no-deps --locked` passes.
- The paired CPython 3.12 wheel imports the candidate wrapper and paired native
  extension in the isolated candidate environment.
- P3743, P3748 and P3646 each pass once on candidate and once on pinned
  reference under CPython 3.12.16.
- Candidate static Python API and repository layout comparison reports **0
  differences**. The Rust projection reports **148 differences**: 147 required
  paths missing, no extras, and one workspace-membership mismatch (**52 of 199
  required paths present**). See [static identity](static-identity.txt) and
  [paired identity](paired-identity.txt).

## Changed paths

- Candidate: `libs/langgraph/langgraph/types.py`.
- Native source: `libs/langgraph/langgraph/types.rs`.
- Control records: `parity/pins.json`, this evidence directory and Roadmap
  execution/status entries.

## Outcome and next blocker

**11.8 is complete for the selected response-validation slice.** The broader
test suite, other response-schema forms, persistence backends, service and E2E
cases, integrations, conformance profiles, platform matrix, benchmarks and
native repository projection remain open. The separate selected 11.9 result is
in [drain-breakpoint evidence](drain-breakpoint.md).
