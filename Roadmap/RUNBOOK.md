# Test and evidence procedure

The [reader](guide.py), [inventory](inventory/pytest.tsv), [collector](collect.py), [identity checks](identity.py), [regression tests](test_identity.py) and paired build/test tools under `parity/` exist now. Candidate execution evidence and open gates are tracked in [EXECUTION](EXECUTION.md). The current passing core-wheel matrix covers only the recorded candidate pair and Linux interpreters; a count or partial matrix is never a full-parity result.

## Reproduce the inventory today

Run from the Juncture control checkout on Linux. Keep proposed parity/ work and evidence outside the final tree. Use CPython 3.14 for the authoring tools to reproduce AST formatting. Reading a prompt uses only the standard library. Keep the two checkouts as siblings. `check` reads the local Git tree without network access. The optional collection command needs Git, tar, uv, the four interpreters or uv’s managed Python downloads and package access. It creates temporary workspaces and writes JSON and logs to a new directory. It does not start services or run test bodies.

```bash
python3 Roadmap/guide.py check
python3 Roadmap/test_identity.py -v
capture=$(mktemp -d)
python3 Roadmap/collect.py "$capture"
python3 Roadmap/guide.py compare "$capture"
```

For one version add `--python 3.12` to collect.py. The comparison reports only the versions present. Use all four for acceptance. Each library has its own venv and lock. The 3.11.18, 3.12.16 and 3.13.18 collections each yielded 8,976 IDs. Python 3.14.10 yielded 8,974. The only omitted parameter is `_InjectedStatePydanticSchema` in `test_tool_node_inject_state` and `test_tool_node_send_tool_call_gets_same_state_as_edge`. Reconfirm if interpreter builds differ.

The collector uses `uv sync --frozen --no-dev --group test`, except for `sdk-py` where it uses the dev group. Test-only SDK environments lacked starlette for the fake servers and LangGraph for the integration remote graph. For SQLite and PostgreSQL it adds the local core, prebuilt and SDK sources and falls back to core’s site-packages for optional dependencies. Preserve those imports in the candidate using the **corresponding wheels**. Never reuse reference PYTHONPATH. Set `NO_DOCKER=false` and `LANGGRAPH_TEST_FAST=0` before collection. Explicitly collect `tests` with strict markers and config, clearing the configured SDK exclusion. During collection only, tell Syrupy to warn about unused snapshots. Every library must exit zero with no collection errors or module skips.

Use `python3 Roadmap/guide.py regenerate "$capture"` only to rebuild the source-derived tables, digest and packs from all four captures after reviewing any drift. The historical native.tsv is checked against its digest and cannot be refreshed by pytest collection. Use the independent rustdoc comparison in IDENTITY. Review the diff before adopting a new baseline. A future revision needs an explicit pin update, a new full-tree scan, a review of test entry points and adjusted count checks. Reconcile IDs by library and exact node string. Numbered IDs are stable **within this pin**. Preserve prior evidence under its original revision.

## Future implementation loop

1. Choose one path, declaration, native migration, prerequisite or test ID. Check its owning track and the original source. Resolve old specs against the exact upstream contract in [IDENTITY](IDENTITY.md). Use the complete test function as the oracle, including helpers and fixture teardown. A printed observation can be conditional or nested. Choose the first mismatch on the actual path.
2. Use the actual separate checkouts at identical relative paths. Verify all candidate inputs independently before staging. A missing candidate file must fail without borrowing it from the reference. Use isolated Python executables and dependency environments, a fresh pytest cache and independent service data. Keep test modules, data, snapshots, markers and helper functions byte-identical. No xfail injection, monkeypatching the harness, edited expectations, result substitution or network fallback.
3. Build the matching native and Python artifacts for the candidate. Verify wheel and import paths before collection, after test imports and inside child processes, xdist workers, launched CLIs and API graph workers. Disable hidden upstream editable sources and automatic project sync. Candidate commands use the staged environment’s Python directly. Never run `uv run` in an uncleared candidate tree where it can reinstall upstream.
4. Execute the exact case against the oracle first. Capture failure type, expected value or ordered event sequence. Then run the candidate. When it fails at an earlier import, create one child assignment against that import and return to the exact same ID. If it already passes, check origin and adjacent cases and avoid speculative edits.
5. For a real mismatch, add one minimal local regression. Observe the intended failure, update one responsible operation, format, rerun the regression and rebuild the wheel. Rerun the same ID, the full file and affected native crate. Keep a linked regression for the shared behavior. Parameter siblings that already pass need separate evidence and can reuse that regression.
6. Reconcile all matrix reports on the final revision. Never promote a partial run, dry run, skip or filtered collection to green. The owner tracks route work. A later trace may locate a different module. Record that correction against the same ID.

