# Draining subgraph breakpoints — pair `340afed`

## Scope and pinned owners

This evidence closes the selected Roadmap 11.9 breakpoint and drain slice on
the exact candidate/native pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b`
against pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

The pair links candidate source `7a62e2483574c51133cebdad4c5762c3e5e735ca`
with native source `559c0cefffb58fff6bdabcf52ff7747bfccd9444`. Candidate and
reference use clean, origin-verified CPython 3.12.16 environments; see the
[environment audit](environment-isolation.md). The exact upstream test module
is `libs/langgraph/tests/test_runtime.py`.

## Exact upstream suite

The complete `test_runtime.py` unit file collects **49 nodes**. All 49 pass on
candidate and reference with no skips, missing nodes, duplicate nodes or
outcome differences. This includes all **24 track 11 drain and breakpoint IDs**
in the module, including `test_drain_before_subgraph_interrupt_before_stops_at_breakpoint`,
`test_breakpoint_beside_drain_stops_at_breakpoint`,
`test_drain_from_subgraph_can_resume_parent`, and all six parameterized
`test_subgraph_drain_never_reruns_a_step` cases.

The exact file receipts, event records and logs are [candidate](clean/FILE-runtime-candidate-py312-clean.json),
[reference](clean/FILE-runtime-reference-py312-clean.json),
and the [clean side comparison](clean/drain-breakpoint-compare.json).

## Breakpoint and checkpoint observations

The supplemental probe imports the unchanged pinned
`test_runtime.py::_drain_before_breakpoint_builder` helper and runs it against
the candidate or reference package already installed in the selected isolated
environment. It covers both `interrupt_before=["second"]` and
`interrupt_after=["first"]`, each with `sync`, `async` and `exit` durability.
It captures the parent and nested task snapshots before resume and the parent
snapshot after resume.

For all six combinations, candidate and reference agree on the following:

| Observation | Before resume | After resume |
| --- | --- | --- |
| Parent values | `{}` | `{"first": "done", "second": "done"}` |
| Parent `next` | `("child",)` | empty |
| Nested child `next` | `("second",)` | no pending tasks |
| Interrupt lists | empty at parent and task levels | empty |
| Checkpoint metadata | parent `source=loop`, `step=0`; child state has `first=done`, `source=loop`, `step=1` | parent `source=loop`, `step=1` |
| Resume result | not complete | both fields returned |

The recorded second_runs list is [second] after resume, proving the
breakpointed child node runs once. Each side generates independent UUIDs for
task and checkpoint IDs. The clean comparison masks those generated UUID tokens
and compares values, interrupt lists, next nodes, task structure and all
remaining metadata. The complete [clean comparison](clean/drain-breakpoint-compare.json)
indexes each raw probe, including the candidate before/sync
[observation](clean/drain-candidate-before-sync.json) and reference
[observation](clean/drain-reference-before-sync.json).

## Outcome and next blocker

**11.9 is complete for the selected draining-subgraph breakpoint slice.** The
three durability modes match on candidate and reference before and after both
breakpoint placements, and the original runtime unit file passes in full.
Other drain, checkpoint and interruption families remain assigned to their
Roadmap steps. The broader LangGraph unit, service, E2E, integration,
conformance, platform and benchmark matrices remain open.
