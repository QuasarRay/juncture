from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from parity import reconcile


def _case(case_id: str, nodeid: str) -> dict[str, str]:
    return {
        "id": case_id,
        "lib": "langgraph",
        "node": nodeid,
        "versions": "3.11,3.12",
        "marks": "-",
    }


def _receipt(
    tmp_path: Path,
    case_id: str,
    nodeid: str,
    *,
    worker: str = "master",
    status: str = "passed",
    missing_phase: str | None = None,
    failed_attempt: bool = False,
) -> dict[str, Any]:
    report = tmp_path / f"{case_id}-{worker}.jsonl"
    events: list[dict[str, Any]] = [
        {
            "schema": "juncture-pytest-event-v1",
            "nodeid": nodeid,
            "phase": "collection",
            "status": "collected",
            "worker_id": worker,
        }
    ]
    phases = [("setup", "passed"), ("call", "passed"), ("teardown", "passed")]
    if missing_phase:
        phases = [record for record in phases if record[0] != missing_phase]
    for phase, outcome in phases:
        events.append(
            {
                "schema": "juncture-pytest-event-v1",
                "nodeid": nodeid,
                "phase": phase,
                "outcome": outcome,
                "worker_id": worker,
                "attempt": 1,
            }
        )
    terminal_status = status
    if status == "skipped" and not missing_phase:
        events = [event for event in events if event.get("phase") != "call"]
        events = [
            {**event, "outcome": "skipped"} if event.get("phase") == "setup" else event
            for event in events
        ]
    if failed_attempt:
        events.append(
            {
                "schema": "juncture-pytest-event-v1",
                "nodeid": nodeid,
                "phase": "terminal",
                "status": "failed",
                "worker_id": worker,
                "attempt": 1,
            }
        )
    events.append(
        {
            "schema": "juncture-pytest-event-v1",
            "nodeid": nodeid,
            "phase": "terminal",
            "status": terminal_status,
            "worker_id": worker,
            "attempt": 2 if failed_attempt else 1,
        }
    )
    events.append(
        {
            "schema": "juncture-pytest-event-v1",
            "nodeid": "",
            "phase": "session",
            "status": "passed",
            "exit_status": 0,
            "worker_id": "master",
        }
    )
    report.write_text(
        "".join(json.dumps(event) + "\n" for event in events), encoding="utf-8"
    )
    receipt_status = "upstream-skip" if status == "skipped" else "pass"
    return {
        "schema": "juncture-pytest-run-v1",
        "id": case_id,
        "python": "3.11",
        "lane": "unit",
        "library": "langgraph",
        "nodeid": nodeid,
        "status": receipt_status,
        "attempt": 1,
        "collection_matches": 1,
        "terminal_records": 2 if failed_attempt else 1,
        "report": str(report),
    }


def test_reconcile_accepts_a_complete_expected_and_observed_id_multiset(
    tmp_path: Path,
) -> None:
    first = _case("P0001", "tests/test_one.py::test_one")
    second = _case("P0002", "tests/test_two.py::test_two")
    receipts = [
        _receipt(tmp_path, first["id"], first["node"]),
        _receipt(tmp_path, second["id"], second["node"]),
    ]

    result = reconcile.reconcile(
        [first, second], receipts, python_version="3.11", lane="unit"
    )

    assert result["expected"] == 2
    assert result["observed"] == 2
    assert result["status"] == "pass"


def test_reconcile_accepts_a_real_upstream_skip_without_a_call_phase(
    tmp_path: Path,
) -> None:
    row = _case("P0001", "tests/test_one.py::test_one")
    receipt = _receipt(tmp_path, row["id"], row["node"], status="skipped")

    result = reconcile.reconcile([row], [receipt], python_version="3.11", lane="unit")

    assert result["skipped"] == 1
    assert result["status"] == "pass"


def test_reconcile_detects_one_removed_collection_item(tmp_path: Path) -> None:
    row = _case("P0001", "tests/test_one.py::test_one")
    receipt = _receipt(tmp_path, row["id"], row["node"])
    report = Path(receipt["report"])
    report.write_text(
        "".join(
            line
            for line in report.read_text(encoding="utf-8").splitlines(keepends=True)
            if json.loads(line).get("phase") != "collection"
        ),
        encoding="utf-8",
    )

    with pytest.raises(reconcile.ReconcileError, match="no collected item record"):
        reconcile.reconcile([row], [receipt], python_version="3.11", lane="unit")


@pytest.mark.parametrize(
    ("receipts_factory", "python_version", "expected_workers", "message"),
    [
        ("duplicate", "3.11", set(), "duplicate receipt IDs"),
        ("unknown", "3.11", set(), "unknown receipt IDs"),
        ("normal", "3.12", set(), "receipt python"),
        ("missing_call", "3.11", set(), "without successful setup, call and teardown"),
        ("failed_retry", "3.11", set(), "later retry cannot erase it"),
        ("duplicate_collection", "3.11", set(), "2 collection records"),
        ("worker", "3.11", {"gw0", "gw1"}, "incomplete worker collection logs"),
    ],
)
def test_reconcile_rejects_duplicate_unknown_wrong_python_missing_call_retries_and_workers(
    tmp_path: Path,
    receipts_factory: str,
    python_version: str,
    expected_workers: set[str],
    message: str,
) -> None:
    row = _case("P0001", "tests/test_one.py::test_one")
    if receipts_factory == "duplicate":
        receipts = [
            _receipt(tmp_path, row["id"], row["node"]),
            _receipt(tmp_path, row["id"], row["node"], worker="gw0"),
        ]
    elif receipts_factory == "unknown":
        unknown = _receipt(tmp_path, "P9999", "tests/test_unknown.py::test_unknown")
        receipts = [unknown]
    elif receipts_factory == "missing_call":
        receipts = [_receipt(tmp_path, row["id"], row["node"], missing_phase="call")]
    elif receipts_factory == "failed_retry":
        receipts = [_receipt(tmp_path, row["id"], row["node"], failed_attempt=True)]
    elif receipts_factory == "duplicate_collection":
        receipt = _receipt(tmp_path, row["id"], row["node"])
        report = Path(receipt["report"])
        lines = report.read_text(encoding="utf-8").splitlines()
        duplicate = next(
            line for line in lines if json.loads(line).get("phase") == "collection"
        )
        report.write_text("\n".join([*lines, duplicate, ""]), encoding="utf-8")
        receipts = [receipt]
    elif receipts_factory == "worker":
        receipts = [_receipt(tmp_path, row["id"], row["node"], worker="gw0")]
    else:
        receipts = [_receipt(tmp_path, row["id"], row["node"])]

    with pytest.raises(reconcile.ReconcileError, match=message):
        reconcile.reconcile(
            [row],
            receipts,
            python_version=python_version,
            lane="unit",
            expected_workers=expected_workers,
        )
