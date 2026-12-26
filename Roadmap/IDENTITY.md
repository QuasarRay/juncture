# What “identical to LangGraph” requires

**The sibling LangGraph commit is authoritative.** Require the same repository layout, package and module ownership, public API design, names, call contracts, defaults, types, return shapes, errors, side effects and tooling. Compare in both directions. An extra alias, method, overload, feature switch, namespace initializer or deployment command is a difference even if every pytest item passes.

This is a plan for a Rust implementation. Python’s real names and signatures must remain inspectable. Rust must implement the same concepts and operations at the matching module path. A cosmetic rename over a second public Juncture API fails this requirement. All existing instructions and generated prompts use this contract. If a previously unobserved conflict appears, record the exact upstream evidence, correct the affected prompt and block that item until verified.

## Three working locations

| Location | Role | What belongs there |
| --- | --- | --- |
| Control checkout, currently Juncture | Run the roadmap and retain migration history. Its sibling `../langgraph` is read-only. | This Roadmap directory, the proposed parity harness, reports, historical regression probes and isolated test-only extensions. |
| Candidate, a separate worktree of the same Juncture repository | The **actual final default checkout** | Exactly the 714 LangGraph paths and Git modes. No path exclusions. This includes the same library sources, tests, workflows, docs, examples, locks, hidden files and fixture hierarchy. |
| Native source revision, same Juncture repository | Ordinary Rust source behind each product owner | Mirror the same `libs/<library>/<package>/...` hierarchy. The only source translation is .py to .rs, including __init__.rs. Keep this commit reachable from the paired candidate. |

This layout is a design choice for literal tracked-path equality. The upstream checkout has **zero** Cargo manifests and **zero** .rs files. Keeping conventional Rust files directly in the final default tree would introduce extra paths. Retain the implementation as normal tracked Rust in the same repository, with a reproducible link to the exact candidate. The consequence is a paired build. A shallow clone or a source-only archive without the recorded native input cannot rebuild until it has the matching source. Require an offline source bundle for that case. No external runtime repository or branch name can silently replace the recorded input.

The control checkout stays usable through cutover. In the future candidate remove Roadmap itself, the original crates, obsolete docs, original scripts and every other surplus path after the independent copy and migration evidence exist. The final gate compares the entire actual checkout. A filtered export, sparse view, ignored helper, generated facsimile or parallel compatibility tree cannot satisfy it. This planning task changes no product files and authorizes no release or destructive migration.

### First commands

Run these now from the Juncture root. The last command deliberately returns 1 for the starting commit and prints the differences to stdout.

```bash
python3 Roadmap/guide.py show 26.1
python3 Roadmap/guide.py show F0395
python3 Roadmap/guide.py show A03913
python3 Roadmap/guide.py show N0992
python3 Roadmap/guide.py show X0206
python3 Roadmap/identity.py . --rev 6e71ee71d6868d3d3117c3952e7b4c53cee19809
```

[Layout](inventory/layout.tsv) compares the 459 tracked entries at Juncture’s starting revision with all 714 reference entries. The five shared paths are .github/dependabot.yml, .github/workflows/ci.yml, .gitignore, LICENSE and README.md. All five differ in content. Add 709 missing paths, reconcile the five shared paths and retire 454 surplus paths. The old 41 Roadmap files are included in those 454. Recompute surplus paths at cutover so new files cannot escape the audit. The sole upstream executable is `examples/delta-channel-dump/dump.py` at mode 100755.

F rows give the target blob and mode. X rows give the old blob and mode and a first owner where appropriate. X targets are removal decisions, never destinations to create. Verify exact UTF-8 bytes, spelling, directory boundaries, file types and case. A case-only move requires an intermediate name on a case-insensitive filesystem. Resolve collisions before applying any moves.

## Why the first case matters

Take F0382, `libs/langgraph/langgraph/channels/last_value.py`. Find A03326 for LastValue.update, I058 for the import and P1767 point 4 for the observable failure. Build the matching Rust operation at `libs/langgraph/langgraph/channels/last_value.rs`. Confirm that two simultaneous updates raise the specified InvalidUpdateError and leave the channel empty. Verify the same method’s receiver, annotation, return flag, object identity, module and re-export. Require a failed old-path import. These checks cover separate obligations, even if a single implementation fixes all of them.

### Migration decisions with evidence

