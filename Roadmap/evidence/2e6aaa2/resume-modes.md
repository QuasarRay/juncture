# Resume modes, later interrupts, and migration — pair `2e6aaa2`

## Scope and pinned owners

This covers the selected behavior in Roadmap 11.7 on pair
`2e6aaa2ac915d4b693e4067b8fdee543cfb68447`, candidate source
`ec246c432327bdbc99abd2993001bd4784268c0d`, and native source
`938190b2e7ce6a2896c68bcdc08b0051fabf3b02`. The upstream test files were
staged from the pinned LangGraph commit without edits.

The paired core wheel is built for CPython 3.12.16 and imported from an
isolated test environment. The original source fixture used by the extra
explicit-null probe has the same SHA-256 on candidate and reference:
`525b83d963b2449e1e18c8b8d61124d1f1cd17fab178d704b4997fd1b1784b01`.

## Expected and observed behavior

| Behavior | Exact check | Candidate | Reference |
| --- | --- | --- | --- |
| Map resume for two sequential questions | P4334, `test_interrupt_multiple[memory-map]` | Pass | Pass |
| Scalar resume for two sequential questions | P4335, `test_interrupt_multiple[memory-null]` | Pass | Pass |
| Second question gets a distinct ID and its own answer after node re-entry | P6771, `test_a_second_interrupt_in_one_node_gets_its_own_id[memory]` | Pass | Pass |
| Legacy namespace and persisted interrupt ID migration | P3445–P3447, three unchanged migration tests | 3/3 pass | 3/3 pass |
| Explicit `None` answer followed by a second question | Extra probe using upstream `_ask_twice` and `_config` helpers | `None` is retained; second ID differs; result is `None,two`; native extension loaded | Same result; no native extension loaded |

The exact run receipts, event records, and logs are in
[resume-modes-exact-tests.json](resume-modes-exact-tests.json) and the
`P4334-*`, `P4335-*`, `P6771-*`, and `P3445-*` through `P3447-*` files in this
directory. The explicit-null comparison is in
[resume-modes-probe-compare.json](resume-modes-probe-compare.json), with the
[probe source](resume-modes-probe.py), [candidate observation](resume-modes-candidate-probe.json),
and [reference observation](resume-modes-reference-probe.json).

## Commands

The exact tests ran through `parity.run.run_case` against each side’s isolated
CPython 3.12.16 environment for IDs P4334, P4335, P6771, P3445, P3446, and
P3447. Each preserved receipt records the full `parity/run.py` command,
environment, node ID, source pins, and terminal status. The extra probe ran as:

```bash
/home/astral/AI/.venv-juncture-strict-resume-cp312/bin/python Roadmap/evidence/2e6aaa2/resume-modes-probe.py --fixture /home/astral/AI/.worktrees/juncture-task-status-candidate/libs/langgraph/tests/test_strict_resume.py --expect-native
/home/astral/AI/.venv-juncture-strict-resume-reference-cp312/bin/python Roadmap/evidence/2e6aaa2/resume-modes-probe.py --fixture /home/astral/AI/.worktrees/juncture-task-status-candidate/libs/langgraph/tests/test_strict_resume.py
```

## Outcome and next blocker

**11.7 is complete for the selected memory and migration cases.** The scalar,
mapped, and explicit-null values stay distinct across node re-entry; migration
behavior matches the pinned reference. Other backend and durability variants
remain open. Roadmap 11.8 is next: response-schema validation failure while a
parallel valid answer is in flight.
