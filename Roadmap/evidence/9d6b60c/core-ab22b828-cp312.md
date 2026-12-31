# Core suite run: pair `ab22b82`, CPython 3.12.16

## Exact input

- Pair commit: `ab22b82871013dbbe6c8448cb42a69d926364006`
- Candidate source/tree: `95d9de1537a553e8dac6b576fce0cab8d3988233` / `a32165e3e7a4bfd9278d7b3cae83e6de6a154bfc`
- Native source/tree: `c1236c28281bfc1a40ffd6fe23eebf1359f60d62` / `512e1b0c266e256057aaefe7096d67a1dc564c6a`
- Native extension SHA-256: `3ea893798202b588bc18962253fb366f3739455d68609e05dd533cefaa90d523`
- The build receipt verifies against the pair objects: [receipt](pair-build-ab22b828-cp312.json).
- Static candidate API and layout comparison: **0 differences**. Native projection: **155 required paths missing, no extra paths, and one workspace membership mismatch**.

## Checks

The paired error formatter smoke check passes. The complete upstream `test_channels.py` file passes **39 tests** with the native extension loaded. See [channel JUnit report](test-channels-native-ab22b-cp312.xml).

The complete no-service `libs/langgraph/tests` run used the clean locked CPython 3.12.16 environment, candidate worktree at the recorded commit, exact paired extension, four pytest workers, `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`:

- **3,524 passed**
- **43 skipped**
- **0 failed**
- **58 snapshots passed**

See [full JUnit report](test-langgraph-core-nodocker-native-cp312-ab22b.xml). The skipped cases are the no-service selection’s upstream service/manual/type-check exclusions; this run does not cover service-backed tests, downstream package suites or other interpreters.

The complete service-enabled `libs/langgraph/tests` selection also passes on CPython 3.12.16 with the paired native extension loaded, PostgreSQL 16.16 and Redis 7 from the managed core service runner, and the local `langgraph dev` API serving `tests/example_app/langgraph.json` as graph `app`:

- **6,024 passed**
- **4 skipped**
- **0 failed**
- **58 snapshots passed**

The run used four pytest workers and took 149.26 seconds. The skips are the upstream manual benchmark, LangSmith Deployment integration, CI-timeout tracing case and type-check-only case. This run covers all 38 collected `test_remote_graph.py` cases as well as the database-backed tests. See [full service JUnit report](test-langgraph-service-native-cp312-ab22b.xml). The two live remote-graph E2E cases also pass in the focused report: [remote graph JUnit](remote-graph-e2e-native-cp312-ab22b.xml).
