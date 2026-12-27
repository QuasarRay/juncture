# Exact pair evidence: c848657

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Candidate and native input

- Pair commit: `f75340d09fea0beceab7646942b74dc01fed896e`
- Candidate source commit: `c8486571f2ecc1ee239fc607f11a59cbf58c108c`
- Candidate tree: `cefc3b9e16cec9ef7a37b9ab01f2770e9156379c`
- Native source commit: `f06c0c94afb644cf5da4b6874551b206a643ba3d`
- Native source tree: `024cce8dbf9797e0d09bc27a516a3b38f3a2bbd5`

The pair commit preserves the candidate source tree and records the native SHA as both its second parent and `Native-Source` trailer. `parity/pair.py inspect` verified the link. A clean clone selected the pair by full SHA, built the `langgraph` native library with Rust 1.97.0 and CPython 3.12.16, and verified the independent receipt. The clean-clone artifact is [native-cp312-clean-clone.so](native-cp312-clean-clone.so), SHA-256 `d1206487078f3cf6033c1be68de39842eb63186a6b730093a118bfef41da93c8`; its [build receipt](pair-build-cp312-clean-clone.json) records the source trees and toolchain. A negative check changed the receipt digest to the previous artifact digest `952cf40de71b54650d9f726a0bcef9d62f23b70965c57b954356315e03ee2deb`; `pair.py verify` rejected it before use.

## Test results

All Python package suites below ran on CPython 3.12.16. Reports show zero failures and errors.

| Suite | Result | Report |
| --- | ---: | --- |
| `langgraph` core, service-enabled | 6,024 passed, 4 upstream skips; all 58 snapshots passed | [JUnit](test-langgraph-native-cp312.xml) |
| `langgraph-prebuilt` | 461 passed; all 16 snapshots passed | [JUnit](test-prebuilt-native-cp312.xml) |
| `langgraph-checkpoint` with Redis | 303 passed | [JUnit](test-checkpoint-native-cp312.xml) |
| `langgraph-checkpoint-sqlite` with clean-clone payload | 197 passed, no skips | [JUnit](test-checkpoint-sqlite-clean-clone-cp312.xml) |
| `langgraph-checkpoint-postgres` 15.20 with clean-clone payload | 436 passed, no skips | [JUnit](test-checkpoint-postgres-pg15-clean-clone-cp312.xml) |
| `langgraph-checkpoint-postgres` 16.16 with clean-clone payload | 436 passed, no skips | [JUnit](test-checkpoint-postgres-pg16-clean-clone-cp312.xml) |
| Checkpoint conformance package wrapper | 1 passed | [JUnit](test-checkpoint-conformance-native-cp312.xml) |
| `langgraph-cli` unit and template tests | 784 passed | [JUnit](test-cli-native-cp312.xml) |
| `langgraph-sdk` normal lane | 711 passed; 55 integration cases deselected by this lane | [JUnit](test-sdk-py-native-cp312.xml) |
| `langgraph-sdk` local API integration lane | 55 passed | [JUnit](test-sdk-py-integration-native-cp312.xml) |
| Native-backed core subset with clean-clone payload | 131 passed across channels, config, serde, state and utilities | [JUnit](test-core-native-subset-clean-clone-cp312.xml) |
| Rust workspace | 11 passed with `cargo test --workspace --locked` | [Log](cargo-test-workspace.log) |

The SDK integration lane used a local in-memory `langgraph dev` API with the candidate graph fixtures. The CLI unit lane used a temporary `docker-compose --version --short` shim reporting 2.39.0 to satisfy the CLI version check; no Compose deployment was run. The full core, prebuilt, base checkpoint, SDK and CLI reports were first run against the same candidate tree and native source commit using a previously built payload from that same native tree. The focused 131-case core subset and the full SQLite and PostgreSQL suites above were rerun with the clean-clone artifact listed in this receipt.

The product checkpoint conformance `--all` profile matches the pinned oracle for memory, SQLite, PostgreSQL 15 and PostgreSQL 16. The exact reports and callback counts are indexed in [conformance/README.md](conformance/README.md). These product profiles use Python saver adapters; the separate extended Rust-backed fixture remains open.

## Remaining gates

The static Python API declaration comparison has zero differences. The native repository projection still has **901 differences**: 183 required paths are missing, 717 paths are extra and the workspace membership differs. The exact 199-path Rust tree and seven library manifests are not complete, so Roadmap 26.6 remains open and full repository/API parity is not established. See the [identity audit](identity-audit.md).

This evidence is CPython 3.12.16 on Linux. The full cross-interpreter and cross-platform matrix has not been rerun on this exact pair. The licensed production-shaped API stack and CLI Compose deployment were not run in this environment. Supplemental SDK reconnect probes S013 and S014 remain open after timing out against both candidate and pinned upstream. The pinned checkout points `libs/sdk-js` to a separate repository and contains no JavaScript SDK test package.
