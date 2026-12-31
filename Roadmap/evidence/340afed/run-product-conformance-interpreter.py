"""Run one complete product conformance backend for an interpreter and role."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--python", choices=("3.13", "3.14"), required=True)
    parser.add_argument("--backend", choices=("memory", "sqlite", "postgres"), required=True)
    parser.add_argument("--postgres-version", choices=("15", "16"))
    args = parser.parse_args()
    if (args.backend == "postgres") != (args.postgres_version is not None):
        parser.error("--postgres-version is required only for postgres")

    control = Path(__file__).resolve().parents[3]
    root = control.parent
    version_digits = args.python.replace(".", "")
    work = root / f".juncture-parity-work/clean-origin-340afed-cp{version_digits}"
    suite = {
        "memory": "langgraph-checkpoint",
        "sqlite": "langgraph-checkpoint-sqlite",
        "postgres": "langgraph-checkpoint-postgres",
    }[args.backend]
    environment = work / f"env-{suite}-{args.side}"
    pins = json.loads((control / "parity/pins.json").read_text(encoding="utf-8"))
    source = (control / pins[args.side]["path"]).resolve()
    profile = f"postgres{args.postgres_version}" if args.postgres_version else args.backend
    evidence = control / "Roadmap/evidence/340afed" / f"conformance-callbacks-py{version_digits}"
    evidence.mkdir(parents=True, exist_ok=True)
    output = evidence / f"{args.side}-{profile}.json"
    command = [
        str(environment / "bin/python"),
        "-m",
        "parity.conformance",
        "--candidate" if args.side == "candidate" else "--oracle",
        str(source),
        "--backend",
        args.backend,
        "--profile",
        "product",
        "--all",
        "--output",
        str(output),
    ]
    if args.backend == "postgres":
        wrapped = [
            sys.executable,
            "-m",
            "parity.resources",
            "--group",
            "checkpoint-postgres",
            "--cwd",
            str(control),
            "--postgres-version",
            str(args.postgres_version),
            "--",
            *command,
        ]
    else:
        wrapped = command
    result = subprocess.run(
        wrapped,
        cwd=control,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    (evidence / f"{args.side}-{profile}.log").write_text(
        result.stdout + result.stderr, encoding="utf-8"
    )
    if result.returncode:
        raise RuntimeError(
            f"{args.side} {profile} conformance failed; see {output} and its log"
        )
    report = json.loads(output.read_text(encoding="utf-8"))
    callbacks = [event for event in report.get("events", []) if event.get("event") == "test_result"]
    passed = sum(event.get("passed") is True for event in callbacks)
    failed = sum(event.get("passed") is False for event in callbacks)
    skipped = sum(
        int(result.get("tests_skipped", 0))
        for result in report.get("report", {}).get("results", {}).values()
    )
    print(
        json.dumps(
            {
                "side": args.side,
                "python": args.python,
                "backend": args.backend,
                "postgres_version": args.postgres_version,
                "callbacks": len(callbacks),
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "status": "pass" if failed == 0 else "fail",
                "receipt": str(output),
            }
        ),
        flush=True,
    )
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, json.JSONDecodeError) as error:
        print(f"conformance error: {error}", file=sys.stderr)
        raise SystemExit(2)
