# Compatibility design and limits of a pass

## Decision for review

Use the sibling checkout as the specification. Build a Python compatibility distribution backed by Juncture, a small Node binding for the two local Jest examples, and a differential test harness. Keep Juncture’s existing typed API and its CI contracts. Revisit the packaging choice after the first native call, before committing to the full surface.

This is a proposal for the requested roadmap. No wheels, adapters, server forks or product changes have been built. The package names below describe private, isolated test installations. Do not publish under upstream project names.

| Approach | What it demonstrates | Cost or limitation |
| --- | --- | --- |
| Translate each assertion into a Rust regression | Native semantics and small failure reports | Cannot exercise Python imports, patched objects, source inspection or the original fixture matrix. Retain these regressions as local probes. |
| Use an API server alone | Exercises live transport and deployment | Most tests import Python classes directly, including private modules. A server cannot satisfy them. |
| Run unchanged test sources against Rust-backed packages | Tests actual consumer behavior and the Rust implementation together | Requires real bindings, distribution layout, SDK and CLI compatibility, plus separate execution environments. This is the proposed route. |

A test passing against upstream in both environments proves nothing about Juncture. A passing Rust analogue alone leaves the original ID pending. Tests that only inspect Python source, pure example functions, schemas or CLI formatting can be satisfied at the language boundary. Record those as boundary checks, with package or file origin. Require native execution evidence wherever the test exercises runtime behavior. Never manufacture a counter increment to make a source-only test look like a Rust call.

## Walk through the first case

Use `python3 Roadmap/guide.py show P1767 --point 4` in Juncture. Upstream `libs/langgraph/tests/test_channels.py:34–50` imports LastValue, the MISSING sentinel and two error classes. The test file also imports graph and persistence code. A focused import probe can turn green before the file collects.

1. Run 00 against the reference. Record the original import graph, node ID and observation. Develop 01.1–01.7, then I044, I058, I152 and I157 as the four direct imports become usable.
2. Build the `LastValue(int)` adapter with a native slot. The Python class exposes `ValueType` and `UpdateType` as int. A missing slot raises EmptyChannelError. A stored None is a value.
3. Pass `[5, 6]` unchanged. The native operation detects two simultaneous writes. Convert its typed error into InvalidUpdateError at the Python boundary. Check the original error details. Run the independent negative control with the extension missing.
4. Write 3 and then 4. A fresh channel from the checkpoint reads 4. Check the operation counters and old-state isolation. Keep the module blocked until every transitive import is real.
5. Run exactly P1767 on each side and then the whole module. If the first three assertions pass and the fourth fails, dispatch only the fourth observation. Later observations and parameter siblings keep their own status.

This slice tests the binding decision before the scheduler is involved. The next vertical slice is P1737 for deterministic task paths, then C001 for a persisted value and P2422 for a branch restored from an old checkpoint.

## Ownership and seams

Juncture’s root Cargo.toml declares eight library crates alongside examples and benchmarks. Its earlier CLAUDE.md reference commit and design checklists are useful native constraints. They do not establish parity with the newer sibling checkout.

