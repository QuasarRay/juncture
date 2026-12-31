# LangGraph core unit matrix — pair `340afed`

## Scope and pinned inputs

This compares every inventoried `langgraph` core unit test on candidate/native
pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` and pinned LangGraph
`2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Both suites ran on CPython
3.12.16 with the role-specific clean test environments and service-backed API
environments described in [environment isolation](environment-isolation.md).
The no-API and initially mispaired API attempts are retained as diagnostics
but excluded from the counted result; only the role-matched receipts linked
below count.

## Results

The candidate and reference each collected all **6,028** exact inventory IDs
across **68** test files. Each side reports **6,024 passed, 4 upstream skips,
0 failures**. The four skips are the benchmark marked for manual runs, the
licensed LangSmith deployment integration, the tracing test skipped for CI
timeout, and the type-check-only case. The [matrix comparison](clean/core-unit-api-compare.json)
reports no missing or extra files, IDs or nodes, no outcome differences, and
matching provenance.

The candidate API worker loaded
`langgraph/.native/_langgraph_native.cpython-312-x86_64-linux-gnu.so`; the
reference API worker loaded no native extension. Worker evidence is in the
[candidate receipt](clean/core-unit-api-candidate/core-worker-candidate-py312.json)
and [reference receipt](clean/core-unit-api-reference-pinned/core-worker-reference-py312.json).

## Receipts and limits

- [Candidate matrix receipt](clean/core-unit-api-candidate/MATRIX-langgraph-candidate-py312-unit-3c785d62a7c443b29ebc6f1947451128.json)
- [Reference matrix receipt](clean/core-unit-api-reference-pinned/MATRIX-langgraph-reference-py312-unit-c70c2259b2314f479099b5d960369d63.json)
- [Candidate API module and wheel origin audit](clean/api-origin-candidate.json)
- [Reference API module and wheel origin audit](clean/api-origin-reference.json)
- [Candidate API environment receipt](clean/api-env-candidate.json)
- [Reference API environment receipt](clean/api-env-reference-pinned.json)
- Per-file receipts, event streams and logs are stored in the two matrix directories above.

**This closes the current CPython 3.12 LangGraph core unit lane.** It does not
close the separate integration lane, other package suites, other Python
versions, non-Linux targets, licensed deployment checks, benchmark profiles,
or the incomplete native repository projection.
