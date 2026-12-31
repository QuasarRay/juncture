# Durability ordering — pair `340afed`

## Scope and pinned owners

This evidence closes the selected Roadmap 11.1 durability-ordering slice on
candidate/native pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` against pinned
LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

The upstream API owner is `Pregel._defaults` in
`libs/langgraph/langgraph/pregel/main.py`; the persisted transition owner is
`pregel/_loop.py`. Candidate and reference use fresh CPython 3.12.16
environments. Package origins and wheel RECORDs are verified in the [environment audit](environment-isolation.md).

## Exact upstream checks

P4719, P4720 and P4721 each pass on candidate and reference. These are the
memory-checkpointer variants of `test_pending_writes_resume` for `async`,
`exit` and `sync` durability. Their unchanged assertions cover pending writes,
state and `next`, task snapshots, retry behavior, checkpoint history, final
checkpoint metadata and the checkpoint counts expected for each mode.

P3951 also passes on both sides. It injects an asynchronous checkpoint-save
failure and verifies that the third step does not start after the save failure
is visible. The exact receipts are linked below and the full comparison is in
[clean durability comparison](clean/durability-counting-compare.json).

## Counting-saver observation

The focused probe wraps `InMemorySaver.put` with a 20 ms delay and records each
put start and completion beside the graph's two node starts. It runs both a
linear graph and an interrupted graph, where the second node is paused before
execution and then resumed. Candidate and reference event sequences and
checkpoint observations match in the omitted default, `sync`, `async` and
`exit` modes.

| Mode | Linear run | Interrupted run |
| --- | --- | --- |
| Default (`durability=None`) | Events match explicit `async`; the next node can start while a prior background put is still running. Four checkpoints are present at completion. | State value is `1`, `next=("second",)`, and all writes finish before the interrupted invoke returns. Three checkpoints are present. Resume returns value `2`. |
| `sync` | Each checkpoint put completes before the next node starts. Four checkpoints are present at completion. | The `second` node remains pending; all writes finish before return. Three checkpoints are present. Resume returns value `2`. |
| `async` | Matches omitted default; node scheduling proceeds while a put is in flight, then pending writes finish before invoke returns. Four checkpoints are present at completion. | The `second` node remains pending; the interrupted checkpoint is complete before return. Three checkpoints are present. Resume returns value `2`. |
| `exit` | No intermediate puts occur between the two nodes; one final checkpoint is saved before invoke returns. | The interrupted checkpoint is saved before return. One checkpoint is present; resume returns value `2` and saves the completed state. |

The public `invoke` signature keeps `durability: Durability | None = None` on
both sides. The omitted argument follows the observed `async` ordering. The
probe stores raw events and metadata in the [candidate observation](clean/durability-probe-candidate.json)
and [reference observation](clean/durability-probe-reference.json); its
source is [durability-counting-probe.py](durability-counting-probe.py).

## Exact receipts

| ID | Candidate | Reference |
| --- | --- | --- |
| P4719 · async | [receipt](clean/P4719-candidate-py312-clean.json) | [receipt](clean/P4719-reference-py312-clean.json) |
| P4720 · exit | [receipt](clean/P4720-candidate-py312-clean.json) | [receipt](clean/P4720-reference-py312-clean.json) |
| P4721 · sync | [receipt](clean/P4721-candidate-py312-clean.json) | [receipt](clean/P4721-reference-py312-clean.json) |
| P3951 · async save failure | [receipt](clean/P3951-candidate-py312-clean.json) | [receipt](clean/P3951-reference-py312-clean.json) |

## Outcome and next blocker

**11.1 is complete for the selected memory-checkpointer and save-failure
slice.** Other saver backends, async-checkpointer variants, interrupted
checkpoint failures and the wider LangGraph matrix remain open. The next open
interrupt assignment is 11.4 after the selected 11.3 migration slice.
