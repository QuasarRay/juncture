# Juncture implementation plan for exact LangGraph identity

**For agentic workers** — Use Superpowers executing-plans or subagent-driven-development when available. Run one unchecked ID per assignment. Keep the [design](DESIGN.md) and [test procedure](RUNBOOK.md) with the task. This file defines proposed interfaces. The delivered tools read prompts, collect upstream test IDs and compare the roadmap, source trees and static declarations.

**Goal** — Make Juncture’s paths, names, API design, packaging and behavior identical to the pinned LangGraph contracts. Prove this independently of the complete original suite.

**Architecture** — Use the exact upstream checkout structure with paired Rust sources in the same repository. Bind source-visible Python signatures to one Rust implementation. Follow [the identity contract](IDENTITY.md). Use the existing API server as a separate test dependency and prove that the loaded graph uses Juncture. Keep an unmodified reference run for comparison.

**Stack** — Rust 2024, MSRV 1.88, Cargo resolver 2, Tokio, PyO3, Hatchling, CPython 3.11–3.14, pytest, SQL, Redis, Docker Compose, Node and Jest. Run commands from the control checkout. Only this checkout contains Roadmap/ and the proposed parity/ harness. Use the same relative path in the candidate and reference for every libs/ file. The native source revision uses the corresponding .rs path. See the [execution order](README.md#recommended-order). Begin with 26.1.

## Global constraints

Require the same constructor, method, field, export owner, error and default on both language surfaces. Keep all extra machinery private. Never retain incompatible Juncture behavior to satisfy an old test. Read the named upstream behavior first. Add one failing regression named after the task, observe the intended failure, then make the narrowest fix and rerun it. When behavior is already correct, retain the passing evidence without rewriting it. Run the exact upstream item once imports are ready. Keep a separate result for the full file. No test edits, fixture substitutions, snapshot rewrites, blanket warnings filters, fake capabilities or reference delegation. Keep every failure visible. Follow the [evidence rules](RUNBOOK.md) for all tasks.

Each track lists earlier **foundations** required to start it. Within a track, take the numbered steps in order unless a prerequisite is explicitly deferred. For 01, 27 and 28 the inventory and probe infrastructure unlocks later tracks. Implement individual symbols alongside the behavior that owns them. A foundation is ready once its local probes pass. The entire upstream pack can depend on later tracks. Queue those items with the missing ID, keep building the later foundations and return to them before sign-off. For example, the saver history API precedes the graph replay tests. Do not deadlock the plan by requiring the latter to start the former.

## Review focus

- A passing import might come from an editable dependency or a subprocess. Exercise a poisoned import path in 00.4 and remove the native library in 01.3.
- Parallel workers can finish out of order. Distinguish commit order from delivery order in 09.5 and 15.6.
- A failed background save can expose phantom transcript history. Inject the failure in 13.5.
- A resumed task can answer a sibling’s question. Send a stale ID in 11.6.
- An empty capability report or a skipped service can pass CI. Remove a required override in 07.2 and stop the API in 24.2.
- A root alias can hide a wrong owner. Move StateGraph to the package root in the negative probe for 27.4.
- A build can silently combine unrelated revisions. Substitute an unpaired native commit in 26.7.
- An extra accepted keyword can escape all behavior tests. Pass an old builder option in 27.5.
- An enabled Cargo feature can revive a removed name. Test one feature-specific leak in 28.7.
- An untracked fixture can mask a missing checkout path. Exercise a clean clone in 30.5.

## 00 Evidence and isolation

Requires 26.1–26.3. Work in the control checkout’s new `parity/`. Test each helper in `parity/tests/test_harness.py` using `python3 -m unittest discover -s parity/tests -v`. Never import an oracle module in a candidate process.

- [ ] **00.1** Create `parity/pins.json` with the reference, starting Juncture, control, candidate and native revisions and each lock digest. Implement `verify_tree(root: Path, sha: str) -> None` in `parity/pins.py`. Reject a changed test or escaping symlink before collection.
- [ ] **00.2** Implement `stage(lib: str, side: str, dest: Path) -> Path` in `parity/stage.py`. Use the corresponding side’s own files at identical paths. Check every test, conftest, snapshot, pyproject, hidden file, example, schema, graph and benchmark against the reference. Never fill a missing candidate path from the oracle. Stage tests separately from the installed wheel to catch import shadowing.
- [ ] **00.3** Add `parity/env.py` to build a single per-side, per-library, per-interpreter environment from a frozen lock. Verify a fresh candidate cannot import upstream packages before wheel installation. Preserve third-party test extras and remove editable paths. Record installed distribution locations and versions on each side.
- [ ] **00.4** Add `parity/origin.py` to validate module files, namespace search paths and wheel RECORDs against approved roots. Inject an oracle path into a candidate child process. Expect a provenance error naming the offending file. Exempt only test code and the unchanged conformance runner.
- [ ] **00.5** Build `parity/report.py` as a pytest plugin. Emit a record for collection, setup, call and teardown with exact node ID, parameters, markers and outcomes. Include collection failures, deselections, retries and worker IDs. Simulate a skipped setup and a teardown failure. Neither may become a pass.
- [ ] **00.6** Implement the `parity/run.py` interface in RUNBOOK for one P ID using an argument array and the staged cwd. Validate row and version before launching. A selector containing spaces or brackets must select exactly one test. Zero matches or two matches must fail.
- [ ] **00.7** Add `parity/reconcile.py` to compare expected and observed ID multisets per lane. Reject duplicate reports, unknown cases, wrong interpreters, missing calls, exhausted retries and incomplete worker logs. Remove one collected item from a synthetic report to prove detection.
- [ ] **00.8** Extend the launcher to full library files and matrix lanes. Reproduce the reference collection with `Roadmap/collect.py` and `Roadmap/guide.py compare`. Baseline any import errors before making product changes. Store records outside both repos.
- [ ] **00.9** Add `parity/resources.py` to allocate a disposable runner per service group. Check port ownership and health before any test. On SIGTERM tear down only resources created by this invocation. Test with an occupied port and require a refusal without contacting or clearing that service.

## 01 Python and Rust boundary

Requires 00, the 26.4–26.8 build mechanics, 27.1–27.2 and 28.1. Complete the first real build in 01.1, then revisit the full build at sign-off. Use the matching owner under `libs/` in each revision. Build in an external directory using 26.6. Test with `python3 parity/wheels.py --lib langgraph --python 3.12` and the selected clean-room probe from 27.3. Use a minimal binding probe to bootstrap 27.3.

- [ ] **01.1** Build the first private PyO3 entry in the native counterpart of `libs/langgraph/langgraph/channels/last_value.py`. Link revision evidence to the executable bytes via the external build receipt. Check it after clearing build variables. Reject a switched library. Expose no new Python module, version getter or public counter.
- [ ] **01.2** Build one source-visible wheel at its matching `libs/<library>/pyproject.toml` via `parity/wheels.py`. Follow the eight exact distribution owners in IDENTITY. Install checkpoint then core and reverse that order. Both must import. Uninstalling one must leave the other’s files.
- [ ] **01.3** Observe two distinct calls to a real native operation via an external probe with process ID and binary digest. Remove its native payload in a disposable install. The operation must fail. Never count module initialization as execution. Run the final gate on the unmodified binary.
- [ ] **01.4** In the private native portion of `libs/langgraph/langgraph/_internal/_typing.py`, distinguish MISSING, None, False, 0, bytes and a non-serializable object. Assert exact identity where preserved. Keep handles out of durable storage.
- [ ] **01.5** Locate the exception from P1767 in `libs/langgraph/langgraph/errors.py` and its original defining module if re-exported. Match class, args, cause, traceback and user exception identity. Add one exception per pass.
- [ ] **01.6** In the native projection of `libs/langgraph/langgraph/pregel/_executor.py` support sync re-entry. Release the interpreter while waiting for Rust and reacquire it for callbacks. Exercise one Python node entering another graph under a bounded timeout.
- [ ] **01.7** Add async dispatch in the same executor with one owning event loop and captured context per invocation. Verify two simultaneous calls keep distinct ContextVars. Cancel one and check its pending task and iterator close exactly once while the sibling completes.
- [ ] **01.8** For each I row and then every A row at its file, implement a single import or declaration when its behavior lands. Read the named source, guards and re-exports. Test from an empty cwd. Keep unresolved rows open. Never stub them to unlock pytest.
- [ ] **01.9** Prove the first vertical case. Stage `tests/test_channels.py` with all imports satisfied by real implementations from 02–05 and 09 as needed. Run P1767 on both sides. Demonstrate a native operation and the missing-extension failure. Use a direct LastValue probe while the full module still requires other tracks.

## 02 Channels and message reducers

Requires 01.1–01.7. Work in `libs/langgraph/langgraph/channels/` and `libs/langgraph/langgraph/graph/message.py`. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [x] **02.1** Implement the empty LastValue state for P1767 in `libs/langgraph/langgraph/channels/last_value.py` and its Rust projection. `from_checkpoint(MISSING)` must preserve both type properties and make `get()` raise EmptyChannelError. A stored None is present.
- [x] **02.2** In the same owner reject simultaneous updates [5, 6] with InvalidUpdateError before mutation. Then apply [3] followed by [4]. Restore from the checkpoint and read 4. Reject any alternate replace behavior on the same input.
- [x] **02.3** Adapt TopicChannel for one batch containing a list and a scalar. Preserve duplicates and flatten only one level. Test empty-update clearing, a second empty update and the accumulating form against `test_topic`.
- [x] **02.4** Adapt UntrackedChannel and EphemeralChannel separately, one ID at a time. Drive update, read, consume, empty update and restore. Check whether each is readable after the boundary and whether a checkpoint was emitted.
- [x] **02.5** Compare the upstream named and dynamic barrier methods to NamedBarrierChannel. Deliver A twice before B. Assert only the required set releases it. Reset on consumption, then separately test the finish-only channel.
- [x] **02.6** Add binary reducer identity and overwrite handling. Apply ordinary writes around one Overwrite, then two in one batch. Match `channels/binop.py` on result, change flag and rejection. Verify a rejected batch cannot corrupt the last snapshot.
- [x] **02.7** Canonicalize message-like inputs and chunks on both sides of add_messages via LangChain’s supplied conversions. An input without an ID gets the expected generated ID. The output list must be fresh. Compare the original objects for intentional ID side effects.
- [x] **02.8** Preserve replacement position by ID in `libs/langgraph/langgraph/graph/message.py`. Exercise a duplicate, removal, unknown removal (P3946) and REMOVE_ALL_MESSAGES separately. Require a single merge rule matching the reference even when an old regression disagrees.
- [x] **02.9** Guard the large-list index with `test_add_messages_index.py`. Write a duplicate after building the index, then copy and checkpoint. Assert no index alias, stale replacement or internal metadata appears in the checkpoint.

## 03 State schemas, configuration and introspection

Requires 02. Work in `libs/langgraph/langgraph/graph/state.py`, `graph/_node.py` and `_internal/` in the same package. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [x] **03.1** Build an ordered field descriptor table in the native projection of `libs/langgraph/langgraph/graph/state.py`. Insert fields 0, 63, 64 and 1199. Mark only 64 changed and verify no shift overflow, truncation or spurious wake. Require ordinary schema input without an extra public derive. Evidence: [exact pair 955d2b8](evidence/955d2b8/README.md).
- [x] **03.2** Finish annotation parity one shape per pass. Direct TypedDict `Required[T]` and `NotRequired[T]` wrappers, standalone `Annotated` reducer selection/signature validation, dataclass defaults/default factories, Pydantic JSON schema generation and invalid-schema classification now pass through Rust. The Python warning remains at the upstream call point with its original `UserWarning` category. Evidence: [exact pair c2e1327](evidence/c2e1327/README.md).
- [x] **03.3** Bind distinct graph input, internal, node-local, context and output schemas. Feed one extra private key through a two-node graph. Confirm the receiving node sees it where declared and public output projection excludes it. Evidence: [exact pair bc881a3](evidence/bc881a3/README.md).
- [x] **03.4** Reproduce the selected node signature in `libs/langgraph/langgraph/_internal/_runnable.py`. Check positional input, config, writer, store and runtime injection separately. Test a callable object, coroutine and generator using `test_runnable.py` and `test_utils.py`. Evidence: [exact pair da5b1d8](evidence/da5b1d8/README.md).
- [x] **03.5** Merge tags, configurable values, callbacks and metadata in `libs/langgraph/langgraph/_internal/_config.py`. Exact tests verify tag order, duplicates and ambient filtering; configurable merge precedence; all callback merge cases; metadata and `lc_versions` copy rules; and environment-derived recursion-limit sentinel behavior without mutating inputs. Evidence: [exact pair 330f8ea](evidence/330f8ea/README.md).
- [x] **03.6** Validate reserved names, missing endpoints, branches and declared Command destinations before compilation. Match error type, message and timing in `test_graph_validation` and `test_graph_validation_with_command`. Preserve warnings when methods are called after compilation. Evidence: [exact pair 3cabda8](evidence/3cabda8/README.md).
- [x] **03.7** Expose the managed value selected by `test_managed_values.py`. Compare its value on the penultimate and final allowed steps. Exclude managed values from persistent state and the public input schema where the source does. Evidence: [exact pair 12c268e](evidence/12c268e/README.md).
- [x] **03.8** Draw one compiled topology from `libs/langgraph/langgraph/pregel/_draw.py` through Python’s drawable graph API. Verify node names, edge labels, conditional flags and schema ordering against a single mapped Syrupy snapshot. Check deep expansion with a separate xray case. Evidence: [exact pair 12c268e](evidence/12c268e/README.md).
- [x] **03.9** Reproduce `test_type_checking.py` call signatures and the narrowing helpers in `test_stream_events_v3.py` in the installed typed package. Run M01. Include Python source files and `py.typed`. Verify warning stack levels with the matching deprecation case. Evidence: [exact pair 12c268e](evidence/12c268e/README.md).

## 04 Serialization and caches

Requires 01.1–01.7. Work in `libs/checkpoint/langgraph/checkpoint/serde/` and `libs/checkpoint/langgraph/cache/`. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [x] **04.1** Define typed serialization as a tag plus bytes. Match one None, bytes, bytearray or MsgPack case at a time. Round-trip in both directions between isolated processes using only fixture-generated data. Compare Python value type as well as equality. Evidence: [exact pair 05c2ad8](evidence/05c2ad8/README.md).
- [x] **04.2** Map one structured value from `test_jsonplus.py` per run. Preserve extension codes, constructor fields and timezone or model metadata. Compare handling of unknown tags and malformed input before adding another type. Evidence: [exact pair 08e6aea](evidence/08e6aea/README.md).
- [x] **04.3** Implement exact allowed-constructor matching and safe fallback behavior for the selected strict or permissive case. Check the warning count and returned data shape with a harmless sentinel. Never execute arbitrary payloads, expand trust globally or enable pickle as a shortcut. Evidence: [exact pair bd26c04](evidence/bd26c04/README.md).
- [x] **04.4** Walk one graph schema for `test_serde_allowlist.py` and verify union, forward reference or nested channel membership. Keep the allowlist scoped to its graph. The exact pair passes the full checkpoint suite and the strict CPython 3.13 Pregel lane: 1,755 passed, zero skips or failures, 44 snapshots. See the [current pair matrix](evidence/76ba945/test-matrix/README.md) and earlier focused [union and graph-scope evidence](evidence/cf79269/README.md).
- [x] **04.5** Bind the established upstream encryption interface to a supported library using test keys only. Match LangGraph’s typed payload format exactly. Verify successful typed decryption, failure with a wrong key and preservation of the inner serializer policy via `test_encrypted.py`. Evidence: [exact pair cf79269](evidence/cf79269/README.md).
- [x] **04.6** Verify the cache namespace and key representation with identical user keys under different namespaces, batch get, miss, live and expired TTL, and selective clear. Compare sync and async memory and SQLite paths independently against pinned upstream. Evidence: [exact pair cf79269](evidence/cf79269/README.md).
- [x] **04.7** Add a Rust projection for Redis key construction and parsing, route the existing cache through it when available, and preserve the Python fallback and public API. Run all 16 Redis selections against a dedicated disposable instance; verify TTL expiry, namespace isolation, key parsing and supplied client/prefix behavior. Evidence: [exact pair 76c0912](evidence/76c0912/README.md).

## 05 Checkpoint records and memory

Requires 04. Work in `libs/checkpoint/langgraph/checkpoint/base/__init__.py` and `libs/checkpoint/langgraph/checkpoint/memory/__init__.py`. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [x] **05.1** Preserve the exact `Checkpoint` and `CheckpointTuple` field sets and route record copying through Rust with the upstream fallback. Round-trip empty and populated records, distinguish absent from empty optional values, and verify metadata, namespace, parent and pending writes. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **05.2** Match `BaseCheckpointSaver.put` and `put_writes` with `new_versions` and `task_path`, then their async names. Verify legacy default-path and explicit-path callers, persisted task paths, and exact memory saver signatures across sync/async calls. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **05.3** Store one memory checkpoint under (thread, namespace, id). Return a derived config containing the new ID. Get by explicit ID and latest. Check same-ID retry, old parent linkage and isolation between two namespaces using the PUT and GET_TUPLE cases. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **05.4** Keep unchanged channel versions on incremental put. Test adding and removing a channel and preserving versions_seen. Read the older checkpoint again to detect aliasing. Match the metadata merge and sanitized configurable fields. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **05.5** Add pending writes keyed by task and index. Retry the same task and compare ordinary versus reserved indices, pending-write order and task_path. Verify get_tuple and list attach the same pending writes. Include the fallback get-channel-writes paths. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **05.6** Filter before pagination. Use three IDs with intentionally inverted creation times. Check descending list, global list(None), before exclusion, metadata filter and limit against the corresponding LIST cases. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **05.7** Implement thread deletion for all its namespaces, writes and blobs. Trigger lazy cleanup in thread A while B has valid writes. Verify B remains readable and repeated deletion is harmless. Check consistent tuple key ordering. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **05.8** Add the matching Python InMemorySaver and alias with sync and async iterators. Exercise subclass overrides and context management. Verify a failing save crosses the await boundary intact and cancellation closes the iterator. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).

