"""Run one pinned downstream package matrix with offline egress blocked."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

CONTROL_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(CONTROL_ROOT))

from parity.resources import ResourceSession

ENVIRONMENTS = {
    "checkpoint": "checkpoint",
    "checkpoint-conformance": "conformance",
    "checkpoint-postgres": "postgres",
    "checkpoint-sqlite": "sqlite",
    "cli": "cli",
    "prebuilt": "prebuilt",
    "sdk-py": "sdk",
}
RESOURCE_GROUPS = {
    "checkpoint": "checkpoint",
    "checkpoint-postgres": "checkpoint-postgres",
    "prebuilt": "prebuilt",
}


def _write(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--library", choices=tuple(ENVIRONMENTS), required=True)
    parser.add_argument(
        "--python", choices=("3.11", "3.12", "3.13", "3.14"), default="3.12"
    )
    parser.add_argument("--postgres-version", choices=("15", "16"), default="16")
    parser.add_argument("--timeout", type=int, default=2400)
    args = parser.parse_args()

    work = CONTROL_ROOT.parent / ".juncture-parity-work" / (
        "clean-origin-340afed-cp" + args.python.replace(".", "")
    )
    environment = work / f"{ENVIRONMENTS[args.library]}-env-{args.side}"
    evidence = CONTROL_ROOT / "Roadmap/evidence/340afed" / (
        "offline-packages-py" + args.python.replace(".", "")
    ) / args.library
    if args.library == "checkpoint-postgres":
        evidence = evidence / f"postgres{args.postgres_version}"
    evidence = evidence / args.side
    artifacts = evidence / "artifacts"
    matrix_work = evidence / "work"
    executable = environment / "bin/python"
    if not executable.is_file():
        raise SystemExit(f"isolated test interpreter is missing: {executable}")
    artifacts.mkdir(parents=True, exist_ok=True)
    matrix_work.mkdir(parents=True, exist_ok=True)

    group = RESOURCE_GROUPS.get(args.library)
    resources = (
        ResourceSession(group, postgres_version=args.postgres_version)
        if group is not None
        else None
    )
    service_receipt: dict[str, Any] = {
        "group": group,
        "containers": [],
        "network_internal": None,
        "policy": "no service containers for this matrix",
    }
    matrix_result: subprocess.CompletedProcess[str] | None = None
    try:
        child_environment = os.environ.copy()
        if resources is not None:
            resources.start()
            network = resources._docker(
                (
                    "network",
                    "inspect",
                    "--format",
                    "{{.Internal}}",
                    resources._network_name,
                )
            )
            if network.returncode or network.stdout.strip().lower() != "true":
                raise RuntimeError(
                    "test services are not on an internal-only Docker network"
                )
            child_environment = resources.child_environment()
            service_receipt = {
                "group": group,
                "containers": list(resources.created_containers),
                "images": [spec.image for spec in resources._specs],
                "network": resources._network_name,
                "network_internal": True,
                "container_addresses": sorted(resources._container_ips.values()),
                "loopback_relays": sorted(resources._relays),
                "policy": (
                    "internal Docker network; loopback-only relays; cached images"
                ),
            }
        child_environment["LANGGRAPH_CLI_NO_ANALYTICS"] = "1"
        child_environment["LANGSMITH_TRACING"] = "false"
        _write(evidence / "service-containers.json", service_receipt)
        command = [
            str(executable),
            str(CONTROL_ROOT / "parity/matrix.py"),
            "--side",
            args.side,
            "--python",
            args.python,
            "--library",
            args.library,
            "--lane",
            "unit",
            "--environment",
            str(environment),
            "--artifacts",
            str(artifacts),
            "--work-root",
            str(matrix_work),
            "--offline",
        ]
        matrix_result = subprocess.run(
            command,
            cwd=CONTROL_ROOT,
            env=child_environment,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=args.timeout,
        )
        (evidence / "matrix.stdout.json").write_text(
            matrix_result.stdout, encoding="utf-8"
        )
        (evidence / "matrix.stderr.log").write_text(
            matrix_result.stderr, encoding="utf-8"
        )
        _write(evidence / "service-containers.json", service_receipt)
        try:
            summary = json.loads(matrix_result.stdout)
        except json.JSONDecodeError as error:
            raise RuntimeError("matrix runner did not return valid JSON") from error
        summary["service_receipt"] = str(evidence / "service-containers.json")
        _write(evidence / "result.json", summary)
        print(
            json.dumps({"matrix": summary, "runner_exit_code": matrix_result.returncode})
        )
        return 0 if matrix_result.returncode == 0 and summary["status"] == "pass" else 1
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        _write(evidence / "runner-error.json", {"error": str(error)})
        if matrix_result is not None:
            (evidence / "matrix.stdout.json").write_text(
                matrix_result.stdout, encoding="utf-8"
            )
            (evidence / "matrix.stderr.log").write_text(
                matrix_result.stderr, encoding="utf-8"
            )
        print(f"offline package matrix failed: {error}", file=sys.stderr)
        return 2
    finally:
        if resources is not None:
            resources.stop()
            _write(
                evidence / "service-cleanup.json",
                {
                    "containers_remaining": list(resources.created_containers),
                    "network_remaining": resources._network_created,
                },
            )


if __name__ == "__main__":
    raise SystemExit(main())
