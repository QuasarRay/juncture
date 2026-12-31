# Roadmap 26.6: Native owner checks

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Current native revision: 1885b9d

- Candidate pair: `5500acf7fca56d4dfe0fbe644899b757579d8dfe`, candidate tree `8e0a907e30cc429761b5c9248ee17f3230f52b69`.
- Native revision: `1885b9d8d93f9482067f87c38c752c6a5e56ccc3`, native tree `8c6403615d5883a98f8135d960d42f2525c58845`.
- The constants warning-category resolver now recovers from partial initialization by checking the public `langgraph.warnings` module before native fallback. A Rust regression covers that import state. The Python docstring expectation in the replay test is compatible with CPython 3.12.
- Formatting, locked workspace build, Clippy with warnings denied and the full locked workspace test command pass; the workspace has **48 Rust tests**.
- The paired CPython 3.12 wheel receipt verifies. The complete LangGraph service suite and downstream package results are recorded in [the exact pair run](core-5500acf-cp312.md).
- The native projection audit still has **154 of 199 required paths missing**, no extras and one workspace membership mismatch. Roadmap 26.6 remains open.

## Previous native verification: 55fc1a7

## Scope and provenance

- Historical candidate source: `f85f3a2279d61d4ba32e2e94e6110ef777c675a8`, paired in `eb9060f03eec067bcbcf1489ac5ca7408257f371`.
- Historical native revision: `55fc1a7abab6b8b16a6d3066047d69c6f94dfed6`, tree `5aab15036949f67d1af404bbd4dff68301d612f9`, on `codex/native-projection-26-6`.
- The native branch adds exact Rust owners for the internal cache, public constants, public typing variables, fields, retry, replay state, queues, scratchpad and timeout helpers; warning classes and formatting; the `langgraph._internal` and `langgraph.pregel` owners; `version`; the legacy `langgraph.utils` namespace; and the empty checkpoint serde namespace. The public constants module preserves its export tuple, interned values, deprecated `Send`/`Interrupt` lookup, deprecated private constant lookup, warning category and unknown-attribute error. The native typing submodule preserves all nine TypeVar bounds, variance, defaults, names, module metadata and the six-name export tuple.
- The latest native branch also owns `get_config`, `get_store` and `get_stream_writer`; the Python wrappers preserve their signatures and fallback implementation.
- The latest native branch owns both `errors._mark_invalid_resume` and `errors.is_invalid_resume`; the Python functions preserve their signatures and fallback, and the predicate checks exact identity with `True`.
- The latest native branch also owns `errors.create_error_message`; the Python wrapper preserves the existing keyword-only signature and delegates only when the extension is loaded.
- The latest native branch also owns `_future._convert_future_exc`; the Python wrapper preserves the existing signature and uses the Python fallback when the native extension is absent. The native conversion checks exact class identity, preserves exception arguments, and returns other exception objects unchanged.
- The latest native branch also owns `_future._get_loop`; its Python wrapper preserves the existing signature and fallback, while native code calls `get_loop()` and falls back to `_loop` only when getter lookup raises `AttributeError`.
- The latest native branch also owns `_future._set_concurrent_future_state`; its Python wrapper preserves the existing signature and fallback. Native code copies completed results, converts exceptions through the existing helper, propagates cancellation and raises the same assertion for a pending source.
- The latest native branch also owns `_future._copy_future_state`; its Python wrapper preserves the existing signature and fallback. Native code keeps the destination-done and destination-cancelled shortcuts, requires a completed source, copies results and converted exceptions, and propagates source cancellation.
- The native path audit reports **155 differences: 154 of 199 required paths missing, no extra paths and one workspace-membership mismatch**. Forty-five required paths are present.

The new tests exercise `LastValue` empty, single and concurrent updates; configured exception type and message; missing-value reads; `LastValueAfterFinish` transitions; internal and public constants; deprecated private constant and type aliases; retry classification; shared logger ownership; package version lookup; timeout coercion and canonical errors; field typing markers, dataclass defaults, Pydantic hint extraction and updates, annotation caching; the frozen, slotted, keyword-only `PregelScratchpad`; warning inheritance, version defaults, arbitrary metadata sequences, exception arguments, class docs and annotations; replay namespace visit tracking and sync/async historical checkpoint selection; async queue wakeup and cancellation cleanup, synchronous FIFO and future waiter behavior; empty package owners; and cache freezing, mapping order, depth limits, `tobytes()` objects and protocol-five cache keys. They compare object identity for the shared missing sentinel.