### Target harness contract

From the control checkout, after the prerequisites in STEPS, the first pair should look like this.

```bash
python3 parity/run.py --side oracle --python 3.12 --id P1767
python3 parity/run.py --side candidate --python 3.12 --id P1767
python3 parity/run.py --side candidate --python 3.12 --file langgraph/tests/test_channels.py
```

Resolve an ID using the TSV **as tab-delimited CSV**. Preserve escaping, case and full parameter text. Invoke a list of arguments, never interpolate an ID into a shell. The three commands select 1, 1 and the full applicable file respectively. Use `python -m pytest -p parity.report -vv -ra --strict-markers --strict-config` plus the quoted selector in the staged library cwd. Install the reporting plugin as test infrastructure on both sides. Use `-m integration` for SDK integration. For partial Syrupy runs allow unused warnings only, then require a full frozen snapshot reconciliation. No snapshot-update option is allowed. Tag isolated probes separately from the acceptance run.

Write one JSON Lines record per assignment, side, interpreter, backend, mode and attempt into an external artifact directory. Include raw framework logs scrubbed of sensitive data. This illustrative record is pending. Fill the identity fields for each run.

```json
{"id":"P1767","side":"candidate","python":"3.12","lane":"core","backend":"local","attempt":1,"status":"pending","source_sha":"2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26","candidate_sha":null,"native_sha":null,"control_sha":null,"file_id":"F0382","declarations":["A03326"],"wheel_sha256":null,"node":"tests/test_channels.py::test_last_value","selected":null,"setup":null,"call":null,"teardown":null,"native_evidence":null,"artifacts":[]}
```

Also store lock hashes, service/image versions, OS, arguments, cwd, return code, fixture variants, source hashes, durations, expected and actual observations, worker identity, native entry or explicit boundary-only reason, and next blocked ID. Add the full native input revision, native source tree hash, control revision and relevant F, A, N or X rows. Keep the exact pytest ID and side in every pytest event. Store only secret names and redacted logs. Use `pending`, `running`, `pass`, `fail`, `blocked`, `upstream-skip` or `baseline-failure`. A blocked downstream job names its prerequisite. A changed implementation invalidates affected results. Final aggregation requires one consistent build per interpreter and mode.

## Matrix of upstream obligations

The exact [node ledger](inventory/pytest.tsv) is authoritative for collection. Each cell below is an independent job. Reproduce the upstream workflow in the reference tree first, then use equivalent direct commands in the isolated candidate. For every cell, assert collected, executed, skipped, failed, deselected and teardown totals. Keep the unfiltered set even when CI has path or secret guards.

| Library and scope | Expected selections on 3.12 | Candidate command in staged library after prerequisites |
| --- | ---: | --- |
| langgraph | 6,028 | `NO_DOCKER=false python -m pytest tests -vv -ra`. Also run clean-cache `-n auto --dist worksteal` mirroring `make test_parallel`. Never reuse `--lf` cache. |
| checkpoint | 303 | `python -m pytest tests -vv -ra` with live dedicated Redis, including all 16 cache cases. |
| checkpoint-conformance | 1 | `python -m pytest tests/test_validate_memory.py -vv`. Add the separate capability gate below. |
| checkpoint-sqlite | 197 | `python -m pytest tests -vv -ra` with optional core imports and sqlite-vec available. |
| checkpoint-postgres | 436 per version | `python -m pytest tests -vv -ra` separately with POSTGRES_VERSION=15 and 16 and fresh pgvector services. Check both exit codes. |
| prebuilt | 461 | `LANGGRAPH_TEST_FAST=0 python -m pytest tests -vv -ra`. Expect 459 under 3.14. Test-fast is a smoke subset. |
| cli unit | 779 | `python -m pytest tests/unit_tests -vv -ra` with supplied doubles and analytics disabled. |
| cli template integration | 5 | `python -m pytest tests/integration_tests -vv -ra`, the separate `make test-integration` target. Preserve HTTP HEAD status 302. |
| sdk-py non-integration | 711 | `python -m pytest tests -m 'not integration' -vv -ra`. Includes 412 streaming and 299 top-level items. |
| sdk-py live | 55 | `python -m pytest tests/integration -m integration -vv -ra`. Assert 55 actual calls. |

