# Execution record

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

The requested full test, API and repository parity goal is **not complete**. This record separates evidence for the latest exact pair from earlier results and lists the remaining gates.

The latest exact pair's reports are indexed in [evidence/5a502c4](evidence/5a502c4/README.md); the prior exact pair is [evidence/5398c88](evidence/5398c88/README.md), with earlier pairs in [evidence/efdead3](evidence/efdead3/README.md), [evidence/2ca7213](evidence/2ca7213/README.md) and [evidence/c848657](evidence/c848657/README.md). The previous checkpoint-record pair is indexed in [evidence/76ba945](evidence/76ba945/README.md); earlier Redis evidence is in [evidence/76c0912](evidence/76c0912/README.md), and the previous 04.4–04.6 reports are in [evidence/cf79269](evidence/cf79269/README.md). Earlier results remain useful history in [evidence/bd26c04](evidence/bd26c04/README.md), [evidence/08e6aea](evidence/08e6aea/README.md), [evidence/bd1d352](evidence/bd1d352/README.md), [evidence/05c2ad8](evidence/05c2ad8/README.md), [evidence/12c268e](evidence/12c268e/README.md), [evidence/3cabda8](evidence/3cabda8/README.md), [evidence/b975d72](evidence/b975d72/README.md), [evidence/7663190](evidence/7663190/README.md), [evidence/8e7b9f4](evidence/8e7b9f4/README.md), [evidence/cd4b5c6](evidence/cd4b5c6/README.md), [evidence/330f8ea](evidence/330f8ea/README.md), [evidence/afe743d](evidence/afe743d/README.md), [evidence/da5b1d8](evidence/da5b1d8/README.md), [evidence/bc881a3](evidence/bc881a3/README.md), [evidence/c2e1327](evidence/c2e1327/README.md), [evidence/7ee28af](evidence/7ee28af/README.md), [evidence/3d9387d](evidence/3d9387d/README.md), [evidence/a2892af](evidence/a2892af/README.md), [evidence/877f63a](evidence/877f63a/README.md), [evidence/b80fb0c](evidence/b80fb0c/README.md), [evidence/955d2b8](evidence/955d2b8/README.md), [evidence/a54a1363](evidence/a54a1363/README.md), [evidence/d99830b1](evidence/d99830b1/README.md), [evidence/f8c56633](evidence/f8c56633/README.md), [evidence/63620c24](evidence/63620c24/README.md), [evidence/47889465](evidence/47889465/README.md), [evidence/ec5179fd](evidence/ec5179fd/README.md), [evidence/3920568](evidence/3920568/README.md), [evidence/6274aad](evidence/6274aad/README.md) and [evidence/f460b719](evidence/f460b719/README.md).

## Current exact candidate/native pair (managed-value class checks, 5a502c4)

- Pair commit: `5a502c4b019479af1f1767e35791830dab91d26b`; candidate source commit: `e49e761e8f7314b6f548775c843c189789c89bc4`; native source: `2827438c57b99e2787955d5ccf9e0225408239b4`.
- Candidate tree: `e7367f1ad492dff277859fcc2ffacd74f30bab33`; native tree: `7d06b9fefc1b1a07169a7e2d7e4f339b68a35e55`.
- Exact-pair inspection, staged builds and receipt verification pass on CPython 3.11.18–3.14.10. Rust formatting, Clippy and all 13 workspace tests pass. Upstream `test_managed_values.py` passes on all four interpreters, and an instrumented `StateGraph` probe observes two native managed-value checks.
- The full no-service core suite passes on CPython 3.11.18–3.14.10: **3,524 passed, 43 skipped and all 58 snapshots** per interpreter, with zero failures or errors. CPython 3.12.16 reports 354 warnings; the other three report 358 each. Service-enabled and downstream package results below remain from the preceding pair.
- Static candidate declarations and layout report 0 differences. The native projection reports **176 differences**: 175 required paths missing, no extra paths and one workspace-membership mismatch. Roadmap 26.6 and full native/API/repository parity remain open. See [current-pair evidence](evidence/5a502c4/README.md).

## Previous exact candidate/native pair (channel registration owner, 5398c88)

- Pair commit: `5398c880d3475813ec5f072aa22fd07ebdf82fec`; candidate source commit: `55f902c3b27a34bba076b1707f0570dc036be782`; native source: `76fc0d246053eaef7900cbfc260d155b6065776b`.
- Candidate tree: `430f81b517f5351b55315051e0af8e7c670159d4`; native tree: `f4e8bf6de7190b39db6dc24d0efecc41026e729a`.
- Pair inspection, staged-workspace build and receipt verification pass. The channel registration move passes 11 Rust tests, Clippy, formatting and **42 focused channel contract/upstream tests**.
- The full no-service core lane passes **3,524 tests, 43 skips and all 58 snapshots**; the service-enabled lane passes **6,024 tests, 4 skips and all 58 snapshots**. The downstream package lanes pass: prebuilt **461**, Redis checkpoint **303**, SQLite **187 plus 2 skips**, PostgreSQL **436 on both versions**, checkpoint conformance **1**, SDK normal **711**, SDK API integration **55**, CLI unit **779** and CLI templates **5**.
- Current-pair matrix expansion: full no-service core passes on CPython 3.11–3.14 (**3,524 passed, 43 skipped, 58 snapshots each**). Service-enabled core passes on 3.11–3.13 (**6,024 passed, 4 skipped, 58 snapshots each**) and 3.14 (**6,022 passed, 6 skipped, 58 snapshots**). PostgreSQL 15 and PostgreSQL 16 each pass **436 tests on all four interpreters**. Redis, SQLite, prebuilt, Python SDK and CLI suites have four-interpreter reports. The two local JavaScript example tests pass with compatible temporary dependencies; the shipped Jest/TypeScript/checkpoint dependency pins remain an open issue. See [the current-pair evidence](evidence/5398c88/README.md).
- The exact-pair product conformance profile matches the pinned oracle across **343 callbacks** on CPython 3.12.16: memory 120, SQLite 69, PostgreSQL 15 77 and PostgreSQL 16 77. Eight comparator regressions pass. Static Python declarations report zero differences. The native projection audit reports **178 differences**: 177 missing required paths, no extra paths and one workspace-membership mismatch. Roadmap 26.6 and the broader native runtime migration remain open. All candidate CLI image-build rows pass on CPython 3.11 and 3.14, including both intentional prerelease-resolution failures. The 16 licensed service-start rows remain blocked by the absent LangSmith API key; a local W002 attempt stopped at license verification. See [CLI workflow evidence](evidence/5398c88/cli-workflows.md) and [5398c88 evidence](evidence/5398c88/README.md).

