# FakeCloud fit review for the pinned LangGraph suite

## Finding

The project at [faiscadev/fakecloud](https://github.com/faiscadev/fakecloud) is a local AWS API emulator. Its documented surface includes ECS and ECR, and it runs as a local service against AWS SDK clients. It is not a LangGraph Cloud control-plane or Agent Server implementation. The project is distributed under AGPL-3.0-or-later; keep that license in view if a future change modifies and redistributes the emulator as a service.

## Contract match against this inventory

The pinned test suite's service-backed paths use PostgreSQL, Redis, a local LangGraph Agent Server HTTP/WebSocket API, and Docker Compose readiness behavior. The repository's CLI tests mention ECR hostnames as strings and assert generated Docker login/tag arguments; they do not call AWS APIs. The one core test named `test_langgraph_cloud_integration` is an upstream skip. The 55 SDK integration tests already run against a local in-memory Agent Server, and the Compose readiness rows have a loopback simulator.

FakeCloud therefore cannot replace the current local Agent Server or Compose simulator. It also adds no value to PostgreSQL/Redis test setup. For a future inventory row that actually sends AWS protocol requests, FakeCloud is a possible local service emulator, subject to pinning a version and mirroring its image/binary in the offline recovery bundle. For LangGraph Cloud protocol checks, use a protocol-specific local fixture derived from the exact request and response contract, then keep the unchanged upstream skip and the local contract test reported separately.

## Current offline evidence

- Core LangGraph unit: [CPython 3.12 matrix](offline-core-py312/README.md).
- Local SDK Agent Server integration: [package matrix evidence](package-py312/README.md), once its candidate/reference receipts are reconciled.
- CLI Compose simulator: existing implementation at `parity/compose_simulator.py`; current exact-pair service rows remain a separate acceptance item.

FakeCloud's service list and license are documented in its [README](https://github.com/faiscadev/fakecloud) and [service parity docs](https://fakecloud.dev/docs/parity).
