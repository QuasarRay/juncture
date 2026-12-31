# Roadmap 00.8: per-file lane matrix

`parity/matrix.py` reads the pinned pytest inventory for one library, interpreter and lane. It runs each distinct test file through the exact-file runner, continues after individual file errors, and writes a summary with every per-file receipt plus missing, extra and duplicate node checks. Inventory names such as `sdk-py` map to their package staging directories such as `libs/sdk-py`; receipts retain the inventory label.

## Core service-backed unit lane on CPython 3.11

The exact-pair `langgraph` unit matrix passes on candidate and reference with Redis 7, PostgreSQL 16 and the matching local LangGraph API available: **6,028 expected and observed IDs across 68 files per side**. All files passed or carried the same upstream skip; the comparison reports identical files, IDs, nodes, terminal outcomes and pinned provenance. The candidate full-matrix receipt, composed reference receipt and comparison are [candidate](core-service-cp311-candidate/MATRIX-langgraph-candidate-py311-unit.json), [reference](core-service-cp311-reference/MATRIX-langgraph-reference-py311-unit-composed-api-retry.json) and [comparison](core-service-cp311-comparison.json).

The initial reference full matrix ran without the local API and recorded `tests/test_remote_graph.py` as failed. That attempt remains available [here](core-service-cp311-reference-initial/MATRIX-langgraph-reference-py311-unit-initial-no-api.json). The exact file was rerun with the pinned local API and produced 37 passes and one upstream skip; its [retry receipt](core-service-cp311-reference-retry/FILE-langgraph-tests_test_remote_graph.py-reference-py311-458824cad2194682a9a4d71812941b08.json) and the original failure are linked from the composed reference summary. This closes only the CPython 3.11 service-backed core unit cell; other interpreter, lane and downstream package cells remain open.

## Core service-backed unit lane on CPython 3.12

The candidate and pinned reference each pass **6,028 expected and observed IDs across 68 files** with Redis 7, PostgreSQL 16 and their matching local API fixture. The comparison finds identical file sets, inventory IDs, nodes, terminal outcomes and provenance, with no missing, unexpected or duplicate nodes: [candidate](core-service-cp312-candidate/MATRIX-langgraph-candidate-py312-unit.json), [reference](core-service-cp312-reference/MATRIX-langgraph-reference-py312-unit.json), [comparison](core-service-cp312-comparison.json). Environment and import-origin receipts are indexed in [candidate provenance](../side-wheels/core-service-env-candidate-cp312.json), [candidate origins](../side-wheels/core-service-origin-candidate-cp312.json), [reference provenance](../side-wheels/reference/core-service-env-cp312.json) and [reference origins](../side-wheels/reference/core-service-origin-cp312.json).

## Core service-backed unit lane on CPython 3.13

The candidate and pinned reference each pass **6,028 expected and observed IDs across 68 files** with Redis 7, PostgreSQL 16 and their matching local API fixture. The comparison finds identical file sets, inventory IDs, nodes, terminal outcomes and provenance, with no missing, unexpected or duplicate nodes: [candidate](core-service-cp313-candidate/MATRIX-langgraph-candidate-py313-unit.json), [reference](core-service-cp313-reference/MATRIX-langgraph-reference-py313-unit.json), [comparison](core-service-cp313-comparison.json). Environment and import-origin receipts are indexed in [candidate provenance](../side-wheels/core-service-env-candidate-cp313.json), [candidate origins](../side-wheels/core-service-origin-candidate-cp313.json), [reference provenance](../side-wheels/reference/core-service-env-cp313.json) and [reference origins](../side-wheels/reference/core-service-origin-cp313.json).

## Core service-backed unit lane on CPython 3.14

