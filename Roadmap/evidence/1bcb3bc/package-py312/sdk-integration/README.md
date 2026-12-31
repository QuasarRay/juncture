# SDK local Agent Server integration · CPython 3.12

Candidate/native pair `1bcb3bcdfabed63af73bc3ba344ea142c6121036` and the pinned LangGraph 1.3.6 reference each pass all **55 SDK integration IDs across 19 files** under the loopback-only offline guard. Both sides have zero failures, skips, missing nodes, duplicate nodes, or unexpected nodes. The [exact matrix comparison](comparison.json) reports no differences in IDs, files, nodes, terminal outcomes, pinned provenance, or offline-network evidence.

The runner starts the matching `langgraph dev` CLI with `LANGGRAPH_RUNTIME_EDITION=inmem`, bound to `127.0.0.1:2024`, and loads the four unchanged graph fixtures from each side's staged SDK integration project. The candidate server and client environments use the exact pair's CPython 3.12 wheel. Its wheel SHA-256 is `cd2d439111a3ca2f484a91c9f6da09b0f2fa1211737d5806934b8ad5131145d3`; see the [build receipt](../../native/build-py312.json). The reference environments use the pinned reference wheel. The four [origin receipts](origins/) verify imported module roots and package `RECORD` entries for both client environments and both API environments; the candidate core distribution checks 90 entries and the reference checks 89.

| Side | IDs | Files | Skipped | Blocked external attempts | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate | 55 | 19 | 0 | 0 | [pass](candidate/artifacts/MATRIX-sdk-py-candidate-py312-integration-9484ec3a60de4d8999803836bf6664b4.json) |
| Reference | 55 | 19 | 0 | 0 | [pass](reference/artifacts/MATRIX-sdk-py-reference-py312-integration-dd8ff07cfa7f4d94b142e4422b38f9a2.json) |

This covers the SDK HTTP, WebSocket, graph, thread, run, store, reconnect, and v3 streaming contracts against the local Agent Server. It does not cover the licensed deployed image or hosted LangSmith control plane; those remain separate gates in the offline acceptance plan.

Reproduce from the control checkout with `parity/offline_sdk_matrix.py`. Supply the matching CPython 3.12 SDK test environment, API environment, and staged `libs/sdk-py/integration` directory for each side. The runner starts the server locally and enforces offline networking.
