# Execution record

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

The requested full test, API and repository parity goal is **not complete**. This record separates evidence for the latest exact pair from earlier results and lists the remaining gates.

The latest exact pair's focused and refreshed core evidence is in [evidence/a54a1363](evidence/a54a1363/README.md). The earlier transcript pairs' broader service, package and conformance evidence remains indexed under [evidence/d99830b1](evidence/d99830b1/README.md), [evidence/f8c56633](evidence/f8c56633/README.md), [evidence/63620c24](evidence/63620c24/README.md), [evidence/47889465](evidence/47889465/README.md), [evidence/ec5179fd](evidence/ec5179fd/README.md), [evidence/3920568](evidence/3920568/README.md), [evidence/6274aad](evidence/6274aad/README.md) and [evidence/f460b719](evidence/f460b719/README.md).

## Current exact candidate/native pair

- Candidate: `a54a1363c457242158964c80a4797cb3bb3dc5ae`
- Native source: `bb495d8a884e7907d54e9ae7906a52d1434c7eaa`
- Candidate tree: `948cd318361468ef35898a373b2c65acd83809d1`
- Native tree: `b75631da34bed674a99c747af517c63ab0358c60`
- `TranscriptChannel.update` keeps its Python signature and delegates the stored-prefix and later-entry fork decision to the paired Rust `transcript_fork_plan` operation. Python still creates UUIDs and applies the returned state changes.
- Candidate static comparison reports zero differences. `parity/pair.py inspect` and four immutable build receipts verify the candidate/native link for CPython 3.11–3.14.
- The native projection audit still reports 900 static differences. Full source/layout and Rust API projection are not complete.

## Verified on the current pair

