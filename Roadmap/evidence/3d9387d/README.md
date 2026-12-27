# Dataclass field defaults exact pair

Candidate `3d9387d29dde6004f1806e416c5e0bcb95e8395a` is paired with native source `c2976d4b5c3fd1e69fee684cb747693ff016cb72`. Their trees are `017bb3743ee20c5640c32ad65b41374ee1c0887c` and `270fba953641dbdb2469c22adf81f1218d640e26`. `parity/pair.py inspect` verifies the two-parent link and `Native-Source` trailer. The CPython 3.12.16 paired build and wheel receipts bind the tested artifacts to this exact pair.

The private native operation `state_dataclass_field_default` looks up a field in `dataclasses.fields`, returns its concrete default or invokes its default factory. `get_field_default` uses this operation when the paired native module is loaded and retains the existing fallback otherwise. The contract test observes each native lookup and checks that repeated factories return independent values. The previous native reducer selection and Required/NotRequired paths remain in this cumulative pair.

## Results

- Native contract suite: **32 passed** on CPython 3.12.16. It verifies native field ordering, Required/NotRequired unwrapping, reducer selection and signature rejection, plus dataclass constant defaults and default factories. JUnit: [native contract](native-contract-cp312.xml).
- Unchanged upstream `libs/langgraph/tests/test_state.py`: **18 passed** with the paired wheel installed and `JUNCTURE_NATIVE_LIBRARY` unset. JUnit: [state tests](state-cp312.xml).
- Full core no-service suite with `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing. JUnit: [core no-service](core-no-service-cp312.xml).
- Full service-enabled core suite with PostgreSQL 16, Redis 7 and local `langgraph-api==0.20.1`: **6,024 passed, 4 skipped, 591 warnings**, all 58 snapshots passing. JUnit: [core service](core-service-cp312.xml).
- Full `langgraph-prebuilt` suite with PostgreSQL 16 and `LANGGRAPH_TEST_FAST=0`: **461 passed, 216 warnings**, all 16 snapshots passing. JUnit: [prebuilt](prebuilt-cp312.xml).
- Rust formatting, workspace build, Clippy with warnings denied and the workspace test target pass; Cargo reports one Rust unit test. Ruff and Ruff format checks pass for the changed Python file.
- Candidate source identity reports zero static differences. The native projection audit reports 899 static differences.

## Build evidence

- [Paired native build receipt](pair-build-cp312.json)
- [Wheel build receipt](wheel-cp312.json)
- [Native artifact](native-cp312.so)
- [Built wheel](wheels/langgraph-1.3.6-cp312-cp312-linux_x86_64.whl)

## Remaining gates

This pair does not establish full LangGraph test-suite, API or repository-layout parity. It verifies the core and prebuilt packages on CPython 3.12.16. Other downstream packages, cross-interpreter and cross-platform jobs, full conformance profiles, SDK reconnect examples, CLI deployment workflow and licensed deployment stack remain open. Most runtime owners still execute Python. Pydantic aliases, invalid-schema warning parity and the rest of the state-schema work remain open. The native source projection has 899 static differences, so the Rust API and repository layout are incomplete.