## 06 SQLite and PostgreSQL

Requires 05. Work in `libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/` and `libs/checkpoint-postgres/langgraph/checkpoint/postgres/`. Use disposable databases. Repeat PostgreSQL on both pgvector versions. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [x] **06.1** Use the reference schema. Keep legacy data untouched and use reviewed offline migration on copies only. Compare SQLite setup on an empty file with the exact DDL inspected in `test_writes_task_path_migration.py`. Repeat setup without a second migration and preserve an existing row. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **06.2** Upgrade a legacy SQLite writes table lacking task_path. Reopen it from a second connection during the specified writer lock. Check the path default, bound parameters and idempotent no-write setup. Keep failures atomic. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **06.3** Implement one SQLite save and read on the supplied connection. Query by ID and by head across namespaces. Close and reopen the database to verify bytes, metadata, pending writes and parent linkage using the sync saver class tests. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **06.4** Wrap the actual aiosqlite connection lifecycle for AsyncSqliteSaver. Verify async iteration, exit cleanup and the sync-on-loop rejection path using `test_aiosqlite.py`. Preserve externally owned connections. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **06.5** Run one PostgreSQL setup migration at a time against fresh and previously migrated databases. Compare migration markers, non-null constraints, JSON encodings and embedded null handling. Use `test_sync.py` then `test_async.py`. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **06.6** Separate pool checkout, borrowed connection, pipeline and shallow saver paths. For one fixture variant check commit, rollback and connection return after an injected error. Assert shallow history has exactly the behavior required by its parameterized case. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **06.7** Preserve changed blobs, pending sends and task paths after a later put. Compare legacy pending-send migration and the no-channel-values query. Retire incompatible automatic clearing only after demonstrating the upstream replay behavior. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **06.8** Follow parents by stored links even when identifiers sort in reverse. Cross a page boundary before reaching a snapshot. Match `test_delta_parent_walk.py`, `test_delta_pagination.py` and `test_delta_plain_value_seed.py` one page-boundary case at a time. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).
- [x] **06.9** Verify a plain pre-migration value seeds the first delta. Use the augmented core environment in RUNBOOK for SQLite’s two import-guarded modules and PostgreSQL’s async chain reconstruction. Treat any import skip as blocked. Evidence: [exact pair 76ba945](evidence/76ba945/README.md).