- The upstream `test_channels_transcript.py` and `test_pregel_transcript.py` pass on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10: **370 passed** on each interpreter.
- The native contract suite passes on the same four interpreters: **28 passed** on each. It observes native fork planning and verifies the first edit forks the stored prefix once while a later edit stays on that fork.
- The full no-service `langgraph` core suite passes on each of CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing and zero failures or errors. The four-worker runs use a 30-second faulthandler guard that never fired. JUnit reports: [3.11](evidence/a54a1363/core-nodocker-cp311-diagnostic.xml), [3.12](evidence/a54a1363/core-nodocker-cp312-xdist.xml), [3.13](evidence/a54a1363/core-nodocker-cp313-xdist.xml), [3.14](evidence/a54a1363/core-nodocker-cp314-xdist.xml).
- The full service-enabled `langgraph` core suite passes on CPython 3.12.16 with Redis 7, PostgreSQL 16 and local `langgraph-api==0.20.1`: **6,024 passed, 4 skipped, 591 warnings**, all 58 snapshots passing and zero failures or errors. The clean four-worker rerun uses workspace-backed temporary files. The initial run had six `/tmp` disk exhaustion failures; those tests pass in the clean rerun. Reports: [clean service run](evidence/a54a1363/core-service-cp312-xdist.xml), [disk-full diagnostic](evidence/a54a1363/core-service-cp312-xdist-diskfull.xml).
- The full `langgraph-prebuilt` suite passes on CPython 3.12.16 with the paired native extension, candidate packages and PostgreSQL 16: **461 passed**, 202 warnings, all 16 snapshots passing and zero failures or errors. JUnit: [prebuilt](evidence/a54a1363/prebuilt-cp312.xml).
- The full `langgraph-checkpoint` suite passes on CPython 3.12.16 with Redis 7: **303 passed**, one warning and zero skips, failures or errors. The three invalid-host behavior cases all completed. JUnit: [checkpoint](evidence/a54a1363/checkpoint-cp312.xml).
- The full `langgraph-checkpoint-sqlite` suite passes on CPython 3.12.16: **197 passed**, 18 warnings and zero skips, failures or errors. The async TTL refresh test passed on its second attempt after one timing-sensitive retry. JUnit: [SQLite checkpoint](evidence/a54a1363/checkpoint-sqlite-cp312.xml).
- The full `langgraph-checkpoint-postgres` suite passes on CPython 3.12.16 with pgvector/PostgreSQL 15: **436 passed**, six warnings and zero skips, failures or errors. JUnit: [PostgreSQL 15](evidence/a54a1363/checkpoint-postgres15-cp312.xml).
- The full `langgraph-checkpoint-postgres` suite passes on CPython 3.12.16 with pgvector/PostgreSQL 16.16: **436 passed**, six warnings and zero skips, failures or errors. JUnit: [PostgreSQL 16](evidence/a54a1363/checkpoint-postgres16-cp312.xml).
- The `langgraph-sdk` normal lane passes on CPython 3.12.16: **711 passed, 55 deselected**, one warning and zero failures or errors. JUnit: [SDK normal](evidence/a54a1363/sdk-normal-cp312.xml).
- The `langgraph-sdk` integration lane passes all **55 tests** against the local API with all four integration graphs registered: six warnings, zero skips or failures. JUnit: [SDK integration](evidence/a54a1363/sdk-integration-cp312.xml).
- The full `langgraph-cli` unit suite passes on CPython 3.12.16: **779 passed**, 548 warnings and zero skips, failures or errors. The run exposed the installed Docker CLI and used a Compose version-probe shim; no deployment was run. JUnit: [CLI unit](evidence/a54a1363/cli-unit-cp312.xml).
- The `langgraph-cli` template integration suite passes on CPython 3.12.16: **5 passed**, zero failures or errors. JUnit: [CLI templates](evidence/a54a1363/cli-template-integration-cp312.xml).
- The `langgraph-checkpoint-conformance` wrapper suite passes on CPython 3.12.16: **1 passed**, one warning and zero failures or errors. JUnit: [conformance wrapper](evidence/a54a1363/checkpoint-conformance-cp312.xml).
- The product checkpoint conformance matrix on CPython 3.12.16 reconciles **343 callbacks per side** across memory, SQLite, PostgreSQL 15.20 and PostgreSQL 16.16. Reports: [current-pair conformance](evidence/a54a1363/product-conformance/README.md). This exercises Python savers and does not prove native Rust execution; the extended test-only profile remains open.
- SDK example programs S001–S024 pass for **22 of 24** sync/async halves against the local four-graph in-memory API. S013 and S014 both hang after their stream-close step: async timed out at 60 seconds after cursor 3; the separate sync diagnostic timed out after cursor 0. Full evidence: [SDK programs](evidence/a54a1363/sdk-programs/README.md). The separate 55-test SDK integration pytest lane passes and does not close these direct program checks. The production-shaped Postgres+Redis API stack was not run: its licensed image needs `LANGSMITH_API_KEY` or `LANGGRAPH_CLOUD_LICENSE_KEY`, and neither credential is present.
- Rust formatting and Clippy with warnings denied pass. The workspace test target passes with zero Rust unit tests; the no-dependency documentation build passes. Four interpreter-specific paired build receipts and all focused/core reports are indexed in [current-pair evidence](evidence/a54a1363/README.md).
- The other downstream distribution suites and remaining service/platform lanes have not yet been rerun on this pair. Their earlier passing results remain useful history, not current-pair evidence. The extended Rust-backed conformance fixture, SDK reconnect programs S013–S014, CLI Compose deployment workflow and licensed deployment tests remain open. J001–J002 remain open because pinned Yarn dependency installation hit an npm registry connection reset; the native workspace has only a PyO3 `cdylib` and no Node/N-API or WebAssembly binding. The product checkpoint matrix is Python-only. `cargo test` currently discovers zero Rust tests. The native projection audit reports 900 static differences, so API and repository-layout identity is incomplete. `libs/sdk-js` in the reference clone is a README pointer with no separate JavaScript SDK source or tests.

## Previous exact candidate/native pair (transcript put acknowledgement)

- Candidate: `d99830b186e5e8b108c45a51324cced2e1aefbed`
- Native source: `8f7ada4083b0e1570a7c08c2b40f8035e0ae1b9a`
- Candidate tree: `b4822771ed427187568d96023b81c335a280d196`
- Native tree: `f6ee4d200e42e233e5a06b51f6d9a45dcf03bcf6`
- That pair routed `TranscriptChannel.after_put` to native pointer validation and commit acknowledgement. Its native contract suite passed 27 tests, transcript-focused suite passed 370 tests, and no-service core passed 3,524 tests with 43 skips on CPython 3.11–3.14. Evidence is in [evidence/d99830b1](evidence/d99830b1/README.md).

## Previous exact candidate/native pair (transcript comparison)

- Candidate: `f8c56633e2d079cd4aa65af2e1bdf6245705ba16`
- Native source: `2f2dbd16cb2cb9ea75cf69b127203951b41a9329`
- Candidate tree: `782fa3cc121d7305aa3d9c6b04c668321e822e0e`
- Native tree: `fbd1a2d929bdbad202de0c18e5849093ac5d3210`
- That pair routed `TranscriptChannel._differs` to native message comparison. Its native contract suite passed 26 tests, transcript-focused suite passed 370 tests, and no-service core passed 3,524 tests with 43 skips on CPython 3.11–3.14. Evidence is in [evidence/f8c56633](evidence/f8c56633/README.md).

