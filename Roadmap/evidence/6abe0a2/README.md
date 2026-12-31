# Private native wheel and core-suite evidence: 6abe0a2

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact pair

- Pair commit: `6abe0a2e47e557660c2be1113fd9a2c7f61e7ec2`
- Candidate source commit: `4468e0da0766c4027e8bfc4777a1d808549e6cd8`
- Candidate tree: `84700388d6de40b7d0692108516ca5cb4c49c568`
- Native source commit: `2827438c57b99e2787955d5ccf9e0225408239b4`
- Native source tree: `7d06b9fefc1b1a07169a7e2d7e4f339b68a35e55`

The paired build puts the extension at `langgraph/.native/`. Candidate source loaders check that private resource directory and retain their source-tree fallback. No Python declaration or package path changed. `parity/wheels.py` validates the wheel tag, public package metadata, private payload, and every RECORD hash.

## Wheel and install checks

Four core wheels were built from this exact pair for CPython 3.11.18, 3.12.16, 3.13.18, and 3.14.10. Their wheel hashes, embedded native hashes, and Python tags are in `wheel-cp*.json`; `pair-build-cp*.json` links the exact embedded binary bytes to this pair. The files are retained beside the receipts.

The CPython 3.12 core, checkpoint, and SDK wheels were installed in both orders: SDK, checkpoint, core; then core, checkpoint, SDK. Both orders imported the installed graph and checkpoint code and ran an in-memory checkpointed graph. The native extension loaded from site-packages `langgraph/.native/`. The public import path `langgraph.channels._langgraph_native` was absent before and after the operation.

Uninstall probes confirm that removing the core distribution leaves checkpoint and SDK imports usable. Removing the checkpoint distribution leaves the core source and native payload files in place; importing the graph then reports the missing required `langgraph.cache.base` dependency. The wheel install manifest and exact probe programs are included here.

An external process probe observed two calls to the Rust `managed_is_value` function and recorded the process ID and binary digest. With the native payload moved aside in the disposable wheel environment, a new process failed the same operation with `ImportError: Juncture native extension is not installed`. The unmodified payload was restored after the negative check.

## Core suite

The locked no-service `libs/langgraph/tests` suite passed against the candidate source and its matching native artifact on all four interpreters. Each run used `NO_DOCKER=true`, `LANGGRAPH_TEST_FAST=0`, `LANGGRAPH_RUNTIME_EDITION=inmem`, four pytest workers, a clean pytest cache, and the package's frozen test lock.

- CPython 3.11.18: **3,524 passed, 43 skipped, 358 warnings; 58 snapshots passed**.
- CPython 3.12.16: **3,524 passed, 43 skipped, 358 warnings; 58 snapshots passed**.
- CPython 3.13.18: **3,524 passed, 43 skipped, 358 warnings; 58 snapshots passed**.
- CPython 3.14.10: **3,524 passed, 43 skipped, 358 warnings; 58 snapshots passed**.

The reports are [3.11](test-langgraph-nodocker-cp311.xml), [3.12](test-langgraph-nodocker-cp312.xml), [3.13](test-langgraph-nodocker-cp313.xml), and [3.14](test-langgraph-nodocker-cp314.xml). These are the no-service selections. The service and downstream expansion for this exact pair is recorded below.

## Identity limits

Static candidate path and declaration comparison reports **0 differences**. The native projection still reports **176 differences**: 175 missing required paths, no extra paths, and one workspace-membership mismatch. See the [paired identity audit](identity-audit.md). Full API and native repository parity remain open.

## Service and downstream expansion

These reports use the exact pair above. The full service-enabled core run on CPython 3.12.16 passed **6,024 tests, skipped 4 and passed all 58 snapshots**. The remote core E2E selection passed **37 tests and skipped 1**. See [core service](core-service-cp312.xml) and [remote E2E](remote-e2e-cp312.xml).

| Suite | CPython 3.12.16 | CPython 3.14.10 |
| --- | ---: | ---: |
| Checkpoint with Redis | 303 passed | 298 passed, 5 skipped |
| SQLite checkpoint | 197 passed | 197 passed |
| Prebuilt | 461 passed, 16 snapshots | 456 passed, 3 skipped, 16 snapshots |
| SDK normal selection | 711 passed, 55 deselected | 711 passed, 55 deselected |
| SDK local API integration | — | 55 passed |

PostgreSQL 15.20 and PostgreSQL 16.16 each pass **436 tests** on CPython 3.12.16. Reports: [PostgreSQL 15](postgres15-cp312.xml), [PostgreSQL 16](postgres16-cp312.xml), [checkpoint Redis 3.12](checkpoint-redis-cp312.xml), [checkpoint Redis 3.14](checkpoint-redis-cp314.xml), [SQLite 3.12](sqlite-cp312.xml), [SQLite 3.14](sqlite-cp314.xml), [prebuilt 3.12](prebuilt-cp312.xml), [prebuilt 3.14](prebuilt-cp314.xml), [SDK normal 3.14](sdk-unit-cp314.xml), [SDK integration 3.14](sdk-live-cp314.xml).

CLI unit tests pass **779** and template URL tests pass **5** on each of CPython 3.11–3.14. The CLI unit tests used a temporary `docker-compose --version` response for its version check; this did not run Compose deployment. Reports are [unit CPython 3.11](cli-unit-cp311.xml), [3.12](cli-unit-cp312.xml), [3.13](cli-unit-cp313.xml), [3.14](cli-unit-cp314.xml), and [template URLs](cli-templates-cp311.xml), [3.12](cli-templates-cp312.xml), [3.13](cli-templates-cp313.xml), [3.14](cli-templates-cp314.xml).

The pinned product conformance runner matches **343 callbacks** on CPython 3.14.10 across memory, SQLite, PostgreSQL 15.20 and PostgreSQL 16.16. The CPython 3.11.18 memory profile matches **120 callbacks**. Comparisons and candidate/oracle transcripts are in the `conformance-*.json` files. Extended Rust-backed conformance, licensed deployment tests, Compose deployment, and the complete downstream interpreter/platform matrix remain open.

Initial environment attempts are retained as [SDK integration with the wrong port](sdk-live-cp314-wrong-port.xml) and [SQLite before the core wheel was installed](sqlite-cp314-missing-core.xml). The SDK integration suite passed when the fixture's hardcoded port 2024 was used. A first CLI attempt without its version-report shim had one missing-Compose prerequisite failure; the later 779-test run passed with the temporary version response.
