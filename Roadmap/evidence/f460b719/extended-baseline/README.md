# Extended profile baseline probes

These are probes of the unchanged product savers on candidate `f460b71977b32d493cbddf42359b6224d20f1764` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`, using CPython 3.12.16. They verify inherited behavior and invoke every exact extended C row. They do **not** count as extended-profile passes: the isolated test-only fixture over paired Rust storage is not implemented, and every comparison records `extended_profile_passed: false`.

## Aggregate baseline probes

The aggregate runner exercised 23 memory, 74 SQLite and 66 PostgreSQL exact rows on both source trees. PostgreSQL was repeated on versions 15.20 and 16.16. All per-ID outcomes match the pinned oracle. Memory and SQLite report complete baseline probes. PostgreSQL reports one unchanged `AssertionError` on C426: the default product does not reject the carried pointer to an unknown transcript (`expected invalid, got None`). The corresponding isolated extended case remains open.

| Profile | Candidate | Oracle | Comparison | Baseline outcomes |
| --- | --- | --- | --- | --- |
| Memory | [report](aggregate-memory/candidate.json) | [report](aggregate-memory/oracle.json) | [comparison](aggregate-memory/comparison.json) | 22 inherited unsupported, C220 passes |
| SQLite | [report](aggregate-sqlite/candidate.json) | [report](aggregate-sqlite/oracle.json) | [comparison](aggregate-sqlite/comparison.json) | 73 inherited unsupported, C221 passes |
| PostgreSQL 15.20 | [report](aggregate-postgres15/candidate.json) | [report](aggregate-postgres15/oracle.json) | [comparison](aggregate-postgres15/comparison.json) | 64 inherited unsupported, C222 passes, C426 assertion fails |
| PostgreSQL 16.16 | [report](aggregate-postgres16/candidate.json) | [report](aggregate-postgres16/oracle.json) | [comparison](aggregate-postgres16/comparison.json) | 64 inherited unsupported, C222 passes, C426 assertion fails |

Each extended `--all` run exits nonzero by design. A successful comparator means only that the product baseline outcomes match; it does not mean the requested extended behavior passes.

| ID | Case | Candidate and oracle outcome | Comparison |
| --- | --- | --- | --- |
| C178 | `delete_for_runs::test_delete_for_runs_single` · memory | `NotImplementedError` | [comparison](C178-comparison.json) |
| C199 | `copy_thread::test_copy_thread_basic` · memory | `NotImplementedError` | [comparison](C199-comparison.json) |
| C223 | `prune::test_prune_keep_latest_single_thread` · memory | `NotImplementedError` | [comparison](C223-comparison.json) |
| C278 | `transcript::test_message_ids_round_trip` · SQLite | Matching transcript-storage `TypeError` | [comparison](C278-comparison.json) |

Each comparison validates the source revisions, module ownership, backend metadata, exact inventory ID and case, and the full exception outcome. The candidate and oracle JSON files are retained beside each comparison.

| ID | Candidate report | Oracle report |
| --- | --- | --- |
| C178 | [candidate](C178-candidate.json) | [oracle](C178-oracle.json) |
| C199 | [candidate](C199-candidate.json) | [oracle](C199-oracle.json) |
| C223 | [candidate](C223-candidate.json) | [oracle](C223-oracle.json) |
| C278 | [candidate](C278-candidate.json) | [oracle](C278-oracle.json) |