## Previous exact candidate/native pair (transcript recording)

- Candidate: `63620c243cf10b1d6a7efec63857d0a30931fed8`
- Native source: `ef36a856b6e128d16267bbc457f8d66eb5488118`
- Candidate tree: `5957751e5ea3150f74c633782245e3a322a29e51`
- Native tree: `4b35859e095c24def9a2c2efae6a951304c1d3d2`
- That pair routed `TranscriptChannel._record` to native copy-index updates. Its native contract suite passed 25 tests, transcript-focused suite passed 370 tests, and no-service core passed 3,524 tests with 43 skips on CPython 3.11–3.14. Evidence is in [evidence/63620c24](evidence/63620c24/README.md).

## Preceding exact candidate/native pair (transcript copy lookup)

- Candidate: `4788946577c8839667973ad62f21c3f31b095de4`
- Native source: `fa107cd7d52a6ba5177817df14b64131bd53ed37`
- Candidate tree: `b2dd3cac7233642da5bb60f21405553e6c617a0f`
- Native tree: `d9facbea25478649ea213bef6c1ad0184df8442e`
- That pair keeps the upstream `transcript.py` path and `_recorded` signature while routing identity-keyed saved-copy lookup to Rust. Its broad service, package and conformance evidence is indexed in [evidence/47889465](evidence/47889465/README.md).

## Earlier exact candidate/native pair (transcript write dispatch)

- Candidate: `ec5179fd9c531790e8209556bcfd31250415d454`
- Native source: `6070db08d1497f83f4eb1c3bb4c8bc90324413b4`
- Candidate tree: `a19553efa4bdde51e8af6725e05979533499f5bf`
- Native tree: `6c70ba6c26c03e4b52573f5c8b83ec2ab8be0ff4`
- This pair routes `TranscriptChannel._written` to the native `transcript_written` operation. It passed the focused transcript and native contract suites on CPython 3.11–3.14 and the full no-service core suite on CPython 3.11–3.14. Its reports are in [evidence/ec5179fd](evidence/ec5179fd/README.md).

## Earlier exact candidate/native pair (broad suite evidence)

- Candidate: `3920568a9618cb3cbe647a03405ce4002cdb0c1c`
- Native source: `b09ca7762268cd8c46fad602f221d76008a8f067`
- Candidate tree: `6f2bdb08c595596c128c07fd058e5bdef6e94b95`
- Native tree: `ef02edf5ad242f538ae716e7f22e009b86be267d`
- This pair retains the 714-path LangGraph layout and had zero static candidate differences. Its native source audit reported 900 static differences.

## Verified on the earlier pair (3920568)

