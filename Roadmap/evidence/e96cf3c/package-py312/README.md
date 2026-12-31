# Exact-pair CPython 3.12 package matrix

Pair evidence label: `e96cf3c`. The candidate source is `37be7abfe1ed95fe4865763add664405d3af9852` (tree `9eb2b5c9f8b04fcf306d5913fd0139d24f38527c`); the native source is `aa13598c8125ef61ac7a99b226bfad6635359f22` (tree `cc56da37a486fa801dd70b345b8b3dd5e8b31cdc`). The reference is pinned LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Results

All accepted rows use the unchanged pinned test files and offline network guards. “Exact” means the candidate/reference comparison has the same files, inventory IDs, nodes, terminal outcomes, provenance, and offline-network evidence.

| Package or lane | Expected IDs per side | Candidate | Reference | Comparison |
| --- | ---: | --- | --- | --- |
| LangGraph core unit | 6,028 | 6,024 pass, 4 upstream skips | 6,024 pass, 4 upstream skips | [exact](../offline-core-py312/comparison.json) |
| Prebuilt unit with local PostgreSQL 16 and Redis 7 | 461 | 461 pass | 461 pass | [exact](prebuilt/comparison.json) |
| Checkpoint unit with local Redis 7 | 303 | 303 pass | 303 pass | [exact](checkpoint/comparison.json) |
| Checkpoint-conformance pytest wrapper | 1 | 1 pass | 1 pass | [exact](conformance/comparison.json) |
| Checkpoint-SQLite unit | 197 | 197 pass | 197 pass | [exact](sqlite/comparison.json) |
| Checkpoint-PostgreSQL, PostgreSQL 15 | 436 | 436 pass | 436 pass | [exact](postgres/pg15/comparison.json) |
| Checkpoint-PostgreSQL, PostgreSQL 16 | 436 | 436 pass | 436 pass | [exact](postgres/pg16/comparison.json) |
| CLI unit plus offline template requests | 784 | 784 pass | 784 pass | [exact](cli/comparison.json) |
| SDK unit | 711 | 711 pass | 711 pass | [exact](sdk/comparison.json) |
| SDK integration on local in-memory Agent Server | 55 | 55 pass | 55 pass | [exact](sdk-integration/comparison.json) |

The final expected total is 8,976 distinct IDs per side. Running both PostgreSQL versions gives 9,412 physical executions, including four matching upstream skips in the core lane. Every listed lane has an exact candidate/reference comparison.

## Offline service evidence

PostgreSQL and Redis were started from images already present in the local Docker cache, with pull disabled and an internal-only Docker network. The SDK integration runner started each pinned side's local `langgraph dev` server in in-memory mode using the four unchanged SDK graph fixtures. Both API server and test process guards recorded zero blocked external requests. No hosted LangGraph account or license was used.

The candidate LangGraph wheel is `native/wheels/langgraph-1.3.6-cp312-cp312-linux_x86_64.whl`, SHA-256 `f78463000284f85adf3266fa086f6a63fb00ee8e449c4dac86d5e32db555d63d`. The installed extension digest is `2164fd24054b460a4253ac6a64ca0665753e9919bbbeb4ed94768ec93b9974c7`; it was verified in all nine candidate CPython 3.12 package/API environments in [wheel provenance](wheel-provenance.json).

The separate [CLI service simulator matrix](../cli-service-simulator/compare.json) passes all 16 W readiness rows on candidate and reference under CPython 3.11 and 3.14. The upstream smoke script is unchanged; the loopback simulator records Compose start/stop, successful `/ok` responses and clean teardown. The current candidate wheel was refreshed in the candidate CLI environments and package/import origins were recorded. This is local protocol coverage, not a hosted deployment claim.

One exploratory prebuilt run omitted the required services and therefore collected only 269 of 461 IDs. It is retained under [diagnostics](prebuilt/diagnostics/no-services-attempt/) and does not count as acceptance. The complete service-aware rerun passed all 461 IDs on candidate and reference.
