# Core suite run: `_chain_future` pair `c5b18ec`, CPython 3.11–3.14

## Exact input

- Pair commit: `c5b18ecd875edbf79bda0ce05adbaea63f6718e9`
- Candidate tree: `8e0a907e30cc429761b5c9248ee17f3230f52b69`
- Native source/tree: `2f5fe717251aca10a15c6820cde2c799f2735359` / `3cfd6bb7c9c5aca80de701f925f01d4f85a641e7`
- All four build receipts bind the native binary digest to these Git objects and verify: [CPython 3.11](pair-build-c5b18ec-cp311.json), [3.12](pair-build-c5b18ec-cp312.json), [3.13](pair-build-c5b18ec-cp313.json), [3.14](pair-build-c5b18ec-cp314.json).
- Static candidate API/layout comparison reports **0 differences**. The native projection reports **154 required paths missing**, no extra paths and one workspace-membership mismatch.

## Native future-chain checks

The paired native extension passes eight direct `_chain_future` checks on CPython 3.11, 3.12, 3.13 and 3.14. These cover same-loop result transfer, cross-loop callback scheduling, concurrent-to-asyncio transfer, cancellation propagation, a closed destination loop and exact invalid-type errors. The sync and async Pregel reference-count checks pass on CPython 3.11: [JUnit report](future-refcount-native-cp311-c5b18ec.xml). The unchanged upstream `tests/test_channels.py` file passes **39 tests** on CPython 3.12 with the same pair: [JUnit report](test-channels-native-c5b18ec-cp312.xml).

## Service-backed core suite

The complete `libs/langgraph/tests` selection ran with the paired native extension loaded, four pytest workers, the example app served by the local development API, and disposable PostgreSQL 16.16 and Redis 7 services.

| Interpreter | Collected | Passed | Skipped | Failures | Snapshots | Duration | JUnit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| CPython 3.11.18 | 6,028 | 6,024 | 4 | 0 | 58 | 150.67 s | [report](test-langgraph-service-native-cp311-c5b18ec.xml) |
| CPython 3.12.16 | 6,028 | 6,024 | 4 | 0 | 58 | 148.62 s | [report](test-langgraph-service-native-cp312-c5b18ec.xml) |
| CPython 3.13.18 | 6,028 | 6,024 | 4 | 0 | 58 | 149.88 s | [report](test-langgraph-service-native-cp313-c5b18ec.xml) |
| CPython 3.14.10 | 6,028 | 6,022 | 6 | 0 | 58 | 151.96 s | [report](test-langgraph-service-native-cp314-c5b18ec.xml) |

The four ordinary skips are the benchmark, manual deployment integration, CI-timeout tracing and type-check-only cases. CPython 3.14 has two additional upstream skips for its server dependency guard. Both remote-graph cases pass against the same local API when only that exact version skip is removed: **2 passed, 0 skipped** ([JUnit report](remote-graph-e2e-native-cp314-c5b18ec.xml)). This exercises all 6,028 collected IDs on every interpreter, with the same four ordinary skips on each.

## Test isolation regression fixed

The first Rust run on pair `30e0b8c` passed 47 tests, but repetition exposed intermittent warning-category identity failures in the constants test. It had captured warnings through Python's process-wide warning recorder while the Rust tests share one interpreter. Pair `c5b18ec` changes that unit test to record the generated `warn` call locally and verify its category, message and stack level without modifying the shared warning hook. The Rust test target then passed **30 consecutive runs**; the full locked workspace test command, formatting and Clippy also pass.

The earlier pair `0b8247e` passed direct behavior smoke checks but used opaque C callback closures that captured futures. With garbage collection disabled, the full CPython 3.11 service suite found 158 retained `SyncPregelLoop` objects: **6,023 passed, 4 skipped, 1 failed**. The failed run is retained at [JUnit report](test-langgraph-service-native-cp311-0b8247e.xml). Pair `c5b18ec` uses Python-managed closures for callbacks that retain futures; the focused sync/async refcount tests and all four full service runs now pass.

## Rust workspace

In native worktree revision `2f5fe717251aca10a15c6820cde2c799f2735359`, `cargo fmt --all -- --check` passes, `cargo test --workspace --all-features --locked -j2` passes **47 tests**, and `cargo clippy --workspace --all-targets --all-features --locked -- -D warnings` passes.

This verifies native future-chain callback registration and reference lifecycle, along with the full service-backed core suite for this exact pair. The downstream package lanes and remaining native projection paths are still open.
