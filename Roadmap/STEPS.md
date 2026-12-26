# Juncture compatibility implementation plan

**For agentic workers** — Use Superpowers executing-plans or subagent-driven-development when available. Run one unchecked ID per assignment. Keep the [design](DESIGN.md) and [test procedure](RUNBOOK.md) with the task. This file defines proposed interfaces. The only tools delivered today are for reading and auditing the roadmap.

**Goal** — Run the complete pinned LangGraph suite through Juncture while keeping Juncture’s own contracts green.

**Architecture** — Keep execution and state transitions in Rust. Bind Python’s observable signatures, object identity, introspection and injected I/O in thin adapters. Use the existing API server as a separate test dependency and prove that the loaded graph uses Juncture. Keep an unmodified reference run for comparison.

**Stack** — Rust 2024, MSRV 1.88, Cargo resolver 2, Tokio, PyO3, maturin, CPython 3.11–3.14, pytest, SQL, Redis, Docker Compose, Node and Jest. New paths are proposals relative to Juncture. Paths starting in `libs/` or `.github/scripts/` point to the sibling LangGraph tree unless explicitly staged.

## Global constraints

Read the named upstream behavior first. Add one failing regression named after the task, observe the intended failure, then make the narrowest fix and rerun it. When behavior is already correct, retain the passing evidence without rewriting it. Run the exact upstream item once imports are ready. Keep a separate result for the full file. No test edits, fixture substitutions, snapshot rewrites, blanket warnings filters, fake capabilities or reference delegation. Keep every failure visible. Follow the [evidence rules](RUNBOOK.md) for all tasks.

Each track lists earlier **foundations** required to start it. Within a track, take the numbered steps in order. A foundation is ready once its local probes pass. The entire upstream pack can depend on later tracks. Queue those items with the missing ID, keep building the later foundations and return to them before sign-off. For example, the saver history API precedes the graph replay tests. Do not deadlock the plan by requiring the latter to start the former.

## Review focus

- A passing import might come from an editable dependency or a subprocess. Exercise a poisoned import path in 00.4 and remove the native library in 01.3.
- Parallel workers can finish out of order. Distinguish commit order from delivery order in 09.5 and 15.6.
- A failed background save can expose phantom transcript history. Inject the failure in 13.5.
- A resumed task can answer a sibling’s question. Send a stale ID in 11.6.
- An empty capability report or a skipped service can pass CI. Remove an override in 07.2 and stop the API in 24.2.

## 00 Evidence and isolation

Requires none. Work in new `parity/`. Test each helper in `parity/tests/test_harness.py` using `python3 -m unittest discover -s parity/tests -v`. These scripts orchestrate tests only. Never import an oracle module in a candidate process.

- [ ] **00.1** Create `parity/pins.json` with both base SHAs from README, current candidate SHA and each lock digest. Implement `verify_tree(root: Path, sha: str) -> None` in `parity/pins.py`. A changed copied test or symlink outside the stage must fail before collection.
- [ ] **00.2** Implement `stage(lib: str, side: str, dest: Path) -> Path` in `parity/stage.py`. Copy one library’s tests, conftests, snapshots, pyproject and relative fixtures into a fresh matching tree. Include CLI examples, hidden files, JS configs, schemas, SDK integration graphs and bench modules as applicable. Diff every staged input hash. Copy production Python only into the oracle.
- [ ] **00.3** Add `parity/env.py` to build a single per-side, per-library, per-interpreter environment from a frozen lock. Verify a fresh candidate cannot import upstream packages before wheel installation. Preserve third-party test extras and remove editable paths. Record installed distribution locations and versions on each side.
- [ ] **00.4** Add `parity/origin.py` to validate module files, namespace search paths and wheel RECORDs against approved roots. Inject an oracle path into a candidate child process. Expect a provenance error naming the offending file. Exempt only test code and the unchanged conformance runner.
- [ ] **00.5** Build `parity/report.py` as a pytest plugin. Emit a record for collection, setup, call and teardown with exact node ID, parameters, markers and outcomes. Include collection failures, deselections, retries and worker IDs. Simulate a skipped setup and a teardown failure. Neither may become a pass.
- [ ] **00.6** Implement the `parity/run.py` interface in RUNBOOK for one P ID using an argument array and the staged cwd. Validate row and version before launching. A selector containing spaces or brackets must select exactly one test. Zero matches or two matches must fail.
- [ ] **00.7** Add `parity/reconcile.py` to compare expected and observed ID multisets per lane. Reject duplicate reports, unknown cases, wrong interpreters, missing calls, exhausted retries and incomplete worker logs. Remove one collected item from a synthetic report to prove detection.
- [ ] **00.8** Extend the launcher to full library files and matrix lanes. Reproduce the reference collection with `Roadmap/collect.py` and `Roadmap/guide.py compare`. Baseline any import errors before making product changes. Store records outside both repos.
- [ ] **00.9** Add `parity/resources.py` to allocate a disposable runner per service group. Check port ownership and health before any test. On SIGTERM tear down only resources created by this invocation. Test with an occupied port and require a refusal without contacting or clearing that service.

## 01 Python and Rust boundary

Requires 00. Work under new `compat/` as an isolated Cargo workspace with its own lock, path dependencies on Juncture and native-only build tools. Use `cargo test --manifest-path compat/Cargo.toml` for libraries and a wheel smoke test for Python linkage. Keep the public crate dependency graph free of Python.