## 07 Exact saver capabilities and separate extended checks

Requires 05 and 06. Read `libs/checkpoint-conformance/langgraph/checkpoint/conformance/{validate,initializer,capabilities,report}.py` and `spec/`. The CPython 3.11–3.14 product matrices are recorded in EXECUTION and evidence: exact C001, C002 and C003, unfiltered `validate()`, separate pinned-reference and candidate runs, callback reconciliation and both PostgreSQL versions for all four interpreters. Remaining work includes the independent extended profile and execution of unchanged cases over real paired Rust storage. No new method or override may leak into the product. Delta history and transcript storage precede their graph consumers in 12 and 13.

- [x] **07.1** Build the external `parity/conformance.py` runner per RUNBOOK. Resolve the immutable C registry row, use checkpointer_test with a real factory and lifespan and run the selected coroutine on a fresh saver. Verify C001 by name, backend and profile. Also run standard validate independently.
- [ ] **07.2** Run `--all` detection on each product backend and interpreter; capture ProgressCallbacks and compare every capability to the pinned reference, including inherited defaults. All four interpreter matrices and four comparator negative probes are recorded. Independently expect all 143 callbacks on the external extended fixture for each backend. Keep this step open until the extended profiles reconcile.
- [x] **07.3** Close one core saver case per pass, in PUT, GET_TUPLE, PUT_WRITES, LIST and DELETE_THREAD order. Confirm 59 names on each complete adapter. Match errors, isolation and exact returned values. Use P0304 and the two SQL wrapper tests as additional checks. All four product matrices reconcile the 59 base callbacks for each adapter; unchanged P0304/P0783/P0434 wrappers pass on CPython 3.11–3.14 and PostgreSQL 15/16. See `evidence/76ba945/conformance/wrappers/README.md`.
- [ ] **07.4** On the product verify inherited delete_for_runs and adelete_for_runs behavior and absent detection on every saver. In the external extended fixture implement the operation over real native storage for one run in a thread with an unrelated run. Match all seven metadata and isolation cases.
- [ ] **07.5** Verify product copy_thread and acopy_thread stay inherited. Implement consistent copy only for the external extended fixture. Query source, destination and unrelated thread after a second write. Compare historical IDs, pending writes and parent configs to the eight copy cases.
- [ ] **07.6** Match prune and aprune on the actual PostgreSQL owner. Check inherited behavior on memory and SQLite. Exercise both strategies, child namespaces and retained writes. Require extended evidence for all eight cases per backend and run both original PostgreSQL test files.
- [ ] **07.7** Expose aget_delta_channel_history. For each requested channel find the nearest usable seed, include the required ancestor writes and exclude target pending writes. Check pathless and ordered paths via the ten delta cases.
- [ ] **07.8** On the memory product saver accept one _TranscriptWrite in aput. Save entries atomically and store _TranscriptRef. Resolve aget_transcript with ordered entries, message IDs and has_later_entries. Match SQL non-detection and inherited method behavior. Exercise SQL transcript storage in the extended fixture only.
- [ ] **07.9** Use the C rows for one transcript case at a time. Preserve sequence, namespace, parent, carried versions and rollback. Distinguish invalid inputs from conflicting retries. Re-read state after each rejected write. Require 51 results for memory in the product and for each backend in the extended fixture.

## 08 Stores, filters, vectors and TTL

Requires 04 and 06. Work in `libs/checkpoint/langgraph/store/` and the respective `langgraph/store/` packages under checkpoint-sqlite and checkpoint-postgres. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **08.1** Represent namespaces as ordered segments and keep a separate user key. Check invalid segments, empty namespace, put/get/update/delete and created_at versus updated_at for one memory key.
- [ ] **08.2** Execute mixed batch operations with one result slot per input. Verify the source’s read/write visibility and result order when duplicate keys occur. Cancel one async waiter without cancelling unrelated batch members.
- [ ] **08.3** Add prefix and suffix namespace matching. Test a wildcard, max depth, offset and limit using a fixture with common prefixes. Compare the ordered namespace tuples across memory and SQL.
- [ ] **08.4** Translate one filter operator at a time against `test_store.py`. Check nested values, missing fields, explicit null, scalar comparisons, compound filters and pagination. Bind SQL values through the driver.
- [ ] **08.5** Match the selected embedding paths, array expansion and opt-out semantics using the supplied embedding functions. Check call count on overwrite and deletion of stale vectors. No provider traffic.
- [ ] **08.6** Compare the concrete vector metric and ordering in each SQL parameterization. Exercise sqlite-vec and pgvector with the fixture dimensions. Check score tolerance, tie order, filter and limit against the same query.
- [ ] **08.7** Test TTL precedence, refresh on read, no-refresh reads and sweep termination one transition at a time in `test_ttl.py` and matching store cases. Observe expiry across connections. Avoid global sleeps in new Rust probes.
- [ ] **08.8** Repeat the selected store case through its async driver and connection pool. Force early iterator close and confirm no outstanding borrow or background task. Rerun the same case on a fresh instance.

