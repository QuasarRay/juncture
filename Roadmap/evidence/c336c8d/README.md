# Native task-status slice

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

This slice moves `read_task_statuses` to the native extension when the extension
is already loaded and keeps the Python implementation as the fallback. The
native implementation preserves write order, skips the null task ID, extends
sequence-valued interrupts, retains the first error, and treats `NO_WRITES` as
output. It constructs the existing Python `TaskStatus` type.

## Exact pair and results

- Pair: `c336c8dbd3008e124ef0ccc0fe93d92fce177b7e`.
- Candidate source: `1c9b9b4`.
- Native source: `7f2770e5d7fd2c65d75ef390d4b9d82444e27a83`.
- The source pin now names this exact candidate/native pair, and both reference
  and candidate test trees stage successfully from their pinned commits.
- Static Python API and layout comparison: 0 differences.
- Native projection audit: 150 static differences remain across the whole
  repository: 149 required paths missing, no extra native paths, and one
  workspace-membership mismatch (**50 of 199 required paths present**). This
  change adds the `_task_status.rs` owner; the other missing paths remain open.
- Rust formatting and Clippy pass. The locked Rust crate suite passes 53 tests
  when run serially; see [native checks](native-checks.txt).
- The paired CPython 3.12 wheel builds and installs. Its build receipt is
  [pair-wheel-cp312.json](pair-wheel-cp312.json).
- The unchanged upstream `test_interrupt_state.py` passes **196 tests** on
  candidate and reference with PostgreSQL 16 and Redis 7, on CPython 3.11,
  3.12, 3.13 and 3.14. Each of the four JUnit comparisons has no missing IDs,
  extra IDs, or outcome mismatches; the matrix covers 784 test executions per
  side. This includes `test_read_task_statuses`. See the
  [matrix receipt](task-status-matrix-cp311-cp314.json), its per-version
  [reports and comparisons](task-status-service-compare-cp311.json), and the
  reproducible [service runner](run_task_status_service_pair.py).
- The complete no-service core suite was rerun on CPython 3.11, 3.12, 3.13 and
  3.14 in isolated environments synced from the pinned `uv.lock`, with the
  exact LangGraph wheel and locked sibling distributions installed. The
  candidate environment uses the candidate's own checkpoint wheel. On each
  interpreter, candidate and Python reference pass **3,524 tests**, skip **43
  module-level cases** under `NO_DOCKER=true`, and pass all **58 snapshots**.
  Each JUnit comparison covers 3,567 terminal records and reports no missing
  IDs, extra IDs, or outcome mismatches. The four-version [matrix receipt](core-nodocker-matrix-cp311-cp314.json)
  links the per-version reports and comparisons. See the [CPython 3.12
  comparison](core-nodocker-compare-candidate-checkpoint-cp312.json), [locked
  wheel and environment inputs](locked-core-inputs-cp312.json), and
  [environment receipts](candidate-env-exact-locked-cp312.json) / [reference
  receipt](reference-env-locked-cp312.json). The earlier run with 11 failures
  used an incomplete, unlocked environment and is superseded by this run. The
  new [CPython 3.11](core-nodocker-compare-own-checkpoint-cp311.json),
  [CPython 3.13](core-nodocker-compare-own-checkpoint-cp313.json), and
  [CPython 3.14](core-nodocker-compare-own-checkpoint-cp314.json) comparisons
  are also clean.
- A candidate `langgraph-checkpoint` wheel was also built from the pinned
  candidate source and installed in the candidate core environment. Its wheel
  digest and source revision are in
  [locked-core-inputs-cp312.json](locked-core-inputs-cp312.json). With this
  candidate wheel, the no-service candidate and reference each pass **3,524
  tests**, skip **43**, and pass all **58 snapshots**. The 3,567-record
  [comparison](core-nodocker-compare-candidate-checkpoint-cp312.json) has no
  missing IDs, extra IDs, or outcome mismatches.