Run library jobs on 3.11, 3.12, 3.13 and 3.14 per `.github/workflows/_test.yml` and `_test_langgraph.yml`. The dedicated SDK live CI job uses a 3.13 client. Retain the full collected versions for additional parity runs, tracking these separately from CI. The CLI image jobs have their own 3.11 and 3.14 matrix. Keep repeated backend jobs separate from distinct test counts.

### Reporting schedule

For this plan the four interpreter rows are mandatory for the full pytest matrix, including the additional SDK live runs. Preserve the narrower upstream CI settings as named lanes. Count 35,902 primary selections across the four versions, add 1,744 for a second PostgreSQL version on the PostgreSQL package, then 1,755 for strict MsgPack. These **39,401 scheduled selections per side** include original skip markers. Repetitions for parallel execution, release wheels, retries and diagnostic probes have separate run IDs. Do not mix those counts with unique cases or successful calls.

| Separate work | Minimum schedule proposed for release |
| --- | --- |
| C capabilities | 3.11, 3.12, 3.13 and 3.14 on memory, SQLite, PostgreSQL 15 and PostgreSQL 16. Require 343 product callbacks per interpreter and 1,372 across versions per side. Separately require 572 extended callbacks per interpreter, 2,288 for the candidate matrix. A C ID names an adapter and case. Expand each PostgreSQL ID for both versions. |
| M01 to M04 | 3.12 on the staged core environment, with the lint group for M01. Keep four separate outcomes. M04 owns the D rows. |
| S programs | 3.13 client with the SDK stack’s 3.12 graph environment. Twelve process exits plus all 24 half-program checks. |
| J and W | J runs once per pinned example toolchain. Record Node, Yarn, Jest and lock digest. W uses the exact versions in its rows. |
| B and L | 3.11, matching bench.yml and baseline.yml. Require actual registered timings and identify any separately measured latency probes. |
| R and E | 3.11 for R, 3.12 for E. Preserve a separate report for non-runnable examples. |

- For an optional smoke run in core or prebuilt use `NO_DOCKER=true LANGGRAPH_TEST_FAST=1 python -m pytest tests -vv -ra --snapshot-warn-unused`. Collection on 3.12 selected 3,566 core and 269 prebuilt items, all already in the full inventory. This mode skips remote graph coverage. Use the full jobs for acceptance.
- Re-run `LANGGRAPH_STRICT_MSGPACK=true NO_DOCKER=false python -m pytest tests/test_pregel.py tests/test_pregel_async.py -vv -ra` on 3.13. Expect 1,018 sync-file and 737 async-file selections. Check strict behavior in addition to default mode. A strict collection across all core tests on 3.13 selected the same 6,028 IDs as the default collection.
- Keep the 34 local projection E2E cases in `test_stream_events_v3_e2e.py`, 39 core PostgreSQL pruning cases and 38 `test_remote_graph.py` items in the core ledger. These are subsets. The core Makefile’s generic `integration_tests` target names a missing directory at this pin.
- Check every [snapshot key](inventory/snapshots.tsv) at its mapped ID, including suffixes like .1. There are 58 core and 16 prebuilt keys across four files. Verify keys were actually compared and that no snapshot file changed. A partial selection cannot close the snapshot gate.
- The root `make test` loop omits dedicated targets and can mask earlier nonzero exits. Preserve the individual exit status and log from every job. Cover every async fixture family and rerun a race in a bounded loop with deterministic barriers if intermittent. A retry success cannot erase an earlier failure.

### Service ownership

Use isolated disposable Linux runners. Some tests issue FLUSHDB, delete SQL rows or create and drop databases. Never point them at a shared DB, a developer’s existing localhost service or a production account. Inspect container labels and listeners before setup. Use unique Compose projects, wait for health and teardown on failure as well as success. Serialize fixed-port groups unless runners have independent networks.