- The unchanged upstream `test_channels.py`, `test_channels_transcript.py` and `test_pregel_transcript.py` pass on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10: **409 passed** on each interpreter.
- The native contract suite passes on all four interpreters: **22 passed** on each. Its profile assertions observe calls to both Rust transcript entry points.
- The full no-service `langgraph` core suite passes on CPython 3.12.16: **3,524 passed, 43 skipped, 354 warnings**, all 58 snapshots passing, and zero JUnit failures or errors.
- The full no-service `langgraph` core suite passes on CPython 3.11.18 with four pytest workers: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing, and zero failures or errors. The sequential run stalled in a strict-resume thread-pool case after 3,036 passes, so the complete inventory was rerun with four workers. JUnit: [core-nodocker-cp311.xml](evidence/3920568/core-nodocker-cp311.xml).
- The full no-service `langgraph` core suite passes on CPython 3.13.18 with four pytest workers: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing, and zero failures or errors. JUnit: [core-nodocker-cp313.xml](evidence/3920568/core-nodocker-cp313.xml).
- The full no-service `langgraph` core suite passes on CPython 3.14.10 with four pytest workers: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing, and zero failures or errors. JUnit: [core-nodocker-cp314.xml](evidence/3920568/core-nodocker-cp314.xml).
- The full service-enabled `langgraph` core suite passes on CPython 3.12.16 with Redis 7, PostgreSQL 16 and local `langgraph-api==0.20.1`: **6,024 passed, 4 skipped, 587 warnings**, all 58 snapshots passing, and zero JUnit failures or errors.
- The full `langgraph-prebuilt` suite passes on CPython 3.12.16 with the paired native extension and temporary Redis 7 and PostgreSQL 16 services: **461 passed**, 202 warnings, all 16 snapshots passing, and zero JUnit failures or errors. JUnit: [prebuilt-full-cp312.xml](evidence/3920568/prebuilt-full-cp312.xml).
- The full `langgraph-checkpoint-sqlite` suite passes on CPython 3.12.16 with candidate core, checkpoint, SDK and conformance packages on the import path: **197 passed**, zero skips, failures or errors, and 18 warnings. `test_ttl_refresh` passed on retry after a timing-sensitive first attempt. JUnit: [checkpoint-sqlite-full-cp312.xml](evidence/3920568/checkpoint-sqlite-full-cp312.xml).
- The full `langgraph-checkpoint` suite passes on CPython 3.12.16 with disposable Redis 7: **303 passed**, zero skips, failures or errors, and one warning. All three invalid-host negative cases ran. JUnit: [checkpoint-full-cp312.xml](evidence/3920568/checkpoint-full-cp312.xml).
- The full `langgraph-checkpoint-postgres` suite passes on CPython 3.12.16 with pgvector/PostgreSQL 15.20 and 16.16: **436 passed per database version**, zero skips, failures or errors, and six deprecation warnings per run. All three delta-chain variants pass on both. Reports: [PostgreSQL 15](evidence/3920568/checkpoint-postgres15-full-cp312.xml), [PostgreSQL 16](evidence/3920568/checkpoint-postgres16-full-cp312.xml).
- The `langgraph-sdk` normal lane passes on CPython 3.12.16: **711 passed, 55 deselected**, and one warning. The integration lane passes all **55 tests** against local `langgraph-api==0.20.1` with candidate core loaded, with six deprecation warnings. Reports: [normal](evidence/3920568/sdk-normal-cp312.xml), [integration](evidence/3920568/sdk-integration-cp312.xml).
- On the preceding pair, supplemental SDK reconnect programs S013–S014 remain open. Both unchanged halves stalled at `thread.output` for more than 60 seconds with the candidate core first on the API worker import path. A one-off lifecycle-aware responder completed the recovery path in both modes, but that does not count the unchanged programs as passing. See [preceding-pair reconnect evidence](evidence/3920568/sdk-reconnect-s013-s014.md).
- The full `langgraph-cli` unit suite passes on CPython 3.12.16: **779 passed**, 549 warnings. Its template integration suite passes **5 tests**, with one warning. The unit suite used a temporary `docker-compose --version --short` capability shim returning 2.27.0; no Compose deployment was run. Reports: [unit](evidence/3920568/cli-unit-cp312.xml), [templates](evidence/3920568/cli-template-integration-cp312.xml).
- The `langgraph-checkpoint-conformance` package self-test passes on CPython 3.12.16: **1 passed**, one warning. The separate `--all` product callback matrix matched 343 callbacks per side; it exercises Python saver implementations. JUnit: [checkpoint-conformance-cp312.xml](evidence/3920568/checkpoint-conformance-cp312.xml); product reports: [conformance README](evidence/3920568/product-conformance/README.md).
- Extended conformance baseline probes match candidate and pinned oracle on memory (**23 rows**), SQLite (**74 rows**), PostgreSQL 15.20 (**66 rows**) and PostgreSQL 16.16 (**66 rows**). C426 fails identically on both sides and both PostgreSQL versions; the PostgreSQL baseline probes are therefore incomplete. These are baseline-only probes, not passes of the separate extended Rust-backed fixture. Reports: [extended baseline README](evidence/3920568/extended-baseline/README.md).
- The checkpoint product conformance matrix matches the pinned oracle: **343 callbacks per side** for memory, SQLite, PostgreSQL 15.20 and PostgreSQL 16.16. This validates Python saver behavior, not native Rust execution. Reports: [current pair conformance](evidence/3920568/product-conformance/README.md).
- Rust formatting, workspace tests, Clippy with warnings denied and documentation build pass. Cargo reports zero Rust unit tests. Ruff and `ty check` pass for the changed Python module.
- Evidence and interpreter receipts for the preceding pair: [3920568 reports](evidence/3920568/README.md).

## Older exact candidate/native pair (four-interpreter core evidence)

- Candidate: `6274aad01f8c4b4f3ccdb9f3bd6694efdf5bf1bd`
- Native source: `6795ac84e797d51684c9db0bde32d7a8c6c658b4`
- Candidate tree: `40e8c8f6aaf286c56d5db9542a083a88d2ce781b`
- Native tree: `20b205ac2488f5f118e397cf44c978b47c7a6953`
- Its full no-service core suite passes on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10: each run has **3,524 passed, 43 skipped, 354 warnings**, with all 58 snapshots passing.
- The focused channel and Pregel transcript suite passes **409 tests** on CPython 3.12.16; its native contract suite passes **21 tests**.
- Evidence is retained in [the 6274aad reports](evidence/6274aad/README.md). These results predate the current pair's additional in-place scan.

