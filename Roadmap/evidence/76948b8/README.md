# Juncture pair `76948b8` · native cache runtime bridge

Candidate pair `76948b800f4fc3417abcc488696bb2b35780a899` pairs candidate source `1f2234181fbabdd88fea82749778ac2b62dc750b` (tree `2929e746c6ef51df030f7988cdfb3d25d060e0b5`) with native source `e1e14546cd23e5934a72447d184a6d1e5cc16c3f` (tree `db2401ebe5584de87dcf702d50cec36d1cb21a8f`). The reference is LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Verified

- Rust owner F0161 is wired into the native extension as `_NativeInMemoryCache`. The existing Python `InMemoryCache` constructor loads the extension when present and keeps the upstream pure-Python implementation as fallback. Loader code stays inside the existing method, so the static Python API/layout projection reports **zero differences**.
- The CPython 3.12 wheel was built offline. Its receipt is [here](native/build-py312.json); the Rust binary digest is `2dfcb7eae27cbfce21866af1402c6d4d82148f9355ef71a8333c6296fea0c0a7`, and the wheel digest is `bb8746edd239202ec638dc02a28b4f7a444870ada83f6399a79e863b2e9d807b`.
- All **8/8** unchanged `test_delta_channel_node_cache.py` cases pass with `_NativeInMemoryCache` confirmed active. The offline-network receipt has zero blocked or simulated requests: [cache-owner evidence](cache-owner/README.md).
- The pure-Python fallback passes a no-extension set/get/clear round trip.
- The native workspace passes `cargo fmt --all -- --check`, `cargo check --offline --locked --workspace`, and serialized `cargo test --offline --locked --workspace -- --test-threads=1` (74 core tests and 9 checkpoint tests).
- The native identity projection reports 145 differences: 144 required paths remain missing and the workspace membership differs. F0161's cache memory path is present. See [identity output](identity-native.txt).

## Open on this pair

The complete core matrix has not been rerun after the loader relocation; the immediately preceding pair `b26ef3f` passed all 6,028 CPython 3.12 core IDs on both sides. The full package matrix, other interpreter/platform rows, supplemental workflows, independent Rust-backed extended conformance, licensed service behavior, distributed-agent lanes, and exact native repository/API layout remain open. `cargo clippy --offline --locked --workspace --all-targets -- -D warnings` currently fails because the included cache-base trait has unused `serde`, `aget`, `aset`, and `aclear` methods in the core crate. The initial parallel Rust test run also had one intermittent Python warning-category identity failure; the test passed alone and all 83 workspace tests passed serially. Both diagnostics are recorded in [F0161 runtime evidence](native/F0161-runtime.md).
