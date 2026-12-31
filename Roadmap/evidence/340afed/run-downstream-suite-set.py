"""Run all downstream package unit matrices for one Python version."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


PROFILES = (
    ("checkpoint", None),
    ("checkpoint-conformance", None),
    ("checkpoint-postgres", "15"),
    ("checkpoint-postgres", "16"),
    ("checkpoint-sqlite", None),
    ("cli", None),
    ("prebuilt", None),
    ("sdk-py", None),
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", choices=("3.13", "3.14"), required=True)
    parser.add_argument("--only-side", choices=("candidate", "reference"))
    args = parser.parse_args()
    control = Path(__file__).resolve().parents[3]
    runner = control / "Roadmap/evidence/340afed/run-downstream-matrix.py"
    sides = (args.only_side,) if args.only_side else ("candidate", "reference")
    results: list[dict[str, object]] = []
    for side in sides:
        for library, postgres_version in PROFILES:
            profile = f"postgres{postgres_version}" if postgres_version else library
            previous = sorted(
                (
                    control
                    / "Roadmap/evidence/340afed"
                    / f"package-matrices-py{args.python.replace('.', '')}"
                    / profile
                    / side
                    / "artifacts"
                ).glob("MATRIX-*.json"),
                key=lambda path: path.stat().st_mtime,
            )
            if previous:
                try:
                    prior = json.loads(previous[-1].read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    prior = {}
                if (
                    prior.get("status") == "pass"
                    and prior.get("python") == args.python
                    and prior.get("library") == library
                    and prior.get("lane") == "unit"
                ):
                    results.append(
                        {
                            "library": library,
                            "side": side,
                            "python": args.python,
                            "lane": "unit",
                            "postgres_version": postgres_version,
                            "expected_ids": prior.get("expected_ids"),
                            "observed_nodes": prior.get("observed_nodes"),
                            "status": prior.get("status"),
                            "receipt": str(previous[-1]),
                        }
                    )
                    print(
                        json.dumps(
                            {
                                "library": library,
                                "side": side,
                                "python": args.python,
                                "lane": "unit",
                                "postgres_version": postgres_version,
                                "status": "pass",
                                "receipt": str(previous[-1]),
                                "reused": True,
                            }
                        ),
                        flush=True,
                    )
                    continue
            command = [
                sys.executable,
                str(runner),
                "--side",
                side,
                "--python",
                args.python,
                "--library",
                library,
            ]
            if postgres_version:
                command.extend(("--postgres-version", postgres_version))
            result = subprocess.run(
                command,
                cwd=control,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            if result.stdout:
                print(result.stdout.strip(), flush=True)
            if result.stderr:
                print(result.stderr.strip(), file=sys.stderr, flush=True)
            try:
                record = json.loads(result.stdout)
            except json.JSONDecodeError:
                return result.returncode or 2
            results.append(record)
            if result.returncode or record.get("status") != "pass":
                return result.returncode or 1
    version_digits = args.python.replace(".", "")
    evidence = control / "Roadmap/evidence/340afed/clean"
    summary = {
        "schema": "juncture-downstream-unit-suite-set-v1",
        "python": args.python,
        "results": results,
    }
    suffix = f"-{sides[0]}" if args.only_side else ""
    destination = evidence / f"downstream-unit-suite-set-cp{version_digits}{suffix}.json"
    destination.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "pass", "count": len(results), "receipt": str(destination)}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
