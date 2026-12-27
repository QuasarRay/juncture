# Transcript message comparison pair

This evidence is for candidate `f8c56633e2d079cd4aa65af2e1bdf6245705ba16` and native source `2f2dbd16cb2cb9ea75cf69b127203951b41a9329`. Their trees are `782fa3cc121d7305aa3d9c6b04c668321e822e0e` and `fbd1a2d929bdbad202de0c18e5849093ac5d3210`. `parity/pair.py inspect` verifies the two-parent link and `Native-Source` trailer. Four interpreter-specific build receipts verify the same pair and each binary digest.

`TranscriptChannel._differs` now delegates to the paired Rust `transcript_differs` operation. Python supplies the existing recorded-copy callback, `getattr`, and `operator.ne`. The native function retains ID mismatch checks, message comparison behavior, ordinary `Exception` handling and propagation of `BaseException` subclasses. The Python method signature and repository tree remain unchanged.

## Results

- Native contract suite: **26 passed** on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10.
- Upstream `test_channels_transcript.py` and `test_pregel_transcript.py`: **370 passed** on each of those four interpreters.
- Full no-service `libs/langgraph/tests`: **3,524 passed, 43 skipped, 354 warnings**, all 58 snapshots passing and zero failures or errors on each of CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10. JUnit reports: [3.11](core-nodocker-cp311.xml), [3.12](core-nodocker-cp312.xml), [3.13](core-nodocker-cp313.xml), [3.14](core-nodocker-cp314.xml).
- Rust formatting and Clippy with warnings denied pass. `cargo test --workspace --all-targets --locked` passes with zero Rust unit tests. `cargo doc --workspace --no-deps --locked` passes with rustdoc warnings denied.
- Candidate static comparison reports zero differences. The native projection audit still reports 900 static differences. The complete Rust source/layout projection is not implemented.

These are focused and no-service core results. Service-enabled core, downstream distribution suites, broader workflow matrix and platform matrix have not been rerun on this pair. Their earlier passing results are recorded under older pair identities and do not close current-pair gates. SDK reconnect programs S013–S014, the isolated Rust-backed extended conformance fixture, CLI Compose deployment workflow and licensed deployment tests remain open.

## Reports

- Native contract JUnit: [3.11](native-contract-cp311.xml), [3.12](native-contract-cp312.xml), [3.13](native-contract-cp313.xml), [3.14](native-contract-cp314.xml)
- Transcript-focused JUnit: [3.11](transcript-focused-cp311.xml), [3.12](transcript-focused-cp312.xml), [3.13](transcript-focused-cp313.xml), [3.14](transcript-focused-cp314.xml)
- Full no-service core JUnit: [3.11](core-nodocker-cp311.xml), [3.12](core-nodocker-cp312.xml), [3.13](core-nodocker-cp313.xml), [3.14](core-nodocker-cp314.xml)
- Paired build receipts: [3.11](pair-build-cp311.json), [3.12](pair-build-cp312.json), [3.13](pair-build-cp313.json), [3.14](pair-build-cp314.json)