## Previous exact candidate/native pair (BaseChannel defaults, efdead3)

- Pair commit: `efdead34969892ab2d2715f4c1b601795fde640b`; candidate source commit: `55f902c3b27a34bba076b1707f0570dc036be782`; native source: `48a8bdeae86747a5e8bd5398bbdeee348683af40`.
- Candidate tree: `430f81b517f5351b55315051e0af8e7c670159d4`; native tree: `dabac772d2fd3e74638905c86afe81f0cfa6b6c2`.
- Pair inspection and the CPython 3.12.16 staged-workspace build pass. The native BaseChannel contract and unchanged channel tests pass **42 tests**. Rust formatting, 11 workspace tests and Clippy pass.
- The complete no-service core suite on the exact artifact passes **3,524 tests**, skips 43 service-dependent cases and passes all 58 snapshots. Static Python declarations report zero differences.
- The native projection audit is down to **179 differences**: 178 missing required paths, no extra paths and one workspace-membership mismatch. Roadmap 26.6 remains open; service-backed and downstream lanes have not been rerun on this pair. See [efdead3 evidence](evidence/efdead3/README.md).

## Earlier exact candidate/native pair (checkpoint owner paths, 2ca7213)

- Pair commit: `2ca72136f757847eb76990b61ca84e916775a11a`; candidate source commit: `c8486571f2ecc1ee239fc607f11a59cbf58c108c`; native source: `dd0f0a83ee5665716c776bd67b938154fd621afe`.
- Candidate tree: `cefc3b9e16cec9ef7a37b9ab01f2770e9156379c`; native tree: `651a03d080861174385df2c9d9d3705134c9bee0`.
- The pair commit preserves the candidate tree and passes pair inspection. Clean staged-workspace builds and receipt verification pass on Rust 1.97.0 for CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10; all four receipts are in [evidence/2ca7213](evidence/2ca7213/README.md).
- Rust formatting and Clippy with warnings denied pass; the workspace has 11 passing Rust tests. Pair archive tests pass (3). The full service-enabled core suite passes on CPython 3.12.16: **6,024 passed, 4 expected upstream skips**, all 58 snapshots. The no-service full core selection passes on CPython 3.11, 3.13 and 3.14: **3,524 passed, 43 upstream skips** and all snapshots on each interpreter.
- On the exact pair, full CPython 3.12 package lanes pass: prebuilt **461**, Redis checkpoint **303**, SQLite **197**, PostgreSQL **436 on both PostgreSQL 15 and 16**, checkpoint conformance **1**, CLI **784**, SDK normal **711** and SDK in-memory API integration **55**. The unchanged channel suite passes all 39 tests. The CLI suite used a temporary version-report shim; no Compose deployment was run.
- Static Python declarations still match. The native projection reports **180 differences**: 179 required paths are missing, there are no extra paths and one workspace-membership mismatch. Roadmap 26.6 remains open. Still open are the remaining package interpreter/platform matrix, licensed deployment tests, CLI Compose deployment, SDK reconnect programs and extended Rust-backed conformance.

## Previous exact candidate/native pair (c848657)

- Pair commit: `f75340d09fea0beceab7646942b74dc01fed896e`; candidate source commit: `c8486571f2ecc1ee239fc607f11a59cbf58c108c`; native source: `f06c0c94afb644cf5da4b6874551b206a643ba3d`.
- Candidate tree: `cefc3b9e16cec9ef7a37b9ab01f2770e9156379c`; native tree: `024cce8dbf9797e0d09bc27a516a3b38f3a2bbd5`.
- The exact pair receipt was built and verified from a clean clone. Core, prebuilt, Redis checkpoint, SQLite checkpoint, PostgreSQL 15/16, CLI, SDK and Rust package results are indexed in [the exact-pair evidence](evidence/c848657/README.md). The product conformance matrix matches 120 memory, 69 SQLite and 77 callbacks on each PostgreSQL version against pinned LangGraph.
- Static Python declarations match. The native projection still reports 901 differences: 183 required paths missing, 717 extra paths and one workspace-membership mismatch. Roadmap 26.6 remains open, so full repository parity is not complete. Cross-interpreter/platform lanes, the licensed production API stack, CLI Compose deployment and extended Rust-backed conformance remain open.

## Previous exact candidate/native pair (checkpoint record payload, 76ba945)

- Candidate: 76ba94590d56512edd65440aae468078aa216118
- Native source: f06c0c94afb644cf5da4b6874551b206a643ba3d
- Candidate tree: a42b10182cd865680b602954dfabea5c56dd2798
- Native tree: 024cce8dbf9797e0d09bc27a516a3b38f3a2bbd5
- This pair adds Rust-backed copying for the checkpoint record while preserving the original `TypedDict`, `CheckpointTuple` and Python fallback. It verifies the inherited saver `put`/`put_writes` sync and async signatures, in-memory checkpoint tuple behavior, incremental channel/metadata behavior, pending-write contracts, list filtering/pagination, thread deletion and async lifecycle behavior. Its CPython 3.12 SQLite setup/migration and PostgreSQL migration contracts also pass, and it carries the prior Redis key projection and 04.4–04.6 source work. Roadmap 04.4 remains open for its strict CPython 3.13 Pregel gate after Roadmap 09.

## Verified on the 76ba945 pair

