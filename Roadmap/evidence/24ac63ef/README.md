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

Separate CPython 3.12 processes ran the pinned LangGraph reference and Juncture candidate for exact C001, C002 and C003, then for each provider's full product profile. Both sides reported `FULL`; memory passed 120 callbacks, SQLite 69, PostgreSQL 15 77 and PostgreSQL 16 77, for 343 callbacks per side. Every callback reconciled exactly against the product rows in `Roadmap/inventory/other.tsv`. The comparator also confirmed matching module-owner paths, backend metadata, capability reports and callback events, while checking the oracle commit and both source trees. PostgreSQL server versions were 150020 and 160016. Four negative probes reject missing and duplicate callback rows and missing required or added unsupported overrides. These runs exercise Python saver code and do not establish native execution.

| Report | File | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| C001 · memory · candidate | [conformance-C001-memory-product-cp312.json](conformance-C001-memory-product-cp312.json) | 1161 | `b4419449fb9af023095ec717248e52c9f9d0a65c6a038674db791b1db8a5c357` |
| C001 · memory · oracle | [conformance-C001-memory-oracle-cp312.json](conformance-C001-memory-oracle-cp312.json) | 1042 | `5aef07c0f9401e66500b4b397e214f86a2bb022584d9c74674aaac1660061b8c` |
| C002 · SQLite · candidate | [conformance-C002-sqlite-product-cp312.json](conformance-C002-sqlite-product-cp312.json) | 1162 | `33066f759bed02d8dc71ac7a3088aff126f7632d2324aeeb820cb7c4c31173ee` |
| C002 · SQLite · oracle | [conformance-C002-sqlite-oracle-cp312.json](conformance-C002-sqlite-oracle-cp312.json) | 1043 | `fe5d97ca12a38fef2c1daf1c7fe21e81e3844855c6d5942bb2f2649ee9a95a6d` |
| C003 · PostgreSQL 15 · candidate | [conformance-C003-postgres15-product-cp312.json](conformance-C003-postgres15-product-cp312.json) | 1217 | `6aa6c1170b192db37bd5d6fcf843cb8a1cb23a1740807c97ba0e6806041c3b17` |
| C003 · PostgreSQL 15 · oracle | [conformance-C003-postgres15-oracle-cp312.json](conformance-C003-postgres15-oracle-cp312.json) | 1098 | `2a7b395062397f0b26d82ddcdea036c824e25811645c69487542d553ee701f30` |
| C003 · PostgreSQL 16 · candidate | [conformance-C003-postgres16-product-cp312.json](conformance-C003-postgres16-product-cp312.json) | 1217 | `fbe7d1c516c90de3372951a5f87bc92069a08df5d88fb26ea7b290def460eac3` |
| C003 · PostgreSQL 16 · oracle | [conformance-C003-postgres16-oracle-cp312.json](conformance-C003-postgres16-oracle-cp312.json) | 1098 | `6c8a0411680001c3805615de4d88d9109c42f5db4d31967812d37d9e6c521f9e` |
| Memory product profile · candidate | [conformance-memory-product-cp312.json](conformance-memory-product-cp312.json) | 24613 | `7f36ab2da0a95af066bc73fdfbe366db187d3d7415ee7b68ead9b57582b88aaf` |
| Memory product profile · oracle | [conformance-memory-oracle-cp312.json](conformance-memory-oracle-cp312.json) | 24494 | `bc63339057daba08a3642428a8937c36d75b89982ccf69831970e552c4125425` |
| Memory parity · CPython 3.12 | [conformance-parity-memory-cp312.json](conformance-parity-memory-cp312.json) | 551 | `3d04a983daa3fa4920fcafd34da5eb9fd6b0d0a78b0ccb82648f51bdbc30c563` |
| SQLite product profile · candidate | [conformance-sqlite-product-cp312.json](conformance-sqlite-product-cp312.json) | 15623 | `e311c96db484f7bc1a0992dfa909b4414e50ab1cf0d6975e006387766f279479` |
| SQLite product profile · oracle | [conformance-sqlite-oracle-cp312.json](conformance-sqlite-oracle-cp312.json) | 15504 | `65f46638828e8545a07c1c37c47e8ffc253a4b3d1800b90eb9921adb73cf5c24` |
| SQLite parity · CPython 3.12 | [conformance-parity-sqlite-cp312.json](conformance-parity-sqlite-cp312.json) | 550 | `9df7c13e331fc18309259734a70574fecc5bfbd72cc31d3fbd84a2a6f2fc4329` |
| PostgreSQL 15 product profile · candidate | [conformance-postgres15-product-cp312.json](conformance-postgres15-product-cp312.json) | 16996 | `fa9d8f71035812ca6fa02ffe5ea4dafe484d540c41e75e06deddb4e25717ba45` |
| PostgreSQL 15 product profile · oracle | [conformance-postgres15-oracle-cp312.json](conformance-postgres15-oracle-cp312.json) | 16877 | `10cbfa509ab7734a6f72cf2c56aee59380784fa445dc72397d1c5f82eb9a96c4` |
| PostgreSQL 15 parity · CPython 3.12 | [conformance-parity-postgres15-cp312.json](conformance-parity-postgres15-cp312.json) | 597 | `f98bdd10a57de60aa677bdfba8b300e43f6abd21b3ea60f2b18d5e280dfb4af7` |
| PostgreSQL 16 product profile · candidate | [conformance-postgres16-product-cp312.json](conformance-postgres16-product-cp312.json) | 16996 | `a01e898cfcd6dab44862335576433ff2f6332f2a8c7b099963b68204ca4c388d` |
| PostgreSQL 16 product profile · oracle | [conformance-postgres16-oracle-cp312.json](conformance-postgres16-oracle-cp312.json) | 16877 | `18ad3ad8c7b8311ecb7baae0e83ddc7b490cd5373c9cf116321a0b2b3dc721e5` |
| PostgreSQL 16 parity · CPython 3.12 | [conformance-parity-postgres16-cp312.json](conformance-parity-postgres16-cp312.json) | 597 | `704ee44e3ae4755aaf89e0003a9cd7beb98aadf3899efadb2c0b402e9c615d97` |

## SDK program outcomes

S001–S012 and S015–S024 passed (22 assignments). S013 `run_async` and S014 `run_sync` each reached the 60-second timeout guard during reconnect. Per-script console logs are in `sdk-programs/`; the two reconnect logs are incomplete because their processes were terminated by the guard.

The M04 direct delta benchmark completed all 20 scenarios; see the [measured output](delta-benchmark-cp312.md).

## Remaining gates

This evidence does not close the 903-difference Rust projection audit, conformance extended-fixture and remaining inherited/absence cases, other conformance interpreters, downstream or cross-platform suites, JavaScript Jest tests, CLI deployment workflow tests, SDK reconnect, or full API/repository identity.
