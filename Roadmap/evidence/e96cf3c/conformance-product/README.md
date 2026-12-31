# Exact-pair checkpoint product conformance

Pair `e96cf3c` uses candidate source `37be7abfe1ed95fe4865763add664405d3af9852`, native source `aa13598c8125ef61ac7a99b226bfad6635359f22`, and pinned LangGraph 1.3.6 reference `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

The complete product callback inventory matches on candidate and reference for CPython 3.11, 3.12, 3.13 and 3.14. Each interpreter covers 343 callback executions: 120 memory, 69 SQLite, 77 PostgreSQL 15, and 77 PostgreSQL 16. Every backend/version comparison reconciles the exact callback names, module origins, server version and offline-network evidence. PostgreSQL runs use locally cached images, internal-only networks and temporary data; all reports record no blocked outbound access.

The 23 extended-profile rows per backend are not counted as product passes. Their independent Rust-backed fixture remains open. The pinned test suite's checkpoint-conformance pytest wrapper is separately covered in the [CPython 3.12 package matrix](../package-py312/README.md).

## Comparison receipts

| Python | Memory | SQLite | PostgreSQL 15 | PostgreSQL 16 |
| --- | --- | --- | --- | --- |
| 3.11 | [exact](memory-py311-comparison.json) | [exact](sqlite-py311-comparison.json) | [exact](postgres-pg15-py311-comparison.json) | [exact](postgres-pg16-py311-comparison.json) |
| 3.12 | [exact](memory-comparison.json) | [exact](sqlite-comparison.json) | [exact](postgres-pg15-comparison.json) | [exact](postgres-pg16-comparison.json) |
| 3.13 | [exact](memory-py313-comparison.json) | [exact](sqlite-py313-comparison.json) | [exact](postgres-pg15-py313-comparison.json) | [exact](postgres-pg16-py313-comparison.json) |
| 3.14 | [exact](memory-py314-comparison.json) | [exact](sqlite-py314-comparison.json) | [exact](postgres-pg15-py314-comparison.json) | [exact](postgres-pg16-py314-comparison.json) |
