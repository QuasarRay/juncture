# CPython 3.11 product conformance reports · pair `340afed`

Each pair uses CPython 3.11.18, role-specific clean environments and the full `product` validator. The reports check source-module origins and exact source commits.

| Backend | Candidate | Oracle | Comparison | Callbacks |
| --- | --- | --- | --- | ---: |
| Memory | [report](candidate-memory.json) | [report](reference-memory.json) | [comparison](compare-memory.json) | 120 |
| SQLite | [report](candidate-sqlite.json) | [report](reference-sqlite.json) | [comparison](compare-sqlite.json) | 69 |
| PostgreSQL 15.20 | [report](candidate-postgres15.json) | [report](reference-postgres15.json) | [comparison](compare-postgres15.json) | 77 |
| PostgreSQL 16.16 | [report](candidate-postgres16.json) | [report](reference-postgres16.json) | [comparison](compare-postgres16.json) | 77 |

All four comparisons reconcile. Candidate report totals are 343 passed, zero failed and 13 skipped. The skips are matching product capability absences.
