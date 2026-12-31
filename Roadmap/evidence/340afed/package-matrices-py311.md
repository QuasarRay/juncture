# CPython 3.11 package matrices — pair `340afed`

These are fresh candidate/reference runs for Juncture pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Each role used its package lock and exact product wheel. The API and installed wheel RECORD checks are linked below.

## Results

| Suite | IDs per side | Files | Exact comparison |
| --- | ---: | ---: | --- |
| LangGraph core unit | 6,028 (6,024 pass, 4 upstream skips) | 68 | [Core comparison](clean/core-unit-api-compare-py311.json) |
| Checkpoint | 303 | 5 | [Comparison](clean/checkpoint-unit-compare-py311.json) |
| Checkpoint conformance self-test | 1 | 1 | [Comparison](clean/checkpoint-conformance-unit-compare-py311.json) |
| Checkpoint SQLite | 197 | 10 | [Comparison](clean/checkpoint-sqlite-unit-compare-py311.json) |
| Checkpoint PostgreSQL 15.20 | 436 | 8 | [Comparison](clean/checkpoint-postgres15-unit-compare-py311.json) |
| Checkpoint PostgreSQL 16.16 | 436 | 8 | [Comparison](clean/checkpoint-postgres16-unit-compare-py311.json) |
| Prebuilt | 461 | 10 | [Comparison](clean/prebuilt-unit-compare-py311.json) |
| CLI unit | 784 | 17 | [Comparison](clean/cli-unit-compare-py311.json) |
| CLI template URL integration | 5 | 1 | [Comparison](clean/cli-template-compare-py311.json) |
| SDK unit | 711 | 44 | [Comparison](clean/sdk-unit-compare-py311.json) |
| SDK local API integration | 55 | 19 | [Comparison](clean/sdk-integration-compare-py311.json) |

Across those lanes, each role reconciles **9,417 test executions**: **9,413 passes and four matching upstream skips**. PostgreSQL 15 and 16 are counted as separate service profiles. Every exact comparison reports the same inventory IDs, file set, nodes, terminal outcomes and package origins.

Product checkpoint conformance is a separate callback matrix, not a pytest ID count. On CPython 3.11 each side passes all 343 callbacks across memory, SQLite and PostgreSQL 15/16; see the [callback evidence](clean/conformance-callbacks-py311/README.md).

## Receipts

- [Redis checkpoint candidate/reference matrices](clean/checkpoint-py311-artifacts)
- [SQLite candidate/reference matrices](clean/checkpoint-sqlite-py311-final-artifacts), [candidate origin audit](clean/sqlite-origin-candidate-cp311.json), and [reference origin audit](clean/sqlite-origin-reference-cp311.json)
- [PostgreSQL 15 candidate/reference matrices](clean/checkpoint-postgres15-py311-final-artifacts), [candidate origin audit](clean/postgres-origin-candidate-cp311.json), and [reference origin audit](clean/postgres-origin-reference-cp311.json)
- [PostgreSQL 16 candidate/reference matrices](clean/checkpoint-postgres16-py311-final-artifacts)
- [Prebuilt candidate/reference matrices](clean/prebuilt-py311-artifacts)
- [CLI candidate/reference matrices](clean/cli-py311-artifacts)
- [SDK unit matrices](clean/sdk-py-py311-artifacts)
- [SDK integration candidate run](clean/sdk-integration-py311-candidate-api312) and [reference run](clean/sdk-integration-py311-reference-api312)
- [CLI environments](clean/cli-environment-candidate-cp311.json) and [reference](clean/cli-environment-reference-cp311.json), [SDK environments](clean/sdk-py-environment-candidate-cp311.json) and [reference](clean/sdk-py-environment-reference-cp311.json)

The SDK integration clients ran under CPython 3.11. Their local API fixtures ran under the pinned pair's dependency-complete CPython 3.12 API environments because the SDK fixture imports LangChain, which is not part of the CPython 3.11 core lock. Candidate and reference servers loaded their respective package wheels.

The first SQLite run omitted the test companion `httpx==0.29.0`, so two files were skipped by upstream guards. The corrected role environments include that pinned test dependency and the core wheel; all 197 IDs pass. The first PostgreSQL 15 attempt had the same missing companion. A parallel PostgreSQL 16 attempt also hit the suite's hardcoded port 5441 after PostgreSQL 15 stopped. Those diagnostics are retained; only the final serial PostgreSQL 15/16 matrices linked above count.

This closes the listed CPython 3.11 pytest and CLI template URL lanes for this pair. Docker image builds and CLI template URL checks also pass on CPython 3.14, and package unit plus SDK local API integration matrices pass on CPython 3.13 and 3.14. JS/Jest under the frozen lock, JS/N-API, credential-gated CLI service starts and licensed deployments, cross-platform, SDK reconnect-script, independent Rust-backed extended-conformance, and full native-layout gates remain open. The native projection still reports 147 required paths missing and one workspace membership mismatch.