- [ ] **01.1** Define `compat/native/Cargo.toml` and `compat/native/src/lib.rs` for a PyO3 extension named `_juncture`. Return a compiled candidate revision through `build_id() -> str`. Build and import a wheel on 3.12. Confirm the value comes from the binary even after removing build environment variables.
- [ ] **01.2** Define `compat/python/` packaging for the namespace portions in DESIGN. Build one owner wheel at a time via `parity/wheels.py`. Install checkpoint then core and reverse that order. Both must import. Uninstalling one may not remove the other’s files.
- [ ] **01.3** Add a test-only operation counter keyed by native entry and process to `compat/native/src/probe.rs`. Call a real operation on two distinct inputs. Expect two linked observations. In a separate disposable install hide the extension and prove the operation fails. Never count module initialization as execution.
- [ ] **01.4** Implement `Slot<V> { Missing, Present(V) }` for compatibility values in `compat/native/src/value.rs`. Round-trip MISSING, None, False, 0, bytes and a non-serializable object through the Python boundary. Assert identity where the original preserves it. Keep Python handles out of durable storage.
- [ ] **01.5** Adapt the named exception from P1767 in `compat/python/langgraph/errors.py` and `compat/native/src/errors.rs`. Test class, args, cause and traceback. Add one further exception per importing test. Convert native errors at the boundary without losing the originating user exception.
- [ ] **01.6** Add sync dispatch in `compat/native/src/executor.rs`. Release the interpreter while waiting for Rust and reacquire it only for callbacks. Exercise a Python node re-entering another graph. Use a bounded timeout to detect a blocked interpreter or nested runtime.
- [ ] **01.7** Add async dispatch in the same executor with one owning event loop and captured context per invocation. Verify two simultaneous calls keep distinct ContextVars. Cancel one and check its pending task and iterator close exactly once while the sibling completes.
- [ ] **01.8** For each import row in `inventory/imports.tsv` resolve one actual symbol from its pinned source. Reproduce its public and private import path, signature, overloads and module identity only as its implementation lands. Test import from an empty cwd. Keep unresolved rows open rather than adding inert stubs.
- [ ] **01.9** Prove the first vertical case. Stage `tests/test_channels.py` with all imports satisfied by real implementations from 02–05 and 09 as needed. Run P1767 on both sides. Demonstrate a native operation and the missing-extension failure. Use a direct LastValue probe while the full module still requires other tracks.

## 02 Channels and message reducers

Requires 01.1–01.7. Start at `crates/juncture-core/src/state/{channel,messages,trait_}.rs` and `libs/langgraph/langgraph/channels/`. Add probes in `crates/juncture-core/tests/parity_channels.rs` using `cargo test -p juncture-core --test parity_channels`.

- [ ] **02.1** Implement the empty LastValue state for P1767 in a compatibility wrapper around Channel. `from_checkpoint(MISSING)` must preserve both type properties and make `get()` raise EmptyChannelError. A stored None is present.
- [ ] **02.2** In the same wrapper reject simultaneous updates [5, 6] with InvalidUpdateError before mutation. Then apply [3] followed by [4]. Restore from the checkpoint and read 4. Retain the native replace reducer contract.
- [ ] **02.3** Adapt TopicChannel for one batch containing a list and a scalar. Preserve duplicates and flatten only one level. Test empty-update clearing, a second empty update and the accumulating form against `test_topic`.
- [ ] **02.4** Adapt UntrackedChannel and EphemeralChannel separately, one ID at a time. Drive update, read, consume, empty update and restore. Check whether each is readable after the boundary and whether a checkpoint was emitted.
- [ ] **02.5** Compare the upstream named and dynamic barrier methods to NamedBarrierChannel. Deliver A twice before B. Assert only the required set releases it. Reset on consumption, then separately test the finish-only channel.
- [ ] **02.6** Add binary reducer identity and overwrite handling. Apply ordinary writes around one Overwrite, then two in one batch. Match `channels/binop.py` on result, change flag and rejection. Verify a rejected batch cannot corrupt the last snapshot.
- [ ] **02.7** Canonicalize message-like inputs and chunks on both sides of add_messages via LangChain’s supplied conversions. An input without an ID gets the expected generated ID. The output list must be fresh. Compare the original objects for intentional ID side effects.
- [ ] **02.8** Preserve replacement position by ID in `state/messages.rs`. Exercise a duplicate, removal, unknown removal (P3946) and REMOVE_ALL_MESSAGES separately. Keep the legacy native behavior available when the modes disagree.
- [ ] **02.9** Guard the large-list index with `test_add_messages_index.py`. Write a duplicate after building the index, then copy and checkpoint. Assert no index alias, stale replacement or internal metadata appears in the checkpoint.

## 03 State schemas, configuration and introspection

Requires 02. Use `crates/juncture-core/src/{graph/builder,config,node/into_node}.rs` and `compat/python/langgraph/graph/state.py`. Put probes in `crates/juncture-core/tests/parity_schema.rs` and `parity/tests/test_schema.py`. Read `libs/langgraph/langgraph/_internal/` for exact callable and field rules.

- [ ] **03.1** Build an ordered field descriptor table in `state/compat.rs` beside the typed State trait. Insert fields 0, 63, 64 and 1199. Mark only 64 changed and verify no shift overflow, truncation or spurious wake. Leave the existing derive output intact.
- [ ] **03.2** Extract one annotation shape per pass. Compare TypedDict Required and NotRequired, Annotated reducers, dataclass defaults and Pydantic aliases to `test_state.py` and `test_pydantic.py`. Reject bad schemas at the same stage and with the same warning category.
- [ ] **03.3** Bind distinct graph input, internal, node-local, context and output schemas. Feed one extra private key through a two-node graph. Confirm the receiving node sees it where declared and public output projection excludes it.
- [ ] **03.4** Reproduce the selected node signature in `compat/python/langgraph/_internal/_runnable.py`. Check positional input, config, writer, store and runtime injection separately. Test a callable object, coroutine and generator using `test_runnable.py` and `test_utils.py`.
- [ ] **03.5** Merge tags, configurable values, callbacks and metadata in `config.rs`. For one test at a time verify explicit and ambient precedence without mutating either input. Check explicit thread coordinates clear stale namespaces. Exercise environment-derived recursion limits separately.
- [ ] **03.6** Validate reserved names, missing endpoints, branches and declared Command destinations before compilation. Match error type, message and timing in `test_graph_validation` and `test_graph_validation_with_command`. Preserve warnings when methods are called after compilation.
- [ ] **03.7** Expose the managed value selected by `test_managed_values.py`. Compare its value on the penultimate and final allowed steps. Exclude managed values from persistent state and the public input schema where the source does.
- [ ] **03.8** Draw one compiled topology from `graph/topology.rs` through Python’s drawable graph API. Verify node names, edge labels, conditional flags and schema ordering against a single mapped Syrupy snapshot. Check deep expansion with a separate xray case.
- [ ] **03.9** Reproduce `test_type_checking.py` call signatures and the narrowing helpers in `test_stream_events_v3.py` in the installed typed package. Run M01. Include Python source files and `py.typed`. Verify warning stack levels with the matching deprecation case.