The candidate and pinned reference each pass **6,028 expected and observed IDs across 68 files** with Redis 7, PostgreSQL 16 and their matching local API fixture. The comparison finds identical file sets, inventory IDs, nodes, terminal outcomes and provenance, with no missing, unexpected or duplicate nodes: [candidate](core-service-cp314-candidate/MATRIX-langgraph-candidate-py314-unit.json), [reference](core-service-cp314-reference/MATRIX-langgraph-reference-py314-unit.json), [comparison](core-service-cp314-comparison.json). Environment and import-origin receipts are indexed in [candidate provenance](../side-wheels/core-service-env-candidate-cp314.json), [candidate origins](../side-wheels/core-service-origin-candidate-cp314.json), [reference provenance](../side-wheels/reference/core-service-env-cp314.json) and [reference origins](../side-wheels/reference/core-service-origin-cp314.json).

## Completed SDK unit cells

The CPython 3.11, 3.12, 3.13 and 3.14 `sdk-py` unit lanes pass for both pinned sides. At each interpreter each side ran **711 expected and observed test IDs across 44 files**, with no skips, missing nodes, unexpected nodes or duplicate reports. The comparison tool confirms identical file sets, inventory IDs, collected nodes, terminal outcomes and source provenance. Results:

| Python | Comparison | Candidate matrix | Reference matrix |
| --- | --- | --- | --- |
| 3.11 | [comparison](sdk-py-cp311-comparison.json) | [candidate](sdk-py-cp311-candidate-wheel/MATRIX-sdk-py-candidate-py311-unit-dd6e6d03d0504563a0b7312a8523a4b7.json) | [reference](sdk-py-cp311-reference-wheel/MATRIX-sdk-py-reference-py311-unit-a6e045accef840eb8e7f07502d2380c9.json) |
| 3.12 | [comparison](sdk-py-cp312-comparison.json) | [candidate](sdk-py-cp312-candidate-wheel/MATRIX-sdk-py-candidate-py312-unit-8528ce2546a1462e84ced68b0f3e31a3.json) | [reference](sdk-py-cp312-reference-wheel/MATRIX-sdk-py-reference-py312-unit-ea706331b963411897dac44f42e384ba.json) |
| 3.13 | [comparison](sdk-py-cp313-comparison.json) | [candidate](sdk-py-cp313-candidate-wheel/MATRIX-sdk-py-candidate-py313-unit-0204575e2e394e9c93c31a57d4cb3291.json) | [reference](sdk-py-cp313-reference-wheel/MATRIX-sdk-py-reference-py313-unit-df4c591b491f4f92b8d93bf6df44863b.json) |
| 3.14 | [comparison](sdk-py-cp314-comparison.json) | [candidate](sdk-py-cp314-candidate-wheel/MATRIX-sdk-py-candidate-py314-unit-6817993a84894b0c9557b73824e10875.json) | [reference](sdk-py-cp314-reference-wheel/MATRIX-sdk-py-reference-py314-unit-0b29a4fcccab4c8492f64bf5ea6e48b5.json) |

The 3.11 cell links all 88 file receipts; each newer cell links its own 88 file receipts and phase-event logs. `parity/matrix_compare.py` validates complete matrix and file receipts rather than relying on summary counts alone.

The SDK test environments were created from the matching side's frozen `sdk-py` lock and dev group, then installed with that side's SDK wheel. Environment and import-origin receipts cover all four cells: [candidate 3.11](../env-sdk-candidate-cp311.json) / [origin](../side-wheels/sdk-environment-origin-cp311.json), [reference 3.11](../side-wheels/reference/sdk-env-cp311.json) / [origin](../side-wheels/reference/sdk-origin-cp311.json), [candidate 3.12](../side-wheels/sdk-env-cp312.json) / [origin](../side-wheels/sdk-origin-cp312.json), [reference 3.12](../side-wheels/reference/sdk-env-cp312.json) / [origin](../side-wheels/reference/sdk-origin-cp312.json), [candidate 3.13](../side-wheels/sdk-env-cp313.json) / [origin](../side-wheels/sdk-origin-cp313.json), [reference 3.13](../side-wheels/reference/sdk-env-cp313.json) / [origin](../side-wheels/reference/sdk-origin-cp313.json), [candidate 3.14](../side-wheels/sdk-env-cp314.json) / [origin](../side-wheels/sdk-origin-cp314.json), and [reference 3.14](../side-wheels/reference/sdk-env-cp314.json) / [origin](../side-wheels/reference/sdk-origin-cp314.json).