| Historical Juncture declaration or path | Required owner and action | Reject |
| --- | --- | --- |
| N0962 and root/prelude exports of StateGraph | A03884 in langgraph.graph.state. Re-export by A03640 from langgraph.graph. Use A03897 for the constructor. | Root wildcard promotion, a schema-less constructor or a required State derive. |
| N0964–N0974, including add_node_simple and subgraph helpers | A03901–A03905, four add_node overloads plus implementation. Preserve node inference, action, keyword-only policies, destinations and return of the builder. Pass compiled subgraphs at the supported node position. | Separate convenience methods, implicit circuit-breaker or fallback parameters. |
| N0980–N0985 and CompiledGraph N0990 | StateGraph.validate and A03913 compile. Its result is A03914 CompiledStateGraph in graph.state, inheriting Pregel behavior. | compile_with_config, compile_ephemeral, extra overloads or exporting CompiledStateGraph from langgraph.graph. |
| N0991–N0998 | Pregel.invoke A05556–A05559, ainvoke A05560–A05563 and distinct stream/astream families. Resume via the exact Command and invocation contracts. | invoke_async, stream_with_config, resume_single or a second resume entry point. |
| N0999–N1004 | Match get_state, get_state_history, update_state, bulk_update_state, get_graph, get_subgraphs and their actual async counterparts in pregel.main. | Assigning an async implementation to a synchronous name. Check async iterators separately. |
| N1077 graph.remote.RemoteGraph | A05696 in langgraph.pregel.remote with the corresponding langgraph_sdk clients. | An extra endpoint family or renamed request key. |
| N0480–N0484 CheckpointSaver | BaseCheckpointSaver in langgraph.checkpoint.base. A01268 and A01269 include new_versions and task_path. Compare sync and async declarations individually. | A narrower trait under a public alias or extra provider overrides. |
| N2629 MemorySaver and the separate store crate | InMemorySaver A01348 and the upstream MemorySaver alias A01380. Use the actual langgraph.store and langgraph.cache module owners. | Dropping a real upstream alias or creating a convenience one. |
| N0848 JunctureError | Map each error to its original owner, hierarchy, error code and args. Preserve identity on re-export. | A single catch-all exception exposed in place of typed failures. |
| N0353 and N2549 ToolNode, N0220 react agent | langgraph.prebuilt.tool_node.ToolNode and langgraph.prebuilt.chat_agent_executor.create_react_agent. Match the actual package exports, signatures and warnings. | Two ToolNode types, extra agent factories or public middleware layers. |
| juncture-derive, tracing, telemetry, MCP, built-in LLM clients, memory helpers and dashboard | Keep only operations with an upstream owner. Move scheduling to func, tracing to the matching callbacks and SDK owners, and user values to their declared schema. Retire unmatched products. | Legacy macro syntax, feature-gated public extras, provider wrappers or unrelated commands. |

These examples are entry points. [All historical items](inventory/native.tsv) and [all reference declarations](inventory/surface.tsv) are assigned. A similar spelling never establishes equivalence. If an N record has several responsibilities, attach every applicable A row. If it has none, record retirement and prove absence. New upstream APIs with no N counterpart still require implementation. Retain upstream deprecation categories, stack levels and aliases. For displaced Juncture users record a versioned migration and rollback path in the control history before cutover.

## Package ownership

| Library under libs | Distribution and pinned version | Owned import area | Python files |
| --- | --- | --- | ---: |
| checkpoint | langgraph-checkpoint 4.4.2 | langgraph.checkpoint.base, memory, serde and the base cache and store portions | 17 |
| checkpoint-conformance | langgraph-checkpoint-conformance 0.0.3 | langgraph.checkpoint.conformance, frozen runner, spec and JSON | 18 |
| checkpoint-postgres | langgraph-checkpoint-postgres 3.3.0 | langgraph.checkpoint.postgres and langgraph.store.postgres | 9 |
| checkpoint-sqlite | langgraph-checkpoint-sqlite 3.2.0 | langgraph.checkpoint.sqlite, langgraph.store.sqlite and langgraph.cache.sqlite | 8 |
| cli | langgraph-cli 0.5.2 | langgraph_cli and the console entry `langgraph = langgraph_cli.cli:cli` | 21 |
| langgraph | langgraph 1.3.6 | The langgraph runtime portions, including graph, channels, pregel, func and stream | 80 |
| prebuilt | langgraph-prebuilt 1.2.0 | langgraph.prebuilt | 7 |
| sdk-py | langgraph-sdk 0.4.17 | langgraph_sdk with _async, _sync, _shared, stream, auth, encryption and priority | 48 |
| sdk-js | Relocation notice only | F0565, libs/sdk-js/README.md. The JS tests belong to CLI examples. | 0 |

