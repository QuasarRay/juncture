"""Run the service-enabled core suite on both sides with fresh local services."""

from __future__ import annotations

import argparse
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from parity.resources import ResourceSession


def start_api_server(
    interpreter: Path,
    project: Path,
    environment: dict[str, str],
    log_path: Path,
) -> subprocess.Popen[bytes]:
    with socket.socket() as listener:
        listener.settimeout(0.5)
        if listener.connect_ex(("127.0.0.1", 2024)) == 0:
            raise RuntimeError("LangGraph API port 2024 is already in use")
    command = [
        str(interpreter),
        "-m",
        "langgraph_cli",
        "dev",
        "--config",
        "tests/example_app/langgraph.json",
        "--no-browser",
        "--no-reload",
    ]
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("wb") as log:
        server = subprocess.Popen(
            command,
            cwd=project,
            env=environment,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    deadline = time.monotonic() + 120.0
    while time.monotonic() < deadline:
        if server.poll() is not None:
            detail = log_path.read_text(encoding="utf-8", errors="replace")
            raise RuntimeError(f"LangGraph API server exited early:\n{detail[-8000:]}")
        try:
            with urllib.request.urlopen("http://127.0.0.1:2024/ok", timeout=1.0):
                return server
        except (OSError, urllib.error.URLError):
            time.sleep(0.5)
    stop_api_server(server)
    detail = log_path.read_text(encoding="utf-8", errors="replace")
    raise RuntimeError(f"LangGraph API server did not become ready:\n{detail[-8000:]}")


def stop_api_server(server: subprocess.Popen[bytes]) -> None:
    if server.poll() is not None:
        return
    try:
        os.killpg(server.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        server.wait(timeout=10.0)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(server.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        server.wait()


def run_side(
    side: str,
    project: Path,
    interpreter: Path,
    api_interpreter: Path,
    report: Path,
    pytest_targets: list[str],
) -> int:
    print(f"{side}: starting fresh PostgreSQL and Redis services", flush=True)
    command = [
        str(interpreter),
        "-m",
        "pytest",
        "-q",
        "--snapshot-warn-unused",
        f"--junitxml={report}",
        *pytest_targets,
    ]
    with ResourceSession("core", health_timeout=120.0) as services:
        environment = services.child_environment()
        for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
            environment.pop(key, None)
        environment["LOG_LEVEL"] = "warning"
        server = start_api_server(
            api_interpreter, project, environment, report.with_suffix(".server.log")
        )
        try:
            result = subprocess.run(
                command,
                cwd=project,
                env=environment,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
        finally:
            stop_api_server(server)
    summaries = [
        line.strip()
        for line in result.stdout.splitlines()
        if " passed" in line and " in " in line
    ]
    print(f"{side}: {summaries[-1] if summaries else 'pytest summary missing'}")
    if result.returncode:
        print(result.stdout[-12000:])
        print(result.stderr[-12000:])
    return result.returncode


def absolute_preserving_symlink(path: Path) -> Path:
    """Keep the virtual-environment path so Python can detect its prefix."""
    return Path(os.path.abspath(path))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-project", type=Path, required=True)
    parser.add_argument("--candidate-python", type=Path, required=True)
    parser.add_argument("--candidate-api-python", type=Path)
    parser.add_argument("--candidate-report", type=Path, required=True)
    parser.add_argument("--reference-project", type=Path, required=True)
    parser.add_argument("--reference-python", type=Path, required=True)
    parser.add_argument("--reference-api-python", type=Path)
    parser.add_argument("--reference-report", type=Path, required=True)
    parser.add_argument("--node", action="append", default=[])
    args = parser.parse_args()
    outcomes = []
    pytest_targets = args.node or ["tests"]
    for side in ("candidate", "reference"):
        outcomes.append(
            run_side(
                side,
                getattr(args, f"{side}_project").resolve(strict=True),
                absolute_preserving_symlink(getattr(args, f"{side}_python")),
                absolute_preserving_symlink(
                    getattr(args, f"{side}_api_python")
                    or getattr(args, f"{side}_python")
                ),
                getattr(args, f"{side}_report").resolve(),
                pytest_targets,
            )
        )
    return 0 if all(outcome == 0 for outcome in outcomes) else 1


if __name__ == "__main__":
    raise SystemExit(main())
