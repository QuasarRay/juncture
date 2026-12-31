# Exact-pair offline LangGraph core matrix · CPython 3.14

Candidate pair: `e96cf3cb05ec8672ed4effa1b17c1fef084f1f14`. Pinned reference: LangGraph 1.3.6, `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

The candidate and reference matrices each observed all **6,028/6,028 inventory IDs** across **68/68 files**: 6,024 passed and four upstream skips per side, with zero failed files, missing IDs, extra IDs, duplicate nodes, or unexpected nodes. Both offline guards were enabled and recorded no blocked external requests. The local API fixtures completed with no external requests. The test environments used CPython 3.14.10; the API fixtures used their matching pinned CPython 3.12 environments.

The exact comparison reports `status: pass`: same file set and inventory, 6,028 observed nodes on each side, matching terminal outcomes, provenance, and offline-network evidence. There are no comparison errors or differences. See the [candidate matrix receipt](candidate/artifacts/MATRIX-langgraph-candidate-py314-unit-19597c7842be4472b16dd7544a47cc7c.json), [reference matrix receipt](reference/artifacts/MATRIX-langgraph-reference-py314-unit-62fb28f5b4ed48c3a65b4063f16bbed8.json), and [comparison receipt](comparison.json).

This closes only the exact-pair CPython 3.14 LangGraph core unit lane. Other exact-pair inventories and remaining parity gates are tracked in the [pair evidence index](../README.md).
