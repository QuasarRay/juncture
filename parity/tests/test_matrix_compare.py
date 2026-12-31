from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from parity import matrix_compare


def _write_matrix(
    root: Path,
    side: str,
    *,
    status: str = "passed",
    node: str = "tests/test_one.py::test_one",
    inventory_id: str = "P0001",
    source_sha: str = "reference-sha",
) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    receipt_status = "upstream-skip" if status == "skipped" else "pass"
    skipped_count = 1 if status == "skipped" else 0
    receipt = {
        "schema": "juncture-pytest-file-run-v1",
        "library": "langgraph",
        "python": "3.11",
        "lane": "unit",
        "side": side,
        "file": "tests/test_one.py",
        "status": receipt_status,
        "expected_ids": [inventory_id],
        "expected_nodes": [node],
        "observed_nodes": [node],
        "terminal_records": 1,
        "terminal_statuses": {node: status},
        "missing_nodes": [],
        "unexpected_nodes": [],
        "duplicate_nodes": [],
        "unexpected_terminal_nodes": [],
        "source_sha": source_sha,
        "source_tree": "reference-tree",
        "candidate_sha": "candidate-sha",
        "candidate_tree": "candidate-tree",
        "native_sha": "native-sha",
        "native_tree": "native-tree",
        "control_sha": "control-sha",
        "control_tree": "control-tree",
    }
    receipt_path = root / f"{side}-file.json"
    receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
    summary = {
        "schema": "juncture-pytest-matrix-run-v1",
        "side": side,
        "library": "langgraph",
        "python": "3.11",
        "lane": "unit",
        "status": "pass",
        "errors": [],
        "expected_ids": 1,
        "observed_nodes": 1,
        "files": [
            {
                "file": "tests/test_one.py",
                "expected": 1,
                "observed": 1,
                "skipped": skipped_count,
                "status": receipt_status,
                "receipt": str(receipt_path),
            }
        ],
    }
    summary_path = root / f"{side}-matrix.json"
    summary_path.write_text(json.dumps(summary), encoding="utf-8")
    return summary_path


def test_compare_requires_matching_nodes_ids_outcomes_and_provenance(
    tmp_path: Path,
) -> None:
    candidate = _write_matrix(tmp_path / "candidate", "candidate")
    reference = _write_matrix(tmp_path / "reference", "reference")

    result = matrix_compare.compare(candidate, reference)

    assert result["status"] == "pass"
    assert result["same_file_set"] is True
    assert result["same_inventory_ids"] is True
    assert result["same_terminal_outcomes"] is True
    assert result["same_provenance"] is True


def test_compare_reports_different_terminal_outcomes(tmp_path: Path) -> None:
    candidate = _write_matrix(tmp_path / "candidate", "candidate", status="skipped")
    reference = _write_matrix(tmp_path / "reference", "reference")

    result = matrix_compare.compare(candidate, reference)

    assert result["status"] == "fail"
    assert result["outcome_differences"] == [
        {
            "file": "tests/test_one.py",
            "node": "tests/test_one.py::test_one",
            "candidate": "skipped",
            "reference": "passed",
        }
    ]


def test_compare_rejects_missing_inventory_or_terminal_record(
    tmp_path: Path,
) -> None:
    candidate = _write_matrix(tmp_path / "candidate", "candidate")
    reference = _write_matrix(tmp_path / "reference", "reference")
    reference_receipt = tmp_path / "reference" / "reference-file.json"
    value: dict[str, Any] = json.loads(reference_receipt.read_text(encoding="utf-8"))
    value["terminal_records"] = 0
    reference_receipt.write_text(json.dumps(value), encoding="utf-8")

    with pytest.raises(matrix_compare.MatrixComparisonError, match="terminal record"):
        matrix_compare.compare(candidate, reference)


def test_compare_rejects_mismatched_runtime_coordinates(tmp_path: Path) -> None:
    candidate = _write_matrix(tmp_path / "candidate", "candidate")
    reference = _write_matrix(tmp_path / "reference", "reference")
    value = json.loads(reference.read_text(encoding="utf-8"))
    value["python"] = "3.12"
    reference.write_text(json.dumps(value), encoding="utf-8")
    receipt_path = tmp_path / "reference" / "reference-file.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    receipt["python"] = "3.12"
    receipt_path.write_text(json.dumps(receipt), encoding="utf-8")

    with pytest.raises(matrix_compare.MatrixComparisonError, match="python differs"):
        matrix_compare.compare(candidate, reference)


def test_compare_requires_clean_complete_matrix_reports(tmp_path: Path) -> None:
    candidate = _write_matrix(tmp_path / "candidate", "candidate")
    reference = _write_matrix(tmp_path / "reference", "reference")
    value = json.loads(candidate.read_text(encoding="utf-8"))
    value["status"] = "fail"
    value["errors"] = ["missing node"]
    candidate.write_text(json.dumps(value), encoding="utf-8")

    with pytest.raises(matrix_compare.MatrixComparisonError, match="not a clean pass"):
        matrix_compare.compare(candidate, reference)
