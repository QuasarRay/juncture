# SDK unit and API integration matrices — pair `340afed`

## Scope and pinned inputs

These comparisons cover all inventoried `langgraph-sdk` unit and local API integration IDs on candidate/native pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. SDK tests ran on CPython 3.12.16 with the role-specific SDK lock and product wheels. Integration tests ran against a separate role-specific `langgraph dev` API server loaded with the four pinned `agent`, `tools_agent`, `deep_agent`, and `factory_agent` fixtures, plus disposable PostgreSQL 16 and Redis 7 services.

## Results

| Lane | Candidate and reference | Exact comparison |
| --- | ---: | --- |
| SDK unit | 711/711 each across 44 files | [Comparison](clean/sdk-unit-compare.json) |
| SDK local API integration | 55/55 each across 19 files | [Comparison](clean/sdk-integration-compare.json) |

Both comparisons report equal file sets, exact inventory IDs, nodes, terminal outcomes, and provenance, with zero skips, missing tests, extra tests, or outcome differences.

The candidate API process mapped the Juncture native extension; the reference API process mapped no Juncture extension. See the [candidate process snapshot](clean/sdk-worker-candidate-py312.json) and [reference process snapshot](clean/sdk-worker-reference-py312.json). The API runtime used `langgraph-api==0.20.1`, `langchain==1.7.1`, `langchain-core==1.9.8`, and `deepagents==0.7.56` on both roles, with tracing disabled and noop local auth.

## Receipts

### SDK unit

- Candidate: [matrix](clean/sdk-candidate/MATRIX-sdk-py-candidate-py312-unit-49cb7e36842c4ff3b9179a99e0974146.json), [environment](clean/sdk-env-candidate.json), [origin audit](clean/sdk-origin-candidate.json)
- Reference: [matrix](clean/sdk-reference/MATRIX-sdk-py-reference-py312-unit-9671f7f7a0074f0a80c1de8142906a2c.json), [environment](clean/sdk-env-reference.json), [origin audit](clean/sdk-origin-reference.json)

### SDK local API integration

- Candidate: [matrix](clean/sdk-integration-candidate/MATRIX-sdk-py-candidate-py312-integration-36e0dfceee524b7f87ef91ba9b6d1425.json), [API environment](clean/sdk-api-env-candidate.json), [API origin audit](clean/sdk-api-origin-candidate.json), [server log](clean/sdk-api-candidate.err.log)
- Reference: [matrix](clean/sdk-integration-reference/MATRIX-sdk-py-reference-py312-integration-8b4b071ac53745b1a004c36e86c76064.json), [API environment](clean/sdk-api-env-reference.json), [API origin audit](clean/sdk-api-origin-reference.json), [server log](clean/sdk-api-reference.err.log)
- [Process snapshot helper](snapshot-sdk-api-processes.py) and per-file events/logs are retained with the evidence.

This closes both SDK pytest lanes for CPython 3.12.16 on this pair. The unchanged S013/S014 reconnect test bodies also pass through the paired offline fixture adapter on CPython 3.11–3.14; see the [four-interpreter receipt](sdk-reconnect-interpreter-matrix.json) and [SDK program evidence](sdk-programs/README.md). Cross-platform runs, official Compose workflows, and licensed deployment checks remain open.

## CPython 3.13 and 3.14

The SDK unit lane passes all 711 IDs across 44 files on both sides under CPython 3.13.18 and 3.14.10; these package matrix comparisons are included in [the 3.13/3.14 package evidence](package-matrices-py313-py314.md). The local API integration lane also passes all 55 IDs across 19 files on each interpreter and side. Exact comparisons have no file, ID, node, outcome or provenance differences: [CPython 3.13](clean/sdk-integration-compare-py313.json) and [CPython 3.14](clean/sdk-integration-compare-py314.json). Client processes use the listed interpreter. Candidate and reference local API servers use their role-specific CPython 3.12 API environments, matching the API fixture setup used for the CPython 3.11 lane.

Candidate and reference matrices, per-file event streams and server logs are in `clean/sdk-integration-py313-{candidate,reference}-api312/` and `clean/sdk-integration-py314-{candidate,reference}-api312/`. S013/S014 responder-adapter receipts cover CPython 3.11–3.14; the [aggregate comparison](sdk-reconnect-interpreter-matrix.json) confirms the unchanged test-body hash, matching semantics and zero external requests. JS/N-API and deployment gates remain open.

## CPython 3.11.18

The SDK unit lane also passes 711/711 across 44 files; the [comparison](clean/sdk-unit-compare-py311.json) has no differences. The local API integration lane passes 55/55 across 19 files, with no differences in the [comparison](clean/sdk-integration-compare-py311.json). The clients ran under CPython 3.11, with the candidate and reference local API servers running their exact paired wheels in the dependency-complete CPython 3.12 API environments. Candidate and reference matrices, server logs and per-file event streams are in [the candidate](clean/sdk-integration-py311-candidate-api312) and [reference](clean/sdk-integration-py311-reference-api312) evidence directories. The server environment receipts are [candidate](clean/sdk-api-env-candidate.json) and [reference](clean/sdk-api-env-reference.json), and the native-load snapshots are [candidate](clean/sdk-worker-candidate-py312.json) and [reference](clean/sdk-worker-reference-py312.json).

The reproducible local API runner is [run-sdk-integration-py311.ps1](run-sdk-integration-py311.ps1).

This closes the Python SDK unit and local API integration pytest lanes on CPython 3.11–3.14 for this pair. Direct runs with the stock stream-backed responder still time out; the S013/S014 bodies pass with the paired offline responder adapter on all four interpreters, and a separate reconnect/resume probe passes async and sync recovery against the local Agent Server. See [SDK program evidence](sdk-programs/README.md). JS/N-API and licensed deployment gates remain open.
