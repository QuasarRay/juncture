# Transcript put acknowledgement pair

This evidence is for candidate `d99830b186e5e8b108c45a51324cced2e1aefbed` and native source `8f7ada4083b0e1570a7c08c2b40f8035e0ae1b9a`. Their trees are `b4822771ed427187568d96023b81c335a280d196` and `f6ee4d200e42e233e5a06b51f6d9a45dcf03bcf6`. `parity/pair.py inspect` verifies the two-parent link and `Native-Source` trailer. Four interpreter-specific build receipts verify the same pair and each binary digest.

`TranscriptChannel.after_put` now delegates to the paired Rust `transcript_after_put` operation. The native operation requires the pointer to match the channel's current transcript ID and log head, raises the same `ValueError` for a stale pointer, advances the saved ID and base, and clears later-entry state only when the transcript ID changes. The Python method signature and repository tree remain unchanged.

## Results

- Native contract suite: **27 passed** on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10.
- Upstream `test_channels_transcript.py` and `test_pregel_transcript.py`: **370 passed** on each of those four interpreters. This includes both parameterized stale-pointer checks and delayed-put snapshot behavior.
- Full no-service `libs/langgraph/tests`: **3,524 passed, 43 skipped, 354 warnings**, all 58 snapshots passing and zero failures or errors on each of CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10. JUnit reports: [3.11](core-nodocker-cp311.xml), [3.12](core-nodocker-cp312.xml), [3.13](core-nodocker-cp313.xml), [3.14](core-nodocker-cp314.xml).
- Rust formatting and Clippy with warnings denied pass. `cargo test --workspace --all-targets --locked` passes with zero Rust unit tests. `cargo doc --workspace --no-deps --locked` passes with rustdoc warnings denied.
- Candidate static comparison reports zero differences. The native projection audit still reports 900 static differences. The complete Rust source/layout projection is not implemented.

These are focused and no-service core results. Service-enabled core, downstream distribution suites, broader workflow matrix and platform matrix have not been rerun on this pair. Their earlier passing results are recorded under older pair identities and do not close current-pair gates. SDK reconnect programs S013–S014, the isolated Rust-backed extended conformance fixture, CLI Compose deployment workflow and licensed deployment tests remain open.

## Reports

- Native contract JUnit: [3.11](native-contract-cp311.xml), [3.12](native-contract-cp312.xml), [3.13](native-contract-cp313.xml), [3.14](native-contract-cp314.xml)
- Transcript-focused JUnit: [3.11](transcript-focused-cp311.xml), [3.12](transcript-focused-cp312.xml), [3.13](transcript-focused-cp313.xml), [3.14](transcript-focused-cp314.xml)
- Full no-service core JUnit: [3.11](core-nodocker-cp311.xml), [3.12](core-nodocker-cp312.xml), [3.13](core-nodocker-cp313.xml), [3.14](core-nodocker-cp314.xml)
- Paired build receipts: [3.11](pair-build-cp311.json), [3.12](pair-build-cp312.json), [3.13](pair-build-cp313.json), [3.14](pair-build-cp314.json)