- The unchanged upstream `test_memory.py` module passes **27 tests** on pinned upstream and the candidate native build. The [checkpoint record contract](evidence/76ba945/checkpoint-record-contract.py), [saver signature contract](evidence/76ba945/checkpoint-saver-signature-contract.py), [memory checkpoint tuple contract](evidence/76ba945/memory-checkpoint-tuple-contract.py), [incremental memory put contract](evidence/76ba945/memory-incremental-put-contract.py), [pending writes contract](evidence/76ba945/memory-pending-writes-contract.py), [memory list contract](evidence/76ba945/memory-list-contract.py), [thread deletion contract](evidence/76ba945/memory-delete-thread-contract.py) and [async lifecycle contract](evidence/76ba945/memory-async-lifecycle-contract.py) pass against pinned upstream, candidate fallback and native. Coverage includes empty/populated serde round-trips, tuple metadata/namespace/parent fields, sync/async signatures and task-path persistence, derived configs, explicit/latest reads, same-ID retries, namespace isolation, unchanged channel versions, additions/removals, versions-seen state, checkpoint isolation, metadata sanitization, pending-write ordering/retry rules, base fallback history reconstruction, list ordering/pagination, deletion isolation, alias identity, context managers and async iterator lifecycle.
- The unchanged upstream `test_memory.py` module passes **27 tests** on pinned upstream and the candidate native build. The [checkpoint record contract](evidence/76ba945/checkpoint-record-contract.py), [saver signature contract](evidence/76ba945/checkpoint-saver-signature-contract.py), [memory checkpoint tuple contract](evidence/76ba945/memory-checkpoint-tuple-contract.py), [incremental memory put contract](evidence/76ba945/memory-incremental-put-contract.py), [pending writes contract](evidence/76ba945/memory-pending-writes-contract.py), [memory list contract](evidence/76ba945/memory-list-contract.py), [thread deletion contract](evidence/76ba945/memory-delete-thread-contract.py) and [async lifecycle contract](evidence/76ba945/memory-async-lifecycle-contract.py) pass against pinned upstream, candidate fallback and native. Coverage includes empty/populated serde round-trips, tuple metadata/namespace/parent fields, sync/async signatures and task-path persistence, derived configs, explicit/latest reads, same-ID retries, namespace isolation, unchanged channel versions, additions/removals, versions-seen state, checkpoint isolation, metadata sanitization, pending-write ordering/retry rules, base fallback history reconstruction, list ordering/pagination, deletion isolation, alias identity, context managers and async iterator lifecycle.
- The [SQLite setup contract](evidence/76ba945/sqlite-setup-contract.py), [SQLite migration contract](evidence/76ba945/sqlite-task-path-migration-contract.py), [SQLite checkpoint round-trip contract](evidence/76ba945/sqlite-checkpoint-roundtrip-contract.py) and [async SQLite lifecycle contract](evidence/76ba945/async-sqlite-lifecycle-contract.py) pass on pinned upstream, candidate fallback and native under CPython 3.12. The unchanged upstream `test_writes_task_path_migration.py` passes **8 tests** and `test_sqlite.py` passes **9 tests** on both pinned upstream and candidate native. The unchanged `test_aiosqlite.py` passes **3 tests** on both sides. Evidence covers setup/migration atomicity, bound parameters, disk round-trips, parent links, pending writes, async iteration, connection ownership and loop-thread rejection. See [migration upstream](evidence/76ba945/test-writes-task-path-migration-upstream-cp312.xml), [migration candidate](evidence/76ba945/test-writes-task-path-migration-cp312.xml), [SQLite upstream](evidence/76ba945/test-sqlite-upstream-cp312.xml), [SQLite candidate](evidence/76ba945/test-sqlite-cp312.xml), [aiosqlite upstream](evidence/76ba945/test-aiosqlite-upstream-cp312.xml) and [aiosqlite candidate](evidence/76ba945/test-aiosqlite-cp312.xml). Roadmap 06.1–06.4 are complete.
- The [SQLite setup contract](evidence/76ba945/sqlite-setup-contract.py), [SQLite migration contract](evidence/76ba945/sqlite-task-path-migration-contract.py), [SQLite checkpoint round-trip contract](evidence/76ba945/sqlite-checkpoint-roundtrip-contract.py) and [async SQLite lifecycle contract](evidence/76ba945/async-sqlite-lifecycle-contract.py) pass on pinned upstream, candidate fallback and native under CPython 3.12. The unchanged upstream `test_writes_task_path_migration.py` passes **8 tests** and `test_sqlite.py` passes **9 tests** on both pinned upstream and candidate native. The unchanged `test_aiosqlite.py` passes **3 tests** on both sides. Evidence covers setup/migration atomicity, bound parameters, disk round-trips, parent links, pending writes, async iteration, connection ownership and loop-thread rejection. See [migration upstream](evidence/76ba945/test-writes-task-path-migration-upstream-cp312.xml), [migration candidate](evidence/76ba945/test-writes-task-path-migration-cp312.xml), [SQLite upstream](evidence/76ba945/test-sqlite-upstream-cp312.xml), [SQLite candidate](evidence/76ba945/test-sqlite-cp312.xml), [aiosqlite upstream](evidence/76ba945/test-aiosqlite-upstream-cp312.xml) and [aiosqlite candidate](evidence/76ba945/test-aiosqlite-cp312.xml). Roadmap 06.1–06.4 are complete.
- The [PostgreSQL connection lifecycle contract](evidence/76ba945/postgres-connection-lifecycle-contract.py) passes against pinned upstream, candidate fallback and native on PostgreSQL 15 and 16. Pool rollback/commit and connection reuse, borrowed connections, pipeline writes/reads and shallow latest-only history all match. Roadmap 06.6 is complete.
- The [PostgreSQL replay contract](evidence/76ba945/postgres-replay-contract.py) passes on PostgreSQL 15 and 16 across upstream, fallback and native, in borrowed, pool and pipeline sync/async modes. The full `test_prune.py` file passes **71 tests** in all six source/version lanes. Changed blobs, pending-send replay, pending writes and task paths survive later writes; the sync/async saver tests cover the legacy migration and missing-channel-values cases. Roadmap 06.7 is complete.
- PostgreSQL pagination/seed tests pass **18 cases** per version and lane across PG15/16, upstream/fallback/native. The SQLite parent-walk module passes **9 cases** on upstream/fallback/native. In the augmented core environment, SQLite's two import-guarded delta modules pass **10 cases** with the candidate native extension, and PostgreSQL's entire async saver module passes **23 cases with zero skips** on PG15/16 for upstream and native. Roadmap 06.8–06.9 are complete.
- The full checkpoint, SQLite and PostgreSQL package suites pass on the exact pair across CPython 3.11–3.14. SQLite has **197 passed and zero skipped** per interpreter. The checkpoint base suite has **303 passed** on 3.11–3.13 and **298 passed plus five upstream skips** on 3.14. PostgreSQL 15 has **433 passed plus three optional-core skips** per interpreter; all twelve skipped DeltaChannel parameters pass in augmented runs. PostgreSQL 16 has **436 passed and zero skipped** per interpreter. The SQLite TTL timing retries reproduce against the pinned upstream when retries are disabled. See the [complete reports and skip notes](evidence/76ba945/test-matrix/README.md).
- The unfiltered `langgraph` core suite passes on the exact pair across CPython 3.11–3.14. Python 3.11–3.13 each report **6,024 passed and four expected upstream skips**; Python 3.14 reports **6,022 passed and six expected upstream skips**. All **58 snapshots** pass on every interpreter. The complete `langgraph-prebuilt` suite passes **461 tests** on 3.11–3.13 and **456 passed plus three Pydantic v1 skips** on 3.14; all **16 snapshots** pass. See the [JUnit matrix](evidence/76ba945/test-matrix/README.md).
- The strict MessagePack Pregel gate passes on CPython 3.13.18: **1,755 passed**, zero skips/failures/errors, 44 snapshots. It ran the complete `test_pregel.py` and `test_pregel_async.py` selections with `LANGGRAPH_STRICT_MSGPACK=true` and the paired CPython 3.13 native artifact. JUnit and command log are in the [test matrix](evidence/76ba945/test-matrix/README.md).
- On the earlier checkpoint-owner pair, the complete CLI unit lane passed **779 tests per interpreter**, and the CLI template URL lane passed **5 tests per interpreter**, on CPython 3.11–3.14. The SDK normal lane passed **711 tests with 55 integration cases deselected** per interpreter, and the SDK integration lane passed all **55 tests** against the local in-memory API per interpreter. Supplemental SDK scripts passed **22 of 24 assignments**; both reconnect halves timed out against the pinned upstream server and remain open. This is historical matrix evidence, indexed with logs and boundaries in [evidence/76ba945](evidence/76ba945/test-matrix/README.md).
- The exact-pair identity audit confirms raw path bytes, object kinds and Git modes match across all **714** reference paths; disposable case-only, executable-mode, `.gitignore` bypass, missing-dependency, changed-snapshot and namespace-mask controls are detected. The published starting revision reproduces 709 missing paths, 454 surplus paths and five shared entries for review. The validated 454-row crosswalk covers every starting path with F/X decisions, maps all 3,401 native declaration rows exactly once, links all 62 port paths to target tests and replacement owners, and records explicit archival/control/retirement decisions for the rest. Representative frozen-file and clean package import checks pass. Roadmap 26.1–26.5 are closed. The native LastValue and channel slice passes P1767 on Python 3.12.16 and all 39 `test_channels.py` cases on CPython 3.11.18, 3.12.16, 3.13.18, and 3.14.10. Candidate API comparison has four extra private Python helpers; native projection comparison has **901** differences, for **905 combined**. Pair linkage is exact; full API and Rust repository identity are not. See the [identity audit](evidence/76ba945/identity-audit.md).
- On the earlier checkpoint-owner pair recorded in [evidence/76ba945](evidence/76ba945/conformance/README.md), checkpoint product conformance matches pinned LangGraph across all four interpreters: **343 callbacks per side** per interpreter across memory, SQLite, PostgreSQL 15 and PostgreSQL 16. Exact C001, C002 and C003 selected probes pass. Four negative controls reject missing/duplicate callbacks and missing/added overrides; all **8** comparator regressions pass. These product matrices exercise the saver APIs and do not prove native Rust execution for every callback; the separate extended fixture remains open.
- Rust format, workspace tests (**11 passed**) and Clippy with warnings denied pass. Ruff passes for the changed checkpoint wrapper and contract. Pair inspection and CPython 3.12.16 build receipt verification pass.
- The paired artifact and receipt are [native binary](evidence/76ba945/native-cp312.so) and [build receipt](evidence/76ba945/native-cp312.json). The strict CPython 3.13 Pregel gate is complete; full LangGraph test, API and repository parity remain incomplete.