- The service suite was also reconciled with the candidate checkpoint wheel
  installed. The fresh reference full run passes **6,024 tests and skips 4**;
  its report matches the prior full reference report. The candidate prefix
  passes **5,253 tests and skips 2** before an interrupted worker-start wait.
  The nine-file service tail passes **869 tests and skips 2** on both sides.
  After deduplicating the 98 identical prefix/tail IDs, the candidate report
  contains all **6,028 unique records**: **6,024 passed and 4 skipped**, with
  no missing IDs, extra IDs, or outcome mismatches against the full reference.
  See the [merged candidate report](core-service-candidate-merged-own-checkpoint-cp312.xml),
  [standard full JUnit comparison](core-service-own-checkpoint-junit-compare-cp312.json),
  [partition reconciliation](core-service-own-checkpoint-merged-compare-cp312.json),
  [tail comparison](core-service-tail-own-checkpoint-compare-cp312.json), and
  [merge script](merge_partitioned_core_reports.py). The same complete
  service-enabled core suite also passes on CPython 3.11, 3.13 and 3.14. Across
  all four versions, candidate and reference each cover 6,028 IDs with no
  missing IDs, extra IDs, or outcome mismatches. Python 3.11–3.13 each pass
  **6,024 tests and skip 4**; Python 3.14 each pass **6,022 and skip 6**. The
  [four-version matrix receipt](core-service-matrix-cp311-cp314.json) links
  each report and comparison. For Python 3.14, pytest ran under Python 3.14
  while the local API server used the matching side's Python 3.13 environment;
  the locked LangGraph CLI dependency is unavailable on Python 3.14. The
  runner's `--candidate-api-python` / `--reference-api-python` options record
  this split. Both PostgreSQL package suites and the remaining Python package
  unit matrices now have exact-pair four-interpreter receipts below. The
  task-status module itself passes its service suite on all four supported
  interpreter versions.
- The service-enabled core suite was run with fresh PostgreSQL 16 and Redis
  containers and a local LangGraph API dev server for each side. Both candidate
  and reference pass **6,024 tests**, skip **4 upstream cases**, and pass all
  **58 snapshots**. The JUnit comparison covers 6,028 records with no missing
  IDs, extra IDs, or outcome mismatches. See the [candidate
  report](core-service-candidate-locked-cp312.xml), [reference
  report](core-service-reference-locked-cp312.xml), and [comparison
  receipt](core-service-compare-locked-cp312.json). The reproducible service
  runner is [run_core_service_pair.py](run_core_service_pair.py); the service
  containers and API server were stopped after both runs.
- The parity harness tests pass **159 tests** with the candidate root set to
  the pinned pair. The Roadmap guide check and its **9 identity contract tests**
  also pass.
- The checkpoint-SQLite package suite passes **187 tests with 2 upstream skips**
  on candidate and reference. The 189-record comparison has no ID or outcome
  differences. Its TTL refresh case retried twice before passing on both sides;
  see the [candidate report](sqlite-candidate-cp312.xml), [reference
  report](sqlite-reference-cp312.xml), and [comparison](sqlite-compare-cp312.json).
  The exact pair also has inventory-backed per-file matrices on CPython
  3.11–3.14: **197/197 IDs pass** on each side across all 10 files for each
  interpreter, with no skips, missing or extra files, node or outcome
  differences, or provenance mismatches. The [four-version matrix
  receipt](checkpoint-sqlite-matrix-cp311-cp314.json) links each comparison;
  the CPython 3.12 receipt links side reports and origin checks.
- The checkpoint-conformance pytest wrapper passes **1/1 IDs** on each side on
  CPython 3.11–3.14 with no file, node, outcome, or provenance differences.
  The checkpoint product profile matches **343 callbacks per interpreter** for
  memory, SQLite, PostgreSQL 15 and PostgreSQL 16; the
  [four-version profile matrix](conformance-product-matrix-cp311-cp314.json)
  reconciles all 16 cells. The independent Rust-backed extended fixture remains
  open.
- The Python SDK unit matrix passes **711/711 IDs across 44 files** on each
  side on CPython 3.11–3.14 with no skips or comparison differences; see the
  [four-version SDK matrix](sdk-py-unit-matrix-cp311-cp314.json). The CLI unit
  matrix passes **784/784 IDs across 17 files** on both sides on all four
  interpreters with no skips or comparison differences; see the
  [CLI matrix](cli-unit-matrix-cp311-cp314.json). Its Docker Compose version
  check used the version-only 2.27.0 shim required by this host, so the unit
  result does not cover launching a Compose deployment.
- The prebuilt package's service-backed unit matrix passes **461 IDs** on both
  sides across 10 files on CPython 3.11–3.13 and **459 IDs** on both sides on
  CPython 3.14, matching the upstream inventory on every interpreter. All
  comparisons are clean; see the
  [four-version prebuilt matrix](prebuilt-unit-matrix-cp311-cp314.json).
- The checkpoint Redis unit matrix passes **303/303 IDs across five files** on
  both sides on CPython 3.11–3.14 with Redis 7 and no comparison differences;
  see the [four-version matrix](checkpoint-redis-unit-matrix-cp311-cp314.json).
  The checkpoint PostgreSQL unit matrix passes **436/436 IDs across eight
  files** on both sides for PostgreSQL 15 and 16 on all four interpreters. All
  comparisons have no skips or differences; see the PostgreSQL 15
  [matrix](checkpoint-postgres15-unit-matrix-cp311-cp314.json) and PostgreSQL
  16 [matrix](checkpoint-postgres16-unit-matrix-cp311-cp314.json).