| Group | Requirement | Evidence |
| --- | --- | --- |
| core and prebuilt | Each library’s `tests/compose-postgres.yml` and `tests/compose-redis.yml`, PostgreSQL 16 on 5442 and Redis 7 on 6379. | Launch with `docker compose -f tests/compose-postgres.yml -f tests/compose-redis.yml up -d --wait` inside its disposable runner. Check both health states. |
| core remote | A separate 3.12 dev-server environment running `langgraph dev --config tests/example_app/langgraph.json --no-browser --no-reload` on 2024. | Bound startup to 60 seconds. Check /ok, graph ID app and loaded graph package. Mirror start-dev-server without its candidate-overwriting sync. |
| checkpoint | Exclusive Redis DB 0 on 6379. | A successful ping on the owned instance and zero Redis availability skips. |
| checkpoint-postgres | pgvector/pgvector with pg15 or pg16 on 5441 using `tests/compose-postgres.yml`. | Start with the requested POSTGRES_VERSION, query server version, verify vector and halfvec cases. Recreate between versions. |
| SDK integration | `libs/sdk-py/integration/docker-compose.yml`, pgvector 16 on 5443, Redis 7 on 6380, API on 2024. | Require `FF_OPTIMIZED_STREAMING=true`, LANGGRAPH_INTEGRATION_URL pointing to the fixture, /ok 200 and registered agent, tools_agent, deep_agent and factory_agent. |
| Manual remote | Local deployment exposing agent at 8123. | Verify streaming, state read/write and loaded candidate independently of port 2024. |
| Native CI and delta benchmark | Disposable TEST_POSTGRES_URL and LANGGRAPH_BENCH_POSTGRES_URI, normally 5432, separated by database or runner. | Verify database identity, schema ownership and actual use. A self-skip or omission leaves a gap. |

The SDK Dockerfile reinstalls upstream source from additional build contexts over its base image. In a separate candidate build context install matching private candidate artifacts after graph dependencies and remove competing portions. Inspect the running worker’s imports and binary. Preserve original graph files, service options and tests. Pin the resolved API image digest in the results. Use the approved LANGSMITH_API_KEY or LANGGRAPH_CLOUD_LICENSE_KEY as supported by the fixture. The upstream SDK workflow gates on the former. Never log values or bake them into images. A missing license blocks the job even when CI would skip successfully.

## Checkpoint conformance

Run the original pytest wrappers unchanged. The two SQL wrappers request only delta history. The memory wrapper follows detection. Also use the real registry, unfiltered validate, fresh checkpointer_test factory, registered lifespan and ProgressCallbacks independently. Direct pytest discovery over the spec directory cannot provide those factories. Use both PostgreSQL versions and all four interpreters.

### Product profile

The reference detector compares the async implementation on the concrete type to BaseCheckpointSaver. The following masks were checked by importing the three pinned classes on CPython 3.12 and calling DetectedCapabilities.from_instance. Reconfirm them on actual connected instances. A dash means no detected capability. Compare the precise inherited method, available sync API and actual response. For each undetected capability require detected=False, passed=None, tests_skipped=1 and zero case callbacks. Never count that report as an executed case.

| Capability | C assignments | InMemorySaver | AsyncSqliteSaver | AsyncPostgresSaver |
| --- | --- | ---: | ---: | ---: |
| put | C001–C051 | 17 | 17 | 17 |
| put_writes | C052–C081 | 10 | 10 | 10 |
| get_tuple | C082–C114 | 11 | 11 | 11 |
| list | C115–C162 | 16 | 16 | 16 |
| delete_thread | C163–C177 | 5 | 5 | 5 |
| delete_for_runs | C178–C198 | — | — | — |
| copy_thread | C199–C222 | — | — | — |
| prune | C223–C246 | — | — | 8 |
| delta_channel_history | C247–C276 | 10 | 10 | 10 |
| transcript | C277–C429 | 51 | — | — |
| **Product callbacks** | **266 across three providers** | **120** | **69** | **77** |

For `--all`, collect exactly one callback per expected name and backend. Match every detection flag, skip count, test count, failure and cleanup. An extra override fails identity. A green passed_all() alone leaves this open. The 163 other C assignments check product absence or inherited behavior **and** require separate execution of the unchanged cases in the extended fixture. Shallow-specific behavior stays in its original pytest variants. With PostgreSQL repeated, 120 + 69 + 77 + 77 = 343 product callbacks per interpreter on each side. The reference and candidate product matrices for CPython 3.11, 3.12, 3.13 and 3.14 are recorded in `evidence/76ba945/conformance/README.md`.

