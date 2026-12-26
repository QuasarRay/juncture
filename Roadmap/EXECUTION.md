# Execution record

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

Current candidate pair:

- Candidate: `85ae4e2325685a6a2b593df208bbfecf90bb222b`
- Native source: `099bd4bc9d26672de2d333d46941c6e9ff25305a`
- Candidate tree hash: `6c2bf3d4fbcf3e4b6c691c69aab2155aaba34f7b`
- Native tree: `59206d9851db9fee2038c4d046941d6384df2df6`
- Candidate tree: 714 paths, matching the pinned LangGraph path set.
- `Roadmap/identity.py` reports zero static candidate differences, including Python declarations and manifest tables.

## Verified

- The native source contains eight Rust channel projections plus the Rust `add_messages` merge and indexed-cache reducers, the LangGraph crate manifest and its lockfile. Rust formatting, tests, Clippy with warnings denied, documentation generation and an offline build pass. The crate has no Rust unit tests yet; behavior is checked through the Python boundary.
- `parity/pair.py` verifies the candidate's second-parent and `Native-Source` trailer, stages native source from the immutable commit, builds offline for a selected Python interpreter, and records the binary digest. A clean staged build, receipt verification and tampered-revision rejection pass.
- The current pair has a fresh verified CPython 3.12 build receipt. Its native artifact SHA-256 is `c204189530a6e3e2b2ae6f97f74b31bcd2eeb0b09567d2999cb70ef090cb5ecf`.
- An external process (PID `328287`) loaded artifact SHA-256 `cb735025dabdcaed0a0011ae4c63e96b2fc5ec6955254bb426e975f7dfd529f1`; Python profiling observed `last_value_update` and `last_value_get`. With no library path or adjacent payload, construction raises `ImportError`.
- `parity/wheels.py` built and validated CPython 3.11, 3.12, 3.13 and 3.14 wheels from the exact pair. Each wheel has an interpreter-specific `linux_x86_64` tag, the native payload beside the channel modules, and valid `RECORD` hashes. No-dependency installs for all four imported `LastValue` from the wheel and observed native calls with `JUNCTURE_NATIVE_LIBRARY` unset.

| Python | Wheel tag | Wheel SHA-256 |
| --- | --- | --- |
| 3.11 | `cp311-cp311-linux_x86_64` | `9a37ea36a4772ec97efefbb5d054b44f64c4f1ab965d7298bea0ebf33f3c0a85` |
| 3.12 | `cp312-cp312-linux_x86_64` | `80c0067aa43d0b81c118446b52bd0116b4f392285978a735edac297b76d5c4c9` |
| 3.13 | `cp313-cp313-linux_x86_64` | `0bfc6590bea1e7b2e5be33877c1da4f090e1ef333643012b14d2e646fb3a4689` |
| 3.14 | `cp314-cp314-linux_x86_64` | `da786d2569d8e2ae9809762e30cc0db70dddf82962a9b92cada3f43d454b4d7c` |
- Eighteen external native contract cases pass on all four final CPython wheels with `JUNCTURE_NATIVE_LIBRARY` unset. They cover the eight channel operations, native call observation, sentinel/value identity, preserved Python reducer exceptions, both message reducers (including indexed cache reuse, invalidation, duplicate IDs, removal and reset), and asynchronous callback-manager configuration and reuse.
- `get_async_callback_manager_for_config` now executes a Rust-owned merge/reuse operation. Python still creates LangSmith tracing metadata at the boundary. The contract checks tag order, configured and passed tags, reuse of the original manager, preserved metadata, and a native call for each invocation.
- The final paired wheels pass the staged config, indexed-message and message-state tests on all four interpreters: **47 passed on each**. The CPython 3.12 wheel also passes the full core suite with services disabled: **3,524 passed, 43 skipped, 354 warnings**; all 58 snapshots pass. `NO_DOCKER=true` was set.
- `parity/stage.py` stages committed tests and project metadata without the Python package source. The preceding pair also passed the full core suite on Python 3.11–3.14 with default pytest import mode, source shadowing excluded and `JUNCTURE_NATIVE_LIBRARY` unset: **3,524 passed, 43 skipped, 354 warnings on each interpreter**. Its 58 recorded snapshots passed on each run. The service-enabled core and downstream package results below are from that preceding pair.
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

On the current pair, the expanded service-enabled core suite passed on the exact CPython 3.12 wheel: **6,024 passed, 4 skipped, 587 warnings** in 557.77 seconds. Redis, PostgreSQL and the local API server were ready before the run; the disposable services used Redis 6 and pgvector/PostgreSQL 16. There were no failures. The four upstream-marked skips are detailed below.

