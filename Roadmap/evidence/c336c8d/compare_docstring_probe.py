"""Compare docstring example inventory, outcomes and module provenance."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


PAIR = "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e"
EXPECTED = {
    "postgres": {"E001", "E002", "E003", "E004", "E005"},
    "sqlite": {"E006", "E007", "E008", "E009", "E010"},
    "core": {"E011"},
}


def index(receipt: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {record["id"]: record for record in receipt["records"]}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
    reference = json.loads(args.reference.read_text(encoding="utf-8"))
    group = candidate["group"]
    expected = EXPECTED[group]
    candidate_rows = index(candidate)
    reference_rows = index(reference)
    ids_match = set(candidate_rows) == set(reference_rows) == expected
    outcome_matches: dict[str, bool] = {}
    for example_id in sorted(expected):
        if example_id not in candidate_rows or example_id not in reference_rows:
            outcome_matches[example_id] = False
            continue
        left = candidate_rows[example_id]
        right = reference_rows[example_id]
        outcome_matches[example_id] = (
            left["examples"] == right["examples"]
            and left["attempted"] == right["attempted"]
            and left["failed"] == right["failed"]
            and left["first_failure_kind"] == right["first_failure_kind"]
            and left["source_matches_pinned"] is True
            and right["source_matches_pinned"] is True
        )
    passed = (
        candidate.get("pair") == reference.get("pair") == PAIR
        and candidate.get("group") == reference.get("group") == group
        and candidate.get("side") == "candidate"
        and reference.get("side") == "reference"
        and ids_match
        and all(outcome_matches.values())
    )
    receipt = {
        "schema": "juncture-docstring-example-compare-v1",
        "pair": PAIR,
        "group": group,
        "status": "matched-baseline" if passed else "mismatch",
        "expected_ids": sorted(expected),
        "candidate_pass_count": candidate["pass_count"],
        "candidate_fail_count": candidate["fail_count"],
        "reference_pass_count": reference["pass_count"],
        "reference_fail_count": reference["fail_count"],
        "ids_match": ids_match,
        "outcome_matches": outcome_matches,
        "candidate": str(args.candidate.resolve()),
        "reference": str(args.reference.resolve()),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
