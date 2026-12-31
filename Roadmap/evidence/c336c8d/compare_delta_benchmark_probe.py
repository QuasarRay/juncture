"""Reconcile the 20 manual DeltaChannel scenario keys on both sides."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def keys(rows: list[dict[str, Any]]) -> list[tuple[str, str, int]]:
    return [(row["saver"], row["scenario"], row["turns"]) for row in rows]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
    reference = json.loads(args.reference.read_text(encoding="utf-8"))
    candidate_keys = keys(candidate["rows"])
    reference_keys = keys(reference["rows"])
    expected = {
        (saver, scenario, turns)
        for saver in ("InMemory", "Postgres")
        for scenario in (
            "K=1, freq=50",
            "K=3, freq=50 uniform",
            "K=3, freq=mixed",
            "K=8, freq=50 uniform",
            "K=8, freq=mixed",
        )
        for turns in (100, 500)
    }
    candidate_set = set(candidate_keys)
    reference_set = set(reference_keys)
    passed = (
        candidate["pair"] == reference["pair"]
        and candidate["pair"] == "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e"
        and len(candidate_keys) == len(candidate_set) == 20
        and len(reference_keys) == len(reference_set) == 20
        and candidate_set == reference_set == expected
    )
    receipt = {
        "schema": "juncture-manual-benchmark-compare-v1",
        "pair": candidate["pair"],
        "python": candidate["python"],
        "postgres_image": candidate["postgres_image"],
        "status": "complete" if passed else "fail",
        "expected_ids": 20,
        "candidate_ids": len(candidate_keys),
        "reference_ids": len(reference_keys),
        "candidate_duplicates": len(candidate_keys) - len(candidate_set),
        "reference_duplicates": len(reference_keys) - len(reference_set),
        "missing_candidate": sorted(expected - candidate_set),
        "missing_reference": sorted(expected - reference_set),
        "extra_candidate": sorted(candidate_set - expected),
        "extra_reference": sorted(reference_set - expected),
        "scenario_keys_match": candidate_set == reference_set == expected,
        "candidate": str(args.candidate.resolve()),
        "reference": str(args.reference.resolve()),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