## 04 Serialization and caches

Requires 01.1–01.7. Read `libs/checkpoint/langgraph/checkpoint/serde/` and `libs/checkpoint/langgraph/cache/`. Use `crates/juncture-checkpoint/src/{serde,cache}.rs`, `compat/python/langgraph/checkpoint/serde/` and `cargo test -p juncture-checkpoint --all-features`.

- [ ] **04.1** Define typed serialization as a tag plus bytes. Match one None, bytes, bytearray or MsgPack case at a time. Round-trip in both directions between isolated processes using only fixture-generated data. Compare Python value type as well as equality.
- [ ] **04.2** Map one structured value from `test_jsonplus.py` per run. Preserve extension codes, constructor fields and timezone or model metadata. Compare handling of unknown tags and malformed input before adding another type.
- [ ] **04.3** Implement exact allowed-constructor matching and safe fallback behavior for the selected strict or permissive case. Check the warning count and returned data shape with a harmless sentinel. Never execute arbitrary payloads, expand trust globally or enable pickle as a shortcut.
- [ ] **04.4** Walk one graph schema for `test_serde_allowlist.py` and verify union, forward reference or nested channel membership. Keep the allowlist scoped to its graph. Repeat the strict 3.13 Pregel lane once 09 is ready.
- [ ] **04.5** Bind the established upstream encryption interface to a supported library using test keys only. Keep the native format separate. Verify successful typed decryption, failure with a wrong key and preservation of the inner serializer policy via `test_encrypted.py`.
- [ ] **04.6** Add the cache namespace and key representation. Test two identical user keys under different namespaces with batch get, miss, TTL and selective clear. Compare memory and SQLite paths independently.
- [ ] **04.7** Add Redis cache operations in `compat/native/src/cache.rs` with the supplied client and prefix. Use a dedicated disposable Redis instance. Require all 16 Redis selections and observe expiry and key isolation. Abort if ownership is uncertain because the fixture flushes DB 0.

## 05 Checkpoint records and memory

Requires 04. Read `libs/checkpoint/langgraph/checkpoint/base/__init__.py` and `memory/__init__.py` under the same checkpoint package. Work in `crates/juncture-core/src/checkpoint.rs` and `crates/juncture-checkpoint/src/{types,memory}.rs`. Use `cargo test -p juncture-checkpoint --all-features` and the memory cases.

- [ ] **05.1** Add a separate compatibility record preserving checkpoint version, identifier, timestamp, channel values and versions, versions_seen, pending sends, metadata, namespace, parent and updated channels. Round-trip an empty checkpoint and compare absent versus empty fields.
- [ ] **05.2** Add an async-trait extension for put with new_versions and put_writes with task_path. Keep existing CheckpointSaver implementers compiling. Assert dynamic dispatch through a borrowed trait object with an in-memory implementation.
- [ ] **05.3** Store one memory checkpoint under (thread, namespace, id). Return a derived config containing the new ID. Get by explicit ID and latest. Check same-ID retry, old parent linkage and isolation between two namespaces using the PUT and GET_TUPLE cases.
- [ ] **05.4** Keep unchanged channel versions on incremental put. Test adding and removing a channel and preserving versions_seen. Read the older checkpoint again to detect aliasing. Match the metadata merge and sanitized configurable fields.
- [ ] **05.5** Add pending writes keyed by task and index. Retry the same task and compare ordinary versus reserved indices, pending-write order and task_path. Verify get_tuple and list attach the same pending writes. Include the fallback get-channel-writes paths.
- [ ] **05.6** Filter before pagination. Use three IDs with intentionally inverted creation times. Check descending list, global list(None), before exclusion, metadata filter and limit against the corresponding LIST cases.
- [ ] **05.7** Implement thread deletion for all its namespaces, writes and blobs. Trigger lazy cleanup in thread A while B has valid writes. Verify B remains readable and repeated deletion is harmless. Check consistent tuple key ordering.
- [ ] **05.8** Add the matching Python InMemorySaver and alias with sync and async iterators. Exercise subclass overrides and context management. Verify a failing save crosses the await boundary intact and cancellation closes the iterator.

## 06 SQLite and PostgreSQL

Requires 05. Work under `crates/juncture-checkpoint/src/{sqlite,postgres}.rs` and the matching `compat/python/langgraph/checkpoint/` subpackage. Read each saver’s own Python base, migrations and fixtures. Use `cargo test -p juncture-checkpoint --all-features` with a disposable TEST_POSTGRES_URL. Run each PostgreSQL target on both pgvector versions.

- [ ] **06.1** Split compatibility tables from Juncture’s existing persistence mode. Compare SQLite setup on an empty file with the exact DDL inspected in `test_writes_task_path_migration.py`. Repeat setup without a second migration and preserve an existing row.
- [ ] **06.2** Upgrade a legacy SQLite writes table lacking task_path. Reopen it from a second connection during the specified writer lock. Check the path default, bound parameters and idempotent no-write setup. Keep failures atomic.
- [ ] **06.3** Implement one SQLite save and read on the supplied connection. Query by ID and by head across namespaces. Close and reopen the database to verify bytes, metadata, pending writes and parent linkage using the sync saver class tests.
- [ ] **06.4** Wrap the actual aiosqlite connection lifecycle for AsyncSqliteSaver. Verify async iteration, exit cleanup and the sync-on-loop rejection path using `test_aiosqlite.py`. Preserve externally owned connections.
- [ ] **06.5** Run one PostgreSQL setup migration at a time against fresh and previously migrated databases. Compare migration markers, non-null constraints, JSON encodings and embedded null handling. Use `test_sync.py` then `test_async.py`.
- [ ] **06.6** Separate pool checkout, borrowed connection, pipeline and shallow saver paths. For one fixture variant check commit, rollback and connection return after an injected error. Assert shallow history has exactly the behavior required by its parameterized case.
- [ ] **06.7** Preserve changed blobs, pending sends and task paths after a later put. Compare legacy pending-send migration and the no-channel-values query. Preserve native tests that expect old writes to be cleared in the native format.
- [ ] **06.8** Follow parents by stored links even when identifiers sort in reverse. Cross a page boundary before reaching a snapshot. Match `test_delta_parent_walk.py`, `test_delta_pagination.py` and `test_delta_plain_value_seed.py` one page-boundary case at a time.
- [ ] **06.9** Verify a plain pre-migration value seeds the first delta. Use the augmented core environment in RUNBOOK for SQLite’s two import-guarded modules and PostgreSQL’s async chain reconstruction. Treat any import skip as blocked.

