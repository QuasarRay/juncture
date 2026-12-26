# Native paired runtime evidence

Candidate `f460b71977b32d493cbddf42359b6224d20f1764` has the same 714-path tree `a48fb7e0455f911698b7327bc99f1c6ebe5abedf` as the preceding candidate. Its second parent and `Native-Source` trailer identify native commit `33becdcdadde9e084e8f41ec4b818be6bc6330db`, tree `3f3e0d326c64b2f3184619ccddfafdc2583cd30e`. `parity/pair.py inspect`, `parity/pair.py verify` and `Roadmap/identity.py --paired` confirmed the relationship. The native projection audit still reports 901 open differences.

The paired builder staged the root workspace manifest, root lockfile and `libs/langgraph` from the exact native commit, then built offline for CPython 3.12.16 with Rust 1.97.0 and Cargo 1.97.0. The resulting `_langgraph_native` payload SHA-256 is `313e3f83c42d876672ebddc188c88c8d338a65812188dba10d5b5dbc054e5af6`. A separate probe confirmed that importing `LastValue` without the native payload fails closed with `ImportError`.

With that artifact loaded, the 20 native-contract probes passed, the unchanged upstream `tests/test_channels.py` passed all 39 tests, and the full no-service `langgraph` core selection passed **3,524 tests** with 43 skips and 354 warnings. All 58 core snapshots passed. A second full run used Redis 7 (`sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe`), PostgreSQL 16 (`pgvector/pgvector`, `sha256:e6d8e5e37ceb25639628e11ca011b90ff6f2b7beb9c2698b2575f3b0038a4c30`) and the staged example API (`langgraph-api==0.20.1`) at `http://127.0.0.1:2024`; it passed **6,024 tests**, skipped four named manual or CI-only cases and emitted 587 warnings in 644 seconds. It also passed all 58 snapshots. Both full core runs had zero failures and zero errors. The service report confirms the PostgreSQL and remote graph cases ran on this native pair.

The full no-service core selection also passed on CPython 3.11.18, 3.13.18 and 3.14.10 on this exact pair. Each interpreter passed **3,524 tests**, skipped the same 43 service/manual/CI-only cases, emitted 354 warnings and passed all 58 snapshots. Each interpreter-specific native build receipt was verified against the candidate and native commits before the run.

The full upstream `langgraph-prebuilt` suite also passed on this exact pair with the native payload loaded and disposable Redis 7 and PostgreSQL 16 services: **461 passed**, 202 warnings, all 16 snapshots passed, zero failures or errors in 22.75 seconds. The PostgreSQL-backed parameter cases were included. The initial service attempt had PostgreSQL unavailable and is excluded; the recorded report is from the subsequent correctly provisioned run.

The full upstream `langgraph-checkpoint-sqlite` suite passed on this exact pair with the native payload loaded and candidate core, checkpoint and SDK packages on the import path: **197 passed**, zero skips, failures or errors, 19 warnings in 49.80 seconds. The time-sensitive `test_async_asearch_refresh_ttl` case passed on its first retry after one scheduling-sensitive initial failure.

The full upstream `langgraph-checkpoint` suite passed on this exact pair with the native payload loaded and disposable Redis 7 (`sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe`): **303 passed**, zero skips, failures or errors, one warning in 191.12 seconds. The suite's three intentional invalid-host cases ran and completed.

The full upstream `langgraph-checkpoint-postgres` suite passed against both supported database versions on this exact pair with the native payload loaded. PostgreSQL 15.20 used `pgvector/pgvector:pg15` (`sha256:a5d6858530e7969de86f546e075b1abb7fb875d002a7b3053154576ab7811a1a`) and passed **436 tests** with six warnings in 168.74 seconds. PostgreSQL 16.16 used `pgvector/pgvector:pg16` (`sha256:e6d8e5e37ceb25639628e11ca011b90ff6f2b7beb9c2698b2575f3b0038a4c30`) and passed **436 tests** with six warnings in 169.40 seconds. Both runs had zero skips, failures or errors.

The upstream `langgraph-checkpoint-conformance` package self-test passed on this pair: **1 passed**, one upstream warning, zero failures or errors. This is the memory-saver pytest wrapper; it does not close the separately tracked full callback and extended-fixture matrix.

The product `--all` alias passed all four CPython 3.12.16 profiles on both exact source trees: memory **120**, SQLite **69**, PostgreSQL 15.20 **77** and PostgreSQL 16.16 **77** callbacks. The comparator reconciled each report against the pinned oracle. See [memory](product-all-memory/README.md), [SQLite](product-all-sqlite/README.md), [PostgreSQL 15](product-all-postgres15/README.md) and [PostgreSQL 16](product-all-postgres16/README.md).

All 163 unique extended C rows have matching inherited-baseline probe outcomes against the pinned oracle, with PostgreSQL repeated on versions 15.20 and 16.16. They remain red for the extended profile because no isolated test-only fixture over paired Rust storage is installed. See [extended-baseline](extended-baseline/README.md) for all reports and the C426 assertion that remains open.

The upstream `langgraph-sdk` CPython 3.12 normal lane passed **711 tests** with 55 integration cases deselected and one warning. Its integration lane passed **55 tests**, six warnings and zero failures or skips against the four local graph fixtures on `langgraph-api==0.20.1`. The 22 non-reconnect supplemental program assignments also passed. S013 and S014 remain open: their stream-close probes exceeded 60 seconds after closing the shared stream at cursors 16 and 0, respectively. Their logs and the passing program logs are indexed in [sdk-programs](sdk-programs/README.md).

The upstream `langgraph-cli` unit suite passed **779 tests** with 549 warnings, and its template integration suite passed **5 tests** with one warning. The unit run used a temporary `docker-compose --version --short` shim reporting `2.27.0`, because that executable is absent in this environment. No Compose deployment was exercised.

