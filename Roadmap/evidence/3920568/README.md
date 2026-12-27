# Native transcript change scans

This focused run uses candidate `3920568a9618cb3cbe647a03405ce4002cdb0c1c` and native source `b09ca7762268cd8c46fad602f221d76008a8f067`. The candidate tree is `6f2bdb08c595596c128c07fd058e5bdef6e94b95`; the native tree is `ef02edf5ad242f538ae716e7f22e009b86be267d`. The candidate keeps the 714-path LangGraph layout, and the static API comparator reports zero differences.

`TranscriptChannel._first_change` and `_first_changed_in_place` now delegate their list scans to Rust. Python supplies the existing identity function, built-in `id`, and `_differs` callback, preserving the public method signatures and comparison behavior.

## Checks

- The unchanged upstream `test_channels.py`, `test_channels_transcript.py` and `test_pregel_transcript.py` pass on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10: **409 passed** on each interpreter.
- The native contract suite passes on all four interpreters: **22 passed** on each. Profile assertions observe both Rust entry points from their Python owners.
- The full no-service `langgraph` core suite passes on CPython 3.12.16: **3,524 passed, 43 skipped, 354 warnings**, all 58 snapshots passing, and zero JUnit failures or errors.
- The full no-service `langgraph` core suite passes on CPython 3.11.18 with four pytest workers: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing, and zero failures or errors. A sequential attempt blocked in a strict-resume thread-pool case after 3,036 passes; the four-worker run completed the full inventory.
- The full no-service `langgraph` core suite passes on CPython 3.13.18 with four pytest workers: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing, and zero failures or errors.
- The full no-service `langgraph` core suite passes on CPython 3.14.10 with four pytest workers: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing, and zero failures or errors.
- The full service-enabled `langgraph` core suite passes on CPython 3.12.16 with Redis 7, PostgreSQL 16 and the local `langgraph-api==0.20.1` server: **6,024 passed, 4 skipped, 587 warnings**, all 58 snapshots passing, and zero JUnit failures or errors.
- The full upstream `langgraph-prebuilt` suite passes on CPython 3.12.16 with the paired native extension and disposable Redis 7 and PostgreSQL 16 services: **461 passed**, 202 warnings, all 16 snapshots passing, and zero JUnit failures or errors.
- The full upstream `langgraph-checkpoint-sqlite` suite passes on CPython 3.12.16 with candidate core, checkpoint, SDK and conformance packages on the import path: **197 passed**, zero skips, failures or errors, 18 warnings. `test_ttl_refresh` passed on retry after one timing-sensitive first-attempt assertion.
- The full upstream `langgraph-checkpoint` suite passes on CPython 3.12.16 with disposable Redis 7: **303 passed**, zero skips, failures or errors, and one warning. All three invalid-host negative cases ran.
- The full upstream `langgraph-checkpoint-postgres` suite passes on CPython 3.12.16 with pgvector/PostgreSQL 15.20 and 16.16: **436 passed per database version**, zero skips, failures or errors, and six deprecation warnings per run. All three delta-chain variants passed on each version.
- The upstream `langgraph-sdk` normal lane passes on CPython 3.12.16: **711 passed, 55 deselected**, and one warning. Its integration lane passes all **55 tests** against the local `langgraph-api==0.20.1` dev server loading the candidate core, with six deprecation warnings.
- The supplemental SDK reconnect programs S013 and S014 remain open on this pair. With the current candidate core first on the API worker's import path, both unchanged halves stalled at `thread.output` for more than 60 seconds after closing the shared stream. A one-off harness whose responder waits for the independent lifecycle interrupt completed in both async and sync modes and returned the expected terminal values. That harness does not pass the unchanged S013/S014 programs. Details: [reconnect probe](sdk-reconnect-s013-s014.md).
- The full upstream `langgraph-cli` unit suite passes on CPython 3.12.16: **779 passed**, 549 warnings. Its template integration suite passes **5 tests**, with one warning. Unit tests used a temporary `docker-compose --version --short` capability shim returning 2.27.0; no Compose deployment was run.
- The upstream `langgraph-checkpoint-conformance` package self-test passes on CPython 3.12.16: **1 passed**, one warning. The separate product callback matrix is documented in [product-conformance](product-conformance/README.md).
- The extended conformance baseline probes match the pinned oracle for memory (**23 rows**) and SQLite (**74 rows**) and match for PostgreSQL 15.20 and 16.16 (**66 rows per version**). C426 fails identically on both sides and both PostgreSQL versions. These baseline-only reports do not pass the separate extended Rust-backed fixture; see [extended-baseline](extended-baseline/README.md).
- The product checkpoint conformance matrix matches the pinned oracle: **343 callbacks per side** across memory, SQLite, PostgreSQL 15.20 and PostgreSQL 16.16. These are Python saver results, not native execution results.
- Rust formatting, workspace tests, Clippy with warnings denied and the documentation build pass. Cargo reports zero Rust unit tests.
- `parity/pair.py inspect` and receipt verification pass for all four builds. `Roadmap/identity.py` reports zero static candidate differences.
- The native projection audit still has **900 static differences**. Full repository and native API identity remain open.

## Evidence

Each interpreter has a paired build receipt, an upstream channel/Pregel transcript report and a native contract report. The broad CPython 3.12 no-service core report is also included. Build receipts contain the full artifact digest and exact candidate/native identities.

- [Full core service JUnit report](core-service-cp312.xml)
- [Full core no-service CPython 3.11 JUnit report](core-nodocker-cp311.xml)
- [Full core no-service CPython 3.13 JUnit report](core-nodocker-cp313.xml)
- [Full core no-service CPython 3.14 JUnit report](core-nodocker-cp314.xml)
- [Full prebuilt JUnit report](prebuilt-full-cp312.xml)
- [Full checkpoint-sqlite JUnit report](checkpoint-sqlite-full-cp312.xml)
- [Full checkpoint JUnit report](checkpoint-full-cp312.xml)
- [Full checkpoint-postgres 15 JUnit report](checkpoint-postgres15-full-cp312.xml)
- [Full checkpoint-postgres 16 JUnit report](checkpoint-postgres16-full-cp312.xml)
- [SDK normal JUnit report](sdk-normal-cp312.xml)
- [SDK integration JUnit report](sdk-integration-cp312.xml)
- [Supplemental reconnect probe](sdk-reconnect-s013-s014.md)
- [CLI unit JUnit report](cli-unit-cp312.xml)
- [CLI template integration JUnit report](cli-template-integration-cp312.xml)
- [Checkpoint-conformance package JUnit report](checkpoint-conformance-cp312.xml)
- [Product checkpoint conformance reports](product-conformance/README.md)
- [Extended conformance baseline reports](extended-baseline/README.md)
