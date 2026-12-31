"""Compare all downstream package unit matrices for a Python version."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def key(record: dict[str, object]) -> tuple[str, str | None]:
    postgres = record.get("postgres_version")
    return str(record.get("library")), None if postgres is None else str(postgres)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", choices=("3.13", "3.14"), required=True)
    args = parser.parse_args()
    control = Path(__file__).resolve().parents[3]
    evidence = control / "Roadmap/evidence/340afed/clean"
    version_digits = args.python.replace(".", "")
    candidate_path = evidence / f"downstream-unit-suite-set-cp{version_digits}-candidate.json"
    reference_path = evidence / f"downstream-unit-suite-set-cp{version_digits}-reference.json"
    candidate = json.loads(candidate_path.read_text(encoding="utf-8"))
    reference = json.loads(reference_path.read_text(encoding="utf-8"))
    reference_by_key = {key(record): record for record in reference["results"]}
    comparisons: list[dict[str, object]] = []

    for candidate_record in candidate["results"]:
        profile_key = key(candidate_record)
        reference_record = reference_by_key.get(profile_key)
        if reference_record is None:
            raise RuntimeError(f"reference matrix is missing profile {profile_key}")
        profile = f"postgres{profile_key[1]}" if profile_key[1] else profile_key[0]
        output = evidence / f"downstream-unit-{profile}-compare-cp{version_digits}.json"
        command = [
            sys.executable,
            "-m",
            "parity.matrix_compare",
            "--candidate",
            str(candidate_record["receipt"]),
            "--reference",
            str(reference_record["receipt"]),
            "--output",
            str(output),
        ]
        result = subprocess.run(
            command,
            cwd=control,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if result.returncode:
            raise RuntimeError(
                f"comparison failed for {profile}; stdout={result.stdout}; stderr={result.stderr}"
            )
        comparison = json.loads(output.read_text(encoding="utf-8"))
        comparisons.append(
            {
                "library": profile_key[0],
                "postgres_version": profile_key[1],
                "expected_ids": comparison.get("expected_ids"),
                "status": comparison.get("status"),
                "comparison": str(output),
            }
        )

    summary = {
        "schema": "juncture-downstream-unit-comparisons-v1",
        "python": args.python,
        "candidate_executions": sum(
            int(record.get("expected_ids", 0)) for record in candidate["results"]
        ),
        "reference_executions": sum(
            int(record.get("expected_ids", 0)) for record in reference["results"]
        ),
        "comparisons": comparisons,
        "status": "pass" if all(row["status"] == "pass" for row in comparisons) else "fail",
    }
    destination = evidence / f"downstream-unit-comparisons-cp{version_digits}.json"
    destination.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": summary["status"], "profiles": len(comparisons), "candidate_executions": summary["candidate_executions"], "reference_executions": summary["reference_executions"], "receipt": str(destination)}))
    return 0 if summary["status"] == "pass" else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, json.JSONDecodeError) as error:
        print(f"matrix comparison error: {error}", file=sys.stderr)
        raise SystemExit(2)
