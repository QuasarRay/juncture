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
- The full service-enabled core suite passed on the same pair on CPython 3.12.16: **6,024 passed, 4 skipped**, all **58 snapshots passed**, zero failures or errors. Redis 7, PostgreSQL 16 and the local in-memory API service were available. See [the service JUnit report](test-langgraph-services-cp312.xml).
- The complete `langgraph-prebuilt` suite passed: **461 passed**, all 16 snapshots passed. The checkpoint suites passed against the local services: Redis **303**, SQLite **187 passed and 2 skipped**, PostgreSQL **436 on PostgreSQL 15** and **436 on PostgreSQL 16**. The SQLite TTL refresh case passed after one timing-sensitive retry. The checkpoint-conformance pytest wrapper passed **1 test**. Reports: [prebuilt](test-prebuilt-full-cp312.xml), [Redis](test-checkpoint-redis-cp312.xml), [SQLite](test-checkpoint-sqlite-cp312.xml), [PostgreSQL 15](test-checkpoint-postgres-pg15-cp312.xml), [PostgreSQL 16](test-checkpoint-postgres-pg16-cp312.xml) and [conformance wrapper](test-checkpoint-conformance-cp312.xml).
- The SDK normal lane passed **711 tests**, with its **55 integration cases deselected**. The four-graph local API integration lane passed **55 tests** against `langgraph-api==0.20.1`, using `langchain==1.7.1` and `deepagents==0.7.56`. Reports: [SDK normal](test-sdk-py-cp312.xml) and [SDK integration](test-sdk-integration-cp312.xml).
- The CLI unit suite passed **779 tests** and its template URL suite passed **5 tests**. The unit test environment supplied a temporary `docker-compose --version --short` probe reporting 2.27.0; no Compose deployment was run. Reports: [CLI unit](test-cli-unit-cp312.xml) and [CLI templates](test-cli-templates-cp312.xml).
- The checkpoint product conformance profile matches the pinned oracle across all **343 callbacks** on CPython 3.12.16: memory **120**, SQLite **69**, PostgreSQL 15 **77** and PostgreSQL 16 **77**. The comparator regression suite passes **8 tests**. These profiles exercise the saver APIs; the independent Rust-backed extended fixture remains open. See the [exact-pair conformance report index](conformance/README.md).
- The static Python declaration comparison reports **0 differences**.
- The native projection audit reports **178 differences**: 177 required paths missing, no extra paths and one workspace-membership mismatch. The tree now has 18 Rust files, 2 of 7 library manifests and 2 of 7 workspace packages; 22 of 199 required native paths are present. See the [native identity audit](identity-audit.md).

The complete 199-path Rust projection, all seven manifests and workspace members, remaining package/interpreter/platform rows, CLI Compose deployment, supplemental SDK reconnect programs and extended Rust-backed conformance remain open. Most runtime ownership still executes through Python. This evidence does not establish full LangGraph test, API or repository parity.