- The Python SDK local API integration matrix passes **55/55 IDs across 19
  files** on candidate and reference on CPython 3.11–3.14, with no skips or
  comparison differences. It uses each side's pinned core wheel, the local
  four-graph fixture, and an in-memory runtime. The graph dependencies are
  pinned to LangChain 1.7.1, langchain-core 1.9.8 and deepagents 0.7.56;
  [dependency receipts](sdk-api-graph-deps-candidate-cp311.json) and the
  [cross-version matrix](sdk-py-integration-matrix-cp311-cp314.json) record
  the environment. The CPython 3.14 test client uses the paired Python 3.13
  API environment because the locked CLI excludes Python 3.14. The CPython
  3.12 SDK test environments also include the locked `pytest-asyncio` 1.5.0
  plugin, recorded in the [candidate](sdk-api-pytest-plugin-candidate-cp312.json)
  and [reference](sdk-api-pytest-plugin-reference-cp312.json) receipts.

## Candidate release artifacts and wheel suites

The CPython 3.11 Linux release pass builds all eight candidate wheels and
source distributions from this exact pair. The [artifact receipt](release-artifacts-cp311.json)
records package versions, hashes, native binary hash, wheel `RECORD` checks,
and source archive checks. [`build_release_artifacts.py`](build_release_artifacts.py)
reproduces the build. Each clean package environment installs the candidate
wheel set, verifies every distribution and import origin before and after the
test dependency sync, and then runs the inventory-backed suite. The setup
receipts are under [`release/`](release/README.md).

The release-wheel suite results on CPython 3.11 are:

- `langgraph`: candidate full service suite **6,024 passed, 4 skipped** across
  6,028 IDs; see [candidate JUnit](release/core-candidate-cp311.xml). This
  additional wheel run is not a clean paired comparison: candidate and
  reference test environments resolved different dependency sets, including
  `langsmith==0.18.4` versus `0.18.3`; the reference report has 21 callback
  assertion failures. The same focused callback tests fail on both sides when
  run with 0.18.3. Keep the four-interpreter paired service matrix above as
  the parity result and rerun the reference release wheel under the
  candidate's resolved dependencies to close this additional release check.
- `langgraph-checkpoint`: **303/303** IDs, after selecting its pinned `dev`
  group because the encrypted serializer tests require `pycryptodome`.
- `langgraph-checkpoint-conformance`: **1/1** ID.
- `langgraph-checkpoint-sqlite`: **197/197** IDs.
- `langgraph-checkpoint-postgres`: **436/436** IDs against PostgreSQL 15 and
  again against PostgreSQL 16. The pre-test base import is blocked on this
  host because system `libpq` and the optional psycopg binary extra are absent;
  the test dependency environment has a matched psycopg pair and passes the
  wheel-origin check.
- `langgraph-prebuilt`: **461/461** IDs with Redis and PostgreSQL services.
- `langgraph-sdk`: **711/711** unit IDs across 44 files. Its 55 upstream remote
  API integration IDs are collected but skipped by the upstream credential
  guards in this release environment; the separate local API integration
  matrix above passes 55/55 on each supported interpreter.
- `langgraph-cli`: **784/784** IDs across 17 files with the version-only
  Compose shim used by its pinned probe.

The per-file inventories and complete setup receipts are linked in
[`release/README.md`](release/README.md). These are CPython 3.11 Linux wheel
checks; they do not close non-Linux builds, actual Compose deployment, or the
full native repository projection.

## Manual probes

- The exact-pair M01 type-check probe passes `test_type_checking.py` with
  `ty==0.0.95` on candidate and reference. The companion
  `test_stream_events_v3.py` check reports the same six upstream generic-bound
  diagnostics on both sides. See the [M01 receipt](M01-typecheck-py312.json)
  and [reproducible runner](run_typecheck_probe.py).
- M02's directly selected `test_nested_tracing` body was run with only its
  upstream skip marker removed. Candidate and reference both fail at the
  mocked multipart JSON parse with `JSONDecodeError`; the one-ID comparison
  has matching failures. The full-suite skip marker remains intact. See the
  [candidate report](nested-tracing-candidate-py312.xml), [reference report](nested-tracing-reference-py312.xml)
  and [comparison](nested-tracing-compare-py312.json).
- The direct DeltaChannel benchmark completes all **20 D001–D020 rows** on
  both candidate and reference, with in-memory and PostgreSQL 16 savers. The
  exact expected saver, scenario and turn-count keys appear once on each side;
  measured timings are local data and are not an equality requirement. See
  the [candidate](M04-candidate-py312.json), [reference](M04-reference-py312.json),
  [coverage comparison](M04-compare-py312.json) and
  [reproducible runner](run_delta_benchmark_probe.py).