## Earlier exact candidate/native pair (broader suite evidence)

- Candidate: `f460b71977b32d493cbddf42359b6224d20f1764`
- Native source: `33becdcdadde9e084e8f41ec4b818be6bc6330db`
- Candidate tree: `a48fb7e0455f911698b7327bc99f1c6ebe5abedf`
- Native tree: `3f3e0d326c64b2f3184619ccddfafdc2583cd30e`
- The candidate tree has 714 paths and `Roadmap/identity.py --rev f460b71977b32d493cbddf42359b6224d20f1764` reports zero static candidate differences against the pinned LangGraph tree.
- `parity/pair.py inspect` confirms the candidate's second parent and `Native-Source` trailer both identify the native commit above.
- The paired native audit reports **901 static differences**. The root Cargo workspace and lockfile are in place, but the Rust projection and six package manifests are incomplete.

## Verified on the preceding pair

- `parity/pair.py build` staged the root workspace and exact `libs/langgraph` input, built offline for CPython 3.12.16 and verified its receipt. The native payload SHA-256 is `313e3f83c42d876672ebddc188c88c8d338a65812188dba10d5b5dbc054e5af6`.
- With that payload loaded, the 20 native-contract cases pass; the unchanged upstream `tests/test_channels.py` passes **39 tests**; and the full no-service `langgraph` core selection passes **3,524 tests, 43 skipped, 354 warnings**, with all 58 snapshots passing. JUnit records 3,567 outcomes, zero failures and zero errors.
- The full no-service `langgraph` core selection also passes on CPython 3.11.18, 3.13.18 and 3.14.10 on this exact pair: **3,524 passed, 43 skipped, 354 warnings** and all 58 snapshots on each interpreter. Each native build receipt was verified against this candidate/native pair.
- With Redis 7, PostgreSQL 16 and the staged example API at `127.0.0.1:2024` running, the full `langgraph` core selection passes **6,024 tests, 4 skipped, 587 warnings** in 644 seconds with the native payload loaded. All 58 snapshots passed, and JUnit records zero failures and errors. The four skips are the manual benchmark, licensed deployment, CI-timeout tracing case and type-check-only case.
- The full upstream `langgraph-prebuilt` suite passes on this preceding pair with the native payload loaded and disposable Redis 7 and PostgreSQL 16 services: **461 passed**, 202 warnings, all 16 snapshots passed, zero failures or errors in 22.75 seconds. Its JUnit report is indexed in the f460b719 evidence directory.
- The full upstream `langgraph-checkpoint-sqlite` suite passes on this preceding pair with the native payload loaded and candidate core, checkpoint and SDK packages on the import path: **197 passed**, zero skips, failures or errors, 19 warnings in 49.80 seconds. The TTL refresh case passed on retry after one timing-sensitive initial failure; its JUnit report is indexed in f460b719 evidence.
- The full upstream `langgraph-checkpoint` suite passes on this preceding pair with the native payload loaded and disposable Redis 7: **303 passed**, zero skips, failures or errors, one warning in 191.12 seconds. All three intentional invalid-host cases ran; the JUnit report is indexed in f460b719 evidence.
- The full upstream `langgraph-checkpoint-postgres` suite passes on both supported database versions with the native payload loaded: PostgreSQL 15.20 and PostgreSQL 16.16 each pass **436 tests**, zero skips, failures or errors, six warnings. The two JUnit reports are indexed separately in f460b719 evidence.
- The upstream `langgraph-checkpoint-conformance` package self-test passes on this exact pair (**1 passed**, one warning). It exercises the memory-saver pytest wrapper; the complete profile and extended-fixture matrix remains open.
- The product `--all` alias passed all four CPython 3.12.16 profiles on candidate `f460b719` and the pinned LangGraph tree: memory **120**, SQLite **69**, PostgreSQL 15.20 **77** and PostgreSQL 16.16 **77** callbacks per side. The comparator reconciled the exact inventory, events, capabilities, module owners, database metadata and source identities for all **343 callbacks** per side. Evidence is indexed in the [memory](evidence/f460b719/product-all-memory/README.md), [SQLite](evidence/f460b719/product-all-sqlite/README.md), [PostgreSQL 15](evidence/f460b719/product-all-postgres15/README.md) and [PostgreSQL 16](evidence/f460b719/product-all-postgres16/README.md) profiles.
- The control comparator regression suite passes **8 tests**, and Ruff passes for the changed conformance helpers. The aggregate baseline runner invoked all **163 unique extended C rows** on both candidate and pinned oracle, with PostgreSQL repeated on 15.20 and 16.16. Every per-ID outcome matched. The PostgreSQL baseline has one assertion failure on C426 (`expected invalid, got None`); memory and SQLite have no unexpected failures. These are product probes only: all comparisons explicitly record `extended_profile_passed: false`, and each extended-profile command exits nonzero. Reports are indexed in [extended-baseline](evidence/f460b719/extended-baseline/README.md).
- The upstream `langgraph-sdk` normal lane passes **711 tests** with 55 integration cases deselected and one warning. The API integration lane passes **55 tests**, six warnings, zero skips or failures against the four local graph fixtures on `langgraph-api==0.20.1`.
- Of the 24 supplemental SDK program assignments, the 22 non-reconnect halves pass. S013 and S014 still exceed 60 seconds after closing the shared stream at cursor 16 and cursor 0; the prior-pair run also timed out on both candidate and pinned reference. Logs are indexed in f460b719 evidence.
- The upstream `langgraph-cli` unit suite passes **779 tests** and its template integration suite passes **5 tests**. The unit run used a temporary `docker-compose --version --short` shim reporting 2.27.0 because the separate executable is absent; no Compose deployment was run.
- The missing-payload probe fails closed with `ImportError: Juncture native extension is not installed`.
- The native workspace passes `cargo metadata --locked`, `cargo fmt --all -- --check`, Clippy with warnings denied and `cargo doc --workspace --no-deps --locked`. `cargo test --workspace --all-targets --locked` passes with **0 Rust unit tests**; behavioral coverage for this slice comes from the native-contract and upstream pytest runs.
- The control harness regressions pass **7 tests** across the archive boundary and conformance comparator probes. Ruff format/check passes for the changed pairing helper.

