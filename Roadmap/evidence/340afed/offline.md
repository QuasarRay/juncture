# Offline test execution and simulator assessment

## Complete CPython 3.12 pinned pytest inventory

The paired offline matrices now account for every one of the **8,976 unique
pytest IDs** in the pinned CPython 3.12 inventory. Candidate and reference
comparisons pass for the core package, SDK unit and local Agent Server
integration, CLI, Redis and SQLite checkpoint packages, checkpoint conformance,
PostgreSQL 15 and 16 profiles, and prebuilt package. The core suite has 6,024
passes and four matching upstream skips on each side; all other inventory IDs
pass on both sides. PostgreSQL 15 and 16 are separate service profiles over the
same 436 inventory IDs, so the second profile is additional coverage, not new
unique IDs. The network guard blocks external egress; local services use
internal-only networks, and fixed reserved-host and template responses use
deterministic local simulations.

- [Coverage receipt for all 8,976 IDs](offline-suite-py312.json)
- [Core matrix comparison](offline-core-py312/compare-first-complete-run.json)
- [SDK unit comparison](offline-sdk-unit-py312/compare.json) and [SDK local API integration comparison](offline-e2e-py312/compare.json)
- [CLI comparison](offline-cli-full-corrected/compare.json)
- [Redis checkpoint comparison](offline-packages-py312/checkpoint/compare.json), [SQLite comparison](offline-packages-py312/checkpoint-sqlite/compare.json), and [conformance wrapper comparison](offline-packages-py312/checkpoint-conformance/compare.json)
- [PostgreSQL 15 comparison](offline-packages-py312/checkpoint-postgres/postgres15/compare.json) and [PostgreSQL 16 comparison](offline-packages-py312/checkpoint-postgres/postgres16/compare.json)
- [Prebuilt package comparison](offline-packages-py312/prebuilt/compare.json)

## Core unit lane

On the pinned pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b`, the complete
LangGraph core unit inventory ran on CPython 3.12.16 with the offline network
guard enabled for both candidate and reference. Each side collected all 6,028
expected nodes across 68 files: 6,024 passed, four upstream cases skipped, and
no failures. The four unchanged upstream skips are the manual benchmark,
licensed deployment integration, CI-timeout tracing case and type-check-only
case.

The first complete candidate run did attempt DNS for the optional Supabase
analytics endpoint; the network guard denied it before any connection. Every
pytest file receipt was clean, and all test nodes passed or had the same
upstream skip. The reference worker recorded no blocked attempts. The local
API server and disposable PostgreSQL 16 and Redis 7 containers used cached
images on an internal-only Docker network with loopback relays.
`parity/resources.py` uses `docker run --pull never` so a missing image fails
locally instead of starting an implicit pull.

A later worker-cleanup diagnostic disabled analytics and recorded zero
blocked API-worker attempts, but that rerun used port 2025 while the two
remote-graph test cases use the default port 2024. Those two cases therefore
failed to connect. That diagnostic is retained but is not counted as a
complete passing matrix. It does not change the first complete run's result.

- [Candidate complete offline matrix](offline-core-py312/candidate/artifacts/MATRIX-langgraph-candidate-py312-unit-b0bead5fb7ca403fbaf1ac742b838321.json)
- [Reference complete offline matrix](offline-core-py312/reference/artifacts/MATRIX-langgraph-reference-py312-unit-1bb52640fa2b4980a64ab06c29d04ba8.json)
- [Paired comparison of the complete matrices](offline-core-py312/compare-first-complete-run.json)
- [Clean-worker diagnostic matrix with the port mismatch](offline-core-py312/candidate/artifacts/MATRIX-langgraph-candidate-py312-unit-bfe0e3d3e659406f979298c20f8ac4b0.json)
- [Clean-worker diagnostic API network evidence](offline-core-py312/candidate/api-server-offline-network.json)
- [First candidate run's denied analytics DNS attempt](offline-core-py312/candidate/api-server-offline-network-telemetry-blocked-first-run.json)
- [Reference API worker network evidence](offline-core-py312/reference/api-server-offline-network.json)
- [Candidate and reference service receipts](offline-core-py312/candidate/service-containers.json), [reference](offline-core-py312/reference/service-containers.json)
- [Reusable offline runner](run-offline-core-matrix.py)

## SDK local Agent Server integration lane

All 55 SDK integration IDs across 19 files pass against the pinned local
four-graph Agent Server fixture on both sides. The offline guard records zero
blocked external attempts for either API worker. The exact matrix comparison
has no ID, node, outcome, provenance or offline-evidence differences. This
exercises the local run, streaming, thread, assistant, store, subgraph and
RemoteGraph v3 contracts without hosted credentials.

- [Candidate integration matrix](offline-e2e-py312/candidate/result.json)
- [Reference integration matrix](offline-e2e-py312/reference/result.json)
- [Paired matrix comparison](offline-e2e-py312/compare.json)
- [Candidate and reference API worker network evidence](offline-e2e-py312/candidate/api-server-offline-network.json), [reference](offline-e2e-py312/reference/api-server-offline-network.json)
- [Reusable runner](run-offline-core-matrix.py)

## SDK unit lane

All 711 SDK unit IDs across 44 files pass on both sides under the offline
guard. The paired matrix comparison has no file, ID, node, outcome,
provenance or network-evidence differences. Two upstream streaming files use
`http://test` as an intentionally unreachable fixture hostname; the offline
guard now returns a deterministic local NXDOMAIN result and records that
simulation. The earlier receipts that treated this reserved placeholder as a
blocked attempt remain in the artifact directory for history and are not the
accepted final matrix.

