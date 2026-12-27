# Transcript recorded-copy lookup pair

This evidence is for candidate `4788946577c8839667973ad62f21c3f31b095de4` and native source `fa107cd7d52a6ba5177817df14b64131bd53ed37`. Their trees are `b2dd3cac7233642da5bb60f21405553e6c617a0f` and `d9facbea25478649ea213bef6c1ad0184df8442e`. Four paired build receipts preserve each artifact digest and interpreter identity.

`TranscriptChannel._recorded` keeps its upstream Python method and now delegates its identity-keyed lookup to Rust. Python supplies the existing `_copies` dictionary, message, and built-in `id` function. Rust returns the saved message object when present and the original message object when absent. `TranscriptChannel._written` and the transcript scan helpers remain covered by the same native contract suite. Static candidate comparison reports zero differences against the pinned LangGraph source tree.

## Results

- Native contract suite: **24 passed** on CPython 3.11, 3.12, 3.13 and 3.14.
- Upstream `test_channels.py`, `test_channels_transcript.py` and `test_pregel_transcript.py`: **409 passed** on each of the same four interpreters.
- Full no-service `libs/langgraph/tests`: **3,524 passed, 43 skipped, all 58 snapshots passed, zero failures or errors** on each of CPython 3.11, 3.12, 3.13 and 3.14. CPython 3.12 reported 354 warnings; 3.11, 3.13 and 3.14 each reported 358 warnings and ran with four pytest workers.
- Rust format, build, workspace test, Clippy with warnings denied and documentation checks pass. The candidate Python module and native contract file pass Ruff and the candidate package passes `ty check`.

The full service-enabled core suite, downstream distribution suites, SDK reconnect probes, other conformance profiles and full service/platform matrix are still open for this pair. Previous-pair package results remain historical. The native projection audit still reports 900 static differences; full repository and Rust API identity remain incomplete.

## Reports

- Full no-service core JUnit: [3.11](core-nodocker-cp311.xml), [3.12](core-nodocker-cp312.xml), [3.13](core-nodocker-cp313.xml), [3.14](core-nodocker-cp314.xml)
- Paired build receipts: [3.11](pair-build-cp311.json), [3.12](pair-build-cp312.json), [3.13](pair-build-cp313.json), [3.14](pair-build-cp314.json)
- Native contract JUnit: [3.11](native-contract-cp311.xml), [3.12](native-contract-cp312.xml), [3.13](native-contract-cp313.xml), [3.14](native-contract-cp314.xml)
- Upstream transcript focused JUnit: [3.11](transcript-focused-cp311.xml), [3.12](transcript-focused-cp312.xml), [3.13](transcript-focused-cp313.xml), [3.14](transcript-focused-cp314.xml)
