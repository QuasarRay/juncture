# Current-pair LangGraph core matrix: CPython 3.11

This run tests the exact candidate/native pair `5d2038c92b4f903aec87c228e7f16fd4f404d17b` against pinned LangGraph 1.3.6. The pinned candidate source is `37be7abfe1ed95fe4865763add664405d3af9852`; the Rust source is `b3cca62a5e534050a57443c845308d2891610ee9`.

Both sides ran all **6,028 pytest inventory IDs across 68 files**. Candidate and reference each observed 6,028 IDs, passed 6,024, and retained the same four upstream skips. There were no failed or missing files, missing or duplicate nodes, unexpected outcomes, or blocked network requests. The [matrix comparison](matrix-compare.json) reports exact file, inventory, node, terminal outcome, provenance, and offline-evidence equality.

The runner used a same-side local `langgraph dev` in-memory API fixture and disposable PostgreSQL 16 and Redis 7 containers on an internal-only network with cached images. The loopback-only network guard recorded zero blocked requests. The upstream tests were staged from the pinned Git inputs and were not edited.

The candidate wheel contains the paired native extension. The [build receipt](wheels/candidate/build.json) identifies both immutable source trees and the native artifact digest. The [wheel manifest](wheel-sha256.json) records hashes for the candidate and reference core and checkpoint wheels. Fresh-process [candidate](origins/candidate.json) and [reference](origins/reference.json) origin checks verified installed module locations and all distribution `RECORD` entries.

- [Candidate matrix receipt](candidate/artifacts/MATRIX-langgraph-candidate-py311-unit-2482617f67e64f7dbc31cddd09bff006.json)
- [Reference matrix receipt](reference/artifacts/MATRIX-langgraph-reference-py311-unit-fe3c0bad90e64a7aa5d680a421a202c0.json)
- [Candidate offline network report](candidate/api-server-offline-network.json)
- [Reference offline network report](reference/api-server-offline-network.json)

This closes the current-pair core unit lane on CPython 3.11 alongside the complete CPython 3.12 package matrix. Current-pair core coverage on CPython 3.13 and 3.14, the other supplemental workflows, and exact native repository/API projection remain open.