## 09 Pregel scheduling

Requires 02, 03 and 05. Work in `libs/langgraph/langgraph/pregel/{_algo,_io,_read,_write,_loop,main}.py`. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **09.1** Expose NodeBuilder, ChannelRead, ChannelWrite and Pregel construction for the smallest single-process test. Add one operation per import row. Verify one scalar input reaches its channel and one output is returned with the requested key shape.
- [ ] **09.2** Implement task path formatting for P1737. Verify nested PUSH indices pad to ten digits, PULL names stay strings and sorting places 2 before 10. Reuse this formatter for persisted writes.
- [ ] **09.3** Implement trigger selection for P1736. With empty process and channel maps produce no tasks in either mode. Then introduce one channel version advance. Check its reader becomes ready exactly once.
- [ ] **09.4** Match deterministic task IDs from the version-specific branch of `_algo.py`. Hold checkpoint, path and step fixed and retry. Change one input at a time and verify IDs against the reference. Preserve the same identity across replay.
- [ ] **09.5** Match apply_writes in `libs/langgraph/langgraph/pregel/_algo.py`. Run zebra and apple in reverse registration and completion order. Require reference task-path ordering on both the Rust and Python calls. Reject a registration-order switch. Test twelve Send packets with equal destinations and different inputs.
- [ ] **09.6** Apply one grouped batch per channel. Match consume, empty update, channel_versions and versions_seen before the next trigger. Test a disallowed double write and check no partially committed state escapes.
- [ ] **09.7** Reproduce conditional branch routing alongside static edges. For a node returning Command with update and goto, observe all intended destinations and verify successor visibility of the merged state. Distinguish END from no update.
- [ ] **09.8** Add fan-in readiness for one waiting edge. Make the slow branch finish second. Require one joined execution and verify deferred nodes wait for the remaining work, including a branch that emits no writes.
- [ ] **09.9** Match recursion accounting, finish hooks and remaining steps. Exercise the exact boundary, a final update that reactivates a channel and a terminal step. Compare the exception type and config-specific limit.
- [ ] **09.10** Isolate each batch item’s state, config, context and exception policy. Run two inputs with one failure and check result order, return_exceptions and unaffected siblings in sync and async variants.

## 10 Tasks, functional API and retries

Requires 09. Work in `libs/langgraph/langgraph/{func/__init__,pregel/_call,pregel/_runner,pregel/_retry}.py`. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **10.1** Bind a Python task invocation to a native scheduled call. Preserve its name, input and call index. Await it twice and verify a single execution with the selected result or exception.
- [ ] **10.2** Match entrypoint return versus saved previous value. Run two calls on one thread and an independent third call. Check nested tasks and generator restrictions using the selected functional API tests.
- [ ] **10.3** Record successful task writes for a later replay. Fail a sibling and retry. Confirm successful side effects are reused only at the matching path and that interrupted work remains resumable.
- [ ] **10.4** Reproduce one RetryPolicy predicate and attempt limit at a time. Feed retryable then terminal errors. Check delay bounds and latest exception with controlled time. Preserve interrupt and cancellation signals.
- [ ] **10.5** Mirror timeout ownership for one nested run. Exercise inner and outer deadlines separately. Verify timed-out work cannot publish stale writes. Check final exception, pending tasks and shutdown.
- [ ] **10.6** Exercise completion and cancellation races from `test_runner_futures.py`. Make a future finish during callback registration and again during close. Assert single resolution and no background exception warning.
- [ ] **10.7** Test bounded concurrency with one worker and nested calls. Prevent deadlock when a running parent awaits its child. Repeat with multiple workers and compare actual in-flight counts and result order.

## 11 Durability, drain and interrupts

Requires 09 and 10. Work in `libs/langgraph/langgraph/{types,runtime,pregel/_loop,pregel/main}.py`. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **11.1** Bind the source’s default durability and explicit sync, async and exit modes. Use a counting saver. Compare when put begins, when the next step can start and which final or interrupted checkpoint is awaited.
- [ ] **11.2** Make one background put fail and capture the error at the correct caller boundary. Verify no later step starts after failure is visible. Retest cancellation and pending writes independently.
- [ ] **11.3** Rehydrate a legacy checkpoint from `test_checkpoint_migration.py`. Match missing fields, versions and pending sends before invoking. Confirm subsequent reads of the old record remain stable.
- [ ] **11.4** Propagate Runtime context and request_drain. Trigger drain during active work. Verify running calls can finish, future steps are deferred, terminal steps still finish and resume does not rerun earlier work.
- [ ] **11.5** Reproduce `types._interrupt_id` for zero answers and for the next answer using namespace, NS_SEP and answered count. Cross-check UTF-8 output against upstream. Preserve preexisting persisted interrupt IDs.
- [ ] **11.6** Submit one invalid strict resume map containing a stale ID beside a valid ID. Check UnknownInterruptError before new writes. Then apply the valid map and verify only its intended pending question advances.
- [ ] **11.7** Exercise scalar, explicit-null and mapped resumes separately. Verify the second question receives its own value on node re-entry. Compare legacy interrupt migration and per-task scratchpad lifetime.
- [ ] **11.8** Bind response schema validation. Fail one answer while a parallel answer is valid. Confirm the original pending state, error classification and progress of eligible peers against `test_interruption.py`.
- [ ] **11.9** Trigger before and after breakpoints around a draining subgraph. Compare interrupt lists, next nodes, task snapshots and checkpoint metadata before and after resume. Recheck all three durability settings.

## 12 Delta channels

Requires 07, 09 and 11. Work in `libs/langgraph/langgraph/{channels/delta,pregel/_checkpoint,pregel/_algo}.py` and the actual saver history interface. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **12.1** Store a reducer and ordered delta batches separately from the materialized value. Apply two steps and compare get, copy, checkpoint and reload. Test an untouched channel and no-value seed.
- [ ] **12.2** Track snapshot frequency by channel and superstep. Feed unequal batch sizes into two channels. Verify their independent snapshot boundaries and the bounded history-read count from `test_delta_channel_supersteps_bound.py`.
- [ ] **12.3** Hydrate multiple channels with one history request. Fold each from its own nearest seed, honoring plain values, first writes and path order. Compare hydration against a plain reducer and the SQL migration cases.
- [ ] **12.4** Seal an addressed fork before another branch can modify its ancestry. For a single `test_delta_channel_fork.py` parameter, compare log to plain on both branches. Re-read the abandoned branch. Check that unaddressed head runs retain cadence.
- [ ] **12.5** Reproduce one update_state, bulk update, overwrite or channel-to-plain transition. Inspect the stored snapshot and versions as well as output. Include the case that clears an earlier checkpoint after editing it.
- [ ] **12.6** Check stable IDs and write ordering on node cache hits, run input, parallel writers and subscriber sealing. Compare replay with uncached execution for one case and reject duplicated writes.
- [ ] **12.7** Fail a write in exit mode and reopen the thread. Check whether a seed is recoverable and a retry is clean. Repeat the selected failure under subgraph persistence and async durability.
- [ ] **12.8** Run the M04 benchmark separately after functional gates. Reconcile each D ID against its own scenario, turns and saver. Flag absent PostgreSQL rows even if the script exits successfully.

## 13 Transcript persistence

Requires 07, 11 and 12. Work in `libs/langgraph/langgraph/channels/transcript.py`, `pregel/_loop.py` and the upstream memory saver. Keep additional backend transcript probes in the control checkout only. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **13.1** Compare a one-step transcript append to add_messages. Verify the stored pointer, version, sequence, search text and message ID. Reload from the exact head, including a carried version.
- [ ] **13.2** Implement after_put with the matching pointer only. Take two checkpoints, delay committing the first and mutate the live list. Check the earlier payload remains frozen and a mismatched pointer fails.
- [ ] **13.3** Find the first changed stored message after edit, removal or middleware replacement. Fork the shared prefix once. Validate old and new heads, including has_later_entries, against `test_channels_transcript.py`.
- [ ] **13.4** Serialize concurrent writers to the same head. Treat a byte-equivalent retry and a conflicting sequence according to separate C cases. Verify atomicity across multiple channel writes and no partial read after rollback.
- [ ] **13.5** Inject a failed async save after optimistic after_put. Start a new invocation and compare visible IDs and saved messages with the last successful commit. Include the subprocess test in `test_pregel_transcript.py` with child provenance.
- [ ] **13.6** Replay the same graph with sync, async and exit durability and the source’s reload variants. Compare interrupt/resume, copied checkpoints, edited historical state and model-visible message order separately.