- [Candidate SDK unit matrix](offline-sdk-unit-py312/candidate/artifacts/MATRIX-sdk-py-candidate-py312-unit-c1242522710e4298a83e2ec224d494a9.json)
- [Reference SDK unit matrix](offline-sdk-unit-py312/reference/artifacts/MATRIX-sdk-py-reference-py312-unit-136f759f029c431fb287ed5d1945a1ad.json)
- [Paired SDK unit comparison](offline-sdk-unit-py312/compare.json)
- [Offline guard regression test](../../../parity/tests/test_offline.py)

## Checkpoint conformance wrapper

The upstream checkpoint-conformance pytest wrapper passes 1/1 IDs on both
sides under the offline guard. Its complete matrix comparison has no file,
ID, node, outcome, provenance or network-evidence differences. This wrapper
only validates the upstream memory-saver pytest integration; it does not close
the separate product capability matrix or Rust-backed extended fixture.

- [Candidate conformance matrix](offline-packages-py312/checkpoint-conformance/candidate/result.json)
- [Reference conformance matrix](offline-packages-py312/checkpoint-conformance/reference/result.json)
- [Paired conformance comparison](offline-packages-py312/checkpoint-conformance/compare.json)
- [Offline package runner](run-offline-package-matrix.py)

## Checkpoint SQLite unit lane

The full SQLite checkpoint unit inventory passes 197/197 IDs across ten files
on both sides with the offline guard enabled. Its paired comparison has no
file, ID, node, outcome, provenance or offline-evidence differences. SQLite
uses the local test database and needs no external service container.

- [Candidate SQLite matrix](offline-packages-py312/checkpoint-sqlite/candidate/artifacts/MATRIX-checkpoint-sqlite-candidate-py312-unit-04adcca6ae954c5f91f647782c061288.json)
- [Reference SQLite matrix](offline-packages-py312/checkpoint-sqlite/reference/artifacts/MATRIX-checkpoint-sqlite-reference-py312-unit-1af041789ce04f63a06bc1dbba99df46.json)
- [Paired SQLite comparison](offline-packages-py312/checkpoint-sqlite/compare.json)

## Redis checkpoint unit lane

All 303 checkpoint unit IDs across five files pass on both sides with the
offline guard and a disposable Redis 7 container on an internal-only network.
The paired comparison has no file, ID, node, outcome, provenance or
offline-evidence differences. Tests that deliberately connect to the reserved
`nonexistent` hostname receive a local NXDOMAIN simulation; no external DNS
query is sent. The run receipt includes service startup and cleanup evidence.

