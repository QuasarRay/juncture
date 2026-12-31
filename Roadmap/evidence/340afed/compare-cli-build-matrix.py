"""Compare a candidate/reference LangGraph CLI image build matrix."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def outcomes(receipt: dict[str, Any]) -> list[tuple[str, int, bool, str]]:
    return [
        (
            str(row["example"]),
            int(row["exit_code"]),
            bool(row["expected_failure"]),
            str(row["status"]),
        )
        for row in receipt["results"]
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    candidate = load(args.candidate)
    reference = load(args.reference)
    candidate_outcomes = outcomes(candidate)
    reference_outcomes = outcomes(reference)
    same = (
        candidate.get("status") == "pass"
        and reference.get("status") == "pass"
        and candidate.get("python") == reference.get("python")
        and candidate_outcomes == reference_outcomes
    )
    result = {
        "schema": "juncture-cli-build-comparison-v1",
        "python": candidate.get("python"),
        "candidate": str(args.candidate.resolve()),
        "reference": str(args.reference.resolve()),
        "candidate_builds": len(candidate_outcomes),
        "reference_builds": len(reference_outcomes),
        "same_build_cases_and_outcomes": candidate_outcomes == reference_outcomes,
        "outcomes": [
            {"example": row[0], "exit_code": row[1], "expected_failure": row[2], "status": row[3]}
            for row in candidate_outcomes
        ],
        "status": "pass" if same else "fail",
    }
    args.output.resolve().write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({"status": result["status"], "builds": result["candidate_builds"], "python": result["python"], "receipt": str(args.output.resolve())}))
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
