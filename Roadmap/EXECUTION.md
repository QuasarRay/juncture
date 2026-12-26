# Execution record

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

Current candidate pair:

- Candidate: `666e71d9b806a2fe1fd51ab4b0da6127beee0ff8`
- Native source: `8a5447d80d669398f66d250bb2907784cdc7d128`
- Candidate tree hash: `d9f044d6c13c4cd78052d5f2728f5d95d7f4242b`
- Native tree: `d3c77d0390633948725d03cdc16bfcb7040d0f95`
- Candidate tree: 714 paths, matching the pinned LangGraph path set.
- `Roadmap/identity.py` reports zero static candidate differences, including Python declarations and manifest tables.

## Verified

- The native source contains eight Rust channel projections, the Rust `add_messages` merge and indexed-cache reducers, and synchronous and asynchronous callback-manager configuration. Rust formatting, tests, Clippy with warnings denied, documentation generation and an offline build pass. The crate has no Rust unit tests yet; behavior is checked through the Python boundary.
- `parity/pair.py` verifies the candidate's second-parent and `Native-Source` trailer, stages native source from the immutable commit, builds offline for a selected Python interpreter, and records the binary digest. A clean staged build, receipt verification and tampered-revision rejection pass.
- The current pair has a fresh verified CPython 3.12 build receipt. Its native artifact SHA-256 is `27a2d751dd569e7d5e5c20805f3d8e98051cd545650ff4c16ed1397cb0ec76c2`.
- An external process on the initial channel pair loaded artifact SHA-256 `cb735025dabdcaed0a0011ae4c63e96b2fc5ec6955254bb426e975f7dfd529f1`; Python profiling observed `last_value_update` and `last_value_get`. With no library path or adjacent payload, construction raises `ImportError`.
- `parity/wheels.py` built and validated CPython 3.11, 3.12, 3.13 and 3.14 wheels from the exact pair. Each wheel has an interpreter-specific `linux_x86_64` tag, the native payload beside the channel modules, and valid `RECORD` hashes. No-dependency installs for all four imported `LastValue` from the wheel and observed native calls with `JUNCTURE_NATIVE_LIBRARY` unset.

| Python | Wheel tag | Wheel SHA-256 |
| --- | --- | --- |
| 3.11 | `cp311-cp311-linux_x86_64` | `8449baddd50fe3defec98679ed532aaaede15d56e229b804091c8b56cd7fda97` |
| 3.12 | `cp312-cp312-linux_x86_64` | `6dfc588525b3c2b7e615008f8a5563f9f60cda5d99f032dd3a74d1fae2cd0a68` |
| 3.13 | `cp313-cp313-linux_x86_64` | `2839537513d61eb4d81a24e69d058b56d8d1626a25830020d6c7e874e3c37efb` |
| 3.14 | `cp314-cp314-linux_x86_64` | `b34f00af0797ca97df85c43b0fc424fc0e042738cdc9db1ffedf28aaf2c2c594` |
- Nineteen external native contract cases pass on all four current CPython wheels with `JUNCTURE_NATIVE_LIBRARY` unset. They cover the eight channel operations, native call observation, sentinel/value identity, preserved Python reducer exceptions, both message reducers (including indexed cache reuse, invalidation, duplicate IDs, removal and reset), and synchronous and asynchronous callback-manager configuration and reuse.
- Both `get_callback_manager_for_config` and `get_async_callback_manager_for_config` now execute the same Rust-owned merge/reuse operation. Python still creates LangSmith tracing metadata at the boundary. The contracts check tag order, configured and passed tags, reuse of the original manager, preserved metadata, and one native call per invocation.
- The final paired wheels pass the staged config, indexed-message and message-state tests on all four interpreters: **47 passed on each**.
- `parity/stage.py` stages committed tests and project metadata without the Python package source. The current pair passes the full core suite on CPython 3.12 with services disabled and `JUNCTURE_NATIVE_LIBRARY` unset: **3,524 passed, 43 skipped, 354 warnings**; all 58 snapshots pass. The preceding pair `85ae4e2325685a6a2b593df208bbfecf90bb222b` has the service-enabled core result below. Historical downstream package results were run against pair `25ed65f1e176946452b862901e8cd9b7413ba61a`.
- The roadmap checks pass: nine identity-regression tests, and `guide.py check --render` verifies 23,717 prompts, 3,359 pytest definitions and the four-interpreter collection counts.

## Additional exact-pair suite runs

The following source tests were staged from the pinned LangGraph commit with the package source removed, then run against the preceding candidate pair `25ed65f1e176946452b862901e8cd9b7413ba61a` and its CPython 3.12 core wheel. These results are historical and do not verify the current pair. Service-backed suites used disposable local Redis/PostgreSQL containers where required.

| Suite | Result | Environment / boundary |
| --- | --- | --- |
| `langgraph-checkpoint` | 303 passed | Local Redis service |
| `langgraph-checkpoint-postgres` | 436 passed | Local pgvector/PostgreSQL service |
| `langgraph-checkpoint-sqlite` | 194 passed, 1 skipped | Local SQLite |
| `langgraph-checkpoint-conformance` pytest package | 1 passed | Package test entrypoint only; callback profile matrix remains open |
| `langgraph-prebuilt` | 461 passed | Local PostgreSQL service |
| `langgraph-cli` | 784 passed | A temporary `docker-compose --version --short` capability shim returned 2.27.0; this verifies CLI generation and behavior tests, not a Compose deployment |
| `langgraph-sdk` normal lane | 711 passed, 55 deselected | Local API integration cases excluded from this lane |
| `langgraph-sdk` integration lane | 55 passed | In-memory local `langgraph dev` API server, preceding pair core wheel |

