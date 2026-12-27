# Transcript fork planning pair

This evidence is for candidate `a54a1363c457242158964c80a4797cb3bb3dc5ae` and native source `bb495d8a884e7907d54e9ae7906a52d1434c7eaa`. Their trees are `948cd318361468ef35898a373b2c65acd83809d1` and `b75631da34bed674a99c747af517c63ab0358c60`. `parity/pair.py inspect` verifies the two-parent link and `Native-Source` trailer. Four interpreter-specific build receipts verify the same pair and each binary digest.

The changed-prefix decision in `TranscriptChannel.update` now delegates to the paired Rust `transcript_fork_plan` operation. The native operation preserves short-circuit order for the changed-prefix and later-entry checks, returns whether to create a transcript ID and whether the stored base moves, and leaves UUID creation and channel mutation in the Python wrapper. The repeated-edit regression confirms that the first change forks once and later edits keep that fork.

## Results

- Native contract suite: **28 passed** on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10.
- Upstream `test_channels_transcript.py` and `test_pregel_transcript.py`: **370 passed** on each of those four interpreters.
- Full no-service `libs/langgraph/tests`: **3,524 passed, 43 skipped, 358 warnings**, all 58 snapshots passing and zero failures or errors on each of CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10. These runs used four pytest workers and a 30-second faulthandler guard; no timeout fired. JUnit reports: [3.11](core-nodocker-cp311-diagnostic.xml), [3.12](core-nodocker-cp312-xdist.xml), [3.13](core-nodocker-cp313-xdist.xml), [3.14](core-nodocker-cp314-xdist.xml). The 3.11 lane's earlier sequential and xdist attempts stalled during executor shutdown; this report is the completed retry.
- Rust formatting and Clippy with warnings denied pass. `cargo test --workspace --all-targets --locked` passes with zero Rust unit tests. `cargo doc --workspace --no-deps --locked` passes with rustdoc warnings denied.
- Candidate static comparison reports zero differences. The native projection audit still reports 900 static differences. The complete Rust source/layout projection is not implemented.

These are focused and no-service core results. Service-enabled core, downstream distribution suites, broader workflow matrix and platform matrix have not been rerun on this pair. Their earlier passing results are recorded under older pair identities and do not close current-pair gates. SDK reconnect programs S013–S014, the isolated Rust-backed extended conformance fixture, CLI Compose deployment workflow and licensed deployment tests remain open.

## Reports

- Native contract JUnit: [3.11](native-contract-cp311.xml), [3.12](native-contract-cp312.xml), [3.13](native-contract-cp313.xml), [3.14](native-contract-cp314.xml)
- Transcript-focused JUnit: [3.11](transcript-focused-cp311.xml), [3.12](transcript-focused-cp312.xml), [3.13](transcript-focused-cp313.xml), [3.14](transcript-focused-cp314.xml)
- Full no-service core JUnit: [3.11](core-nodocker-cp311-diagnostic.xml), [3.12](core-nodocker-cp312-xdist.xml), [3.13](core-nodocker-cp313-xdist.xml), [3.14](core-nodocker-cp314-xdist.xml)
- Paired build receipts: [3.11](pair-build-cp311.json), [3.12](pair-build-cp312.json), [3.13](pair-build-cp313.json), [3.14](pair-build-cp314.json)
