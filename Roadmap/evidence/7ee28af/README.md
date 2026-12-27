# Pydantic schema forwarding exact pair

Candidate `7ee28af9e2f61d61116ddaf505399e1309c440ce` is paired with native source `e9e2971fd82cfef9940b2991aeeeab20cb118a4a`. Their trees are `c80b5074ce97184fdbb9a2be57a21b72a7d0a0d8` and `ca4cb1eac8f48fc2084daedca13f0fa3b9322094`. `parity/pair.py inspect` verifies the paired commit metadata. The CPython 3.12.16 build and wheel receipts bind the tested artifacts to this exact pair.

The new private native operation `state_pydantic_json_schema` invokes the Pydantic model's `model_json_schema()` through PyO3. `StateGraph._get_json_schema` uses it when the paired native module is available and retains the Python fallback. The contract test checks the native call and an aliased field named `externalName`, preserving Pydantic's alias output. Earlier cumulative state-schema work remains in place: ordered field selection, Required/NotRequired unwrapping, standalone Annotated reducer selection/signature validation and dataclass default/default-factory lookup.

## Results

- Native contract suite: **33 passed** on CPython 3.12.16. It observes ordered fields, Required/NotRequired unwrapping, reducer selection and signature rejection, dataclass defaults and factories, and native Pydantic schema forwarding. JUnit: [native contract](native-contract-cp312.xml).
- Unchanged upstream `tests/test_pydantic.py` and `tests/test_state.py`: **33 passed** with the paired wheel installed and `JUNCTURE_NATIVE_LIBRARY` unset. JUnit: [Pydantic and state](state-pydantic-cp312.xml).
- Full core suite without services, `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`: **3,524 passed, 43 skipped, 358 warnings**; all 58 snapshots passed. JUnit: [core no-service](core-no-service-cp312.xml).
- Full service-enabled core suite with Redis 7, PostgreSQL 16, local `langgraph-api==0.20.1`, and four workers: **6,024 passed, 4 skipped, 591 warnings**; all 58 snapshots passed. JUnit: [core service](core-service-cp312.xml).
- Full `langgraph-prebuilt` suite with PostgreSQL 16 and `LANGGRAPH_TEST_FAST=0`: **461 passed, 216 warnings**; all 16 snapshots passed. JUnit: [prebuilt](prebuilt-cp312.xml).
- Rust formatting, workspace tests, Clippy with warnings denied and workspace build pass; Cargo reports one Rust unit test. Ruff and Ruff format checks pass for the changed Python file.
- Candidate static comparison reports zero differences. The paired native projection audit reports **899 static differences**.

## Build evidence

- [Paired native build receipt](pair-build-cp312.json)
- [Wheel build receipt](wheel-cp312.json)
- [Native artifact](native-cp312.so)
- [Built wheel](wheels/langgraph-1.3.6-cp312-cp312-linux_x86_64.whl)

## Remaining gates

This pair establishes these suites on CPython 3.12.16 only. Other downstream packages, cross-interpreter and cross-platform jobs, complete conformance profiles, SDK reconnect examples, CLI deployment workflow, licensed deployment tests and the extended Rust-backed conformance fixture still need current-pair evidence. Most runtime owners still execute Python, and 899 native projection differences remain. Full test, API and repository-layout parity is incomplete.
