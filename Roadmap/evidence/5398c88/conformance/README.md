# Checkpoint product conformance · exact pair 5398c88

Candidate pair `5398c880d3475813ec5f072aa22fd07ebdf82fec` (candidate source `55f902c3b27a34bba076b1707f0570dc036be782`, native source `76fc0d246053eaef7900cbfc260d155b6065776b`) was compared with pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26` on CPython 3.12.16. Candidate and oracle ran in separate processes. The candidate process loaded the paired native artifact from the parent evidence directory.

## Complete product profile

| Backend | Callbacks per side | Comparison |
| --- | ---: | --- |
| Memory | 120 | [compare](memory-compare.json) |
| In-memory SQLite | 69 | [compare](sqlite-compare.json) |
| PostgreSQL 15.20 | 77 | [compare](postgres15-compare.json) |
| PostgreSQL 16.16 | 77 | [compare](postgres16-compare.json) |
| **Total** | **343** | All four comparisons pass |

Candidate and oracle JSON receipts are stored beside each comparison. The PostgreSQL reports identify server versions 150020 and 160016. The comparator checks source identities, normalized module origins, database metadata, capabilities, callback events and exact inventory counts.

The comparator regression suite passes **8 tests** on this exact pair, including rejection of missing or duplicate callbacks and missing or added capability overrides.

These product profiles exercise the saver APIs and do not prove native Rust execution for every callback. The independent Rust-backed extended fixture remains open and is not counted as passed.
