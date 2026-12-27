# Transcript fork planning pair

This evidence is for candidate `a54a1363c457242158964c80a4797cb3bb3dc5ae` and native source `bb495d8a884e7907d54e9ae7906a52d1434c7eaa`. Their trees are `948cd318361468ef35898a373b2c65acd83809d1` and `b75631da34bed674a99c747af517c63ab0358c60`. `parity/pair.py inspect` verifies the two-parent link and `Native-Source` trailer. Four interpreter-specific build receipts verify the same pair and each binary digest.

The changed-prefix decision in `TranscriptChannel.update` now delegates to the paired Rust `transcript_fork_plan` operation. The native operation preserves short-circuit order for the changed-prefix and later-entry checks, returns whether to create a transcript ID and whether the stored base moves, and leaves UUID creation and channel mutation in the Python wrapper. The repeated-edit regression confirms that the first change forks once and later edits keep that fork.

## Results

- Native contract suite: **28 passed** on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10.
- Upstream `test_channels_transcript.py` and `test_pregel_transcript.py`: **370 passed** on each of those four interpreters.
- Full no-service `libs/langgraph/tests`: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing and zero failures or errors on each of CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10. These runs used four pytest workers and a 30-second faulthandler guard; no timeout fired. JUnit reports: [3.11](core-nodocker-cp311-diagnostic.xml), [3.12](core-nodocker-cp312-xdist.xml), [3.13](core-nodocker-cp313-xdist.xml), [3.14](core-nodocker-cp314-xdist.xml). The 3.11 lane's earlier sequential and xdist attempts stalled during executor shutdown; this report is the completed retry.
- Full service-enabled `libs/langgraph/tests` on CPython 3.12.16 with Redis 7, PostgreSQL 16, and local `langgraph-api==0.20.1`: **6,024 passed, 4 skipped, 591 warnings**, all 58 snapshots passing and zero failures or errors. The clean four-worker rerun used workspace-backed temporary files. Its first run hit `/tmp` disk exhaustion in six tests; all six passed in the clean rerun. Reports: [clean service run](core-service-cp312-xdist.xml), [disk-full diagnostic](core-service-cp312-xdist-diskfull.xml).
- Full `langgraph-prebuilt` suite on CPython 3.12.16 with the paired native extension, candidate packages and local PostgreSQL 16: **461 passed**, 202 warnings, all 16 snapshots passing and zero failures or errors. JUnit: [prebuilt suite](prebuilt-cp312.xml).
- Full `langgraph-checkpoint` suite on CPython 3.12.16 with Redis 7: **303 passed**, one warning and zero skips, failures or errors. The three invalid-host behavior cases all completed. JUnit: [checkpoint suite](checkpoint-cp312.xml).
- Full `langgraph-checkpoint-sqlite` suite on CPython 3.12.16: **197 passed**, 18 warnings and zero skips, failures or errors. The async TTL refresh test passed on its second attempt after one timing-sensitive retry. JUnit: [SQLite checkpoint suite](checkpoint-sqlite-cp312.xml).
- Full `langgraph-checkpoint-postgres` suite on CPython 3.12.16 with pgvector/PostgreSQL 15: **436 passed**, six warnings and zero skips, failures or errors. JUnit: [PostgreSQL 15 suite](checkpoint-postgres15-cp312.xml).
- Full `langgraph-checkpoint-postgres` suite on CPython 3.12.16 with pgvector/PostgreSQL 16.16: **436 passed**, six warnings and zero skips, failures or errors. JUnit: [PostgreSQL 16 suite](checkpoint-postgres16-cp312.xml).
- `langgraph-sdk` normal lane on CPython 3.12.16: **711 passed, 55 deselected**, one warning and zero failures or errors. JUnit: [SDK normal lane](sdk-normal-cp312.xml).
- `langgraph-sdk` integration lane on CPython 3.12.16: **55 passed**, six warnings and zero skips, failures or errors against the local API with all four integration graphs registered. JUnit: [SDK integration lane](sdk-integration-cp312.xml).
- Full `langgraph-cli` unit suite on CPython 3.12.16: **779 passed**, 548 warnings and zero skips, failures or errors. The test process had the installed Docker CLI and the Compose version probe shim on PATH; no deployment was run. JUnit: [CLI unit suite](cli-unit-cp312.xml).
- `langgraph-cli` template integration suite on CPython 3.12.16: **5 passed**, zero failures or errors. JUnit: [CLI template suite](cli-template-integration-cp312.xml).
- `langgraph-checkpoint-conformance` wrapper suite on CPython 3.12.16: **1 passed**, one warning and zero failures or errors. JUnit: [conformance wrapper](checkpoint-conformance-cp312.xml).
- Product checkpoint conformance on CPython 3.12.16 reconciles **343 callbacks per side** across memory, SQLite, PostgreSQL 15.20 and PostgreSQL 16.16. Reports and comparisons: [product conformance evidence](product-conformance/README.md). These Python saver checks do not prove native Rust execution.
- Rust formatting and Clippy with warnings denied pass. `cargo test --workspace --all-targets --locked` passes with zero Rust unit tests. `cargo doc --workspace --no-deps --locked` passes with rustdoc warnings denied.
- Candidate static comparison reports zero differences. The native projection audit still reports 900 static differences. The complete Rust source/layout projection is not implemented.

