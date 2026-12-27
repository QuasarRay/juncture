# Roadmap 04.4 progress: graph schema union traversal

Pinned upstream: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact source pair

- Candidate: `cf79269a46439f5b0ed17ed822fc01f1a7e24c48`
- Native source: `c70857036cc132ba19b66259b69d012597077571`
- Candidate tree: `67a03369445dcf60228f0757a2dbfc042a246cd4`
- Native tree: `66ae3fd75f0763e155f04d6049e4750806066a6e`
- CPython: 3.12.16
- Artifact SHA-256: `1df7fd713ff77b372091c999dc4f7d1afe46728dd7029e87f29450404c938998`

## Results

- Rust exposes a small union argument projection used by schema allowlist collection for both PEP 604 unions and `typing.Union`.
- The [graph allowlist contract](graph-allowlist-contract.py) compares pinned upstream, candidate Python fallback and candidate native behavior. Both union forms collect exactly the two model types in their graph; a separate graph's type does not leak into either allowlist.
- Unchanged upstream `tests/test_serde_allowlist.py`: **12 passed**. JUnit: [serde-allowlist-cp312.xml](serde-allowlist-cp312.xml).
- Rust format, workspace tests (**8 passed**) and Clippy with warnings denied pass. Ruff passes for the changed owner and contract. Pair inspection and build receipt verification pass.
- The paired artifact and receipt are [native-cp312.so](native-cp312.so) and [native-cp312.json](native-cp312.json).

## Open gate

Roadmap 04.4 remains open until the strict CPython 3.13 Pregel lane can be repeated after Roadmap 09 is ready. Track 09.1–09.10 are still unchecked. This evidence closes only the union and graph-scope subcase.
