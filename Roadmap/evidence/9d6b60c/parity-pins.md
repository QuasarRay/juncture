# Source pin verifier

`parity/pins.json` records the reference LangGraph tree, starting Juncture, control checkout, exact candidate and paired native tree. It includes SHA-256 digests for every lockfile used by those roles. `parity/pins.py` verifies the full commit and tree, requires the manifest to list the complete tracked lockfile set, checks every digest, rejects changed or untracked package/test/config inputs, and checks tracked symlinks before staging proceeds.

The verifier leaves unrelated control evidence and `.superpowers` staging copies alone. A regression test covers staged `pyproject.toml`, `uv.lock`, and `conftest.py` files so those control artifacts do not appear as edits to the pinned product trees. The candidate test staging path validates the candidate role before archiving its files and then removes only the candidate package source so tests run against the separately installed wheel.

## Roadmap 00.2: independent suite staging

`parity/stage.py` now stages either the reference or candidate from that side's pinned commit. It verifies both roles, then compares every tracked file outside the installed package source directory by relative path, Git mode and content object. A missing, extra or changed test input stops staging before creating the destination. The staged tests, fixtures and project configuration come from the selected side; package source is removed so pytest imports the separately installed wheel.

The real eight-library matrix staged both sides successfully. Each side contains the same file counts by library: core 102, checkpoint 12, conformance 5, PostgreSQL 17, SQLite 16, CLI 134, prebuilt 27 and SDK 100. Together the audit checked **413** non-package file paths, with no missing, extra or changed entries. Test counts are in [the stage matrix receipt](stage-matrix.json).

## Roadmap 00.3: frozen environments

`parity/env.py` creates an external environment from the selected side's staged project and locked interpreter. It keeps test groups and optional extras, skips installation of the LangGraph-owned packages until wheel installation, and removes inherited Python path overrides. Temporary sibling source links satisfy the frozen lock's local source declarations during dependency sync, then are removed. A post-sync probe rejects product modules or distributions, editable installs and source checkout paths in `sys.path`.

Real CPython 3.11.18 environments were built for reference core (105 distributions), candidate core (105) and candidate SDK (48). All three probes found zero LangGraph product modules or distributions and no editable package installs. The receipts record each distribution's name, version and install location: [reference core](env-reference-langgraph-cp311.json), [candidate core](env-candidate-langgraph-cp311.json) and [candidate SDK](env-sdk-candidate-cp311.json).

## Roadmap 00.4: import provenance

`parity/origin.py` verifies imported module files and every namespace search path against approved roots. It validates each wheel `RECORD` path, size and digest, rejects editable installs, and limits explicit exemptions to test directories and `conformance.py`. The candidate CPython 3.11 wheel passed its module-origin check and all **90** RECORD file entries. Injecting the pinned oracle package directory into a fresh candidate child process failed with an `OriginError` that named the oracle `langgraph` file: [candidate verification](origin-candidate-cp311.json), [injection rejection](origin-injection-cp311.json).

## Roadmap 00.5: pytest event reporting

`parity/report.py` emits JSONL for collection, setup, call, teardown and terminal states. Each row retains the exact node ID, safe parameter values, markers, attempt and worker. It records collection failures and deselections; retries and worker identity remain visible. A setup skip ends as `skipped`, and a teardown failure ends as `failed`. Real probes cover those outcomes, a collection syntax error, a deselection, and an xdist run with `gw0` and `gw1`; their [receipt](pytest-report-probes.json) records 49 worker events. The [complete control report](parity-tests-cp311-native.xml) now covers 145 passing harness tests.

## Roadmap 00.6: exact one-ID runner

