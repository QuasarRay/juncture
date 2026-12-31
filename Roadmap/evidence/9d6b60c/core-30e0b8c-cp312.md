# Core suite run: `_chain_future` pair `30e0b8c`, CPython 3.11–3.14

## Exact input

- Pair commit: `30e0b8c8c44b7ac52d402f58eebee7917ade93c9`
- Candidate tree: `8e0a907e30cc429761b5c9248ee17f3230f52b69`
- Native source/tree: `56dc87ac366986eba6cd7b04d6f323a798796721` / `1b40383407ea19686084e3f8c341981f7522dda2`
- All four build receipts bind the native binary digest to these Git objects and verify: [CPython 3.11](pair-build-30e0b8c-cp311.json), [3.12](pair-build-30e0b8c-cp312.json), [3.13](pair-build-30e0b8c-cp313.json), [3.14](pair-build-30e0b8c-cp314.json).
- Static candidate API/layout comparison reports **0 differences**. The native projection reports **154 required paths missing**, no extra paths and one workspace-membership mismatch.

## Native future-chain checks

The paired native extension passes eight direct `_chain_future` checks on CPython 3.11, 3.12, 3.13 and 3.14. These cover same-loop result transfer, cross-loop callback scheduling, concurrent-to-asyncio transfer, cancellation propagation, a closed destination loop and exact invalid-type errors. The sync and async Pregel reference-count checks pass on CPython 3.11: [JUnit report](future-refcount-native-cp311-30e0b8c.xml). The unchanged upstream `tests/test_channels.py` file passes **39 tests** on CPython 3.12 with the same pair: [JUnit report](test-channels-native-30e0b8c-cp312.xml).

## Service-backed core suite

The complete `libs/langgraph/tests` selection ran with the paired native extension loaded, four pytest workers, the example app served by the local development API, and disposable PostgreSQL 16.16 and Redis 7 services.

| Interpreter | Collected | Passed | Skipped | Failures | Snapshots | Duration | JUnit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| CPython 3.11.18 | 6,028 | 6,024 | 4 | 0 | 58 | 151.23 s | [report](test-langgraph-service-native-cp311-30e0b8c.xml) |
| CPython 3.12.16 | 6,028 | 6,024 | 4 | 0 | 58 | 149.28 s | [report](test-langgraph-service-native-cp312-30e0b8c.xml) |
| CPython 3.13.18 | 6,028 | 6,024 | 4 | 0 | 58 | 149.88 s | [report](test-langgraph-service-native-cp313-30e0b8c.xml) |
| CPython 3.14.10 | 6,028 | 6,022 | 6 | 0 | 58 | 152.15 s | [report](test-langgraph-service-native-cp314-30e0b8c.xml) |

The four ordinary skips are the benchmark, manual deployment integration, CI-timeout tracing and type-check-only cases. CPython 3.14 has two additional upstream skips for its server dependency guard. Both remote-graph cases pass against the same local API when only that exact version skip is removed: **2 passed, 0 skipped** ([JUnit report](remote-graph-e2e-native-cp314-30e0b8c.xml)). This exercises all 6,028 collected IDs on every interpreter, with the same four ordinary skips on each.

## Regression caught and fixed

The immediately preceding pair `0b8247e` passed direct behavior smoke checks but used opaque C callback closures that captured futures. With garbage collection disabled, the full CPython 3.11 service suite found 158 retained `SyncPregelLoop` objects: **6,023 passed, 4 skipped, 1 failed**. The failed run is retained at [JUnit report](test-langgraph-service-native-cp311-0b8247e.xml). Pair `30e0b8c` uses Python-managed closures for callbacks that retain futures; the focused sync/async refcount tests and all four full service runs now pass.

## Rust workspace

In native worktree revision `56dc87ac366986eba6cd7b04d6f323a798796721`, `cargo fmt --all -- --check` passes, `cargo test --workspace --all-features --locked -j2` passes **47 tests**, and `cargo clippy --workspace --all-targets --all-features --locked -- -D warnings` passes.

This verifies native future-chain callback registration and reference lifecycle, along with the full service-backed core suite for this exact pair. The downstream package lanes and remaining native projection paths are still open.
