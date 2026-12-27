# Roadmap 04.7 evidence

Pinned upstream: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact source pair

- Candidate pair: `76c09128ec4a7d77150016b0a931bf61dea1e6d1`
- Candidate source: `fe0fc25cdc242a87715a047f0d5ee05e54f3437d`
- Native source: `69a917ba4699c7faa99da14ca772b3a7f1b43819`
- Candidate tree: `93bfc550b889605ea4ba321e6302f8dbf50f82cc`
- Native tree: `1db03eae32a727e4cc7b38007de81237a0de6753`
- CPython: 3.12.16
- Artifact SHA-256: `5ff6757794c09a893de4d5dbaae00364757039a6bd4b9a33bcbb6266533310e7`

## Results

- The unchanged upstream `tests/test_redis_cache.py` module passes **16 tests** on pinned upstream and **16 tests** on the candidate with the native extension enabled. Reports: [upstream](test-redis-cache-upstream-cp312.xml), [candidate](test-redis-cache-cp312.xml).
- Both test runs used a disposable local `redis:7-alpine` container bound only to `127.0.0.1:6379`. No container or listener existed there before startup. The upstream fixture flushes DB 0, so runs were sequential. The named container was stopped and removed after both suites; port 6379 is closed now.
- The [Redis key contract](redis-cache-contract.py) passes on pinned upstream, candidate Python fallback, and candidate native. It checks eight cases for exact prefix/key formatting, empty and nested namespaces, colon-containing segments, parse behavior, and the original wrong-prefix error.
- On this exact candidate/native pair, `test_jsonplus.py` plus `test_encrypted.py` pass **143 tests**, `test_serde_allowlist.py` passes **12 tests**, and no-service cache selections from `test_delta_channel_node_cache.py` and `test_pregel.py` pass **17 tests**. Reports: [JSONPlus and encrypted serde](jsonplus-encrypted-cp312.xml), [allowlists](serde-allowlist-cp312.xml), [graph cache](cache-pregel-cp312.xml).
- Rust workspace tests pass (**11 tests**); Rust formatting, Clippy with warnings denied, and Ruff pass. Pair inspection and the CPython 3.12 build receipt verify the exact candidate/native pair.
- The Python `RedisCache` API and its supplied Redis client remain the upstream interface. Its private key builder/parser use the Rust projection when available and keep the exact Python fallback. The extension adds matching prefixed key construction and parsing, including upstream's empty joined-namespace behavior.

The Redis selection includes a one-second expiry check and same-key namespace isolation. The three intentionally unavailable-host selections take about three minutes because the environment's resolver delays failure; all pass.