## Evidence on the preceding pair

The reports below were collected on candidate `24ac63ef053792a1d5f285f1384807ae4992d7e9` and native source `5fe9b1a6c926e382b899cd93a12bd3683d647a50`. They are older than both exact pairs above and do not close any current-pair gate. Keep their source identities visible when using those results.

- `parity/pair.py` stages the immutable native commit, builds offline for a selected interpreter and records both Git identities and the binary digest. Receipt verification and tampered-revision rejection were also exercised.
- `parity/wheels.py` built and validated Linux wheels for CPython 3.11–3.14. Each wheel has an interpreter-specific tag, an adjacent native payload and valid `RECORD` hashes. No-dependency installs load the native payload with `JUNCTURE_NATIVE_LIBRARY` unset.

| Python | Wheel SHA-256 | Native artifact SHA-256 |
| --- | --- | --- |
| 3.11 | `a87e4d94b2c2166f3650c4130dbf2cbeadd2b6e03160f0165d02aef740118a7d` | `380d66e4fa411a55b2842d056633d93579aa66595350635ed10d46a5706b2197` |
| 3.12 | `5fa59e4eb58d66cd347ef8db42052fb6587b138f998e925d70ed822819c61ed8` | `882a7c25a35d39d40beda80c4a874b79901e972a8221fa98d56663efc09d53c0` |
| 3.13 | `4cc86a9e9ae100725c5b0ed8d01d790622a25a2b0ec4cd91e33bbe597649da86` | `cac69f52dc4d9a1b9dcb393994fe6d6e4171a2d65177cae9ed057c550493db3a` |
| 3.14 | `26783181287c9d29c5c4bfc2d24bc99847d73f86390ac63e05fae0910cc1c48e` | `88242f17a15af66df4c12d41fda10b1c511eae6555ab98505755f89e33a9af69` |

