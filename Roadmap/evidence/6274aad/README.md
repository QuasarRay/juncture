# Native transcript change scan

This focused run uses candidate `6274aad01f8c4b4f3ccdb9f3bd6694efdf5bf1bd` and native source `6795ac84e797d51684c9db0bde32d7a8c6c658b4`, built for CPython 3.12.16. The candidate tree is `40e8c8f6aaf286c56d5db9542a083a88d2ce781b`; the native tree is `20b205ac2488f5f118e397cf44c978b47c7a6953`. The compiled extension SHA-256 is `2d4b58fd05f819c4a5f79d5e46e07cd62f976e651f29a5b5de81f50c2ccd57cc`.

`TranscriptChannel._first_change` now delegates its position scan, identity checks and equal-copy collection to `_langgraph_native.transcript_first_change`. Python still supplies `operator.is_` and the existing `_differs` callback. This preserves the Python names, signature, comparison policy and return shape while placing the loop in Rust.

## Checks

- The unchanged upstream `test_channels.py`, `test_channels_transcript.py` and `test_pregel_transcript.py` pass: **409 passed**, one warning.
- The native contract suite passes: **21 passed**, one warning. Its added profile assertion observes four calls to `transcript_first_change` from `TranscriptChannel._first_change`.
- The full no-service `langgraph` core suite passes on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10. Each run has **3,524 passed, 43 skipped, 354 warnings**, all 58 snapshots passing, and zero JUnit failures or errors.
- Rust formatting, workspace tests, Clippy with warnings denied and documentation build pass. Cargo reports zero Rust unit tests; behavior is checked by the upstream pytest and native-call profile runs.
- Ruff check and formatting pass for `transcript.py`; `ty check` passes for that file.
- `Roadmap/identity.py` reports zero static candidate differences. `parity/pair.py inspect` and receipt verification pass.
- The native projection audit has **900 remaining static differences**, down from 901. The full native projection and repository identity gates remain open.

## Files

- [Paired build receipt](pair-build-cp312.json)
- [Upstream channel and Pregel transcript JUnit report](transcript-upstream-cp312.xml)
- [Native contract JUnit report](native-contract-cp312.xml)
- [Core no-service CPython 3.11 JUnit](core-nodocker-cp311.xml) · [build receipt](pair-build-cp311.json)
- [Core no-service CPython 3.12 JUnit](core-nodocker-cp312.xml)
- [Core no-service CPython 3.13 JUnit](core-nodocker-cp313.xml) · [build receipt](pair-build-cp313.json)
- [Core no-service CPython 3.14 JUnit](core-nodocker-cp314.xml) · [build receipt](pair-build-cp314.json)

These are focused results for the current pair. Full LangGraph and downstream suite results from the preceding pair are not attributed to this pair.