## SDK integration lane on CPython 3.11–3.14

The candidate and pinned reference each pass the full `sdk-py` integration selection on every interpreter: **55 expected and observed IDs across 19 files per side and interpreter**, with no skips, missing nodes, unexpected nodes or duplicate reports. All comparisons match file sets, inventory IDs, terminal outcomes and source provenance.

| Python | Comparison | Candidate matrix | Reference matrix |
| --- | --- | --- | --- |
| 3.11 | [comparison](sdk-py-integration-cp311-local-api-comparison.json) | [candidate](sdk-py-integration-cp311-candidate-local-api/MATRIX-sdk-py-candidate-py311-integration.json) | [reference](sdk-py-integration-cp311-reference-local-api/MATRIX-sdk-py-reference-py311-integration.json) |
| 3.12 | [comparison](sdk-py-integration-cp312-local-api-comparison.json) | [candidate](sdk-py-integration-cp312-candidate-local-api/MATRIX-sdk-py-candidate-py312-integration.json) | [reference](sdk-py-integration-cp312-reference-local-api/MATRIX-sdk-py-reference-py312-integration.json) |
| 3.13 | [comparison](sdk-py-integration-cp313-local-api-comparison.json) | [candidate](sdk-py-integration-cp313-candidate-local-api/MATRIX-sdk-py-candidate-py313-integration.json) | [reference](sdk-py-integration-cp313-reference-local-api/MATRIX-sdk-py-reference-py313-integration.json) |
| 3.14 | [comparison](sdk-py-integration-cp314-local-api-comparison.json) | [candidate](sdk-py-integration-cp314-candidate-local-api/MATRIX-sdk-py-candidate-py314-integration.json) | [reference](sdk-py-integration-cp314-reference-local-api/MATRIX-sdk-py-reference-py314-integration.json) |

Each client environment uses its matching side's SDK and core wheels; [origin receipts](../side-wheels/README.md#sdk-integration-environments) verify module paths and wheel RECORDs. The app comes from the matching pinned `libs/sdk-py/integration` tree copied outside both source checkouts. The API process uses `langgraph dev` with `langgraph-api==0.20.1`, the matching CPython 3.14 core wheel, Redis 7, PostgreSQL 16, and `FF_OPTIMIZED_STREAMING=true`. Candidate and reference API environment details are [here](../side-wheels/sdk-api-candidate-cp314.json) and [here](../side-wheels/reference/sdk-api-cp314.json).

The official integration Compose workflow builds the floating licensed `langchain/langgraph-api:latest-py3.12` image and requires a LangSmith or LangGraph Cloud license key. Those credentials were unavailable in this environment, so licensed Compose deployment coverage remains open; these receipts establish the complete local-development API integration lane.

## Setup diagnostic

The initial candidate attempt used the core test environment. All 44 files stopped at collection because that environment lacked `pytest-asyncio` and the SDK `pyproject.toml` requires `asyncio_mode`. The [failed matrix summary and receipts](sdk-py-cp311-candidate/README.md) preserve that setup failure. The matrix runner reported no passing tests from it. The SDK-specific environment fixed the dependency mismatch and produced the acceptance result above.

## Current 5a76179 pair: downstream no-service package matrices

On the current candidate/native pair, the `checkpoint-sqlite`, `checkpoint-conformance`, `cli` and SDK unit matrices each pass on CPython 3.11–3.14 and compare completely with the pinned reference. That is **6,772 IDs across 72 files per side and interpreter**, with **16 passing comparisons**. The report details include exact candidate/reference receipts, environment notes and CLI test doubles: [current-pair matrix evidence](5a76179-candidate/README.md).

## CLI unit selection on CPython 3.11–3.14