Use the pinned pyproject files as the source for every dependency specifier, extra, build setting and dependency group. CLI and SDK versions come from their package initializers. Keep the eight Hatchling projects, namespace splits, py.typed locations and executable entry points. Test a clean install in both orders, an editable import, wheel and source builds, dependency removal and recovery. Reject a ninth distribution, an importable bridge or a second CLI. Keep the original CLI template dependency pins. No upstream-name publication is authorized.

## Static and live API proof

The F ledger covers 208 package modules, including 18 frozen conformance modules. The A ledger has 8,766 entries in the 203 modules with declarations. It records definitions, ordered overloads, class headers, assignments, explicit imports by binding, deletes, guards and re-exports. Each row points to an F owner and source line. Compare each binding with its actual visibility. An imported helper can remain private. F0168 and F0404 are empty. F0360, F0436 and F0602 contain only a docstring. Match these five files byte for byte and verify their import behavior and absence of additional exports. Their Rust projections need only module documentation. The static inventory does not enumerate every inherited attribute, generated descriptor, instance field or dynamic registration.

Track 27 must collect the runtime surface separately. In a fresh process for each side, library, interpreter and dependency variant, collect the following.

1. Enumerate importable packages and modules from the installation and the checked-in source. Compare namespace search locations by relative owner, direct imports, lazy attributes, dir, vars, __all__ presence and ordering, star exports, aliases and qualified object identity. Check the original defining module and which object is installed per name.
2. Walk class dictionaries through each MRO with static descriptor inspection. Compare bases, abstract and protocol flags, slots, fields, constructor shape, validators, default factories, required and optional keys, population order, dataclass metadata, enum aliases and discriminators. Use fixtures to observe post-construction attributes. Check metaclasses and subclass hooks.
3. Compare signature before and after unwrapping, type parameters and annotations, positional-only and keyword-only boundaries, omitted versus explicit defaults, overload order, descriptor kind, wrapped metadata, coroutine and generator classification, context managers and iterator protocols. Compare the source-visible definition, docstring and examples where observable. Exercise decorators, exceptions, traceback ownership and warnings on valid and invalid calls.
4. Capture config access, environment precedence, constants, CLI command/help trees, import-time registrations, message/command schemas, SQL migrations, file formats, SDK requests, stream events, logging and trace parentage. Check dynamic and optional branches by exercising the owning feature. Compare instance alias relationships within a process. Normalize only irrelevant absolute roots, addresses and run-specific data with a recorded rule that preserves equality and ordering.
5. Fail both missing and extra members. Every dynamic discovery gets a child ID under its F owner, a reproducer and an explicit resolution. Probe an unexpected feature-only member, misspelled field, extra optional argument, wrong return shape, stale deprecation and missing dependency. An unresolved comparison never becomes a pass.

## Native revision and build ownership

Use one immutable Rust input commit in the same repository. Require each release candidate commit to carry its full native SHA in a `Native-Source` commit trailer and make it reachable as its second parent. Preserve the candidate’s exact tree when linking the commits. A normal full clone must contain both objects. Check parent, receipt, lock, input tree and compiled artifact digests independently. Never derive the pin from a moving ref. A detached native worktree is a convenience for development. The final build must succeed from the paired clone and verified offline bundle.

The native input has **199 exact paths**. There are 190 Rust module projections, seven library Cargo.toml files at the corresponding project roots, one virtual workspace Cargo.toml and one Cargo.lock. Set each [package] name and explicit version to the corresponding distribution and version above. Derive [lib] names by replacing hyphens with underscores. Require Rust 2024, MSRV 1.88 and resolver 2. Keep conformance as the actual immutable Python harness. Generate module wiring and build-only glue outside both tracked trees. For packages with no root initializer use a generated private crate root. Use [lib] with an explicit path or a temporary generated manifest. Translate package initializers to the containing module. Preserve every nested module segment, including leading underscores, r# escapes for Rust keywords and source case. For example, the defining Rust path is `langgraph::graph::state::StateGraph`, also exported at `langgraph::graph::StateGraph`. The client path begins with `langgraph_sdk`. Distribution hyphens, filesystem names and import underscores have separate roles.

