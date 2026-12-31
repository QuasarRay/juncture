# Rust verification: 9d6b60c

The native source commit is `56d34fe7ffe7892267fcf5a33b76190866859e8c`.

- `cargo fmt --all -- --check`: passed.
- `cargo test --workspace --all-targets --locked --offline`: **14 passed, 0 failed**.
- `cargo clippy --workspace --all-targets --locked --offline -- -D warnings`: passed.

The new identity test is `typing::tests::missing_check_uses_identity_for_values_and_unserializable_objects`. It checks sentinel identity against `None`, `False`, zero, bytes, a non-serializable object and a custom equality implementation, and confirms the borrowed value is not retained.