### Extended test profile

To exercise every capability assertion without changing the product, build an independent test fixture in the control checkout only. Use a separate process, archive and package path. Implement the missing test-only operations over real paired Rust storage for the selected provider. Use the actual connections, transaction boundaries and histories. Never monkeypatch, override or replace the product during the product run. Do not manufacture callbacks, substitute expected values or install the extended fixture in a shipping wheel. An unchanged spec failure stays visible. Its result has no effect on which product methods must exist.

For one case, resolve the exact callable in the relevant ALL_*_TESTS list, including generated transcript names. Await it with a fresh saver and verify cleanup. For the extended aggregate run all ten capabilities, all 143 callbacks once per backend, including the pointer and all 50 JSON transcripts. Keep evidence independent of the graph’s transcript pytest items and original wrappers. The extended profile runs all 429 C assignments on the three providers plus 143 for the second PostgreSQL version. The 266 detected product assignments also run in their corresponding product jobs.

The CPython 3.11, 3.12, 3.13 and 3.14 product matrices are complete for separate pinned-reference and candidate source processes: memory, in-memory SQLite, PostgreSQL 15 and PostgreSQL 16, with 343 callbacks reconciled per side and interpreter. `conformance_compare.py` verifies that each report still points to its recorded source tree, that the oracle is the pinned LangGraph commit, and that normalized module owners, backend metadata, capability reports, callback events and exact inventory callback counts match. Four negative probes cover missing and duplicate callbacks plus missing required and added unsupported overrides. Reports and comparator results are indexed in `evidence/76ba945/conformance/README.md`. The independent Rust-backed extended fixture remains open. The product reports exercise Python saver implementations; they do not prove native execution.

Run the runner once per source tree. It accepts either `--candidate` or `--oracle`; do not provide both in one run. Keep each full JSON report, then compare the pair. For PostgreSQL, point each process at a disposable server of the chosen version using `TEST_POSTGRES_URL`.

```bash
python3 parity/conformance.py --candidate "$CANDIDATE" --backend memory --profile product --id C001 --output candidate-C001.json
python3 parity/conformance.py --oracle "$ORACLE" --backend memory --profile product --id C001 --output oracle-C001.json
python3 parity/conformance.py --candidate "$CANDIDATE" --backend memory --profile product --output candidate-memory.json
python3 parity/conformance.py --oracle "$ORACLE" --backend memory --profile product --output oracle-memory.json
python3 parity/conformance_compare.py --candidate candidate-memory.json --oracle oracle-memory.json --output memory-parity.json
python3 parity/conformance.py --candidate "$CANDIDATE" --backend sqlite --profile product --id C002 --output candidate-C002.json
python3 parity/conformance.py --oracle "$ORACLE" --backend sqlite --profile product --id C002 --output oracle-C002.json
python3 parity/conformance.py --candidate "$CANDIDATE" --backend sqlite --profile product --output candidate-sqlite.json
python3 parity/conformance.py --oracle "$ORACLE" --backend sqlite --profile product --output oracle-sqlite.json
python3 parity/conformance_compare.py --candidate candidate-sqlite.json --oracle oracle-sqlite.json --output sqlite-parity.json
# Set TEST_POSTGRES_URL to a disposable server, then repeat for PostgreSQL 15 and 16.
python3 parity/conformance.py --candidate "$CANDIDATE" --backend postgres --profile product --id C003 --output candidate-C003.json
python3 parity/conformance.py --oracle "$ORACLE" --backend postgres --profile product --id C003 --output oracle-C003.json
python3 parity/conformance.py --candidate "$CANDIDATE" --backend postgres --profile product --output candidate-postgres.json
python3 parity/conformance.py --oracle "$ORACLE" --backend postgres --profile product --output oracle-postgres.json
python3 parity/conformance_compare.py --candidate candidate-postgres.json --oracle oracle-postgres.json --output postgres-parity.json
```

```bash
for backend in memory sqlite postgres
do
  # Remaining matrix interface; do not treat it as implemented until verified.
  python3 parity/conformance.py --backend "$backend" --profile product --all
  python3 parity/conformance.py --backend "$backend" --profile extended --all
done
```

