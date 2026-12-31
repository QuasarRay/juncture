# Checkpoint product conformance · exact pair 9d6b60c

Candidate pair `9d6b60c82670455753227f1e2c83980354e9ccb8`; pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Oracle and candidate ran in separate processes on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10. Candidate runs loaded the exact-pair native extension for each interpreter. The comparator checks source identities, normalized module origins, backend metadata, capability reports, callback events and exact inventory counts.

| CPython | Memory · 120 | SQLite · 69 | PostgreSQL 15 · 77 | PostgreSQL 16 · 77 | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3.11.18 | [compare](memory-py311-compare.json) | [compare](sqlite-py311-compare.json) | [compare](postgres15-py311-compare.json) | [compare](postgres16-py311-compare.json) | 343 |
| 3.12.16 | [compare](memory-compare.json) | [compare](sqlite-compare.json) | [compare](postgres15-compare.json) | [compare](postgres16-compare.json) | 343 |
| 3.13.18 | [compare](memory-py313-compare.json) | [compare](sqlite-py313-compare.json) | [compare](postgres15-py313-compare.json) | [compare](postgres16-py313-compare.json) | 343 |
| 3.14.10 | [compare](memory-py314-compare.json) | [compare](sqlite-py314-compare.json) | [compare](postgres15-py314-compare.json) | [compare](postgres16-py314-compare.json) | 343 |
| **Total** | **480** | **276** | **308** | **308** | **1,372** |

All 16 comparisons pass. Paired oracle and candidate reports are stored beside each comparison. PostgreSQL reports identify server versions 150020 and 160016. These product profiles exercise the saver APIs; they do not prove that every callback executes Rust code. The independent Rust-backed extended fixture and its 143 callbacks per backend remain open.

The paired comparator regression suite passes **8 tests on each of CPython 3.11, 3.12, 3.13 and 3.14**, including negative controls for incomplete or duplicate callback reports and missing or extra capability overrides: [3.11](../conformance-comparator-cp311.xml), [3.12](../conformance-comparator-cp312.xml), [3.13](../conformance-comparator-cp313.xml), [3.14](../conformance-comparator-cp314.xml). The checkpoint conformance package's original pytest wrapper passes **1 test on each interpreter**: [3.11](../checkpoint-conformance-cp311.xml), [3.12](../checkpoint-conformance-cp312.xml), [3.13](../checkpoint-conformance-cp313.xml), [3.14](../checkpoint-conformance-cp314.xml).

## Current-pair follow-up: 5500acf

The exact pair `5500acf7fca56d4dfe0fbe644899b757579d8dfe` with native revision `1885b9d8d93f9482067f87c38c752c6a5e56ccc3` passes all **343 product callbacks on each of CPython 3.11–3.14**, for **1,372 matched callbacks**. Each candidate report compares with the pinned LangGraph oracle report above:

| CPython | Memory · 120 | SQLite · 69 | PostgreSQL 15 · 77 | PostgreSQL 16 · 77 | Total |
| --- | --- | --- | --- | --- | ---: |
| 3.11 | [compare](memory-5500acf-py311-compare.json) | [compare](sqlite-5500acf-py311-compare.json) | [compare](postgres15-5500acf-py311-compare.json) | [compare](postgres16-5500acf-py311-compare.json) | 343 |
| 3.12 | [compare](memory-5500acf-compare.json) | [compare](sqlite-5500acf-compare.json) | [compare](postgres15-5500acf-compare.json) | [compare](postgres16-5500acf-compare.json) | 343 |
| 3.13 | [compare](memory-5500acf-py313-compare.json) | [compare](sqlite-5500acf-py313-compare.json) | [compare](postgres15-5500acf-py313-compare.json) | [compare](postgres16-5500acf-py313-compare.json) | 343 |
| 3.14 | [compare](memory-5500acf-py314-compare.json) | [compare](sqlite-5500acf-py314-compare.json) | [compare](postgres15-5500acf-py314-compare.json) | [compare](postgres16-5500acf-py314-compare.json) | 343 |

All 16 current-pair comparisons pass and reconcile source identity, module origins, server metadata, capability reports and callback events. These product checks compare saver behavior; they do not prove that every callback executes Rust code. The independent Rust-backed extended fixture remains open. The broader native projection remains incomplete, with **154 required Rust paths missing** and one workspace membership mismatch.
