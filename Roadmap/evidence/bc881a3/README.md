# Visible-channel projection exact pair

Candidate `bc881a37a9cce8cf4351e3951b472e5d51411494` is paired with native source `c3025f56b4890df3288cd633d3dd1b6bfa2fd1a4`. Their trees are `638b13e1120ec576cb6186ef926a7143e15cb6e2` and `4eb2cdfd32882b333ae9f1ac48257e71837bbe04`. `parity/pair.py inspect` and `verify` pass. The native artifact SHA-256 is `d48c751fdef9328ed0c7a5e518eb351280178081f79d79933f0ebe7643e4b84a`.

The new private Rust operation `state_visible_channel_names` preserves visible channel order, filters managed fields and returns the root scalar when the sole visible channel is the root. `StateGraph.compile` routes output and stream channel selection through this operation. The graph contract uses distinct internal, input, node-input, context and output schemas. A private field reaches the second node because that node declares it, context is read from the injected runtime, and the final public output contains only the output-schema field.

## Results

- Native contract suite on CPython 3.12.16: **37 passed, 1 warning**. JUnit: [native contract](native-contract-cp312.xml).
- Focused unchanged upstream graph and stream cases: **11 passed, 3 warnings**. These cover sync and async weather subgraphs, prebuilt tool chat, tagged message streaming and task exception propagation. JUnit: [schema and stream focus](schema-focus-cp312.xml).
- Full core suite without services, `NO_DOCKER=true`, `LANGGRAPH_TEST_FAST=0`, four workers: **3,524 passed, 43 skipped, 358 warnings**; all 58 snapshots passed. JUnit: [core no-service](core-no-service-cp312.xml).
- `cargo fmt --all -- --check` passes. `cargo test --workspace --all-targets` passes **3 tests**. `cargo clippy --workspace --all-targets -- -D warnings` passes.
- Ruff check passes and Ruff format reports both changed Python files already formatted.
- The paired native artifact and receipt are [native binary](native-cp312.so) and [build receipt](pair-build-cp312.json).

## Test environment

Acceptance used CPython 3.12.16 and the frozen LangGraph 1.3.6 test lock, installed with `uv sync --frozen --no-dev --group test`. The locked versions include `langchain-core==1.9.2` and `langsmith==0.16.12`. The full core command was `python -m pytest -n 4 tests -q`; it used `NO_DOCKER=true`, `LANGGRAPH_TEST_FAST=0`, `LANGGRAPH_RUNTIME_EDITION=inmem`, the candidate source path and this exact pair's native artifact.

A pre-existing shared environment had drifted to `langchain-core==1.9.7` and `langsmith==0.18.3`. Eleven callback-related cases failed there on both the reference and candidate. The same 11 passed on both sides under the frozen lock; the drifted-environment results are not acceptance evidence.

## Remaining gates

This pair has current evidence for the native contract and core no-service lane on CPython 3.12.16. Other interpreter versions, service-backed core cases, prebuilt, checkpoint, SDK, CLI, conformance, cross-platform and API identity gates still need current-pair evidence. The overall LangGraph test, API and repository-layout parity goal remains open.