- **20 external native contract cases pass on each of CPython 3.11, 3.12, 3.13 and 3.14.** The current CPython 3.12 wheel was rerun from an isolated environment: 20 passed, 1 warning. The contracts cover channel operations, native call observation, sentinel and value identity, Python reducer exceptions, both message reducers, callback-manager configuration and the overwrite decoder.
- The overwrite decoder recognizes the `Overwrite` dataclass and both supported dictionary encodings. The Python wrapper uses the extension when loaded and retains the Python fallback when it is absent. DeltaChannel uses the same Rust decoder. The external contract checks native calls for these paths.
- The staged config, indexed-message and message-state selection passes on all four interpreters: **47 passed per interpreter**.
- The focused preceding-pair core selection on CPython 3.12 passes **961 tests**, with 170 warnings and all 58 snapshots passing. It covers channels, indexed messages, delta overwrite and failure handling, large cases and Pregel sync/async behavior.
- The preceding-pair core no-service selection passes on CPython 3.11, 3.12, 3.13 and 3.14: **3,524 passed, 43 skipped, 354 warnings per interpreter**, with all 58 snapshots passing. It collects 3,566 items; the JUnit report counts 3,567 outcomes because `NO_DOCKER=true` skips the `test_remote_graph.py` module during collection, and the other 42 skips are collected cases. This is the smoke selection, not the complete core lane.
- With Redis 7, PostgreSQL 16 and the staged matching example app running, the preceding pair passes the full core selection on CPython 3.12: **6,024 passed, 4 skipped, 587 warnings**, with all 58 snapshots passing in 616 seconds. JUnit records 6,028 items, zero failures and zero errors. `JUNCTURE_NATIVE_LIBRARY` was unset.
- The preceding pair also passes the full staged `langgraph-prebuilt` suite on CPython 3.12: **461 passed**, 203 warnings and all 16 snapshots passing.
- The preceding pair passes the staged `langgraph-checkpoint` suite against local Redis 7: **303 passed**, 1 warning. The three invalid-host negative cases took 47–96 seconds each in this direct run; no host remapping was used.
- The preceding pair passes `langgraph-checkpoint-sqlite`: **197 passed**, 18 warnings and 1 successful retry. The retry plugin's first attempt of `test_ttl_refresh` failed its time-sensitive assertion; its second attempt passed.
- The preceding pair passes `langgraph-checkpoint-postgres` against local pgvector/PostgreSQL 16: **436 passed**, 7 warnings.
- The preceding pair also passes `langgraph-checkpoint-postgres` against local pgvector/PostgreSQL 15: **436 passed**, 7 warnings. Both supported database-version lanes are now green.
- The preceding pair passes the staged checkpoint-conformance pytest wrapper: **1 passed**, 1 warning. This wrapper does not close cross-interpreter product runs or the extended callback profile matrix.
- The control checkout now has an external conformance runner and a separate oracle/candidate comparator. On CPython 3.12, distinct processes ran LangGraph at the pinned reference and Juncture at the candidate for memory, SQLite, PostgreSQL 15 and PostgreSQL 16. The four product profiles passed **343/343 expected callbacks per side** (120 memory, 69 SQLite, 77 PostgreSQL 15, 77 PostgreSQL 16). Exact reconciliation against `Roadmap/inventory/other.tsv` found no missing, duplicate or extra callbacks; normalized module owners, database metadata, capability reports and callback events matched. The PostgreSQL reports record server versions 150020 and 160016. Four negative probes reject missing or duplicate callbacks, a missing required override and an added unsupported override. This is Python saver evidence, not proof of native execution.
- The preceding pair passes the M01 `ty check tests/test_type_checking.py` probe when pointed at the isolated CPython 3.12 environment.
- The preceding pair's M04 direct delta benchmark completed all **20 scenarios**: ten in-memory and ten PostgreSQL cases across the 100-turn and 500-turn settings. PostgreSQL used the local PostgreSQL 15 service. This is separate from the benchmark's skipped pytest item.
- The preceding pair passes the full staged `langgraph-cli` unit and template suites: **779 unit tests and 5 template tests passed**. Unit tests emitted 545 warnings; template tests emitted 1. The unit lane used the documented `docker-compose --version --short` shim (2.27.0); no Compose deployment was exercised.
- The preceding pair passes the staged `langgraph-sdk` normal lane: **711 passed, 55 deselected, 2 warnings**. With the four pinned integration graphs running in the local in-memory API (`langgraph-api==0.20.1`), the integration lane passes **55 tests**, with 7 warnings. The graph dependencies resolved to `langchain==1.7.1` and `deepagents==0.7.56` for this local run.
- On the preceding pair, **22 of 24** SDK integration program assignments passed: all non-reconnect async and sync halves (S001–S012, S015–S024). S013 (`run_async`) and S014 (`run_sync`) each timed out at the 60-second guard during reconnect; both remain open. The in-memory API used the four pinned graphs and candidate core wheel.
- On the paired native crate, `cargo fmt --check`, `cargo test --all-targets` and Clippy with warnings denied pass. Cargo reports zero Rust unit tests. `cargo doc --no-deps` passes with rustdoc warnings denied. `cargo test --doc` is unsupported because this crate has only a `cdylib` target and no library test target.
- Roadmap checks pass: nine identity-regression tests, and `guide.py check --render` validates 23,717 prompts, 3,359 pytest definitions, four-interpreter collection counts, source mappings, packs and links.

## Results on the previous pair

The results below were run on candidate `666e71d9b806a2fe1fd51ab4b0da6127beee0ff8`, not the latest pair. They are useful prior evidence but do not close current-pair matrix rows.

- The core no-service selection passed on CPython 3.11, 3.12, 3.13 and 3.14: **3,524 passed, 43 skipped, 354 warnings per interpreter**, with all 58 snapshots passing.

