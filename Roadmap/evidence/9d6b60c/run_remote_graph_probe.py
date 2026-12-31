"""Run the two upstream Python 3.14 remote-graph E2E cases with local API."""

from __future__ import annotations

import argparse
import json
import os
import signal
import socket
import subprocess
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path


def wait_for_api(base_url: str, process: subprocess.Popen[bytes]) -> None:
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"API exited with status {process.returncode}")
        try:
            with urllib.request.urlopen(f"{base_url}/ok", timeout=2) as response:
                if response.status == 200:
                    return
        except Exception:
            time.sleep(1)
    raise TimeoutError("local API did not become ready")


def stop_process(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        process.wait(timeout=15)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait(timeout=5)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--test-project", type=Path, required=True)
    parser.add_argument("--test-environment", type=Path, required=True)
    parser.add_argument("--api-environment", type=Path, required=True)
    parser.add_argument("--artifact-root", type=Path, required=True)
    args = parser.parse_args()

    base_url = "http://127.0.0.1:2024"
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", 2024)) == 0:
            raise RuntimeError("port 2024 is already occupied")

    langgraph_root = args.source_root / "libs" / "langgraph"
    app_config = langgraph_root / "tests" / "example_app" / "langgraph.json"
    if not app_config.is_file():
        raise FileNotFoundError(f"core API config missing: {app_config}")

    args.artifact_root.mkdir(parents=True, exist_ok=True)
    report = args.artifact_root / f"remote-graph-e2e-5a76179-{args.side}-py314.xml"
    run_log = args.artifact_root / f"remote-graph-e2e-5a76179-{args.side}-py314.log"
    api_log = args.artifact_root / f"remote-graph-api-5a76179-{args.side}-py314.log"
    temp_root = Path("/home/astral/AI/.juncture-parity-work/pytest-tmp-5a76179")
    temp_root.mkdir(parents=True, exist_ok=True)

    api_environment = os.environ.copy()
    api_environment.update(
        {
            "DATABASE_URI": "postgres://postgres:postgres@127.0.0.1:5442/postgres?sslmode=disable",
            "POSTGRES_URI": "postgres://postgres:postgres@127.0.0.1:5442/postgres?sslmode=disable",
            "REDIS_URI": "redis://127.0.0.1:6379",
            "LANGGRAPH_RUNTIME_EDITION": "postgres",
            "LANGGRAPH_AUTH_TYPE": "noop",
            "LANGSMITH_TRACING": "false",
            "FF_OPTIMIZED_STREAMING": "true",
            "LOG_LEVEL": "warning",
            "TMPDIR": str(temp_root),
        }
    )
    api_command = [
        str(args.api_environment / "bin" / "langgraph"),
        "dev",
        "--config",
        str(app_config),
        "--no-browser",
        "--no-reload",
        "--server-log-level",
        "WARNING",
        "--port",
        "2024",
    ]
    test_environment = os.environ.copy()
    test_environment.update(
        {
            "FF_OPTIMIZED_STREAMING": "true",
            "LANGSMITH_TRACING": "false",
            "PYTHONNOUSERSITE": "1",
            "PYTHONPATH": str(Path(__file__).parent),
            "TMPDIR": str(temp_root),
        }
    )
    test_command = [
        str(args.test_environment / "bin" / "python"),
        "-m",
        "pytest",
        "tests/test_remote_graph.py",
        "-vv",
        "-ra",
        "-n",
        "0",
        "-p",
        "unskip_remote_graph_314",
        "-k",
        "test_remote_graph_basic_invoke or test_remote_graph_stream_messages_tuple",
        f"--junitxml={report}",
    ]

    with api_log.open("wb") as log:
        process = subprocess.Popen(
            api_command,
            cwd=langgraph_root,
            env=api_environment,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            wait_for_api(base_url, process)
            completed = subprocess.run(
                test_command,
                cwd=args.test_project,
                env=test_environment,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            run_log.write_text(completed.stdout + completed.stderr, encoding="utf-8")
            if not report.is_file():
                raise RuntimeError(f"pytest report missing; inspect {run_log}")
            root = ET.parse(report).getroot()
            summary = {
                "side": args.side,
                "python": "3.14",
                "status": "pass" if completed.returncode == 0 else "fail",
                "returncode": completed.returncode,
                "tests": sum(1 for _ in root.iter("testcase")),
                "failures": int(root.attrib.get("failures", "0")),
                "errors": int(root.attrib.get("errors", "0")),
                "skipped": int(root.attrib.get("skipped", "0")),
                "report": str(report),
                "run_log": str(run_log),
                "api_log": str(api_log),
                "removed_skip_marker": "SKIP_PYTHON_314 on exactly the two selected upstream test IDs",
            }
            receipt = args.artifact_root / f"remote-graph-e2e-5a76179-{args.side}-py314.json"
            receipt.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(summary, indent=2))
            return completed.returncode
        finally:
            stop_process(process)


if __name__ == "__main__":
    raise SystemExit(main())