The control runner accepts `--all` for the product profile. `--profile extended --all` invokes every exact row against the unmodified product, writes a baseline-only report, and exits nonzero because the separate test-only Rust-backed fixture is still missing. A baseline comparison can establish that candidate and oracle fail or skip the same cases; it cannot count as an extended pass.

## Manual and conditional cases

The [pytest ledger](inventory/pytest.tsv) marks four unconditional skips and 50 skipif items. Evaluate each skipif at runtime before counting any actual skip. Record actual reasons and run the applicable interpreter or service variant. These include the Pydantic v1 and 3.14 restrictions, the core version guard, the remote server and PostgreSQL. Reconcile runtime skips from fixtures too. Keep original markers unchanged.

| ID | Separate assignment | Acceptance |
| --- | --- | --- |
| M01 · P7695 | Run `ty check tests/test_type_checking.py` in the staged core typing environment. Compare baseline diagnostics and inspect the valid invoke calls including None and Command. Also check the narrowing helpers in test_stream_events_v3.py. | Preserve type-only intent. No newly untyped methods or added ignores. |
| M02 · P7690 | In the staged core tree run `timeout 45s python -c "import asyncio; from tests.test_tracing_interops import test_nested_tracing as probe; asyncio.run(probe())"` with the supplied mock and outbound trace traffic disabled. | Original assertions verify parent_child_input, dotted order, parent IDs and common trace. Retain timeout as a failure. |
| M03 · P6154 | In a dedicated approved local deployment run `timeout 300s python -c "import asyncio; from tests.test_remote_graph import test_langgraph_cloud_integration as probe; asyncio.run(probe())"` with NO_DOCKER=false and the configured agent on 8123. | Observe each step in the original function to completion. Record unavailable infrastructure as blocked. |
| M04 · P1963 | Run `python tests/test_delta_channel_benchmark.py` with the disposable PostgreSQL URI and collect all D rows. | Five frequency scenarios × 100 and 500 turns × memory and PostgreSQL. Missing DB support can silently return only half. |

Keep M02 and M03 direct-body evidence separate from pytest outcomes. Report the original skipped IDs as skipped even when their companion probes pass.

## Programs, JS and CLI workflow jobs

- S001–S024 cover 12 programs. In the staged SDK root run `python integration/scripts/test_values.py` or the exact script printed by `guide.py show`. Each invokes both run_async and run_sync. Require both to finish with their own checks. Preserve the main preflight, timeouts, auto-response and cleanup. Check outputs when a program only prints. Capture thread exceptions. A successful pytest integration file never substitutes for the program.
- J001 and J002 cover `libs/cli/js-examples/tests/agent.test.ts` and `graph.int.test.ts`. Install the locked Yarn 1 dependencies in a disposable copy. In the candidate install resolve @langchain/langgraph to the Node binding after installation and verify module location. Keep the test and graph files unchanged. Run each line separately in that directory.

```bash
node --experimental-vm-modules node_modules/jest/bin/jest.js --runInBand --runTestsByPath tests/agent.test.ts --json
node --experimental-vm-modules node_modules/jest/bin/jest.js --runInBand --runTestsByPath tests/graph.int.test.ts --json
```

Require one passed test per invocation, no skipped suites and the exact names from `inventory/other.tsv`. The config has passWithNoTests enabled. The local pure router can pass independently of Rust. The graph invocation must execute Juncture. The JS monorepo’s turbo test script has no additional test definitions at this pin. Check task discovery and builds, with no fabricated passes for empty workspaces.

Record wrapper failures separately. The example’s `test:all` script calls an undefined `lint:langgraph` script. Its `lint:langgraph-json` script references a missing `scripts/checkLanggraphPaths.js`. Require both direct Jest runs above.