## Previous exact candidate/native pair (Redis key projection)

- Candidate: `76c09128ec4a7d77150016b0a931bf61dea1e6d1`; native source: `69a917ba4699c7faa99da14ca772b3a7f1b43819`.
- That pair passes all **16 Redis tests** on upstream and native candidate, plus the key-format contract. Its disposable Redis report and exact pair details are in [evidence/76c0912](evidence/76c0912/README.md).

## Previous exact candidate/native pair (union allowlist, encryption, memory and SQLite cache)

- Candidate: `cf79269a46439f5b0ed17ed822fc01f1a7e24c48`; native source: `c70857036cc132ba19b66259b69d012597077571`.
- That pair verifies PEP 604 and `typing.Union` traversal with graph isolation, encrypted typed serde and direct synchronous/asynchronous memory and SQLite cache behavior. Its detailed reports and artifact are in [evidence/cf79269](evidence/cf79269/README.md).

## Previous exact candidate/native pair (exact MsgPack allowlist decisions)

- Candidate: bd26c049d11b24af436b8dd9054dfd0e6db04ecc; native source: dc318129f20334c5b9181e5e3730c5bdfdd6f709.
- This pair completes Roadmap 04.3. Explicit allow/block, strict block and permissive allow behavior matches the pinned checkout, including warning and event counts. See [evidence/bd26c04](evidence/bd26c04/README.md).

## Previous exact candidate/native pair (structured UUID and datetime serde)

- Candidate: 08e6aea7a7b439bea535f1b6bc89095bd8cc0a82; native source: b99a9a7d9f6cf95f2c4cfc48ff1163404c52bfde.
- This pair implements UUID and timezone-aware datetime encodings and checks unknown/malformed input behavior. Its [evidence](evidence/08e6aea/README.md) includes all 126 JSONPlus tests.

## Previous exact candidate/native pair (UUID constructor extension)

- Candidate: bd1d352b2af662f7acea5e7ec035824fe496e154; native source: 7b28a5347d54d22294b79f20ee3a7a43ee9b0725.
- This pair introduced native UUID MessagePack encoding and exact comparisons for unknown and malformed payloads. The full JSONPlus module passed on the next pair, [evidence/bd1d352](evidence/bd1d352/README.md).

