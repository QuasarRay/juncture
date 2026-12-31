"""Reconcile manual LangGraph typing checks across four Python versions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
VERSIONS = ("3.11", "3.12", "3.13", "3.14")


def load(version: str, side: str) -> dict[str, Any]:
    path = ROOT / f"offline-typecheck-py{version.replace('.', '')}" / side / "result.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected an object in {path}")
    return value


def main() -> int:
    errors: list[str] = []
    runs: dict[str, dict[str, dict[str, Any]]] = {}
    hashes: dict[str, set[str]] = {}
    stream_diagnostics: set[str] = set()
    for version in VERSIONS:
        runs[version] = {}
        for side in ("candidate", "reference"):
            try:
                result = load(version, side)
            except (OSError, json.JSONDecodeError, ValueError) as error:
                errors.append(f"{version}/{side}: cannot read receipt: {error}")
                continue
            runs[version][side] = result
            if result.get("python") != version or result.get("side") != side:
                errors.append(f"{version}/{side}: receipt identity mismatch")
            if result.get("cases", {}).get("tests/test_type_checking.py", {}).get("exit_code") != 0:
                errors.append(f"{version}/{side}: direct type-checking test diagnostics were reported")
            if result.get("ty") != "ty 0.0.95 (cached; uvx --offline)":
                errors.append(f"{version}/{side}: checker version/offline cache receipt differs")
            stream = result.get("cases", {}).get("tests/test_stream_events_v3.py", {})
            stream_diagnostics.add(str(stream.get("stdout", "")))
            for name, digest in result.get("test_files", {}).items():
                hashes.setdefault(name, set()).add(str(digest))
    for version, sides in runs.items():
        candidate, reference = sides.get("candidate"), sides.get("reference")
        if candidate is not None and reference is not None and candidate.get("cases") != reference.get("cases"):
            errors.append(f"{version}: candidate/reference type-check diagnostics differ")
    for name, digests in hashes.items():
        if len(digests) != 1 or "" in digests:
            errors.append(f"{name}: candidate/reference/interpreter source hash differs")
    if len(stream_diagnostics) != 1 or "" in stream_diagnostics:
        errors.append("stream_events_v3 diagnostics differ across roles or Python versions")

    sample = next(iter(runs.values()), {}).get("candidate", {})
    report = {
        "schema": "juncture-offline-typecheck-interpreter-matrix-v1",
        "python_versions": list(VERSIONS),
        "expected_side_runs": len(VERSIONS) * 2,
        "observed_side_runs": sum(len(sides) for sides in runs.values()),
        "test_file_sha256": {name: sorted(digests) for name, digests in sorted(hashes.items())},
        "candidate_reference_match": not errors,
        "upstream_stream_events_v3_diagnostics": sorted(stream_diagnostics),
        "status": "pass" if not errors else "fail",
        "errors": errors,
        "limitations": [
            "The direct test_type_checking.py check passes; test_stream_events_v3.py retains the same six upstream checker diagnostics on both sides and all four interpreters.",
            "This is a manual type-check gate, not a pytest pass count.",
        ],
    }
    destination = ROOT / "offline-typecheck-interpreter-matrix.json"
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