- The supplemental SDK program assignments pass **22/24** on both candidate
  and reference under in-memory and PostgreSQL 16 + Redis 7 runtimes. S013 and
  S014 time out after the reconnect flow drops the shared stream on both
  sides, so these upstream program checks remain open. See the
  [service-backed receipts](sdk-programs-postgres-cp312-candidate.json),
  [comparison](sdk-programs-postgres-cp312-compare.json), and
  [runner](run_sdk_programs_postgres.py). Licensed deployment and official
  Compose service-start workflows remain open.
- J001 and J002 were invoked separately after a frozen Yarn 1.22.22 install.
  Both Jest suites fail before execution because the locked `ts-jest`
  29.4.15 cannot use locked TypeScript 7.0.2; each reports zero tests. The
  pinned JS test files and lockfile are byte-identical across the pair, and
  both candidate and reference reproduce the same pre-test failure. J002
  cannot prove native execution because no Juncture Node binding exists.
  See the [JavaScript probe record](js-example-probes.md).
- M03 remains blocked because this workspace has no configured licensed
  deployment endpoint or credentials. The corresponding upstream case remains
  skipped and is not counted as a pass.
- The CPython 3.12 fast `pyperf` profile completes all **61 benchmark names**
  on candidate and reference with matching inventories on the same host and
  interpreter. This is coverage evidence only; benchmark values are local
  measurements. The rigorous baseline and other interpreter profiles remain
  open. See the [candidate](B-candidate-cp312-fast.json),
  [reference](B-reference-cp312-fast.json) and
  [coverage comparison](B-fast-compare-cp312.json).
- The pinned runner omits L001–L004 because its condition compares graph
  objects with string names. The original async and sync first-event helpers
  and their graph fixtures were loaded from each staged `bench/__main__.py`
  without changing it, then registered with the same fast `pyperf` profile on
  CPython 3.11.18. All four IDs ran on both sides, every preflight produced a
  first event, event shapes match, and installed graph source hashes match each
  pinned side. The fast profile flags timing instability, so these are measured
  values without an acceptance threshold: sequential async/sync medians are
  6.55/6.57 ms for candidate and 2.41/2.37 ms for reference; Pydantic async/sync
  medians are 1.39/1.05 ms and 0.86/0.62 ms. See the
  [candidate](L-candidate-cp311.json), [reference](L-reference-cp311.json),
  [provenance receipts](L-candidate-cp311-receipt.json) and
  [comparison](L-compare-cp311.json), with the
  [runner](run_first_event_latency_probe.py) and
  [comparator](compare_first_event_latency_probe.py).
- E001–E011 were run from the exact selected docstrings in isolated CPython
  3.12 directories on candidate and reference. All 11 installed owners match
  their pinned source hashes, and the same doctest IDs and failure counts
  appear on both sides. None of the examples passes as written: E001, E003,
  E005, E008, E009 and E010 contain invalid doctest indentation; E002, E004
  and E007 reference an undefined `memory`; E006 and E011 have output
  mismatches. These are upstream documentation failures, recorded as matching
  baseline behavior rather than passes. See the [PostgreSQL comparison](E-postgres-compare-cp312.json),
  [SQLite comparison](E-sqlite-compare-cp312.json), [core comparison](E-core-compare-cp312.json)
  and [isolated runner](run_docstring_probe.py).
- The CLI image build rows pass **22/22** across Python 3.11 and 3.14 using
  the candidate venv's `langgraph` console script with candidate `langgraph_cli`
  first on `PYTHONPATH`. The matrix includes the JS and Python monorepos, uv
  examples, prerelease pins and both expected-failure builds. W015/W034 return
  the expected dependency conflict for `langgraph==1.1.2` against the API's
  `langgraph>=1.2.6,<2` constraint. The **16 service-start rows** remain open
  because the pinned workflow gates them on a LangSmith API key. See the
  [build matrix comparison](W-build-compare.json), individual receipts and
  logs, and the [candidate CLI build runner](run_cli_build_probe.py).
- The transcript child-process test passes when the runner passes the installed
  wheel path into subprocesses: [report](transcript-child-process-py312.xml).

Reproduce the upstream module check with the CPython 3.12 environment used for
the wheel:

```bash
python Roadmap/evidence/c336c8d/run_task_status_probe.py \
  --package-dir /path/to/installed-wheel-target \
  --native-extension /path/to/installed-wheel-target/langgraph/.native/_langgraph_native.cpython-312-x86_64-linux-gnu.so \
  --tests /path/to/pinned/langgraph/libs/langgraph/tests/test_interrupt_state.py \
  --junitxml /tmp/task-status-interrupt-py312.xml
```

This is one completed helper slice. It does not certify the full LangGraph
repository suite, downstream package matrices, the remaining native
projection, other platforms, or the overall API and repository parity goal.