## Verification

All commands ran in the native worktree with an isolated target directory and the temporary directory set to `/dev/shm` because `/tmp` was full:

- `cargo fmt --all -- --check` — passed.
- `cargo build --workspace --all-features --locked` — passed.
- `cargo test --workspace --all-features --locked` — passed: 38 Rust tests, zero failures; checkpoint doctests had no examples.
- `cargo clippy --workspace --all-targets --all-features --locked -- -D warnings` — passed.

After adding config accessors, the same format, locked build and Clippy commands pass, and `cargo test --workspace --all-features --locked` passes **40 Rust tests**. After native invalid-resume marking and checking, those checks pass with **41 tests**. After native error-message formatting, they pass with **42 tests**. After native future exception conversion, `cargo fmt --all -- --check`, the locked workspace build, Clippy with warnings denied and `cargo test --workspace --all-features --locked` pass with **43 tests**. The exact pair receipt verifies on CPython 3.12.16. The complete channel test file passes **39 tests**; the no-service core suite passes **3,524**, skips **43** and verifies all **58 snapshots**; and the full service-enabled core suite passes **6,024**, skips **4** and verifies all **58 snapshots**, including database-backed and remote-graph cases. See [pair receipt](pair-build-5fb522f-cp312.json), [exact-pair run record](core-5fb522f-cp312.md), [no-service JUnit report](test-langgraph-core-nodocker-native-cp312-5fb522f.xml) and [service JUnit report](test-langgraph-service-native-cp312-5fb522f.xml). Earlier config pair’s **106 focused tests** are recorded in [its run report](core-cd08350-cp312.md).

This verifies the current two-crate workspace and these native module contracts. It does not close 26.6: **154 required native paths remain missing**, and workspace membership is mismatched. Full native API/repository parity and the complete LangGraph suite remain open.

## Previous pair: future loop lookup

Pair `71ec52436a9b5b669648a6b8b655a501e6a8312b` binds candidate `3df50e73c02018aac767ae3df1d57b891a95c216` to native revision `9a92dfa61b46ae8643ef7cf4e51b726eb05ff2aa`. The static candidate API and layout comparison reports **0 differences**. The native helper contract and smoke test pass; `test_channels.py` passes **39 tests**; the service-enabled core suite passes **6,024**, skips **4** and verifies **58 snapshots**; and the workspace passes formatting, Clippy and all **44 Rust tests**. The native projection still has **154 required paths missing** and one workspace-membership mismatch. See [pair receipt](pair-build-71ec524-cp312.json), [run record](core-71ec524-cp312.md), [channel JUnit report](test-channels-native-71ec524-cp312.xml) and [service JUnit report](test-langgraph-service-native-cp312-71ec524.xml).

## Previous pair: concurrent future state copy

Pair `018eb1744d9194571e91d325ebd4060f4994c933` binds candidate `90f696ab257bb1f393211e6bf1ae3eeaf6a4731b` to native revision `473104490d860b900695d9e59622c1c76c8aff80`. The static candidate API and layout comparison reports **0 differences**. The native helper copies a result, converts a stored exception, propagates cancellation and raises on a pending source. Its Rust contract and native smoke tests pass on CPython 3.11–3.14; `test_channels.py` passes **39 tests**; the service-enabled core suite passes all IDs on all four interpreters, including two CPython 3.14 remote-graph cases run separately after removing only the upstream version skip. All **58 snapshots** pass. The workspace passes formatting, Clippy and all **45 Rust tests**. The native projection still has **154 required paths missing** and one workspace-membership mismatch. See [pair receipts](pair-build-018eb17-cp311.json), [CPython 3.12 receipt](pair-build-018eb17-cp312.json), [CPython 3.13 receipt](pair-build-018eb17-cp313.json), [CPython 3.14 receipt](pair-build-018eb17-cp314.json), [run record](core-018eb17-cp312.md), [channel JUnit report](test-channels-native-018eb17-cp312.xml) and [CPython 3.14 remote-graph report](remote-graph-e2e-native-cp314-018eb17.xml).