- W001–W038 mirror `.github/workflows/_integration_test.yml` on 3.11 and 3.14. Each version builds A–I and uv-simple and uv-monorepo. Launch A, B, C, D, G, H and both uv tags separately with the pinned `.github/scripts/run_langgraph_cli_test.py` where the workflow does. Set UP to the absolute staged root. Supply the workflow’s per-example config and local .env.example layout using only the ephemeral test secret. The script composes the services and polls /ok for HTTP 200. Collect diagnostics, verifiable image provenance and clean teardown. Enforce the outer timeout with a 30-second kill grace. Verify H’s pinned distributions in the built image. For I preserve the CI expression accepting exit 0 or 1 and separately require evidence of the intended prerelease failure. E and F are build-only in this job.
- W jobs test **Juncture’s CLI** as producer and launcher of each image. Prove the candidate executable and Python CLI module were used. Preserve fixture dependencies inside that image. In particular W013–W014 and W032–W033 intentionally pin langgraph==1.2.19. W015 and W034 use the separate failure fixture with langgraph==1.1.2. Never override those dependencies to demonstrate runtime parity. Record these as packaging evidence. Require loaded Juncture graph workers independently in the core remote and SDK live jobs and a native invocation in J002.
- Unit deployment tests must use the provided doubles. These jobs authorize no push, release, real cloud deployment or destructive external action.

## Additional CI and measurement checks

| Source | Verification |
| --- | --- |
| `.github/workflows/_lint.yml` | On 3.12 mirror each library’s frozen lint group, make lint_package and lint_tests when defined, otherwise make lint. Run ruff format checks, import checks and ty according to each Makefile on an isolated staged tree. Keep test bytes unchanged. |
| `ci.yml` and `.github/scripts/check_sdk_methods.py` | On 3.11 run `python .github/scripts/check_sdk_methods.py` against staged candidate client.py. Also require matching nonempty class method sets, source overload inspection and the actual API parity pytest cases. A re-export-only file can vacuously pass this script. |
| `ci.yml` CLI schema and Dockerfile | On 3.13 run `python generate_schema.py` in staged libs/cli, diff schemas/schema.json against a saved reference. On 3.12 copy examples/graphs, set image_distro=wolfi and api_version=0.19.2 using the workflow jq step, run the candidate dockerfile command, then its pinned hadolint 2.15.1 image with no network and threshold warning. |
| `release.yml` and `_test_release.yml` | R001–R008. Build local distributions in clean environments. Test the wheel before test extras, add dependencies and reinstall it, verify origins again and run that distribution’s tests. Use the correct namespace import, `langgraph_sdk` or `langgraph_cli`. No publishing or external release steps. |
| `bench.yml` and `baseline.yml` | B001–B061. Under `libs/langgraph` run `python -m bench -o out/benchmark.json --fast` after creating out. Also capture a rigorous baseline with --rigorous and a distinct output. Compare the same host and input settings. Check 28 graph pairs, three compile measurements and two serde timings. Log sample counts and dispersion. |
| `bench/__main__.py` | L001–L004 are supplemental. The first-event condition compares the graph object with a tuple of string names. Confirm whether those names were actually registered. If absent, use separate probes of the sync and async latency helpers on sequential_1000 and pydantic_state_25x300. Leave the upstream runner unchanged. |
| Documentation | E001–E011 mark Python docstrings with interactive examples. They are outside configured pytest collection. Test safe reproductions in isolation, record transcript syntax issues separately and keep them out of the pytest numerator. The 35 example notebooks have no discovered pytest definitions. |

## Historical checks and the replacement native gate

The next block is the **historical baseline only**. Run in an isolated copy of Juncture at 6e71ee71, with that checkout’s own CI tools and disposable TEST_POSTGRES_URL on PostgreSQL 16. Record original failures. The old paths, workspace members, specs, features and APIs are inputs to migration and must disappear wherever they have no upstream owner. Never run these historical package selections as final-product requirements.

```bash
cargo fmt --all -- --check
cargo clippy --workspace --all-targets --all-features -- -D warnings
cargo build --workspace --all-features --locked
cargo test --workspace --all-targets --all-features
cargo test --workspace --doc --all-features
RUSTDOCFLAGS="-D warnings" cargo doc --workspace --all-features --no-deps
cargo hack check --each-feature --no-dev-deps --workspace
cargo check --workspace --locked
cargo hack check --no-default-features --workspace
cargo +1.88.0 build --workspace --all-features --locked
cargo deny check
scripts/guard-specs.sh
python3 scripts/verify-design-coverage.py
python3 scripts/verify-claudemd-sync.py
python3 scripts/verify-doc-sync.py
cargo check --target wasm32-unknown-unknown -p juncture-core --no-default-features --features wasm
cargo check --target wasm32-unknown-unknown -p juncture --no-default-features --features wasm
cargo check --target wasm32-unknown-unknown -p juncture-checkpoint --no-default-features --features wasm
cargo check --manifest-path examples/wasm-example/Cargo.toml --target wasm32-unknown-unknown
```