## 07 All saver capabilities

Requires 05 and 06. Read `libs/checkpoint-conformance/langgraph/checkpoint/conformance/{validate,initializer,capabilities,report}.py` and `spec/`. Test with `python3 parity/conformance.py --backend memory --case put::test_put_returns_config` after 07.1. Repeat each behavior for one backend per C ID. Delta history and transcript storage precede their graph consumers in 12 and 13.

- [ ] **07.1** Add `parity/conformance.py` with the RUNBOOK interface. Load the unchanged registry, wrap a real candidate using checkpointer_test, enter its lifespan, create a fresh saver for a selected case and run the actual coroutine. Verify C001 reports its registered name and backend. Keep the standard validate run independent.
- [ ] **07.2** Capture `ProgressCallbacks.on_test_result` across `validate` with no filters and no skip_capabilities. Reconcile all 143 names per backend. Test the checker with one override removed and one repeated result. Both reports must fail regardless of passed_all().
- [ ] **07.3** Close one core saver case per pass, in PUT, GET_TUPLE, PUT_WRITES, LIST and DELETE_THREAD order. Confirm 59 names on each complete adapter. Match errors, isolation and exact returned values. Use P0304 and the two SQL wrapper tests as additional checks.
- [ ] **07.4** Implement delete_for_runs for one run in a thread with an unrelated run. Match the metadata predicate and deletion scope in `test_delete_for_runs.py`. Verify all seven variants per adapter, including missing IDs.
- [ ] **07.5** Implement copy_thread as a consistent snapshot of the requested source. Query source, destination and unrelated thread after a second write. Compare historical IDs, pending writes and parent configs to the eight copy cases.
- [ ] **07.6** Implement prune for keep_latest and delete separately. Include child namespaces, descendants and retained writes. Compare the eight capability cases, then the PostgreSQL-specific tests in `test_prune.py` and core `test_prune_postgres.py`.
- [ ] **07.7** Expose aget_delta_channel_history. For each requested channel find the nearest usable seed, include the required ancestor writes and exclude target pending writes. Check pathless and ordered paths via the ten delta cases.
- [ ] **07.8** Accept one _TranscriptWrite in aput. Save its entries atomically and store _TranscriptRef in the checkpoint. Resolve aget_transcript with ordered entries, message IDs and has_later_entries. Confirm the direct pointer case before JSON variants.
- [ ] **07.9** Use the C rows for one transcript case at a time. Preserve sequence, namespace, parent, carried versions and rollback. Distinguish invalid inputs from conflicting retries. Re-read state after each rejected write. All 50 JSON cases plus the pointer case must report per backend.

## 08 Stores, filters, vectors and TTL

Requires 04 and 06. Work in `crates/juncture-core/src/store.rs`. The store crate re-exports this code. Read `libs/checkpoint/langgraph/store/base/` and each provider’s store package. Run `cargo test -p juncture-core --all-features store` and the selected upstream item.

- [ ] **08.1** Represent namespaces as ordered segments and keep a separate user key. Check invalid segments, empty namespace, put/get/update/delete and created_at versus updated_at for one memory key.
- [ ] **08.2** Execute mixed batch operations with one result slot per input. Verify the source’s read/write visibility and result order when duplicate keys occur. Cancel one async waiter without cancelling unrelated batch members.
- [ ] **08.3** Add prefix and suffix namespace matching. Test a wildcard, max depth, offset and limit using a fixture with common prefixes. Compare the ordered namespace tuples across memory and SQL.
- [ ] **08.4** Translate one filter operator at a time against `test_store.py`. Check nested values, missing fields, explicit null, scalar comparisons, compound filters and pagination. Bind SQL values through the driver.
- [ ] **08.5** Match the selected embedding paths, array expansion and opt-out semantics using the supplied embedding functions. Check call count on overwrite and deletion of stale vectors. No provider traffic.
- [ ] **08.6** Compare the concrete vector metric and ordering in each SQL parameterization. Exercise sqlite-vec and pgvector with the fixture dimensions. Check score tolerance, tie order, filter and limit against the same query.
- [ ] **08.7** Test TTL precedence, refresh on read, no-refresh reads and sweep termination one transition at a time in `test_ttl.py` and matching store cases. Observe expiry across connections. Avoid global sleeps in new Rust probes.
- [ ] **08.8** Repeat the selected store case through its async driver and connection pool. Force early iterator close and confirm no outstanding borrow or background task. Rerun the same case on a fresh instance.

## 09 Pregel scheduling

Requires 02, 03 and 05. Use `crates/juncture-core/src/pregel/{scheduler,loop_,types}.rs`, `graph/compiled.rs` and `libs/langgraph/langgraph/pregel/{_algo,_io,_read,_write,_loop,main}.py`. Run `cargo test -p juncture-core --all-features`. Keep the native scheduling contract in `specs/03-pregel-scheduling-correctness-conformance.spec.md`.

- [ ] **09.1** Expose NodeBuilder, ChannelRead, ChannelWrite and Pregel construction for the smallest single-process test. Add one operation per import row. Verify one scalar input reaches its channel and one output is returned with the requested key shape.
- [ ] **09.2** Implement task path formatting for P1737. Verify nested PUSH indices pad to ten digits, PULL names stay strings and sorting places 2 before 10. Reuse this formatter for persisted writes.
- [ ] **09.3** Implement trigger selection for P1736. With empty process and channel maps produce no tasks in either mode. Then introduce one channel version advance. Check its reader becomes ready exactly once.
- [ ] **09.4** Match deterministic task IDs from the version-specific branch of `_algo.py`. Hold checkpoint, path and step fixed and retry. Change one input at a time and verify IDs against the reference. Preserve the same identity across replay.
- [ ] **09.5** Add compatibility write ordering in apply_writes. Run zebra and apple in reverse registration and completion order. Compare compatibility task-path order and native registration order independently. Test twelve Send packets with equal destinations and different inputs.
- [ ] **09.6** Apply one grouped batch per channel. Match consume, empty update, channel_versions and versions_seen before the next trigger. Test a disallowed double write and check no partially committed state escapes.
- [ ] **09.7** Reproduce conditional branch routing alongside static edges. For a node returning Command with update and goto, observe all intended destinations and verify successor visibility of the merged state. Distinguish END from no update.
- [ ] **09.8** Add fan-in readiness for one waiting edge. Make the slow branch finish second. Require one joined execution and verify deferred nodes wait for the remaining work, including a branch that emits no writes.
- [ ] **09.9** Match recursion accounting, finish hooks and remaining steps. Exercise the exact boundary, a final update that reactivates a channel and a terminal step. Compare the exception type and config-specific limit.
- [ ] **09.10** Isolate each batch item’s state, config, context and exception policy. Run two inputs with one failure and check result order, return_exceptions and unaffected siblings in sync and async variants.

