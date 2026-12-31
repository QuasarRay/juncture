# Clean product conformance reports · pair `340afed`

Each report runs the full CPython 3.12.16 `product` profile in a role-specific environment. The candidate uses the exact candidate source checkout; the oracle uses pinned LangGraph. Their full JSON event reports and comparisons are retained here.

| Backend | Candidate | Oracle | Comparison | Events |
| --- | --- | --- | --- | ---: |
| Memory | [report](candidate-memory.json) | [report](reference-memory.json) | [comparison](compare-memory.json) | 120 |
| SQLite | [report](candidate-sqlite.json) | [report](reference-sqlite.json) | [comparison](compare-sqlite.json) | 69 |
| PostgreSQL 15.20 | [report](candidate-postgres15.json) | [report](reference-postgres15.json) | [comparison](compare-postgres15.json) | 77 |
| PostgreSQL 16.16 | [report](candidate-postgres16.json) | [report](reference-postgres16.json) | [comparison](compare-postgres16.json) | 77 |

All comparisons reconcile. Candidate report totals are 343 passed, zero failed and 13 skipped across the four backend runs. The skips are matching product capability absences.
