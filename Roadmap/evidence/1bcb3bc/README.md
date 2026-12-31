# Juncture pair `1bcb3bc` progress evidence

Candidate commit `1bcb3bcdfabed63af73bc3ba344ea142c6121036` pairs candidate source `37be7abfe1ed95fe4865763add664405d3af9852` with native source `39c8ffb432e2d2d709a674e213ec1531f67881f1`. The candidate tree is `9eb2b5c9f8b04fcf306d5913fd0139d24f38527c`; the native tree is `ecaf626e72cb5b2f64f8f51c89344c22c662b7f7`.

## Verified

- The current pair's Juncture candidate passes the complete **6,028-ID LangGraph core unit matrix on CPython 3.11**: 6,024 passed, four upstream skips, 68 files, no failed files, missing nodes, duplicate nodes, or unexpected outcomes. The matrix ran with the offline network guard; the local API server recorded no blocked external attempts. See the [matrix receipt](offline-core-py311/candidate/artifacts/MATRIX-langgraph-candidate-py311-unit-6507307e81154e178f95abf02c985686.json) and [core evidence details](offline-core-py311/README.md).
- The pinned LangGraph reference passes the same **6,028-ID core matrix on CPython 3.11**: 6,024 passed and the same four upstream skips across the same 68 files. Candidate/reference receipt comparison passes with no inventory, node, outcome, provenance, or offline-network differences. See the [reference matrix receipt](offline-core-py311/reference/artifacts/MATRIX-langgraph-reference-py311-unit-39f35bf80c374e028a007fef26605413.json) and [comparison receipt](offline-core-py311/comparison.json).
- Candidate and pinned reference also pass the complete **6,028-ID LangGraph core unit matrix on CPython 3.12**: 6,024 passed, four upstream skips, and exact comparison parity across the same 68 files. Neither offline guard recorded blocked external requests. See [CPython 3.12 core evidence](offline-core-py312/README.md).
- The current pair passes the complete **8,976-ID CPython 3.12 pytest inventory** on candidate and reference, including SDK integration against paired local in-memory Agent Servers. Counting PostgreSQL 15 and 16 separately gives 9,412 physical executions per side: 9,408 passes and four matching upstream skips. All package comparisons have zero inventory, node, outcome, provenance, and offline-network differences. See the [current-pair CPython 3.12 package matrix](package-py312/README.md).
- The candidate's static Python API and layout projection reports **zero differences** for the immutable pair commit; see the [projection receipt](native/python-api-projection.txt).
- Native owner F0159 (`langgraph.cache.base`) has a Rust contract module at the projected package path. Formatting, the checkpoint crate's three unit tests, Clippy with warnings denied, and offline docs generation pass; see [Rust check evidence](native/rust-checks.md). The [CPython 3.11 build receipt and wheel](native/build-py311.json) and [CPython 3.12 build receipt and wheel](native/build-py312.json) identify the exact pair and binary digests.
- The native static projection is down to **146 differences**: 145 required Rust paths remain missing and the root workspace membership still differs. There are no added extra paths in this audit. See [projection output](native/projection.txt).

## Scope of the evidence

The current pair's complete CPython 3.12 pytest inventory is now verified. The earlier full matrix in [evidence `5d2038c`](../5d2038c/package-matrices-py312.md) remains historical evidence for that pair. Current-pair CPython 3.11 package coverage beyond core, full core matrices on CPython 3.13 and 3.14, other platforms, supplemental workflows, and native repository/API projection gates remain open.

The full test, API, and repository parity objective is not complete.
