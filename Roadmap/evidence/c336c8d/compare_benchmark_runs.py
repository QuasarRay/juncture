"""Compare names and coverage in paired pyperf JSON outputs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    names = [entry["metadata"]["name"] for entry in value["benchmarks"]]
    if len(names) != len(set(names)):
        raise ValueError(f"duplicate benchmark names in {path}")
    return {"data": value, "names": names}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    candidate = load(args.candidate)
    reference = load(args.reference)
    candidate_data = candidate["data"]
    reference_data = reference["data"]
    candidate_names = set(candidate["names"])
    reference_names = set(reference["names"])
    same_host = (
        candidate_data["metadata"]["platform"]
        == reference_data["metadata"]["platform"]
        and candidate_data["metadata"]["cpu_model_name"]
        == reference_data["metadata"]["cpu_model_name"]
        and candidate_data["metadata"]["python_version"]
        == reference_data["metadata"]["python_version"]
    )
    passed = (
        len(candidate_names) == 61
        and len(reference_names) == 61
        and candidate_names == reference_names
        and same_host
    )
    receipt = {
        "schema": "juncture-benchmark-coverage-compare-v1",
        "pair": "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e",
        "profile": "pyperf --fast",
        "status": "pass" if passed else "fail",
        "candidate_count": len(candidate["names"]),
        "reference_count": len(reference["names"]),
        "candidate_names": candidate["names"],
        "reference_names": reference["names"],
        "missing_candidate": sorted(reference_names - candidate_names),
        "extra_candidate": sorted(candidate_names - reference_names),
        "same_python_platform_and_cpu": same_host,
        "candidate": str(args.candidate.resolve()),
        "reference": str(args.reference.resolve()),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key.endswith("count") or key in {"profile", "status", "same_python_platform_and_cpu"}}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
