# Current pair: downstream no-service matrices

These are complete per-file unit matrices for the exact candidate/native pair `5a761790db6bd27fc1e729a8b98c993bdf62cadc` (candidate source `e7d38adef3e84fd29f72fc1f7dc4afa5e0e21938`, native source `4487b2d0608b6058cbc69d68091b7c7c790e2600`). Candidate environments were refreshed with the pair's matching `langgraph` wheel for each Python version before the matrix runs. Reference and candidate used separate frozen environments and source trees.

## Current pair: complete core service suite comparison

The unchanged full `libs/langgraph/tests` service suite was run on both the exact candidate pair and pinned LangGraph reference for CPython 3.11–3.14. Each comparison reconciles all **6,028 test IDs** and their terminal outcomes, including the matching upstream skips. There are no failures or errors on either side.

| Python | Candidate report | Reference report | Exact ID/outcome comparison |
| --- | --- | --- | --- |
| 3.11 | [candidate](../../test-langgraph-service-5a76179-cp311-serial-final.xml) | [reference](core-service-reference-py311.xml) | [compare](COMPARE-core-service-py311-full.json) |
| 3.12 | [candidate](../../test-langgraph-service-5a76179-cp312.xml) | [reference](core-service-reference-py312.xml) | [compare](COMPARE-core-service-py312-full.json) |
| 3.13 | [candidate](../../test-langgraph-service-5a76179-cp313-serial-final.xml) | [reference](core-service-reference-py313.xml) | [compare](COMPARE-core-service-py313-full.json) |
| 3.14 | [candidate](../../test-langgraph-service-5a76179-cp314-serial-final.xml) | [reference](core-service-reference-py314.xml) | [compare](COMPARE-core-service-py314-full.json) |

CPython 3.11–3.13 each have **6,024 passed and 4 skipped**; CPython 3.14 has **6,022 passed and 6 skipped**. The JUnit comparator's five control tests pass, and the complete control harness passes **157 tests** on CPython 3.12 with the exact current-pair native payload. Its JUnit report is [here](../../parity-tests-5a76179-cp312.xml).

The two manual companion probes are recorded separately from pytest outcomes: M01's `test_type_checking.py` check passes on candidate and reference, and M04's DeltaChannel benchmark reconciles all **20 D001–D020 scenarios** on each side. See the [manual-probe record](../../manual-probes-5a76179.md), [M01 receipt](M01-typecheck-py312.json) and [M04 reconciliation](M04-compare-py312.json).

The two Python 3.14 remote-graph tests that carry the upstream server dependency skip were separately run against the local API on both sides. Candidate and reference each pass both tests; [exact comparison](../../remote-graph-e2e-5a76179-compare.json). The skipped nested tracing test body fails identically on both sides when run directly; see the [M02 comparison](../../nested-tracing-5a76179-compare.json).

Across the four packages below, each side ran **1,693 expected and observed IDs across 72 files per interpreter**, with **16 passing candidate/reference comparisons**. The comparison receipts check file sets, inventory IDs, nodes, terminal outcomes and all source/build provenance fields.