## Previous exact candidate/native pair (basic typed serialization)

- Candidate: 05c2ad89bc42fa2472d36215785dd4351d8f5692; native source: 05a7606767063610d6f798c7a0aa27b7978e66e0.
- This pair completes Roadmap 04.1. None, bytes, bytearray and standalone MessagePack strings cross isolated processes with type/value checks. String bytes match `_msgpack_enc` at marker boundaries and for Unicode. See [evidence/05c2ad8](evidence/05c2ad8/README.md).

## Previous exact candidate/native pair (managed values, graph drawing and typed package)

- Candidate: 12c268ef44c6c768f0bb1d996278a8e1bb0b7a6b
- Native source: e6bb8e00b2c05f15944df3de16e6e709c9dcd719
- Candidate tree: 2d80f57081a6c12a79fcb7f031a53701f970b074
- Native tree: 614d324b85b9faa9013cc734f5587c8bcd7d857d
- This pair completes Roadmap 03.7 through 03.9. Rust selects managed field values from `Annotated`, `Required` and `NotRequired` types. Runtime checks confirm penultimate/final step values, public schema projection and checkpoint exclusion. Unchanged drawable graph tests pass topology snapshots and three-level xray expansion. M01 diagnostics match the pinned original; the installed wheel contains all package Python sources and `py.typed`. See [evidence/12c268e](evidence/12c268e/README.md).

## Verified on that previous pair

- Unchanged upstream `test_managed_values.py`: **1 passed**; `test_state.py`: **18 passed**. Both reports are in [evidence/12c268e](evidence/12c268e/README.md).
- Full no-service `test_pregel.py` on CPython 3.12.16: **485 passed, 28 warnings**, all 40 snapshots passed. JUnit: [Pregel module](evidence/12c268e/test-pregel.xml).
- The managed runtime contract passed: manager type selection, `RemainingSteps` values 2 then 1, `IsLastStep` false then true, ordinary-only input/output JSON schemas, and checkpoints without manager fields.
- The selected upstream graph drawing cases pass **2 tests and 5 Syrupy snapshots**. The conditional-entry test checks schema property order, node IDs and start/end edge conditions; `test_xray_bool` checks three nested subgraphs and labeled conditional edges. JUnit: [graph drawing](evidence/12c268e/draw-graph-cp312.xml).
- M01 (`ty 1.5.0`) produces byte-identical output on the pinned original and candidate for `test_type_checking.py` and `test_stream_events_v3.py`. `test_type_checking.py` has no source type errors; the narrowing assertions add no diagnostics. The existing stream test generic-bound diagnostics are recorded and unchanged. The installed wheel includes **80 Python files and `py.typed`**, and the four stream-v3 deprecation tests verify the warning category, message and caller filename. See [typed package report](evidence/12c268e/typed-package-check.txt) and [M01 diagnostic comparison](evidence/12c268e/M01-ty-diagnostics.txt).
- Rust format, workspace tests (**3 passed**) and Clippy with warnings denied pass. Pair inspection and CPython 3.12 build receipt verification pass.
- Full core suite, service lanes and other supported interpreters were not rerun on this pair. Full LangGraph test, API and repository parity remains incomplete.

## Previous exact candidate/native pair (graph validation, 3cabda8)

- Candidate: 3cabda8081b1af73aa5f6ccc6a5c012bc397d134
- Native source: 555f31dd91e6772c921e90ac550927e0b8ecfb64
- Candidate tree: e8cd7cdcc2eff7d190681a48ca4cdd76871675b3
- Native tree: 488a77b7efefeb854ae2006b088526581698b01e
- This pair completes Roadmap 03.6. Private Rust helpers validate reserved names, unknown sources and targets, missing START entrypoints, branch targets and declared Command destinations. Post-compile mutation warnings retain their upstream messages.
- Native contract plus unchanged utility tests pass **112 tests**. The complete no-service `test_pregel.py` module passes **485 tests**, with all 40 snapshots passing. Pair inspection and the CPython 3.12 build receipt pass. Full API and repository parity remains incomplete.

## Verified on the 3cabda8 pair

- Native contract suite plus unchanged upstream `tests/test_utils.py`: **112 passed, 1 warning**. JUnit: [native and utilities](evidence/3cabda8/native-utils-cp312.xml).
- The seven native validation regressions and upstream `test_graph_validation` / `test_graph_validation_with_command` cases pass **9 tests**. JUnit: [graph validation](evidence/3cabda8/graph-validation-cp312.xml).
- Full no-service `tests/test_pregel.py` on CPython 3.12.16: **485 passed, 28 warnings**, all 40 snapshots passed. JUnit: [Pregel module](evidence/3cabda8/pregel-no-service-cp312.xml).
- Rust format, workspace tests (**3 passed**) and Clippy with warnings denied pass. Ruff check and Ruff format pass for the changed Python wrapper and native contract.
- The paired native artifact and receipt are [native binary](evidence/3cabda8/native-cp312.so) and [build receipt](evidence/3cabda8/pair-build-cp312.json).
- The full core suite, service lanes and other supported interpreters were not rerun on this pair. Roadmap 03.6 is complete; full parity remains open.

## Previous exact candidate/native pair (static edge and Command target validation)

- Candidate: b975d72331314dbeb20ae26f14bf76f249538f74
- Native source: cb73f21c295247fb5d5eaa91f56a991be9c6b031
- Candidate tree: 073df56e12dbbf9a906c396781c4b79d301600a1
- Native tree: 9584171354c6a2cefaefb02cfa68851fecf98daf
- This pair added static edge and declared Command destination checks. Its reports are in [evidence/b975d72](evidence/b975d72/README.md).

## Previous exact candidate/native pair (source and entrypoint validation)

- Candidate: 8e7b9f457665315d208eb0fd3e4a52a6c1830186
- Native source: b21108beac364eba2d86df1ddd68005303fc659c
- Candidate tree: 6dfd231a19c2447dbcd1b7de3d4d249746a8f373
- Native tree: dc4afd21318ac96b9a88f9eee687291a5f4bcb49
- This pair added missing START entrypoint validation. Its reports are in [evidence/8e7b9f4](evidence/8e7b9f4/README.md).

