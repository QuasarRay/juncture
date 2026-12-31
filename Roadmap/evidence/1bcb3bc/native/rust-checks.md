# Rust checks for native source `39c8ffb`

All commands ran in `/home/astral/AI/.worktrees/juncture-task-status-native` against the immutable paired native commit.

| Command | Result |
| --- | --- |
| `cargo fmt --all -- --check` | Pass |
| `cargo test --offline --locked -p langgraph-checkpoint --all-targets` | 3 passed, 0 failed |
| `cargo clippy --offline --locked -p langgraph-checkpoint --all-targets -- -D warnings` | Pass |
| `cargo doc --offline --no-deps --locked -p langgraph-checkpoint` | Pass |

The three tests are the two existing UUIDv6 field tests and the new `cache::base::tests::base_cache_contract_is_exported_at_its_upstream_path` test. Cargo used the locked dependencies without network access.
