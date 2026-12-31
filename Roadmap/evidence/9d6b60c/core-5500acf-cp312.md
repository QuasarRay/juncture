# LangGraph 1.3.6 parity run on pair 5500acf, CPython 3.12

## Exact inputs

- Candidate pair: `5500acf7fca56d4dfe0fbe644899b757579d8dfe`
- Candidate tree: `8e0a907e30cc429761b5c9248ee17f3230f52b69`
- Native source: `1885b9d8d93f9482067f87c38c752c6a5e56ccc3`
- Native tree: `8c6403615d5883a98f8135d960d42f2525c58845`
- Native artifact SHA-256: `5541faa243b2351f3a8d8f163fad52136a8fbda69a857d68dc60e2082e1b2aa1`
- The [CPython 3.11](pair-build-5500acf-cp311.json), [3.12](pair-build-5500acf-cp312.json), [3.13](pair-build-5500acf-cp313.json) and [3.14](pair-build-5500acf-cp314.json) build receipts bind each wheel and native artifact to the exact candidate and native Git inputs.

Pair inspection succeeds. The candidate API and file layout comparison reports **0 static differences**. The Rust projection audit remains open with **154 required paths missing**, no extra paths and one workspace membership mismatch.

## Native compatibility fix

The pair fixes an import-order failure when `langgraph.checkpoint.serde.jsonplus` loads while `langgraph.constants` is only partly initialized. The native warning category resolver now checks the public `langgraph.warnings` module before falling back to native warnings. The native regression passes in that partial-initialization case. Rust expectations for Python docstring indentation are aligned with CPython 3.12.16.

## Complete and package test results

- Core service-enabled suite: **6,024 passed, 4 skipped, 0 failed**; all **58 snapshots passed**. It collected all **6,028 IDs**. Report: [core service JUnit](test-langgraph-service-native-cp312-5500acf.xml).
- Redis checkpoint suite: **303 passed**. Report: [checkpoint JUnit](checkpoint-native-5500acf-cp312.xml).
- The complete JSONPlus module passes on CPython 3.11 and 3.13 (**126 each**); CPython 3.14 reports **121 passed, 5 skipped** for upstream unsupported cases. Reports: [3.11](checkpoint-jsonplus-native-5500acf-cp311.xml), [3.13](checkpoint-jsonplus-native-5500acf-cp313.xml), [3.14](checkpoint-jsonplus-native-5500acf-cp314.xml).
- SQLite checkpoint suite: **197 passed**. Report: [SQLite checkpoint JUnit](checkpoint-sqlite-native-5500acf-cp312.xml).
- Prebuilt suite: **461 passed**; all **16 snapshots passed**. Report: [prebuilt JUnit](prebuilt-native-5500acf-cp312.xml).
- SDK unit lane: **711 passed**, with **55 integration IDs deselected**. Report: [SDK unit JUnit](sdk-unit-native-5500acf-cp312.xml).
- SDK local API integration lane: **55 passed**. Report: [SDK integration JUnit](sdk-integration-native-5500acf-cp312.xml).
- CLI suite: **784 passed**, including five template URL integration cases. The run used the existing local `docker-compose --version --short` test shim and `/dev/shm` for temporary files. Report: [CLI JUnit](cli-native-5500acf-cp312-final.xml).
- Checkpoint conformance wrapper: **1 passed**. Report: [conformance JUnit](checkpoint-conformance-native-5500acf-cp312.xml).
- PostgreSQL 15 checkpoint suite: **436 passed**. Report: [PostgreSQL 15 JUnit](checkpoint-postgres15-native-5500acf-cp312.xml).
- PostgreSQL 16 checkpoint suite: **436 passed**. Report: [PostgreSQL 16 JUnit](checkpoint-postgres16-native-5500acf-cp312.xml).

The Rust workspace passes **48 tests**; `cargo fmt --all -- --check` and Clippy with warnings denied pass. Both PostgreSQL checkpoint version suites pass all **436 tests** on this exact pair.

## Cross-interpreter core service runs

