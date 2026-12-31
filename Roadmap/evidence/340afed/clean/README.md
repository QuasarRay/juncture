# Clean CPython 3.11–3.14 core and package evidence — pair `340afed`

Every run here uses the role-specific clean environment audited in [environment-isolation.md](../environment-isolation.md). The root-level first-run receipts are preserved for review but are not counted. Exact-run files are named `<ID>-<side>-py312-clean` and include the runner receipt, JSON Lines events and raw pytest log.

## Roadmap 11.1, 11.2 and 11.8 exact selectors

The [exact comparison](selected-exact-compare.json) covers P4719, P4720, P4721, P3951, P3994, P5009, P5033, P5456, P3743, P3748 and P3646. All 11 IDs pass once on candidate and reference with matching node IDs and zero outcome differences.

## Roadmap 11.3 migration selectors

The [migration comparison](migration-exact-compare.json) covers P1904, P1915, P1916, P1917, P1918, P1919, P1938, P1939 and P1940. All nine pass once on both sides. The [stability comparison](migration-stability-compare.json) records 24 old checkpoint records per side across `2-start:*` and `2-quadratic`, sync and async memory savers. Their checkpoint contents remain equal after state-history reads and resume.

## Roadmap 11.9 runtime file

The unchanged unit file has 49 expected and observed items, 49 passes and zero skips on each side. See the [full-file comparison](runtime-file-compare.json) and both raw file-run receipts, event streams and logs.

## Roadmap 11.4 runtime context and request drain

Six sync and async memory/SQLite request-drain selectors pass on both sides. The [comparison](11.4-request-drain-compare.json) links all receipts, events and logs. Runtime context, external drain and run-control checks P6359–P6374 are included in the 49/49 `test_runtime.py` run above. The full core unit lane also passes all PostgreSQL request-drain variants; other package, integration, interpreter and platform lanes remain open.

## Full LangGraph core unit lane

The current pair passes the complete service-backed LangGraph core unit lane on CPython 3.12.16: 6,024 passed and four upstream skips on each side, across 6,028 exact IDs. The [candidate/reference comparison](core-unit-api-compare.json) reports no file, ID, node, outcome or provenance differences. The [full evidence](../core-unit.md) links both matrix receipts, role-specific API environment audits and candidate native-load evidence. Integration tests and other package/interpreter/platform lanes remain open.

The same complete core lane passes on CPython 3.11.18 with 6,024 passed and four upstream skips per side across 6,028 IDs. The [comparison](core-unit-api-compare-py311.json) has no differences; all 58 core snapshots pass, the candidate API maps the native library and the reference API does not. See [CPython 3.11 evidence](../core-unit-py311.md).

The complete core lane also passes on CPython 3.13.18 and 3.14.10: 6,024 passed and four upstream skips per side across 6,028 IDs on each interpreter. Both exact comparisons report matching files, IDs, outcomes and provenance. The CPython 3.14 tests use CPython 3.14 environments; the local graph API fixtures use the same-side CPython 3.13 environments because the locked 3.14 test environment lacks `click`. See [CPython 3.13 and 3.14 evidence](../core-unit-py313-py314.md).

## CPython 3.11 package matrix

On the same exact pair, the complete listed CPython 3.11 package matrix reconciles **9,417 test executions per side** (9,413 passes and four matching upstream skips), counting PostgreSQL 15 and 16 separately. It covers checkpoint, conformance, SQLite, both PostgreSQL versions, CLI unit and template URL, prebuilt, SDK unit and SDK local API integration. All exact comparisons have zero differences. See the [package matrix evidence](../package-matrices-py311.md) for all receipts, environment notes and remaining gates.

## CPython 3.13 and 3.14 downstream package matrix

