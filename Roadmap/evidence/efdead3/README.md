# Incremental native projection evidence: efdead3

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact pair

- Pair commit: `efdead34969892ab2d2715f4c1b601795fde640b`
- Candidate source commit: `55f902c3b27a34bba076b1707f0570dc036be782`
- Candidate tree: `430f81b517f5351b55315051e0af8e7c670159d4`
- Native source commit: `48a8bdeae86747a5e8bd5398bbdeee348683af40`
- Native source tree: `dabac772d2fd3e74638905c86afe81f0cfa6b6c2`

`parity/pair.py inspect` verifies the two parents, full `Native-Source` trailer and unchanged candidate tree. The staged-workspace build was made from this exact pair with Rust 1.97.0 and CPython 3.12.16; its [receipt](pair-build-cp312.json) records artifact SHA-256 `86ef565a95d041208af70ae4a7e210ead31df54cefdfbb47ba869a6e61f2b529`.

## Work completed

The native `langgraph` extension now owns `BaseChannel`'s default `copy`, `checkpoint`, `is_available`, `consume` and `finish` operations at `libs/langgraph/langgraph/channels/base.rs`. The Python methods dispatch to the native implementation when loaded and retain their prior fallback behavior otherwise. Empty-channel handling matches the Python contract, while other exceptions pass through unchanged.

## Verification

- `cargo fmt --all -- --check` passed.
- `cargo test --workspace --locked --offline`: 11 passed, 0 failed. `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` passed.
- The new native BaseChannel contract tests passed: **3 passed**. They check native dispatch, empty and populated state, copy behavior, exception propagation and the Python fallback. Combined with the unchanged upstream `libs/langgraph/tests/test_channels.py`, the focused lane passed **42 tests**; see the [JUnit report](test-base-channel-and-channels-cp312.xml).
- The full no-service `libs/langgraph/tests` suite passed on CPython 3.12.16 with `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`: **3,524 passed, 43 skipped**, all **58 snapshots passed**, zero failures or errors. See [the JUnit report](test-langgraph-nodocker-cp312.xml). The 43 skips are service-dependent cases disabled by the no-service lane.
- `Roadmap/test_identity.py` and `parity/tests/test_pair.py`: **12 passed, 7 subtests passed**. The Roadmap coverage check rendered and verified all **23,717 assignable prompt IDs**.
- The static Python declaration comparison reports **0 differences**.
- The native projection audit reports **179 differences**: 178 required paths missing, no extra paths and one workspace-membership mismatch. The tree now has 17 Rust files, 2 of 7 library manifests and 2 of 7 workspace packages; 21 of 199 required native paths are present. See the [native identity audit](identity-audit.md).

The service-enabled core lane and downstream package lanes have not been rerun on this pair. The complete 199-path Rust projection, all seven manifests and workspace members, service-backed tests, downstream suites, CLI Compose deployment, SDK reconnect programs and extended Rust-backed conformance remain open. This evidence does not establish full LangGraph test, API or repository parity.
