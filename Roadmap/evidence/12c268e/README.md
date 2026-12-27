# Managed value parity

Candidate `12c268ef44c6c768f0bb1d996278a8e1bb0b7a6b` is paired with native source `e6bb8e00b2c05f15944df3de16e6e709c9dcd719`. Their candidate and native trees are `2d80f57081a6c12a79fcb7f031a53701f970b074` and `614d324b85b9faa9013cc734f5587c8bcd7d857d`. Pair inspection and the CPython 3.12.16 build receipt pass. The native binary SHA-256 is `9f1dc749f3ab57df4abc8eecbf342cfc5c9f4da545687b5e1ecbf5b712d33ee4`.

Roadmap 03.7 and 03.8 are complete on this pair. `state_select_managed_value` handles `Annotated`, `Required` and `NotRequired` forms, and `StateGraph` routes managed-field selection through it. The upstream managed-value test confirms all three field declarations are recognized. A separate runtime contract confirms `RemainingSteps` and `IsLastStep` report `(2, false)` at the penultimate step and `(1, true)` at the final allowed step. With distinct input and output schemas, public JSON schemas expose only the ordinary field; checkpoint channel values exclude both managed fields.

Roadmap 03.9 is verified on the same pair. M01’s `ty` 1.5.0 diagnostics are byte-identical between the pinned original and candidate for both the call-signature tests and stream-v3 narrowing helpers. Existing checker diagnostics are recorded in [the comparison report](M01-ty-diagnostics.txt). The built [typed package wheel](langgraph-1.3.6-py3-none-any.whl) includes all 80 package Python source files plus `py.typed`, and an installed-wheel probe imports `StateGraph`, `GraphRunStream` and `StreamPart`. Four matching deprecation tests verify warning category, message and caller filename.

## Verification

- Unchanged upstream `tests/test_managed_values.py`: **1 passed**. Report: [managed values](test-managed-values.xml).
- Unchanged upstream `tests/test_state.py`: **18 passed**. Report: [state schemas](test-state.xml).
- The complete no-service upstream `tests/test_pregel.py` module passes **485 tests**, with **40 snapshots passed** and 28 warnings. Report: [Pregel module](test-pregel.xml).
- The reproducible [managed runtime contract](managed-runtime-contract.py) passes manager selection, step values, input/output schema projection and checkpoint exclusion.
- The unchanged upstream conditional-entry test and `test_xray_bool` pass **2 tests, 5 Syrupy snapshots**. They verify schema property order, node IDs, conditional edges and labels, plus three levels of xray-expanded subgraphs. Report: [graph drawing](draw-graph-cp312.xml).
- M01 type diagnostics match the pinned original byte for byte. The installed wheel contains **80 Python files and `py.typed`**. Four stream-v3 deprecation tests pass and verify their warning location. Details: [typed package report](typed-package-check.txt), [diagnostics](M01-ty-diagnostics.txt), and [test report](type-and-deprecation-cp312.xml).
- `cargo fmt --all -- --check`, workspace tests (**3 passed**), and Clippy with warnings denied pass. Ruff check and format pass for the changed Python wrapper.
- The extension was built from the paired native revision. [Build receipt](pair-build-cp312.json), [native binary](native-cp312.so), and `parity/pair.py verify` all match the exact pair.

This verifies the managed-value slice on CPython 3.12.16. It does not complete the full LangGraph test suite, API parity or repository layout parity; remaining work is listed in [the Roadmap](../../STEPS.md) and [the execution record](../../EXECUTION.md).