- [Candidate checkpoint matrix](offline-packages-py312/checkpoint/candidate/artifacts/MATRIX-checkpoint-candidate-py312-unit-22753e54361645af94c7f7ea2592a08c.json)
- [Reference checkpoint matrix](offline-packages-py312/checkpoint/reference/artifacts/MATRIX-checkpoint-reference-py312-unit-cb5ed99b15db4ad0b5fae267bb8fcb42.json)
- [Paired checkpoint comparison](offline-packages-py312/checkpoint/compare.json)
- [Candidate and reference service receipts](offline-packages-py312/checkpoint/candidate/service-containers.json), [reference](offline-packages-py312/checkpoint/reference/service-containers.json)
- [Service cleanup receipts](offline-packages-py312/checkpoint/candidate/service-cleanup.json), [reference](offline-packages-py312/checkpoint/reference/service-cleanup.json)

## PostgreSQL 15 checkpoint unit lane

The PostgreSQL checkpoint package passes all 436 IDs across eight files on
both sides against local PostgreSQL 15 and PostgreSQL 16. Each paired
comparison reports no file, ID, node, outcome, provenance or offline-evidence
differences. The two profiles use the same inventory IDs.

- [Candidate PostgreSQL 15 matrix](offline-packages-py312/checkpoint-postgres/postgres15/candidate/artifacts/MATRIX-checkpoint-postgres-candidate-py312-unit-c4db2249f22f460ca99aa625d7a420f7.json)
- [Reference PostgreSQL 15 matrix](offline-packages-py312/checkpoint-postgres/postgres15/reference/artifacts/MATRIX-checkpoint-postgres-reference-py312-unit-e205bc3227a24a84a8cfdc8e2fcb1b59.json)
- [Paired PostgreSQL 15 comparison](offline-packages-py312/checkpoint-postgres/postgres15/compare.json)
- [Candidate and reference service receipts](offline-packages-py312/checkpoint-postgres/postgres15/candidate/service-containers.json), [reference](offline-packages-py312/checkpoint-postgres/postgres15/reference/service-containers.json)
- [Service cleanup receipts](offline-packages-py312/checkpoint-postgres/postgres15/candidate/service-cleanup.json), [reference](offline-packages-py312/checkpoint-postgres/postgres15/reference/service-cleanup.json)

- [Candidate PostgreSQL 16 matrix](offline-packages-py312/checkpoint-postgres/postgres16/candidate/artifacts/MATRIX-checkpoint-postgres-candidate-py312-unit-3abf4918ddd04a8e9630fe261ad4c539.json)
- [Reference PostgreSQL 16 matrix](offline-packages-py312/checkpoint-postgres/postgres16/reference/artifacts/MATRIX-checkpoint-postgres-reference-py312-unit-374da11226aa43e887512643879315e2.json)
- [Paired PostgreSQL 16 comparison](offline-packages-py312/checkpoint-postgres/postgres16/compare.json)
- [Candidate and reference PostgreSQL 16 service receipts](offline-packages-py312/checkpoint-postgres/postgres16/candidate/service-containers.json), [reference](offline-packages-py312/checkpoint-postgres/postgres16/reference/service-containers.json)
- [PostgreSQL 16 service cleanup receipts](offline-packages-py312/checkpoint-postgres/postgres16/candidate/service-cleanup.json), [reference](offline-packages-py312/checkpoint-postgres/postgres16/reference/service-cleanup.json)

## Prebuilt package unit lane

All 461 prebuilt package IDs across ten files pass on both sides with local
PostgreSQL 16 and Redis 7 under the offline guard. The comparison has no file,
ID, node, outcome, provenance or offline-evidence differences. Both service
containers and the internal network are removed after the run.

- [Candidate prebuilt matrix](offline-packages-py312/prebuilt/candidate/artifacts/MATRIX-prebuilt-candidate-py312-unit-c72245b08435460ca9ba13da91d2eaf0.json)
- [Reference prebuilt matrix](offline-packages-py312/prebuilt/reference/artifacts/MATRIX-prebuilt-reference-py312-unit-9afe5e088f294e6389c4bd8d01dc3c7c.json)
- [Paired prebuilt comparison](offline-packages-py312/prebuilt/compare.json)
- [Candidate and reference service receipts](offline-packages-py312/prebuilt/candidate/service-containers.json), [reference](offline-packages-py312/prebuilt/reference/service-containers.json)
- [Service cleanup receipts](offline-packages-py312/prebuilt/candidate/service-cleanup.json), [reference](offline-packages-py312/prebuilt/reference/service-cleanup.json)

