# Runnable signature selection exact pair

Candidate `da5b1d821039edb4e03b20574098b8e224c53658` is paired with native source `ad11a917542e6225720c07f177f4425f8fff61b4`. Their trees are `4e2b0a041d88b5269481dab47528eb03a5ffaf6f` and `dd96fb913c0752460827f556c4d701f8d058f6da`. Pair inspection and build receipt verification pass. The native artifact SHA-256 is `10700dc4657c92a3bb7a7b6c77d260cdd9718f14621d330e698f0cd767e18048`.

The private Rust selector matches runnable parameters against the accepted injection names, annotations and parameter kinds. It preserves insertion order and returns config warning annotations so Python keeps the upstream warning message, category and stack level. The callable keeps the upstream public signature. The contract checks state input, config, writer, store, previous state and runtime injection; callable objects, async functions, sync generators, invalid config annotations, positional-only parameters and variadic keywords are covered.

## Results

- Native contract suite on CPython 3.12.16: **40 passed, 1 warning**. JUnit: [native contract](native-contract-cp312.xml).
- Unchanged upstream `tests/test_runnable.py` and `tests/test_utils.py`: **59 passed, 2 warnings**. JUnit: [runnable and utilities](runnable-utils-cp312.xml).
- Full core suite without services, `NO_DOCKER=true`, `LANGGRAPH_TEST_FAST=0`, four workers: **3,524 passed, 43 skipped, 358 warnings**; all 58 snapshots passed. JUnit: [core no-service](core-no-service-cp312.xml).
- `cargo fmt --all -- --check` passes. `cargo test --workspace --all-targets` passes **3 tests**. `cargo clippy --workspace --all-targets -- -D warnings` passes.
- Ruff check passes and Ruff format reports the changed Python files already formatted.
- The paired native artifact and receipt are [native binary](native-cp312.so) and [build receipt](pair-build-cp312.json).

## Test environment

Acceptance used CPython 3.12.16 and the frozen LangGraph 1.3.6 test lock, installed with `uv sync --frozen --no-dev --group test`. The locked versions include `langchain-core==1.9.2` and `langsmith==0.16.12`. The full core command was `python -m pytest -n 4 tests -q`; it used `NO_DOCKER=true`, `LANGGRAPH_TEST_FAST=0`, `LANGGRAPH_RUNTIME_EDITION=inmem`, the candidate source path and this exact pair's native artifact.

## Remaining gates

This pair has current evidence for the native contract, runnable/utility files and core no-service lane on CPython 3.12.16. Other interpreter versions, service-backed core cases, prebuilt, checkpoint, SDK, CLI, conformance, cross-platform and API identity gates still need current-pair evidence. The overall LangGraph test, API and repository-layout parity goal remains open.