The full pinned `cli` pytest selection passes on candidate and reference for all four interpreters: **784 IDs across 17 files per side**, with matching nodes, terminal outcomes and provenance. This inventory lane is named `unit` because these upstream items have no `integration` marker; it includes the five template HEAD checks in `tests/integration_tests/test_cli.py`.

| Python | Comparison | Candidate matrix | Reference matrix |
| --- | --- | --- | --- |
| 3.11 | [comparison](cli-cp311-comparison.json) | [candidate](cli-cp311-candidate-wheel/MATRIX-cli-candidate-py311-unit-6eb3056b9ec2463396f4c9e155eb63c7.json) | [reference](cli-cp311-reference-wheel/MATRIX-cli-reference-py311-unit-241e1b45b74c47b9a0b3bcc42d2b4fe7.json) |
| 3.12 | [comparison](cli-cp312-comparison.json) | [candidate](cli-cp312-candidate-wheel/MATRIX-cli-candidate-py312-unit-f9448bcdc2de48ac8b42be602f9a9944.json) | [reference](cli-cp312-reference-wheel/MATRIX-cli-reference-py312-unit-633543ef88d943279d79a117ce6b0be7.json) |
| 3.13 | [comparison](cli-cp313-comparison.json) | [candidate](cli-cp313-candidate-wheel/MATRIX-cli-candidate-py313-unit-d97e980bc070450cb1aef2bf9c35ba3f.json) | [reference](cli-cp313-reference-wheel/MATRIX-cli-reference-py313-unit-b6359b6f18b84ffd826be904b5e8ead1.json) |
| 3.14 | [comparison](cli-cp314-comparison.json) | [candidate](cli-cp314-candidate-wheel/MATRIX-cli-candidate-py314-unit-b80e0dd2e32a44cb8f592c7e88e7b9e2.json) | [reference](cli-cp314-reference-wheel/MATRIX-cli-reference-py314-unit-bc402a03242f49f38bef7abf37dd0ddc.json) |

The CLI unit tests use the documented `docker-compose --version --short` shim that returns `2.27.0`. It only answers that version probe; no Compose deployment was run. The full isolated environment roots were approved for origin checks so the installed `langgraph` console script and package RECORD entries both resolve inside their matching virtual environments. See [candidate origin](../side-wheels/cli-origin-cp311.json), [reference origin](../side-wheels/reference/cli-origin-cp311.json) and the [environment receipts](../side-wheels/README.md).

## Prebuilt unit lane on CPython 3.11–3.14

The full pinned `langgraph-prebuilt` unit selection passes on candidate and reference for all four interpreters. CPython 3.11–3.13 reconcile **461 expected and observed IDs across 10 files** per side. CPython 3.14 reconciles **459 IDs across 10 files**; both sides report the same three upstream skips for Pydantic v1 cases. Every comparison matches file sets, inventory IDs, nodes, terminal outcomes and source provenance.

| Python | Comparison | Candidate matrix | Reference matrix |
| --- | --- | --- | --- |
| 3.11 | [comparison](prebuilt-cp311-comparison.json) | [candidate](prebuilt-cp311-candidate-wheel/MATRIX-prebuilt-candidate-py311-unit-bc119e18abe846918b28aa147c5d1f2d.json) | [reference](prebuilt-cp311-reference-wheel/MATRIX-prebuilt-reference-py311-unit-1ccf0639819c481683c2bbefdc9e3267.json) |
| 3.12 | [comparison](prebuilt-cp312-comparison.json) | [candidate](prebuilt-cp312-candidate-wheel/MATRIX-prebuilt-candidate-py312-unit-520b95d436ae435f90d5542795bd194f.json) | [reference](prebuilt-cp312-reference-wheel/MATRIX-prebuilt-reference-py312-unit-2263077ebc6e467088643eb5d7a0cb8d.json) |
| 3.13 | [comparison](prebuilt-cp313-comparison.json) | [candidate](prebuilt-cp313-candidate-wheel/MATRIX-prebuilt-candidate-py313-unit-1f1e18faeec146a4a2b172c0e5239c68.json) | [reference](prebuilt-cp313-reference-wheel/MATRIX-prebuilt-reference-py313-unit-a81c7b7623b944a19ea80d0e6ef66f39.json) |
| 3.14 | [comparison](prebuilt-cp314-comparison.json) | [candidate](prebuilt-cp314-candidate-wheel/MATRIX-prebuilt-candidate-py314-unit-a4822333cf5748ce848816743abf1bac.json) | [reference](prebuilt-cp314-reference-wheel/MATRIX-prebuilt-reference-py314-unit-c25bfe029076449a9144f132c5253123.json) |