| Existing evidence | Proposed location for the change | Invariant to protect |
| --- | --- | --- |
| `crates/juncture-core/src/state/trait_.rs` uses static descriptors and FieldsChanged(u64). `graph/compiled.rs` contains a 64-field assumption. | Core `state/compat.rs` for the dynamic channel table. `compat/native/src/value.rs` keeps foreign objects alive. | Preserve fast typed derives. Use an ordered key table, a growable change set and distinct missing, null and present values. Check fields 63, 64 and 1199. |
| `state/channel.rs`, `state/messages.rs` and `crates/juncture-derive/src/state_derive.rs` handle typed reducers. | Share reducer primitives. Add a compatibility adapter for batch validation, Python callable reducers and message conversions. | Compare changed flags, branch order, ID replacement, removal errors and mutable aliasing. Keep prompt prefix normalization. |
| `graph/builder.rs`, `edge/compiled.rs`, `pregel/scheduler.rs` and `pregel/loop_.rs` own graph execution. | Factor a shared transition where needed. Select a compatibility policy when constructing the bound graph. | Preserve the native registration-order spec. Python mode follows `pregel/_algo.py` task paths, including replay. Never select by test name. |
| `graph/compiled.rs` has a blocking invocation path. `pregel/runner.rs` drives task execution. | `compat/native/src/executor.rs` drives native futures and dispatches Python callbacks on the owner loop. | No recursive block_on, borrowed interpreter state across await, blocking callback under a scheduler lock or uncaught task panic. Propagate ContextVars, cancellation, user exception identity and cleanup. |
| `checkpoint.rs` defines a narrower CheckpointSaver interface. `crates/juncture-checkpoint/src/{memory,sqlite,postgres}.rs` implement it. | Extend with a separate compatibility interface and records. Keep compatibility storage isolated from native tables until a migration contract exists. | Preserve new_versions, task_path, parent links, pending writes, global listing, deletion, copy, pruning, delta history and transcript transactions. Use fresh databases. |
| SQL tests inspect SQLite writes.task_path, concrete connections and migration internals. Native SQL savers clear writes in paths where historical replay needs them. | Share Rust row construction, ordering and semantics. Pass driver interactions through the supplied Python connection when identity or monkeypatches matter. | Use the same transaction for all writes. A second hidden connection breaks locks, pools and in-memory SQLite. Keep native cleanup tests green. |
| `juncture-store` re-exports core store types. Caches and serializers live in juncture-checkpoint. | Core `store.rs` for memory, filter, vector and TTL behavior. Keep codecs in the checkpoint crate and foreign constructor validation at the binding. | Maintain key ordering where observed, forbid serde_json preserve_order in this workspace, and keep serializer trust policies scoped. |
| `interrupt/mod.rs` uses native identifiers. `libs/langgraph/langgraph/types.py` uses namespace plus answered count. | A compatibility identity codec beside existing context and resume logic. | Validate supplied IDs before state mutation. Maintain legacy resume, idempotency and namespace isolation. |
| `stream.rs` and `juncture-tracing` expose events, callbacks and spans. | Core stream policy and bound `langgraph/stream/` projections. Adapt Python callback managers and LangSmith tracing through the provided test clients. | Preserve single-run projections, event order, metadata filtering, lifecycle and trace parentage. Do not let scrubbed trace payloads change model-visible results. |
| `crates/juncture/src/tools/node.rs` resolves tools and runs them concurrently. `prebuilt/react.rs` builds agents. | Separate interceptor lookup from execution. Use `tools/runtime.rs` for injection. Preserve Python closures and signatures at the agent façade. | An interceptor can handle a missing tool. Keep completion order distinct from output slots. Match error and Command semantics. |
| `graph/remote.rs` and `client.rs` expose a different remote interface. The sibling SDK checks signatures and actual Python ASTs. | New `compat/sdk` for protocol state, `compat/python/langgraph_sdk` for source-visible methods and httpx injection, an adapter for RemoteGraph. | Retain real Python source, overloads, class dictionaries, mocks and both sync and async transports. Ensure coverage of the full nonempty method set. |
| Juncture has no matching LangGraph CLI, Python packages or JS module. | New `compat/cli` for config, build and deploy decisions, Python Click wrapper, `compat/node` for example graphs. | Preserve patch points and pure helpers. Real test traffic stays limited to explicitly live lanes. Avoid provider calls in fixture lanes. |

## Proposed interfaces

Keep public Python names exact. Use `inventory/imports.tsv` to find the original export and its first consumers, then follow re-exports to the definition. Each I task is one import requirement. Direct imports are a lower bound. Capture dynamic imports, star exports, attribute access and transitive prerequisites during execution. Attach a new child task to the first failing ID when needed. Never treat a completed import list as proof of behavior.

