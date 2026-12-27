# Extended conformance baseline probes

These are CPython 3.12.16 baseline probes against candidate `3920568a9618cb3cbe647a03405ce4002cdb0c1c` and pinned oracle `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. They run the exact inventory rows against the unmodified product implementations. The reports do not install the separate Rust-backed extended fixture, and every comparator correctly records `extended_profile_passed: false`.

| Backend | Rows | Candidate/oracle outcomes | Probe complete | Comparator |
| --- | ---: | --- | --- | --- |
| Memory | 23 | Match | Yes | [memory parity](memory-parity.json) |
| SQLite | 74 | Match | Yes | [SQLite parity](sqlite-parity.json) |
| PostgreSQL 15.20 | 66 | Match | No: C426 fails identically on both sides | [PostgreSQL 15 parity](postgres15-parity.json) |
| PostgreSQL 16.16 | 66 | Match | No: C426 fails identically on both sides | [PostgreSQL 16 parity](postgres16-parity.json) |

The PostgreSQL baseline failure is C426, `transcript::test_carried_pointer_to_unknown_transcript_is_invalid`, with `AssertionError: step 0: expected invalid, got None`. Candidate and oracle produce the same error on both server versions. These baseline runs establish parity for the current unmodified product behavior; they do not pass the extended conformance requirements.

Candidate and oracle reports:

- [Memory candidate](memory-candidate.json), [memory oracle](memory-oracle.json)
- [SQLite candidate](sqlite-candidate.json), [SQLite oracle](sqlite-oracle.json)
- [PostgreSQL 15 candidate](postgres15-candidate.json), [PostgreSQL 15 oracle](postgres15-oracle.json)
- [PostgreSQL 16 candidate](postgres16-candidate.json), [PostgreSQL 16 oracle](postgres16-oracle.json)
