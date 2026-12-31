"""Reconcile nested LangSmith tracing on four Python interpreters."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
VERSIONS = ("3.11", "3.12", "3.13", "3.14")


def load(version: str, side: str) -> dict[str, Any]:
    path = ROOT / f"offline-nested-tracing-py{version.replace('.', '')}" / side / "result.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected an object in {path}")
    return value


def main() -> int:
    errors: list[str] = []
    receipts: dict[str, dict[str, dict[str, Any]]] = {}
    hashes: set[str] = set()
    for version in VERSIONS:
        receipts[version] = {}
        for side in ("candidate", "reference"):
            try:
                result = load(version, side)
            except (OSError, json.JSONDecodeError, ValueError) as error:
                errors.append(f"{version}/{side}: cannot read receipt: {error}")
                continue
            receipts[version][side] = result
            hashes.add(str(result.get("test_file_sha256", "")))
            if result.get("python") != version or result.get("side") != side:
                errors.append(f"{version}/{side}: receipt identity mismatch")
            if result.get("test") != "tests/test_tracing_interops.py::test_nested_tracing":
                errors.append(f"{version}/{side}: wrong test body")
            if result.get("status") != "pass" or result.get("test_returncode") != 0:
                errors.append(f"{version}/{side}: test body failed")
            if result.get("external_network_attempts") != 0 or result.get("network_events") != []:
                errors.append(f"{version}/{side}: external network attempt recorded")
    if len(hashes) != 1 or "" in hashes:
        errors.append("pinned test_tracing_interops.py hash differs or is missing")

    report = {
        "schema": "juncture-offline-nested-tracing-interpreter-matrix-v1",
        "python_versions": list(VERSIONS),
        "expected_side_runs": len(VERSIONS) * 2,
        "observed_side_runs": sum(len(sides) for sides in receipts.values()),
        "test_tracing_interops_sha256": sorted(hashes),
        "candidate_reference_match": not errors,
        "external_network_attempts": sum(
            result.get("external_network_attempts", 0)
            for sides in receipts.values()
            for result in sides.values()
        ),
        "status": "pass" if not errors else "fail",
        "errors": errors,
        "scope": "nested graph and traceable callback propagation, parent-child dotted order, parent IDs, and shared trace ID through a local LangSmith multipart simulator",
        "limitations": [
            "The upstream test keeps its skip marker; this report records direct execution of its unchanged function body.",
            "The in-process simulator parses the LangSmith multipart batch into the normalized JSON view expected by the pinned test helper.",
            "This establishes local tracing payload semantics, not hosted LangSmith service behavior.",
        ],
    }
    destination = ROOT / "offline-nested-tracing-interpreter-matrix.json"
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