## Previous exact candidate/native pair (conditional branch target validation)

- Candidate: 7663190911d87139f94d8ed5ef9155428fb85b54
- Native source: bb6d562ba5438bf79899484e0f5728ba6ce8f619
- Candidate tree: 0a9d97f355fc6ac3e4242ab4eb9a9320e9d62fb0
- Native tree: e052641c2b6dcee000f72138374b51ab1402bbec
- This pair added the source-specific unknown conditional branch-target check. Its reports are in [evidence/7663190](evidence/7663190/README.md).

## Previous exact candidate/native pair (unknown edge-source validation)

- Candidate: cd4b5c68543c8d5e5a51503654d89813d182336b
- Native source: 63c5c278b4de63858e15c294e06b1e3c630c41b4
- Candidate tree: 85d21d66559798acfb562eb22c8c09c040676dd5
- Native tree: db458641e25c5f125d210307883b1a15d0412be7
- This pair routed unknown edge-source checks through Rust. Its reports are in [evidence/cd4b5c6](evidence/cd4b5c6/README.md).

## Previous exact candidate/native pair (configuration merge parity)

- Candidate: 330f8ea7e9cafe7abd553101d93cbf091adf180a
- Native source: 76a32cfdce552440b83b077135383600f0490ee0
- Candidate tree: f95cc54480401e2888a6b26fafb1bec2b68d5438
- Native tree: 735125a7244070eace868ce77cf84a7eab384130
- Tags, configurable values, callback merges, metadata copying and recursion-limit sentinel behavior run through private Rust helpers. Evidence: [exact pair 330f8ea](evidence/330f8ea/README.md).

## Previous exact candidate/native pair (explicit checkpoint coordinate reset)

- Candidate: afe743d0f4d5b54d9746705511a46c6dd52f2178
- Native source: 3bf36a055ab9eb73a13169b25af493b94b067c4a
- Candidate tree: 933cd1eff0f0e8661de734314a0c3dd85fae9f15
- Native tree: 6b27b9954c5b51449ef884b3027d836c6a46485e
- The native selector clears stale ambient checkpoint coordinates for an explicit child thread and preserves input mappings. Its historical report and receipt remain in [evidence/afe743d](evidence/afe743d/README.md).

## Previous exact candidate/native pair (runnable signature selection)

- Candidate: da5b1d821039edb4e03b20574098b8e224c53658
- Native source: ad11a917542e6225720c07f177f4425f8fff61b4
- Candidate tree: 4e2b0a041d88b5269481dab47528eb03a5ffaf6f
- Native tree: dd96fb913c0752460827f556c4d701f8d058f6da
- Rust selects injectable arguments from the unchanged runnable parameter mapping. The Python wrapper preserves the config warning and call signature. A contract runs a callable object with positional input, config, writer, store, previous state and runtime, and checks warning, positional-only, variadic, coroutine and generator signatures.
- Native contract: **40 passed**; unchanged upstream runnable and utility tests: **59 passed**; full core no-service: **3,524 passed, 43 skipped**, all 58 snapshots passed. Evidence is indexed in [the runnable pair report](evidence/da5b1d8/README.md).

## Previous exact candidate/native pair (visible-channel projection)

- Candidate: bc881a37a9cce8cf4351e3951b472e5d51411494
- Native source: c3025f56b4890df3288cd633d3dd1b6bfa2fd1a4
- Candidate tree: 638b13e1120ec576cb6186ef926a7143e15cb6e2
- Native tree: 4eb2cdfd32882b333ae9f1ac48257e71837bbe04
- The private native state_visible_channel_names operation preserves channel order, filters managed fields and retains the root scalar case. StateGraph.compile routes public output and stream channel selection through it. A two-node graph contract binds distinct internal, input, node-input, context and output schemas: the second node receives its declared private field and runtime context, while public output omits the private field.
- The candidate tree keeps the pinned LangGraph repository layout. Pair inspection and the CPython 3.12 native build receipt pass. Full API and repository parity remains incomplete.

## Historical verification on bc881a3

- The native contract suite passes on CPython 3.12.16: **37 passed**. It includes managed-field filtering, root scalar projection and distinct schema roles in a two-node graph. JUnit: [native contract](evidence/bc881a3/native-contract-cp312.xml).
- The unchanged upstream graph and stream focus passes: **11 passed** across weather subgraphs, prebuilt tool chat, tagged message streaming and propagated task exceptions. JUnit: [schema and stream focus](evidence/bc881a3/schema-focus-cp312.xml).
- The full no-service core suite passes with NO_DOCKER=true and LANGGRAPH_TEST_FAST=0: **3,524 passed, 43 skipped, 358 warnings**, with all 58 snapshots passing. JUnit: [core no-service](evidence/bc881a3/core-no-service-cp312.xml).
- Rust formatting passes, the workspace test target passes **3 tests**, and Clippy passes with warnings denied. Ruff and Ruff format checks pass on the changed Python files. The paired native artifact and receipt are [native binary](evidence/bc881a3/native-cp312.so) and [build receipt](evidence/bc881a3/pair-build-cp312.json).
- The acceptance environment used the pinned 1.3.6 core lock. A shared environment with newer langchain-core and langsmith versions failed the same 11 callback cases on both the reference and candidate; those runs were discarded after both sides passed under the frozen lock.
- This pair has current evidence for the native contract and core no-service lane on CPython 3.12.16. Other interpreter versions, service lanes, prebuilt, checkpoint, SDK, CLI, conformance, cross-platform and API identity gates still need current-pair evidence. The overall parity goal is not complete.

## Previous exact candidate/native pair (state schema validity and downstream lanes)

- Candidate: `c2e1327fff4406dc8d3720f86e537c5af8858021`
- Native source: `18d4f7229fcc3eaf7c73c08f8f01bcbede44ffe1`
- Candidate tree: `03131f864aa2a3d5ea10d3f0489c71172a926868`
- Native tree: `08312dfa9c49a4ca0dc13024b6ca1940f71faf69`
- `StateGraph._add_schema` retains its upstream signature. Rust handles ordered schema field selection, Required/NotRequired unwrapping, standalone Annotated reducer selection/signature validation, dataclass default/default-factory lookup, Pydantic JSON schema generation and schema-validity classification. Python retains the upstream `UserWarning` emission point and message. A contract test verifies one warning before schema mapping. Plain field types bypass the reducer probe.
- Candidate static comparison reports zero differences. The exact CPython 3.12 build and wheel receipts are indexed in [c2e1327 evidence](evidence/c2e1327/README.md). The native projection audit reports 899 static differences, so full Rust API and repository-layout identity remain incomplete.

