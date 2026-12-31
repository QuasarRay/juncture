# LangGraph core unit matrix · CPython 3.11.18 · pair `340afed`

Candidate pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b`; pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Both sides ran all 68 core unit files with the pinned PostgreSQL 16 and Redis services. A local `langgraph dev` server ran the `tests/example_app` fixture required by `test_remote_graph.py`.

| Side | IDs | Passed | Upstream skips | Snapshots | API native mapping |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate | 6,028 | 6,024 | 4 | 58/58 | loaded |
| Reference | 6,028 | 6,024 | 4 | 58/58 | absent |

The [matrix comparison](clean/core-unit-api-compare-py311.json) has no missing or extra files, IDs or nodes, no outcome differences, and no provenance mismatches. The candidate API process snapshot confirms the paired native extension; the reference process maps none.

## Receipts

- [Candidate matrix](core-py311-full/candidate/matrix.json), [reference matrix](core-py311-full/reference/matrix.json), and all per-file reports, logs and events are in the adjacent `core-py311-full` directory.
- [Candidate environment](clean/environment-candidate-cp311.json), [reference environment](clean/environment-reference-cp311.json), [candidate origin and RECORD audit](clean/origin-candidate-cp311.json), and [reference origin and RECORD audit](clean/origin-reference-cp311.json).
- [Candidate native wheel receipt](clean/core-wheel-candidate-cp311.json).
- [Candidate API process snapshot](core-py311-full/candidate/api-process-snapshot.json) and [reference snapshot](core-py311-full/reference/api-process-snapshot.json).

This closes the complete LangGraph core unit lane on CPython 3.11.18 for this pair. It does not close the other library, interpreter, CI workflow, platform, deployment, benchmark or native-layout gates.
