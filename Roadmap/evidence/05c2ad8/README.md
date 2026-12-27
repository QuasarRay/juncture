# Roadmap 04.1: typed serialization basics

Pinned upstream: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact source pair

- Candidate: `05c2ad89bc42fa2472d36215785dd4351d8f5692`
- Native source: `05a7606767063610d6f798c7a0aa27b7978e66e0`
- Candidate tree: `c3c278fc67a79aa657683e7695c37bf8399ea262`
- Native tree: `af0e755af6cd6c615e89caae183c9a9d336071b0`
- CPython: 3.12.16
- Artifact SHA-256: `7403e4886f931e273bba17895b08bfb0f8c0625df439c2f88ef7b017381d4ea5`

## Results

- `cargo fmt --all` completed.
- `cargo test --workspace`: **5 passed**. This includes MessagePack marker-boundary, Unicode and malformed-payload tests.
- `cargo clippy --workspace --all-targets -- -D warnings`: passed.
- Ruff check on `langgraph/checkpoint/serde/jsonplus.py`: passed.
- The unchanged upstream `test_serde_jsonplus`, `test_serde_jsonplus_bytes` and `test_serde_jsonplus_bytearray` tests: **3 passed**. The JUnit report is [serde-basic-cp312.xml](serde-basic-cp312.xml).
- The [typed process contract](typed-process-contract.py) passed for None, bytes, bytearray and seven strings. Each fixture was produced in one Python process, decoded and re-encoded in a second, then consumed in a third. The check compares both Python type and value; every standalone string payload is compared byte-for-byte with LangGraph's existing `_msgpack_enc`.
- Pair inspection and build receipt are [native-cp312.json](native-cp312.json). The paired extension is [native-cp312.so](native-cp312.so).

Pytest emitted the existing pytest-asyncio fixture-scope warning and an AnyIO deprecation warning; all selected tests passed.

## Scope boundary

This closes Roadmap 04.1 only. Structured constructors, malformed/unknown structured tags, allowlists, encryption and caches remain in 04.2–04.7. It does not claim full LangGraph test, API or repository parity.
