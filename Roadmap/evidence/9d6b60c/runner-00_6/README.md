# Roadmap 00.6: one exact pytest assignment

`parity/run.py` reads `Roadmap/inventory/pytest.tsv` with the tab-delimited CSV reader, validates the requested ID and interpreter, checks the isolated environment's actual Python version, stages the selected pinned side, and runs pytest from the staged library directory. The launch uses an argument array. `parity/selector.py` matches the entire node ID after collection, so parameter IDs with whitespace or nested brackets do not pass through `-k` parsing. Zero or duplicate exact matches stop before test execution.

The runner accepts `oracle` as an alias for the pinned `reference` side. It records a JSON receipt, pytest event JSONL, and scrubbed framework log outside both source checkouts. It installs the report and exact-selector plugins as test infrastructure through the control checkout's `PYTHONPATH`, while clearing inherited Python path and user-site settings.

## Verification

- The selector tests ran a real parameterized pytest item named `test_value[case with spaces [and brackets]]`, and reported one pass with one unrelated item deselected. Unit probes verified zero and two exact matches both fail. The [11-test runner report](../parity-runner-cp311.xml) covers TSV parsing, version gating, argument-array construction, receipt recording and log redaction.
- The pinned candidate P1767 launch used CPython 3.11.18 and the matching candidate core, checkpoint, SQLite checkpoint, PostgreSQL checkpoint, prebuilt and SDK wheels. The exact upstream test passed: **1 passed, 38 deselected**, with one collection record and complete setup/call/teardown events. The [full receipt](P1767-candidate-py311-846740a25dff4d4397acdd2690a6961a.json), [scrubbed framework log](P1767-candidate-py311-846740a25dff4d4397acdd2690a6961a.log) and [one-ID reconciliation](reconciled-P1767.json) identify the exact pair and test.
- The [side-wheel record](../side-wheels/install-cp311.json) binds all four companion wheel hashes to the candidate tree and lockfiles. The [origin receipt](../side-wheels/origin.json) validates the installed core, checkpoint, SQLite, PostgreSQL and SDK distributions and their imported modules.
- Earlier attempts in [setup diagnostics](setup-diagnostics/README.md) stopped before collection while the companion wheels were being identified. They are not acceptance results.

Full P1767 parity is now closed on this exact candidate pair. The other IDs remain open under their roadmap steps.
