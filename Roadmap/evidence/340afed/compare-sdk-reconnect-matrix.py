"""Reconcile S013/S014 offline reconnect results across Python versions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
VERSIONS = ("3.11", "3.12", "3.13", "3.14")
RECEIPT_DIRS = {
    "3.11": "sdk-reconnect-independent-responder-py311-v2",
    "3.12": "sdk-reconnect-independent-responder-py312",
    "3.13": "sdk-reconnect-independent-responder-py313",
    "3.14": "sdk-reconnect-independent-responder-py314",
}


def _read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected an object in {path}")
    return value


def main() -> int:
    errors: list[str] = []
    receipts: dict[str, dict[str, Any]] = {}
    hashes: set[str] = set()
    for version in VERSIONS:
        path = ROOT / RECEIPT_DIRS[version] / "pair.json"
        try:
            pair = _read(path)
        except (OSError, json.JSONDecodeError, ValueError) as error:
            errors.append(f"{version}: cannot read paired receipt: {error}")
            continue
        receipts[version] = pair
        if pair.get("schema") != "juncture-sdk-reconnect-independent-responder-pair-v1":
            errors.append(f"{version}: unexpected pair schema")
        if pair.get("python") != version or pair.get("status") != "pass":
            errors.append(f"{version}: pair status/version did not pass")
        if pair.get("expected_sides") != 2 or pair.get("observed_sides") != 2:
            errors.append(f"{version}: candidate/reference roles are incomplete")
        if pair.get("candidate_reference_semantics_match") is not True:
            errors.append(f"{version}: candidate/reference semantics differ")
        if pair.get("unchanged_test_script_hashes_match") is not True:
            errors.append(f"{version}: test script bodies differ by role")
        for result in pair.get("results", []):
            hashes.add(str(result.get("test_reconnect_sha256", "")))
            if result.get("external_network_attempts") != 0:
                errors.append(f"{version}/{result.get('side')}: external attempt recorded")
            if result.get("status") != "pass":
                errors.append(f"{version}/{result.get('side')}: side did not pass")
            case_ids = [case.get("id") for case in result.get("cases", [])]
            if case_ids != ["S013", "S014"]:
                errors.append(f"{version}/{result.get('side')}: S013/S014 coverage is incomplete")
            if any(case.get("status") != "pass" for case in result.get("cases", [])):
                errors.append(f"{version}/{result.get('side')}: a reconnect body failed")
    if len(hashes) != 1 or "" in hashes:
        errors.append("pinned test_reconnect.py body hash differs across interpreter lanes")

    report = {
        "schema": "juncture-sdk-reconnect-interpreter-matrix-v1",
        "python_versions": list(VERSIONS),
        "expected_case_executions_per_side": len(VERSIONS) * 2,
        "observed_pairs": len(receipts),
        "test_reconnect_body_hashes": sorted(hashes),
        "candidate_reference_match": not errors,
        "external_network_attempts": sum(
            result.get("external_network_attempts", 0)
            for pair in receipts.values()
            for result in pair.get("results", [])
        ),
        "status": "pass" if not errors else "fail",
        "errors": errors,
    }
    (ROOT / "sdk-reconnect-interpreter-matrix.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