| Package | Python | Candidate matrix | Reference matrix | Comparison |
| --- | --- | --- | --- | --- |
| `checkpoint-sqlite` · 197 IDs / 10 files | 3.11 | [candidate](MATRIX-checkpoint-sqlite-candidate-py311-unit-5f538541e25d4c0da18a937ecbeebb6e.json) | [reference](MATRIX-checkpoint-sqlite-reference-py311-unit-5a12a8b615504ecd902e749047713c87.json) | [compare](COMPARE-checkpoint-sqlite-py311-unit.json) |
|  | 3.12 | [candidate](MATRIX-checkpoint-sqlite-candidate-py312-unit-407179a461c3447a86ea35e2af01fca8.json) | [reference](MATRIX-checkpoint-sqlite-reference-py312-unit-26acb669067644daadc1aa7dfb8b928d.json) | [compare](COMPARE-checkpoint-sqlite-py312-unit.json) |
|  | 3.13 | [candidate](MATRIX-checkpoint-sqlite-candidate-py313-unit-5ac1b0f8cfff4aeaa06c93e7871836b8.json) | [reference](MATRIX-checkpoint-sqlite-reference-py313-unit-a9601ef7a713416aa2a2075116e7aeab.json) | [compare](COMPARE-checkpoint-sqlite-py313-unit.json) |
|  | 3.14 | [candidate](MATRIX-checkpoint-sqlite-candidate-py314-unit-37af0f7d9f4a4b1aa2724c9a156b2ba2.json) | [reference](MATRIX-checkpoint-sqlite-reference-py314-unit-46ce39dbce7c4dc5ada752a9216e3c9b.json) | [compare](COMPARE-checkpoint-sqlite-py314-unit.json) |
| `checkpoint-conformance` · 1 ID / 1 file | 3.11 | [candidate](MATRIX-checkpoint-conformance-candidate-py311-unit-3e767b5d803e4126bab2b1c9c30c02f8.json) | [reference](MATRIX-checkpoint-conformance-reference-py311-unit-a4567506d148419cb559df8abeca1abe.json) | [compare](COMPARE-checkpoint-conformance-py311-unit.json) |
|  | 3.12 | [candidate](MATRIX-checkpoint-conformance-candidate-py312-unit-4bfe04d00edd4523a8922c37ea697e83.json) | [reference](MATRIX-checkpoint-conformance-reference-py312-unit-384a44a6afa5471cb31edb7e15b10fec.json) | [compare](COMPARE-checkpoint-conformance-py312-unit.json) |
|  | 3.13 | [candidate](MATRIX-checkpoint-conformance-candidate-py313-unit-2229396b115b42ed80037381350e30f1.json) | [reference](MATRIX-checkpoint-conformance-reference-py313-unit-c773768a18c84a44b18ed5c3575358f8.json) | [compare](COMPARE-checkpoint-conformance-py313-unit.json) |
|  | 3.14 | [candidate](MATRIX-checkpoint-conformance-candidate-py314-unit-ca6d1bdfbe31490eb9fb2056f0584c5a.json) | [reference](MATRIX-checkpoint-conformance-reference-py314-unit-81da6b59a11243c99b7371f405b0c523.json) | [compare](COMPARE-checkpoint-conformance-py314-unit.json) |
| `cli` · 784 IDs / 17 files | 3.11 | [candidate](MATRIX-cli-candidate-py311-unit-50a9f33ee71349cc81692226bc6c5d3a.json) | [reference](MATRIX-cli-reference-py311-unit-36e71c6cbd52423eba08017a75fb51aa.json) | [compare](COMPARE-cli-py311-unit.json) |
|  | 3.12 | [candidate](MATRIX-cli-candidate-py312-unit-116ae913307743ceb0c1ea4da3b6b9ab.json) | [reference](MATRIX-cli-reference-py312-unit-cdceee1eed224d57898ac5a687f089a4.json) | [compare](COMPARE-cli-py312-unit.json) |
|  | 3.13 | [candidate](MATRIX-cli-candidate-py313-unit-a320ab27dd034074a7fac2833d660834.json) | [reference](MATRIX-cli-reference-py313-unit-65ee9bad3bf049c490822066848a86a0.json) | [compare](COMPARE-cli-py313-unit.json) |
|  | 3.14 | [candidate](MATRIX-cli-candidate-py314-unit-1aae689d0dcb41d5b8c674d50d398474.json) | [reference](MATRIX-cli-reference-py314-unit-4056342355b1404cb06814330057989b.json) | [compare](COMPARE-cli-py314-unit.json) |
| `sdk-py` · 711 IDs / 44 files | 3.11 | [candidate](MATRIX-sdk-py-candidate-py311-unit-6d4aefdb0d864108aaa87041221719b3.json) | [reference](MATRIX-sdk-py-reference-py311-unit-f12f74156cd346358bfc29c55c1af2d1.json) | [compare](COMPARE-sdk-py-py311-unit.json) |
|  | 3.12 | [candidate](MATRIX-sdk-py-candidate-py312-unit-07d3dd4ceb244e1da8795a2b4f9d85ec.json) | [reference](MATRIX-sdk-py-reference-py312-unit-97d3369501374583a13b39948d72619a.json) | [compare](COMPARE-sdk-py-py312-unit.json) |
|  | 3.13 | [candidate](MATRIX-sdk-py-candidate-py313-unit-962a5e2250234c8698b7dad070fd9d38.json) | [reference](MATRIX-sdk-py-reference-py313-unit-3473e21593e34229a688f48b002e8ed4.json) | [compare](COMPARE-sdk-py-py313-unit.json) |
|  | 3.14 | [candidate](MATRIX-sdk-py-candidate-py314-unit-0d613d9fcf1a4110a4a4350a18c3f75f.json) | [reference](MATRIX-sdk-py-reference-py314-unit-741897b0f3334275b6fca7732d29d342.json) | [compare](COMPARE-sdk-py-py314-unit.json) |

