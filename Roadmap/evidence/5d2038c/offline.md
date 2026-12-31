# Offline matrix and cloud simulator assessment

## Current-pair pytest coverage

Candidate/native pair `5d2038c92b4f903aec87c228e7f16fd4f404d17b` and pinned LangGraph 1.3.6 both pass all **8,976 distinct CPython 3.12 pytest inventory IDs** under the loopback-only socket guard. Each side has 8,972 passes and the same four upstream skips. PostgreSQL 15 and 16 are separate service profiles, bringing physical executions to 9,412 per side. The [package matrix](package-matrices-py312.md) and each linked comparison provide the per-library counts.

The exact pair also passes all **6,028 core LangGraph IDs on CPython 3.11** on both sides: 6,024 passed and the same four upstream skips across 68 files. Its comparison has no inventory, node, outcome, provenance, or offline-network differences. PostgreSQL 16 and Redis 7 ran on an internal-only network; the same-side in-memory API fixture and socket guard recorded zero external requests. See [the CPython 3.11 core evidence](offline-core-py311/README.md).

The 55 SDK integration IDs ran on each side against its isolated, pinned `langgraph dev` server in in-memory mode with four local deterministic graph fixtures. The 784 CLI unit/template IDs ran with the five pinned template HEAD checks answered by the exact offline simulator. No matrix reported a blocked external network request. API, SDK client and distribution origin receipts are included in [SDK integration evidence](sdk-integration-py312/README.md).

## CLI readiness workflow simulator

The current pair passes all **16 service-start workflow rows** (eight on Python 3.11 and eight on Python 3.14) on both candidate and reference. The upstream CLI smoke script and staged configuration run unchanged. The Docker executable is replaced in the child `PATH` by a local Compose protocol simulator. It records the generated Compose input, recognizes the required `up --wait` and `down` transitions, exposes only loopback `GET /ok` with status 200, and verifies teardown. Each receipt records zero external credentials and zero blocked network attempts. The [paired comparison](offline-cli-service-simulator/compare.json) reports 16/16 exact normalized receipt matches. Per-side [Python 3.11](offline-cli-service-simulator/candidate/py311/result.json) and [Python 3.14](offline-cli-service-simulator/candidate/py314/result.json) receipts are linked here; corresponding reference receipts sit beside them. [CLI environment origin receipts](offline-cli-service-simulator/origins/) verify the current same-side `langgraph-cli` wheels and installed RECORDs.

This verifies the exact workflow assertions in W002, W004, W006, W008, W012, W014, W017 and W019 on Python 3.11 and W021, W023, W025, W027, W031, W033, W036 and W038 on Python 3.14. Those checks require successful Compose start, `/ok` 200 and clean stop. They do not assert that a licensed production image starts. The simulator makes that distinction explicit.

## Cloud simulator assessment

The pinned LangGraph workflow and SDK integration cases exercise Docker Compose and the LangGraph Agent Server HTTP/WebSocket surface; they do not call AWS APIs. The project [fakecloud](https://github.com/faiscadev/fakecloud#supported-services) is an AWS emulator, and its own service list includes ECS/ECR. It therefore cannot stand in for LangSmith Cloud's control plane or the Agent Server protocol. LocalStack documents an [ECS service](https://docs.localstack.cloud/aws/services/ecs/) and [ECR service](https://docs.localstack.cloud/aws/services/ecr/), while Moto documents [ECS operations](https://docs.getmoto.org/en/latest/docs/services/ecs.html) and an [ECR mock](https://docs.getmoto.org/en/latest/docs/services/ecr.html). They are reasonable choices for a future test that calls AWS APIs, but they do not match these LangGraph requests.

For current tests, use the actual pinned local in-memory Agent Server for graph, SDK, HTTP and WebSocket assertions, and the narrow loopback Compose simulator for the Docker readiness workflow. Both run offline. Treat AWS simulators as conditional fixtures only when an inventoried test actually uses AWS. Do not treat the `/ok` simulator as proof of the licensed runtime or a hosted deployment.

## Remaining offline work

All pytest inventory IDs are exercised offline on the CPython 3.12 pair, and the current-pair core lane also passes on CPython 3.11. Current-pair core coverage on CPython 3.13 and 3.14, other operating systems, the remaining supplemental scripts and workflows, JavaScript Jest, product and extended conformance, benchmarks, Rust API projection, and other non-pytest rows still need evidence. The 22 CLI image-build W rows are separate from the 16 readiness rows above. Their pinned build inputs must be available locally before an offline run.