The manually skipped `test_langgraph_cloud_integration` was invoked against
the local server as a diagnostic. Both sides reached the local graph and then
failed identically because the unchanged test asks `RemoteGraph` for the
unsupported v2 event stream as an async iterator. This is recorded as a
matched upstream stale-contract failure. The adapted local contract probe maps
that call to supported `RemoteGraph.astream(version="v2")` and creates the
second thread before calling `update_state`. Invoke, stream, state,
history and graph retrieval then pass on candidate and reference for CPython
3.11–3.14 with zero external attempts and one matching upstream test-file hash.
This is local Agent Server protocol evidence, not a pass for the unchanged
skipped test or a hosted deployment. See the [original paired diagnostic](offline-remote-probe/compare.json),
[CPython 3.12 local contract comparison](offline-remote-probe-local-contract/compare.json),
and [four-interpreter local contract matrix](offline-remote-contract-interpreter-matrix.json).

## Manual benchmark M04

The unchanged `test_delta_channel_benchmark.py` body ran on candidate and
reference under the loopback-only offline socket guard. Each side used a fresh
PostgreSQL 16 fixture through `parity.resources`; all 20 rows cover five
frequency scenarios at 100 and 500 turns with memory and PostgreSQL. Both
receipts have the same upstream source hash and an empty blocked-attempt list.
This direct companion does not change the upstream pytest skip for P1963.

- [Candidate offline receipt](M04-candidate-py312-offline.json)
- [Reference offline receipt](M04-reference-py312-offline.json)
- [Paired 20-row comparison](offline-delta-benchmark-compare-py312.json)

## CLI unit matrix and template URL simulation

All 784 CLI unit and integration test nodes across 17 files pass on both sides
under the offline guard, with no comparison differences. The host has no
Compose plugin, so one unit test's capability probe sees a temporary
`docker-compose --version --short` shim that reports version 2.27.0. The shim
rejects all other commands and starts no containers; it models only the
version query made by this unit test. This is not Compose deployment evidence.

- [Candidate CLI matrix](offline-cli-full-corrected/candidate/artifacts/MATRIX-cli-candidate-py312-unit-ecb20634b4eb4a9ab56ff9ee9d813d86.json)
- [Reference CLI matrix](offline-cli-full-corrected/reference/artifacts/MATRIX-cli-reference-py312-unit-a83cc7bd185a44129d3b53eccd5dc115.json)
- [Paired CLI matrix comparison](offline-cli-full-corrected/compare.json)
- [Runner changes and regression checks](../../../parity/run.py)

The five upstream template URL tests are unchanged. The parity pytest plugin
answers their exact pinned `requests.head` calls with a local synthetic 302
response and records the URL, method and status. Candidate and reference each
pass all five cases, report zero blocked network attempts, and record the same
five simulated requests.

- [Candidate template receipt](offline-cli-template-final/FILE-cli-tests_integration_tests_test_cli.py-candidate-py312-d2363aa84df04a6ea098ead50b13bbe4.json)
- [Reference template receipt](offline-cli-template-final/FILE-cli-tests_integration_tests_test_cli.py-reference-py312-7192612bba864624b934c369c9defc94.json)
- [Network response evidence](offline-cli-template-final/FILE-cli-tests_integration_tests_test_cli.py-candidate-py312-d2363aa84df04a6ea098ead50b13bbe4.offline-network.json)

## CLI template URL simulation

The five upstream template URL tests are unchanged. The parity pytest plugin
answers their exact pinned `requests.head` calls with a local synthetic 302
response and records the URL, method and status. Candidate and reference each
pass all five cases, report zero blocked network attempts, and record the same
five simulated requests.

- [Candidate receipt](offline-cli-template-final/FILE-cli-tests_integration_tests_test_cli.py-candidate-py312-d2363aa84df04a6ea098ead50b13bbe4.json)
- [Reference receipt](offline-cli-template-final/FILE-cli-tests_integration_tests_test_cli.py-reference-py312-7192612bba864624b934c369c9defc94.json)
- [Network response evidence](offline-cli-template-final/FILE-cli-tests_integration_tests_test_cli.py-candidate-py312-d2363aa84df04a6ea098ead50b13bbe4.offline-network.json)

## CLI service-start protocol simulator

