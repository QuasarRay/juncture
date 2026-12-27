# Checkpoint product conformance · exact pair 76ba945

Candidate pair `76ba94590d56512edd65440aae468078aa216118`; pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`; CPython 3.12.16. Candidate and oracle ran in separate processes with source-origin checks. Candidate runs loaded the paired native artifact, while the conformance profile exercised the public Python saver adapters.

## Exact rows

- C001 `put::test_put_returns_config` passes for candidate and oracle on memory: [oracle](memory-c001-oracle.json), [candidate](memory-c001-candidate.json).
- C002 `put::test_put_returns_config` passes for candidate and oracle on SQLite: [oracle](sqlite-c002-oracle.json), [candidate](sqlite-c002-candidate.json).
- C003 `put::test_put_returns_config` passes for candidate and oracle on PostgreSQL 15: [oracle](postgres15-c003-oracle.json), [candidate](postgres15-c003-candidate.json); and PostgreSQL 16: [oracle](postgres16-c003-oracle.json), [candidate](postgres16-c003-candidate.json).

## Complete product profiles

| Backend | Callbacks per side | Comparator |
| --- | ---: | --- |
| Memory | 120 | [memory comparison](memory-compare.json) |
| SQLite | 69 | [SQLite comparison](sqlite-compare.json) |
| PostgreSQL 15 | 77 | [PostgreSQL 15 comparison](postgres15-compare.json) |
| PostgreSQL 16 | 77 | [PostgreSQL 16 comparison](postgres16-compare.json) |
| **Total** | **343** | All comparisons passed. |

The reports include all capability start/results callbacks, exact module origins, source commit/tree identities and PostgreSQL server versions. Every callback reconciles against the pinned C inventory, including capabilities inherited from `BaseCheckpointSaver`. C001/C002/C003 results and full candidate/oracle reports are next to each comparison.

## Comparator regressions

`parity/tests/test_conformance_compare.py` passes **8 tests** on the paired native environment. Negative controls reject a missing callback, duplicate callback, removed required override and added unsupported override. Extended baseline probes stay explicitly marked as not passing the extended profile.

## Remaining conformance work

This matrix covers CPython 3.12.16 only. The other interpreter versions, the independent Rust-backed extended fixture and all remaining inherited/absent product cases remain open. The product reports do not establish native Rust execution for every case.
