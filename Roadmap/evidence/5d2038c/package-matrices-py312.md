# Package matrices · CPython 3.12

Candidate/native pair `5d2038c92b4f903aec87c228e7f16fd4f404d17b` was compared with the pinned LangGraph 1.3.6 reference. Both sides used CPython 3.12.16, the matching frozen test locks, and same-side wheels built from the pinned pair. Installed import origins and distribution RECORDs are captured in [the origin receipts](package-matrices-py312/origins/).

| Package and lane | Expected IDs per side | Candidate result | Reference result | Exact comparison |
| --- | ---: | --- | --- | --- |
| `langgraph` unit | 6,028 | 6,024 passed, 4 upstream skips; 68 files | 6,024 passed, 4 upstream skips; 68 files | [pass](offline-core-py312/matrix-compare.json) |
| `langgraph-prebuilt` unit | 461 | 461 passed; 10 files | 461 passed; 10 files | [pass](prebuilt-py312/matrix-compare.json) |
| `langgraph-checkpoint` unit with local Redis | 303 | 303 passed; 5 files | 303 passed; 5 files | [pass](checkpoint-redis-py312/matrix-compare.json) |
| `langgraph-checkpoint-conformance` wrapper | 1 | 1 passed | 1 passed | [pass](conformance-py312/matrix-compare.json) |
| `langgraph-checkpoint-sqlite` unit | 197 | 197 passed; 10 files | 197 passed; 10 files | [pass](sqlite-py312/matrix-compare.json) |
| `langgraph-checkpoint-postgres` unit, PostgreSQL 15 | 436 | 436 passed; 8 files | 436 passed; 8 files | [pass](postgres-py312/pg15/matrix-compare.json) |
| `langgraph-checkpoint-postgres` unit, PostgreSQL 16 | 436 | 436 passed; 8 files | 436 passed; 8 files | [pass](postgres-py312/pg16/matrix-compare.json) |
| `langgraph-cli` unit and local template checks | 784 | 784 passed; 17 files | 784 passed; 17 files | [pass](cli-py312/unit/matrix-compare.json) |
| `langgraph-sdk` unit | 711 | 711 passed; 44 files | 711 passed; 44 files | [pass](sdk-py312/unit/matrix-compare.json) |
| `langgraph-sdk` integration with local Agent Server | 55 | 55 passed; 19 files | 55 passed; 19 files | [pass](sdk-integration-py312/matrix-compare.json) |

Together, the rows cover all 8,976 distinct inventory IDs per side. Counting both PostgreSQL service profiles separately gives 9,412 physical executions per side: 9,408 passes and the same four upstream skips. Every matrix observed the complete expected node set with no failed, missing, unexpected, duplicate, or unexpectedly skipped nodes. All comparisons have identical IDs, files, terminal outcomes, provenance, and offline-network evidence.

Redis and PostgreSQL services ran in disposable Docker containers on per-run internal-only networks. The runner used locally cached images with pulls disabled and removed its containers and network after each run. The SDK integration tests ran against the pinned `langgraph dev` server in in-memory mode with four local graph fixtures; no licensed image, cloud credential, or external service was needed. The five template HEAD checks used their exact local response simulator. All accepted matrices ran under the loopback-only network guard and recorded no blocked external requests. See [SDK integration details and origin receipts](sdk-integration-py312/README.md).

Detailed per-file logs and receipts are stored beside each matrix receipt. This closes the current pair's CPython 3.12 pytest inventory, but not its other-interpreter or cross-platform matrices, supplemental runners, extended Rust-backed conformance, official service/deployment workflows, or remaining native repository/API projection.
