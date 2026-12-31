"""Run pinned CLI Compose readiness rows against a loopback-only simulator."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

CONTROL_ROOT = Path(__file__).resolve().parents[3]
WORKSPACE_ROOT = CONTROL_ROOT.parent
INVENTORY = CONTROL_ROOT / "Roadmap" / "inventory" / "other.tsv"
UPSTREAM_SCRIPT = WORKSPACE_ROOT / "langgraph" / ".github" / "scripts" / "run_langgraph_cli_test.py"


def _read_service_rows(python_version: str) -> list[dict[str, str]]:
    rows = []
    for line in INVENTORY.read_text(encoding="utf-8").splitlines()[1:]:
        values = line.split("\t")
        if len(values) < 7 or not values[0].startswith("W"):
            continue
        row = dict(zip(("id", "track", "lane", "case", "source", "target", "check"), values))
        if row["lane"] == f"service-{python_version}":
            rows.append(row)
    return rows


def _interpreter(work_root: Path, side: str, version: str) -> Path:
    if version == "3.11":
        environment = work_root / f"cli-env-{side}"
    elif version == "3.14":
        environment = work_root / f"env-langgraph-cli-{side}"
    else:
        raise ValueError(f"unsupported CLI service interpreter {version}")
    python = environment / "bin" / "python"
    if not python.is_file():
        raise FileNotFoundError(python)
    return python


def _project(work_root: Path, side: str, version: str) -> Path:
    prefix = "fresh-stage-langgraph-cli" if version == "3.11" else "stage-langgraph-cli"
    project = work_root / f"{prefix}-{side}"
    if not (project / "libs" / "cli").is_dir():
        raise FileNotFoundError(project)
    return project


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _write_wrapper(wrapper: Path, python: Path) -> None:
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    wrapper.write_text(
        f"#!/bin/sh\nexec {python} -m parity.compose_simulator \"$@\"\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def run_case(
    *, side: str, version: str, row: dict[str, str], work_root: Path, output_root: Path
) -> dict[str, Any]:
    python = _interpreter(work_root, side, version)
    project = _project(work_root, side, version)
    nested_config = re.search(r"\s-c\s+([^\s|]+)", row["check"])
    config = project / row["target"] / (
        nested_config.group(1) if nested_config else "langgraph.json"
    )
    if not config.is_file():
        raise FileNotFoundError(config)
    if not UPSTREAM_SCRIPT.is_file():
        raise FileNotFoundError(UPSTREAM_SCRIPT)

    case_dir = output_root / row["id"]
    shutil.rmtree(case_dir, ignore_errors=True)
    case_dir.mkdir(parents=True, exist_ok=True)
    port = _free_port()
    with tempfile.TemporaryDirectory(prefix=f"juncture-{row['id'].lower()}-") as temp_name:
        temp_root = Path(temp_name)
        wrapper_dir = temp_root / "bin"
        wrapper = wrapper_dir / "docker"
        _write_wrapper(wrapper, python)
        env = dict(os.environ)
        env["PATH"] = os.pathsep.join(
            [str(wrapper_dir), str(python.parent), env.get("PATH", "")]
        )
        env["PYTHONPATH"] = str(CONTROL_ROOT)
        env["JUNCTURE_OFFLINE_COMPOSE_PORT"] = str(port)
        env["JUNCTURE_OFFLINE_COMPOSE_STATE"] = str(temp_root / "service-state.json")
        env["JUNCTURE_OFFLINE_COMPOSE_EVENTS"] = str(case_dir / "compose-events.jsonl")
        env["JUNCTURE_OFFLINE_COMPOSE_SERVICE_EVENTS"] = str(
            case_dir / "service-events.jsonl"
        )
        env.pop("LANGSMITH_API_KEY", None)
        env.pop("LANGGRAPH_CLOUD_LICENSE_KEY", None)

        # Install the same socket-level egress guard used by the offline pytest lanes.
        if str(CONTROL_ROOT) not in sys.path:
            sys.path.insert(0, str(CONTROL_ROOT))
        from parity.offline import prepare_child_environment

        prepare_child_environment(env, temp_root)
        command = [
            str(python),
            str(UPSTREAM_SCRIPT),
            "--tag",
            row["case"],
            "--config",
            str(config),
            "--port",
            str(port),
        ]
        try:
            process = subprocess.run(
                command,
                cwd=config.parent,
                env=env,
                text=True,
                capture_output=True,
                timeout=90,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            return_code = 124
            timed_out = True
        else:
            stdout, stderr, return_code, timed_out = (
                process.stdout,
                process.stderr,
                process.returncode,
                False,
            )

        events = _read_jsonl(case_dir / "compose-events.jsonl")
        service_events = _read_jsonl(case_dir / "service-events.jsonl")
        network_events = _read_jsonl(temp_root / "offline-network-events.jsonl")
        blocked_attempts = [
            item
            for item in network_events
            if item.get("kind") == "blocked_attempt"
            or (item.get("operation") and item.get("kind") != "simulated_request")
        ]
        commands = [event.get("result") for event in events]
        clean_down = any(
            event.get("result") == "simulated-compose-down" and event.get("clean")
            for event in events
        )
        passed = (
            return_code == 0
            and not timed_out
            and "simulated-compose-up-ready" in commands
            and "simulated-compose-down" in commands
            and clean_down
            and any(x.get("request") == "GET /ok" and x.get("status") == 200 for x in service_events)
            and not blocked_attempts
            and all(x.get("result") != "rejected-unsupported-command" for x in events)
        )
        receipt = {
            "schema": "juncture-cli-offline-service-smoke-v1",
            "id": row["id"],
            "side": side,
            "python": version,
            "tag": row["case"],
            "config": str(config),
            "return_code": return_code,
            "timed_out": timed_out,
            "status": "pass" if passed else "fail",
            "simulator": "loopback Compose readiness protocol; GET /ok only",
            "external_credentials_present": False,
            "external_network_attempts": len(blocked_attempts),
            "compose_events": events,
            "service_events": service_events,
            "stdout": stdout,
            "stderr": stderr,
        }
        (case_dir / "result.json").write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        (case_dir / "stdout.log").write_text(stdout, encoding="utf-8")
        (case_dir / "stderr.log").write_text(stderr, encoding="utf-8")
        return receipt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--python", choices=("3.11", "3.14"), required=True)
    parser.add_argument("--case", help="run one inventory ID such as W002")
    parser.add_argument("--work-root", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    work_root = args.work_root or (
        WORKSPACE_ROOT / ".juncture-parity-work" / f"clean-origin-340afed-cp{args.python.replace('.', '')}"
    )
    output_root = args.output or (
        CONTROL_ROOT
        / "Roadmap"
        / "evidence"
        / "5d2038c"
        / "offline-cli-service-simulator"
        / args.side
        / f"py{args.python.replace('.', '')}"
    )
    output_root = output_root.resolve()
    rows = _read_service_rows(args.python)
    if args.case:
        rows = [row for row in rows if row["id"] == args.case]
        if not rows:
            parser.error(f"{args.case} is not a service row for Python {args.python}")
    results = [
        run_case(
            side=args.side,
            version=args.python,
            row=row,
            work_root=work_root,
            output_root=output_root,
        )
        for row in rows
    ]
    matrix = {
        "schema": "juncture-cli-offline-service-smoke-matrix-v1",
        "side": args.side,
        "python": args.python,
        "expected_ids": len(rows),
        "observed_ids": len(results),
        "passed": sum(item["status"] == "pass" for item in results),
        "failed": [item["id"] for item in results if item["status"] != "pass"],
        "status": "pass" if len(results) == len(rows) and all(item["status"] == "pass" for item in results) else "fail",
        "results": results,
    }
    output_root.mkdir(parents=True, exist_ok=True)
    matrix_path = output_root / "result.json"
    matrix_path.write_text(json.dumps(matrix, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: matrix[key] for key in ("side", "python", "expected_ids", "observed_ids", "passed", "failed", "status")}, indent=2))
    return 0 if matrix["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
