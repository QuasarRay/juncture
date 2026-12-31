# Native cache owner and lint evidence · `b1a8c84`

Candidate pair: `b1a8c846d20c8655d1f2179699ae696fc1a35362`. Native source: `79db50ea5c7ebdfa29f0e6bfe3f19ce567e5c9d1`. Candidate tree: `2929e746c6ef51df030f7988cdfb3d25d060e0b5`. Native tree: `a22271cb26165cef2242e8ffef203ce93bfae8be`. Pair inspection confirms the second parent and `Native-Source` trailer.

The native change scopes `#[allow(dead_code)]` to the cache contract module included by the core crate. The checkpoint crate still owns the complete serializer and async contract; the allowance only covers contract methods that the core crate does not call. This clears the core crate lint without changing runtime behavior or the Python owner surface.

- `cargo fmt --all -- --check` passes.
- `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` passes.
- `cargo test --offline --locked --workspace -- --test-threads=1` passes: 74 core tests and 9 checkpoint tests.
- The CPython 3.12 wheel has SHA-256 `6318410bab219e935a74332d0168d17d5e472df3ed955c032923ebc8aeb4d656`. Its installed extension matches the wheel payload byte-for-byte and constructs `_NativeInMemoryCache` from the existing `langgraph.cache.memory.InMemoryCache` owner.

See [Rust validation](rust-validation.json), [wheel receipt](wheel-py312.json), [runtime verification](runtime-py312.json), [candidate Python identity](../identity-python.txt), and [native projection](../identity-native.txt). The native projection remains open: 144 required native paths are missing and workspace membership differs.
