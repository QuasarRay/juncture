# Product checkpoint conformance

Candidate `3920568a9618cb3cbe647a03405ce4002cdb0c1c` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26` were run in separate CPython 3.12.16 processes. The product `--all` profiles and the independent comparator passed:

| Backend | Callbacks per side | PostgreSQL server |
| --- | ---: | ---: |
| Memory | 120 | — |
| SQLite | 69 | — |
| PostgreSQL | 77 | 15.20 (`150020`) |
| PostgreSQL | 77 | 16.16 (`160016`) |

The comparator reconciled **343 product callbacks per side**, exact source commits and trees, module owners, capabilities, database metadata and events. These reports exercise the Python checkpoint savers and do not establish native Rust execution.

The candidate and oracle reports sit beside each comparator result:

- [Memory](memory-parity.json)
- [SQLite](sqlite-parity.json)
- [PostgreSQL 15](postgres15-parity.json)
- [PostgreSQL 16](postgres16-parity.json)
