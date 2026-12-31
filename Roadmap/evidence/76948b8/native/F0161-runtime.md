# F0161 · Python runtime dispatch

## Pair and implementation

Candidate pair `76948b800f4fc3417abcc488696bb2b35780a899` links Python source `1f2234181fbabdd88fea82749778ac2b62dc750b` to native source `e1e14546cd23e5934a72447d184a6d1e5cc16c3f`. The Python `InMemoryCache` declaration and method signatures remain unchanged. Its existing constructor dynamically loads `_langgraph_native` when a wheel provides it, constructs `_NativeInMemoryCache` with the selected Python serializer, and leaves the original Python storage path active when no extension is present.

The Rust `NativeInMemoryCache` wrapper delegates get/set/clear to the Rust `InMemoryCache` implementation. Serialization calls use the Python serializer passed by the owner so cached values retain LangGraph's tagged serialization behavior.

## Evidence

- Python API/layout projection: zero static differences (`Roadmap/identity.py` against candidate pair `76948b8`).
- Native projection: 144 required paths missing plus one workspace membership mismatch. The F0161 cache memory path is present.
- `cargo fmt --all -- --check`: pass.
- `cargo check --offline --locked --workspace`: pass.
- `cargo test --offline --locked --workspace -- --test-threads=1`: 74 LangGraph tests and 9 checkpoint tests pass.
- CPython 3.12 native wheel build: pass; see [build receipt](build-py312.json).
- Runtime dispatch through `_NativeInMemoryCache`: confirmed.
- Unchanged cache graph tests: 8 passed with the offline guard and zero blocked requests; see [focused evidence](../cache-owner/README.md).
- No-extension Python fallback set/get/clear round trip: pass.

## Diagnostics and remaining checks

The first default parallel `cargo test --offline --locked --workspace` run had 73/74 LangGraph tests pass and one failure in `constants::tests::deprecated_type_aliases_warn_and_return_the_types_module_value`, asserting warning class identity. That test passed by itself, and all 83 workspace tests passed with `--test-threads=1`. This points to shared embedded-Python test state; a clean parallel run is still desirable.

`cargo clippy --offline --locked --workspace --all-targets -- -D warnings` fails on dead-code warnings for `serde`, `aget`, `aset`, and `aclear` in the included cache-base trait. The runtime bridge itself compiles; the warning needs a crate-local allowance or actual use that does not alter the public contract.

The complete core matrix passed on the preceding pair `b26ef3f` before the loader code was moved into the existing constructor body. The full matrix on this exact pair remains to be rerun. Full package/platform coverage and the remaining native projection paths are open.