Each side ran in a dedicated environment created from its matching frozen `prebuilt` test lock and exact wheel set. Environment receipts and module/RECORD origin checks are linked from the [side-wheel evidence](../side-wheels/README.md); an attempted reference-origin injection into the candidate environment was rejected.

## SQLite checkpoint unit lane on CPython 3.11–3.14

The full pinned `langgraph-checkpoint-sqlite` unit selection passes on candidate and reference on all four interpreters: **197 expected and observed IDs across 10 files per side and interpreter**. The comparison tool reports identical file sets, inventory IDs, nodes, terminal outcomes and source provenance for all four pairs.

| Python | Comparison | Candidate matrix | Reference matrix |
| --- | --- | --- | --- |
| 3.11 | [comparison](checkpoint-sqlite-cp311-comparison.json) | [candidate](checkpoint-sqlite-cp311-candidate-acceptance/MATRIX-checkpoint-sqlite-candidate-py311-unit-fed94252e5f042379f43d9a43d684e48.json) | [reference](checkpoint-sqlite-cp311-reference-acceptance/MATRIX-checkpoint-sqlite-reference-py311-unit-6b27bc547bf14e188784c64712af380e.json) |
| 3.12 | [comparison](checkpoint-sqlite-cp312-comparison.json) | [candidate](checkpoint-sqlite-cp312-candidate-acceptance/MATRIX-checkpoint-sqlite-candidate-py312-unit-39c2f836a5604da1b1f86d04840ad5ee.json) | [reference](checkpoint-sqlite-cp312-reference-acceptance/MATRIX-checkpoint-sqlite-reference-py312-unit-ca6c6e9a019e4183a0ca0d4a125d403b.json) |
| 3.13 | [comparison](checkpoint-sqlite-cp313-comparison.json) | [candidate](checkpoint-sqlite-cp313-candidate-acceptance/MATRIX-checkpoint-sqlite-candidate-py313-unit-7dba6bf5be8848f5ab52508e669b1d9e.json) | [reference](checkpoint-sqlite-cp313-reference-acceptance/MATRIX-checkpoint-sqlite-reference-py313-unit-7b2e8bc891694bb9baf06989d1dd10c6.json) |
| 3.14 | [comparison](checkpoint-sqlite-cp314-comparison.json) | [candidate](checkpoint-sqlite-cp314-candidate-acceptance/MATRIX-checkpoint-sqlite-candidate-py314-unit-7aa31772e8124d5ab383b08ff11f4c55.json) | [reference](checkpoint-sqlite-cp314-reference-acceptance/MATRIX-checkpoint-sqlite-reference-py314-unit-11a6ee314dee4a62adcc0faaa578626a.json) |

These cells use environments built from each side's frozen SQLite test lock and installed with that side's core, checkpoint and SQLite wheels. The SQLite unit tests also import the pinned checkpoint conformance helper, so a separate pure-Python support wheel was built from each side's pinned `checkpoint-conformance` project. The [environment, wheel and import-origin receipts](../side-wheels/README.md#sqlite-matrix-test-environments) record this setup. Initial runs without the optional core runtime dependencies and conformance support wheel are retained as setup diagnostics in the `checkpoint-sqlite-cp311-candidate-wheel` and `checkpoint-sqlite-cp311-candidate-corrected` directories; neither is used in the acceptance comparisons.

## Checkpoint conformance unit lane on CPython 3.11–3.14

