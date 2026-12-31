# Current-pair core matrix: CPython 3.12

These runs exercised Juncture pair `1bcb3bcdfabed63af73bc3ba344ea142c6121036` and the pinned LangGraph 1.3.6 reference against the same core inventory on CPython 3.12.16. The candidate source is `37be7abfe1ed95fe4865763add664405d3af9852`; the paired native source is `39c8ffb432e2d2d709a674e213ec1531f67881f1`.

Both sides observed all **6,028 expected pytest inventory IDs** across the same 68 files. Each passed 6,024 and retained the same four upstream skips. The complete receipt comparison reports no differences in inventory IDs, nodes, terminal outcomes, file set, provenance, or offline network evidence. Neither side had failed files, missing or duplicate nodes, unexpected outcomes, or blocked external network attempts. The local API fixtures and disposable PostgreSQL 16 and Redis 7 services ran on an internal-only Docker network with cached images.

The candidate wheel was rebuilt from the exact current pair. Its native artifact SHA-256 is `c1e6cc9b82629d952eaa63e20669bfe8e8574a43bcda436c716af1ba4a7b1b63`; the wheel SHA-256 is `cd2d439111a3ca2f484a91c9f6da09b0f2fa1211737d5806934b8ad5131145d3`. See [the build receipt](../native/build-py312.json) and [wheel](../native/wheels/langgraph-1.3.6-cp312-cp312-linux_x86_64.whl).

- [Candidate matrix receipt](candidate/artifacts/MATRIX-langgraph-candidate-py312-unit-89b13e18e77f4da69c118dc3a1c3e5de.json)
- [Reference matrix receipt](reference/artifacts/MATRIX-langgraph-reference-py312-unit-34536ffb04db428f85d01ad3eaf9cc3c.json)
- [Exact candidate/reference comparison](comparison.json)
- [Candidate offline API network report](candidate/api-server-offline-network.json)
- [Reference offline API network report](reference/api-server-offline-network.json)
- [Candidate per-file receipts and logs](candidate/artifacts/)
- [Reference per-file receipts and logs](reference/artifacts/)

This closes the current pair's CPython 3.12 LangGraph core matrix only. Other package, interpreter, platform, supplemental runner, and native repository/API projection gates remain open.