For the old checkout only, record the agent-spec 1.4.0 workflow, 14 specs and 216 checklist items. Classify each obligation as carried to an upstream behavior, superseded by a named upstream contract or retired with unrelated functionality. Preserve history and evidence in the control checkout. A conflicting old assertion must be documented and replaced with an upstream regression. A missing classification stays open.

Build the paired Rust revision in a fresh external staging directory per 26.6. Run fmt, Clippy, locked builds, workspace tests, doc tests, rustdoc warnings, dependency and license review, MSRV, supported feature combinations and applicable target checks against the new owners. Compare `cargo metadata --no-deps --format-version 1` to the seven exact package names and their dependency graph. Inspect feature unification including serde_json ordering. Require real database evidence and the actual independent downstream probes from 28. Retain Wasm and other former target regressions as migration evidence where applicable. Never recreate an old package or expose an extra public feature to satisfy them.

## Layout and API gates

Use [the exact contract](IDENTITY.md), the [file ledger](inventory/layout.tsv), [source headers](inventory/surface.tsv) and [old public declarations](inventory/native.tsv). The static comparator and prompt audit are available now. CONTROL is the planning checkout, CANDIDATE is the independent default worktree and NATIVE_SHA is its verified native input. From CONTROL run the following.

```bash
git -C "$CANDIDATE" status --porcelain --untracked-files=all
python3 Roadmap/identity.py "$CANDIDATE"
python3 Roadmap/identity.py "$CANDIDATE" --native --rev "$NATIVE_SHA"
python3 Roadmap/identity.py "$CANDIDATE" --paired
python3 Roadmap/guide.py check --render
```

Require a clean worktree. Collect every exit status individually. Account for all changed root and notice blobs by digest and review. All other differences must be zero. Confirm the full clone, offline rebuild, immutable input linkage, package metadata and runtime inventories. For every applicable owner run the external surface and native consumer probes after implementing them. For example, use A03913 on each side and N0992 for an old-path negative control.

```bash
python3 parity/surface.py --side oracle --python 3.12 --id A03913
python3 parity/surface.py --side candidate --python 3.12 --id A03913
python3 parity/native.py --id N0992
```

Repeat the surface matrix on all four interpreters. Independently prove rejection of an added path, a wrong mode, a leaked alias, an altered overload/default, a changed return shape, the wrong native input, an extra capability and a missing report. A pristine reference checkout may pass static comparison. It must fail candidate provenance.

## Exit gate

- [ ] Require exact paths and modes on the unfiltered default checkout, the full paired Rust source projection and a reproducible installation. Reconcile all F and X decisions, later additions, A and N assignments, import checks, runtime-only discoveries and every remaining consumer. Require no surplus names or unreviewed content differences.
- [ ] Require identical constructors, methods, signatures, exports, types, defaults, error behavior, CLI and wire contracts with independent Rust, Python, packaging and negative evidence. Require completed migration and rollback checks.

- [ ] Match the full collected ID multiset per applicable Python version and each declared job. No unknown or missing selectors, import errors, unexpected skips, xfails, empty selections, snapshot changes, hidden retries, unreported teardown failures or unverified origins.
- [ ] Require passing setup, call and teardown for every applicable item. Report conditional and unconditional upstream skips by exact ID and reason. Require M01–M04 evidence. Never describe a skip or manual probe as a pytest pass.
- [ ] Require the unmodified product’s exact 120, 69 and 77 callback sets and all original wrappers. Require all 143 cases per extended fixture separately. No test-only extension may enter product evidence.
- [ ] Verify all programs, Jest names, template responses, CLI builds and service starts, strict MsgPack, wheel checks and native gates. Reconcile independent supplemental measurements and examples in separate sections.
- [ ] Store the candidate revision, toolchains, wheels, images, environment manifest, command logs, versions, timestamps, report hashes and failed negative controls. Check clean input trees. Distinguish an upstream failure, a candidate regression and an infrastructure block. Any unresolved required row precludes a full-parity claim.