All 16 CLI service-start workflow rows (eight examples on CPython 3.11 and
the same eight on CPython 3.14) pass on both candidate and reference through
a loopback-only Compose protocol simulator. It reports Docker capability
discovery, accepts the exact generated Compose input, waits for a local
`GET /ok` response with status 200, then verifies `compose down` closes the
loopback service. The socket guard records zero external attempts and no
LangSmith or Cloud credential is set. This validates CLI readiness and cleanup
contracts without claiming that the licensed `langgraph-api` image or a
managed deployment was started.

- [Paired 16-row service-start comparison](offline-cli-service-simulator/compare.json)
- [Reusable smoke runner](run-offline-cli-service-smoke.py)
- [Loopback Compose simulator](../../../parity/compose_simulator.py)
- [Candidate CPython 3.11 matrix](offline-cli-service-simulator/candidate/py311/result.json), [reference](offline-cli-service-simulator/reference/py311/result.json)
- [Candidate CPython 3.14 matrix](offline-cli-service-simulator/candidate/py314/result.json), [reference](offline-cli-service-simulator/reference/py314/result.json)

## Cloud simulator assessment and remaining work

[fakecloud](https://github.com/faiscadev/fakecloud) is a local AWS emulator.
Its [service index](https://fakecloud.dev/docs/services/) lists ECR and ECS;
the [ECR documentation](https://fakecloud.dev/docs/services/ecr/) covers a local
OCI registry, and the [ECS documentation](https://fakecloud.dev/docs/services/ecs/)
covers task and service APIs with container-backed execution. This can support
AWS registry and task-control tests when the product calls those AWS endpoints.
[LocalStack](https://docs.localstack.cloud/aws/getting-started/)
also provides a local AWS service environment and documents an
[ECS/ECR container workflow](https://docs.localstack.cloud/aws/tutorials/ecs-ecr-container-app/).
[Moto](https://docs.getmoto.org/en/stable/) mocks AWS services for tests.
These are candidates for the AWS infrastructure calls in a build/deployment
test, with LocalStack offering a close integration-style fit and Moto a
lighter in-process mock. A scan of the pinned Python package and test trees
found ECR hostnames used as deploy-test data, but no `boto3` or `botocore`
client path. The current CLI deployment flow uses LangSmith APIs, so fakecloud
would not answer its hosted control-plane requests. It also does not implement
the licensed runtime image or Agent Server run and streaming protocol. The
official [LangSmith control-plane description](https://docs.langchain.com/langsmith/control-plane)
and [data-plane description](https://docs.langchain.com/langsmith/data-plane)
make those separate contracts explicit.
The official [LangSmith deployment overview](https://docs.langchain.com/langsmith/deploy-overview)
distinguishes the control plane from the Agent Server data plane; an AWS
emulator alone cannot reproduce those LangGraph-specific contracts or clear
the upstream credential/license gates.

For core graph and SDK API behavior, use the local pinned `langgraph dev`
server, as exercised by the offline matrices above. For cloud-only
control-plane calls, the next appropriate offline path is an explicit local
HTTP/WebSocket protocol fixture built from the pinned test's exact requests,
responses, headers, and state transitions. Pair each request/response contract
against candidate and reference and retain the original upstream assertions.
Do not treat such a fixture as proof of the licensed runtime image or a real
managed deployment. The upstream
[integration workflow](https://github.com/langchain-ai/langgraph/blob/main/.github/workflows/_integration_test.yml)
confirms that its hosted API integration job is credential-gated. A manual
local-server diagnostic of the skipped cloud integration test also exposes a
matched upstream stale v2 stream call, recorded above; it must be understood
before choosing a simulator contract for that case.

The CPython 3.12 core package inventory is complete under the offline guard,
and the 16 CLI Compose readiness rows pass through the paired local simulator.
The SDK reconnect/resume probe, S013/S014 test bodies, and adapted local
RemoteGraph contract pass on both sides for CPython 3.11–3.14 with zero
external requests. Remaining work includes the full cross-interpreter and
cross-platform suite, licensed managed deployment, independent Rust-backed
extended conformance, distributed jobs, and repository-layout parity. The
local simulator models the recorded readiness and Agent Server contracts; it
cannot establish licensed runtime or managed deployment parity.

The manually skipped nested LangSmith tracing body also passes on both sides
for CPython 3.11–3.14 through a local multipart request simulator, preserving
the original dotted-order, parent-ID and common-trace assertions. See the
[four-interpreter trace matrix](offline-nested-tracing-interpreter-matrix.json).
