# Product checkpoint conformance

Candidate `4788946577c8839667973ad62f21c3f31b095de4` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26` were run in separate CPython 3.12.16 processes. The candidate process loaded the paired native artifact from receipt [pair-build-cp312.json](../pair-build-cp312.json). The product `--all` profiles and independent comparator passed:

| Backend | Callbacks per side | Server |
| --- | ---: | --- |
| Memory | 120 | — |
| SQLite | 69 | — |
| PostgreSQL | 77 | 15.20 |
| PostgreSQL | 77 | 16.16 |

The comparator reconciled **343 product callbacks per side**, exact source commits and trees, module owners, capabilities, database metadata and events. Candidate and oracle reports sit beside each comparison:

- [Memory](memory-parity.json)
- [SQLite](sqlite-parity.json)
- [PostgreSQL 15](postgres15-parity.json)
- [PostgreSQL 16](postgres16-parity.json)

These reports exercise Python checkpoint savers and their conformance callbacks. They do not establish that the separate extended Rust-backed fixture or all native Rust APIs are complete.
