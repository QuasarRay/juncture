# Incremental native projection evidence: 2ca7213

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact pair

- Pair commit: `2ca72136f757847eb76990b61ca84e916775a11a`
- Candidate source commit: `c8486571f2ecc1ee239fc607f11a59cbf58c108c`
- Candidate tree: `cefc3b9e16cec9ef7a37b9ab01f2770e9156379c`
- Native source commit: `dd0f0a83ee5665716c776bd67b938154fd621afe`
- Native source tree: `651a03d080861174385df2c9d9d3705134c9bee0`

`parity/pair.py inspect` verifies the two parents and matching `Native-Source` trailer. The pairing commit preserves the candidate tree. The paired build stages the complete Cargo workspace from the native parent, builds offline with Rust 1.97.0 and CPython 3.12.16, and passes receipt verification. The artifact and [receipt](pair-build-cp312.json) are recorded here. Artifact SHA-256: `cf02df12c22821d3e78dbafdcb1e28e9839338abf763bf8cee30706b43f24354`.

## Work completed

The Redis key, checkpoint record-copy and JSON-plus helper modules now live at their projected `libs/checkpoint` owners. `libs/langgraph` imports those exact files through private Rust module paths. The `langgraph-checkpoint` 4.4.2 manifest and lock entry are present. Paired source staging now includes the full `libs` workspace so Cargo can resolve all listed members from a clean build directory.

## Verification

- Rust formatting check passed.
- `cargo test --workspace --locked --offline`: 11 passed, 0 failed. The checkpoint package itself currently has no standalone tests; its helper tests run through the `langgraph` crate.
- `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` passed.
- `parity/tests/test_pair.py`: 3 passed, including full-workspace staging and path rejection.
- With the recorded artifact loaded, the unchanged upstream `tests/test_channels.py` passed all 39 tests.
- The complete service-enabled `libs/langgraph/tests` suite passed on CPython 3.12.16: **6,024 passed, 4 skipped, 0 failures or errors**, with all 58 snapshots passing. The local test API loaded the pinned `app` graph. The [JUnit report](test-langgraph-full-services-native-cp312.xml) contains the four upstream skips: manual benchmark, manual LangSmith Deployment test, CI-timeout tracing case and type-check-only case. A preliminary service run without the test API is preserved in [its report](test-langgraph-services-native-cp312.xml); the final full run passed the remote graph cases.
- The no-service full core selection passed on CPython 3.11.18, 3.13.18 and 3.14.10: **3,524 passed, 43 skipped** and all 58 snapshots on each interpreter. See the [3.11](test-langgraph-nodocker-cp311.xml), [3.13](test-langgraph-nodocker-cp313.xml) and [3.14](test-langgraph-nodocker-cp314.xml) JUnit reports. Their native artifacts were built and receipt-verified from this exact pair: [3.11 receipt](pair-build-cp311.json), [3.13 receipt](pair-build-cp313.json), [3.14 receipt](pair-build-cp314.json).
- The full `libs/prebuilt` lane passed with `LANGGRAPH_TEST_FAST=0` and PostgreSQL/Redis available: **461 passed**, all 16 snapshots. See the [JUnit report](test-prebuilt-full-native-cp312.xml). The earlier 269-case report is the package's fast-default selection.
- `libs/checkpoint` passed with Redis available: **303 passed, 0 skipped**. See the [service-backed JUnit report](test-checkpoint-services-native-cp312.xml).
- The full `libs/checkpoint-sqlite` lane passed with optional core delta modules imported: **197 passed, 0 skipped**. The TTL refresh test passed on retry after one timing-sensitive first attempt. See the [complete JUnit report](test-checkpoint-sqlite-complete-native-cp312.xml).
- `libs/checkpoint-postgres` passed against pgvector/PostgreSQL 15 and 16: **436 passed, 0 skipped** on each version, including the optional core integration cases. See the [PostgreSQL 15](test-checkpoint-postgres-complete-pg15-native-cp312.xml) and [PostgreSQL 16](test-checkpoint-postgres-complete-pg16-native-cp312.xml) JUnit reports.
- `libs/checkpoint-conformance`: 1 passed. See the [JUnit report](test-checkpoint-conformance-native-cp312.xml). This package wrapper does not close the extended Rust-backed callback fixture.
- `libs/cli`: 784 passed using a temporary `docker-compose --version --short` shim reporting `2.39.0`. See the [JUnit report](test-cli-native-cp312.xml). No Compose deployment was run.
- `libs/sdk-py`: 711 normal tests and 55 in-memory API integration tests passed. See the [normal](test-sdk-py-native-cp312.xml) and [integration](test-sdk-py-integration-native-cp312.xml) JUnit reports. The focused remote graph report contains 37 passed and one manual deployment skip.
- The no-service core, fast prebuilt and partial storage reports are retained as earlier selections; the service-backed and full-package reports above are the current complete CPython 3.12 lanes.

## Remaining projection gap

The native identity audit reports 180 differences: 179 required paths are missing, there are no extra paths, and workspace membership differs. The native tree has 16 Rust files and two of seven required library manifests; the workspace lists two of seven required packages. Only 20 of the required 199 native paths are present. The exact counts are in [identity-audit.md](identity-audit.md). Roadmap 26.6 remains open; this evidence does not establish full test, API or repository parity.

The non-core package interpreter/platform matrix, licensed deployment tests, CLI Compose deployment, SDK reconnect programs and extended Rust-backed conformance remain open. The passing Python suites do not establish native Rust execution for every public API path.
