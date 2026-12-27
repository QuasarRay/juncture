# Checkpoint product conformance · exact pair 76ba945

Candidate pair `76ba94590d56512edd65440aae468078aa216118`; pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Candidate and oracle ran in separate processes with source-origin checks. Candidate runs set the native library built from this exact candidate/native pair. The product profile exercises the public Python saver adapters; it does not prove that every callback executes Rust code.

## Complete product matrix

Each interpreter row has the full `--all` product profile for memory, in-memory SQLite, PostgreSQL 15.20 and PostgreSQL 16.16. Each report pair was compared against the other source tree. The comparator verifies the exact source identities, normalized module owners, database metadata, capability reports, callback events and inventory callback counts.

| CPython | Memory · 120 | SQLite · 69 | PostgreSQL 15 · 77 | PostgreSQL 16 · 77 | Total |
| --- | --- | --- | --- | --- | ---: |
| 3.11.18 | [compare](memory-py311-compare.json) | [compare](sqlite-py311-compare.json) | [compare](postgres15-py311-compare.json) | [compare](postgres16-py311-compare.json) | 343 |
| 3.12.16 | [compare](memory-compare.json) | [compare](sqlite-compare.json) | [compare](postgres15-compare.json) | [compare](postgres16-compare.json) | 343 |
| 3.13.18 | [compare](memory-py313-compare.json) | [compare](sqlite-py313-compare.json) | [compare](postgres15-py313-compare.json) | [compare](postgres16-py313-compare.json) | 343 |
| 3.14.10 | [compare](memory-py314-compare.json) | [compare](sqlite-py314-compare.json) | [compare](postgres15-py314-compare.json) | [compare](postgres16-py314-compare.json) | 343 |
| **Total** | **480** | **276** | **308** | **308** | **1,372** |

All 16 report pairs pass comparison. Each pair reports exactly 120 memory, 69 SQLite or 77 PostgreSQL callbacks. PostgreSQL metadata records server versions 150020 and 160016. Full candidate and oracle JSON reports are next to the comparison files.

Native build receipts for CPython 3.11, 3.13 and 3.14 are [311](../native-cp311.json), [313](../native-cp313.json) and [314](../native-cp314.json). Each receipt records the exact candidate and native commits and trees. The CPython 3.12 build receipt is indexed in the enclosing pair evidence.

## Exact rows

- C001 `put::test_put_returns_config` passes on memory for candidate and oracle: [oracle](memory-c001-oracle.json), [candidate](memory-c001-candidate.json).
- C002 `put::test_put_returns_config` passes on SQLite: [oracle](sqlite-c002-oracle.json), [candidate](sqlite-c002-candidate.json).
- C003 `put::test_put_returns_config` passes on PostgreSQL 15: [oracle](postgres15-c003-oracle.json), [candidate](postgres15-c003-candidate.json); and PostgreSQL 16: [oracle](postgres16-c003-oracle.json), [candidate](postgres16-c003-candidate.json).

The full `--all` product reports above include these callbacks and every other detected product callback for all four interpreters.

## Original pytest wrappers

The unmodified P0304 memory validator and SQL delta wrappers P0783/P0434 also pass on all four interpreters, with PostgreSQL tested on both supported versions. See the [16 wrapper runs and JUnit reports](wrappers/README.md).

## Comparator regressions

`parity/tests/test_conformance_compare.py` passes **8 tests** on the paired native environment. Negative controls reject a missing callback, duplicate callback, removed required override and added unsupported override. Extended baseline probes stay explicitly marked as not passing the extended profile.

## Remaining conformance work

The four-interpreter product matrix is complete. The independent Rust-backed extended fixture remains open: it must execute all 143 callbacks per backend (including pointer and transcript cases) against real paired Rust storage in a separate test-only process. Product reports do not substitute for that extended profile.
