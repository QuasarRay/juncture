# Native transcript change scans

This focused run uses candidate `3920568a9618cb3cbe647a03405ce4002cdb0c1c` and native source `b09ca7762268cd8c46fad602f221d76008a8f067`. The candidate tree is `6f2bdb08c595596c128c07fd058e5bdef6e94b95`; the native tree is `ef02edf5ad242f538ae716e7f22e009b86be267d`. The candidate keeps the 714-path LangGraph layout, and the static API comparator reports zero differences.

`TranscriptChannel._first_change` and `_first_changed_in_place` now delegate their list scans to Rust. Python supplies the existing identity function, built-in `id`, and `_differs` callback, preserving the public method signatures and comparison behavior.

## Checks

- The unchanged upstream `test_channels.py`, `test_channels_transcript.py` and `test_pregel_transcript.py` pass on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10: **409 passed** on each interpreter.
- The native contract suite passes on all four interpreters: **22 passed** on each. Profile assertions observe both Rust entry points from their Python owners.
- The full no-service `langgraph` core suite passes on CPython 3.12.16: **3,524 passed, 43 skipped, 354 warnings**, all 58 snapshots passing, and zero JUnit failures or errors.
- The full service-enabled `langgraph` core suite passes on CPython 3.12.16 with Redis 7, PostgreSQL 16 and the local `langgraph-api==0.20.1` server: **6,024 passed, 4 skipped, 587 warnings**, all 58 snapshots passing, and zero JUnit failures or errors.
- The product checkpoint conformance matrix matches the pinned oracle: **343 callbacks per side** across memory, SQLite, PostgreSQL 15.20 and PostgreSQL 16.16. These are Python saver results, not native execution results.
- Rust formatting, workspace tests, Clippy with warnings denied and the documentation build pass. Cargo reports zero Rust unit tests.
- `parity/pair.py inspect` and receipt verification pass for all four builds. `Roadmap/identity.py` reports zero static candidate differences.
- The native projection audit still has **900 static differences**. Full repository and native API identity remain open.

## Evidence

Each interpreter has a paired build receipt, an upstream channel/Pregel transcript report and a native contract report. The broad CPython 3.12 no-service core report is also included. Build receipts contain the full artifact digest and exact candidate/native identities.

- [Full core service JUnit report](core-service-cp312.xml)
- [Product checkpoint conformance reports](product-conformance/README.md)