For the split namespace, compose the installed provider modules at their original logical paths. Keep dependencies in the reference direction. Verify each Rust package separately and a combined downstream consumer. Generated wiring may merge namespace portions but may never add a public prelude, shortcut or renamed provider. Give internal crates, trait bridges, feature gates, macros and private generics no additional user-facing contract.

Rust syntax lacks Python keyword arguments, default parameters, inheritance and signature overloading. Compare the exact Python contract directly, and also compare the logical Rust API by owner, receiver, name, callable kind, inputs, omission rules, return and failure behavior. Use one operation for each reference method family. Keep argument parsing, trait dispatch, FFI and overload resolution private. Check an actual native consumer. A name match with changed semantics fails. Record every unavoidable language representation in the projection report and exercise it at the exact Python boundary. No unmatched public helper type is allowed. Rust Reference `src/visibility-and-privacy.md` rules `vis.default` and `vis.access` cover implicit visibility and alternative access through re-exports. Check both. For file wiring see `src/items/modules.md`, `items.mod.outlined.intro`.

For builds, stage the exact paired inputs in a temporary directory, compile the corresponding native library and assemble it as a private non-importable resource of its owner. Keep public metadata and Python paths intact. Use a function-local loader at the owning operation. Verify a missing payload fails closed. Keep build helpers, native test probes and test-only counters out of the product namespace. Integrate the private build prerequisite into the existing Make target names. Inspect the built wheel and a rebuilt source distribution. A platform-specific wheel tag and native bytes must be documented as build facts. Never ship a falsely tagged pure wheel. Require an actual implementation call from the installed artifact, including when built in isolation. If a build route produces an inert Python-only artifact, block cutover.

## Reproducible checks

These tools exist now. Run the comparisons from the control checkout against committed trees. They ignore uncommitted edits. Reject a dirty tree separately for final evidence.

```bash
python3 Roadmap/guide.py check --render
python3 Roadmap/test_identity.py -v
python3 Roadmap/identity.py "$CANDIDATE"
python3 Roadmap/identity.py "$CANDIDATE" --file libs/langgraph/langgraph/graph/state.py
python3 Roadmap/identity.py "$CANDIDATE" --native --rev "$NATIVE_SHA"
python3 Roadmap/identity.py "$CANDIDATE" --paired
```

The product comparison checks all paths, Git modes, exact frozen files, parsed manifest tables and ordered static Python declarations including literal defaults. It reports changed root, workflow or notice content for individual review. Capture the reason and approved digest for necessary build wiring and preserved attribution separately. Require no unresolved review rows. Never waive a path, mode, name, signature, test or public behavior difference. The native comparison checks projected paths and modes, package and library names, explicit versions, resolver and workspace membership. The paired comparison additionally requires a single Native-Source trailer matching the second parent. Use it for release commits, with the independent receipt from 26.7. Neither comparison can prove runtime identity or establish that a body uses Rust. Comparing the oracle to itself is only a positive control for the comparator.

The N inventory captures explicit public declarations, re-export statements, trait members, enum variants and their fields with source locations in the eight historical libraries. It uses all features on x86_64 Linux and rustdoc JSON format 61 from rustc 1.103.0-nightly, commit `47a8f579a69d8698076118bb70e11452ce91d6b3`. It is a migration starting point. Resolve implicit, macro-generated, target-specific and glob exports separately in 28.1 and 28.7. Reproduce in a disposable checkout of the Juncture starting revision with that compiler installed as nightly.

```bash
export CARGO_TARGET_DIR="$(mktemp -d)"
for package in juncture juncture-core juncture-derive juncture-checkpoint juncture-store juncture-tracing juncture-mcp juncture-telemetry
do
  cargo +nightly rustdoc --locked --all-features -p "$package" --lib -- -Z unstable-options --output-format json || exit 1
done
export RUSTDOC_JSON="$CARGO_TARGET_DIR/doc"
python3 "$CONTROL/Roadmap/rust_inventory.py" "$RUSTDOC_JSON"
```

Set CONTROL to the absolute planning checkout before running that block. Use a disposable copy of the starting revision, with no inherited Cargo workspace or user edits. Historical crate names apply only to this baseline. Reconcile all 3,401 entries against the captured compiler output. If a compiler or pin changes, review the full delta before adopting a new baseline.

The external scripts in [STEPS](STEPS.md) remain proposed work. Each source and live report must carry both revision IDs, owner, installation mode, declaration IDs, observations, rejected negative control, test results and outstanding blockers. Use the [runbook](RUNBOOK.md#exit-gate) for the combined decision.
