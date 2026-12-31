# Checkpoint conformance and adapter matrices — pair `340afed`

## Scope and pinned inputs

These comparisons cover all inventoried unit IDs for `langgraph-checkpoint-conformance`, `langgraph-checkpoint-sqlite`, and `langgraph-checkpoint-postgres` on candidate/native pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. All runs used CPython 3.12.16 and role-specific locked environments with installed wheels checked by module origin and distribution RECORD.

## Results

| Package lane | Candidate and reference | Exact comparison |
| --- | ---: | --- |
| Checkpoint conformance | 1/1 each, no skips | [Comparison](clean/checkpoint-conformance-unit-compare.json) |
| Checkpoint SQLite | 197/197 each, no skips | [Comparison](clean/checkpoint-sqlite-unit-compare.json) |
| Checkpoint PostgreSQL | 436/436 each, no skips | [Comparison](clean/checkpoint-postgres-unit-compare.json) |

Each comparison reports the same complete file set, exact inventory IDs, node IDs, terminal outcomes, and provenance, with zero missing or extra tests. The PostgreSQL lane used a disposable PostgreSQL 16 service.

## CPython 3.11.18

All three adapter lanes also pass on CPython 3.11.18. Checkpoint conformance is 1/1, SQLite is 197/197, and PostgreSQL is 436/436 against both PostgreSQL 15.20 and 16.16. The exact comparisons have zero file, ID, node, outcome or provenance differences. The [complete 3.11 package matrix](package-matrices-py311.md) links the per-file receipts and origin audits.

## Receipts

### Checkpoint conformance

- Candidate: [matrix](clean/checkpoint-conformance-candidate/MATRIX-checkpoint-conformance-candidate-py312-unit-be572811c7a748689374c29d5fb9b8d4.json), [environment](clean/conformance-env-candidate.json), [origin audit](clean/conformance-origin-candidate.json)
- Reference: [matrix](clean/checkpoint-conformance-reference/MATRIX-checkpoint-conformance-reference-py312-unit-31cacaee23ff4d21ad87f3d64956d8c8.json), [environment](clean/conformance-env-reference.json), [origin audit](clean/conformance-origin-reference.json)

### Checkpoint SQLite

- Candidate: [matrix](clean/checkpoint-sqlite-candidate/MATRIX-checkpoint-sqlite-candidate-py312-unit-3c847954f38c4d2681cc344b59b7a0b2.json), [environment](clean/sqlite-env-candidate.json), [origin audit](clean/sqlite-origin-candidate.json)
- Reference: [matrix](clean/checkpoint-sqlite-reference/MATRIX-checkpoint-sqlite-reference-py312-unit-123be20f403345d5b005e88df78a3092.json), [environment](clean/sqlite-env-reference.json), [origin audit](clean/sqlite-origin-reference.json)

### Checkpoint PostgreSQL

- Candidate: [matrix](clean/checkpoint-postgres-candidate-final/MATRIX-checkpoint-postgres-candidate-py312-unit-e3b3f2d213e140088f05dd4807f693e5.json), [environment](clean/postgres-env-candidate.json), [origin audit](clean/postgres-origin-candidate.json)
- Reference: [matrix](clean/checkpoint-postgres-reference-final/MATRIX-checkpoint-postgres-reference-py312-unit-003341fa9d704176a65f40f59967a9d0.json), [environment](clean/postgres-env-reference.json), [origin audit](clean/postgres-origin-reference.json)

The PostgreSQL and SQLite test environments also install the pinned core-suite `httpx==0.29.0` dependency and the role-built `langgraph-checkpoint-conformance==0.0.3` wheel used by their graph and conformance tests. The conformance wheels built from the two pinned source trees have matching SHA-256 values. The first PostgreSQL attempts lacked these two declared test companions and are retained as diagnostics; only the final matrices above count.

This closes these three package unit lanes for CPython 3.12.16 on this pair. Other package, integration, interpreter, platform, deployment, benchmark, and native-layout gates remain open.