| Suite | Previous-pair result | Environment / boundary |
| --- | --- | --- |
| `langgraph-checkpoint` | 303 passed, 1 warning | Local Redis 7; process-scoped test fixture mapping avoided a slow lookup of the intentionally invalid host |
| `langgraph-checkpoint-postgres` | 436 passed, 7 warnings | Local pgvector/PostgreSQL 16 |
| `langgraph-checkpoint-sqlite` | 197 passed, 17 warnings | Local SQLite; retry plugin enabled |
| `langgraph-checkpoint-conformance` pytest package | 1 passed | Wrapper only; full callback profile matrix remains open |
| `langgraph-prebuilt` | 269 passed, 147 warnings | CPython 3.12; this is the recorded smoke selection, not the 461-item full inventory |
| `langgraph-cli` | 784 passed, 545 warnings | Temporary `docker-compose --version --short` shim returned 2.27.0; no Compose deployment was exercised |
| `langgraph-sdk` normal lane | 711 passed, 55 deselected, 2 warnings | Integration cases excluded |
| `langgraph-sdk` integration lane | 55 passed, 7 warnings | In-memory local API server loaded the pinned integration config and four test graphs |

On previous pair `666e71d`, the 22 non-reconnect SDK program assignments passed on Python 3.13. S013–S014 timed out after dropping the shared stream at cursor 0 with both candidate and pinned-reference client/server processes. On preceding pair 24ac both reconnect halves independently timed out at 60 seconds. JavaScript and deployment workflow lanes remain open.

## Historical skip and supplemental evidence

- The preceding-pair service run's four skips are `test_delta_channel_benchmark` (manual benchmark), `test_langgraph_cloud_integration` (manual LangSmith Deployment), `test_nested_tracing` (CI timeout) and `test_invoke_with_all_valid_types` (type-check-only). The JUnit report contains exactly these four skips, with zero failures or errors.
- The skip filter that originally identified these reasons was collected against preceding pair `85ae4e2325685a6a2b593df208bbfecf90bb222b` and selected the same four items while deselecting 6,024. The previous-pair supplemental probes below remain historical evidence.
- The nested tracing test body failed on both candidate and reference at the same mock-call parse (`JSONDecodeError`). The deployment test body failed on both sides at the unchanged `async for` over a coroutine. The reconnect program timed out on both candidate and reference. These are upstream-baseline observations, not passes.
- An earlier memory-only benchmark attempt used a rejected passwordless URI and is excluded; the last recorded 20-scenario M04 run is recorded above.

## Open gates

- The complete Rust projection is not implemented. The inventory requires 190 Rust module projections, seven library manifests, one workspace manifest and one lockfile. The current native tree has eleven `.rs` files and fourteen relevant files total.
- The current paired native audit reports 900 static differences, mostly missing projected owners and workspace/package manifests. Although the Python candidate statically matches all 714 reference paths and declarations, repository identity is not complete until the native source projection and required root files match too.
- Most runtime owners still execute the Python implementation. Passing the listed tests does not establish native execution for every runtime test or public API.
- On the current pair `a54a1363`, the transcript-focused, native-contract and full no-service core lanes are verified on CPython 3.11–3.14. On earlier pairs, the service-enabled core suite and downstream `langgraph-prebuilt`, checkpoint, SDK and CLI lanes are verified on CPython 3.12, with PostgreSQL 15 and 16 covered. Those suites still need current-pair evidence, along with remaining workflow and platform lanes. Across the project, the isolated Rust-backed extended fixture and remaining C rows, SDK reconnect, CLI Compose deployment workflow, licensed deployment tests and cross-platform wheel tests remain open. The four baseline probes do not count as extended passes. The pinned `libs/sdk-js` subtree contains only a README redirect to the separate LangGraph.js project; that external repository's tests are outside the current pin.
- The external wheel builder is verified on Linux CPython 3.11–3.14 only. Ordinary package builds, source installs and other target platforms are not integrated or verified.
- The roadmap inventories 8,976 pytest items plus supplemental runners. Most of the 23,717 assignable engineering prompts remain open. No full-suite or identical-API/layout claim is justified.

## Next work

1. Complete native projection and workspace/package metadata in the order of tracks 26–28; keep the paired source immutable and run the paired static audit after each owner.
2. Integrate the verified paired build into ordinary package build and source-install targets.
3. Port the next native owner in roadmap order, using its inventory rows and original tests as acceptance checks.
4. Re-run the exact current-pair suite inventory and interpreter/service matrix, then reconcile every skip, blocked lane, API surface row and repository path before sign-off.
