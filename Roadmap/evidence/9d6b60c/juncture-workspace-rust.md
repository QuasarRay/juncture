# Juncture Rust workspace regression

## Source and command

- Juncture source revision: `31ee41c37369a16fe4f33603dfca43bb09694920`.
- Command: `cargo test --workspace --all-features --locked -j 2`.
- Build settings: isolated `CARGO_TARGET_DIR`, `CARGO_PROFILE_DEV_DEBUG=0`, `CARGO_PROFILE_TEST_DEBUG=0`, `CARGO_INCREMENTAL=0`, and `TMPDIR=/dev/shm` to fit the available disk.
- The complete captured output is in `/home/astral/AI/.juncture-parity-work/juncture-workspace-cargo-nodebug-final.log`.

## Result

The workspace command exited with status 0. Across unit and documentation test harnesses, Cargo reported **1,403 passed, 0 failed, and 204 ignored**. Ignored cases remain unexecuted.

This verifies the Juncture Rust workspace at the recorded source revision. It does not establish that the Rust implementation passes the LangGraph Python, SDK, CLI, E2E, integration, or conformance inventories, and it does not change the open native path audit.
