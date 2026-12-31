# Core suite run: pair `eb9060f`, CPython 3.11–3.14

## Exact input

- Pair commit: `eb9060f03eec067bcbcf1489ac5ca7408257f371`
- Candidate source/tree: `f85f3a2279d61d4ba32e2e94e6110ef777c675a8` / `d6d221c7a11327e7772464926016d2d142612583`
- Native source/tree: `55fc1a7abab6b8b16a6d3066047d69c6f94dfed6` / `5aab15036949f67d1af404bbd4dff68301d612f9`
- All four build receipts bind the native binary digest to this exact pair and verify: [CPython 3.11](pair-build-eb9060f-cp311.json), [3.12](pair-build-eb9060f-cp312.json), [3.13](pair-build-eb9060f-cp313.json), [3.14](pair-build-eb9060f-cp314.json).
- Static candidate API and layout comparison reports **0 differences**. The native projection reports **154 required paths missing, no extra paths and one workspace-membership mismatch**.

## Native future-state copy checks

The paired native extension passes a six-case smoke check on CPython 3.11, 3.12, 3.13 and 3.14. The cases cover result transfer, exact `concurrent.futures.CancelledError` conversion and arguments, source cancellation, an already-complete destination, a cancelled destination, and the assertion for a pending source. The upstream `tests/test_channels.py` file passes **39 tests** with the CPython 3.12 paired extension loaded: [JUnit report](test-channels-native-eb9060f-cp312.xml).

## Service-backed core suite

The complete `libs/langgraph/tests` selection ran with the paired native extension loaded, four pytest workers, the example app served by the local development API, and disposable PostgreSQL 16.16 and Redis 7 services.

| Interpreter | Collected | Passed | Skipped | Failures | Snapshots | Duration | JUnit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| CPython 3.11.18 | 6,028 | 6,024 | 4 | 0 | 58 | 150.76 s | [report](test-langgraph-service-native-cp311-eb9060f.xml) |
| CPython 3.12.16 | 6,028 | 6,024 | 4 | 0 | 58 | 149.07 s | [report](test-langgraph-service-native-cp312-eb9060f.xml) |
| CPython 3.13.18 | 6,028 | 6,024 | 4 | 0 | 58 | 149.39 s | [report](test-langgraph-service-native-cp313-eb9060f.xml) |
| CPython 3.14.10 | 6,028 | 6,022 | 6 | 0 | 58 | 152.04 s | [report](test-langgraph-service-native-cp314-eb9060f.xml) |

The four ordinary skips are the benchmark, manual deployment integration, CI-timeout tracing and type-check-only cases. CPython 3.14 has two additional upstream skips for its server dependency guard. Both remote-graph tests pass against the same local API when only that exact version skip is removed: **2 passed, 0 skipped** ([JUnit report](remote-graph-e2e-native-cp314-eb9060f.xml)). This exercises all 6,028 collected IDs on every interpreter, with the same four ordinary skips on each.

## Rust workspace

In the native worktree, `cargo fmt --all -- --check` passes, `cargo test --workspace --all-features --locked -j2` passes **46 tests**, and `cargo clippy --workspace --all-targets --all-features --locked -- -D warnings` passes.

This verifies the async future state-copy owner and the full service-backed core suite for this pair. The downstream package matrix and the remaining native projection paths are still open.