## 10 Tasks, functional API and retries

Requires 09. Work in `crates/juncture-core/src/{func/mod,pregel/runner,pregel/context}.rs`. Compare `libs/langgraph/langgraph/{func/__init__,pregel/_call,pregel/_runner,pregel/_retry}.py`. Run `cargo test -p juncture-core --test func_macros` and `cargo test -p juncture-core --lib`.

- [ ] **10.1** Bind a Python task invocation to a native scheduled call. Preserve its name, input and call index. Await it twice and verify a single execution with the selected result or exception.
- [ ] **10.2** Match entrypoint return versus saved previous value. Run two calls on one thread and an independent third call. Check nested tasks and generator restrictions using the selected functional API tests.
- [ ] **10.3** Record successful task writes for a later replay. Fail a sibling and retry. Confirm successful side effects are reused only at the matching path and that interrupted work remains resumable.
- [ ] **10.4** Reproduce one RetryPolicy predicate and attempt limit at a time. Feed retryable then terminal errors. Check delay bounds and latest exception with controlled time. Preserve interrupt and cancellation signals.
- [ ] **10.5** Mirror timeout ownership for one nested run. Exercise inner and outer deadlines separately. Verify timed-out work cannot publish stale writes. Check final exception, pending tasks and shutdown.
- [ ] **10.6** Exercise completion and cancellation races from `test_runner_futures.py`. Make a future finish during callback registration and again during close. Assert single resolution and no background exception warning.
- [ ] **10.7** Test bounded concurrency with one worker and nested calls. Prevent deadlock when a running parent awaits its child. Repeat with multiple workers and compare actual in-flight counts and result order.

## 11 Durability, drain and interrupts

Requires 09 and 10. Work in `crates/juncture-core/src/{pregel/durability,pregel/loop_,interrupt/mod,interrupt/context,runtime,command}.rs`. Read `libs/langgraph/langgraph/{types,runtime,pregel/_loop,pregel/main}.py`. Run `cargo test -p juncture-core --test interrupt_tests` and `cargo test -p juncture-core --test runtime_tests`.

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

Requires 07, 09 and 11. Use `libs/langgraph/langgraph/{channels/delta,pregel/_checkpoint,pregel/_algo}.py`, `crates/juncture-core/src/{state/channel,pregel/loop_,checkpoint}.rs` and the saver history interface. Run `cargo test -p juncture-core --all-features delta` plus the corresponding Python case.

- [ ] **12.1** Store a reducer and ordered delta batches separately from the materialized value. Apply two steps and compare get, copy, checkpoint and reload. Test an untouched channel and no-value seed.
- [ ] **12.2** Track snapshot frequency by channel and superstep. Feed unequal batch sizes into two channels. Verify their independent snapshot boundaries and the bounded history-read count from `test_delta_channel_supersteps_bound.py`.
- [ ] **12.3** Hydrate multiple channels with one history request. Fold each from its own nearest seed, honoring plain values, first writes and path order. Compare hydration against a plain reducer and the SQL migration cases.
- [ ] **12.4** Seal an addressed fork before another branch can modify its ancestry. For a single `test_delta_channel_fork.py` parameter, compare log to plain on both branches. Re-read the abandoned branch. Check that unaddressed head runs retain cadence.
- [ ] **12.5** Reproduce one update_state, bulk update, overwrite or channel-to-plain transition. Inspect the stored snapshot and versions as well as output. Include the case that clears an earlier checkpoint after editing it.
- [ ] **12.6** Check stable IDs and write ordering on node cache hits, run input, parallel writers and subscriber sealing. Compare replay with uncached execution for one case and reject duplicated writes.
- [ ] **12.7** Fail a write in exit mode and reopen the thread. Check whether a seed is recoverable and a retry is clean. Repeat the selected failure under subgraph persistence and async durability.
- [ ] **12.8** Run the M04 benchmark separately after functional gates. Reconcile each D ID against its own scenario, turns and saver. Flag absent PostgreSQL rows even if the script exits successfully.

## 13 Transcript persistence

Requires 07, 11 and 12. Read `libs/langgraph/langgraph/channels/transcript.py` and the transcript spec JSON. Work in `crates/juncture-core/src/state/messages.rs`, `pregel/loop_.rs` under the same src directory and the selected saver. Use a new `parity_transcript` test target in juncture-checkpoint via `cargo test -p juncture-checkpoint --all-features --test parity_transcript`.

- [ ] **13.1** Compare a one-step transcript append to add_messages. Verify the stored pointer, version, sequence, search text and message ID. Reload from the exact head, including a carried version.
- [ ] **13.2** Implement after_put with the matching pointer only. Take two checkpoints, delay committing the first and mutate the live list. Check the earlier payload remains frozen and a mismatched pointer fails.
- [ ] **13.3** Find the first changed stored message after edit, removal or middleware replacement. Fork the shared prefix once. Validate old and new heads, including has_later_entries, against `test_channels_transcript.py`.
- [ ] **13.4** Serialize concurrent writers to the same head. Treat a byte-equivalent retry and a conflicting sequence according to separate C cases. Verify atomicity across multiple channel writes and no partial read after rollback.
- [ ] **13.5** Inject a failed async save after optimistic after_put. Start a new invocation and compare visible IDs and saved messages with the last successful commit. Include the subprocess test in `test_pregel_transcript.py` with child provenance.
- [ ] **13.6** Replay the same graph with sync, async and exit durability and the source’s reload variants. Compare interrupt/resume, copied checkpoints, edited historical state and model-visible message order separately.