The current pair has full no-service and service-enabled core evidence, downstream package suites, SDK integration and CLI suites. SDK example programs pass 22 of 24 half-program assignments; S013–S014 time out after their stream-close step and remain open. Those scripts ran against the local in-memory `langgraph dev` service, not the production-shaped Postgres+Redis API stack in `libs/sdk-py/integration/docker-compose.yml`. That stack uses a licensed API image; neither `LANGSMITH_API_KEY` nor `LANGGRAPH_CLOUD_LICENSE_KEY` is present in this environment. The Compose version probe used by CLI unit tests was a test shim, so no Compose deployment was exercised.

J001–J002 also remain open. Installing the pinned Yarn 1 dependencies failed because the npm registry connection reset. The native workspace currently builds a PyO3 `cdylib` only; it has no Node/N-API or WebAssembly binding, so the existing JavaScript example tests cannot invoke Juncture's Rust implementation. `cargo test --workspace --all-targets` passes but discovers zero Rust tests. Product checkpoint conformance covers Python saver implementations and does not close the Rust-backed extended conformance gate.

Other CI image jobs, the broader interpreter/platform/release matrix and licensed deployment tests have not been rerun on this pair. Earlier results do not close current-pair gates. The native projection audit still reports 900 static differences, so the requested full Rust API and repository-layout identity is not complete.

## Reports

- Native contract JUnit: [3.11](native-contract-cp311.xml), [3.12](native-contract-cp312.xml), [3.13](native-contract-cp313.xml), [3.14](native-contract-cp314.xml)
- Transcript-focused JUnit: [3.11](transcript-focused-cp311.xml), [3.12](transcript-focused-cp312.xml), [3.13](transcript-focused-cp313.xml), [3.14](transcript-focused-cp314.xml)
- Full no-service core JUnit: [3.11](core-nodocker-cp311-diagnostic.xml), [3.12](core-nodocker-cp312-xdist.xml), [3.13](core-nodocker-cp313-xdist.xml), [3.14](core-nodocker-cp314-xdist.xml)
- Full service-enabled core JUnit: [clean rerun](core-service-cp312-xdist.xml), [disk-full diagnostic](core-service-cp312-xdist-diskfull.xml)
- `langgraph-prebuilt` JUnit: [CPython 3.12](prebuilt-cp312.xml)
- `langgraph-checkpoint` JUnit: [CPython 3.12](checkpoint-cp312.xml)
- `langgraph-checkpoint-sqlite` JUnit: [CPython 3.12](checkpoint-sqlite-cp312.xml)
- `langgraph-checkpoint-postgres` JUnit: [PostgreSQL 15, CPython 3.12](checkpoint-postgres15-cp312.xml)
- `langgraph-checkpoint-postgres` JUnit: [PostgreSQL 16, CPython 3.12](checkpoint-postgres16-cp312.xml)
- `langgraph-sdk` normal lane JUnit: [CPython 3.12](sdk-normal-cp312.xml)
- `langgraph-sdk` integration lane JUnit: [CPython 3.12](sdk-integration-cp312.xml)
- `langgraph-cli` unit JUnit: [CPython 3.12](cli-unit-cp312.xml)
- `langgraph-cli` template integration JUnit: [CPython 3.12](cli-template-integration-cp312.xml)
- `langgraph-checkpoint-conformance` JUnit: [CPython 3.12](checkpoint-conformance-cp312.xml)
- Product conformance reports and callback comparisons: [all four backends](product-conformance/README.md)
- SDK example programs: [22 passed, 2 open](sdk-programs/README.md)
- Paired build receipts: [3.11](pair-build-cp311.json), [3.12](pair-build-cp312.json), [3.13](pair-build-cp313.json), [3.14](pair-build-cp314.json)
