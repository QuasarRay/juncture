# State annotation unwrap pair

This evidence is for candidate `b80fb0ca7fce32c5ec9f144450f1b84681eac964` and native source `d06808b2b72505d029a9e91fd4b83a462e022280`. Their trees are `bb2aaefd511949a57e939bb8ea2d2e3a0bbe0acc` and `0773fa3f1e73efdcc629a12a52b7b35bcc060c02`. `parity/pair.py inspect` verifies the two-parent link and `Native-Source` trailer. The build receipts bind the CPython 3.12.16 extension and wheel to this exact pair.

The pair retains native field ordering through `state_field_table` and adds `state_unwrap_required_annotation` for direct `Required[T]` and `NotRequired[T]` wrappers. `StateGraph._add_schema` keeps its upstream declaration; `_get_channels` loads the extension before channel extraction, and `_get_channel` delegates only the direct wrapper case. The `Required[Annotated[T, reducer]]` case then continues through the existing reducer selection. No public API declarations changed.

## Results

- Native contract suite: **30 passed** on CPython 3.12.16. It observes both state schema operations and all existing native contracts.
- Unchanged upstream `libs/langgraph/tests/test_state.py`: **18 passed** with the installed wheel and `JUNCTURE_NATIVE_LIBRARY` unset. This includes both `total=True` and `total=False` Required/NotRequired cases.
- Full no-service `libs/langgraph/tests`: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing and zero failures or errors.
- Full service-enabled `libs/langgraph/tests`: **6,024 passed, 4 skipped, 591 warnings**, all 58 snapshots passing and zero failures or errors. The run used four workers, PostgreSQL 16, Redis 7 and local `langgraph-api==0.20.1`, with the paired wheel installed and native override unset.
- Full `langgraph-prebuilt` suite with `LANGGRAPH_TEST_FAST=0`: **461 passed**, 216 warnings, all 16 snapshots passing and zero failures or errors with PostgreSQL 16. The default fast-mode run had 269 passing items; it is retained as a separate report.
- Rust formatting, workspace build, Clippy with warnings denied and the workspace test target pass. Cargo reports one Rust unit test. Ruff and Ruff format checks pass for `state.py`.
- Candidate source identity reports zero static differences. The native projection audit still reports 900 static differences.

## Reports and receipts

- [Paired native build receipt](pair-build-cp312.json)
- [Wheel build receipt](wheel-cp312.json)
- [Native contract JUnit](native-contract-cp312.xml)
- [Focused state JUnit](state-cp312.xml)
- [No-service core JUnit](core-smoke-cp312.xml)
- [Service-enabled core JUnit](core-service-cp312.xml)
- [Full prebuilt JUnit](prebuilt-cp312.xml)
- [Prebuilt fast-mode report](prebuilt-fast-cp312.xml)
- [Built wheel](wheels/langgraph-1.3.6-cp312-cp312-linux_x86_64.whl)

## Remaining gates

This is not full LangGraph test-suite, API or repository-layout parity. Current-pair suite evidence here covers the core and prebuilt packages on CPython 3.12.16. Other downstream packages, cross-interpreter and platform jobs, full conformance profiles, SDK reconnect examples, CLI deployment workflow and licensed deployment stack remain open. Most runtime owners still execute Python. The native source projection still has 900 static differences, so the Rust API and repository layout are incomplete.
