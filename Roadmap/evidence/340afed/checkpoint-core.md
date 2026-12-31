# Checkpoint unit matrix — pair `340afed`

## Scope and pinned inputs

This compares every inventoried `langgraph-checkpoint` unit test on candidate/native pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` and pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Both sides ran on CPython 3.12.16 with the role-specific clean environments audited in [environment isolation](environment-isolation.md). The suite used the disposable Redis service managed by the parity runner.

## Results

Both sides collected and passed all **303** exact inventory IDs across five files, with zero skips, failures, missing or extra IDs, node mismatches, outcome differences, or provenance mismatches. The [matrix comparison](clean/checkpoint-unit-compare.json) records the complete reconciliation.

## Receipts and limits

- [Candidate matrix receipt](clean/checkpoint-candidate/MATRIX-checkpoint-candidate-py312-unit-e5936fe8ee264f02a06625ae1d542c93.json)
- [Reference matrix receipt](clean/checkpoint-reference/MATRIX-checkpoint-reference-py312-unit-f5da7d30b89b4b5886c3dd3e3a54bf0b.json)
- [Clean run index and environment audits](clean/README.md#checkpoint-package-unit-lane)
- [Environment isolation and import origins](environment-isolation.md)

This closes the checkpoint package unit lane for CPython 3.12.16 on this pair. It does not close other package, integration, interpreter, platform, or native-layout gates.
