# Exact pair evidence · `b1a8c84`

The current candidate/native pair is `b1a8c846d20c8655d1f2179699ae696fc1a35362` / `79db50ea5c7ebdfa29f0e6bfe3f19ce567e5c9d1`. The candidate tree has zero static Python API/layout differences against pinned LangGraph 1.3.6. Rust formatting, Clippy with warnings denied, and all 83 workspace tests pass.

The full offline CPython 3.12 LangGraph core matrix passes on candidate and reference: 6,028 IDs across 68 files, with 6,024 passes and four matching upstream skips per side. Exact comparison has no differences. The CPython 3.11 candidate matrix also passes all 6,028 IDs (6,024 pass and four upstream skips); its current-pair reference replay and comparison remain pending. The candidate wheel loads the Rust cache implementation through the existing Python owner.

- [Native implementation, lint, and runtime evidence](native/README.md)
- [CPython 3.12 core matrix and comparison](offline-core-py312/README.md)
- [CPython 3.11 candidate core matrix](offline-core-py311/README.md)
- [Pair identity](pair-inspect.json)
- [Python API/layout projection](identity-python.txt)
- [Native projection](identity-native.txt)

The complete goal remains open. The Rust projection has 144 required paths missing and one workspace-membership mismatch. Current-pair core interpreter matrices for CPython 3.11, 3.13, and 3.14, all other current-pair package/platform and CI lanes, complete conformance and distributed-agent suites, and the remaining repository/API parity work still need implementation and evidence.
