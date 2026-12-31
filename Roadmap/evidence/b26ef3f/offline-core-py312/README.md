# Offline core matrix · CPython 3.12 · `b26ef3f`

Candidate pair: `b26ef3f9cfbfb58069a0abf9879e7eb1575513ff`. Pinned reference: LangGraph 1.3.6, `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

The candidate and reference each observed **6,028 of 6,028 inventory IDs** across **68 of 68 files**: 6,024 passed and four upstream skips, with no failures, missing IDs, extra IDs, duplicate nodes, or unexpected nodes. Both runs used the offline guard and local API, PostgreSQL 16, and Redis fixtures. Their comparison reports matching files, inventory, nodes, terminal outcomes, provenance, and offline-network evidence. No external requests were blocked or needed.

- [Candidate matrix receipt](candidate/artifacts/MATRIX-langgraph-candidate-py312-unit-814f4556b2e7497f978e91cd1be8fd53.json)
- [Reference matrix receipt](reference/artifacts/MATRIX-langgraph-reference-py312-unit-f5d41957b2944bd097aebf31bdc9fa8d.json)
- [Exact comparison](comparison.json)

This result predates a source-only relocation of the cache loader into the existing `InMemoryCache.__init__` body. The focused cache graph tests pass on the successor `76948b8` pair; the complete matrix remains to be rerun on that pair.
