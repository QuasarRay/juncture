"""Run one package/interpreter matrix with its required test services."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


INVENTORY_TO_SUITE = {
    "checkpoint": "langgraph-checkpoint",
    "checkpoint-conformance": "langgraph-checkpoint-conformance",
    "checkpoint-postgres": "langgraph-checkpoint-postgres",
    "checkpoint-sqlite": "langgraph-checkpoint-sqlite",
    "cli": "langgraph-cli",
    "prebuilt": "langgraph-prebuilt",
    "sdk-py": "langgraph-sdk",
}
RESOURCE_GROUPS = {
    "checkpoint": "checkpoint",
    "checkpoint-postgres": "checkpoint-postgres",
    "prebuilt": "prebuilt",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--python", choices=("3.13", "3.14"), required=True)
    parser.add_argument("--library", choices=sorted(INVENTORY_TO_SUITE), required=True)
    parser.add_argument("--lane", choices=("unit", "integration"), default="unit")
    parser.add_argument("--postgres-version", choices=("15", "16"))
    args = parser.parse_args()
    if args.library == "checkpoint-postgres" and not args.postgres_version:
        parser.error("checkpoint-postgres requires --postgres-version")
    if args.library != "checkpoint-postgres" and args.postgres_version:
        parser.error("--postgres-version is only valid for checkpoint-postgres")

    control = Path(__file__).resolve().parents[3]
    root = control.parent
    version_digits = args.python.replace(".", "")
    work = root / f".juncture-parity-work/clean-origin-340afed-cp{version_digits}"
    suite = INVENTORY_TO_SUITE[args.library]
    environment = work / f"env-{suite}-{args.side}"
    profile = f"postgres{args.postgres_version}" if args.postgres_version else args.library
    evidence = (
        control
        / "Roadmap/evidence/340afed"
        / f"package-matrices-py{version_digits}"
        / profile
        / args.side
    )
    evidence.mkdir(parents=True, exist_ok=True)
    artifacts = evidence / "artifacts"
    matrix_command = [
        str(environment / "bin/python"),
        str(control / "parity/matrix.py"),
        "--side",
        args.side,
        "--python",
        args.python,
        "--library",
        args.library,
        "--lane",
        args.lane,
        "--environment",
        str(environment),
        "--artifacts",
        str(artifacts),
        "--work-root",
        str(work / f"package-matrix-{profile}-py{version_digits}-work"),
    ]
    command = matrix_command
    child_env = os.environ.copy()
    if args.library == "cli":
        shim_directory = work / "cli-compose-shim"
        shim_directory.mkdir(parents=True, exist_ok=True)
        shim = shim_directory / "docker-compose"
        if not shim.is_file():
            shutil.copyfile(
                control / "Roadmap/evidence/340afed/cli-compose-version-shim.sh",
                shim,
            )
            shim.chmod(0o755)
        child_env["PATH"] = str(shim_directory) + os.pathsep + child_env.get("PATH", "")
    resource_group = RESOURCE_GROUPS.get(args.library)
    if resource_group:
        command = [
            sys.executable,
            "-m",
            "parity.resources",
            "--group",
            resource_group,
            "--cwd",
            str(control),
        ]
        if args.postgres_version:
            command.extend(("--postgres-version", args.postgres_version))
        command.extend(("--", *matrix_command))
    result = subprocess.run(
        command,
        cwd=control,
        env=child_env,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    (evidence / "matrix.json").write_text(result.stdout, encoding="utf-8")
    (evidence / "matrix.err.log").write_text(result.stderr, encoding="utf-8")
    try:
        summary = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            f"matrix command returned no valid JSON; see {evidence / 'matrix.err.log'}"
        ) from error
    if resource_group and summary.get("schema") != "juncture-pytest-matrix-run-v1":
        raise RuntimeError("resource wrapper did not return the matrix receipt")
    print(
        json.dumps(
            {
                "library": args.library,
                "side": args.side,
                "python": args.python,
                "lane": args.lane,
                "postgres_version": args.postgres_version,
                "expected_ids": summary.get("expected_ids"),
                "observed_nodes": summary.get("observed_nodes"),
                "status": summary.get("status"),
                "receipt": summary.get("receipt"),
            }
        ),
        flush=True,
    )
    return 0 if result.returncode == 0 and summary.get("status") == "pass" else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError) as error:
        print(f"matrix error: {error}", file=sys.stderr)
        raise SystemExit(2)
