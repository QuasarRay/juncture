# Explicit checkpoint coordinate selection

Candidate `afe743d0f4d5b54d9746705511a46c6dd52f2178` is paired with native source `3bf36a055ab9eb73a13169b25af493b94b067c4a`. Their trees are `933cd1eff0f0e8661de734314a0c3dd85fae9f15` and `6b27b9954c5b51449ef884b3027d836c6a46485e`. Pair inspection and the CPython 3.12 build receipt pass. The native artifact SHA-256 is `bd9621246bc0cc73fbec9977c4b09030469f987776034bbcf3eac071b82e5092`.

`ensure_config` uses a private Rust helper to decide whether explicit configurable values contain a checkpoint coordinate. An explicit `thread_id`, namespace, checkpoint ID or map clears ambient lineage before shallow merging. The regression verifies the stale ambient namespace and checkpoint ID do not leak and neither input is mutated. The existing Python predicate remains as a fallback when no extension is available. The upstream Python signatures and public exports are unchanged.

## Results

- Native contract suite plus unchanged upstream `tests/test_utils.py`: **93 passed, 1 warning**. JUnit: [native and utilities](native-utils-cp312.xml).
- Full core suite without services on CPython 3.12.16: **3,524 passed, 43 skipped, 358 warnings**; all 58 snapshots passed. JUnit: [core no-service](core-no-service-cp312.xml).
- Rust format, workspace tests (**3 passed**) and Clippy with warnings denied pass. Ruff check and Ruff format pass for the changed Python files.
- The paired native artifact and receipt are [native binary](native-cp312.so) and [build receipt](pair-build-cp312.json).

## Remaining work

This verifies the explicit-coordinate slice of Roadmap 03.5. Tags, configurable merge precedence, callback merging, metadata merge/copy behavior and environment-derived recursion limits remain open. Other interpreters, service lanes, downstream packages, conformance, cross-platform and API identity gates still need current-pair evidence. Full LangGraph parity remains incomplete.
