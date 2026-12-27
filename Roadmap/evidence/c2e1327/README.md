# State-schema validity exact pair

Candidate `c2e1327fff4406dc8d3720f86e537c5af8858021` is paired with native source `18d4f7229fcc3eaf7c73c08f8f01bcbede44ffe1`. Their trees are `03131f864aa2a3d5ea10d3f0489c71172a926868` and `08312dfa9c49a4ca0dc13024b6ca1940f71faf69`. `parity/pair.py inspect` and native build receipt verification pass for this exact pair.

The private native operation `state_schema_is_valid` classifies ordinary types and parameterized typing forms. `_warn_invalid_state_schema` uses that result while retaining LangGraph's upstream warning text, category and emission point. The native contract checks the invalid-schema `UserWarning`, a valid annotated schema, and constructor ordering: one warning occurs before `state_field_table` maps the schema. `StateGraph._add_schema` keeps its upstream signature.

This pair includes the cumulative Rust-backed state work: ordered schema field selection, Required/NotRequired unwrapping, standalone Annotated reducer selection and signature validation, dataclass default/default-factory lookup, Pydantic JSON schema generation, and invalid-schema classification.

## Results

- Native contract suite: **35 passed** on CPython 3.12.16. JUnit: [native contract](native-contract-cp312.xml).
- Unchanged upstream `tests/test_pydantic.py` and `tests/test_state.py`: **33 passed** with the paired wheel installed and `JUNCTURE_NATIVE_LIBRARY` unset. JUnit: [Pydantic and state](state-pydantic-cp312.xml).
- Full core suite without services, `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`: **3,524 passed, 43 skipped, 358 warnings**; all 58 snapshots passed. JUnit: [core no-service](core-no-service-cp312.xml).
- Full service-enabled core suite with Redis 7, PostgreSQL 16, local `langgraph-api==0.20.1`, and four workers: **6,024 passed, 4 skipped, 591 warnings**; all 58 snapshots passed. JUnit: [core service](core-service-cp312.xml).
- Full `langgraph-prebuilt` suite with PostgreSQL 16 and `LANGGRAPH_TEST_FAST=0`: **461 passed, 216 warnings**; all 16 snapshots passed. JUnit: [prebuilt](prebuilt-cp312.xml).
- Rust formatting, workspace tests, Clippy with warnings denied and workspace build pass; Cargo reports one Rust unit test. Ruff and Ruff format checks pass for the changed Python files.
- Candidate static comparison reports zero differences. The paired native projection audit reports **899 static differences**.

## Build evidence

- [Paired native build receipt](pair-build-cp312.json)
- [Wheel build receipt](wheel-cp312.json)
- [Native artifact](native-cp312.so)
- [Built wheel](wheels/langgraph-1.3.6-cp312-cp312-linux_x86_64.whl)

## Remaining gates

This pair establishes these suites on CPython 3.12.16 only. Other downstream packages, cross-interpreter and cross-platform jobs, complete conformance profiles, SDK reconnect examples, CLI deployment workflow, licensed deployment tests and the extended Rust-backed conformance fixture still need current-pair evidence. Most runtime owners still execute Python, and 899 native projection differences remain. Full test, API and repository-layout parity is incomplete.
