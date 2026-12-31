"""Compare complete pinned pytest matrices from the reference and candidate."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any


class MatrixComparisonError(RuntimeError):
    """The supplied matrix reports are incomplete or internally inconsistent."""


_PROVENANCE_FIELDS = (
    "source_sha",
    "source_tree",
    "candidate_sha",
    "candidate_tree",
    "native_sha",
    "native_tree",
    "control_sha",
    "control_tree",
)


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise MatrixComparisonError(
            f"could not read JSON report {path}: {error}"
        ) from error
    if not isinstance(value, dict):
        raise MatrixComparisonError(f"JSON report is not an object: {path}")
    return value


def _unique_strings(value: Any, label: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise MatrixComparisonError(f"{label} must be a list of strings")
    if len(set(value)) != len(value):
        raise MatrixComparisonError(f"{label} contains duplicates")
    return value


def _load_side(path: Path, expected_side: str) -> dict[str, Any]:
    summary = _read_json(path)
    if summary.get("schema") != "juncture-pytest-matrix-run-v1":
        raise MatrixComparisonError(f"unsupported matrix receipt schema: {path}")
    if summary.get("side") != expected_side:
        raise MatrixComparisonError(
            f"{path} names side {summary.get('side')!r}, expected {expected_side!r}"
        )
    if summary.get("status") != "pass" or summary.get("errors"):
        raise MatrixComparisonError(
            f"{expected_side} matrix is not a clean pass: {path}"
        )
    files = summary.get("files")
    if not isinstance(files, list):
        raise MatrixComparisonError(f"matrix files are missing or malformed: {path}")
    if not files:
        raise MatrixComparisonError(f"matrix contains no files: {path}")

    file_records: dict[str, dict[str, Any]] = {}
    matrix_provenance: dict[str, Any] | None = None
    for entry in files:
        if not isinstance(entry, dict):
            raise MatrixComparisonError(f"matrix file entry is malformed: {path}")
        file_name = entry.get("file")
        if not isinstance(file_name, str) or not file_name:
            raise MatrixComparisonError(f"matrix entry has no file path: {path}")
        if file_name in file_records:
            raise MatrixComparisonError(f"matrix repeats file {file_name!r}: {path}")
        if entry.get("status") not in {"pass", "upstream-skip"}:
            raise MatrixComparisonError(
                f"matrix file {file_name!r} is not successful in {path}"
            )
        receipt_path = entry.get("receipt")
        if not isinstance(receipt_path, str) or not receipt_path:
            raise MatrixComparisonError(
                f"matrix file {file_name!r} has no receipt in {path}"
            )
        receipt = _read_json(Path(receipt_path))
        if receipt.get("schema") != "juncture-pytest-file-run-v1":
            raise MatrixComparisonError(
                f"unsupported file receipt schema: {receipt_path}"
            )
        for field in ("library", "python", "lane", "side", "file", "offline"):
            expected = (
                expected_side
                if field == "side"
                else (file_name if field == "file" else summary.get(field))
            )
            if receipt.get(field) != expected:
                raise MatrixComparisonError(
                    f"{receipt_path} has {field}={receipt.get(field)!r}, expected {expected!r}"
                )
        if receipt.get("status") not in {"pass", "upstream-skip"}:
            raise MatrixComparisonError(
                f"file receipt is not successful: {receipt_path}"
            )
        offline_evidence: dict[str, Any] | None = None
        if receipt.get("offline") is True:
            raw_offline_path = receipt.get("offline_network_report")
            if not isinstance(raw_offline_path, str) or not raw_offline_path:
                raise MatrixComparisonError(
                    f"offline file receipt has no network evidence: {receipt_path}"
                )
            offline_report = _read_json(Path(raw_offline_path))
            if (
                offline_report.get("schema") != "juncture-offline-network-v1"
                or offline_report.get("status") != "pass"
            ):
                raise MatrixComparisonError(
                    f"offline network policy did not pass: {raw_offline_path}"
                )
            offline_evidence = {
                "blocked_attempts": offline_report.get("blocked_attempts"),
                "simulated_requests": offline_report.get("simulated_requests"),
            }
        if entry.get("status") != receipt.get("status"):
            raise MatrixComparisonError(
                f"matrix and file receipt status disagree: {receipt_path}"
            )
        expected_nodes = _unique_strings(
            receipt.get("expected_nodes"), f"{receipt_path} expected_nodes"
        )
        observed_nodes = _unique_strings(
            receipt.get("observed_nodes"), f"{receipt_path} observed_nodes"
        )
        if Counter(expected_nodes) != Counter(observed_nodes):
            raise MatrixComparisonError(
                f"file receipt node set is incomplete: {receipt_path}"
            )
        statuses = receipt.get("terminal_statuses")
        if not isinstance(statuses, dict) or set(statuses) != set(observed_nodes):
            raise MatrixComparisonError(
                f"file receipt terminal outcomes are incomplete: {receipt_path}"
            )
        if any(status not in {"passed", "skipped"} for status in statuses.values()):
            raise MatrixComparisonError(
                f"file receipt has an unsuccessful terminal outcome: {receipt_path}"
            )
        skipped_count = sum(status == "skipped" for status in statuses.values())
        if entry.get("skipped") != skipped_count:
            raise MatrixComparisonError(
                f"matrix skip count disagrees with receipt: {receipt_path}"
            )
        if receipt.get("terminal_records") != len(observed_nodes):
            raise MatrixComparisonError(
                f"file receipt terminal record count is inconsistent: {receipt_path}"
            )
        if entry.get("expected") != len(expected_nodes) or entry.get("observed") != len(
            observed_nodes
        ):
            raise MatrixComparisonError(
                f"matrix file counts disagree with receipt: {receipt_path}"
            )
        for field in (
            "missing_nodes",
            "unexpected_nodes",
            "duplicate_nodes",
            "unexpected_terminal_nodes",
        ):
            if receipt.get(field) != []:
                raise MatrixComparisonError(
                    f"file receipt has nonempty {field}: {receipt_path}"
                )
        provenance = {field: receipt.get(field) for field in _PROVENANCE_FIELDS}
        if not all(provenance.values()):
            raise MatrixComparisonError(
                f"file receipt has incomplete pinned provenance: {receipt_path}"
            )
        if matrix_provenance is None:
            matrix_provenance = provenance
        elif provenance != matrix_provenance:
            raise MatrixComparisonError(
                f"file receipts in one matrix have different provenance: {receipt_path}"
            )
        file_records[file_name] = {
            "ids": _unique_strings(
                receipt.get("expected_ids"), f"{receipt_path} expected_ids"
            ),
            "nodes": sorted(observed_nodes),
            "statuses": statuses,
            "status": receipt.get("status"),
            "offline_evidence": offline_evidence,
            "receipt": receipt,
        }

    expected_count = summary.get("expected_ids")
    observed_count = summary.get("observed_nodes")
    if expected_count != sum(len(record["ids"]) for record in file_records.values()):
        raise MatrixComparisonError(f"matrix expected ID count is inconsistent: {path}")
    if observed_count != sum(len(record["nodes"]) for record in file_records.values()):
        raise MatrixComparisonError(
            f"matrix observed node count is inconsistent: {path}"
        )
    return {"summary": summary, "files": file_records}


def compare(candidate_path: Path, reference_path: Path) -> dict[str, Any]:
    """Compare every file, inventory ID, node and terminal outcome."""

    candidate = _load_side(candidate_path, "candidate")
    reference = _load_side(reference_path, "reference")
    candidate_summary = candidate["summary"]
    reference_summary = reference["summary"]
    for field in ("library", "python", "lane", "offline"):
        if candidate_summary.get(field) != reference_summary.get(field):
            raise MatrixComparisonError(
                f"matrix {field} differs: candidate={candidate_summary.get(field)!r}, "
                f"reference={reference_summary.get(field)!r}"
            )

    candidate_files = candidate["files"]
    reference_files = reference["files"]
    candidate_names = set(candidate_files)
    reference_names = set(reference_files)
    missing_files = sorted(reference_names - candidate_names)
    extra_files = sorted(candidate_names - reference_names)
    node_differences: list[dict[str, Any]] = []
    outcome_differences: list[dict[str, str]] = []
    id_differences: list[dict[str, Any]] = []
    provenance_mismatches: list[dict[str, Any]] = []
    offline_differences: list[dict[str, Any]] = []

    for file_name in sorted(candidate_names & reference_names):
        candidate_file = candidate_files[file_name]
        reference_file = reference_files[file_name]
        candidate_nodes = set(candidate_file["nodes"])
        reference_nodes = set(reference_file["nodes"])
        if candidate_nodes != reference_nodes:
            node_differences.append(
                {
                    "file": file_name,
                    "missing_candidate": sorted(reference_nodes - candidate_nodes),
                    "extra_candidate": sorted(candidate_nodes - reference_nodes),
                }
            )
        candidate_ids = set(candidate_file["ids"])
        reference_ids = set(reference_file["ids"])
        if candidate_ids != reference_ids:
            id_differences.append(
                {
                    "file": file_name,
                    "missing_candidate": sorted(reference_ids - candidate_ids),
                    "extra_candidate": sorted(candidate_ids - reference_ids),
                }
            )
        for node in sorted(candidate_nodes & reference_nodes):
            candidate_status = candidate_file["statuses"].get(node)
            reference_status = reference_file["statuses"].get(node)
            if candidate_status != reference_status:
                outcome_differences.append(
                    {
                        "file": file_name,
                        "node": node,
                        "candidate": str(candidate_status),
                        "reference": str(reference_status),
                    }
                )
        left = candidate_file["receipt"]
        right = reference_file["receipt"]
        if candidate_file["offline_evidence"] != reference_file["offline_evidence"]:
            offline_differences.append(
                {
                    "file": file_name,
                    "candidate": candidate_file["offline_evidence"],
                    "reference": reference_file["offline_evidence"],
                }
            )
        for field in _PROVENANCE_FIELDS:
            if left.get(field) != right.get(field):
                provenance_mismatches.append(
                    {
                        "file": file_name,
                        "field": field,
                        "candidate": left.get(field),
                        "reference": right.get(field),
                    }
                )

    errors: list[str] = []
    if missing_files or extra_files:
        errors.append("candidate and reference file sets differ")
    if node_differences:
        errors.append("candidate and reference node sets differ")
    if id_differences:
        errors.append("candidate and reference inventory IDs differ")
    if outcome_differences:
        errors.append("candidate and reference terminal outcomes differ")
    if provenance_mismatches:
        errors.append("candidate and reference receipts disagree on pinned provenance")
    if offline_differences:
        errors.append("candidate and reference offline network evidence differs")

    expected_ids = candidate_summary["expected_ids"]
    expected_nodes = candidate_summary["observed_nodes"]
    return {
        "schema": "juncture-pytest-matrix-comparison-v1",
        "library": candidate_summary["library"],
        "python": candidate_summary["python"],
        "lane": candidate_summary["lane"],
        "candidate_matrix": str(candidate_path.resolve()),
        "reference_matrix": str(reference_path.resolve()),
        "candidate_files": len(candidate_files),
        "reference_files": len(reference_files),
        "expected_ids": expected_ids,
        "observed_nodes": expected_nodes,
        "missing_files": missing_files,
        "extra_files": extra_files,
        "node_differences": node_differences,
        "id_differences": id_differences,
        "outcome_differences": outcome_differences,
        "provenance_mismatches": provenance_mismatches,
        "offline_differences": offline_differences,
        "same_file_set": not missing_files and not extra_files,
        "same_expected_and_observed_nodes": not node_differences,
        "same_inventory_ids": not id_differences,
        "same_terminal_outcomes": not outcome_differences,
        "same_provenance": not provenance_mismatches,
        "same_offline_network_evidence": not offline_differences,
        "errors": errors,
        "status": "pass" if not errors else "fail",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = compare(args.candidate, args.reference)
    except MatrixComparisonError as error:
        print(f"matrix comparison error: {error}", file=sys.stderr)
        return 2
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