All eight downstream unit profiles pass with exact candidate/reference comparisons on both interpreters. The per-side totals are 3,329 unit executions on CPython 3.13 and 3,327 on CPython 3.14. Adding each full 6,028-ID core run, the 55-case SDK local API integration lane, and five CLI template URL cases yields 9,417 and 9,415 test executions per side, respectively. See [the 3.13/3.14 package and integration evidence](../package-matrices-py313-py314.md).

The SDK local API integration lane separately passes 55/55 cases across 19 files on CPython 3.13 and 3.14, with zero differences in IDs, nodes, outcomes or provenance. The [3.13 comparison](sdk-integration-compare-py313.json) and [3.14 comparison](sdk-integration-compare-py314.json) link the candidate and reference matrices. The five CLI template URL cases also pass per side on both interpreters; see the [3.13 comparison](cli-template-compare-py313.json) and [3.14 comparison](cli-template-compare-py314.json).

## Checkpoint package unit lane

Both sides pass all 303 `langgraph-checkpoint` unit IDs across five files on CPython 3.12.16, with zero skips or differences. The [comparison](checkpoint-unit-compare.json), [candidate environment/origin audit](checkpoint-origin-candidate.json), [reference environment/origin audit](checkpoint-origin-reference.json), and [full evidence](../checkpoint-core.md) link the matrices and per-file receipts.

## Checkpoint conformance and adapter lanes

Both sides also pass the full checkpoint-conformance lane (1/1), SQLite lane (197/197), and PostgreSQL lane (436/436) with zero skips or comparison differences. PostgreSQL uses a disposable PostgreSQL 16 service. The [three comparisons](checkpoint-conformance-unit-compare.json), [environment and origin audits](../checkpoint-adapters.md#receipts), and [full evidence](../checkpoint-adapters.md) link every matrix and per-file receipt.

## CLI unit and template URL lanes

Both sides pass all 784 CLI unit IDs across 17 files on CPython 3.11–3.14 and all five template URL integration cases on CPython 3.11–3.14, with no differences. See the [unit comparison](cli-unit-compare.json), [template comparisons for 3.11](cli-template-compare-py311.json), [3.12](cli-template-compare-py312.json), [3.13](cli-template-compare-py313.json) and [3.14](cli-template-compare-py314.json), and [full CLI evidence](../cli-unit.md). A version-only Compose shim is used by one upstream capability check; no deployment is run.

## Prebuilt unit lane

Both sides pass all 461 prebuilt unit IDs across ten files with zero skips or differences, using disposable PostgreSQL 16 and Redis 7 services. See the [comparison](prebuilt-unit-compare.json) and [full evidence](../prebuilt-unit.md).

## SDK unit and local API integration lanes

Both sides pass all 711 SDK unit IDs and all 55 local API integration IDs with zero skips or differences. Candidate and reference API process snapshots verify the expected native-library boundary. See [the unit and integration comparisons](sdk-unit-compare.json), [integration comparison](sdk-integration-compare.json), and [full SDK evidence](../sdk-unit-integration.md).

## Product checkpoint conformance

The product callback validator reports 120 memory, 69 SQLite and 77 PostgreSQL callbacks on PostgreSQL 15 and 16 for CPython 3.11–3.14. All 343 candidate callbacks pass per interpreter; candidate and oracle reports reconcile with identical capability detection, event order and module origins. See the [CPython 3.12 reports](conformance-callbacks/README.md), [CPython 3.11 reports](conformance-callbacks-py311/README.md), and [full evidence](../conformance-product.md). The independent Rust-backed extended fixture remains open.

## Supplemental state and boundary probes

- [Durability ordering and failure](durability-counting-compare.json), with candidate/reference observations in the adjacent probe files.
- [Response validation](response-validation-compare.json), including native dispatch counts and the three exact selector receipts.
- [Drain and breakpoint state](drain-breakpoint-compare.json), six combinations of `sync`, `async` and `exit` with before/after breakpoints.
- [Package wheel hashes](package-wheels.json), clean environment receipts and origin/RECORD reports.