## 14 Subgraphs, time travel and history

Requires 11–13. Work in `crates/juncture-core/src/{subgraph,graph/compiled,checkpoint}.rs` and `compat/python/langgraph/pregel/_utils.py`. Read `libs/langgraph/langgraph/pregel/{main,_utils,_loop}.py`. Run `cargo test -p juncture-core --all-features subgraph` and a single history item.

- [ ] **14.1** Discover one graph in a closure, partial or bound method per test. Match `get_function_nonlocals` for empty cells, sourceless callables and unreachable chains without evaluating user code during discovery.
- [ ] **14.2** Separate parent and child namespaces for repeated calls to the same compiled child. Compare inherited, disabled and explicitly supplied persistence. Check a second thread never inherits the first child’s state.
- [ ] **14.3** Route one Command.PARENT from a child to the proper parent. Verify shared-key reducers, update order and sibling tasks. Match the error when the command has no parent.
- [ ] **14.4** Bind get_state and get_state_history with and without subgraphs. Compare next, tasks, values, interrupts, created_at, config, metadata and parent_config using the upstream matchers. Check pagination independently.
- [ ] **14.5** Select an older checkpoint by ID and update exactly one node. Test as_node inference and ambiguity. Compare old head, new branch, task reuse and replay. Preserve completed peer writes across a failing sibling.
- [ ] **14.6** Apply one bulk_update_state superstep followed by another. Test copy, input, END and invalid sequences separately. Compare the resulting history with the individual operations.
- [ ] **14.7** Resume a nested paused task after concurrent sibling work. Keep parent checkpoint mapping and child stream namespace consistent. Compare sync and async time-travel tests on each selected saver.

## 15 Streams and event projections

Requires 09–11 and 14. Start in `crates/juncture-core/src/stream.rs` and `libs/langgraph/langgraph/{stream,pregel}/`. Use `cargo test -p juncture-core --all-features stream` and a single stream case. The in-process v3 E2E file uses supplied fake models.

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

Requires 03, 10 and 15. Work in `crates/juncture-tracing/src/{callback,propagation,spans}.rs`, `crates/juncture-core/src/observability.rs` and the Python callback façade. Run `cargo test -p juncture-tracing`. Keep LangSmith network tracing disabled and use the provided fake tracer or mocked client.

- [ ] **16.1** Accept one supplied callback list or manager and propagate inherited tags and metadata to one node. Check original handlers for mutation and duplicate starts. Preserve the runtime’s explicit callback merge precedence.
- [ ] **16.2** Link a nested graph through a traceable function. Require one trace ID, correct parent_run_id links and dotted_order prefixes. Flush callbacks and compare recorded posts in the M02 probe.
- [ ] **16.3** Apply TracePolicy to a recorded input or output. Compare the scrubbed tracer payload to the original graph result, custom handler and unmodified message stream. Exercise a processor failure with no payload leakage.
- [ ] **16.4** Cancel at node end. Ensure the corresponding run closes exactly once, exceptions surface at the right boundary and the next invocation has no inherited trace context. Repeat with concurrent threads.

## 17 Tool execution

Requires 08, 11 and 15. Compare `libs/prebuilt/langgraph/prebuilt/tool_node.py` with `crates/juncture/src/tools/{node,runtime,validation,interceptor,transformer}.rs`. Use `cargo test -p juncture --all-features --test tools_integration` and the chosen prebuilt case.

- [ ] **17.1** Normalize one ToolNode input shape at a time. Preserve tool_call_id, raw arguments and the correct list, dictionary or tool-call output format. Check no-tool and invalid last-message cases.
- [ ] **17.2** Resolve InjectedState, a single field and a NotRequired field separately. Cover TypedDict, dataclass and Pydantic variants. Compare Send payload with edge input and exclude injected parameters from the model schema.
- [ ] **17.3** Bind store, runtime, config, context and writer as declared. Check missing store and unavailable fields with the original error text. Prevent values leaking to a second call.
- [ ] **17.4** Construct ToolCallRequest before rejecting an unknown name. Allow the interceptor to observe tool=None and short-circuit. Proceed to the unregistered fallback only if the handler requests execution.
- [ ] **17.5** Compare the handler protocol for one transition in `test_on_tool_call.py`. Exercise argument replacement, direct response, retry, no result and a second result as separate tests. Preserve Command returns and exception propagation.
- [ ] **17.6** Separate argument validation from tool-body failure. Match the chosen handle_tool_errors mode, filtered validation details, status and named message. Propagate graph interrupts without turning them into ToolMessage failures.
- [ ] **17.7** Run two tools that finish in reverse order. Compare output slots to input order and emitted progress to observed event order. Check that Command updates include required matching tool acknowledgements.
- [ ] **17.8** Emit start, progress, success and error events through the selected transformer. Inspect the event’s namespace and call identity. Compare cancellation, streaming and the checkpoint name of a graph launched inside a tool.

## 18 Prebuilt agents and large graphs

Requires 14–17. Work in `crates/juncture/src/prebuilt/{react,agent_factory,messages_state}.rs` and `compat/python/langgraph/prebuilt/`. Read `libs/prebuilt/langgraph/prebuilt/`. Run `cargo test -p juncture --all-features prebuilt` and the corresponding test.

- [ ] **18.1** Create the smallest model-only agent with the supplied fake model. Match the Python callable and visible closure variables. Verify state input, first assistant message and END routing before binding tools.
- [ ] **18.2** Validate a model’s existing bound tools. Reject mismatches at construction. For one valid call compare the exact tool list and resulting tool message. Cover a dynamic model in its own case.
- [ ] **18.3** Route one v1 and one v2 tool turn separately. Check direct return, remaining-step behavior and pause/resume with multiple pending calls, preserving per-call identity.
- [ ] **18.4** Add one pre-model or post-model hook. Compare model input versus persisted messages. Then test a response-format edge and check the matching graph snapshot. Do not refresh snapshots.
- [ ] **18.5** Expose ValidationNode using the original schema dispatch and deprecation warning. Exercise the version-appropriate model class and preserve the caller’s warning location.
- [ ] **18.6** Re-run the large sync and async graph packs by ID, including nested weather, fan-out and prebuilt cases routed to other tracks. Capture the first differing superstep. Assign that one transition back to its owning track.

## 19 Python SDK and client surface