`parity/run.py` validates a P ID and Python minor version against the TSV inventory, verifies the selected environment's full Python version, stages the selected reference or candidate files, and runs in that staged library cwd. `parity/selector.py` compares full node IDs after collection, including brackets and spaces, and requires one result. The runner captures a scrubbed framework log and writes its receipt and event report outside both source checkouts. The [selector and runner test report](parity-runner-cp311.xml) has 11 passes. P1767 passes on the candidate after installing the matching checkpoint, SQLite checkpoint, PostgreSQL checkpoint, prebuilt and SDK wheels alongside the exact-pair core wheel. Their wheel hashes, lock hashes, module paths and RECORD checks are in the [side-wheel evidence](side-wheels/README.md). The exact one-ID report also passes reconciliation.

The runner also accepts one complete test file with `--library` and `--file`, with optional `--lane unit` or `--lane integration`. It requires all pinned inventory items for that file and lane to collect exactly once, rejects missing, extra or duplicate nodes and unexpected terminal events, and records one terminal outcome per node. A pinned reference wheel set and the current candidate wheel set both pass all 39 unit items in `tests/test_channels.py` on CPython 3.11. Their observed node sets and terminal outcomes match. The [paired file and lane receipts](file-runs/00_8/README.md) include a negative setup diagnostic for strict marker registration. `parity/matrix.py` runs every file within one inventory library/interpreter/lane selection. Its first full cell, the `sdk-py` unit lane, passes **711 IDs in 44 files on each pinned side**, with identical nodes and outcomes; the [matrix evidence](matrix/README.md) records both summaries. The other library/version/lane matrix cells and full `collect.py` comparison remain open under 00.8.

## Roadmap 00.7: lane reconciliation

`parity/reconcile.py` reads the pinned TSV as tab-delimited CSV and compares expected and observed P-ID multisets within one library, interpreter and `unit` or `integration` lane. It checks each receipt's exact node ID, interpreter and lane, then validates collection records, setup/call/teardown, terminal outcome, session status, retry attempts and worker collection logs. It rejects duplicate receipts, duplicate collection or terminal records, unknown IDs, missing IDs, missing calls, prior failed retries and missing expected workers. An upstream skip is accepted only when a skipped pytest phase and matching terminal record exist.

The focused [reconciliation report](parity-reconcile-cp311.xml) records a complete two-ID lane, a setup skip, and negative probes for a removed collection row, duplicate and unknown IDs, wrong interpreter, missing call, failed retry, duplicate collection record and missing worker log.

## Isolated full no-service core run

The staged CPython 3.11.18 candidate wheel run passes the full no-service core selection: **3,524 passed, 43 skipped, 358 warnings, all 58 snapshots passed**. It used the candidate core wheel plus all five same-side companion wheels, with the test files staged separately and no product source path on `PYTHONPATH`. The [JUnit report](core-candidate-wheel-nodocker-cp311.xml), [phase event log and worker collection logs](core-candidate-wheel-cp311.jsonl), [event summary](core-candidate-wheel-summary.json) and [wheel origin verification](side-wheels/origin.json) preserve this run.

## Verification

- `parity/tests/test_env.py`, `parity/tests/test_pins.py`, `parity/tests/test_stage.py`, and `parity/tests/test_pair.py`: **21 passed**. JUnit: [report](parity-foundations-cp311.xml).
- `parity/tests/test_origin.py`: **8 passed**. After adding matrix receipt checks, environment/console-script provenance cases and the P1767 exception contract, the complete control harness under `parity/tests` passes **145 tests** on CPython 3.11.18 with the exact pair's native artifact and candidate root selected. Ruff lint and format checks pass. JUnit: [report](parity-tests-cp311-native.xml). Native call assertions include the sentinel identity probe and managed-channel selector operations that the current pair dispatches.
- Ruff lint: **passed**. Ruff format check: **passed**.
- All five manifest roles verified against their recorded commit/tree and all declared lockfile digests: candidate (12), control (5), native (1), reference (12), and starting Juncture (5).

Commands were run from the control checkout with CPython 3.11.18 and the pinned test environment. The full upstream package matrix and the complete Rust projection remain separate open gates.
