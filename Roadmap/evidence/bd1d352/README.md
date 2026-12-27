# Roadmap 04.2: UUID constructor extension

Pinned upstream: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact source pair

- Candidate: `bd1d352b2af662f7acea5e7ec035824fe496e154`
- Native source: `7b28a5347d54d22294b79f20ee3a7a43ee9b0725`
- Candidate tree: `3d5e46df4bb83963b999b11d3a8b795abbf392b5`
- Native tree: `b917826e419582c90270ded23f6b0fe85dd10f78`
- CPython: 3.12.16
- Artifact SHA-256: `3526943bbdb76650b0c134adfaeb3d799d9ba348410e198c489f87a23764435e`

## Results

- Native UUID encoding matches pinned upstream byte-for-byte, including extension code 0 and the `uuid`, `UUID`, and 32-character hex fields.
- The [UUID contract](uuid-serde-contract.py) compares pinned upstream, candidate Python fallback and candidate native behavior for UUID, unknown extension code 99, an unknown typed tag and truncated MessagePack. The returned values and exception details match.
- The unchanged upstream `tests/test_jsonplus.py` module passes **126 tests** on CPython 3.12.16. JUnit: [full JSONPlus module](test-jsonplus-full-cp312.xml). The narrow serializer selection also passes **3 tests**: [serde UUID selection](serde-uuid-cp312.xml).
- Rust format, workspace tests (**6 passed**) and Clippy with warnings denied pass. Ruff passes for the changed serializer and contract. Pair inspection and build receipt verification pass.
- The paired artifact and receipt are [native-cp312.so](native-cp312.so) and [native-cp312.json](native-cp312.json).

This is the UUID subcase of 04.2. The following pair adds timezone-aware datetime encoding and is the acceptance evidence for the completed step. Full test, API and repository parity remain open.
