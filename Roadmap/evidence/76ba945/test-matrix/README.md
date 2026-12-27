# Checkpoint package suite matrix · exact pair 76ba945

Candidate source `3159ed41a4495ed47724b0f92386c9fbe18c57f3` and native source `f06c0c94afb644cf5da4b6874551b206a643ba3d`, paired as `76ba94590d56512edd65440aae468078aa216118`. The pinned LangGraph oracle is `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Tests ran from the candidate worktree with the native artifact built for the matching CPython interpreter. PostgreSQL used pgvector images reporting 15.20 and 16.16.

## Full package runs

| Suite | CPython 3.11.18 | 3.12.16 | 3.13.18 | 3.14.10 |
| --- | ---: | ---: | ---: | ---: |
| `libs/checkpoint/tests` | 303 passed | 303 passed | 303 passed | 298 passed, 5 expected skips |
| `libs/checkpoint-sqlite/tests` | 197 passed | 197 passed | 197 passed | 197 passed |
| `libs/checkpoint-postgres/tests` on PostgreSQL 15.20 | 433 passed, 3 optional-core skips | 433 passed, 3 optional-core skips | 433 passed, 3 optional-core skips | 433 passed, 3 optional-core skips |
| `libs/checkpoint-postgres/tests` on PostgreSQL 16.16 with core installed | 436 passed | 436 passed | 436 passed | 436 passed |

All runs have zero failures and errors. PostgreSQL 15's three skips are the `[base]`, `[pool]` and `[pipe]` parameters of `test_delta_channel_chain_reconstruction`, which require the optional `langgraph.channels.delta` module. Those exact three cases pass on every interpreter in the augmented core environment: [PostgreSQL 15 delta runs](checkpoint-postgres15-delta-py311.xml), [3.12](checkpoint-postgres15-delta-py312.xml), [3.13](checkpoint-postgres15-delta-py313.xml) and [3.14](checkpoint-postgres15-delta-py314.xml). PostgreSQL 16 full runs installed core and passed those cases as part of the 436 tests; separate targeted reports are also recorded for [3.11](checkpoint-postgres16-delta-py311.xml), [3.12](checkpoint-postgres16-delta-py312.xml), [3.13](checkpoint-postgres16-delta-py313.xml) and [3.14](checkpoint-postgres16-delta-py314.xml).

The checkpoint 3.14 skips are four pandas serialization cases marked unsupported on Python 3.14 and the Pydantic v1 allowlist case, whose dependency is unavailable on Python 3.14+. The unchanged upstream markers and reasons are preserved in [the JUnit report](checkpoint-py314.xml).

JUnit reports for each full suite and interpreter:

| Suite | 3.11 | 3.12 | 3.13 | 3.14 |
| --- | --- | --- | --- | --- |
| Checkpoint | [report](checkpoint-py311.xml) | [report](checkpoint-py312.xml) | [report](checkpoint-py313.xml) | [report](checkpoint-py314.xml) |
| SQLite | [report](checkpoint-sqlite-py311-full.xml) | [report](checkpoint-sqlite-py312-full.xml) | [report](checkpoint-sqlite-py313-full.xml) | [report](checkpoint-sqlite-py314-full.xml) |
| PostgreSQL 15.20 | [report](checkpoint-postgres15-py311.xml) | [report](checkpoint-postgres15-py312.xml) | [report](checkpoint-postgres15-py313.xml) | [report](checkpoint-postgres15-py314.xml) |
| PostgreSQL 16.16 | [report](checkpoint-postgres16-py311.xml) | [report](checkpoint-postgres16-py312.xml) | [report](checkpoint-postgres16-py313.xml) | [report](checkpoint-postgres16-py314.xml) |

SQLite's full reports include optional core-dependent cases and have no skips.

## Full core suite

The unfiltered `libs/langgraph/tests` run used `NO_DOCKER=false`, `LANGGRAPH_TEST_FAST=0`, Redis 7, PostgreSQL 16.16 and the candidate in-memory API fixture on port 2024. The Python 3.12 API server ran in an isolated environment so interpreter-specific test environments could not replace it.

| CPython | Passed | Expected upstream skips | Snapshots |
| --- | ---: | ---: | ---: |
| 3.11.18 | 6,024 | 4 | 58/58 |
| 3.12.16 | 6,024 | 4 | 58/58 |
| 3.13.18 | 6,024 | 4 | 58/58 |
| 3.14.10 | 6,022 | 6 | 58/58 |

Every run has zero failures. The four baseline skips are the manual DeltaChannel benchmark, licensed LangSmith Deployment integration, CI-timeout tracing case and type-check-only case. On Python 3.14, two additional `test_remote_graph` parameters are skipped because the pinned API dependency does not test its server on Python 3.14. Reports: [3.11](langgraph-py311.xml), [3.12](langgraph-py312.xml), [3.13](langgraph-py313.xml), [3.14](langgraph-py314.xml).

## Full prebuilt suite

The complete `libs/prebuilt/tests` run used the same PostgreSQL service, native artifact per interpreter and `LANGGRAPH_TEST_FAST=0`.

| CPython | Passed | Expected upstream skips | Snapshots |
| --- | ---: | ---: | ---: |
| 3.11.18 | 461 | 0 | 16/16 |
| 3.12.16 | 461 | 0 | 16/16 |
| 3.13.18 | 461 | 0 | 16/16 |
| 3.14.10 | 456 | 3 | 16/16 |

All runs have zero failures. Python 3.14 skips the Pydantic v1-dependent cases. Reports: [3.11](prebuilt-py311.xml), [3.12](prebuilt-py312.xml), [3.13](prebuilt-py313.xml), [3.14](prebuilt-py314.xml).

## SQLite TTL timing case

The full SQLite suite passed on all four interpreters with the upstream `flaky(retries=3)` marker active. On the first attempt, `test_async_asearch_refresh_ttl` retried on CPython 3.11 and 3.13, and `test_ttl_refresh` retried on CPython 3.14. The same 3.11 async TTL case was then run once with retries disabled against both the candidate and the pinned oracle. Both failed on the same timing-dependent expiration assertion. The reports are [candidate](sqlite-ttl-py311-no-retry.xml) and [oracle](oracle-sqlite-ttl-py311-no-retry.xml). This identifies an upstream flaky timing case; it is not counted as a Juncture-only failure or hidden by changing the test.

## Reproduction shape

Run each package's unchanged `tests` directory with its locked test group, selecting one of the four Python versions and setting `JUNCTURE_NATIVE_LIBRARY` to the matching `native-cp311.so`, `native-cp312.so`, `native-cp313.so` or `native-cp314.so` from the enclosing pair evidence. For the SQLite and PostgreSQL runs, add the candidate core with `--with-editable`; the PostgreSQL 15 base run is also retained without that optional dependency to show the package's declared standalone environment and its three skips. Set `POSTGRES_VERSION=15` or `16` for PostgreSQL, whose test URL uses localhost port 5441.

The checkpoint table above covers the checkpoint, SQLite and PostgreSQL package suites. The exact-pair core, prebuilt, CLI and Python SDK results follow; separate Rust-backed conformance and identity gates remain open.

## Strict MessagePack Pregel lane

On CPython 3.13.18, both unfiltered Pregel modules pass with `LANGGRAPH_STRICT_MSGPACK=true`, `NO_DOCKER=false` and the matching CPython 3.13 native artifact: **1,755 passed**, zero skips, failures or errors, 211 warnings, and **44 snapshots passed**. This is the 1,018 sync-file plus 737 async-file selection specified in the runbook. See the [JUnit report](strict-msgpack-py313.xml) and [full log](strict-msgpack-py313.log).

## CLI suite

The full CLI unit suite passes **779 tests per interpreter** on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10. The full template URL integration selection passes **5 tests per interpreter**. Each run has zero failures or errors. The CLI unit tests use a temporary `docker-compose --version --short` shim that reports 2.27.0; this satisfies a version check only and does not exercise Compose deployment. The first Python 3.14 unit attempt ran out of space in the default temporary filesystem; its preserved report is `cli-unit-py314-tmpfs-full.xml`. The rerun with a disk-backed temporary directory is clean.

| Suite | 3.11 | 3.12 | 3.13 | 3.14 |
| --- | ---: | ---: | ---: | ---: |
| CLI unit tests | 779 | 779 | 779 | 779 |
| Template URL integration | 5 | 5 | 5 | 5 |

Reports: [unit 3.11](cli-unit-py311.xml), [unit 3.12](cli-unit-py312.xml), [unit 3.13](cli-unit-py313.xml), [unit 3.14](cli-unit-py314.xml); [templates 3.11](cli-templates-py311.xml), [3.12](cli-templates-py312.xml), [3.13](cli-templates-py313.xml), [3.14](cli-templates-py314.xml).

## Python SDK suite

The normal SDK lane (`tests -m 'not integration'`) passes **711 tests per interpreter** on CPython 3.11.18 through 3.14.10, with 55 integration tests deselected. The SDK integration pytest lane passes all **55 tests per interpreter** against a local `langgraph dev` API running `langgraph-api==0.20.1`, with four pinned integration graphs loaded. All eight runs have zero failures and errors. The normal lane emits one warning per interpreter; the integration lane emits six.

| Suite | 3.11 | 3.12 | 3.13 | 3.14 |
| --- | ---: | ---: | ---: | ---: |
| SDK normal lane | 711 passed, 55 deselected | 711 passed, 55 deselected | 711 passed, 55 deselected | 711 passed, 55 deselected |
| SDK integration lane | 55 passed | 55 passed | 55 passed | 55 passed |

The local API run verifies SDK behavior against the candidate core but does not exercise the production-shaped Compose stack. That stack uses a licensed LangGraph API image; the license key and LangSmith API key are not available in this environment. Reports: [normal 3.11](sdk-py-normal-py311.xml), [3.12](sdk-py-normal-py312.xml), [3.13](sdk-py-normal-py313.xml), [3.14](sdk-py-normal-py314.xml); [integration 3.11](sdk-py-live-py311.xml), [3.12](sdk-py-live-py312.xml), [3.13](sdk-py-live-py313.xml), [3.14](sdk-py-live-py314.xml).

## SDK integration programs and reconnect baseline

The supplemental integration scripts contain 24 async/sync assignments. The 22 assignments outside reconnect (S001–S012 and S015–S024) pass against the candidate local API. S013 and S014 remain unresolved: the candidate async and sync reconnect scripts hit the 70-second guard while waiting for the run's terminal result after closing the shared stream. The pinned upstream SDK against the pinned upstream server also times out in both reconnect halves: the async script drops at cursor 1 and the sync script at cursor 0. This establishes that both symptoms also occur on the oracle; it does not turn the unchanged reconnect program into a passing test. See the [candidate async log](sdk-programs/test_reconnect_async.log), [candidate sync log](sdk-programs/test_reconnect_sync.log), [pinned-oracle async log](sdk-programs/oracle-test_reconnect_async.log) and [pinned-oracle sync log](sdk-programs/oracle-test_reconnect_sync.log).

The pair's Rust-backed extended conformance fixture, CLI Compose deployment workflow, licensed deployment tests and platform wheel matrix remain separate open gates. The complete callback matrix in the parent conformance evidence exercises Python saver implementations and does not prove that every callback ran through Rust.
