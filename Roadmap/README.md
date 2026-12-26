# Juncture and LangGraph test parity

**Start with [the first engineering assignment](STEPS.md#00-evidence-and-isolation).** The goal is to run the original LangGraph tests against Juncture and prove which implementation each test exercised. This directory contains the plan, per-test prompts and the tools to audit their coverage. All product changes and candidate test runs are pending.

The roadmap has **10,342 individually addressable prompts** across 26 tracks. It accounts for every pytest item collected from the pinned checkout, the separate checkpoint capability runner and test paths outside pytest. It also covers Juncture’s existing native regression gates.

| Reference | Revision |
| --- | --- |
| LangGraph 1.3.6 | `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26` |
| Juncture 0.4.0 starting point | `2bbabbf8344f693ebc986d77b6824a882aee9067` |

## Give an agent one assignment

Run these commands from the Juncture root. The reader needs Python 3.11+ and the sibling `../langgraph` checkout. It writes the prompt to standard output. It does not execute the task.

```bash
python3 Roadmap/guide.py show 00.1
python3 Roadmap/guide.py show I058
python3 Roadmap/guide.py show P1767 --point 4
python3 Roadmap/guide.py find --track 12 test_fork_by_invoke
python3 Roadmap/guide.py show P2422 --python 3.13
python3 Roadmap/guide.py show C280
python3 Roadmap/guide.py check --render
```

Start at 00.1. Use the other examples to preview the work. For a test with several assertions, first use `show` without `--point`. Pick the first failing observation and send just that numbered prompt. A point is a debugging aid. Keep the whole original test and its fixture variant as the acceptance check.

For example, P1767 point 4 asks for one observable behavior. After restoring LastValue from MISSING, submit `[5, 6]` in a single update. Expect InvalidUpdateError and check that the rejected batch left the channel empty. A passing probe closes that change. The full P1767 case also checks its type properties, successful writes and checkpoint restoration.

## Where to work

| Document | Use |
| --- | --- |
| [Design](DESIGN.md) | Review the proposed Rust and Python boundary, a worked example, package ownership and existing contracts. |
| [Implementation steps](STEPS.md) | Follow the 202 numbered engineering prompts in dependency order. Each track identifies files and local checks. |
| [Prompt packs](PACKS.md) | Browse 24 packs by behavior. Each range represents separate concrete test inputs. Expand any ID with [guide.py](guide.py). |
| [Runbook](RUNBOOK.md) | Recreate collection, provision disposable services, run each matrix cell, handle upstream skips and evaluate release evidence. |
| [Source map](inventory/sources.tsv) | Look up any of the 714 tracked LangGraph files. Each pytest module gives its ID range and counts. |
| [Pytest inventory](inventory/pytest.tsv) | Find the exact library, node ID, owner track, parameter dimensions, markers and interpreter versions for each item. |
| [Other runners](inventory/other.tsv) | Find capability cases, live scripts, Jest, image and wheel jobs, benchmarks and supplemental examples. |
| [Imports](inventory/imports.tsv) and [snapshots](inventory/snapshots.tsv) | Trace directly imported symbols to their consumers and each frozen snapshot to an exact pytest ID. |

### Recommended order

| Milestone | Tracks | Evidence needed to advance |
| --- | --- | --- |
| Prove the binding | 00–03 | Separate environments, a real native channel operation, Python error mapping and a failing missing-extension control. |
| Make persistence trustworthy | 04–08 | Serializer and cache parity, memory and SQL records, the full capability registry, stores, filters, vector search and expiry. |
| Reproduce execution | 09–14 | Ordered supersteps, retries, drain, interrupts, delta and transcript history, subgraph replay and time travel. |
| Match observable events | 15–18 | Stream and tracing projections, tool injection, agent behavior and the full local E2E cases. |
| Match clients and tooling | 19–23 | SDK source inspection, HTTP and WebSocket replay, RemoteGraph, CLI configuration and deployment doubles. SDK and CLI foundations can start after 01. |
| Verify integration and release | 24–25 | Candidate worker provenance, live tests, example images, fresh wheels, all matrix reports and native CI. |

Use the **Requires** line in each track for the exact dependencies. Local probes unlock the next foundation. An upstream module waiting for a later import stays open. Work the import list on demand. Leave a failed item assigned to its original ID, record the missing dependency and return after it lands.

## Coverage audit

Two independent collection passes agreed across eight libraries and four interpreter versions. The union contains **3,359 pytest definitions in 182 modules**, expanded into **8,976 distinct pytest items**. There are 8,976 selections each on Python 3.11–3.13 and 8,974 on 3.14. The two missing 3.14 parameters are listed in the runbook. Collection includes tests marked to skip. Test outcomes remain unmeasured.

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
| 00.1 through 25.8 | 202 | One foundation change or verification assignment. |
| I001–I567 | 567 | One direct import. Bind 540 surface imports and preserve 27 unchanged harness imports. |
| P0001–P8976 | 8,976 | One exact pytest node including its parameters. |
| C001–C429 | 429 | One of 143 capability cases for one of three full saver adapters. Include 50 JSON-generated transcripts. |
| S001–S024 | 24 | One half of an SDK program, sync or async. Run the entire script. |
| J001–J002 | 2 | One local JS example test. |
| W001–W038 | 38 | One CLI image build or service check in the workflow matrix. |
| R001–R008 | 8 | One isolated distribution check. |
| B001–B061 and D001–D020 | 81 | One benchmark name or delta scenario. |
| L001–L004 and E001–E011 | 15 | Supplemental latency checks and docstring example groups. |
| **Total** | **10,342** | **Assignments, including engineering and verification work.** |

M01–M04 in the runbook are companion checks on the four always-skipped pytest IDs. The 33,516 selectable source points across P IDs include assertions, exception checks and call sites. Neither category inflates the prompt count. The local `libs/sdk-js` contains a relocation notice. The two actual Jest tests live under `libs/cli/js-examples`.

### Pass criteria

Use [the runbook exit gate](RUNBOOK.md#exit-gate). Require real calls with verifiable candidate origin, complete capability callbacks, immutable snapshots, separate manual results and clean native checks. A skipped service, missing report or reference-only execution leaves the corresponding work open.

The proposed strategy uses Rust-backed Python packages, a narrow Node adapter and the upstream API service as a test dependency. It also requires every optional saver capability on each full adapter, a stronger acceptance target than the upstream wrappers enforce. These are planning choices for review.

The [collector](collect.py) and [audit logic](catalog.py) support future reconciliation. [Routing](routing.py) supplies starting files for triage. The actual first divergence determines where to fix a case. Names, assertion excerpts and fixtures refer to the pinned LangGraph sources. See the [LangGraph notice](LANGGRAPH-LICENSE) and [JS example notice](LANGGRAPH-JS-EXAMPLE-LICENSE).
