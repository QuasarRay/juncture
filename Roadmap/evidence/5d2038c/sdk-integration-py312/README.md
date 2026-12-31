# SDK local Agent Server integration · CPython 3.12

Candidate/native pair `5d2038c92b4f903aec87c228e7f16fd4f404d17b` and the pinned LangGraph 1.3.6 reference each pass all **55 integration IDs across 19 files** under the loopback-only offline guard. No node was skipped, missing, duplicated, unexpected, or failed. The [exact matrix comparison](matrix-compare.json) reports no differences in IDs, files, nodes, terminal outcomes, source provenance, or offline-network evidence.

The runner starts `langgraph dev` from each side's isolated API environment in `inmem` mode, binds to loopback port 2024, enables optimized streaming, and loads the four graph definitions from that side's unchanged staged SDK integration fixture. The graphs use deterministic fake models and tools. The candidate API environment has the candidate core and SDK wheels; the reference environment has the reference wheels. The SDK test clients use their matching isolated SDK environments. [Origin receipts](origins/) verify module paths and wheel RECORD hashes for both client environments and both API environments. The server-side guard recorded no blocked or simulated requests on either side.

| Side | IDs | Files | Skipped | Result |
| --- | ---: | ---: | ---: | --- |
| Candidate | 55 | 19 | 0 | [pass](candidate/result.json) |
| Reference | 55 | 19 | 0 | [pass](reference/result.json) |

This exercises the local Agent Server HTTP, WebSocket, graph, thread, run, store, reconnect and v3 streaming contracts. It does not claim coverage of the licensed deployed image or hosted LangSmith control plane. Those require separate offline protocol fixtures and remain outside this pytest result.

Reproduce the candidate or reference row from the control checkout with `parity/offline_sdk_matrix.py`. Supply the corresponding same-side CPython 3.12 SDK test environment, API environment, and staged `libs/sdk-py/integration` directory; write evidence, artifacts, and work files to fresh paths. The runner always enables the offline socket guard and starts no external service.