The full pinned `langgraph-checkpoint-conformance` unit selection contains **one ID in one file**. Candidate and reference both pass that item on all four interpreters; the comparisons match file sets, IDs, nodes, outcomes and provenance.

| Python | Comparison | Candidate matrix | Reference matrix |
| --- | --- | --- | --- |
| 3.11 | [comparison](checkpoint-conformance-cp311-comparison.json) | [candidate](checkpoint-conformance-cp311-candidate-acceptance/MATRIX-checkpoint-conformance-candidate-py311-unit-94366555dac0489b8ffb07491844903f.json) | [reference](checkpoint-conformance-cp311-reference-acceptance/MATRIX-checkpoint-conformance-reference-py311-unit-f73e1419968949699d7c0588c959baeb.json) |
| 3.12 | [comparison](checkpoint-conformance-cp312-comparison.json) | [candidate](checkpoint-conformance-cp312-candidate-acceptance/MATRIX-checkpoint-conformance-candidate-py312-unit-a24a29d2791c45a1ba3f6e5a3995930b.json) | [reference](checkpoint-conformance-cp312-reference-acceptance/MATRIX-checkpoint-conformance-reference-py312-unit-26b0a0c080284e3f881b87c2e93c5dd5.json) |
| 3.13 | [comparison](checkpoint-conformance-cp313-comparison.json) | [candidate](checkpoint-conformance-cp313-candidate-acceptance/MATRIX-checkpoint-conformance-candidate-py313-unit-9f1e1583b6074fe6805a9108290df0c8.json) | [reference](checkpoint-conformance-cp313-reference-acceptance/MATRIX-checkpoint-conformance-reference-py313-unit-88a0be35b0524331baa1214032d6fadd.json) |
| 3.14 | [comparison](checkpoint-conformance-cp314-comparison.json) | [candidate](checkpoint-conformance-cp314-candidate-acceptance/MATRIX-checkpoint-conformance-candidate-py314-unit-08dfa9b5929141068826b5563f065040.json) | [reference](checkpoint-conformance-cp314-reference-acceptance/MATRIX-checkpoint-conformance-reference-py314-unit-22dc9dc57b3d4894b5ecc637081cd091.json) |

