# CPython 3.13 and 3.14 package matrices — pair `340afed`

These runs use the pinned pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` and LangGraph reference `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Candidate and reference were installed into separate frozen environments and compared by exact pytest inventory, node ID, terminal outcome and module provenance.

## Results

| Interpreter | Core IDs per side | Downstream package unit IDs per side | SDK local API integration IDs per side | CLI template URL IDs per side | Total executions per side | Exact comparisons |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| CPython 3.13.18 | 6,028 (6,024 passed, 4 upstream skips) | 3,329 | 55 | 5 | 9,417 | All pass |
| CPython 3.14.10 | 6,028 (6,024 passed, 4 upstream skips) | 3,327 | 55 | 5 | 9,415 | All pass |

The downstream unit set runs checkpoint (303), checkpoint conformance (1), SQLite (197), PostgreSQL 15 and 16 (436 each), CLI (784), prebuilt (461 on 3.13 and 459 on 3.14), and SDK unit (711). PostgreSQL 15 and 16 are separate service profiles. Candidate and reference produce the same outcomes and skips in every comparison.

The SDK local API integration clients ran under the listed Python version. Each role's API fixture ran from the pinned CPython 3.12 API environment. The 55 integration IDs across 19 files match exactly on both sides for both interpreter versions. The five CLI template URL checks also pass on both sides; their exact comparisons report matching test IDs and outcomes.

| Interpreter | Product callbacks per side | Backends |
| --- | ---: | --- |
| CPython 3.13.18 | 343 | memory 120, SQLite 69, PostgreSQL 15 77, PostgreSQL 16 77 |
| CPython 3.14.10 | 343 | memory 120, SQLite 69, PostgreSQL 15 77, PostgreSQL 16 77 |

All product callbacks pass. Candidate and reference capability results, callback events and normalized source paths match in all eight comparisons. The callbacks are reported separately from pytest execution totals.

## Receipts

- [CPython 3.13 downstream unit comparison set](clean/downstream-unit-comparisons-cp313.json) and [suite receipts](clean/downstream-unit-suite-set-cp313-candidate.json), [reference suite receipt](clean/downstream-unit-suite-set-cp313-reference.json)
- [CPython 3.14 downstream unit comparison set](clean/downstream-unit-comparisons-cp314.json) and candidate/reference [suite receipts](clean/downstream-unit-suite-set-cp314-candidate.json), [reference](clean/downstream-unit-suite-set-cp314-reference.json)
- [CPython 3.13 SDK integration comparison](clean/sdk-integration-compare-py313.json), candidate and reference matrices in `clean/sdk-integration-py313-{candidate,reference}-api312/artifacts/`
- [CPython 3.14 SDK integration comparison](clean/sdk-integration-compare-py314.json), candidate and reference matrices in `clean/sdk-integration-py314-{candidate,reference}-api312/artifacts/`
- [CPython 3.13 CLI template URL comparison](clean/cli-template-compare-py313.json) and [CPython 3.14 comparison](clean/cli-template-compare-py314.json)
- [CPython 3.13 product conformance comparison set](clean/conformance-comparisons-cp313.json) and [CPython 3.14 product conformance comparison set](clean/conformance-comparisons-cp314.json)

This closes the listed downstream unit, local SDK API integration, CLI template URL and product callback conformance lanes on CPython 3.13 and 3.14. It does not close supplemental SDK program assignments, JavaScript/N-API, the independent Rust-backed extended fixture, CLI service-start and deployment workflows, licensed deployment, other operating systems, or the native repository projection.
