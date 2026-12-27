# Product checkpoint conformance

Candidate `a54a1363c457242158964c80a4797cb3bb3dc5ae` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26` ran in separate CPython 3.12.16 processes. The product profiles matched their full callback inventories:

| Backend | Callbacks per side | PostgreSQL server |
| --- | ---: | --- |
| Memory | 120 | — |
| SQLite | 69 | — |
| PostgreSQL | 77 | 15.20 (`150020`) |
| PostgreSQL | 77 | 16.16 (`160016`) |

`conformance_compare.py` reconciled **343 product callbacks per side**, exact source commits and trees, module owners, capabilities, database metadata and events. These reports exercise the Python checkpoint savers; they do not prove native Rust execution or close the separate extended test-only profile.

| Backend | Candidate | Oracle | Comparison |
| --- | --- | --- | --- |
| Memory | [report](memory-candidate.json) | [report](memory-oracle.json) | [120 callbacks](memory-parity.json) |
| SQLite | [report](sqlite-candidate.json) | [report](sqlite-oracle.json) | [69 callbacks](sqlite-parity.json) |
| PostgreSQL 15.20 | [report](postgres15-candidate.json) | [report](postgres15-oracle.json) | [77 callbacks](postgres15-parity.json) |
| PostgreSQL 16.16 | [report](postgres16-candidate.json) | [report](postgres16-oracle.json) | [77 callbacks](postgres16-parity.json) |