The test environments use the pinned conformance test lock plus same-side checkpoint and conformance wheels. Environment and origin receipts are linked in the [side-wheel evidence](../side-wheels/README.md#checkpoint-conformance-matrix-environments).

## Redis checkpoint unit lane on CPython 3.11–3.14

With a disposable Redis 7 service on the upstream tests' `localhost:6379`, the full pinned `langgraph-checkpoint` unit selection passes for candidate and reference on all four interpreters: **303 IDs across 5 files per side and interpreter**. The four comparisons match file sets, IDs, nodes, terminal outcomes and provenance.

| Python | Comparison | Candidate matrix | Reference matrix |
| --- | --- | --- | --- |
| 3.11 | [comparison](checkpoint-cp311-comparison.json) | [candidate](checkpoint-cp311-candidate-final/MATRIX-checkpoint-candidate-py311-unit-05fc73b59ee949aaba02034394dc6eec.json) | [reference](checkpoint-cp311-reference-final/MATRIX-checkpoint-reference-py311-unit-4caf4a3c4407492095a8e6f47373bef3.json) |
| 3.12 | [comparison](checkpoint-cp312-comparison.json) | [candidate](checkpoint-cp312-candidate-final/MATRIX-checkpoint-candidate-py312-unit-8fd34e38adbc4279ae3e150f75910655.json) | [reference](checkpoint-cp312-reference-final/MATRIX-checkpoint-reference-py312-unit-f3fe2dfc5ac147a8ad333f409fd7be36.json) |
| 3.13 | [comparison](checkpoint-cp313-comparison.json) | [candidate](checkpoint-cp313-candidate-final/MATRIX-checkpoint-candidate-py313-unit-ec47cc9288834067b08eb0337b6d7d3e.json) | [reference](checkpoint-cp313-reference-final/MATRIX-checkpoint-reference-py313-unit-ccf8781d68804afa92066c88ab988253.json) |
| 3.14 | [comparison](checkpoint-cp314-comparison.json) | [candidate](checkpoint-cp314-candidate-final/MATRIX-checkpoint-candidate-py314-unit-11fe9273c8f34965bb86bf000417a839.json) | [reference](checkpoint-cp314-reference-final/MATRIX-checkpoint-reference-py314-unit-fb399348d3424c9cada15a3f0d045113.json) |

Each isolated environment was built from its side's frozen checkpoint lock and installed with the corresponding checkpoint wheel. The pinned project lock puts PyCryptodome 4.7.0 in the `dev` group although the encrypted serializer unit tests require it; the same locked version was installed in every matrix environment. The test-only `JUNCTURE_LOCAL_TEST_HOST_ALIASES=1` shim mapped the negative-test hostname `nonexistent` to `127.0.0.1`, where port 9999 is closed. This keeps those connection-error checks local and avoids waiting on host DNS. Environment and import-origin receipts are in the [side-wheel evidence](../side-wheels/README.md#redis-checkpoint-matrix-environments). Initial matrix attempts without PyCryptodome are retained in the `checkpoint-cp311-candidate-acceptance` directory and are setup diagnostics only.

## PostgreSQL 15 checkpoint unit lane on CPython 3.11–3.14

With a disposable pgvector/PostgreSQL 15 service on port 5441, the complete pinned `langgraph-checkpoint-postgres` unit selection passes for candidate and reference on all four interpreters: **436 IDs across 8 files per side and interpreter**. Each comparison matches file sets, inventory IDs, nodes, terminal outcomes and source provenance.

| Python | Comparison | Candidate matrix | Reference matrix |
| --- | --- | --- | --- |
| 3.11 | [comparison](checkpoint-postgres15-cp311-comparison.json) | [candidate](checkpoint-postgres15-cp311-candidate-acceptance/MATRIX-checkpoint-postgres-candidate-py311-unit-01e51abf8f184d719408470ae92ace3e.json) | [reference](checkpoint-postgres15-cp311-reference-acceptance/MATRIX-checkpoint-postgres-reference-py311-unit-7b2438812ed449e99c7e8c92da58b48f.json) |
| 3.12 | [comparison](checkpoint-postgres15-cp312-comparison.json) | [candidate](checkpoint-postgres15-cp312-candidate-acceptance/MATRIX-checkpoint-postgres-candidate-py312-unit-27a998a843cc43819ff1a94393d6b13b.json) | [reference](checkpoint-postgres15-cp312-reference-acceptance/MATRIX-checkpoint-postgres-reference-py312-unit-56cc1a76a1054d91bf5ee86d8ecde990.json) |
| 3.13 | [comparison](checkpoint-postgres15-cp313-comparison.json) | [candidate](checkpoint-postgres15-cp313-candidate-acceptance/MATRIX-checkpoint-postgres-candidate-py313-unit-f8784ff2418e427caa2704888cecab39.json) | [reference](checkpoint-postgres15-cp313-reference-acceptance/MATRIX-checkpoint-postgres-reference-py313-unit-b732358caccc4d23a53ac8540b416e86.json) |
| 3.14 | [comparison](checkpoint-postgres15-cp314-comparison.json) | [candidate](checkpoint-postgres15-cp314-candidate-acceptance/MATRIX-checkpoint-postgres-candidate-py314-unit-181d418d18db4d0f8bb8dfeffcfb2d43.json) | [reference](checkpoint-postgres15-cp314-reference-acceptance/MATRIX-checkpoint-postgres-reference-py314-unit-de2d66d59a71499db854b4f6d8fb4102.json) |

The unit matrices use side-specific frozen Postgres test environments with same-side core, checkpoint, SQLite, PostgreSQL, prebuilt, SDK and conformance support wheels. Their [environment and origin receipts](../side-wheels/README.md#postgresql-checkpoint-matrix-environments-15-and-16) verify the installed packages and imported module paths.

## PostgreSQL 16 checkpoint unit lane on CPython 3.11–3.14

With a disposable pgvector/PostgreSQL 16.16 service on the upstream tests' port 5441, the complete pinned `langgraph-checkpoint-postgres` unit selection passes for candidate and reference on all four interpreters: **436 IDs across 8 files per side and interpreter**. Each comparison matches file sets, inventory IDs, nodes, terminal outcomes and source provenance.

| Python | Comparison | Candidate matrix | Reference matrix |
| --- | --- | --- | --- |
| 3.11 | [comparison](checkpoint-postgres16-cp311-comparison.json) | [candidate](checkpoint-postgres16-cp311-candidate-acceptance/MATRIX-checkpoint-postgres-candidate-py311-unit-952c1c389c1b4e7fa09fb657f1ec5ba8.json) | [reference, with explicit file retry](checkpoint-postgres16-cp311-reference-acceptance/MATRIX-checkpoint-postgres-reference-py311-unit-retry-8b5f16a71bdf4cfd9407f92589abcfe8.json) |
| 3.12 | [comparison](checkpoint-postgres16-cp312-comparison.json) | [candidate](checkpoint-postgres16-cp312-candidate-run/MATRIX-checkpoint-postgres-candidate-py312-unit-7a5d6eaee09b40839e091e0e9ba3f5ca.json) | [reference](checkpoint-postgres16-cp312-reference-run/MATRIX-checkpoint-postgres-reference-py312-unit-21bb82fd858c41408efb6a4e125b698a.json) |
| 3.13 | [comparison](checkpoint-postgres16-cp313-comparison.json) | [candidate](checkpoint-postgres16-cp313-candidate-run/MATRIX-checkpoint-postgres-candidate-py313-unit-d00301d19c884c739a57ae7fa28563e1.json) | [reference](checkpoint-postgres16-cp313-reference-run/MATRIX-checkpoint-postgres-reference-py313-unit-6395e73edaa2410482291cb6c44bba92.json) |
| 3.14 | [comparison](checkpoint-postgres16-cp314-comparison.json) | [candidate](checkpoint-postgres16-cp314-candidate-run/MATRIX-checkpoint-postgres-candidate-py314-unit-2d8942eee2524ce5b7e8c3fcfa7fb197.json) | [reference](checkpoint-postgres16-cp314-reference-run/MATRIX-checkpoint-postgres-reference-py314-unit-39e537f619074323a126252a14465176.json) |

The CPython 3.11 reference cell hit the upstream `test_store_ttl[pipe]` timing assertion on two full-matrix attempts: [first attempt](checkpoint-postgres16-cp311-reference-acceptance/MATRIX-checkpoint-postgres-reference-py311-unit-b63590e6b2b94a969aeee8299f844d6b.json) and [second attempt](checkpoint-postgres16-cp311-reference-final/MATRIX-checkpoint-postgres-reference-py311-unit-12e7ea5fba1d42a69d434619d1909516.json). A complete isolated rerun of `tests/test_store.py` passed all 198 IDs: [retry receipt](checkpoint-postgres16-cp311-reference-store-retry/FILE-checkpoint-postgres-tests_test_store.py-reference-py311-1ff958a6b4734681aab8842a74d6d586.json). The accepted matrix's `retry_replacements` field links the second matrix receipt and the passing file receipt; the comparison validates all eight files, 436 IDs and terminal outcomes. No test ID is omitted.

## Remaining work

Run the remaining library, Python and lane cells from the inventory. The `sdk-py` unit and local-development API integration lanes, `cli`, `prebuilt`, `checkpoint`, `checkpoint-sqlite`, `checkpoint-conformance`, PostgreSQL 15/16 checkpoint and service-backed core unit matrices are closed on CPython 3.11–3.14. Licensed deployment/Compose coverage and other downstream package lanes remain open. Complete reference collection comparison is recorded across all four interpreters in [collection evidence](../collection/README.md). Prior one-process suite reports remain useful evidence, but they do not substitute for per-file matrix reconciliation.
