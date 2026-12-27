# State schema field-table pair

This evidence is for candidate `955d2b823184e6871950c34be37e1f9886388a52` and native source `1885b881bf89c3cb88db7b21a9b4c1fca90b4c95`. Their trees are `8256316b169f1bb53d48291f150981532a40c7d1` and `b4874d0d803cec1249bc9daafa5a62335b47940a`. The paired build and wheel receipts bind the Python 3.12.16 artifacts to these exact commits.

The new Rust `FieldTable<T>` keeps ordered values and a growable changed-index table. The private PyO3 operation `state_field_table` returns the ordered schema fields and selected changed fields. `StateGraph._add_schema` uses that result while preserving its existing Python API. The regression inserts 1,200 fields and checks indices 0, 63, 64 and 1199, marking only index 64. No fixed-width shift or new public derive is used.

## Results

- Native contract suite: **29 passed** on CPython 3.12.16. The suite observes the native field-table call along with the existing paired native calls.
- Unchanged upstream `libs/langgraph/tests/test_state.py`: **18 passed** with the wheel installed and `JUNCTURE_NATIVE_LIBRARY` unset.
- Full no-service `libs/langgraph/tests`: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing and zero failures or errors on CPython 3.12.16.
- Full service-enabled `libs/langgraph/tests`: **6,024 passed, 4 skipped, 591 warnings**, all 58 snapshots passing and zero failures or errors on CPython 3.12.16. The run used four workers, PostgreSQL 16, Redis 7 and local `langgraph-api==0.20.1`, with the paired wheel installed and the native override unset.
- The two direct `RemoteGraph` server-backed checks pass: **2 passed**. They also ran as part of the full service-enabled core suite.
- Full `langgraph-prebuilt` suite: **461 passed**, 216 warnings, all 16 snapshots passing and zero failures or errors on CPython 3.12.16 with PostgreSQL 16.
- `cargo fmt --check`, `cargo build --workspace --locked --offline`, `cargo test --workspace --all-targets --locked --offline`, Clippy with warnings denied, Ruff and Ruff format checks pass. The workspace currently contains **one Rust unit test**.
- Candidate source identity reports zero static differences. The paired native projection audit still reports 900 static differences.

## Reports and receipts

- [Paired native build receipt](pair-build-cp312.json)
- [Wheel build receipt](wheel-cp312.json)
- [Native contract JUnit](native-contract-cp312.xml)
- [Focused state JUnit](state-cp312.xml)
- [No-service core JUnit](core-smoke-cp312.xml)
- [Service-enabled core JUnit](core-service-cp312.xml)
- [Direct remote graph check JUnit](remote-service-check-cp312.xml)
- [Prebuilt JUnit](prebuilt-cp312.xml)
- [Initial prebuilt collection diagnostic](prebuilt-cp312-missing-async-plugin.xml)
- [Built wheel](wheels/langgraph-1.3.6-cp312-cp312-linux_x86_64.whl)

## Remaining gates

This is not full LangGraph test-suite, API or repository-layout parity. Current-pair evidence here covers CPython 3.12.16, the core and prebuilt suites, and one focused schema slice. The other downstream packages, cross-interpreter and platform jobs, full conformance profiles, SDK reconnect examples, CLI deployment workflow and licensed deployment stack remain to be rerun or implemented. The native source projection still has 900 static differences; most runtime owners remain Python implementations. The local development API used for RemoteGraph checks is not the licensed production-shaped deployment stack.
