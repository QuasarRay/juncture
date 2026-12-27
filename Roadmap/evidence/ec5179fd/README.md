# Transcript write dispatch pair

This evidence is for candidate `ec5179fd9c531790e8209556bcfd31250415d454` and native source `6070db08d1497f83f4eb1c3bb4c8bc90324413b4`. Their trees are `a19553efa4bdde51e8af6725e05979533499f5bf` and `6c70ba6c26c03e4b52573f5c8b83ec2ab8be0ff4` respectively. Four paired build receipts preserve each artifact digest and interpreter identity.

The candidate routes `TranscriptChannel._written` through the paired Rust `transcript_written` operation. Python still supplies the existing overwrite decoder, list constructor, and identity function so the operation keeps upstream object identity and flattening behavior. The candidate retains the same `transcript.py` path and method signature. `Roadmap/identity.py` reports zero static candidate differences for this revision.

## Results

- Native contract suite: **23 passed** on CPython 3.11, 3.12, 3.13 and 3.14.
- Upstream `test_channels.py`, `test_channels_transcript.py` and `test_pregel_transcript.py`: **409 passed** on each of the same four interpreters.
- Full no-service `libs/langgraph/tests` run on CPython 3.11, 3.12, 3.13 and 3.14: each has **3,524 passed, 43 skipped**, all **58 snapshots passed**, and zero failures or errors. CPython 3.12 used 354 warnings; 3.11, 3.13 and 3.14 used four pytest workers and each reported 358 warnings. The CPython 3.12 run used a fresh environment synchronized from the candidate's pinned `uv.lock` with all groups. Each run used the exact paired artifact for its interpreter.
- Rust formatting, workspace tests, Clippy with warnings denied and the no-dependency documentation build pass for this native source revision. Cargo reports zero Rust unit tests.

The broad service-backed and other distribution suites recorded for the preceding pair `3920568a9618cb3cbe647a03405ce4002cdb0c1c` / `b09ca7762268cd8c46fad602f221d76008a8f067` are historical evidence and are not represented as current-pair runs here. The service-backed core suite, all upstream distribution suites, and reconnect probes still need current-pair reconciliation. Full repository and Rust API identity also remain open; the static native audit last reported about 900 differences.

## Reports

- Full no-service core JUnit reports: [3.11](core-nodocker-cp311.xml), [3.12](core-nodocker-cp312.xml), [3.13](core-nodocker-cp313.xml), [3.14](core-nodocker-cp314.xml)
- Paired build receipts: [3.11](pair-build-cp311.json), [3.12](pair-build-cp312.json), [3.13](pair-build-cp313.json), [3.14](pair-build-cp314.json)
- Native contract JUnit: [3.11](native-contract-cp311.xml), [3.12](native-contract-cp312.xml), [3.13](native-contract-cp313.xml), [3.14](native-contract-cp314.xml)
- Upstream transcript focused JUnit: [3.11](transcript-focused-cp311.xml), [3.12](transcript-focused-cp312.xml), [3.13](transcript-focused-cp313.xml), [3.14](transcript-focused-cp314.xml)
