# Product checkpoint conformance

The candidate source is pair commit `f75340d09fea0beceab7646942b74dc01fed896e`; the oracle is pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Each candidate and oracle process imported its own source tree. The comparator reconciled the exact callback inventory, events, module origins and source identities.

| Backend | Callback count per side | Candidate | Pinned oracle | Comparison |
| --- | ---: | --- | --- | --- |
| Memory | 120 | [report](memory-candidate.json) | [report](memory-oracle.json) | [match](memory-comparison.json) |
| SQLite | 69 | [report](sqlite-candidate.json) | [report](sqlite-oracle.json) | [match](sqlite-comparison.json) |
| PostgreSQL 15 | 77 | [report](postgres15-candidate.json) | [report](postgres15-oracle.json) | [match](postgres15-comparison.json) |
| PostgreSQL 16 | 77 | [report](postgres16-candidate.json) | [report](postgres16-oracle.json) | [match](postgres16-comparison.json) |

All four product comparisons passed on CPython 3.12.16. Product profiles exercise the saver APIs through Python adapters; they do not prove Rust execution for every callback. The extended Rust-backed conformance fixture is still missing, so the extended profile remains open.