## Historical verification on c2e1327

- The native contract suite passes on CPython 3.12.16: **35 passed**. It observes field ordering, Required/NotRequired unwrapping, reducer selection/signature rejection, dataclass defaults/default factories, native Pydantic schema forwarding and invalid-schema warning classification/timing. JUnit: [native contract](evidence/c2e1327/native-contract-cp312.xml).
- The unchanged upstream `tests/test_pydantic.py` and `tests/test_state.py` pass on CPython 3.12.16: **33 passed** with the paired wheel installed and `JUNCTURE_NATIVE_LIBRARY` unset. JUnit: [Pydantic and state tests](evidence/c2e1327/state-pydantic-cp312.xml).
- The full no-service core suite passes with `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`: **3,524 passed, 43 skipped, 358 warnings**, with all 58 snapshots passing. JUnit: [core no-service](evidence/c2e1327/core-no-service-cp312.xml).
- The full service-enabled core suite passes on CPython 3.12.16 with Redis 7, PostgreSQL 16 and local `langgraph-api==0.20.1`: **6,024 passed, 4 skipped, 591 warnings**, with all 58 snapshots passing. It ran with four workers against the installed paired wheel and service-backed remote graph cases. JUnit: [core service](evidence/c2e1327/core-service-cp312.xml).
- The full `langgraph-prebuilt` suite passes on CPython 3.12.16 with PostgreSQL 16 and `LANGGRAPH_TEST_FAST=0`: **461 passed, 216 warnings**, with all 16 snapshots passing. JUnit: [prebuilt](evidence/c2e1327/prebuilt-cp312.xml).
- The full upstream `langgraph-checkpoint-sqlite` suite passes on CPython 3.12.16: **197 passed**, no skips or failures. JUnit: [checkpoint SQLite](evidence/c2e1327/checkpoint-sqlite-cp312.xml).
- The full upstream `langgraph-checkpoint` suite passes against disposable Redis 7: **303 passed**, no skips or failures. JUnit: [checkpoint Redis](evidence/c2e1327/checkpoint-cp312.xml).
- The full upstream `langgraph-checkpoint-postgres` suite passes against PostgreSQL 16 and PostgreSQL 15: **436 passed on each version**, no skips or failures. These runs used one worker because PostgreSQL delta fixtures share database state under xdist. The separate serial delta-focused run passes **19 tests**. JUnit: [PostgreSQL 16](evidence/c2e1327/checkpoint-postgres16-cp312.xml), [PostgreSQL 15](evidence/c2e1327/checkpoint-postgres15-cp312.xml) and [delta cases](evidence/c2e1327/checkpoint-postgres-delta-cp312.xml).
- The exact checkpoint conformance product `--all` matrix matches the pinned oracle on CPython 3.12.16: **343 callbacks per side** across memory (120), SQLite (69), PostgreSQL 15 (77) and PostgreSQL 16 (77). Reports reconcile exact callback inventories, detection, events and source identities: [memory](evidence/c2e1327/product-all-memory-compare.json), [SQLite](evidence/c2e1327/product-all-sqlite-compare.json), [PostgreSQL 15](evidence/c2e1327/product-all-postgres15-compare.json) and [PostgreSQL 16](evidence/c2e1327/product-all-postgres16-compare.json). These product profiles use Python saver adapters and do not establish native Rust execution.
- The upstream checkpoint-conformance pytest wrapper passes **1 test**. JUnit: [conformance wrapper](evidence/c2e1327/checkpoint-conformance-cp312.xml). This does not close the extended Rust-backed fixture.
- The upstream `langgraph-sdk` normal lane passes on CPython 3.12.16: **711 passed**, no skips or failures; its 55 integration cases are deselected by the normal lane configuration. `LANGGRAPH_RUNTIME_EDITION=inmem` was set for cache test collection. JUnit: [SDK normal lane](evidence/c2e1327/sdk-normal-cp312.xml).
- The upstream `langgraph-sdk` API integration lane passes serially: **55 passed**, 7 warnings, no skips or failures. It used local `langgraph-api==0.20.1`, the in-memory runtime and four local graph fixtures with `langchain==1.7.1` and `deepagents==0.7.56`. Two streaming assertions failed in the four-worker run but both pass in the focused serial check. JUnit: [SDK integration](evidence/c2e1327/sdk-integration-cp312.xml) and [focused streaming check](evidence/c2e1327/sdk-integration-retry-cp312.xml).
- The upstream `langgraph-cli` unit suite passes: **779 passed**. A temporary `docker-compose --version --short` shim reported 2.27.0 for the capability check; no Compose deployment was run. JUnit: [CLI unit suite](evidence/c2e1327/cli-unit-cp312.xml).
- The five CLI template URL integration cases pass. JUnit: [CLI template URLs](evidence/c2e1327/cli-templates-cp312.xml).
- Rust formatting, workspace build, Clippy with warnings denied and the workspace test target pass; Cargo reports one Rust unit test. Ruff and Ruff format checks pass for the changed Python files. Build and wheel receipts are [paired build](evidence/c2e1327/pair-build-cp312.json) and [wheel](evidence/c2e1327/wheel-cp312.json).
- These results cover core, prebuilt, SQLite checkpointing, Redis checkpointing, both PostgreSQL versions, product conformance on CPython 3.12.16, both SDK lanes and CLI unit/template lanes for this pair. Other-interpreter product conformance matrices, the extended Rust-backed conformance fixture, the CLI Compose deployment workflow, licensed deployment tests and cross-platform jobs still need current-pair evidence. SDK reconnect programs S013–S014 remain open. Product conformance uses Python saver adapters and does not establish native Rust execution. The native projection audit still reports 899 static differences, and the candidate has no Node/N-API or WebAssembly binding. `libs/sdk-js` in the pinned reference is a README pointer to a separate repository.

## Previous exact candidate/native pair (Pydantic JSON schema forwarding)

