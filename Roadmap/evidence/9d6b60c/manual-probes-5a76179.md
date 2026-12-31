# Current-pair manual probes

Pair `5a761790db6bd27fc1e729a8b98c993bdf62cadc` uses candidate source `e7d38adef3e84fd29f72fc1f7dc4afa5e0e21938` and the pinned LangGraph reference `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## M01 · type checking

With `ty 0.0.95` and CPython 3.12.16, `ty check tests/test_type_checking.py` reports **All checks passed** for candidate and reference. The suite's `test_invoke_with_all_valid_types` remains skipped by its upstream type-check-only marker; this direct static check verifies its calls, including `invoke(None)` and `invoke(Command())`.

The companion narrowing-helper file `tests/test_stream_events_v3.py` reports the same six `invalid-type-arguments` diagnostics on each side, at the same two `StateGraph` declarations. Those are unchanged baseline diagnostics; candidate and reference outputs match exactly. Full outputs and exit codes are in [the M01 receipt](matrix/5a76179-candidate/M01-typecheck-py312.json).

## M02 · nested tracing

The exact skipped `test_nested_tracing` body was run directly on candidate and reference with only its upstream skip marker removed. Both executions fail at the same mocked multipart parse with `JSONDecodeError: Expecting value`; the JUnit comparison matches the one failing ID and outcome. This confirms an upstream baseline failure rather than a candidate-only regression, but does not close the intended trace assertions. See the [candidate report](nested-tracing-5a76179-candidate-py312.xml), [reference report](nested-tracing-5a76179-reference-py312.xml), and [comparison](nested-tracing-5a76179-compare.json).

## M04 · DeltaChannel benchmark

The direct probe ran in the isolated staged core environments with the exact current candidate wheel/native payload and the pinned reference wheel. Each side ran the five upstream frequency configurations at 100 and 500 turns with both `InMemory` and PostgreSQL (`postgres:16`), producing **20 rows**. The D001–D020 inventory reconciliation found one row for every expected saver, scenario and turn count on each side, with no missing, duplicate or extra keys.

The candidate raw results are in [M04 candidate JSON](matrix/5a76179-candidate/M04-candidate-py312.json), the reference results in [M04 reference JSON](matrix/5a76179-candidate/M04-reference-py312.json), and the [D001–D020 comparison receipt](matrix/5a76179-candidate/M04-compare-py312.json). These are local measurements and scenario-coverage evidence, not a controlled performance comparison. The normal pytest item remains skipped with its upstream manual-benchmark marker.

## Python 3.14 remote-graph E2E cases

The two `SKIP_PYTHON_314` remote-graph tests were run on candidate and reference against the local `langgraph-api==0.20.1` fixture. The supplemental runner removes the Python 3.14 skip marker from exactly those two IDs. Both sides pass both tests, and exact JUnit comparison matches **2/2 IDs and outcomes**. The official full-suite reports still retain the upstream skip markers. See [candidate JUnit](remote-graph-e2e-5a76179-candidate-py314.xml), [reference JUnit](remote-graph-e2e-5a76179-reference-py314.xml), and the [comparison receipt](remote-graph-e2e-5a76179-compare.json).

## M03 · licensed deployment

The LangSmith Deployment integration remains blocked: this workspace has no configured deployment endpoint or deployment credentials, and the test requires a licensed deployment fixture. It remains an upstream skipped item and is not counted as a pass.
