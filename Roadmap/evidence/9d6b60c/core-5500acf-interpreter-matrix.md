# Exact pair 5500acf: downstream interpreter matrix

This matrix is for candidate pair `5500acf7fca56d4dfe0fbe644899b757579d8dfe` with native source `1885b9d8d93f9482067f87c38c752c6a5e56ccc3`. The paired wheels were built from those exact commits for CPython 3.11–3.14; receipts are linked in the [evidence index](README.md).

## Core service-backed suite

All 6,028 collected IDs pass or are upstream skips, and all 58 snapshots pass on each interpreter:

- CPython 3.11: **6,024 passed, 4 skipped** ([JUnit](test-langgraph-service-native-cp311-5500acf.xml)).
- CPython 3.12: **6,024 passed, 4 skipped** ([JUnit](test-langgraph-service-native-cp312-5500acf.xml)).
- CPython 3.13: **6,024 passed, 4 skipped** ([JUnit](test-langgraph-service-native-cp313-5500acf.xml)).
- CPython 3.14: **6,022 passed, 6 skipped** ([JUnit](test-langgraph-service-native-cp314-5500acf.xml)). Its two extra remote-graph cases pass separately ([E2E JUnit](remote-graph-e2e-native-cp314-5500acf.xml)).

## Downstream package runs

| Package and lane | CPython 3.11 | CPython 3.12 | CPython 3.13 | CPython 3.14 |
| --- | --- | --- | --- | --- |
| Redis checkpoint | 303 passed ([JUnit](checkpoint-native-5500acf-cp311.xml)) | 303 passed ([JUnit](checkpoint-native-5500acf-cp312.xml)) | 303 passed ([JUnit](checkpoint-native-5500acf-cp313-final.xml)) | 298 passed, 5 upstream skips ([JUnit](checkpoint-native-5500acf-cp314-final.xml)) |
| SQLite checkpoint | 197 passed ([JUnit](checkpoint-sqlite-native-5500acf-cp311.xml)) | 197 passed ([JUnit](checkpoint-sqlite-native-5500acf-cp312.xml)) | 197 passed ([JUnit](checkpoint-sqlite-native-5500acf-cp313.xml)) | 197 passed ([JUnit](checkpoint-sqlite-native-5500acf-cp314.xml)) |
| Prebuilt | 461 passed, 16 snapshots ([JUnit](prebuilt-native-5500acf-cp311.xml)) | 461 passed, 16 snapshots ([JUnit](prebuilt-native-5500acf-cp312.xml)) | 461 passed, 16 snapshots ([JUnit](prebuilt-native-5500acf-cp313.xml)) | 456 passed, 3 upstream skips, 16 snapshots ([JUnit](prebuilt-native-5500acf-cp314.xml)) |
| CLI unit and template URL tests | 784 passed ([JUnit](cli-native-5500acf-cp311-final.xml)) | 784 passed ([JUnit](cli-native-5500acf-cp312-final.xml)) | 784 passed ([JUnit](cli-native-5500acf-cp313-final.xml)) | 784 passed ([JUnit](cli-native-5500acf-cp314-final.xml)) |
| Checkpoint conformance wrapper | 1 passed ([JUnit](checkpoint-conformance-native-5500acf-cp311-final.xml)) | 1 passed ([JUnit](checkpoint-conformance-native-5500acf-cp312.xml)) | 1 passed ([JUnit](checkpoint-conformance-native-5500acf-cp313-final.xml)) | 1 passed ([JUnit](checkpoint-conformance-native-5500acf-cp314-final.xml)) |
| Checkpoint PostgreSQL 15 | 436 passed ([JUnit](checkpoint-postgres15-native-5500acf-cp311.xml)) | 436 passed ([JUnit](checkpoint-postgres15-native-5500acf-cp312.xml)) | 436 passed ([JUnit](checkpoint-postgres15-native-5500acf-cp313.xml)) | 436 passed ([JUnit](checkpoint-postgres15-native-5500acf-cp314.xml)) |
| Checkpoint PostgreSQL 16 | 436 passed ([JUnit](checkpoint-postgres16-native-5500acf-cp311.xml)) | 436 passed ([JUnit](checkpoint-postgres16-native-5500acf-cp312.xml)) | 436 passed ([JUnit](checkpoint-postgres16-native-5500acf-cp313.xml)) | 436 passed ([JUnit](checkpoint-postgres16-native-5500acf-cp314.xml)) |

The Redis 3.14 skips are the documented Python 3.14 compatibility cases. The prebuilt 3.14 skips are the three Pydantic v1 cases. CLI test runs used a temporary `docker-compose --version --short` shim for the capability probe; they did not deploy Compose. PostgreSQL tests hardcode `localhost:5441`; complete runs therefore use one database test process at a time.

The standalone JSONPlus module passes **126 tests** on CPython 3.11 and 3.13 and **121 tests with 5 upstream skips** on CPython 3.14. Reports: [3.11](checkpoint-jsonplus-native-5500acf-cp311.xml), [3.13](checkpoint-jsonplus-native-5500acf-cp313.xml), [3.14](checkpoint-jsonplus-native-5500acf-cp314.xml). Its 3.12 cases are included in the full Redis checkpoint run.

The Python SDK unit selection passes **711 tests with 55 integration IDs deselected** on CPython 3.11–3.14. Reports: [3.11](sdk-unit-native-5500acf-cp311.xml), [3.12](sdk-unit-native-5500acf-cp312.xml), [3.13](sdk-unit-native-5500acf-cp313.xml), [3.14](sdk-unit-native-5500acf-cp314.xml). The [CPython 3.11 receipt](sdk-5500acf-cp311.json) records the exact installed core and SDK wheel digests plus both passing selections. The exact-pair local API integration selection passes **55 tests** on all four interpreters: [3.11](sdk-integration-native-5500acf-cp311.xml), [3.12](sdk-integration-native-5500acf-cp312.xml), [3.13](sdk-integration-native-5500acf-cp313.xml), [3.14](sdk-integration-native-5500acf-cp314.xml). The 3.11, 3.13 and 3.14 runs used the pinned four-graph fixture and API port 2024; the official licensed Compose deployment remains a separate gate.

## Conformance callback comparison

On each CPython 3.11–3.14 interpreter, the candidate and pinned LangGraph oracle match all **343 product callbacks**: memory 120, SQLite 69, PostgreSQL 15 77 and PostgreSQL 16 77. All 16 comparisons pass, for **1,372 callbacks per side** across the matrix. See the [callback comparison receipts](conformance/README.md).

## Remaining cells and parity gaps

At this revision, the Python SDK unit and local API integration selections pass on all four interpreters. Licensed API deployment/Compose lanes, non-Linux builds, the two supplemental SDK reconnect programs and the independent Rust-backed extended conformance profile remain open. The static Python candidate API/layout comparison is clean, but the paired native repository projection still lacks **154 required paths** and one workspace membership; this prevents a full repository parity claim.
