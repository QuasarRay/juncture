"""Compare pinned JavaScript example Jest JSON results after path normalization."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def load(path: Path) -> tuple[dict[str, Any], list[tuple[str, str, str]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    cases = sorted(
        (
            Path(suite["name"]).name,
            str(case.get("fullName", "")),
            str(case.get("status", "")),
        )
        for suite in data.get("testResults", [])
        for case in suite.get("assertionResults", [])
    )
    return data, cases


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    candidate, candidate_cases = load(args.candidate)
    reference, reference_cases = load(args.reference)
    same = (
        candidate.get("success") is True
        and reference.get("success") is True
        and candidate_cases == reference_cases
        and candidate.get("numTotalTests") == reference.get("numTotalTests")
    )
    result = {
        "schema": "juncture-jest-example-comparison-v1",
        "candidate": str(args.candidate.resolve()),
        "reference": str(args.reference.resolve()),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "reference_sha256": hashlib.sha256(args.reference.read_bytes()).hexdigest(),
        "candidate_tests": len(candidate_cases),
        "reference_tests": len(reference_cases),
        "case_differences": [
            {"candidate": left, "reference": right}
            for left, right in zip(candidate_cases, reference_cases, strict=False)
            if left != right
        ],
        "same_test_ids_and_outcomes": candidate_cases == reference_cases,
        "status": "pass" if same else "fail",
    }
    args.output.resolve().write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({"status": result["status"], "tests": result["candidate_tests"], "receipt": str(args.output.resolve())}))
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
