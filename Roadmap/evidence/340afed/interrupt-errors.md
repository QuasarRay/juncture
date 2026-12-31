# Checkpoint failures, cancellation and pending writes — pair `340afed`

## Scope and pins

This closes the selected memory-checkpointer slice of Roadmap 11.2 on candidate/native pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b`, against LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Both clean, origin-verified test environments use CPython 3.12.16 and the same frozen lock; see [environment isolation](environment-isolation.md).

## Exact upstream cases

The four exact node IDs below each collect exactly once and pass on candidate and reference. The comparison record verifies matching node IDs, terminal status, zero exit code and pinned provenance. It links every receipt, event stream and raw test log.

| ID | Upstream assertion exercised | Candidate | Reference |
| --- | --- | --- | --- |
| P3994 | Synchronous saver `get_tuple`, checkpoint `put`, version selection and `put_writes` errors reach `graph.invoke`. | [receipt](clean/P3994-candidate-py312-clean.json) | [receipt](clean/P3994-reference-py312-clean.json) |
| P5009 | Async serializer, `aget_tuple`, `aput`, version selection and `aput_writes` failures reach `ainvoke`, `astream` and `astream_events`. | [receipt](clean/P5009-candidate-py312-clean.json) | [receipt](clean/P5009-reference-py312-clean.json) |
| P5033 | A saver that returns null pending writes preserves repeated sync and async invocation results. | [receipt](clean/P5033-candidate-py312-clean.json) | [receipt](clean/P5033-reference-py312-clean.json) |
| P5456 | With the memory async saver, a sibling node completes when another node interrupts; resume does not rerun the completed node or cancel its inner task. | [receipt](clean/P5456-candidate-py312-clean.json) | [receipt](clean/P5456-reference-py312-clean.json) |

The comparison is [clean exact comparison](clean/selected-exact-compare.json). Each receipt has an adjacent `.jsonl` event stream and `.log` file. P3951, linked in [durability evidence](durability.md), separately injects a background async save failure and asserts that the third step does not start after the failure becomes visible. The unchanged `test_runtime.py` file also passed in full on both sides; its cancellation and timeout selectors are recorded in [drain-breakpoint evidence](drain-breakpoint.md).

## Outcome and remaining scope

The selected P3951/P3994/P5009/P5033/P5456 cases pass on candidate and reference with no outcome mismatch. This closes only the selected 11.2 failure, cancellation and pending-write slice. Other checkpointer backends, service cases, durability modes and cancellation paths remain open, as do the full LangGraph and cross-package acceptance matrices.