Requires 01.1–01.7. Work in new `compat/sdk/src/{client,serde}.rs` and `compat/python/langgraph_sdk/`. Read `libs/sdk-py/langgraph_sdk/client.py` and its _async, _sync and _shared packages. Use `cargo test --manifest-path compat/Cargo.toml -p juncture-sdk` after creating that package. Keep HTTP clients injectable.

- [ ] **19.1** Create the path-dependent `juncture-sdk` library in the compatibility workspace. Export one request descriptor with method, path, headers and optional body. Verify an omitted body stays distinct from a JSON null through the Python httpx adapter.
- [ ] **19.2** Expose one Python client method pair with real definitions and overloads in _async and _sync modules. Check inspect.signature and inspect.getfile, normalized annotations and public class dictionaries. Compare the exact nonempty method set against upstream before accepting `test_api_parity.py`.
- [ ] **19.3** Implement one assistants, threads, runs, store or cron operation per importing test. Compare URL component quoting, payload, optional parameters, caller headers and response type via MockTransport. Repeat on the matching sync method.
- [ ] **19.4** Match the selected auth hook or encryption decorator. Validate duplicate handlers and wrong signatures, preserve the original decorated function and expose the inspected overload source. Check DecryptResult replacement handling as its own case.
- [ ] **19.5** Match API-key auto-load opt-out and per-call override rules using dummy fixture values. Check caller versus environment precedence and redact diagnostic output. Verify SDK tracing with synthetic headers and no trace uploads.
- [ ] **19.6** Preserve one SDK schema or serde conversion, including unknown fields and exception type. Test priority, error payloads, cache behavior and client export lists using their own target IDs.
- [ ] **19.7** Verify context manager entry/exit and close versus aclose for owned and borrowed clients. Check both class families against upstream. Also run the static method checker in 25.3.

## 20 SDK transport, replay and projections

Requires 19. Work under `compat/sdk/src/{transport,buffer,stream}.rs` and `compat/python/langgraph_sdk/stream/`. Use the upstream `libs/sdk-py/tests/streaming/` fake servers, event fixtures and replay assertions. Run the SDK Cargo checks in 19 and one transport case.

- [ ] **20.1** Decode a fragmented SSE event. Check split Unicode, CRLF, multiple data lines, blank comments, reset IDs and end of input independently. Compare emitted bytes and IDs before request retry.
- [ ] **20.2** Propagate the correct Last-Event-ID and caller cursor across one HTTP reconnect. Exercise empty ID, initial disconnect and stale duplicate delivery. Compare retries and cleanup on terminal status.
- [ ] **20.3** Open a single WebSocket through the injected connector. Compare path encoding, headers, handshake, text and binary messages, close code and exception propagation for the selected case.
- [ ] **20.4** Implement a multi-cursor buffer with two readers. Advance one reader ahead, then close it. Check retention for the slower reader, cursor boundaries, unsubscribe and terminal failure after buffered data.
- [ ] **20.5** Test controller rotation and close. Wait for old transport cleanup, allow only the live generation to publish and release tasks even on cancellation. Compare shared stream and scoped handles separately.
- [ ] **20.6** Project one stream event to values, lifecycle, messages, tool calls, output or extensions. Check scoping, subscription timing and terminal sentinel for that projection. Exercise errors and interrupt pauses separately.
- [ ] **20.7** Run `test_replay_conformance.py` and each caller of `assert_transport_replays.py`. Compare buffered event replay on HTTP and WebSocket where present. Exercise the separate sync fake server and verify background threads exit.
- [ ] **20.8** Take the matching sync controller or thread case. Verify first-event delivery, reconnect, context exit, explicit close and pending exception ordering individually. Do not infer synchronous parity from async results.

## 21 RemoteGraph

Requires 14, 15, 19 and 20. Compare `libs/langgraph/langgraph/pregel/{remote,_remote_run_stream}.py` and `crates/juncture-core/src/{graph/remote,client}.rs`. Use `cargo test -p juncture-core --all-features remote` plus the remote pack. Start the core dev stack for server-dependent tests.

- [ ] **21.1** Expose configuration cloning and merging on RemoteGraph. Strip local-only fields before wire conversion. Verify caller config remains unchanged and that context, metadata and strict resume settings match the selected mock’s recorded arguments.
- [ ] **21.2** Route one operation through the injected SDK runs or threads client. Compare graph ID, thread ID, version, durability, interrupt options and payload. Preserve the native remote endpoint separately.
- [ ] **21.3** Convert one remote graph, snapshot, task or history response into the expected Python structure. Check missing fields and namespace prefixes with parameterized mock responses.
- [ ] **21.4** Translate a streaming interrupt, caller cancellation or remote error into its local exception and output. Preserve debug and message multiplexing and v3 projection scoping. Verify connection close in sync and async cases.
- [ ] **21.5** Run one local server-backed RemoteGraph case through `tests/example_app/langgraph.json`. Independently test the SDK integration remote graph under 24 and the manual deployment under M03. Record the loaded candidate in both client and graph process.

## 22 CLI configuration, packaging and local commands

Requires 01.1–01.7. Work in new `compat/cli/src/{commands,config,build,templates}.rs` and `compat/python/langgraph_cli/`. Use `libs/cli/tests/unit_tests/` and `libs/cli/langgraph_cli/`. Keep Click, patches, filesystem layout and subprocess seams visible. Run `cargo test --manifest-path compat/Cargo.toml -p juncture-cli` after 22.1.

- [ ] **22.1** Create the compatibility workspace’s `juncture-cli` library and Python console entry. Parse one help or version command with the actual Click objects expected by the fixture. Verify exit code, output streams and executable origin in an empty directory.
- [ ] **22.2** Validate one configuration field with the upstream defaults and error text. Preserve the source dictionary. Exercise a relative config path and one invalid graph specification independently.
- [ ] **22.3** Resolve local dependencies, locked workspaces and monorepo paths relative to their owning file. Test a tracked dependency change and an unrelated file. Preserve ordering and the fixture’s ignored paths.
- [ ] **22.4** Construct one Dockerfile stage or compose fragment. Compare base image, distro, pip config, install command, build command and quoted paths against the exact expected text in the selected test.
- [ ] **22.5** Match Docker capability parsing, image references, platform flags and generated environment entries. Simulate an unavailable compose implementation with the supplied double. Check the original diagnostic.
- [ ] **22.6** Build one archive in a temporary project. Compare member names, exclusion rules, content and path boundaries. Verify the input tree is unchanged. Check duplicate dependency detection separately.
- [ ] **22.7** Route one subprocess through the injected runner. Preserve stdout, stderr, signal handling and return code. Verify `test_verbose_prints_command_but_not_stdin` with a dummy token and no real credentials.
- [ ] **22.8** Implement local template selection and one new, dev, up or build command branch. Verify the URL, flags and output against unit patches. Reserve live template HEAD requests and actual images for 24.

