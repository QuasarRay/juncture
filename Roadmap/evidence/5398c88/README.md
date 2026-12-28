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
- The CLI unit suite passed **779 tests** and its template URL suite passed **5 tests**. The unit test environment supplied Docker Compose 2.27.0. All candidate CLI image-build rows passed on CPython 3.11 and 3.14, including the expected prerelease-resolution failures. The 16 licensed service-start rows remain blocked by the absent LangSmith API key; W002 was attempted locally and stopped at license verification. See [CLI workflow evidence](cli-workflows.md) and reports for [CLI unit](test-cli-unit-cp312.xml) and [CLI templates](test-cli-templates-cp312.xml).
- The checkpoint product conformance profile matches the pinned oracle across all **343 callbacks** on CPython 3.12.16: memory **120**, SQLite **69**, PostgreSQL 15 **77** and PostgreSQL 16 **77**. The comparator regression suite passes **8 tests**. These profiles exercise the saver APIs; the independent Rust-backed extended fixture remains open. See the [exact-pair conformance report index](conformance/README.md).
- The static Python declaration comparison reports **0 differences**.
- The native projection audit reports **178 differences**: 177 required paths missing, no extra paths and one workspace-membership mismatch. The tree now has 18 Rust files, 2 of 7 library manifests and 2 of 7 workspace packages; 22 of 199 required native paths are present. See the [native identity audit](identity-audit.md).

The complete 199-path Rust projection, all seven manifests and workspace members, remaining platform rows, licensed CLI service-start checks, supplemental SDK reconnect programs and extended Rust-backed conformance remain open. Most runtime ownership still executes through Python. This evidence does not establish full LangGraph test, API or repository parity.

## Additional cross-interpreter evidence for this pair

- The complete no-service core suite passes on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10: **3,524 passed, 43 skipped and all 58 snapshots passed** on each interpreter. See the `test-langgraph-nodocker-cp311.xml`, `test-langgraph-nodocker-cp313.xml` and `test-langgraph-nodocker-cp314.xml` reports alongside the CPython 3.12 report above.
- The service-enabled core suite passes on CPython 3.11.18, 3.12.16 and 3.13.18 with **6,024 passed, 4 skipped and all 58 snapshots**; CPython 3.14.10 passes **6,022 passed, 6 skipped and all 58 snapshots**. The four skips on 3.11–3.13 are the benchmark, nested-tracing CI-timeout case, type-check-only case and licensed deployment case. Python 3.14 adds two version-gated skips. Reports: [3.11](test-langgraph-services-cp311.xml), [3.13](test-langgraph-services-cp313.xml), [3.14](test-langgraph-services-cp314.xml), and [3.12](test-langgraph-services-cp312.xml).
- The PostgreSQL 15 suite passes **436 tests on all four interpreters**. The PostgreSQL 16 suite now also passes **436 tests on all four interpreters**, using the upstream pgvector image. Reports: [PostgreSQL 16 / 3.11](test-checkpoint-postgres-pg16-cp311.xml), [3.12](test-checkpoint-postgres-pg16-cp312.xml), [3.13](test-checkpoint-postgres-pg16-cp313.xml) and [3.14](test-checkpoint-postgres-pg16-cp314.xml). PostgreSQL 16 cases that import graph runtime dependencies were run with the candidate CPython environment on `PYTHONPATH`.
- Redis, SQLite, prebuilt, Python SDK and CLI suites have reports for all four supported interpreters. CPython 3.14 has upstream version-gated skips in prebuilt and Redis; the SQLite reports also reflect version-specific collection. The Python SDK normal lane has **711 passed** and its local API integration lane has **55 passed** per interpreter. CLI unit and template suites together have **784 passed** per interpreter.
- The two JavaScript example tests pass (**2 suites, 2 tests**) after temporarily using TypeScript 5.9.3 and `@langchain/langgraph-checkpoint` 1.2.3. The locked example script and dependency versions still need repair; details are in [JavaScript example evidence](js-examples.md).
