# Design for one LangGraph API implemented in Rust

## Binding decision

Use [the identity contract](IDENTITY.md) as the specification for every implementation and test assignment. LangGraph defines the package structure, API, names, imports, defaults, errors, persistence semantics, command behavior and workflows. Remove superseded Juncture names and behavior from the candidate. Keep old source, migration notes and historical checks in the independent control checkout. Only a documented upstream alias or selectable behavior belongs on the final surface.

Build the real Python modules at the original paths and implement their runtime behavior in the matching Rust modules. Use a separate test-only Node binding for the two local CLI examples. Require the exact default checkout and the paired native revision. Verify the source-visible and native contracts independently before combining them with suite evidence. The first native channel and message slices now exist; most product owners, bindings, and service lanes remain open as recorded in [EXECUTION](EXECUTION.md). No publication is authorized.

A test passing against upstream in both environments proves nothing about Juncture. A passing Rust analogue alone leaves the original ID pending. Tests that only inspect Python source, pure example functions, schemas or CLI formatting can be satisfied at the language boundary. Record those as boundary checks, with package or file origin. Require native execution evidence wherever the test exercises runtime behavior. Never manufacture a counter increment to make a source-only test look like a Rust call.

## Walk through the first case

Use `python3 Roadmap/guide.py show P1767 --point 4` in the control checkout. Upstream `libs/langgraph/tests/test_channels.py:34–50` imports LastValue, the MISSING sentinel and two error classes. The test file also imports graph and persistence code. A focused import probe can turn green before the file collects.

1. Complete 26.1–26.3, then run 00 against the reference. Follow the prerequisite order in README. Record the original import graph, node ID and observation. Develop 01.1–01.7, then I044, I058, I152 and I157 as the four direct imports become usable.
2. Build the `LastValue(int)` adapter with a native slot. The Python class exposes `ValueType` and `UpdateType` as int. A missing slot raises EmptyChannelError. A stored None is a value.
3. Pass `[5, 6]` unchanged. The native operation detects two simultaneous writes. Convert its typed error into InvalidUpdateError at the Python boundary. Check the original error details. Run the independent negative control with the extension missing.
4. Write 3 and then 4. A fresh channel from the checkpoint reads 4. Check external operation evidence and old-state isolation. Keep the module blocked until every transitive import is real.
5. Run exactly P1767 on each side and then the whole module. If the first three assertions pass and the fourth fails, dispatch only the fourth observation. Later observations and parameter siblings keep their own status.

This slice tests the binding decision before the scheduler is involved. The next vertical slice is P1737 for deterministic task paths, then C001 for a persisted value and P2422 for a branch restored from an old checkpoint.

## Native implementation decisions

Historical source is read-only evidence at the pinned Juncture revision. Resolve every working file from its F row and every exact declaration from its A row. Use [the native inventory](inventory/native.tsv) for old consumers. File names below are relative to the owning library. The corresponding Rust source uses the identical directory and stem with an .rs extension.

