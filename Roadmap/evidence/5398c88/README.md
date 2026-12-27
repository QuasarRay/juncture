# Incremental native projection evidence: 5398c88

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact pair

- Pair commit: `5398c880d3475813ec5f072aa22fd07ebdf82fec`
- Candidate source commit: `55f902c3b27a34bba076b1707f0570dc036be782`
- Candidate tree: `430f81b517f5351b55315051e0af8e7c670159d4`
- Native source commit: `76fc0d246053eaef7900cbfc260d155b6065776b`
- Native source tree: `f4e8bf6de7190b39db6dc24d0efecc41026e729a`

Pair inspection confirms the full `Native-Source` trailer and unchanged candidate tree. The staged-workspace build was made from this exact pair with Rust 1.97.0 and CPython 3.12.16; its [receipt](pair-build-cp312.json) records artifact SHA-256 `1ff0bf707dd79d6aca421a1c222f74fdcb40cb72d0ca94f780681bd3fe96a992` and passes independent receipt verification.

## Work completed

The native channel helpers now register through `libs/langgraph/langgraph/channels/__init__.rs`, which mirrors the Python channel package owner and keeps channel registrations together. `last_value.rs` delegates channel registration to this module; the registered function names and behavior stay the same.

## Verification

- `cargo fmt --all -- --check` passed. `cargo test --workspace --locked --offline`: 11 passed, 0 failed. `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` passed.
- The native BaseChannel contract tests and unchanged upstream `libs/langgraph/tests/test_channels.py` passed **42 tests**. See the [focused JUnit report](test-base-channel-and-channels-cp312.xml).
- The full no-service `libs/langgraph/tests` suite passed on CPython 3.12.16 with `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`: **3,524 passed, 43 skipped**, all **58 snapshots passed**, zero failures or errors. See [the JUnit report](test-langgraph-nodocker-cp312.xml). The 43 skips are service-dependent cases disabled by the no-service lane.
- The static Python declaration comparison reports **0 differences**.
- The native projection audit reports **178 differences**: 177 required paths missing, no extra paths and one workspace-membership mismatch. The tree now has 18 Rust files, 2 of 7 library manifests and 2 of 7 workspace packages; 22 of 199 required native paths are present. See the [native identity audit](identity-audit.md).

The service-enabled core lane and downstream package lanes have not been rerun on this pair. The complete 199-path Rust projection, all seven manifests and workspace members, service-backed tests, downstream suites, CLI Compose deployment, SDK reconnect programs and extended Rust-backed conformance remain open. This evidence does not establish full LangGraph test, API or repository parity.
