"""Compare all product conformance backends for one Python version."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", choices=("3.13", "3.14"), required=True)
    args = parser.parse_args()
    control = Path(__file__).resolve().parents[3]
    clean = control / "Roadmap/evidence/340afed/clean"
    version_digits = args.python.replace(".", "")
    def load_side(side: str) -> dict[str, object]:
        split_receipt = clean / f"conformance-suite-set-cp{version_digits}-{side}.json"
        combined_receipt = clean / f"conformance-suite-set-cp{version_digits}.json"
        receipt = split_receipt if split_receipt.exists() else combined_receipt
        data = json.loads(receipt.read_text(encoding="utf-8"))
        if receipt == combined_receipt:
            data["profiles"] = [
                row for row in data["profiles"] if row.get("side") == side
            ]
        return data

    candidate = load_side("candidate")
    reference = load_side("reference")
    reference_by_profile = {
        (row["backend"], row.get("postgres_version")): row for row in reference["profiles"]
    }
    evidence = control / "Roadmap/evidence/340afed" / f"conformance-callbacks-py{version_digits}"
    comparisons: list[dict[str, object]] = []
    for candidate_row in candidate["profiles"]:
        profile_key = (candidate_row["backend"], candidate_row.get("postgres_version"))
        reference_row = reference_by_profile.get(profile_key)
        if reference_row is None:
            raise RuntimeError(f"missing reference conformance profile {profile_key}")
        label = f"postgres{profile_key[1]}" if profile_key[1] else str(profile_key[0])
        output = evidence / f"compare-{label}.json"
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "parity.conformance_compare",
                "--candidate",
                str(candidate_row["receipt"]),
                "--oracle",
                str(reference_row["receipt"]),
                "--output",
                str(output),
            ],
            cwd=control,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if result.returncode:
            raise RuntimeError(
                f"conformance comparison failed for {label}: {result.stdout} {result.stderr}"
            )
        comparison = json.loads(output.read_text(encoding="utf-8"))
        comparison_passed = all(
            comparison.get(field) is True
            for field in (
                "callbacks_reconciled",
                "capabilities_and_events_match",
                "source_paths_match",
            )
        )
        comparisons.append(
            {
                "backend": profile_key[0],
                "postgres_version": profile_key[1],
                "callbacks": candidate_row.get("callbacks"),
                "status": "pass" if comparison_passed else "fail",
                "comparison": str(output),
            }
        )
    summary = {
        "schema": "juncture-product-conformance-comparisons-v1",
        "python": args.python,
        "candidate_callbacks": sum(int(row.get("callbacks", 0)) for row in candidate["profiles"]),
        "reference_callbacks": sum(int(row.get("callbacks", 0)) for row in reference["profiles"]),
        "comparisons": comparisons,
        "status": "pass" if all(row["status"] == "pass" for row in comparisons) else "fail",
    }
    destination = clean / f"conformance-comparisons-cp{version_digits}.json"
    destination.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": summary["status"], "callbacks_per_side": summary["candidate_callbacks"], "profiles": len(comparisons), "receipt": str(destination)}))
    return 0 if summary["status"] == "pass" else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, json.JSONDecodeError) as error:
        print(f"conformance comparison error: {error}", file=sys.stderr)
        raise SystemExit(2)