| Owner | Interface to expose | Acceptance |
| --- | --- | --- |
| `compat/native` | `_juncture.build_id() -> str`, test-only `operation_counts() -> dict[str, int]`, owned values behind checked handles | Reject a foreign or expired handle. Closing the owner releases references even after cancellation. No handles in checkpoints. |
| `state/compat.rs` | `ChannelId(usize)`, `CompatChannel<V>::apply_batch(&mut self, writes: &[V]) -> Result<bool, InvalidUpdateError>`, `ChangedSet::contains(&self, id: ChannelId) -> bool` | One batch per touched channel, matching empty updates and finish hooks. Represent missing separately from a Python None. |
| `pregel/scheduler.rs` | `WriteOrder::{Registration, TaskPath}` attached to compiled execution policy, `task_path_key(path: &[PathPart]) -> String` | Use one task ordering policy for live merge and replay. Record the actual chosen order. Native graphs default to Registration. |
| `checkpoint.rs` | `CompatSaver` with async-trait, `put_versioned(&self, request: PutRequest) -> Result<SavedConfig, CheckpointError>` and `put_task_writes(&self, request: WriteRequest) -> Result<(), CheckpointError>` | PutRequest carries config, checkpoint, metadata and new_versions. WriteRequest carries config, writes, task_id and task_path. Derive remaining operations from the actual BaseCheckpointSaver signatures. |
| `compat/sdk` and `compat/cli` | Request descriptor with verb, encoded path, header pairs and optional body. Inject a driver for I/O and expose the existing Python keyword defaults. | Test byte-level output through the supplied transport and subprocess doubles. Separate data shaping from the side effect. |
| `parity/` | `run.py --side oracle\|candidate --python X.Y --id Pnnnn` or `--file LIB/tests/PATH`, `conformance.py --backend NAME --case CAP::TEST` or `--all` | See [runbook](RUNBOOK.md). Each process reports one side and build, including children. The comparison process reads data only. |

These Rust types are proposed internal seams. Use an equivalent existing type if it already preserves the behavior. Preserve dyn compatibility of saver objects. The pinned Rust Reference `src/items/traits.md`, rule `items.traits.dyn-compatible.associated-functions`, excludes opaque returns on dispatched methods. Follow Juncture’s existing async-trait pattern and compile a trait-object test. Keep all FFI in the binding packages.

## Packaging and scope

- Put the new compatibility packages in a separate workspace below `compat/Cargo.toml` with path dependencies on Juncture. Confirm both workspaces with `cargo metadata --no-deps`. Keep CPython, CLI, Node and server dependencies out of the existing Wasm build. Keep each lock and feature matrix auditable.
- Install one private native wheel plus source-visible Python portions. Use `compat/python/` as the source root. Split wheel ownership to mirror upstream core, prebuilt, checkpoint, SQLite, PostgreSQL, SDK and CLI. Keep namespace directories shared safely. Include data files, metadata, typed markers and CLI entry points. Use the eighth distribution, checkpoint-conformance, unchanged as a harness. Bundle its JSON cases.
- Preserve imports from langchain_core, langsmith, pydantic, httpx, SQL drivers, plugins and other genuine third-party dependencies. Exclude all reference implementations of components under test from candidate paths, editable hooks, wheels and containers. Upstream tests, conformance harness, fixtures and example graph definitions remain unchanged.
- The API image, local dev server infrastructure, external template hosts, package registries and databases are dependencies. CLI image build and startup tests preserve the dependencies requested by each example, including older pinned LangGraph versions. They measure the candidate CLI only. Verify exactly which client, runtime, graph worker, saver and CLI is being tested. A candidate client against a reference server is useful isolation evidence. The graph E2E gate also requires a candidate runtime where the graph executes.
- The local `libs/sdk-js/README.md` points to another repository. The scope includes the two actual Jest tests, example packaging jobs and monorepo fixtures in this clone. An unpinned external test tree is outside this census. Both Git trees had no submodule entries at the pins.
- Avoid exposing API keys, raw trace content or unrelated runtime data. Use the supplied mock tracing clients. For licensed tests use an authorized, isolated test environment and secret injection. Report a blocked live lane if unavailable.