On the preceding async-callback pair `85ae4e2325685a6a2b593df208bbfecf90bb222b`, the expanded service-enabled core suite passed on the exact CPython 3.12 wheel: **6,024 passed, 4 skipped, 587 warnings** in 557.77 seconds. Redis, PostgreSQL and the local API server were ready before the run; the disposable services used Redis 6 and pgvector/PostgreSQL 16. There were no failures. The current sync-callback pair has the full no-service result above; a service-enabled rerun remains open.

The unchanged SDK cancellation, concurrency, extensions, helpers, lifecycle, messages, subgraphs, tools, update-state, values, and WebSocket programs passed both async and sync halves on Python 3.13 (S001–S012, S015–S024). Cancellation terminated without iterator errors and persisted `interrupted`; concurrency yielded distinct thread IDs and expected results; values produced the expected snapshots and final `['streamed', 'tool', 'asked', 'sub']` items; lifecycle observed an interrupt and completed the same expected final items after response; messages produced one `Hello, world!` stream in each mode; tools returned the expected `search` result; extensions observed five progress events in the required order; helpers returned the graph tree and reused the same projection object; subgraphs observed the expected one child on `deep_agent`; update-state changed the interrupted value to `patched`; WebSocket streams produced the expected snapshots and final items. The run imported the SDK from candidate `libs/sdk-py` and `langgraph.graph.message` from the matching CPython 3.13 wheel. S013–S014 remain open: the unchanged reconnect program timed out after dropping the shared stream at cursor 0 with both candidate and pinned-reference client/server processes; the sync half was not reached.

## Pytest skip reconciliation and supplemental probes

The four service-enabled core skips on pair `85ae4e2325685a6a2b593df208bbfecf90bb222b` were confirmed with a filtered `pytest -q -rs` run: `test_invoke_with_all_valid_types` is marked “Purely for type checking”; `test_nested_tracing` is marked “This test times out in CI”; `test_langgraph_cloud_integration` is marked for manual LangSmith Deployment testing; and `test_delta_channel_benchmark` is marked for manual benchmark execution. The filtered run selected exactly these four and deselected 6,024 tests. No service skip was hidden in the full run.

The `ty check tests/test_type_checking.py` supplemental probe passes when pointed at the isolated CPython 3.12 environment. The nested tracing body was run against candidate and pinned-reference Python source; both fail in the same mock-call parse (`JSONDecodeError` while parsing `data`). The deployment body was also run directly against a local candidate API server, with both candidate and pinned-reference client source; both fail at the unchanged `async for remote_pregel.astream_events(...)` expression because the method returns a coroutine. The reconnect program timed out after closing the shared stream at cursor 0 against both candidate and pinned-reference SDK/API workers. These are recorded as unresolved upstream-baseline failures, not candidate passes. The complete delta benchmark passed across all ten InMemory and ten PostgreSQL scenarios (five channel/frequency cases at 100 and 500 turns each). An earlier memory-only attempt used a rejected passwordless URI and is not included in that result.

## Open gates

- The complete Rust projection is not implemented. The native inventory requires 190 Rust module projections, seven library manifests, one workspace manifest and one lockfile. The current native tree has ten `.rs` files and twelve relevant files total.
- The latest paired static native audit reports 903 differences, mostly missing projected owners and workspace/package manifests.
- Most LangGraph runtime owners still execute the upstream Python implementation. The passing core suite proves behavior for the current candidate and native channel slices; it does not establish native execution for every runtime test.
- The external core wheel builder is implemented and verified on CPython 3.11–3.14/Linux. Ordinary package build targets and source-install builds are not integrated yet; other distributions and platforms remain open.
- The package suites listed above are verified on the stated lanes, but full package and interpreter matrices are not complete. The SDK's 55 API integration tests and 22 of 24 SDK program assignments used the local in-memory development server; the two reconnect assignments timed out on both candidate and pinned-reference stacks. The licensed API Docker stack was unavailable without `LANGSMITH_API_KEY` or `LANGGRAPH_CLOUD_LICENSE_KEY`. The CLI suite used only the compatibility shim noted above. JavaScript, full conformance callback profiles and deployment lanes remain open. The service-enabled core suite was run on Python 3.12 for pair `85ae4e2325685a6a2b593df208bbfecf90bb222b`, not the current pair.
- API and repository identity are not signed off. Dynamic, downstream, platform-specific and native API probes remain open, as do most of the 23,717 assignable roadmap prompts.

## Next work

1. Integrate the paired build into the existing package build targets and verify a clean wheel installation with no environment-variable path.
2. Finish the remaining channel operations with one native call receipt per behavior slice.
3. Implement and verify the remaining state, scheduler, persistence, stream, SDK, CLI and deployment owners in track order.
4. Run each upstream test inventory row and interpreter/service lane, reconcile skipped and blocked cases, then repeat the exact API, layout and pairing audits. Most of the 23,717 assignable prompts remain open.
