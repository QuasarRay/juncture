# Runtime context and request drain — pair `340afed`

## Scope and pinned owners

This records the selected Roadmap 11.4 runtime and request-drain checks on
candidate/native pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` against
pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Candidate and
reference use the clean, origin-verified CPython 3.12.16 environments
documented in [environment isolation](environment-isolation.md).

## Exact checks

The focused comparison covers six request-drain inventory IDs. P4763 and
P4764 exercise sync in-flight scheduling with memory and migrated-send memory
checkpointers. P4768 and P4769 exercise SQLite and encrypted SQLite. P5549
and P5553 cover async memory and SQLite checkpointers. All six pass on
candidate and reference with matching exact node IDs and zero outcome
mismatches. The [comparison](clean/11.4-request-drain-compare.json) links each
receipt, event stream and raw test log.

The unchanged `test_runtime.py` file also passes 49/49 on each side. Its
Roadmap 11.4 runtime cases P6359–P6374 cover execution-info defaults,
subgraph inheritance, sync and async runtime population, externally requested
drain, runtime coercion and merging, run-control drain behavior and runtime
propagation into subgraphs. The complete file comparison is in
[drain and breakpoint evidence](drain-breakpoint.md).

## Outcome and remaining work

**11.4 is complete for the current CPython 3.12 LangGraph core unit lane.**
The focused receipts above are supplemented by the full matrix, which covers
the PostgreSQL variants P4765–P4767 and P5550–P5552 as well as the other
request-drain inventory cases. Other package, integration, interpreter and
platform lanes remain open; see [full core unit evidence](core-unit.md).
