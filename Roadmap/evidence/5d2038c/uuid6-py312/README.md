# UUIDv6 checkpoint identifier evidence · CPython 3.12

Candidate/native pair `5d2038c92b4f903aec87c228e7f16fd4f404d17b` contains candidate source `37be7abfe1ed95fe4865763add664405d3af9852` and native source `b3cca62a5e534050a57443c845308d2891610ee9`. The candidate tree is `9eb2b5c9f8b04fcf306d5913fd0139d24f38527c`; the native tree is `12472b1ea0a9cdb837e832a3c6a4de0de6c85361`.

The checkpoint package keeps its existing Python API and uses the paired Rust extension to encode UUIDv6 timestamp, sequence, and node fields. Candidate and reference wheels were built offline from their pinned source commits and installed in separate fresh environments created from the matching frozen test locks. Wheel receipts and digests are in [wheels](wheels/); environment receipts are in [the evidence root](../).

| Check | Candidate | Reference | Offline result |
| --- | ---: | ---: | --- |
| Native UUIDv6 field-encoding regression | 1 passed | — | No network required |
| P3955, seeded-update Pregel regression | 1 passed | 1 passed | 0 blocked requests each |
| P0304, memory checkpoint conformance | 1 passed | 1 passed | 0 blocked requests each |
| Full `tests/test_pregel.py` inventory | 1,018 passed, 0 skipped | 1,018 passed, 0 skipped | 0 blocked requests each |

The exact Pregel outcome maps match with no missing, unexpected, duplicate, or differing nodes. That run used the repository's disposable PostgreSQL 16 and Redis 7 containers on an internal-only Docker network with loopback relays. The resource runner removed the containers it started after each side. The paired file comparison is [pregel-file-comparison.json](pregel-file-comparison.json); per-side receipts, event streams, logs, and offline-network reports are under [runs](runs/).

[Installed import origins](import-origins.json) confirm the candidate test environment loaded `langgraph.checkpoint.base.id` and the `_langgraph_native` extension from its installed wheels. The reference loaded its pinned pure-Python checkpoint module and no native extension. The native-call profile test is recorded in [native-contract.xml](native-contract.xml).

This focused evidence does not close the full acceptance gate. The 8,976-ID offline suite result belongs to prior pair `340afed`; the complete inventory, interpreter/platform matrix, supplemental runners, and native repository projection still need current-pair evidence. The current native projection has 146 missing Rust paths and one workspace-membership difference.
