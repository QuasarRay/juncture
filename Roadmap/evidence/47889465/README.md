# Transcript recorded-copy lookup pair

This evidence is for candidate `4788946577c8839667973ad62f21c3f31b095de4` and native source `fa107cd7d52a6ba5177817df14b64131bd53ed37`. Their trees are `b2dd3cac7233642da5bb60f21405553e6c617a0f` and `d9facbea25478649ea213bef6c1ad0184df8442e`. Four paired build receipts preserve each artifact digest and interpreter identity.

`TranscriptChannel._recorded` keeps its upstream Python method and now delegates its identity-keyed lookup to Rust. Python supplies the existing `_copies` dictionary, message, and built-in `id` function. Rust returns the saved message object when present and the original message object when absent. `TranscriptChannel._written` and the transcript scan helpers remain covered by the same native contract suite. Static candidate comparison reports zero differences against the pinned LangGraph source tree.

## Results

- Native contract suite: **24 passed** on CPython 3.11, 3.12, 3.13 and 3.14.
- Upstream `test_channels.py`, `test_channels_transcript.py` and `test_pregel_transcript.py`: **409 passed** on each of the same four interpreters.
- Full no-service `libs/langgraph/tests`: **3,524 passed, 43 skipped, all 58 snapshots passed, zero failures or errors** on each of CPython 3.11, 3.12, 3.13 and 3.14. CPython 3.12 reported 354 warnings; 3.11, 3.13 and 3.14 each reported 358 warnings and ran with four pytest workers.
- Full service-enabled `libs/langgraph/tests`: **6,024 passed, 4 skipped, all 58 snapshots passed, zero failures or errors** on CPython 3.12.16 with Redis 7, PostgreSQL 16.16 and local `langgraph-api==0.20.1`.
- Full `libs/prebuilt/tests`: **461 passed**, all 16 snapshots passed, zero failures or errors on CPython 3.12.16.
- Full checkpoint suite: **303 passed**, zero failures or errors. Full SQLite checkpoint suite: **187 passed, 2 skipped**, zero failures or errors; `test_async_asearch_refresh_ttl` passed on its configured retry after one timing-sensitive attempt.
- Full PostgreSQL checkpoint suite: **436 passed** on PostgreSQL 15.20 and **436 passed** on PostgreSQL 16.16, zero failures or errors on either version.
- Python SDK normal suite: **711 passed, 55 deselected**. SDK API integration suite: **55 passed**, six deprecation warnings, zero skips or failures against the four local graph fixtures and the current candidate core.
- Full CLI suite: **784 passed**, 549 warnings, zero failures or errors. Its five template URL integration cases are included. A temporary `docker-compose --version --short` capability shim reported 2.27.0; no Compose deployment was run.
- Checkpoint conformance package self-test: **1 passed**. Separate product conformance runs matched the pinned oracle across memory (**120 callbacks**), SQLite (**69**), PostgreSQL 15.20 (**77**) and PostgreSQL 16.16 (**77**): **343 callbacks per side** reconciled in total.
- Rust format, build, workspace test, Clippy with warnings denied and documentation checks pass. The candidate Python module and native contract file pass Ruff and the candidate package passes `ty check`.

The supplemental SDK reconnect programs S013 and S014 still stall after deliberately closing their shared stream, although the unchanged SDK integration pytest lane passes. The separate extended Rust-backed conformance fixture, other interpreter/service combinations and full platform matrix remain open. `libs/sdk-js` in the reference clone is a README pointer with no JavaScript SDK source or tests. The native projection audit still reports 900 static differences; full repository and Rust API identity remain incomplete.

## Reports

- Full no-service core JUnit: [3.11](core-nodocker-cp311.xml), [3.12](core-nodocker-cp312.xml), [3.13](core-nodocker-cp313.xml), [3.14](core-nodocker-cp314.xml)
- Full service-enabled core JUnit: [3.12](core-service-cp312.xml)
- Downstream full-suite JUnit: [prebuilt](prebuilt-full-cp312.xml), [checkpoint](checkpoint-full-cp312.xml), [SQLite checkpoint](checkpoint-sqlite-full-cp312.xml), [PostgreSQL 15](checkpoint-postgres15-full-cp312.xml), [PostgreSQL 16](checkpoint-postgres16-full-cp312.xml), [SDK normal](sdk-normal-cp312.xml), [SDK integration](sdk-integration-cp312.xml), [CLI](cli-full-cp312.xml), [conformance wrapper](checkpoint-conformance-cp312.xml)
- Four-profile product conformance reports and comparisons: [README](product-conformance/README.md)
- Paired build receipts: [3.11](pair-build-cp311.json), [3.12](pair-build-cp312.json), [3.13](pair-build-cp313.json), [3.14](pair-build-cp314.json)
- Native contract JUnit: [3.11](native-contract-cp311.xml), [3.12](native-contract-cp312.xml), [3.13](native-contract-cp313.xml), [3.14](native-contract-cp314.xml)
- Upstream transcript focused JUnit: [3.11](transcript-focused-cp311.xml), [3.12](transcript-focused-cp312.xml), [3.13](transcript-focused-cp313.xml), [3.14](transcript-focused-cp314.xml)
