# Current-pair core matrix: CPython 3.11

These runs exercised both Juncture candidate pair `1bcb3bcdfabed63af73bc3ba344ea142c6121036` and the pinned LangGraph reference against the same core inventory. The candidate source is `37be7abfe1ed95fe4865763add664405d3af9852`; the paired native source is `39c8ffb432e2d2d709a674e213ec1531f67881f1`.

Both sides observed all **6,028 expected pytest inventory IDs** across the same 68 files. Each passed 6,024 and retained the same four upstream skips. The complete receipt comparison reports no differences in inventory IDs, nodes, terminal outcomes, file set, provenance, or offline network evidence. Neither side had failed files, missing or duplicate nodes, unexpected outcomes, or blocked external network attempts. The local API fixtures and disposable PostgreSQL 16 and Redis 7 services ran on an internal-only Docker network with cached images.

The installed candidate wheel was built from the exact pair. Its native artifact SHA-256 is `c4b954f9d8a0e776159efa21cf98030b05ca08e1de832ae921deb9bde766b238`; see [the build receipt](../native/build-py311.json) and [wheel](../native/wheels/langgraph-1.3.6-cp311-cp311-linux_x86_64.whl).

- [Candidate matrix receipt](candidate/artifacts/MATRIX-langgraph-candidate-py311-unit-6507307e81154e178f95abf02c985686.json)
- [Reference matrix receipt](reference/artifacts/MATRIX-langgraph-reference-py311-unit-39f35bf80c374e028a007fef26605413.json)
- [Exact candidate/reference comparison](comparison.json)
- [Candidate offline API network report](candidate/api-server-offline-network.json)
- [Reference offline API network report](reference/api-server-offline-network.json)
- [Per-file receipts and logs](candidate/artifacts/)

This closes the current pair's CPython 3.11 LangGraph core matrix only. Other package, interpreter, platform, supplemental runner, and native repository/API projection gates remain open.
