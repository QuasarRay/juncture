"""Reconcile the local RemoteGraph deployment contract on four interpreters."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
VERSIONS = ("3.11", "3.12", "3.13", "3.14")
DIRECTORIES = {
    "3.11": "offline-remote-probe-py311",
    "3.12": "offline-remote-probe-local-contract",
    "3.13": "offline-remote-probe-py313",
    "3.14": "offline-remote-probe-py314",
}


def load(version: str, side: str) -> dict[str, Any]:
    path = ROOT / DIRECTORIES[version] / side / "result.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected an object in {path}")
    return value


def main() -> int:
    errors: list[str] = []
    receipts: dict[str, dict[str, dict[str, Any]]] = {}
    test_hashes: set[str] = set()
    for version in VERSIONS:
        receipts[version] = {}
        for side in ("candidate", "reference"):
            try:
                result = load(version, side)
            except (OSError, json.JSONDecodeError, ValueError) as error:
                errors.append(f"{version}/{side}: cannot read receipt: {error}")
                continue
            receipts[version][side] = result
            test_hashes.add(str(result.get("test_file_sha256", "")))
            if result.get("python") != version or result.get("side") != side:
                errors.append(f"{version}/{side}: receipt identity mismatch")
            if result.get("status") != "pass" or result.get("test_returncode") != 0:
                errors.append(f"{version}/{side}: local RemoteGraph contract failed")
            if result.get("blocked_attempts") != []:
                errors.append(f"{version}/{side}: external network attempt recorded")
            if result.get("test_adapter") != "astream_events-v2-to-astream-v2":
                errors.append(f"{version}/{side}: stale stream adapter was not applied")
            if result.get("precreated_update_thread") is not True:
                errors.append(f"{version}/{side}: update-state thread was not prepared")
    if len(test_hashes) != 1 or "" in test_hashes:
        errors.append("pinned test_remote_graph.py hash differs or is missing")

    report = {
        "schema": "juncture-offline-remote-contract-interpreter-matrix-v1",
        "python_versions": list(VERSIONS),
        "expected_side_runs": len(VERSIONS) * 2,
        "observed_side_runs": sum(len(sides) for sides in receipts.values()),
        "test_remote_graph_sha256": sorted(test_hashes),
        "candidate_reference_match": not errors,
        "external_network_attempts": sum(
            len(result.get("blocked_attempts", []))
            for sides in receipts.values()
            for result in sides.values()
        ),
        "status": "pass" if not errors else "fail",
        "errors": errors,
        "scope": "RemoteGraph invoke, stream, adapted v2 stream projection, state read/update/history, and graph retrieval against a local pinned Agent Server",
        "limitations": [
            "The upstream manual test keeps its skip marker and its stale astream_events(version='v2') call is retained in the matched-failure receipt.",
            "The offline adapter maps that stale v2 call to the supported astream(version='v2') method; it does not change the pinned test source.",
            "The fixture creates the update_state thread because the local API returns 404 when updating a nonexistent thread.",
            "This establishes local protocol behavior, not a licensed managed-cloud deployment.",
        ],
    }
    destination = ROOT / "offline-remote-contract-interpreter-matrix.json"
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