## 14 Subgraphs, time travel and history

Requires 11–13. Work in `libs/langgraph/langgraph/pregel/{main,_utils,_loop}.py`. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **14.1** Discover one graph in a closure, partial or bound method per test. Match `get_function_nonlocals` for empty cells, sourceless callables and unreachable chains without evaluating user code during discovery.
- [ ] **14.2** Separate parent and child namespaces for repeated calls to the same compiled child. Compare inherited, disabled and explicitly supplied persistence. Check a second thread never inherits the first child’s state.
- [ ] **14.3** Route one Command.PARENT from a child to the proper parent. Verify shared-key reducers, update order and sibling tasks. Match the error when the command has no parent.
- [ ] **14.4** Bind get_state and get_state_history with and without subgraphs. Compare next, tasks, values, interrupts, created_at, config, metadata and parent_config using the upstream matchers. Check pagination independently.
- [ ] **14.5** Select an older checkpoint by ID and update exactly one node. Test as_node inference and ambiguity. Compare old head, new branch, task reuse and replay. Preserve completed peer writes across a failing sibling.
- [ ] **14.6** Apply one bulk_update_state superstep followed by another. Test copy, input, END and invalid sequences separately. Compare the resulting history with the individual operations.
- [ ] **14.7** Resume a nested paused task after concurrent sibling work. Keep parent checkpoint mapping and child stream namespace consistent. Compare sync and async time-travel tests on each selected saver.

## 15 Streams and event projections

Requires 09–11 and 14. Work in `libs/langgraph/langgraph/{stream,pregel}/`. Keep the supplied local v3 E2E fake models. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **15.1** Return the selected v1 or v2 invoke and stream shape. Cover one mode, multiple modes and a namespace separately. Verify tuple arity, envelope keys, output and interrupt representation with `test_stream_events_v3.py`.
- [ ] **15.2** Implement one local StreamChannel transition. Check subscription timing, second subscriber, drain on consumption, push after close and fail-after-buffer behavior in `test_pregel_stream_events_v3.py`. Repeat with async iteration.
- [ ] **15.3** Add the named channel’s wire callback and binding validation. Check double bind, wrong iterator kind and missing wire separately. Guard access to uninitialized projections against recursive attribute lookup.
- [ ] **15.4** Preserve registration order within each transformer lane. A before_builtins transformer modifies text before MessagesTransformer snapshots it. Test required modes, consumption, data transformation and fresh per-run state.
- [ ] **15.5** Convert exactly one raw event into its protocol shape. Check namespace, timestamp and payload, including absent versus empty interrupt fields. Exercise lifecycle, tasks, debug metadata filtering and custom writes independently.
- [ ] **15.6** Gate two producers so the second-registered stream emits first. Verify interleave arrival order, empty producers, failure and cancellation in `test_interleave_arrival_order.py`. Keep commit ordering independent.
- [ ] **15.7** Reconstruct one message across chunks and the whole-message fallback. Match IDs, tool call arguments, tags and namespace. Verify repeated callbacks cannot double-emit the terminal message.
- [ ] **15.8** Scope subgraph events by path. Subscribe to a parent and one child concurrently. Check child close, parent output, raw stream and lifecycle after interrupt. Verify no leaked events from the sibling namespace.
- [ ] **15.9** Exercise `test_stream_events_v3_e2e.py` one projection per pass. Use the same run for all consumers when the case requires it. Test keyword forwarding, output after consumption, cancellation and pending producer cleanup.

## 16 Callbacks, tracing and privacy

Requires 03, 10 and 15. Work in `libs/langgraph/langgraph/callbacks.py`, `_internal/_config.py` and `pregel/main.py`. Use the original local tracer and mock client. Disable outbound LangSmith traffic. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **16.1** Accept one supplied callback list or manager and propagate inherited tags and metadata to one node. Check original handlers for mutation and duplicate starts. Preserve the runtime’s explicit callback merge precedence.
- [ ] **16.2** Link a nested graph through a traceable function. Require one trace ID, correct parent_run_id links and dotted_order prefixes. Flush callbacks and compare recorded posts in the M02 probe.
- [ ] **16.3** Apply TracePolicy to a recorded input or output. Compare the scrubbed tracer payload to the original graph result, custom handler and unmodified message stream. Exercise a processor failure with no payload leakage.
- [ ] **16.4** Cancel at node end. Ensure the corresponding run closes exactly once, exceptions surface at the right boundary and the next invocation has no inherited trace context. Repeat with concurrent threads.

## 17 Tool execution

Requires 08, 11 and 15. Work in `libs/prebuilt/langgraph/prebuilt/{tool_node,tool_validator,_tool_call_transformer}.py`. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **17.1** Normalize one ToolNode input shape at a time. Preserve tool_call_id, raw arguments and the correct list, dictionary or tool-call output format. Check no-tool and invalid last-message cases.
- [ ] **17.2** Resolve InjectedState, a single field and a NotRequired field separately. Cover TypedDict, dataclass and Pydantic variants. Compare Send payload with edge input and exclude injected parameters from the model schema.
- [ ] **17.3** Bind store, runtime, config, context and writer as declared. Check missing store and unavailable fields with the original error text. Prevent values leaking to a second call.
- [ ] **17.4** Construct ToolCallRequest before rejecting an unknown name. Allow the interceptor to observe tool=None and short-circuit. Proceed to the unregistered fallback only if the handler requests execution.
- [ ] **17.5** Compare the handler protocol for one transition in `test_on_tool_call.py`. Exercise argument replacement, direct response, retry, no result and a second result as separate tests. Preserve Command returns and exception propagation.
- [ ] **17.6** Separate argument validation from tool-body failure. Match the chosen handle_tool_errors mode, filtered validation details, status and named message. Propagate graph interrupts without turning them into ToolMessage failures.
- [ ] **17.7** Run two tools that finish in reverse order. Compare output slots to input order and emitted progress to observed event order. Check that Command updates include required matching tool acknowledgements.
- [ ] **17.8** Emit start, progress, success and error events through the selected transformer. Inspect the event’s namespace and call identity. Compare cancellation, streaming and the checkpoint name of a graph launched inside a tool.

## 18 Prebuilt agents and large graphs

Requires 14–17. Work in `libs/prebuilt/langgraph/prebuilt/{__init__,chat_agent_executor,interrupt,tool_validator}.py`. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **18.1** Create the smallest model-only agent with the supplied fake model. Match the Python callable and visible closure variables. Verify state input, first assistant message and END routing before binding tools.
- [ ] **18.2** Validate a model’s existing bound tools. Reject mismatches at construction. For one valid call compare the exact tool list and resulting tool message. Cover a dynamic model in its own case.
- [ ] **18.3** Route one v1 and one v2 tool turn separately. Check direct return, remaining-step behavior and pause/resume with multiple pending calls, preserving per-call identity.
- [ ] **18.4** Add one pre-model or post-model hook. Compare model input versus persisted messages. Then test a response-format edge and check the matching graph snapshot. Do not refresh snapshots.
- [ ] **18.5** Expose ValidationNode using the original schema dispatch and deprecation warning. Exercise the version-appropriate model class and preserve the caller’s warning location.
- [ ] **18.6** Re-run the large sync and async graph packs by ID, including nested weather, fan-out and prebuilt cases routed to other tracks. Capture the first differing superstep. Assign that one transition back to its owning track.

## 19 Python SDK and client surface

Requires 01.1–01.7. Work in `libs/sdk-py/langgraph_sdk/client.py` and its _async, _sync and _shared packages. Keep HTTP clients injectable. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **19.1** Under `libs/sdk-py/langgraph_sdk/` build one private request value with method, path, headers and optional body. Verify an omitted body stays distinct from a JSON null through the Python httpx adapter.
- [ ] **19.2** Expose one Python client method pair with real definitions and overloads in _async and _sync modules. Check inspect.signature and inspect.getfile, normalized annotations and public class dictionaries. Compare the exact nonempty method set against upstream before accepting `test_api_parity.py`.
- [ ] **19.3** Implement one assistants, threads, runs, store or cron operation per importing test. Compare URL component quoting, payload, optional parameters, caller headers and response type via MockTransport. Repeat on the matching sync method.
- [ ] **19.4** Match the selected auth hook or encryption decorator. Validate duplicate handlers and wrong signatures, preserve the original decorated function and expose the inspected overload source. Check DecryptResult replacement handling as its own case.
- [ ] **19.5** Match API-key auto-load opt-out and per-call override rules using dummy fixture values. Check caller versus environment precedence and redact diagnostic output. Verify SDK tracing with synthetic headers and no trace uploads.
- [ ] **19.6** Preserve one SDK schema or serde conversion, including unknown fields and exception type. Test priority, error payloads, cache behavior and client export lists using their own target IDs.
- [ ] **19.7** Verify context manager entry/exit and close versus aclose for owned and borrowed clients. Check both class families against upstream. Also run the static method checker in 25.3.

