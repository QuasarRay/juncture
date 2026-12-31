# Package matrices · CPython 3.12

Candidate/native pair `1bcb3bcdfabed63af73bc3ba344ea142c6121036` was compared with the pinned LangGraph 1.3.6 reference. Each side used CPython 3.12.16, the exact frozen test locks, and the package wheel selected by the pair. The candidate LangGraph wheel is recorded in [the native build receipt](../native/build-py312.json); its SHA-256 is `cd2d439111a3ca2f484a91c9f6da09b0f2fa1211737d5806934b8ad5131145d3`.

| Package and lane | Expected IDs per side | Candidate result | Reference result | Exact comparison |
| --- | ---: | --- | --- | --- |
| `langgraph` unit | 6,028 | 6,024 passed, 4 upstream skips; 68 files | 6,024 passed, 4 upstream skips; 68 files | [pass](offline-core-py312/comparison.json) |
| `langgraph-prebuilt` unit | 461 | 461 passed; 10 files | 461 passed; 10 files | [pass](prebuilt/comparison.json) |
| `langgraph-checkpoint` unit with local Redis | 303 | 303 passed; 5 files | 303 passed; 5 files | [pass](checkpoint/comparison.json) |
| `langgraph-checkpoint-conformance` wrapper | 1 | 1 passed | 1 passed | [pass](checkpoint-conformance/comparison.json) |
| `langgraph-checkpoint-sqlite` unit | 197 | 197 passed; 10 files | 197 passed; 10 files | [pass](sqlite/comparison.json) |
| `langgraph-checkpoint-postgres` unit, PostgreSQL 15 | 436 | 436 passed; 8 files | 436 passed; 8 files | [pass](postgres/pg15/comparison.json) |
| `langgraph-checkpoint-postgres` unit, PostgreSQL 16 | 436 | 436 passed; 8 files | 436 passed; 8 files | [pass](postgres/pg16/comparison.json) |
| `langgraph-cli` unit and local template checks | 784 | 784 passed; 17 files | 784 passed; 17 files | [pass](cli/comparison.json) |
| `langgraph-sdk` unit | 711 | 711 passed; 44 files | 711 passed; 44 files | [pass](sdk/comparison.json) |
| `langgraph-sdk` integration with local Agent Server | 55 | 55 passed; 19 files | 55 passed; 19 files | [pass](sdk-integration/comparison.json) |

These rows cover all **8,976 distinct pytest inventory IDs** per side. Counting PostgreSQL 15 and 16 separately gives **9,412 physical executions** per side: 9,408 passes and four matching upstream skips. Every comparison reports identical files, IDs, nodes, terminal outcomes, pinned provenance, and offline-network evidence.

Redis and PostgreSQL ran as disposable local Docker services on internal-only networks with pulls disabled. SDK integration ran against each side's local in-memory `langgraph dev` server and four pinned graph fixtures. No hosted service or credential was used. Every accepted matrix used the loopback-only guard and recorded zero blocked external requests. The [SDK integration details and origin receipts](sdk-integration/README.md) include local-server and installed-wheel provenance.

This closes the current pair's CPython 3.12 pytest inventory. Current-pair CPython 3.11 package rows beyond core, full core matrices on CPython 3.13 and 3.14, other platforms, supplemental runners, extended Rust-backed conformance, official service/deployment workflows, distributed-agent lanes, and the remaining native repository/API projection remain open.