The native workspace checks passed: `cargo metadata --locked`, `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets --locked -- -D warnings`, and `cargo doc --workspace --no-deps --locked`. `cargo test --workspace --all-targets --locked` also passed but found zero Rust unit tests; the external native-contract and upstream pytest reports supply the behavioral coverage for this slice.

| Report | File | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Paired build receipt · CPython 3.12 | [pair-build-cp312.json](pair-build-cp312.json) | 675 | `85c3bd741138f098a53e5018a5f4a4cfc5cb558fe8b018dcf2fc63a9920bef2d` |
| Paired build receipt · CPython 3.11 | [pair-build-cp311.json](pair-build-cp311.json) | 681 | `b9a2d573198dced5497932ffd8a2772f7a112d473619b5e376e571bf42683e0f` |
| Paired build receipt · CPython 3.13 | [pair-build-cp313.json](pair-build-cp313.json) | 681 | `8cebd882f2ff6279cc721ca8031d00b9f85add629700b1d8039b8b50429145cd` |
| Paired build receipt · CPython 3.14 | [pair-build-cp314.json](pair-build-cp314.json) | 617 | `10069859f8ab3355fdde8a92b56f0a8f07e5ab9d8c7fe2c628319cc0fdce7f15` |
| Native contract · CPython 3.12 | [native-contract-cp312.xml](native-contract-cp312.xml) | 2986 | `b7b6dfd0c6edb04f48459924c5464397493943f3c8caac8edd54dfdcb1a382ef` |
| Upstream channels · CPython 3.12 | [channels-native-cp312.xml](channels-native-cp312.xml) | 4456 | `6904a810ac077f8eaabd8d542d7f3af44dfc268b560d145a85e1ace2e6424061` |
| Core no-service · CPython 3.12 | [core-native-cp312.xml](core-native-cp312.xml) | 473360 | `a4f27b2b109a64013800c2a3d8a75da5f863141e76059727cc4489347080de5e` |
| Core no-service · CPython 3.11 | [core-native-cp311.xml](core-native-cp311.xml) | 473360 | `4daa04a28f1c7fa45579ecef9a295724d3492e3b5f5c3da6f8338bc80c6218c6` |
| Core no-service · CPython 3.13 | [core-native-cp313.xml](core-native-cp313.xml) | 473360 | `accc0fd2a83097c96309e1f11b4c3e85ceaf4a569c2da15d7503299b266e54c4` |
| Core no-service · CPython 3.14 | [core-native-cp314.xml](core-native-cp314.xml) | 473360 | `dd513380b53a31cdda2a949c5226c4dcb765b02bf267fd88fdef5e30fa0ea8cb` |
| Core services · CPython 3.12 | [core-service-native-cp312.xml](core-service-native-cp312.xml) | 793424 | `72d61a9eee5c52a695addd52878792a9921c54682ee274ac92b7653a891b64d3` |
| Prebuilt services · CPython 3.12 | [prebuilt-native-service-cp312.xml](prebuilt-native-service-cp312.xml) | 59213 | `3f2c53bca124e234cf9e67f92dcbe6c4c9c31ae75fafa9e230ec769164a8afe2` |
| Checkpoint SQLite · CPython 3.12 | [checkpoint-sqlite-native-cp312.xml](checkpoint-sqlite-native-cp312.xml) | 22126 | `17ef30fb46bb17a57579a1b3bad19b199e70c6237872903bf9ec3c562498d758` |
| Checkpoint · CPython 3.12 | [checkpoint-native-cp312-redis.xml](checkpoint-native-cp312-redis.xml) | 35718 | `f83defa4ea9284396ef04999048d0197d38075585c6009c8367e4212417bcc74` |
| Checkpoint PostgreSQL 15 · CPython 3.12 | [checkpoint-postgres15-native-cp312.xml](checkpoint-postgres15-native-cp312.xml) | 49674 | `f20fde019a50619965461250a2b97c1100a09cfc455da23580e1dcf8565051c1` |
| Checkpoint PostgreSQL 16 · CPython 3.12 | [checkpoint-postgres16-native-cp312.xml](checkpoint-postgres16-native-cp312.xml) | 49674 | `e543fbe0679323d1fff121757cdf59c8eef39830e1befa05ffb5d6e8e05522fd` |
| Checkpoint conformance self-test · CPython 3.12 | [checkpoint-conformance-native-cp312.xml](checkpoint-conformance-native-cp312.xml) | 334 | `d81a706f6208afb95b1d4a443370e3472859d81d167667e0d4eac0c82a49dafa` |
| SDK normal · CPython 3.12 | [sdk-normal-cp312.xml](sdk-normal-cp312.xml) | 92018 | `9d771437efe879c3fc5d322e812ccbf68b38aa324d958569f108d0a43b767807` |
| SDK integration · CPython 3.12 | [sdk-integration-cp312.xml](sdk-integration-cp312.xml) | 6082 | `3a765e2047f13f7c4495f14b4d4c1f325342bc874da19694e9771821e8ecf2e1` |
| CLI unit · CPython 3.12 | [cli-unit-cp312.xml](cli-unit-cp312.xml) | 111545 | `e256245982f5c42059a7c75a050db268d411aecc88667231240570a03476d5ab` |
| CLI templates · CPython 3.12 | [cli-templates-cp312.xml](cli-templates-cp312.xml) | 851 | `ee572225d905913108d963aec8215832207bf33afe1f3388883305532e1913be` |

## Remaining gates

This evidence does not close other-interpreter or platform builds, the remaining 180 Rust modules and six package manifests, other downstream suites on the new native pair, the extended conformance fixture, full API parity or repository-layout identity.