## 20 SDK transport, replay and projections

Requires 19. Work in `libs/sdk-py/langgraph_sdk/stream/` and its transport package. Use the streaming tests’ fake servers and replay fixtures. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **20.1** Decode a fragmented SSE event. Check split Unicode, CRLF, multiple data lines, blank comments, reset IDs and end of input independently. Compare emitted bytes and IDs before request retry.
- [ ] **20.2** Propagate the correct Last-Event-ID and caller cursor across one HTTP reconnect. Exercise empty ID, initial disconnect and stale duplicate delivery. Compare retries and cleanup on terminal status.
- [ ] **20.3** Open a single WebSocket through the injected connector. Compare path encoding, headers, handshake, text and binary messages, close code and exception propagation for the selected case.
- [ ] **20.4** Implement a multi-cursor buffer with two readers. Advance one reader ahead, then close it. Check retention for the slower reader, cursor boundaries, unsubscribe and terminal failure after buffered data.
- [ ] **20.5** Test controller rotation and close. Wait for old transport cleanup, allow only the live generation to publish and release tasks even on cancellation. Compare shared stream and scoped handles separately.
- [ ] **20.6** Project one stream event to values, lifecycle, messages, tool calls, output or extensions. Check scoping, subscription timing and terminal sentinel for that projection. Exercise errors and interrupt pauses separately.
- [ ] **20.7** Run `test_replay_conformance.py` and each caller of `assert_transport_replays.py`. Compare buffered event replay on HTTP and WebSocket where present. Exercise the separate sync fake server and verify background threads exit.
- [ ] **20.8** Take the matching sync controller or thread case. Verify first-event delivery, reconnect, context exit, explicit close and pending exception ordering individually. Do not infer synchronous parity from async results.

## 21 RemoteGraph

Requires 14, 15, 19 and 20. Work in `libs/langgraph/langgraph/pregel/{remote,_remote_run_stream}.py` and `libs/sdk-py/langgraph_sdk/`. Use the core dev stack where required. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **21.1** Expose configuration cloning and merging on RemoteGraph. Strip local-only fields before wire conversion. Verify caller config remains unchanged and that context, metadata and strict resume settings match the selected mock’s recorded arguments.
- [ ] **21.2** Route one operation through the injected SDK runs or threads client. Compare graph ID, thread ID, version, durability, interrupt options and payload. Reject any extra endpoint, alias or payload key.
- [ ] **21.3** Convert one remote graph, snapshot, task or history response into the expected Python structure. Check missing fields and namespace prefixes with parameterized mock responses.
- [ ] **21.4** Translate a streaming interrupt, caller cancellation or remote error into its local exception and output. Preserve debug and message multiplexing and v3 projection scoping. Verify connection close in sync and async cases.
- [ ] **21.5** Run one local server-backed RemoteGraph case through `tests/example_app/langgraph.json`. Independently test the SDK integration remote graph under 24 and the manual deployment under M03. Record the loaded candidate in both client and graph process.

## 22 CLI configuration, packaging and local commands

Requires 01.1–01.7. Work in `libs/cli/langgraph_cli/{cli,config,docker,templates}.py`. Preserve the exact Click objects and unit test patch points. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **22.1** Expose only the pinned `langgraph = langgraph_cli.cli:cli` console entry in `libs/cli/pyproject.toml`. Parse one help or version command with the actual Click objects expected by the fixture. Verify exit code, output streams and executable origin in an empty directory.
- [ ] **22.2** Validate one configuration field with the upstream defaults and error text. Preserve the source dictionary. Exercise a relative config path and one invalid graph specification independently.
- [ ] **22.3** Resolve local dependencies, locked workspaces and monorepo paths relative to their owning file. Test a tracked dependency change and an unrelated file. Preserve ordering and the fixture’s ignored paths.
- [ ] **22.4** Construct one Dockerfile stage or compose fragment. Compare base image, distro, pip config, install command, build command and quoted paths against the exact expected text in the selected test.
- [ ] **22.5** Match Docker capability parsing, image references, platform flags and generated environment entries. Simulate an unavailable compose implementation with the supplied double. Check the original diagnostic.
- [ ] **22.6** Build one archive in a temporary project. Compare member names, exclusion rules, content and path boundaries. Verify the input tree is unchanged. Check duplicate dependency detection separately.
- [ ] **22.7** Route one subprocess through the injected runner. Preserve stdout, stderr, signal handling and return code. Verify `test_verbose_prints_command_but_not_stdin` with a dummy token and no real credentials.
- [ ] **22.8** Implement local template selection and one new, dev, up or build command branch. Verify the URL, flags and output against unit patches. Reserve live template HEAD requests and actual images for 24.

## 23 Deployment command tests

Requires 22 and 19. Work in `libs/cli/langgraph_cli/{deploy,host_backend}.py`. Keep Docker and control-plane doubles active. No external deployments. Check the exact A row, its Rust projection via 28.2 and the selected upstream ID via 00.6.

- [ ] **23.1** Parse one agent server ID, alias or selector. Compare help, mutual exclusions, defaults and missing-argument messages. Ensure validation errors occur before the first control-plane request.
- [ ] **23.2** Build one request to the injected host backend. Check region, organization, workspace, auth headers and pagination. Feed a non-2xx response. Match status detail and provider-specific hint rules.
- [ ] **23.3** Trace one create or update flow against ControlPlaneDouble. Compare operation order, source config and selected revision. Test a rejected creation and prove no image push follows.
- [ ] **23.4** Compare registry and upload paths with DockerDouble. Check dry run, temporary file cleanup and redacted credentials on failures. Reject outbound traffic outside the doubles.
- [ ] **23.5** Convert one monitoring status, log page or metrics bucket using deployment_metrics.json. Check time windows, units, cursor behavior, empty results and tabular output one case at a time.
- [ ] **23.6** Exercise one simulated stop, deletion, retry or cancellation path. Match prompt defaults and exit code. Check no follow-up request after an aborted confirmation. Keep analytics disabled.

## 24 Live integration and examples

Requires 18 and 20–23. Read the RUNBOOK service table. Use `parity/services/` and a test-only Node binding in the control checkout. Keep the candidate example and sdk-js relocation notice unchanged. Verify every process that owns the tested behavior.

- [ ] **24.1** Stage the SDK Compose project and unchanged four graph fixtures. In an isolated candidate build context install the candidate distributions last. Capture installed versions, binary revision and graph-worker import paths. Match graph registration to integration/langgraph.json.
- [ ] **24.2** Require HTTP 200 on /ok before selecting integration tests. Stop the disposable API and verify the gate fails before pytest can auto-skip. Restart and prove a single agent run enters the paired native binary in that worker.
- [ ] **24.3** Take one SDK integration node with `-m integration`. Exercise its real assistant, thread, run, cron, store or factory behavior. Keep the 55 IDs separate from the SDK unit lane. Restore the owned stack between incompatible scenarios.
- [ ] **24.4** Take one S row. Run the unchanged program and check both its async and sync sections, including terminal output and responder cleanup. Track each half independently and require process exit 0.
- [ ] **24.5** Run one CLI template HEAD case against its supplied URL. Require 302. If offline or upstream changed, preserve response evidence and mark blocked or baseline divergence. Never substitute a mock for this lane.
- [ ] **24.6** Build one W tag on the listed Python version using its exact arguments. For a service row use the corresponding image and upstream readiness script. Preserve fresh image identity, H’s dependency pins and I’s expected-resolution diagnostics. These jobs certify the candidate CLI. Runtime checks use separate images.
- [ ] **24.7** Bind Annotation.Root and the message annotation used by `libs/cli/js-examples/src/agent/state.ts` through a small Node adapter. Verify defaults and calls into Juncture’s reducer on two distinct inputs. Preserve JS message objects.
- [ ] **24.8** Bind one StateGraph with addNode, addEdge, addConditionalEdges, compile and invoke using the same Rust engine. Register one method at a time using the example graph as consumer. Check one callback enters JS and the next route returns to Rust.
- [ ] **24.9** Stage the JS example with the candidate module resolving at @langchain/langgraph. Keep original tests, graph and route unchanged. Run each J ID by path, requiring exactly one assertion result for the named test. Record pure route evidence separately from invocation provenance.