- CPython 3.11: **6,024 passed, 4 skipped**; all **58 snapshots passed**. Report: [CPython 3.11 core service JUnit](test-langgraph-service-native-cp311-5500acf.xml).
- CPython 3.12: **6,024 passed, 4 skipped**; all **58 snapshots passed**. Report: [CPython 3.12 core service JUnit](test-langgraph-service-native-cp312-5500acf.xml).
- CPython 3.13: **6,024 passed, 4 skipped**; all **58 snapshots passed**. Report: [CPython 3.13 core service JUnit](test-langgraph-service-native-cp313-5500acf.xml).
- CPython 3.14: **6,022 passed, 6 skipped**; all **58 snapshots passed**. The two additional upstream remote-graph skips were run separately and **both passed** against the current local API. Reports: [CPython 3.14 core service JUnit](test-langgraph-service-native-cp314-5500acf.xml) and [remote-graph E2E JUnit](remote-graph-e2e-native-cp314-5500acf.xml).

## Product conformance callbacks

The current candidate compares exactly with the pinned LangGraph oracle for all **343 product callbacks** on CPython 3.12: memory **120**, SQLite **69**, PostgreSQL 15 **77** and PostgreSQL 16 **77**. The comparison receipts are [memory](conformance/memory-5500acf-compare.json), [SQLite](conformance/sqlite-5500acf-compare.json), [PostgreSQL 15](conformance/postgres15-5500acf-compare.json) and [PostgreSQL 16](conformance/postgres16-5500acf-compare.json).

## Cross-interpreter downstream package reruns

The latest exact pair now has full CLI results on CPython 3.11–3.14: **784 passed on each interpreter**, including the five template URL cases. The final reruns are [3.11](cli-native-5500acf-cp311-final.xml), [3.13](cli-native-5500acf-cp313-final.xml) and [3.14](cli-native-5500acf-cp314-final.xml); the CPython 3.12 receipt is [here](cli-native-5500acf-cp312-final.xml). Each run used a temporary `docker-compose --version --short` capability probe and did not deploy Compose.

The prebuilt suite passes **461 tests and 16 snapshots** on CPython 3.11–3.13; CPython 3.14 passes **456 tests, skips 3 unsupported Pydantic v1 cases and passes all 16 snapshots**. The [3.11](prebuilt-native-5500acf-cp311.xml), [3.13](prebuilt-native-5500acf-cp313.xml) and [3.14](prebuilt-native-5500acf-cp314.xml) reports complement the CPython 3.12 report above.

The complete Redis checkpoint suite passes **303 tests** on CPython 3.11–3.13 and **298 tests with 5 upstream skips** on 3.14. SQLite passes **197 tests** on each interpreter. Checkpoint conformance passes its **one test** on each interpreter. Their exact-pair reports are indexed in the [downstream interpreter matrix](core-5500acf-interpreter-matrix.md).

The checkpoint PostgreSQL suite passes **436 tests on both PostgreSQL 15 and 16** under CPython 3.11–3.14. The SDK unit selection passes **711 tests with 55 integration IDs deselected** on CPython 3.11–3.14. The local API integration selection passes all **55 tests** on CPython 3.11–3.14; see the [cross-interpreter run record](core-5500acf-interpreter-matrix.md) for all SDK JUnit links.

## Remaining gates

The native Rust repository projection still lacks 154 required paths and one workspace membership. The 5500acf native wheels and full service-enabled core suite pass on CPython 3.11–3.14, with 58 snapshots passing on every interpreter; the two 3.14 remote-graph E2E cases pass separately. SDK unit and local API integration selections pass on all four interpreters. Four upstream cases remain intentionally skipped on each interpreter (manual benchmark, licensed deployment integration, CI-timeout tracing case and type-check-only case); the 3.14 suite has two additional remote-graph cases, both covered by the focused E2E run. Non-Linux builds, licensed deployment/Compose, two supplemental SDK reconnect programs and the independent Rust-backed extended conformance profile are outside these results.