## Current pair: async future state copy

Pair `eb9060f03eec067bcbcf1489ac5ca7408257f371` binds candidate `f85f3a2279d61d4ba32e2e94e6110ef777c675a8` to native revision `55fc1a7abab6b8b16a6d3066047d69c6f94dfed6`. The static candidate API and layout comparison reports **0 differences**. The native helper contract and six-case smoke check pass on CPython 3.11–3.14. `test_channels.py` passes **39 tests**. The service-enabled core suite collects **6,028 IDs** on every interpreter: CPython 3.11–3.13 each pass **6,024**, skip **4** and verify all **58 snapshots**; CPython 3.14 passes **6,022**, skips **6** and verifies the same snapshots. Its two version-skipped remote-graph tests pass separately against the local API, so all IDs are exercised. The workspace passes formatting, Clippy with warnings denied and all **46 Rust tests**. The native projection still has **154 required paths missing** and one workspace-membership mismatch. See [pair receipts](pair-build-eb9060f-cp311.json), [CPython 3.12 receipt](pair-build-eb9060f-cp312.json), [CPython 3.13 receipt](pair-build-eb9060f-cp313.json), [CPython 3.14 receipt](pair-build-eb9060f-cp314.json), [run record](core-eb9060f-cp312.md), [channel JUnit report](test-channels-native-eb9060f-cp312.xml) and [CPython 3.14 remote-graph report](remote-graph-e2e-native-cp314-eb9060f.xml).

## Paired upstream constants checks

Candidate revision `c11c005cf2234686f717e94341587eb45c9dd40a` routes deprecated constant lookups through the paired extension when available. Pair `41d798ef75fcc957f3dc34bb426830872b382d8e` binds that candidate to this native revision without changing the candidate tree. The paired build receipt verifies for CPython 3.12.16. With the native extension loaded, the upstream `libs/langgraph/tests/test_deprecation.py` file passes **27 tests, 0 failures, 1 environment warning**. The report and receipt are indexed in [identity audit evidence](identity-audit.md#constants-compatibility-pair).

The same pair passes the complete no-service `libs/langgraph/tests` run in a fresh locked CPython 3.12.16 environment: **3,524 passed, 43 skipped, 0 failed**, with all 58 snapshots passing. The test process loaded `constants.py` from candidate `c11c005` and `_langgraph_native` from the exact paired binary. See the [run record](core-41d798e-cp312.md) and [JUnit report](test-langgraph-core-nodocker-native-cp312-clean.xml).

Pair `3db1c6c60a4643067c1c883294b94b9cd2269c5a` adds the native typing module. Its CPython 3.12.16 paired build receipt verifies, the native TypeVar smoke check passes, and the complete no-service core suite again passes **3,524 tests with 43 skips and all 58 snapshots**. See [the pair receipt](pair-build-3db1c6c-cp312.json) and [JUnit report](test-langgraph-core-nodocker-native-cp312-3db1.xml). The Python module remains unchanged; the native typing submodule is currently a mirrored binding surface.

Pair `a035b05ff6460c3046c30b7f115c9319f0d4f2eb` adds native marking alongside `errors_is_invalid_resume`. Its native test requires the marker to be the exact Python `True` singleton and rejects integers or objects that compare equal to `True`. The paired runtime smoke check, focused 15-test interruption selection and complete no-service core suite pass; see [the exact pair receipt](pair-build-a035b05-cp312.json) and [run report](core-a035b05-cp312.md).

Pair `ab22b82871013dbbe6c8448cb42a69d926364006` adds native error-message formatting. Its Rust test checks custom `__format__`, the exact troubleshooting URL and propagation of a missing `.value` error. The paired CPython 3.12.16 build receipt verifies; `test_channels.py` and the complete no-service core suite pass.