## 25 Release evidence and regression protection

Requires 00–24 and 26–29, with 30.1–30.7 before 25.8. Use the external control checkout for extra CI jobs. Reproduce the pinned workflow paths and jobs under .github. Review the [complete matrix](RUNBOOK.md). Each item covers one library, interpreter, backend or named check. Keep publication outside this plan.

- [ ] **25.1** Recollect a single library in a fresh reference environment and its isolated candidate environment. Compare raw IDs and branch conditions with the pinned ledger before running. Reject path filters, cached last-failed selections and missing fixture variants.
- [ ] **25.2** Run one full matrix cell, initially serial, then with the upstream parallel flags where used. Verify setup/call/teardown, all four manual controls, skip accounting, snapshot matches and absence of unexpected generated files. Repeat across all cells and strict MsgPack.
- [ ] **25.3** Run the SDK method script in a staged tree pointed at candidate source. Compare implementation class sets separately. Run the CLI schema generation and Wolfi checks as independent CI jobs. Check lint and type diagnostics per library.
- [ ] **25.4** For one R row build and install locally without caches. Verify imports, namespace isolation and metadata before and after adding test dependencies. Check wheel origin again after the full test job.
- [ ] **25.5** Reconcile each B timing and separately label L helper measurements. Verify all D scenarios. Check each E doc example separately from the pytest totals. Record performance against the matching reference environment without inventing a threshold.
- [ ] **25.6** Compare one historical CI obligation from RUNBOOK to its replacement. Execute surviving regressions in the new native tree. Record the upstream contract, negative controls and approvals for each retired check. Legacy names, layouts and semantics cannot override the reference.
- [ ] **25.7** In the control checkout implement a required aggregate over every matrix report, F, X, A, N, I and behavior ID. Validate the checker on fixtures before final reconciliation in 30.7. Check it after skipped and failed jobs too. Delete a report and change a binary fingerprint in independent probes. Both must fail the aggregate.
- [ ] **25.8** Audit all implementation and evidence IDs against the final paired revisions. Keep the final 30.8 report open until this audit completes. Verify exact layout, ownership, naming and API reports from 30 before claiming parity. Re-run changed modules and then the full suite from clean trees. Publish only a local evidence summary with exact counts, residual failures, manual evidence, version pins and provenance. Claim full parity only at the RUNBOOK exit gate.

## 26 Repository layout and pairing

Requires the two pinned Git histories. Start here. Follow [IDENTITY](IDENTITY.md). F covers one required path and X covers one historical path to remove. Run `python3 Roadmap/identity.py "$CANDIDATE"` from the external control checkout. A partial candidate must report the outstanding differences.

- [x] **26.1** Preserve an independent control checkout containing this plan, the Juncture baseline objects and the sibling reference. In a separate worktree for migration set CANDIDATE to its absolute root. Compare its initial HEAD to the baseline. Expect 709 missing paths, 454 surplus paths and five shared entries needing review at the published starting revision. Never modify the oracle. The baseline counts and current clean worktree/pair identities are recorded in the [identity audit](evidence/76ba945/identity-audit.md).
- [x] **26.2** Record `git ls-tree -rz --full-tree HEAD` for one side at a time. Compare raw path bytes, object kinds, case and executable modes to every F row. Rename only the case of one path in a disposable tree. Expect one missing and one extra. Restore the fixture, repeat for an executable bit and verify a single mode mismatch. Current-pair 714-path raw tree parity and both disposable mutants are recorded in the [identity audit](evidence/76ba945/identity-audit.md).
- [x] **26.3** Assign an F or X row to every starting path. Link each old file to its native uses, tests, migration notes and replacement owner or explicit retirement. A new surplus file after the baseline needs an additional removal record. Check an unknown tracked file cannot bypass comparison by changing .gitignore. The 454-row crosswalk, exact N/P reference checks, six source-body reviews and ignored-path negative control are recorded in the [identity audit](evidence/76ba945/identity-audit.md) and validated by `python Roadmap/parity/path_crosswalk.py`.
- [x] **26.4** Recreate one frozen F path at a time at the exact location and Git mode. Use its pinned blob and notices. Check one missing relative dependency and one changed snapshot before accepting the individual comparison. Keep all product bodies on the implementation queue. F0555 and F0443 pass their exact pinned-file checks; disposable missing-dependency and changed-snapshot controls are recorded in the [identity audit](evidence/76ba945/identity-audit.md).
- [x] **26.5** Match the selected library root, metadata and namespace package boundaries. Verify the library is importable from a clean installation as soon as its implementation lands. Catch an added root __init__.py that masks another wheel. Do not populate missing modules with placeholders. Fresh core/checkpoint wheels preserve the two-root namespace, a clean dependency sync imports `StateGraph` and `BaseCheckpointSaver`, and an added root initializer masks the second wheel as expected. See the [namespace probe receipt](evidence/76ba945/namespace-wheel-probe.json).
- [ ] **26.6** In the same repository prepare a separate native revision with the projected sources and manifests in IDENTITY. Start with the LastValue owner and the langgraph manifest. Use an isolated Cargo target directory. Record the expected missing projections during development. A changed module stem must fail the native path audit. The current `langgraph` source at `2827438` adds native managed-value class checks under `managed/base.rs`, builds from the paired workspace, passes 13 Rust tests, Clippy and formatting, and passes upstream `test_managed_values.py` plus the full no-service core suite with 3,524 passes. Its native tree has 175 required paths missing, no extras and one workspace-membership mismatch. Keep this gate open until the complete 199-path native tree and all seven manifests and workspace members are present. See the [current identity audit](evidence/5a502c4/identity-audit.md).
- [x] **26.7** Pair a candidate revision with its native commit by the immutable receipt in IDENTITY. Use `python3 Roadmap/identity.py "$CANDIDATE" --paired` to check the linkage. Implement extraction and independent receipt verification under `parity/pair.py` in the control checkout. In a clean clone select the recorded object by full SHA, verify reachability and build it in a temporary directory. Replace the expected SHA with the previous build. Require failure before installation. The exact f75340d pair was inspected and built from a clean clone; its receipt verified, and a receipt carrying the previous artifact digest was rejected. See [exact-pair evidence](evidence/c848657/README.md).
- [ ] **26.8** Rehearse the paired build on a disposable Rust fixture from an empty checkout without an already installed LangGraph. Repeat with the first real operation in 01.1 and with the full package set before release. Keep the ordinary library commands, frozen manifests, Make targets and import paths intact. Compare tracked paths before and after the build. Missing native input must fail explicitly. Never fall back to a public wheel or an alternate Python engine.

## 27 Exact Python API and naming

Requires 26.1–26.3. A identifies one declaration and F identifies its owning module. Use `python3 Roadmap/guide.py find --track 27 NAME` and the static file comparison. Build the runtime probe in the control checkout. Run one side at a time. Finish each A assignment alongside its behavior in 01–24.

- [ ] **27.1** Select one of the 208 package modules, including those with no I rows or no declarations. Match the module, qualified name and F path to the exact owning distribution. For a namespace, compare all contributing directories and the absence of an initializer. Test one missing contributor.
- [ ] **27.2** Match one A header, field, guarded import, deletion or overload occurrence in source order. Compare against the exact declaration in the reference file. Remove a keyword-only star, change a default and swap two overloads in separate negative fixtures. Each must be reported before runtime probes.
- [ ] **27.3** Implement `parity/surface.py --side oracle|candidate --python X.Y --id Fnnnn|Annnnn`. Install the probe into the isolated interpreter. Collect one owner without importing the other side. Compare module and class dictionaries, descriptors, MRO, slots, signatures, annotations and callable kind as defined in IDENTITY. Add one dynamic attribute via setattr in a fixture and detect it.
- [ ] **27.4** For one package compare __all__ presence, value and order, star imports, direct imports, lazy attributes, aliases, warnings and canonical object identity. Check A03640 against A03884. Adding StateGraph at the namespace root or CompiledStateGraph to langgraph.graph must fail. Preserve the actual MemorySaver alias at its defining location.
- [ ] **27.5** For one method compare an accepted and a rejected binding, positional-only and keyword-only rules, argument spelling, exact default and return object. Probe the actual constructor with deprecated arguments. Test an unrecognized old option against the oracle, including whether it is ignored, warned about or rejected. Never infer acceptance from **kwargs alone.
- [ ] **27.6** Compare one model field or record to the pinned type. Check TypedDict required and optional keys, dataclass order, enum values, aliases, default factories, sentinel identity and JSON schema as applicable. Mutate one wire key and check request and response directions independently.
- [ ] **27.7** Check a descriptor, decorator, overload, context manager, generator or coroutine on its actual owner. Inspect unwrapped signatures, exception hierarchy, args, warning location and traceback attribution. Include inherited methods, sync and async iterator termination, pickle resolution and source-visible methods when supported. A sync wrapper returning a coroutine must fail a coroutine-function probe.
- [ ] **27.8** Repeat each module under the supported interpreters, both dependency-present and valid dependency-absent conditions and applicable import orders. Compare type-only and lazy branches separately. Record every runtime-only symbol against its F ID. Require exact two-way sets and independent negative probes even for untested names.