The unchanged SDK cancellation, concurrency, extensions, helpers, lifecycle, messages, subgraphs, tools, update-state, values, and WebSocket programs passed both async and sync halves on Python 3.13 (S001–S012, S015–S024). Cancellation terminated without iterator errors and persisted `interrupted`; concurrency yielded distinct thread IDs and expected results; values produced the expected snapshots and final `['streamed', 'tool', 'asked', 'sub']` items; lifecycle observed an interrupt and completed the same expected final items after response; messages produced one `Hello, world!` stream in each mode; tools returned the expected `search` result; extensions observed five progress events in the required order; helpers returned the graph tree and reused the same projection object; subgraphs observed the expected one child on `deep_agent`; update-state changed the interrupted value to `patched`; WebSocket streams produced the expected snapshots and final items. The run imported the SDK from candidate `libs/sdk-py` and `langgraph.graph.message` from the matching CPython 3.13 wheel. S013–S014 remain open: the unchanged reconnect program timed out after dropping the shared stream at cursor 0 with both candidate and pinned-reference client/server processes; the sync half was not reached.

## Pytest skip reconciliation and supplemental probes

The four service-enabled core skips on the current pair were confirmed with a filtered `pytest -q -rs` run: `test_invoke_with_all_valid_types` is marked “Purely for type checking”; `test_nested_tracing` is marked “This test times out in CI”; `test_langgraph_cloud_integration` is marked for manual LangSmith Deployment testing; and `test_delta_channel_benchmark` is marked for manual benchmark execution. The filtered run selected exactly these four and deselected 6,024 tests. No service skip was hidden in the full run.

The `ty check tests/test_type_checking.py` supplemental probe passes when pointed at the isolated CPython 3.12 environment. The nested tracing body was run against candidate and pinned-reference Python source; both fail in the same mock-call parse (`JSONDecodeError` while parsing `data`). The deployment body was also run directly against a local candidate API server, with both candidate and pinned-reference client source; both fail at the unchanged `async for remote_pregel.astream_events(...)` expression because the method returns a coroutine. The reconnect program timed out after closing the shared stream at cursor 0 against both candidate and pinned-reference SDK/API workers. These are recorded as unresolved upstream-baseline failures, not candidate passes. The complete delta benchmark passed across all ten InMemory and ten PostgreSQL scenarios (five channel/frequency cases at 100 and 500 turns each). An earlier memory-only attempt used a rejected passwordless URI and is not included in that result.

## Open gates

- The complete Rust projection is not implemented. The native inventory requires 190 Rust module projections, seven library manifests, one workspace manifest and one lockfile. The current native tree has ten `.rs` files and twelve relevant files total.
- The latest paired static native audit reports 903 differences, mostly missing projected owners and workspace/package manifests.
- Most LangGraph runtime owners still execute the upstream Python implementation. The passing core suite proves behavior for the current candidate and native channel slices; it does not establish native execution for every runtime test.
- The external core wheel builder is implemented and verified on CPython 3.11–3.14/Linux. Ordinary package build targets and source-install builds are not integrated yet; other distributions and platforms remain open.
- The package suites listed above are verified on the stated lanes, but full package and interpreter matrices are not complete. The SDK's 55 API integration tests and 22 of 24 SDK program assignments used the local in-memory development server; the two reconnect assignments timed out on both candidate and pinned-reference stacks. The licensed API Docker stack was unavailable without `LANGSMITH_API_KEY` or `LANGGRAPH_CLOUD_LICENSE_KEY`. The CLI suite used only the compatibility shim noted above. JavaScript, full conformance callback profiles and deployment lanes remain open. The service-enabled core suite has been run only on Python 3.12; its four unchanged skips are accounted for above.
- API and repository identity are not signed off. Dynamic, downstream, platform-specific and native API probes remain open, as do most of the 23,717 assignable roadmap prompts.

## Next work

1. Integrate the paired build into the existing package build targets and verify a clean wheel installation with no environment-variable path.
2. Finish the remaining channel operations with one native call receipt per behavior slice.
3. Implement and verify the remaining state, scheduler, persistence, stream, SDK, CLI and deployment owners in track order.
4. Run each upstream test inventory row and interpreter/service lane, reconcile skipped and blocked cases, then repeat the exact API, layout and pairing audits. Most of the 23,717 assignable prompts remain open.
