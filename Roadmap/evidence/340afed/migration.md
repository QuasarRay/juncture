# Legacy checkpoint migration and read stability — pair 340afed

## Scope and pinned inputs

This closes the selected memory-checkpointer slice of Roadmap 11.3 on candidate/native pair 340afed07e1b7e40544f5cfdf6a2e02ecd50a39b, against LangGraph 2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26. Both sides use clean, origin-verified CPython 3.12.16 environments; see [environment isolation](environment-isolation.md).

## Exact migration and resume cases

All nine exact IDs pass once on candidate and once on reference. The [comparison](clean/migration-exact-compare.json) records identical node IDs, one collected match per side and no outcome differences. Each receipt links its event stream and log.

| IDs | Coverage |
| --- | --- |
| P1904 | Load the legacy pending-send checkpoint through the memory saver and complete the graph. |
| P1915–P1916 | Convert both v2 checkpoint layouts (2-quadratic and 2-start:*) to version 3 and compare every migrated fixture checkpoint. |
| P1917–P1919 | Read, resume and compare saved state history with the synchronous memory saver for both legacy layouts and current version 3. |
| P1938–P1940 | Repeat saved-state history and resume for both legacy layouts and version 3 with the asynchronous memory saver. |

## Old-record stability probe

The supplemental probe uses the unchanged pinned test_checkpoint_migration.py fixture data and graph builder. For each v2 layout it stores all six checkpoint records, reads state history, resumes from the saved interrupt, then reads each stored checkpoint ID again. It runs with sync and async memory-saver operations on each side.

The [candidate and reference observations](clean/migration-stability-compare.json) agree. **All 24 old records per side remain exactly equal before and after the history read and resume**. The comparison includes each checkpoint's version, channel values, channel versions and pending sends. Raw probe output is in [candidate](clean/checkpoint-stability-candidate.json) and [reference](clean/checkpoint-stability-reference.json). The probe source is [checkpoint-migration-stability-probe.py](checkpoint-migration-stability-probe.py).

## Outcome and remaining scope

**11.3 is complete for the selected legacy and current memory-checkpointer migration slice.** SQLite, SQLite encryption, PostgreSQL and other backend/interpreter combinations remain open, as do the complete LangGraph, API/layout and cross-package acceptance gates.
