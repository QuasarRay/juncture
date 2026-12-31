# Juncture pair `b26ef3f`

Candidate pair `b26ef3f9cfbfb58069a0abf9879e7eb1575513ff` pairs candidate source `bf3121af2008f4155eaf4ade8d7667a0278ac69f` (tree `c06c14729caf7167c8eac2ebfec4d371cbc44cdb`) with native source `e1e14546cd23e5934a72447d184a6d1e5cc16c3f` (tree `db2401ebe5584de87dcf702d50cec36d1cb21a8f`). The reference is LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Verified

- The Rust `InMemoryCache` owner is connected through the paired `_langgraph_native` extension and the existing Python owner. The CPython 3.12 candidate wheel loads `_NativeInMemoryCache` at runtime.
- The complete LangGraph core unit matrix passes on candidate and reference: **6,028 IDs across 68 files**, with 6,024 passed and four matching upstream skips on each side. The comparison has no ID, node, outcome, provenance, or offline-network differences. See the [matrix evidence](offline-core-py312/README.md) and [comparison receipt](offline-core-py312/comparison.json).
- The Python `InMemoryCache` owner kept its public declarations, but this pair's loader is a private module-level helper. That implementation was moved into the existing constructor in the next pair to restore the zero-difference static projection.

This is historical evidence for the `b26ef3f` pair. The following `76948b8` pair keeps the same native bridge and changes only the placement of the loader body; its focused cache tests pass, but the full core matrix has not been replayed on that pair.