| Observed mismatch | Required change | Verification |
| --- | --- | --- |
| A static State descriptor and FieldsChanged(u64) cap schema size. | Use the schema contract in langgraph/graph/state.py and the matching fields logic in langgraph/_internal/_fields.py. Keep an ordered key table, growable change set and distinct missing, null and present values. | Exercise fields 63, 64 and 1199 and a graph using an ordinary declared schema. |
| Typed reducer and message paths diverge. | Implement the actual channel classes under langgraph/channels and add_messages in langgraph/graph/message.py. Accept Python callables and preserve aliasing. | Compare changed flags, ID replacement, batch validation and removal errors, including the empty update. |
| The native scheduler uses registration order. | Use langgraph/pregel/_algo.py and _loop.py for a single task path and write ordering rule on every call, replay and restart. | Reverse registration and completion independently. Compare the resulting state, stream and history. |
| Native invocation can block an event loop. | Match the distinct sync, async, generator and cancellation contracts in pregel/main.py. Keep the executor, loop and callback driver implementation private. | No recursive block_on, borrowed interpreter state across await, blocking callback under a lock or uncaught task panic. Check ContextVars, cancellation, re-entry and user exception identity. |
| CheckpointSaver lacks fields and operation variants. | Match BaseCheckpointSaver and each original provider at its own path, including inherited methods. Preserve new_versions, task_path, parent links, pending writes, global listing and history. | Reopen a fresh connection, inspect data on both sides, verify missing capability behavior and run both conformance profiles. |
| Some SQL writes were automatically cleared. | Use the exact provider DDL, migrations, transaction boundaries and retention behavior. Route driver interactions through the supplied Python connection when identity or patches matter. | Inspect writes.task_path, lock and pool behavior. Prevent hidden connections, partial transactions and silent cleanup. Keep legacy data migration offline. |
| The store crate re-exports core types. | Rehome each store, cache, serializer and encryption owner under the checkpoint packages in IDENTITY. | Compare namespaces, key order, vector search, TTL, serializer tags, security policy and errors. Check for accidental feature unification before accepting a dependency. |
| Native interrupt identifiers differ. | Use the exact langgraph/types.py namespace and answered-count algorithm, scratchpad lifetime, migration and resume contract. | Validate supplied IDs before mutation. Replay with a second thread and a stale ID. Preserve upstream legacy inputs. |
| Native events and tracing expose extra surfaces. | Follow langgraph/stream, langgraph/callbacks.py and the runtime and SDK tracing owners. Preserve Python callback managers and use supplied LangSmith clients. | Compare event order, projection identity, metadata filters, lifecycle and trace parentage using local mocks. Keep scrubbed trace payloads separate from model-visible output. |
| Tool and agent responsibilities are split across crates. | Match the single prebuilt ToolNode, injection, validation and transformer owners. Retain the agent function’s visible signature and closures. | An interceptor can handle a missing tool. Distinguish completion order from output positions. Check Command and error propagation. |
| RemoteGraph and the SDK expose different operations. | Use langgraph/pregel/remote.py and langgraph_sdk’s actual client, _async, _sync, _shared and stream modules. | Check real source, overloads, class dictionaries, mocks and both transports. Verify the full method set including methods outside tests. |
| CLI and distribution conventions are absent. | Implement the precise Click command tree in langgraph_cli and the eight package roots in IDENTITY. Preserve the JS example paths and lockfiles. | Compare names, options, prompt text, schemas and patch points. Use real traffic only in designated live jobs. |

## Internal boundaries

The following are private implementation responsibilities. They grant no additional callable, dependency, module, export or alternate behavior to a user.

- Keep checked owned values behind the native boundary. Release references on cancellation and owner close. Reject expired handles. Never put interpreter handles in durable data.
- Apply one batch per touched channel with the original empty-update and finish hooks. Reuse an existing implementation only after proving the upstream behavior. Follow the actual data model for config, tasks, pending writes and next-version calculation.
- Match the actual BaseCheckpointSaver methods and inherited defaults with private future dispatch where needed. Rust Reference `src/items/traits.md`, rule `items.traits.dyn-compatible.associated-functions`, excludes opaque returns on dispatched methods. Verify private dyn bridges with a consumer compile test. They must not force a new public trait hierarchy.
- Use source-visible Python functions at the original owners for dependency injection, decorated methods, patch points, callbacks and source inspection. Preserve synchronous errors and asynchronous completion timing. Any request descriptor, response decoder or retry state exists only behind the exact upstream operation.
- Keep execution evidence outside the public interface. Record the paired SHA, binary digest, loaded library, process and operation via a test observer. Hide the binary in a disposable copy to prove a real operation cannot silently fall back. Reconfirm the unmodified candidate.
- Use the external `parity/run.py` and `parity/conformance.py` commands described in the [runbook](RUNBOOK.md). Each process observes one side and build. The comparison process reads results only.

## Packaging and external dependencies

Use the eight existing library owners and paired Rust input from [IDENTITY](IDENTITY.md). Match the precise namespace portions, metadata, versions, type markers, locks, scripts and client behavior. The eighth, checkpoint-conformance, is an unchanged test harness. Bundle its JSON cases unchanged. Supply the original third-party dependencies such as langchain_core, langsmith, pydantic, httpx and SQL drivers. Exclude all reference implementations of components under test from candidate paths, editable hooks, wheels and containers.

The upstream API image, local dev server, external template hosts, registries and databases are test dependencies. CLI image checks preserve the versions requested by each example. They exercise the producer CLI. Verify the candidate graph runtime separately in the core remote and SDK live jobs. Record the actual client, runtime, graph worker, saver and CLI in use.

The local libs/sdk-js/README.md points to a different repository. Leave it intact. Use the existing Jest tests, example packaging jobs and monorepo fixtures from this pin. Run the exact example first with its lock, then verify the isolated test binding against the paired Rust implementation. Do not create a replacement JS SDK in the product. Both Git pins have no submodule entries.

Avoid exposing keys, raw trace content or unrelated runtime data. Use the supplied mock tracing clients. For licensed tests use an authorized, isolated test environment and secret injection. Report a blocked live job if unavailable.
