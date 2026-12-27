# Roadmap 04.2: structured MessagePack values

Pinned upstream: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact source pair

- Candidate: `08e6aea7a7b439bea535f1b6bc89095bd8cc0a82`
- Native source: `b99a9a7d9f6cf95f2c4cfc48ff1163404c52bfde`
- Candidate tree: `d7f83b74c0a98774621f86c65336bb3456f1b0b1`
- Native tree: `9fa9a760119d6d75e86b91c322717d23a1091090`
- CPython: 3.12.16
- Artifact SHA-256: `00999f7906444955ee590f504cb8a5030f8251c8a494650384f5ec8fa72c7e2a`

## Results

- The unchanged upstream `tests/test_jsonplus.py` module passes **126 tests**. JUnit: [test-jsonplus-full-cp312.xml](test-jsonplus-full-cp312.xml). This includes P0074 and P0055–P0058.
- The [structured serde contract](structured-serde-contract.py) compares pinned upstream, candidate Python fallback and candidate native behavior. UUID retains extension code 0 and `("uuid", "UUID", hex)`; timezone-aware datetime retains extension code 3 and `("datetime", "datetime", isoformat, "fromisoformat")`. Both payloads match byte-for-byte, and both values restore with the same Python type and value.
- The same contract compares unknown extension code 99, an unknown typed tag and a truncated extension payload against pinned upstream. Their returned values and exception details match.
- `cargo fmt --all` completed; `cargo test --workspace`: **7 passed**; Clippy with warnings denied passed; Ruff passed for the serializer and contract.
- Pair inspection and build receipt verification pass. The paired extension and receipt are [native-cp312.so](native-cp312.so) and [native-cp312.json](native-cp312.json).

The upstream test run emitted one AnyIO deprecation warning. The full LangGraph suite, API identity and repository identity are not complete. Other structured values continue to use the established Python fallback until their own native slices land.
