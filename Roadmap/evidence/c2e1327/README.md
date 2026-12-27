# State-schema and downstream exact pair

Candidate `c2e1327fff4406dc8d3720f86e537c5af8858021` is paired with native source `18d4f7229fcc3eaf7c73c08f8f01bcbede44ffe1`. Their trees are `03131f864aa2a3d5ea10d3f0489c71172a926868` and `08312dfa9c49a4ca0dc13024b6ca1940f71faf69`. `parity/pair.py inspect` and native build receipt verification pass for this exact pair.

The private native operation `state_schema_is_valid` classifies ordinary types and parameterized typing forms. `_warn_invalid_state_schema` uses that result while retaining LangGraph's upstream warning text, category and emission point. The native contract checks the invalid-schema `UserWarning`, a valid annotated schema, and constructor ordering: one warning occurs before `state_field_table` maps the schema. `StateGraph._add_schema` keeps its upstream signature.

This pair includes the cumulative Rust-backed state work: ordered schema field selection, Required/NotRequired unwrapping, standalone Annotated reducer selection and signature validation, dataclass default/default-factory lookup, Pydantic JSON schema generation, and invalid-schema classification.

## Results

- Native contract suite: **35 passed** on CPython 3.12.16. JUnit: [native contract](native-contract-cp312.xml).
- Unchanged upstream `tests/test_pydantic.py` and `tests/test_state.py`: **33 passed** with the paired wheel installed and `JUNCTURE_NATIVE_LIBRARY` unset. JUnit: [Pydantic and state](state-pydantic-cp312.xml).
- Full core suite without services, `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`: **3,524 passed, 43 skipped, 358 warnings**; all 58 snapshots passed. JUnit: [core no-service](core-no-service-cp312.xml).
- Full service-enabled core suite with Redis 7, PostgreSQL 16, local `langgraph-api==0.20.1`, and four workers: **6,024 passed, 4 skipped, 591 warnings**; all 58 snapshots passed. JUnit: [core service](core-service-cp312.xml).
- Full `langgraph-prebuilt` suite with PostgreSQL 16 and `LANGGRAPH_TEST_FAST=0`: **461 passed, 216 warnings**; all 16 snapshots passed. JUnit: [prebuilt](prebuilt-cp312.xml).
- Full upstream `langgraph-checkpoint-sqlite` suite: **197 passed**, no skips or failures. JUnit: [checkpoint SQLite](checkpoint-sqlite-cp312.xml).
- Full upstream `langgraph-checkpoint` suite against disposable Redis 7: **303 passed**, no skips or failures. JUnit: [checkpoint Redis](checkpoint-cp312.xml).
- Full upstream `langgraph-checkpoint-postgres` suite against PostgreSQL 16 and 15: **436 passed on each version**, no skips or failures. These full runs used one worker because the delta fixtures share database state. JUnit: [PostgreSQL 16](checkpoint-postgres16-cp312.xml) and [PostgreSQL 15](checkpoint-postgres15-cp312.xml). The 19 delta-focused cases also pass serially: [delta cases](checkpoint-postgres-delta-cp312.xml).
- The checkpoint conformance product `--all` matrix matches the pinned oracle on CPython 3.12.16: **343 callbacks per side** across memory (120), SQLite (69), PostgreSQL 15 (77) and PostgreSQL 16 (77). Each backend comparison records exact callback inventory, detection, events and source identities: [memory](product-all-memory-compare.json), [SQLite](product-all-sqlite-compare.json), [PostgreSQL 15](product-all-postgres15-compare.json) and [PostgreSQL 16](product-all-postgres16-compare.json). These product profiles use Python saver adapters and do not establish native Rust execution.
- The upstream checkpoint-conformance pytest wrapper passes: **1 passed**. JUnit: [conformance wrapper](checkpoint-conformance-cp312.xml). This wrapper is separate from the product callback matrix and the open extended Rust-backed fixture.
- Upstream `langgraph-sdk` normal lane: **711 passed**, no skips or failures; the package's 55 integration cases are deselected from this lane. `LANGGRAPH_RUNTIME_EDITION=inmem` was set for SDK cache collection. JUnit: [SDK normal lane](sdk-normal-cp312.xml).
- Upstream `langgraph-sdk` API integration lane: **55 passed**, 7 warnings, with no skips or failures. It used the local `langgraph-api==0.20.1`, in-memory runtime and the four local graph fixtures; graph dependencies were `langchain==1.7.1` and `deepagents==0.7.56`. The full suite ran serially because two streaming assertions failed under four workers; both pass in a focused serial check. JUnit: [SDK integration](sdk-integration-cp312.xml) and [focused streaming check](sdk-integration-retry-cp312.xml).
- Upstream `langgraph-cli` unit suite: **779 passed**. A temporary `docker-compose --version --short` shim reported 2.27.0 for the capability check; no Compose deployment was run. JUnit: [CLI unit suite](cli-unit-cp312.xml).
- CLI template URL integration cases: **5 passed**. JUnit: [CLI template URLs](cli-templates-cp312.xml).
- Rust formatting, workspace tests, Clippy with warnings denied and workspace build pass; Cargo reports one Rust unit test. Ruff and Ruff format checks pass for the changed Python files.
- Candidate static comparison reports zero differences. The paired native projection audit reports **899 static differences**.

## Build evidence

- [Paired native build receipt](pair-build-cp312.json)
- [Wheel build receipt](wheel-cp312.json)
- [Native artifact](native-cp312.so)
- [Built wheel](wheels/langgraph-1.3.6-cp312-cp312-linux_x86_64.whl)

## Remaining gates

This pair establishes these suites on CPython 3.12.16 only. Other-interpreter conformance matrices, the extended Rust-backed conformance fixture, CLI Compose deployment workflow, licensed deployment tests and cross-platform jobs still need current-pair evidence. Most runtime owners still execute Python, and 899 native projection differences remain. Full test, API and repository-layout parity is incomplete.
