# Core suite run: pair `5fb522f`, CPython 3.12.16

## Exact input

- Pair commit: `5fb522fba5adbed61de810a46c72ac402df3b09f`
- Candidate source/tree: `538442850244e563fa4a7d8a236455bc4bb693bd` / `059544217baed9b4d612b66216fe3742df550a62`
- Native source/tree: `9b4adf7ef0907b5d4833f8b9acf82e8f2a91b362` / `5086650bfe2c7e8b539fc734a83568f720d8fe52`
- Native extension SHA-256: `4761e689750a62fecfc1adb9db28a14aca2a6444edfab933a5dd4c77b496e2a7`
- The pair build receipt verifies against the pair objects: [receipt](pair-build-5fb522f-cp312.json).
- Static candidate API and layout comparison: **0 differences**. Native projection: **154 required paths missing, no extra paths, and one workspace membership mismatch**.

## Checks

The native future exception conversion smoke check passes. The complete upstream `test_channels.py` file passes **39 tests** with the native extension loaded. See [channel JUnit report](test-channels-native-5fb522f-cp312.xml).

The complete no-service `libs/langgraph/tests` run used the locked CPython 3.12.16 environment, exact paired extension, four pytest workers, `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`:

- **3,524 passed**
- **43 skipped**
- **0 failed**
- **58 snapshots passed**

See [no-service JUnit report](test-langgraph-core-nodocker-native-cp312-5fb522f.xml). Service-dependent and remote-graph tests are not part of this selection.

The complete service-enabled `libs/langgraph/tests` selection also passes on CPython 3.12.16 with the paired native extension loaded, PostgreSQL 16.16 and Redis 7 from the managed core service runner, and the local `langgraph dev` API serving `tests/example_app/langgraph.json` as graph `app`:

- **6,024 passed**
- **4 skipped**
- **0 failed**
- **58 snapshots passed**

The run used four pytest workers and took 147.66 seconds. It covers the database-backed cases and all 38 collected `test_remote_graph.py` cases. The four upstream skips are the manual benchmark, LangSmith Deployment integration, CI-timeout tracing case and type-check-only case. See [service JUnit report](test-langgraph-service-native-cp312-5fb522f.xml).

The Rust workspace passes `cargo fmt --all -- --check`, `cargo test --workspace --all-features --locked -j2` (**43 passed**) and `cargo clippy --workspace --all-targets --all-features --locked -- -D warnings`.

This pair verifies the core suite only on CPython 3.12.16. Downstream package suites, other interpreters and non-Linux targets remain open for this pair, as does full native path and workspace parity.
