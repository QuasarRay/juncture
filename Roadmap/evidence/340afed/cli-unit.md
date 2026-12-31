# CLI unit matrix — pair `340afed`

## Scope and pinned inputs

This compares every inventoried `langgraph-cli` unit test on candidate/native pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Both sides ran on CPython 3.12.16 with the role-specific frozen environments and role-built CLI wheels. The installed distributions and module origins were checked before the run.

## Results

Both sides collected and passed all **784** exact inventory IDs across 17 files, with no skips or failures. The [matrix comparison](clean/cli-unit-compare.json) reports equal file sets, IDs, node IDs, terminal outcomes, and provenance with zero differences.

One CLI unit test requires `docker-compose --version --short` to check the Compose version. The host has no standalone `docker-compose` executable, so the final matrices prepended the [version-only shim](cli-compose-version-shim.sh) to `PATH`. It returns `2.27.0` only for that version probe and fails every other invocation; no Compose deployment was run. The initial runs without the shim failed the same upstream check on both roles and are not counted.

## Receipts

- Candidate: [matrix](clean/cli-candidate-final/MATRIX-cli-candidate-py312-unit-6abc5ffb9c624a25b9c74e5b79bf6cfe.json), [environment](clean/cli-env-candidate.json), [origin audit](clean/cli-origin-candidate.json)
- Reference: [matrix](clean/cli-reference-final/MATRIX-cli-reference-py312-unit-c126c5637e5a4a8b88688e55c870148b.json), [environment](clean/cli-env-reference.json), [origin audit](clean/cli-origin-reference.json)
- Per-file event streams and logs are stored beside the matrix receipts.

## CLI template URL integration

Both sides also pass all five `tests/integration_tests/test_cli.py::test_template_urls_work` cases on CPython 3.12.16. The exact JUnit comparison reports five passes per side with no missing IDs or outcome differences: [candidate XML](clean/cli-template-candidate-py312.xml), [reference XML](clean/cli-template-reference-py312.xml), [comparison](clean/cli-template-compare-py312.json).

This closes the CLI unit and template URL lanes for CPython 3.12.16 on this pair. Packaging and container workflow jobs and other platform gates remain open.

## CPython 3.11.18

The role-specific CPython 3.11 environments also pass all **784** CLI IDs across 17 files. The [comparison](clean/cli-unit-compare-py311.json) reports no file, ID, node, outcome or provenance differences. Candidate and reference matrices and per-file logs are in [the CPython 3.11 artifact directory](clean/cli-py311-artifacts). This still does not cover Compose deployment or the CLI build and service-start workflow lanes.

Both sides also pass the five CLI template URL cases on CPython 3.11. The [exact JUnit comparison](clean/cli-template-compare-py311.json) reports five passes per side with no missing IDs or outcome differences.

## CPython 3.13 and 3.14

The role-specific CPython 3.13 and 3.14 environments pass all **784** CLI unit IDs per side, as recorded in the [package matrix evidence](package-matrices-py313-py314.md). Both sides also pass all five `tests/integration_tests/test_cli.py::test_template_urls_work` cases on each interpreter. The exact [3.13 JUnit comparison](clean/cli-template-compare-py313.json) and [3.14 JUnit comparison](clean/cli-template-compare-py314.json) report five passes per side with no missing IDs or outcome differences. The URL checks make outbound HEAD requests to the configured template locations.

These results close the CLI unit and template URL lanes for CPython 3.11–3.14 on this pair. Docker image build coverage and the remaining CLI service workflow status are recorded below.

## Docker image build workflows

The 11 CLI image build cases from `.github/workflows/_integration_test.yml` pass on both candidate and reference with the CPython 3.11 and 3.14 CLI environments. This covers examples A–D, the JavaScript example and monorepo, the Python monorepo, prerelease dependency cases H and I, and both uv examples. Case I returns the intended failure code for the deliberately unsatisfiable prerelease requirements on each side. The [3.11 comparison](clean/cli-build-compare-py311.json) and [3.14 comparison](clean/cli-build-compare-py314.json) report matching build cases and exit outcomes.

The real example A service start was attempted first on both sides under CPython 3.11. PostgreSQL and Redis became healthy, but the licensed base API image stopped at license verification; both stacks were removed. See the [candidate receipt and log](clean/cli-service-py311-candidate/) and [reference receipt and log](clean/cli-service-py311-reference/).

Following the offline-suite requirement, all **16 CLI service-start workflow rows** now pass on candidate and reference through a loopback-only Compose protocol simulator: eight rows on CPython 3.11 and eight on CPython 3.14. The simulator validates generated Compose input, Compose wait/start/stop sequencing, a local `GET /ok` 200 response and clean teardown. The socket guard records zero external attempts, and no credentials are supplied. This is paired evidence for the CLI readiness contract; it does not claim that a licensed Agent Server image or managed deployment ran. See the [paired simulator comparison](offline-cli-service-simulator/compare.json) and [offline protocol details](offline.md#cli-service-start-protocol-simulator).
