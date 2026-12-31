# Prebuilt unit matrix — pair `340afed`

## Scope and pinned inputs

This compares every inventoried `langgraph-prebuilt` unit test on candidate/native pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Both sides ran on CPython 3.12.16 with the role-specific frozen environment and built prebuilt wheel. Installed modules and wheel RECORDs were checked before the service run.

## Results

Both sides collected and passed all **461** exact inventory IDs across ten files, with no skips or failures. The lane used the disposable PostgreSQL 16 and Redis 7 services. The [matrix comparison](clean/prebuilt-unit-compare.json) reports equal file sets, IDs, node IDs, terminal outcomes, and provenance with zero differences.

## Receipts

- Candidate: [matrix](clean/prebuilt-candidate/MATRIX-prebuilt-candidate-py312-unit-3fd4e0cabc9242198d3f38a5f732d3b1.json), [environment](clean/prebuilt-env-candidate.json), [origin audit](clean/prebuilt-origin-candidate.json)
- Reference: [matrix](clean/prebuilt-reference/MATRIX-prebuilt-reference-py312-unit-f2d5ca68f2ad49169f84f74b8965e2c0.json), [environment](clean/prebuilt-env-reference.json), [origin audit](clean/prebuilt-origin-reference.json)
- Per-file event streams and logs are stored beside the matrix receipts.

This closes the prebuilt unit lane for CPython 3.12.16 on this pair. Other Python versions, platform, integration, and native-layout gates remain open.