The CLI tests use a local Docker command double for capability discovery, image pulls and builds; it reports Docker 26.1.1 and Compose 2.27.0, accepts `pull`, and echoes `FROM` lines for `build`. This follows the tests' local-double contract and does not run a real image build or deployment. Test temporary files were directed to the disk-backed parity work area because the host `/tmp` tmpfs was full from earlier test artifacts.

The initial CLI attempts without the Docker double and with the full `/tmp` tmpfs failed on missing host tooling or disk space. Their logs and receipts remain preserved; only the later complete pass receipts above count for this matrix.

## Current pair: product conformance callbacks

The product-profile callback matrices use the exact candidate source `e7d38adef3e84fd29f72fc1f7dc4afa5e0e21938` and pinned LangGraph reference `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Memory has 120 callbacks and SQLite has 69 callbacks per interpreter. Every report pair reconciles all expected callbacks, source paths, backend metadata, capability reports and events.

| Backend | Python | Callback count | Comparison |
| --- | --- | ---: | --- |
| memory | 3.11 | 120 | [compare](../../conformance/5a76179-candidate/memory-py311-compare.json) |
| memory | 3.12 | 120 | [compare](../../conformance/5a76179-candidate/memory-py312-compare.json) |
| memory | 3.13 | 120 | [compare](../../conformance/5a76179-candidate/memory-py313-compare.json) |
| memory | 3.14 | 120 | [compare](../../conformance/5a76179-candidate/memory-py314-compare.json) |
| SQLite | 3.11 | 69 | [compare](../../conformance/5a76179-candidate/sqlite-py311-compare.json) |
| SQLite | 3.12 | 69 | [compare](../../conformance/5a76179-candidate/sqlite-py312-compare.json) |
| SQLite | 3.13 | 69 | [compare](../../conformance/5a76179-candidate/sqlite-py313-compare.json) |
| SQLite | 3.14 | 69 | [compare](../../conformance/5a76179-candidate/sqlite-py314-compare.json) |

PostgreSQL 15 and 16 each add 77 matching callbacks per interpreter. The combined product-profile matrix covers **343 callbacks per side and interpreter** across memory, SQLite and both PostgreSQL versions.

| Backend | Python | Callback count | Comparison |
| --- | --- | ---: | --- |
| PostgreSQL 15 | 3.11 | 77 | [compare](../../conformance/5a76179-candidate/postgres15-py311-compare.json) |
| PostgreSQL 15 | 3.12 | 77 | [compare](../../conformance/5a76179-candidate/postgres15-py312-compare.json) |
| PostgreSQL 15 | 3.13 | 77 | [compare](../../conformance/5a76179-candidate/postgres15-py313-compare.json) |
| PostgreSQL 15 | 3.14 | 77 | [compare](../../conformance/5a76179-candidate/postgres15-py314-compare.json) |
| PostgreSQL 16 | 3.11 | 77 | [compare](../../conformance/5a76179-candidate/postgres16-py311-compare.json) |
| PostgreSQL 16 | 3.12 | 77 | [compare](../../conformance/5a76179-candidate/postgres16-py312-compare.json) |
| PostgreSQL 16 | 3.13 | 77 | [compare](../../conformance/5a76179-candidate/postgres16-py313-compare.json) |
| PostgreSQL 16 | 3.14 | 77 | [compare](../../conformance/5a76179-candidate/postgres16-py314-compare.json) |

## Current pair: Redis checkpoint unit lane

With a disposable Redis service, the complete checkpoint unit lane passes for both sides on CPython 3.11–3.14: 303 IDs across five files per side and interpreter. Every comparison matches inventory IDs, nodes, outcomes, file sets and provenance. The two Python 3.14 serializer skips are upstream skips on both sides.

| Python | Candidate matrix | Reference matrix | Comparison |
| --- | --- | --- | --- |
| 3.11 | [candidate](MATRIX-checkpoint-candidate-py311-unit-9d34e1410e4f465f9589fd53fcb0981d.json) | [reference](MATRIX-checkpoint-reference-py311-unit-cfa88f944b134dcc866c4d54c3b95087.json) | [compare](COMPARE-checkpoint-py311-unit.json) |
| 3.12 | [candidate](MATRIX-checkpoint-candidate-py312-unit-1d14eaf513e1428693574bbb14df2e29.json) | [reference](MATRIX-checkpoint-reference-py312-unit-4c474a57f028478dafe147478bfccb70.json) | [compare](COMPARE-checkpoint-py312-unit.json) |
| 3.13 | [candidate](MATRIX-checkpoint-candidate-py313-unit-1c3b4159480b4f41bad79d4c6c67dc0f.json) | [reference](MATRIX-checkpoint-reference-py313-unit-ad84a53610714356877ea5d13c00a5ed.json) | [compare](COMPARE-checkpoint-py313-unit.json) |
| 3.14 | [candidate](MATRIX-checkpoint-candidate-py314-unit-049969bcaf9f42e3bebc7ddf78760f20.json) | [reference](MATRIX-checkpoint-reference-py314-unit-89a29a2c468e4ca2885489ede24fcd14.json) | [compare](COMPARE-checkpoint-py314-unit.json) |

The CPython 3.11 candidate and reference receipts predate this execution segment and are named in [the evidence index](../README.md); the comparison is linked here. The other three candidate/reference pairs were run on the current exact pair in this segment.

## Current pair: prebuilt unit lane

The complete `langgraph-prebuilt` unit lane passes and compares on CPython 3.11–3.14: 461 IDs across 10 files on Python 3.11–3.13, and 459 IDs across 10 files on Python 3.14. Python 3.14 has three matching upstream skips in the Pydantic v1 cases. Each side's prebuilt environment was refreshed with the core wheel for this exact pair before its run.

| Python | Candidate matrix | Reference matrix | Comparison |
| --- | --- | --- | --- |
| 3.11 | [candidate](MATRIX-prebuilt-candidate-py311-unit-ea69e07d53ba4029aefa220563c74f38.json) | [reference](MATRIX-prebuilt-reference-py311-unit-0cfa36bb53ae469fa56b07d58a83d5c1.json) | [compare](COMPARE-prebuilt-py311-unit.json) |
| 3.12 | [candidate](MATRIX-prebuilt-candidate-py312-unit-4c030812df7d4226a07967096081856c.json) | [reference](MATRIX-prebuilt-reference-py312-unit-cce6c283404c4b54a2550725785920ab.json) | [compare](COMPARE-prebuilt-py312-unit.json) |
| 3.13 | [candidate](MATRIX-prebuilt-candidate-py313-unit-ff6ba8498bfa4180bd900f28f89d1390.json) | [reference](MATRIX-prebuilt-reference-py313-unit-2bda808429b343a0881f1bd1a261fdf7.json) | [compare](COMPARE-prebuilt-py313-unit.json) |
| 3.14 | [candidate](MATRIX-prebuilt-candidate-py314-unit-dde067e3294a484082c856346ce68844.json) | [reference](MATRIX-prebuilt-reference-py314-unit-0de3ff897c2f453d8f275b213f4d3d09.json) | [compare](COMPARE-prebuilt-py314-unit.json) |

## Current pair: PostgreSQL checkpoint progress

The complete 436-ID PostgreSQL checkpoint unit lane passes and compares on PostgreSQL 15 and 16 for CPython 3.11–3.14. Each of the eight backend/interpreter comparisons matches all eight files and all 436 IDs.

| PostgreSQL | Python | Candidate | Reference | Comparison |
| --- | --- | --- | --- | --- |
| 15 | 3.11 | [candidate](MATRIX-checkpoint-postgres-candidate-py311-unit-319786105787473ba8d628f82abff236.json) | [reference](MATRIX-checkpoint-postgres-reference-py311-unit-d22cf0850541419f84cfe7e8e43dfbf8.json) | [compare](COMPARE-checkpoint-postgres15-py311-unit.json) |
| 15 | 3.12 | [candidate](MATRIX-checkpoint-postgres-candidate-py312-unit-4648f291d20447ccad1808aa3c93b575.json) | [reference](MATRIX-checkpoint-postgres-reference-py312-unit-8e8112bcc77d49aca82718ff04af6e77.json) | [compare](COMPARE-checkpoint-postgres15-py312-unit.json) |
| 15 | 3.13 | [candidate](MATRIX-checkpoint-postgres-candidate-py313-unit-cb9b5d486a114d3b9d31652dfbad7f8b.json) | [reference](MATRIX-checkpoint-postgres-reference-py313-unit-ff33592005284c98a7ac89c02ce0f16b.json) | [compare](COMPARE-checkpoint-postgres15-py313-unit.json) |
| 15 | 3.14 | [candidate](MATRIX-checkpoint-postgres-candidate-py314-unit-422313a72de8408a84c1cc26cbefa8b7.json) | [reference](MATRIX-checkpoint-postgres-reference-py314-unit-0a508cec6da441c1be868969100f20ac.json) | [compare](COMPARE-checkpoint-postgres15-py314-unit.json) |
| 16 | 3.11 | [candidate](MATRIX-checkpoint-postgres-candidate-py311-unit-8d974b0ab1a04ec3b9278979fac425f2.json) | [reference](MATRIX-checkpoint-postgres-reference-py311-unit-6b491d64725d4b858f05473da03b4023.json) | [compare](COMPARE-checkpoint-postgres16-py311-unit.json) |
| 16 | 3.12 | [candidate](MATRIX-checkpoint-postgres-candidate-py312-unit-010d4f01257e42e0a91ea37fcf431538.json) | [reference](MATRIX-checkpoint-postgres-reference-py312-unit-ff67cde0d97a48429ce58537dfb3888d.json) | [compare](COMPARE-checkpoint-postgres16-py312-unit.json) |
| 16 | 3.13 | [candidate](MATRIX-checkpoint-postgres-candidate-py313-unit-9effe0483fe14706a29e3c158c34677b.json) | [reference](MATRIX-checkpoint-postgres-reference-py313-unit-2eb0215a6ac644f588e71e4c87bf5676.json) | [compare](COMPARE-checkpoint-postgres16-py313-unit.json) |
| 16 | 3.14 | [candidate](MATRIX-checkpoint-postgres-candidate-py314-unit-987095922d0d4f5da464dd993345ec00.json) | [reference](MATRIX-checkpoint-postgres-reference-py314-unit-c5f5f60a5a064553a2543e7b05b50325.json) | [compare](COMPARE-checkpoint-postgres16-py314-unit.json) |

## Current pair: SDK live integration progress

Each completed SDK live run passes all 55 integration IDs using a local four-graph API fixture and the corresponding side's core wheel. All four candidate/reference pairs compare with identical nodes and outcomes. Candidate API worker snapshots on CPython 3.11–3.14 confirm that the paired native library was mapped into the API process. Reference worker snapshots on CPython 3.12–3.14 confirm the reference package ran without the candidate native library; a Python 3.11 reference worker snapshot is not yet recorded. Candidate CPython 3.12 has two passing attempts; the second was run to capture the worker snapshot. The table links each most recent comparison receipt.

| Python | Candidate | Reference | Comparison |
| --- | --- | --- | --- |
| 3.11 | [pass](MATRIX-sdk-py-candidate-py311-integration-48fe4525079443fc82bd3feafe9396e3.json) | [pass](MATRIX-sdk-py-reference-py311-integration-077f43e3cc1b450fad9cdf7999867da3.json) | [compare](COMPARE-sdk-py-py311-integration.json) |
| 3.12 | [pass](MATRIX-sdk-py-candidate-py312-integration-8e87fbd3e0c145f4b053fe5575e69605.json) | [pass](MATRIX-sdk-py-reference-py312-integration-627caca9503f4c2ea9ac8174604a92f8.json) | [compare](COMPARE-sdk-py-py312-integration.json) |
| 3.13 | [pass](MATRIX-sdk-py-candidate-py313-integration-eadb4f9beec44037922b7725b8af3e1f.json) | [pass](MATRIX-sdk-py-reference-py313-integration-a6b0eb1c527644b2a3d337624e6ac727.json) | [compare](COMPARE-sdk-py-py313-integration.json) |
| 3.14 | [pass](MATRIX-sdk-py-candidate-py314-integration-2bd63ca9814a4981b400e0a2d870c56b.json) | [pass](MATRIX-sdk-py-reference-py314-integration-a6a7e51bddb9461d86bbc03033ebcd24.json) | [compare](COMPARE-sdk-py-py314-integration.json) |
