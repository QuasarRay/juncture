from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from parity import matrix, run


@pytest.mark.parametrize("receipt_status", ["pass", "fail"])
def test_run_matrix_groups_inventory_rows_and_aggregates_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    receipt_status: str,
) -> None:
    rows = [
        {
            "id": "P0001",
            "lib": "langgraph",
            "node": "tests/test_a.py::test_first",
            "marks": "-",
        },
        {
            "id": "P0002",
            "lib": "langgraph",
            "node": "tests/test_a.py::test_second",
            "marks": "-",
        },
        {
            "id": "P0003",
            "lib": "langgraph",
            "node": "tests/test_b.py::test_third",
            "marks": "-",
        },
    ]
    monkeypatch.setattr(matrix.reconcile, "expected_rows", lambda *_args: rows)
    monkeypatch.setattr(run, "_pinned_roots", lambda: ())
    calls: list[str] = []

    def fake_run_file(
        _library: str,
        file_path: str,
        _side: str,
        _python: str,
        _environment: Path,
        *,
        lane: str,
        artifacts: Path,
        work_root: Path,
        offline: bool,
    ) -> dict[str, Any]:
        calls.append(file_path)
        expected_nodes = [
            row["node"] for row in rows if row["node"].startswith(file_path)
        ]
        return {
            "receipt": str(artifacts / f"{Path(file_path).stem}.json"),
            "observed_nodes": expected_nodes,
            "skipped": 0,
            "status": receipt_status if file_path == "tests/test_b.py" else "pass",
            "lane": lane,
            "work_root": str(work_root),
        }

    monkeypatch.setattr(run, "run_file", fake_run_file)
    summary = matrix.run_matrix(
        "langgraph",
        "candidate",
        "3.11",
        "unit",
        tmp_path / "environment",
        artifacts=tmp_path / "artifacts",
        work_root=tmp_path / "work",
    )

    assert calls == ["tests/test_a.py", "tests/test_b.py"]
    assert summary["expected_ids"] == 3
    assert summary["observed_nodes"] == 3
    assert summary["status"] == ("pass" if receipt_status == "pass" else "fail")
    assert Path(summary["receipt"]).is_file()


def test_run_matrix_resume_reuses_only_a_complete_pinned_receipt(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = [
        {
            "id": "P0001",
            "lib": "langgraph",
            "node": "tests/test_a.py::test_first",
            "marks": "-",
        },
        {
            "id": "P0002",
            "lib": "langgraph",
            "node": "tests/test_a.py::test_second",
            "marks": "-",
        },
    ]
    monkeypatch.setattr(matrix.reconcile, "expected_rows", lambda *_args: rows)
    monkeypatch.setattr(run, "_pinned_roots", lambda: ())
    monkeypatch.setattr(matrix, "_expected_provenance", lambda: {})
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    receipt_path = artifacts / "FILE-langgraph-tests_test_a.py-candidate-py311-resume.json"
    receipt_path.write_text(
        json.dumps(
            {
                "schema": "juncture-pytest-file-run-v1",
                "library": "langgraph",
                "side": "candidate",
                "python": "3.11",
                "lane": "unit",
                "file": "tests/test_a.py",
                "offline": False,
                "status": "pass",
                "expected_ids": ["P0001", "P0002"],
                "expected_nodes": [
                    "tests/test_a.py::test_first",
                    "tests/test_a.py::test_second",
                ],
                "observed_nodes": [
                    "tests/test_a.py::test_first",
                    "tests/test_a.py::test_second",
                ],
                "terminal_records": 2,
                "terminal_statuses": {
                    "tests/test_a.py::test_first": "passed",
                    "tests/test_a.py::test_second": "passed",
                },
                "missing_nodes": [],
                "unexpected_nodes": [],
                "duplicate_nodes": [],
                "unexpected_terminal_nodes": [],
            }
        ),
        encoding="utf-8",
    )

    def unexpected_run(*_args: Any, **_kwargs: Any) -> dict[str, Any]:
        raise AssertionError("a complete receipt should be reused")

    monkeypatch.setattr(run, "run_file", unexpected_run)
    summary = matrix.run_matrix(
        "langgraph",
        "candidate",
        "3.11",
        "unit",
        tmp_path / "environment",
        artifacts=artifacts,
        work_root=tmp_path / "work",
        resume=True,
    )

    assert summary["status"] == "pass"
    assert summary["expected_ids"] == 2
    assert summary["observed_nodes"] == 2
    assert summary["resumed_files"] == 1
    assert summary["files"][0]["resumed"] is True
    assert summary["files"][0]["receipt"] == str(receipt_path)


def test_run_matrix_resume_reruns_a_receipt_with_stale_provenance(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = [
        {
            "id": "P0001",
            "lib": "langgraph",
            "node": "tests/test_a.py::test_first",
            "marks": "-",
        }
    ]
    monkeypatch.setattr(matrix.reconcile, "expected_rows", lambda *_args: rows)
    monkeypatch.setattr(run, "_pinned_roots", lambda: ())
    monkeypatch.setattr(matrix, "_expected_provenance", lambda: {"candidate_sha": "new"})
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    receipt_path = artifacts / "FILE-langgraph-tests_test_a.py-candidate-py311-stale.json"
    receipt_path.write_text(
        json.dumps(
            {
                "schema": "juncture-pytest-file-run-v1",
                "library": "langgraph",
                "side": "candidate",
                "python": "3.11",
                "lane": "unit",
                "file": "tests/test_a.py",
                "offline": False,
                "status": "pass",
                "candidate_sha": "old",
                "expected_ids": ["P0001"],
                "expected_nodes": ["tests/test_a.py::test_first"],
                "observed_nodes": ["tests/test_a.py::test_first"],
                "terminal_records": 1,
                "terminal_statuses": {"tests/test_a.py::test_first": "passed"},
                "missing_nodes": [],
                "unexpected_nodes": [],
                "duplicate_nodes": [],
                "unexpected_terminal_nodes": [],
            }
        ),
        encoding="utf-8",
    )
    calls: list[str] = []

    def fake_run_file(
        _library: str,
        file_path: str,
        _side: str,
        _python: str,
        _environment: Path,
        **_kwargs: Any,
    ) -> dict[str, Any]:
        calls.append(file_path)
        return {
            "receipt": str(artifacts / "fresh.json"),
            "observed_nodes": ["tests/test_a.py::test_first"],
            "skipped": 0,
            "status": "pass",
        }

    monkeypatch.setattr(run, "run_file", fake_run_file)
    summary = matrix.run_matrix(
        "langgraph",
        "candidate",
        "3.11",
        "unit",
        tmp_path / "environment",
        artifacts=artifacts,
        work_root=tmp_path / "work",
        resume=True,
    )

    assert calls == ["tests/test_a.py"]
    assert summary["status"] == "pass"
    assert summary["resumed_files"] == 0
    assert summary["files"][0]["resumed"] is False