## 28 Rust API migration

Requires 26.6 and 27.1–27.2. N identifies one historical declaration or re-export. The exact A owner and reference behavior govern each replacement. Run one external consumer and its compile-fail control under `parity/native.py` as specified in IDENTITY. Check the corresponding native module under libs. Legacy source locations are read-only evidence.

- [ ] **28.1** Capture one baseline library with rustdoc JSON as described in IDENTITY. Reconcile all eight using `python3 Roadmap/rust_inventory.py "$RUSTDOC_JSON"`. Add default, feature-specific, target-specific and downstream visibility checks to the migration evidence. Find one macro or wildcard path that requires expansion beyond a listed declaration.
- [ ] **28.2** Implement `parity/native.py --id Nnnnn|Annnnn` to compile isolated downstream probes. Audit module paths, item kind, spelling, arguments, receivers, generic bounds and visibility. Resolve re-export chains through to definitions. For one old use require the expected unresolved-path diagnostic. A missing dependency or unrelated error cannot count. Compile the chosen replacement where one exists.
- [ ] **28.3** Replace one StateGraph constructor or builder use from N0963–N0985 using the matching A declarations. Test the schema requirement, action inference, return of the builder and argument binding. Lift supported configuration into add_node or compile. Any old convenience operation without a reference declaration must disappear, including its feature-gated aliases.
- [ ] **28.4** Migrate one compiled-graph consumer to CompiledStateGraph and the owning Pregel contract. For N0992 use A05560–A05563. Require ainvoke on the actual owner, check awaitability and reject invoke_async. Test Command-based resume on a separate row. Compare state, stream and history pairs individually.
- [ ] **28.5** Move one saver, channel, store or serializer operation to its exact owner. Compare its generic and record schema, method ownership and data shape. Test sync and async names separately and check the inherited capability matrix in RUNBOOK. Prevent a broad prelude from re-exporting unrelated provider classes.
- [ ] **28.6** Check one remaining error, tool, trace, client, CLI, macro, enum variant or public field against the A ledger. Map by observable responsibility. If no corresponding public API exists, remove it from all public paths. Preserve underlying implementation privately only where used, and archive unrelated functionality outside the candidate.
- [ ] **28.7** Compare the complete resolved Rust public graph against the target projection in both directions. Test a legacy alias revived by one feature. Repeat with default, minimal, all supported features and relevant platform configurations. Detect generated, glob, trait, macro, doc-hidden and extension exports using both metadata and downstream compiler probes.
- [ ] **28.8** Run one example or dependent package migration without a compatibility import. Require identical call order, errors and output. Record old path, new owner, affected calls, deprecation history and removal point. Reject any unresolved N row, unrecognized public item or untested Rust projection. Keep the migration report in the control checkout.

## 29 Packaging, tools and observable conventions

Requires 01.1–01.7 and the corresponding owner implementation. Run one owner per assignment with `python3 parity/wheels.py --lib LIB --python X.Y`, the staged library’s Make targets and its R ID. Keep build receipts separate from public metadata.

- [ ] **29.1** Compare one of the eight distributions to its manifest and built reference metadata. Match name, version and source, Python constraint, dependencies, markers, extras, scripts, package data and typing markers. Fail a renamed distribution or a new advertised dependency. Do not add a separate runtime distribution.
- [ ] **29.2** Compare one wheel, sdist and editable installation with the same reference mode. Verify namespace ownership, uninstall order, fresh-build import origins and importable modules. Require the paired implementation after a fresh offline install with its build inputs. An extra Python extension import or an unexpected .dist-info directory fails.
- [ ] **29.3** Compare one CLI command tree node using the actual Click objects, including names, aliases, argument order, flags, environment fallback, help, output streams, completion and exit status. Check `python -m langgraph_cli` and the installed langgraph command independently. A new command spelling fails even if the old one works.
- [ ] **29.4** Recreate one configuration or generated artifact from the actual CLI. Compare file name, path resolution, JSON Schema, default values, validation diagnostics, compose and Dockerfile output, generated locks and working directory effects. Use a disposable directory and supplied deployments only.
- [ ] **29.5** Compare one SDK wire exchange against the injected transport. Check URL, HTTP method, header names and values, omitted fields, event and error types, authentication precedence and retry semantics. Include one WebSocket or replay frame with namespace and cursor. Match each public sync and async class separately.
- [ ] **29.6** Compare one environment setting, logger, warning, callback, trace field, namespace separator, serialization tag, SQL column or cache key against the actual owner. Probe unset, explicit, malformed and legacy input where supported. Preserve LangSmith parentage and secret redaction. Avoid introducing Juncture-prefixed knobs.
- [ ] **29.7** Match one repository command, CI job, example, doc link, fixture path, notebook reference or JS import. Execute the local safe part from its pinned cwd. Compare workflow triggers, matrices, version sources and failure behavior. Keep the relocated sdk-js directory exact. No publication or deployment.
- [ ] **29.8** Verify ownership across installations with all eight libraries together and each supported standalone environment. Enumerate import paths, entry points and dependency graph edges. Simulate an outdated editable source and fail the origin check. Reconcile all R and I rows before package sign-off.

## 30 Removal, clean builds and sign-off

Requires the corresponding 26–29 owners. Prepare X decisions early. Only cut over after porting behavior, consumers, data and tests. Use `python3 Roadmap/identity.py "$CANDIDATE"` from the control checkout and the complete RUNBOOK matrix. Work on disposable branches until the paired evidence is complete.

- [ ] **30.1** For one X row verify the old path, hash, callers, ownership and tests at the starting pin. Archive its history and any required design evidence separately. Identify the exact replacement and its F, A and N rows or record why it has none. Do not remove the only working copy of a migration tool.
- [ ] **30.2** For one obsolete public contract document the migration, replacement, deprecation and removal release in the control history. Verify a migrated consumer and a rejected legacy use. Preserve upstream deprecations and existing aliases. The final target has no additional alias or legacy mode.
- [ ] **30.3** For one stored data shape create a disposable backup, import a copy into the exact LangGraph format and check both read directions where supported. Compare ordering, types, namespace, parent, pending writes and timestamps. Demonstrate rollback on a corrupt record. No automatic changes to user data.
- [ ] **30.4** Remove one remaining historical path or export on the migration branch. Check tracked consumers and docs. Repeat for all X IDs and later additions. Preserve Roadmap and the harness in the control checkout. No ignored, generated, vendor or symlink shortcut may supply a missing product path.
- [ ] **30.5** From a clean clone of the actual default candidate revision inspect every Git entry without exclusions and compare the native revision separately. Reject a case-only mismatch, changed mode, added initializer, untracked fixture dependency or missing native pin. Rebuild without local caches and verify the same pair again.
- [ ] **30.6** Compare the exact static and runtime public sets, including negative assertions for all extra Rust, Python and CLI names. Review changed root content, license attribution and build receipts. Missing evidence, unresolved dynamic exports or unknown differences block acceptance.
- [ ] **30.7** Run 25.1–25.7 on the clean pair with both conformance profiles and original wrappers. Enforce separate production and test-only evidence. Recheck all old IDs and new decisions, rejected mutants, frozen inputs and no product fallback. Require the same pair across all reports.
- [ ] **30.8** After 25.8, produce a local cutover report with every path, declaration, native projection, old use, runtime-only member, package and behavior outcome. Verify recovery from the preserved pre-migration snapshot in isolation. Keep upstream failures and service blocks visible. No public release, overwrite or branch switch is authorized here.
