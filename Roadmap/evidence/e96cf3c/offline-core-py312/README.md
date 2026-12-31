# Exact-pair offline LangGraph core matrix · CPython 3.12

Candidate pair: `e96cf3cb05ec8672ed4effa1b17c1fef084f1f14`. Pinned reference: LangGraph 1.3.6, `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

The candidate matrix observed all **6,028/6,028 inventory IDs** across **68/68 files**: 6,024 passed and four upstream skips, with zero failed files, missing IDs, extra IDs, duplicate nodes, or unexpected nodes. The offline guard was enabled; no blocked external requests were recorded. The local API fixture completed with no external requests.

The exact comparison against the pinned reference reports `status: pass`: same file set and inventory, 6,028 observed nodes on each side, matching terminal outcomes, provenance, and offline-network evidence. There are no comparison errors or differences. See the [candidate matrix receipt](candidate/artifacts/MATRIX-langgraph-candidate-py312-unit-779ac14362744564a802672b00f30b57.json), [reference matrix receipt](../../1bcb3bc/offline-core-py312/reference/artifacts/MATRIX-langgraph-reference-py312-unit-34536ffb04db428f85d01ad3eaf9cc3c.json), and [comparison receipt](comparison.json).

This closes only the exact-pair CPython 3.12 LangGraph core unit lane. Other exact-pair inventories and remaining parity gates are tracked in the [pair evidence index](../README.md).
