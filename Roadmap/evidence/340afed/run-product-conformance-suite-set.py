"""Run all four product conformance backends for one Python version."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


PROFILES = (("memory", None), ("sqlite", None), ("postgres", "15"), ("postgres", "16"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", choices=("3.13", "3.14"), required=True)
    parser.add_argument("--only-side", choices=("candidate", "reference"))
    args = parser.parse_args()
    control = Path(__file__).resolve().parents[3]
    runner = control / "Roadmap/evidence/340afed/run-product-conformance-interpreter.py"
    sides = (args.only_side,) if args.only_side else ("candidate", "reference")
    records: list[dict[str, object]] = []
    for side in sides:
        for backend, postgres_version in PROFILES:
            command = [
                sys.executable,
                str(runner),
                "--side",
                side,
                "--python",
                args.python,
                "--backend",
                backend,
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
            records.append(record)
            if result.returncode or record.get("status") != "pass":
                return result.returncode or 1
    version_digits = args.python.replace(".", "")
    control_evidence = control / "Roadmap/evidence/340afed/clean"
    suffix = f"-{sides[0]}" if args.only_side else ""
    destination = control_evidence / f"conformance-suite-set-cp{version_digits}{suffix}.json"
    destination.write_text(
        json.dumps(
            {
                "schema": "juncture-product-conformance-suite-set-v1",
                "python": args.python,
                "profiles": records,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"status": "pass", "profiles": len(records), "receipt": str(destination)}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
