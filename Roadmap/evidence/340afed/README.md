# Pair `340afed` evidence

Python results are counted only from the [clean, origin-verified reruns](environment-isolation.md) indexed in [clean evidence](clean/README.md).

Roadmap 11.8 adds native response-schema validation. The focused result and
remaining scope are in [response-validation.md](response-validation.md).
Selected Roadmap 11.4 request-drain and runtime-context checks pass on both
sides, including PostgreSQL variants in the full unit lane. See
[runtime-context-drain.md](runtime-context-drain.md).
The service-backed LangGraph core unit lane passes on CPython 3.12.16 with
6,024 passes and four upstream skips per side; see [core unit evidence](core-unit.md).
It also passes on CPython 3.11.18 with the same counts and all 58 snapshots;
see [CPython 3.11 evidence](core-unit-py311.md).
The CPython 3.13.18 and 3.14.10 core matrices also pass all 6,028 IDs per side,
with 6,024 passes and four matching upstream skips. Both comparisons have zero
differences; see [CPython 3.13 and 3.14 evidence](core-unit-py313-py314.md).
The broader CPython 3.11 matrix reconciles 9,417 executions per side across
core, checkpoint, adapter, prebuilt, CLI unit and template URL, and SDK lanes, counting PostgreSQL
15 and 16 separately; see [package matrix evidence](package-matrices-py311.md).
The checkpoint package unit lane passes all 303 IDs per side with no skips;
see [checkpoint unit evidence](checkpoint-core.md).
The checkpoint conformance, SQLite, and PostgreSQL unit lanes also match at
1/1, 197/197, and 436/436 per side; see [adapter evidence](checkpoint-adapters.md).
The CLI unit lane passes all 784 IDs per side; see [CLI evidence](cli-unit.md).
The service-backed prebuilt unit lane passes all 461 IDs per side; see
[prebuilt evidence](prebuilt-unit.md).
The SDK unit and local API integration lanes pass all 766 IDs per side; see
[SDK evidence](sdk-unit-integration.md).
The CPython 3.11–3.14 product checkpoint conformance matrices match on memory,
SQLite, PostgreSQL 15 and PostgreSQL 16: all 343 callbacks pass per interpreter
and side. See [product conformance evidence](conformance-product.md). The separate
Rust-backed extended fixture remains open.
The CPython 3.12.16 SDK integration programs pass 20 assignments per side with
the pinned helper. S013 and S014 pass with an independent offline responder
fixture on CPython 3.11–3.14 while their `test_reconnect.py` bodies remain
unchanged; see [program evidence](sdk-programs/README.md). The adapted local
RemoteGraph cloud contract also passes on all four interpreters with zero
external requests; see the [interpreter matrix](offline-remote-contract-interpreter-matrix.json).
The same exact pair also passes the full `test_runtime.py` file and the
Roadmap 11.9 drain and breakpoint state probe; see
[drain-breakpoint.md](drain-breakpoint.md).
The full downstream package unit and SDK local API integration matrices also
pass on CPython 3.13 and 3.14; see
[their package evidence](package-matrices-py313-py314.md).
The manual M04 delta benchmark also completes all 20 memory and PostgreSQL rows per side under the offline socket guard, with no blocked outbound attempts; see the [paired comparison](offline-delta-benchmark-compare-py312.json).
The current-pair C426 product baseline matches candidate and reference but both report `expected invalid, got None`; the independent Rust-backed extended fixture remains open. See [C426 baseline evidence](extended-baseline-c426.md).
The two pinned JavaScript example Jest checks pass under a TypeScript 6
compatibility alias; the frozen upstream lock fails before running either test
because it pairs TypeScript 7 with unsupported ts-jest 29. See
[Jest evidence](javascript-jest.md).
The pair also passes the selected Roadmap 11.1 durability checks and selected 11.3 memory migration cases; see
[durability.md](durability.md) and [checkpoint migration](migration.md). The selected Roadmap 11.2 checkpoint-failure,
cancellation and pending-write checks pass on both sides; see
[interrupt-errors.md](interrupt-errors.md).

- [Clean environment and import-origin audit](environment-isolation.md)
- [Clean receipts, events and comparison reports](clean/README.md)
- [CPython 3.13 and 3.14 package and integration matrices](package-matrices-py313-py314.md)
- [JavaScript Jest lane and frozen-lock issue](javascript-jest.md)
- [Checkpoint migration and old-record stability](migration.md)
- [Pair build receipt](pair-build-cp312.json) and
  [wheel receipt](langgraph-wheel-cp312.json)
- [Clean exact-test and probe comparisons](clean/README.md)
- [Rust verification](rust-verification.txt)
- [Candidate, native and reference pin verification](pins-verified.txt)
- [Drain and breakpoint file/state evidence](drain-breakpoint.md)
- [Durability ordering and failure evidence](durability.md)
- [Checkpoint errors, cancellation and pending writes](interrupt-errors.md)
- [Static API/layout comparison](static-identity.txt) and
  [native projection audit](paired-identity.txt)
