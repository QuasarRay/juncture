# State reducer selection exact pair

Candidate `a2892af23229a7ecbc69b5dca186193936e9de26` is paired with native source `ab931af892c9c945e9adc8ff1965713af927663d`. Their trees are `dfc6be38c5945ba324358fd41bb34acf2204083c` and `ca62900470b512409f19d54bd5c969dcc1daf6fb`. `parity/pair.py inspect` verifies the two-parent link and `Native-Source` trailer. The CPython 3.12.16 paired build and wheel receipts bind the tested artifacts to this exact pair.

The private native operation `state_select_binop_reducer` reads the last `Annotated` metadata item, returns no reducer for non-callable metadata, and checks callable signatures with the same `inspect.signature` positional parameter rule and `ValueError` message as upstream. Python creates the `BinaryOperatorAggregate` with the selected reducer. The native probe only runs for annotations with metadata, so ordinary schema fields do not cause unnecessary native calls. Existing direct Required/NotRequired unwrapping remains native.

## Results

- Native contract suite: **31 passed** on CPython 3.12.16. It verifies the native calls for field ordering, Required/NotRequired unwrapping, reducer selection and invalid reducer signatures. JUnit: [native contract](native-contract-cp312.xml).
- Unchanged upstream `libs/langgraph/tests/test_state.py`: **18 passed** with the paired wheel installed and `JUNCTURE_NATIVE_LIBRARY` unset. JUnit: [state tests](state-cp312.xml).
- Full core no-service suite with `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing. JUnit: [core no-service](core-no-service-cp312.xml).
- Full service-enabled core suite with PostgreSQL 16, Redis 7 and local `langgraph-api==0.20.1`: **6,024 passed, 4 skipped, 591 warnings**, all 58 snapshots passing. JUnit: [core service](core-service-cp312.xml).
- Full `langgraph-prebuilt` suite with PostgreSQL 16 and `LANGGRAPH_TEST_FAST=0`: **461 passed, 216 warnings**, all 16 snapshots passing. JUnit: [prebuilt](prebuilt-cp312.xml).
- Rust formatting, workspace build, Clippy with warnings denied and the workspace test target pass; Cargo reports one Rust unit test. Ruff and Ruff format checks pass for the changed Python file.
- Candidate source identity reports zero static differences. The native projection audit still reports 900 static differences.

## Build evidence

- [Paired native build receipt](pair-build-cp312.json)
- [Wheel build receipt](wheel-cp312.json)
- [Native artifact](native-cp312.so)
- [Built wheel](wheels/langgraph-1.3.6-cp312-cp312-linux_x86_64.whl)

## Remaining gates

This pair does not establish full LangGraph test-suite, API or repository-layout parity. It verifies the core and prebuilt packages on CPython 3.12.16. Other downstream packages, cross-interpreter and cross-platform jobs, full conformance profiles, SDK reconnect examples, CLI deployment workflow and licensed deployment stack remain open. Most runtime owners still execute Python. The native source projection still has 900 static differences, so the Rust API and repository layout are incomplete.