## 23 Deployment command tests

Requires 22 and 19. Use `compat/cli/src/{deploy,host}.rs` and the real patch points in `compat/python/langgraph_cli/`. Keep the upstream control-plane and Docker doubles in `tests/unit_tests/cli/test_deploy_command.py` active. Run the exact unit ID and the CLI Cargo checks. No external deployments.

- [ ] **23.1** Parse one agent server ID, alias or selector. Compare help, mutual exclusions, defaults and missing-argument messages. Ensure validation errors occur before the first control-plane request.
- [ ] **23.2** Build one request to the injected host backend. Check region, organization, workspace, auth headers and pagination. Feed a non-2xx response. Match status detail and provider-specific hint rules.
- [ ] **23.3** Trace one create or update flow against ControlPlaneDouble. Compare operation order, source config and selected revision. Test a rejected creation and prove no image push follows.
- [ ] **23.4** Compare registry and upload paths with DockerDouble. Check dry run, temporary file cleanup and redacted credentials on failures. Reject outbound traffic outside the doubles.
- [ ] **23.5** Convert one monitoring status, log page or metrics bucket using deployment_metrics.json. Check time windows, units, cursor behavior, empty results and tabular output one case at a time.
- [ ] **23.6** Exercise one simulated stop, deletion, retry or cancellation path. Match prompt defaults and exit code. Check no follow-up request after an aborted confirmation. Keep analytics disabled.

## 24 Live integration and examples

Requires 18 and 20–23. Read the service table in RUNBOOK first. Work in `parity/services/`, `compat/node/` and the selected SDK or CLI module. The candidate must be observable inside each process that owns the tested behavior.

- [ ] **24.1** Stage the SDK Compose project and unchanged four graph fixtures. In an isolated candidate build context install the candidate distributions last. Capture installed versions, binary revision and graph-worker import paths. Match graph registration to integration/langgraph.json.
- [ ] **24.2** Require HTTP 200 on /ok before selecting integration tests. Stop the disposable API and verify the gate fails before pytest can auto-skip. Restart and prove a single agent run increments the native worker counter.
- [ ] **24.3** Take one SDK integration node with `-m integration`. Exercise its real assistant, thread, run, cron, store or factory behavior. Keep the 55 IDs separate from the SDK unit lane. Restore the owned stack between incompatible scenarios.
- [ ] **24.4** Take one S row. Run the unchanged program and check both its async and sync sections, including terminal output and responder cleanup. Track each half independently and require process exit 0.
- [ ] **24.5** Run one CLI template HEAD case against its supplied URL. Require 302. If offline or upstream changed, preserve response evidence and mark blocked or baseline divergence. Never substitute a mock for this lane.
- [ ] **24.6** Build one W tag on the listed Python version using its exact arguments. For a service row use the corresponding image and upstream readiness script. Preserve fresh image identity, H’s dependency pins and I’s expected-resolution diagnostics. These jobs certify the candidate CLI. Runtime checks use separate images.
- [ ] **24.7** Bind Annotation.Root and the message annotation used by `libs/cli/js-examples/src/agent/state.ts` through a small Node adapter. Verify defaults and calls into Juncture’s reducer on two distinct inputs. Preserve JS message objects.
- [ ] **24.8** Bind one StateGraph with addNode, addEdge, addConditionalEdges, compile and invoke using the same Rust engine. Register one method at a time using the example graph as consumer. Check one callback enters JS and the next route returns to Rust.
- [ ] **24.9** Stage the JS example with the candidate module resolving at @langchain/langgraph. Keep original tests, graph and route unchanged. Run each J ID by path, requiring exactly one assertion result for the named test. Record pure route evidence separately from invocation provenance.

## 25 Release evidence and regression protection

Requires 00–24. Work in `parity/` and a new `.github/workflows/parity.yml` in Juncture. Review the [complete matrix](RUNBOOK.md). Each item is a repeatable assignment for one library, interpreter, backend or named check. Keep publishing outside this plan.

- [ ] **25.1** Recollect a single library in a fresh reference environment and its isolated candidate environment. Compare raw IDs and branch conditions with the pinned ledger before running. Reject path filters, cached last-failed selections and missing fixture variants.
- [ ] **25.2** Run one full matrix cell, initially serial, then with the upstream parallel flags where used. Verify setup/call/teardown, all four manual controls, skip accounting, snapshot matches and absence of unexpected generated files. Repeat across all cells and strict MsgPack.
- [ ] **25.3** Run the SDK method script in a staged tree pointed at candidate source. Compare implementation class sets separately. Run the CLI schema generation and Wolfi checks as independent CI jobs. Check lint and type diagnostics per library.
- [ ] **25.4** For one R row build and install locally without caches. Verify imports, namespace isolation and metadata before and after adding test dependencies. Check wheel origin again after the full test job.
- [ ] **25.5** Reconcile each B timing and separately label L helper measurements. Verify all D scenarios. Check each E doc example separately from the pytest totals. Record performance against the matching reference environment without inventing a threshold.
- [ ] **25.6** Run one Juncture CI gate from RUNBOOK at a time. Require the complete native feature, target, MSRV, live database, documentation, deny, design and agent-spec matrix. Record a named failure rather than suppressing a warning or adjusting a contract.
- [ ] **25.7** Add a required aggregate CI job that always reads every expected report, even after failures or skipped jobs. Delete one report and change one binary fingerprint in separate negative probes. Both must fail the aggregate.
- [ ] **25.8** Audit every ID against the final candidate revision. Re-run changed modules and then the full suite from clean trees. Publish only a local evidence summary with exact counts, residual failures, manual evidence, version pins and provenance. Claim full parity only at the RUNBOOK exit gate.
