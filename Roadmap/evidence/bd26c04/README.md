# Roadmap 04.3: exact MsgPack allowlist decisions

Pinned upstream: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact source pair

- Candidate: `bd26c049d11b24af436b8dd9054dfd0e6db04ecc`
- Native source: `dc318129f20334c5b9181e5e3730c5bdfdd6f709`
- Candidate tree: `82e0053cc1187998f79d138027d5110f49a431cf`
- Native tree: `8def6d5c5a650158874b276d254aec1bf3828b6f`
- CPython: 3.12.16
- Artifact SHA-256: `2e3d8738377dab37ace45f362cd6de1a030a0584c32040381cb32cad2d8f6985`

## Results

- The paired Rust helper matches only exact `(module, class name)` entries. The Python serializer still owns warning/event emission and safe payload fallback; the native lookup grants no extra types.
- The [allowlist contract](allowlist-contract.py) compares pinned upstream, candidate Python fallback and candidate native behavior for exact allow, exact block, strict block and permissive allow. It verifies reconstructed versus fallback data shape, exact warning count and event payload. A repeated blocked load emits no second warning.
- Unchanged upstream allowlist and warning cases P0049, P0050, P0051, P0054, P0062, P0065 and P0073 pass: **7 passed**. JUnit: [allowlist selections](allowlist-cp312.xml).
- The unchanged upstream `tests/test_jsonplus.py` module passes **126 tests**. JUnit: [full JSONPlus module](test-jsonplus-full-cp312.xml).
- `cargo fmt --all` completed; `cargo test --workspace`: **8 passed**; Clippy with warnings denied passed; Ruff passed for the serializer and contract.
- Pair inspection and build receipt verification pass. The paired extension and receipt are [native-cp312.so](native-cp312.so) and [native-cp312.json](native-cp312.json).

## Scope boundary

This implements exact matching for explicit type allowlists and verifies strict/permissive behavior. The remaining JSONPlus serializer policies and full LangGraph test, API and repository parity are still open.