- Candidate: `7ee28af9e2f61d61116ddaf505399e1309c440ce`
- Native source: `e9e2971fd82cfef9940b2991aeeeab20cb118a4a`
- Candidate tree: `c80b5074ce97184fdbb9a2be57a21b72a7d0a0d8`
- Native tree: `ca4cb1eac8f48fc2084daedca13f0fa3b9322094`
- This pair added native forwarding to `BaseModel.model_json_schema()` and passed the earlier 33-case contract, 33 Pydantic/state tests, core and prebuilt lanes. Its reports are in [evidence/7ee28af](evidence/7ee28af/README.md).

## Previous exact candidate/native pair (dataclass defaults)

- Candidate: `3d9387d29dde6004f1806e416c5e0bcb95e8395a`
- Native source: `c2976d4b5c3fd1e69fee684cb747693ff016cb72`
- Candidate tree: `017bb3743ee20c5640c32ad65b41374ee1c0887c`
- Native tree: `270fba953641dbdb2469c22adf81f1218d640e26`
- This pair added native dataclass default/default-factory lookup and passed the earlier 32-case native contract, 18 state tests, core and prebuilt lanes. Its reports are in [evidence/3d9387d](evidence/3d9387d/README.md).

## Previous exact candidate/native pair (Required/NotRequired wrappers)

- Candidate: `b80fb0ca7fce32c5ec9f144450f1b84681eac964`
- Native source: `d06808b2b72505d029a9e91fd4b83a462e022280`
- Candidate tree: `bb2aaefd511949a57e939bb8ea2d2e3a0bbe0acc`
- Native tree: `0773fa3f1e73efdcc629a12a52b7b35bcc060c02`
- This pair added native Required/NotRequired annotation unwrapping and passed the earlier 30-case native contract, 18 state tests, core and prebuilt lanes. Its reports are in [evidence/b80fb0c](evidence/b80fb0c/README.md).

## Previous exact candidate/native pair (Annotated reducer selection)

- Candidate: `a2892af23229a7ecbc69b5dca186193936e9de26`
- Native source: `ab931af892c9c945e9adc8ff1965713af927663d`
- Candidate tree: `dfc6be38c5945ba324358fd41bb34acf2204083c`
- Native tree: `ca62900470b512409f19d54bd5c969dcc1daf6fb`
- This pair added native selection and signature validation for standalone `Annotated` reducers and passed 31 native contract cases, 18 state tests, core no-service, core service-enabled and prebuilt lanes. Its reports are in [evidence/a2892af](evidence/a2892af/README.md).

## Previous exact candidate/native pair (state field table)

- Candidate: `955d2b823184e6871950c34be37e1f9886388a52`
- Native source: `1885b881bf89c3cb88db7b21a9b4c1fca90b4c95`
- Candidate tree: `8256316b169f1bb53d48291f150981532a40c7d1`
- Native tree: `b4874d0d803cec1249bc9daafa5a62335b47940a`
- This pair introduced native ordered field tables and passed 29 native contract tests, 18 state tests, the no-service core suite, the service-enabled core suite and the prebuilt suite on CPython 3.12.16. Its reports are in [evidence/955d2b8](evidence/955d2b8/README.md).

## Previous exact candidate/native pair (transcript fork planning)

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
- The checkpoint-owner pair recorded in [evidence/76ba945](evidence/76ba945/README.md) and its pinned oracle pass the same complete product conformance matrix on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10: memory, SQLite, PostgreSQL 15.20 and PostgreSQL 16.16. All **16 comparisons** reconcile the expected 120, 69, 77 and 77 callbacks, for **343 per interpreter** and **1,372 across the matrix per side**. Source commits, module origins, database versions, capabilities and callback events match in every comparison. The [matrix index and full reports](evidence/76ba945/conformance/README.md) include candidate/oracle JSON and pair-specific native build receipts. The independent Rust-backed extended fixture remains open; the product profile does not establish native Rust execution for every callback.
- The unchanged P0304 memory validator and SQL delta wrappers P0783/P0434 pass on all four interpreters. P0434 passes on both PostgreSQL 15.20 and 16.16. JUnit retains all **16 wrapper executions** in the [wrapper evidence](evidence/76ba945/conformance/wrappers/README.md); every report records one passing item with zero failures and errors.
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

- The complete Rust projection is not implemented. The inventory requires 190 Rust module projections, seven library manifests, one workspace manifest and one lockfile. The current native tree has sixteen `.rs` files, and only 20 of the 199 required paths are present.
- The latest exact pair's native audit reports **178 differences**: 177 required paths are missing, there are no extra paths, and workspace membership is incomplete. The exact counts are in the [current identity audit](evidence/5398c88/identity-audit.md). Historical 901/905 counts apply to older pairs.
- Most runtime owners still execute the Python implementation. Passing the listed tests does not establish native execution for every runtime test or public API.
- The latest exact pair has full no-service and service-enabled core evidence plus full prebuilt, checkpoint, CLI and Python SDK lanes on CPython 3.12. Full core runs on CPython 3.11, 3.13 and 3.14 and the four-interpreter product conformance matrix are historical evidence on older pairs and must be rerun after final source changes. The remaining package/interpreter/platform matrix is open, along with the isolated Rust-backed extended fixture and remaining C rows, SDK reconnect programs S013–S014, CLI Compose deployment, licensed deployment tests and cross-platform wheel tests. The four baseline probes do not count as extended passes. The pinned `libs/sdk-js` subtree contains only a README redirect to the separate LangGraph.js project; that external repository's tests are outside the current pin.
- The external wheel builder is verified on Linux CPython 3.11–3.14 only. Ordinary package builds, source installs and other target platforms are not integrated or verified.
- The roadmap inventories 8,976 pytest items plus supplemental runners. Most of the 23,717 assignable engineering prompts remain open. No full-suite or identical-API/layout claim is justified.

## Next work

1. Complete native projection and workspace/package metadata in the order of tracks 26–28; keep the paired source immutable and run the paired static audit after each owner.
2. Integrate the verified paired build into ordinary package build and source-install targets.
3. Continue the state-schema track at 03.2, using its inventory rows and original tests as acceptance checks.
4. Re-run the exact current-pair suite inventory and interpreter/service matrix, then reconcile every skip, blocked lane, API surface row and repository path before sign-off.
