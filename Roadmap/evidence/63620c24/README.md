# Transcript recording pair

This evidence is for candidate `63620c243cf10b1d6a7efec63857d0a30931fed8` and native source `ef36a856b6e128d16267bbc457f8d66eb5488118`. Their trees are `5957751e5ea3150f74c633782245e3a322a29e51` and `4b35859e095c24def9a2c2efae6a951304c1d3d2`. `parity/pair.py inspect` verifies the two-parent link and `Native-Source` trailer. `Roadmap/identity.py` reports zero static candidate differences; the native projection still has 900 static differences.

`TranscriptChannel._record` retains its Python signature and calls the new native `transcript_record` operation. The native implementation stages the next log and copy-index entries, keeps saved copies for carried messages, transfers the saved copy for equal resent messages, and deep-copies messages written again. It applies the copy-index changes after callbacks complete. The Python wrapper passes its existing `_recorded`, `deepcopy`, and `id` callbacks.

## Results

- Native contract suite: **25 passed** on CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10.
- Upstream `test_channels_transcript.py` and `test_pregel_transcript.py`: **370 passed** on each of those four interpreters.
- Full no-service `libs/langgraph/tests`: **3,524 passed, 43 skipped, 354 warnings**, all 58 snapshots passing and zero failures or errors on each of CPython 3.11.18, 3.12.16, 3.13.18 and 3.14.10. JUnit records 3,567 outcomes because the `NO_DOCKER=true` run skips the remote-graph module at collection and 42 collected tests are skipped.
- Rust formatting and Clippy with warnings denied pass. `cargo test --workspace --all-targets --locked` passes with zero Rust unit tests. `cargo doc --workspace --no-deps --locked` passes with rustdoc warnings denied.

The CPython 3.11 full-core lane had two transient stalls during early attempts. A complete retry passed, and the final JUnit-report run also passed. The two transcript-focused modules and the native-contract suite pass separately on all four interpreters.

The service-enabled core, downstream distribution suites, broader workflow matrix and platform matrix have not yet been rerun on this pair. Their earlier passing results are recorded under older pair identities and do not close current-pair gates. SDK reconnect programs S013–S014, the isolated Rust-backed extended conformance fixture, CLI Compose deployment workflow and licensed deployment tests remain open. The native source/layout projection is incomplete.

## Reports

- Native contract JUnit: [3.11](native-contract-cp311.xml), [3.12](native-contract-cp312.xml), [3.13](native-contract-cp313.xml), [3.14](native-contract-cp314.xml)
- Transcript-focused JUnit: [3.11](transcript-focused-cp311.xml), [3.12](transcript-focused-cp312.xml), [3.13](transcript-focused-cp313.xml), [3.14](transcript-focused-cp314.xml)
- Full no-service core JUnit: [3.11](core-nodocker-cp311.xml), [3.12](core-nodocker-cp312.xml), [3.13](core-nodocker-cp313.xml), [3.14](core-nodocker-cp314.xml)
- Paired build receipts: [3.11](native-cp311.json), [3.12](native-cp312.json), [3.13](native-cp313.json), [3.14](native-cp314.json)
