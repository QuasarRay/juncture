# Latest-pair test evidence

Candidate `24ac63ef053792a1d5f285f1384807ae4992d7e9`; native input `5fe9b1a6c926e382b899cd93a12bd3683d647a50`; LangGraph reference `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. These JUnit reports were produced from staged tests and candidate wheels with `JUNCTURE_NATIVE_LIBRARY` unset. Each report is hashed after copying.

Local service image identities: Redis 7 `redis@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe`; PostgreSQL 15 `pgvector/pgvector@sha256:a5d6858530e7969de86f546e075b1abb7fb875d002a7b3053154576ab7811a1a`; PostgreSQL 16 `pgvector/pgvector@sha256:e6d8e5e37ceb25639628e11ca011b90ff6f2b7beb9c2698b2575f3b0038a4c30`.

SDK live integration used `langgraph-api==0.20.1`, `langchain==1.7.1`, `langchain-core==1.9.6`, `langsmith==0.18.3` and `deepagents==0.7.56`, with four graphs from the pinned integration config. CLI tests used a temporary `docker-compose --version --short` shim returning 2.27.0; this is not Compose deployment evidence.

| Report | File | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Native contract · CPython 3.11 | [native-contract-cp311.xml](native-contract-cp311.xml) | 2986 | `6c43a8ba0fdce8ba73647aefb504250a66441fe40eca75621eaf4621424644fe` |
| Native contract · CPython 3.12 | [native-contract-cp312.xml](native-contract-cp312.xml) | 2986 | `85f9da4218b5e68166dfe946165ee98e4b45481d96f099447fbc3542971b6149` |
| Native contract · CPython 3.13 | [native-contract-cp313.xml](native-contract-cp313.xml) | 2986 | `48926fd7806941a12683fb7ab714a25c2d1c1e5a4ca6a353746be7f2862d56cc` |
| Native contract · CPython 3.14 | [native-contract-cp314.xml](native-contract-cp314.xml) | 2986 | `b5c8b3e86f6997fdb265569fa558a8f2bc92de4a3b7174de59957cf4e159c284` |
| Core smoke · CPython 3.11 | [core-smoke-cp311.xml](core-smoke-cp311.xml) | 472457 | `ec19bf22624d87abb963160336c5c5bf83ab8c36dae753fa800e22c317cc4a98` |
| Core smoke · CPython 3.12 | [core-smoke-cp312.xml](core-smoke-cp312.xml) | 472457 | `23446b17c81430579f6b4f241a5d0e869042a60d4965b894c0bee20205965042` |
| Core smoke · CPython 3.13 | [core-smoke-cp313.xml](core-smoke-cp313.xml) | 472457 | `679dfdaf301b10f04990b3f6c7cad3dac0fcae13ceccc0bfdd8a9bb06346f638` |
| Core smoke · CPython 3.14 | [core-smoke-cp314.xml](core-smoke-cp314.xml) | 472457 | `aead9c5d9ddc4db314390fc2a479bd0be29a6a41a76fc106b271a07c4c539ec9` |
| Core service lane · CPython 3.12 | [core-service-cp312.xml](core-service-cp312.xml) | 793340 | `bb8097130a9d0d9fc37e8b06cfaa748b84d0c469919492732f1da9cea3b6497a` |
| Checkpoint Redis · CPython 3.12 | [checkpoint-redis-cp312.xml](checkpoint-redis-cp312.xml) | 35718 | `dfb77c04f345e6d0895f112b71ae5371a3892453608e60e240874ee6fd606b70` |
| Checkpoint SQLite · CPython 3.12 | [checkpoint-sqlite-cp312.xml](checkpoint-sqlite-cp312.xml) | 22125 | `8ee9356dee3ef672f8ba0b9da258e239c117deb9cc8b8f33cde58dc3905ff023` |
| Checkpoint PostgreSQL 15 · CPython 3.12 | [checkpoint-postgres15-cp312.xml](checkpoint-postgres15-cp312.xml) | 49674 | `8e054d291d86b967e0745743da679ccc2a2ed5e5f2ebe17121e7d20297a385e5` |
| Checkpoint PostgreSQL 16 · CPython 3.12 | [checkpoint-postgres16-cp312.xml](checkpoint-postgres16-cp312.xml) | 49674 | `e0587eb3418c9aff8928b59c3bae5020856b0844329c9b87b8cd6a493a423a48` |
| Conformance pytest wrapper · CPython 3.12 | [conformance-wrapper-cp312.xml](conformance-wrapper-cp312.xml) | 334 | `919a8bca5ca7b73897e022236062095d921cb3ec482849ae288dcdab1d39852a` |
| Prebuilt · CPython 3.12 | [prebuilt-cp312.xml](prebuilt-cp312.xml) | 59213 | `dc9d073dd3160d42ecdfa3d5c4fe67e22946998b49fa60000ffcd4c692f3ec90` |
| CLI unit · CPython 3.12 | [cli-unit-cp312.xml](cli-unit-cp312.xml) | 111545 | `8c01e062a1f8de824cf250e5e5b59620d6efaa805aa00c3cdc85d4cc1b733643` |
| CLI template integration · CPython 3.12 | [cli-template-cp312.xml](cli-template-cp312.xml) | 851 | `788a9fcc0f7fb7b6d6715fe7c81c829faf78f6cc41fb71ad63c497c4aaa08be5` |
| SDK normal · CPython 3.12 | [sdk-normal-cp312.xml](sdk-normal-cp312.xml) | 92018 | `1cf2e8b1a05d1bb05161b15937987217ef0ff30f651e1d0928457279d2dc6003` |
| SDK live integration · CPython 3.12 | [sdk-integration-cp312.xml](sdk-integration-cp312.xml) | 6082 | `e40000869b544a72546f27ba0fe6013a694a2e7993ddc1dd9aab95e1c6055441` |

## Checkpoint conformance

The external runner used the candidate worktree at the exact pair above and checked module origins before reporting results. C001 passed by inventory ID, backend and product profile. The independent standard `validate()` run reported FULL for the memory saver, with 120 passed cases, zero failures, and exact reconciliation against all 120 memory product callback rows. It detected put, put_writes, get_tuple, list, delete_thread, delta_channel_history and transcript. It reported delete_for_runs, copy_thread and prune as undetected, with no case callbacks for those capabilities. The run exercises candidate Python source and does not establish native execution.

| Report | File | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| C001 · memory product · CPython 3.12 | [conformance-C001-memory-product-cp312.json](conformance-C001-memory-product-cp312.json) | 1087 | `702420c93575c08d8703dae51ad8fe122ee31fad1ee654895fb70a5974607e67` |
| Memory product profile · CPython 3.12 | [conformance-memory-product-cp312.json](conformance-memory-product-cp312.json) | 24539 | `28bdb5876099604394806be496b68052d22749b65db0804992e7797d0e4026df` |

## SDK program outcomes

S001–S012 and S015–S024 passed (22 assignments). S013 `run_async` and S014 `run_sync` each reached the 60-second timeout guard during reconnect. Per-script console logs are in `sdk-programs/`; the two reconnect logs are incomplete because their processes were terminated by the guard.

The M04 direct delta benchmark completed all 20 scenarios; see the [measured output](delta-benchmark-cp312.md).

## Remaining gates

This evidence does not close the 903-difference Rust projection audit, the full conformance callback profiles, remaining downstream or cross-platform suites, JavaScript Jest tests, CLI deployment workflow tests, SDK reconnect, or full API/repository identity.
