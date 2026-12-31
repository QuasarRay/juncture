# Roadmap 00.8: exact whole-file selection

`parity/run.py --library langgraph --file tests/test_channels.py` stages the selected pinned side and runs every test item from that exact file. The file runner resolves the complete expected node set from `Roadmap/inventory/pytest.tsv` for the requested interpreter and lane. It fails on missing, duplicate or unlisted collected nodes, missing or duplicate terminal events, unexpected terminal nodes, an unsuccessful test session or a non-accepting test result. Event logs, framework logs and JSON receipts are stored outside both source checkouts.

## Paired acceptance run

On CPython 3.11.18, both the pinned reference and candidate passed all **39** inventoried cases in `tests/test_channels.py`. Each side collected and reported one terminal result for every expected node. Their node sets and per-node terminal outcomes match. The [comparison receipt](test-channels-py311-comparison.json) links the [candidate receipt](FILE-langgraph-tests_test_channels.py-candidate-py311-4e32141a480d49eaab4696d5013873c3.json) and [reference receipt](FILE-langgraph-tests_test_channels.py-reference-py311-0f3316358c7e488e80c3aecdc6a05b25.json); each receipt links its event JSONL and scrubbed pytest log.

Reference wheels were built from the pinned source and checked in the [reference wheel receipt](../../side-wheels/reference/install-cp311.json) and [origin report](../../side-wheels/reference/origin.json). Candidate wheel provenance is recorded in the [candidate wheel receipt](../../side-wheels/install-cp311.json) and [origin report](../../side-wheels/origin.json).

After adding explicit lane filtering, the [unit-lane comparison receipt](lane-unit/comparison.json) independently verifies the same 39 nodes and outcomes on both sides. The first lane attempt stopped before collection because strict marker mode did not know `integration`; that setup failure is preserved in [diagnostics](lane-unit/setup-diagnostics/strict-marker-unregistered/). The selector plugin now registers the shared lane marker, and subprocess regressions exercise both `not integration` and `integration` selection.

## Reproduce

```bash
python parity/run.py --side reference --python 3.11 \
  --environment /path/to/roadmap-00_3-reference-langgraph-cp311 \
  --library langgraph --file tests/test_channels.py \
  --artifacts Roadmap/evidence/9d6b60c/file-runs/retry \
  --work-root /path/to/external/juncture-parity-work

python parity/run.py --side candidate --python 3.11 \
  --environment /path/to/roadmap-00_3-candidate-langgraph-cp311 \
  --library langgraph --file tests/test_channels.py \
  --artifacts Roadmap/evidence/9d6b60c/file-runs/retry \
  --work-root /path/to/external/juncture-parity-work
```

This verifies the first paired complete file. It does not complete the per-library, interpreter and unit/integration lane matrix, or the full four-interpreter reference collection comparison. Those remain open under 00.8.
