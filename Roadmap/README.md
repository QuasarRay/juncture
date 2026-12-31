# Juncture · Exact LangGraph API, repository and test parity

**Start with [the identity contract](IDENTITY.md) and [26.1](STEPS.md#26-repository-layout-and-pairing).** The goal is to make Juncture follow LangGraph’s exact repository layout, API design, names, packages and behavior while implementing the runtime in Rust. Passing the suite is one required check. Every missing or surplus path, public name, parameter, default, overload and behavior must also be accounted for.

This roadmap provides **23,718 individually addressable prompts across 31 tracks**. Every earlier assignment keeps its ID. Reissue previously copied prompts from this revision. The latest exact pair is `b1a8c846d20c8655d1f2179699ae696fc1a35362` with native source `79db50ea5c7ebdfa29f0e6bfe3f19ce567e5c9d1`. Its Python API/layout projection has zero static differences. Rust formatting, Clippy with warnings denied, and all 83 workspace tests pass. Its offline CPython 3.12 core matrix matches the pinned reference for all 6,028 IDs across 68 files: 6,024 passes and four upstream skips per side. The native projection still has 144 required paths missing plus one workspace-membership mismatch. Other current-pair interpreter/package/platform lanes, conformance, distributed-agent tests, and full native repository/API parity remain open. See the [latest pair evidence](evidence/b1a8c84/README.md), [core matrix](evidence/b1a8c84/offline-core-py312/README.md), and [execution record](EXECUTION.md).

## Offline-first execution status

The latest `b1a8c84` pair runs the full CPython 3.12 core test matrix offline on candidate and reference with exact results. Its Rust cache extension loads through the existing Python owner, and Clippy passes with warnings denied. Local API, PostgreSQL and Redis fixtures keep the matrix self-contained; the offline network guard records no blocked external requests. Core interpreter matrices for Python 3.11, 3.13 and 3.14, remaining package and workflow lanes, distributed-agent tests, independent extended Rust conformance, and identical native repository/API layout remain open. See the [latest pair evidence](evidence/b1a8c84/README.md), [core comparison](evidence/b1a8c84/offline-core-py312/comparison.json), [earlier package evidence](evidence/e96cf3c/package-py312/README.md), and [execution record](EXECUTION.md).

| Reference | Revision |
| --- | --- |
| LangGraph 1.3.6 | `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26` |
| Juncture 0.4.0 with the original roadmap | `6e71ee71d6868d3d3117c3952e7b4c53cee19809` |

At the starting pin, **709 paths are missing, 454 are surplus and all five shared files differ**. The proposed final default checkout has exactly 714 paths. Ordinary Rust sources live in a pinned, reachable commit of this same repository, mirroring the library and module structure. The independent planning checkout retains Roadmap and the proposed test harness. [Read the rationale and build constraints](IDENTITY.md#three-working-locations).

## Give an agent one assignment

Run these commands from the Juncture control checkout root. The reader needs Python 3.11+ and the sibling `../langgraph` checkout. It writes the prompt to standard output. It does not execute the task.

```bash
python3 Roadmap/guide.py show 26.1
python3 Roadmap/guide.py show F0395
python3 Roadmap/guide.py find --track 27 StateGraph.compile
python3 Roadmap/guide.py show A03913
python3 Roadmap/guide.py show N0992
python3 Roadmap/guide.py show X0206
python3 Roadmap/guide.py show I058
python3 Roadmap/guide.py show P1767 --point 4
python3 Roadmap/guide.py find --track 12 test_fork_by_invoke
python3 Roadmap/guide.py show P2422 --python 3.13
python3 Roadmap/guide.py show C280
python3 Roadmap/guide.py check --render
python3 Roadmap/test_identity.py -v
```

Start at 26.1. The next examples inspect the exact StateGraph file, compile declaration, historical invoke_async migration and retirement of its old builder file. Use the remaining examples to preview suite work. For a test with several assertions, first use `show` without `--point`. Pick the first failing observation and send just that numbered prompt. A point is a debugging aid. Keep the whole original test and its fixture variant as the acceptance check.

For example, P1767 point 4 asks for one observable behavior. After restoring LastValue from MISSING, submit `[5, 6]` in a single update. Expect InvalidUpdateError and check that the rejected batch left the channel empty. A passing probe closes that change. The full P1767 case also checks its type properties, successful writes and checkpoint restoration.

## Where to work

| Document | Use |
| --- | --- |
| [Identity](IDENTITY.md) | Resolve conflicts, look up concrete API renames and review the exact path, packaging and native build requirements. |
| [Design](DESIGN.md) | Follow the Rust and Python boundary and a worked example. |
| [Path decisions](inventory/layout.tsv) | Assign each target file and every old path that must leave the product. |
| [API inventory](inventory/surface.tsv) | Look up a single definition, overload, class, field, import or alias, including names absent from the tests. |
| [Native migration](inventory/native.tsv) | Resolve one old Rust declaration or re-export and its downstream use. |
| [Static comparator](identity.py) and [regression tests](test_identity.py) | Compare a committed candidate to the reference, or check both revisions and their linkage with --paired. |
| [Implementation steps](STEPS.md) | Follow the 242 numbered engineering prompts in the order below. Each track identifies files and local checks. |
| [Prompt packs](PACKS.md) | Browse 24 packs by behavior. Each range represents separate concrete test inputs. Expand any ID with [guide.py](guide.py). |
| [Runbook](RUNBOOK.md) | Recreate collection, provision disposable services, run each matrix cell, handle upstream skips and evaluate release evidence. |
| [Source map](inventory/sources.tsv) | Look up any of the 714 tracked LangGraph files. Each pytest module gives its ID range and counts. |
| [Pytest inventory](inventory/pytest.tsv) | Find the exact library, node ID, owner track, parameter dimensions, markers and interpreter versions for each item. |
| [Other runners](inventory/other.tsv) | Find capability cases, live scripts, Jest, image and wheel jobs, benchmarks and supplemental examples. |
| [Imports](inventory/imports.tsv) and [snapshots](inventory/snapshots.tsv) | Trace directly imported symbols to their consumers and each frozen snapshot to an exact pytest ID. |

### Recommended order

| Milestone | Tracks | Evidence needed to advance |
| --- | --- | --- |
| Establish ownership | 26.1–26.3, then 00 | Record the path delta, assign F and X rows, isolate environments and verify both source trees. |
| Establish the build | 26.4–26.8, 27.1–27.2, 28.1 | Check the first files, projection, compiler inventory and paired build mechanism. Keep remaining paths queued. |
| Prove the first call | 01.1–01.7, 27.3, 28.2, then 02–03 | Exercise one native channel operation, Python errors and missing-binary controls. Use the remaining 01 assignments as dependencies land. |
| Migrate one owner at a time | 27.4–27.8, 28.3–28.8, 29 alongside 02–24 | Compare A and N rows, export sets, packaging, notices and old-use rejection as each corresponding behavior lands. |
| Make persistence trustworthy | 04–08 | Serializer and cache parity, memory and SQL records, the exact provider capability sets and separate extended registry, stores, filters, vector search and expiry. |
| Reproduce execution | 09–14 | Ordered supersteps, retries, drain, interrupts, delta and transcript history, subgraph replay and time travel. |
| Match observable events | 15–18 | Stream and tracing projections, tool injection, agent behavior and the full local E2E cases. |
| Match clients and tooling | 19–23 | SDK source inspection, HTTP and WebSocket replay, RemoteGraph, CLI configuration and deployment doubles. SDK and CLI foundations can start after 01. |
| Verify integration | 24 | Candidate worker provenance, live tests and example images. |
| Verify cutover | 30.1–30.6, 25.1–25.7, 30.7, 25.8, 30.8 | Retire every obsolete path, check a clean clone, reconcile all release evidence and prove rollback. |

Use the **Requires** line in each track for the exact dependencies. Local probes unlock the next foundation. An upstream module waiting for a later import stays open. Work the import list on demand. Leave a failed item assigned to its original ID, record the missing dependency and return after it lands.

## Coverage audit

The new identity inventory covers 714 F rows, 454 X rows, 8,766 A rows in 203 of 208 Python modules and 3,401 N rows across eight original library crates. A rows include private names and the conformance harness. Five empty or docstring-only modules have their own F rows and no A rows. Dynamic, inherited, feature-specific and generated names require the additional runtime and downstream checks in tracks 27–29.

Fresh collection across eight libraries and four interpreter versions reproduced the original two passes, including exact node IDs, markers and parameter names. The union contains **3,359 pytest definitions in 182 modules**, expanded into **8,976 distinct pytest items**. There are 8,976 selections each on Python 3.11–3.13 and 8,974 on 3.14. The two missing 3.14 parameters are listed in the runbook. Collection includes tests marked to skip. Collection counts do not establish outcomes; see the [execution record](EXECUTION.md) for per-pair results and open matrix rows.

| Library | Files | Definitions | Distinct items | IDs |
| --- | ---: | ---: | ---: | --- |
| checkpoint | 5 | 140 | 303 | P0001–P0303 |
| checkpoint-conformance wrapper | 1 | 1 | 1 | P0304 |
| checkpoint-postgres | 8 | 102 | 436 | P0305–P0740 |
| checkpoint-sqlite | 10 | 109 | 197 | P0741–P0937 |
| cli | 17 | 498 | 784 | P0938–P1721 |
| langgraph | 68 | 1,710 | 6,028 | P1722–P7749 |
| prebuilt | 10 | 174 | 461 | P7750–P8210 |
| sdk-py | 63 | 625 | 766 | P8211–P8976 |
| **Total** | **182** | **3,359** | **8,976** | |

The pytest inventory includes the 34 local stream E2E items, 55 SDK integration items, five live CLI template cases and 45 items owning 74 snapshot entries. The PostgreSQL functions named test_data are fixtures in test_sync.py and test_async.py. A simple name scan counts both as tests.

### How the prompt count is built

| IDs | Number | Unit of work |
| --- | ---: | --- |
| 00.1 through 30.8 | 242 | One foundation change or verification assignment. Start with 26.1. |
| F0001–F0714 | 714 | Match one exact target path, owner, mode and content policy. |
| X0001–X0454 | 454 | Migrate or retire one surplus path. |
| A00001–A08766 | 8,766 | Match one declaration or explicit binding occurrence. |
| N0001–N3401 | 3,401 | Resolve one historical public Rust declaration or re-export. |
| I001–I567 | 567 | One direct import. Bind 540 surface imports and preserve 27 unchanged harness imports. |
| P0001–P8976 | 8,976 | One exact pytest node including its parameters. |
| C001–C429 | 429 | One of 143 capability cases per provider, with exact product detection and a separate extended fixture. Include all 50 JSON transcripts. |
| S001–S024 | 24 | One half of an SDK program, sync or async. Run the entire script. |
| J001–J002 | 2 | One local JS example test. |
| W001–W038 | 38 | One CLI image build or service check in the workflow matrix. |
| R001–R008 | 8 | One isolated distribution check. |
| B001–B061 and D001–D020 | 81 | One benchmark name or delta scenario. |
| L001–L004 and E001–E011 | 15 | Supplemental latency checks and docstring example groups. |
| **Total** | **23,718** | **Assignments, including engineering and verification work.** |

M01–M04 in the runbook are companion checks on the four always-skipped pytest IDs. The 33,516 selectable source points across P IDs include assertions, exception checks and call sites. Neither category inflates the prompt count. The local `libs/sdk-js` contains a relocation notice. The two actual Jest tests live under `libs/cli/js-examples`.

### Pass criteria

Use [the runbook exit gate](RUNBOOK.md#exit-gate). Require the exact tracked tree, matching Rust API projection, correct installed sources, two-way namespace and signature checks, actual native calls, immutable tests and snapshots, manual outcomes and independent regression evidence. Any unverified difference stays open.

The original product saver classes expose 120 memory, 69 SQLite and 77 PostgreSQL cases through the capability detector. Match those sets exactly. Run all 143 cases per backend in separate test-only fixtures. This preserves the complete coverage goal and prevents unsupported capabilities from leaking into the product.

The [collector](collect.py), [catalog](catalog.py) and [native inventory checker](rust_inventory.py) support reconciliation. [Routing](routing.py) identifies initial owners for triage. The actual first divergence determines the fix. Names, assertion excerpts and fixtures refer to the pinned sources. Retain the [LangGraph notice](LANGGRAPH-LICENSE) and [JS example notice](LANGGRAPH-JS-EXAMPLE-LICENSE).
