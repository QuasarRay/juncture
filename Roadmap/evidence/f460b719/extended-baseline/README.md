# Extended profile baseline probes

These are exact-ID probes of the unchanged product savers on candidate `f460b71977b32d493cbddf42359b6224d20f1764` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`, using CPython 3.12.16. They verify the product's inherited behavior. They do **not** count as extended-profile passes: the isolated test-only fixture over paired Rust storage is not implemented, and every comparison records `extended_profile_passed: false`.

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
