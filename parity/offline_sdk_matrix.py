"""Run the SDK integration matrix against the local, in-memory Agent Server."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

CONTROL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CONTROL_ROOT))

from parity import offline, run


def _stop_process_group(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    if os.name != "nt":
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            return
    else:
        process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        if os.name != "nt":
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            process.kill()
        process.wait()


def _read_events(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    events: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            events.append(json.loads(line))
    return events


def run_sdk_matrix(
    side: str,
    python_version: str,
    test_environment: Path,
    api_environment: Path,
    api_project: Path,
    evidence: Path,
    artifacts: Path,
    work_root: Path,
    *,
    port: int = 2024,
    timeout: int = 3600,
    resume: bool = False,
) -> dict[str, Any]:
    """Run all SDK integration tests with an offline local API process."""

    if side not in {"candidate", "oracle", "reference"}:
        raise ValueError("side must be candidate, oracle, or reference")
    if python_version not in run.VERSIONS:
        raise ValueError(f"unsupported Python version: {python_version}")
    roots = run._pinned_roots()
    resolved_paths = {
        "test environment": test_environment.resolve(strict=True),
        "API environment": api_environment.resolve(strict=True),
        "API project": api_project.resolve(strict=True),
    }
    for label, path in resolved_paths.items():
        if not path.is_dir():
            raise ValueError(f"{label} is not a directory: {path}")
        if any(path.is_relative_to(root) for root in roots):
            raise ValueError(f"{label} must be outside pinned source trees: {path}")
    config = resolved_paths["API project"] / "langgraph.json"
    if not config.is_file():
        raise ValueError(f"the staged SDK API config is missing: {config}")
    test_python = run._environment_python(resolved_paths["test environment"])
    api_cli = resolved_paths["API environment"] / "bin/langgraph"
    if not test_python.is_file() or not api_cli.is_file():
        raise ValueError("the selected environments are missing Python or langgraph")
    actual_version = run._python_version(test_python)
    if ".".join(actual_version.split(".")[:2]) != python_version:
        raise ValueError(
            f"test environment is Python {actual_version}, requested {python_version}"
        )

    evidence = run._outside_sources(evidence, "evidence", roots)
    artifacts = run._outside_sources(artifacts, "artifact", roots)
    work_root = run._outside_sources(work_root, "work", roots)
    evidence.mkdir(parents=True, exist_ok=True)
    artifacts.mkdir(parents=True, exist_ok=True)
    work_root.mkdir(parents=True, exist_ok=True)
    api_log_path = evidence / "api-server.log"
    offline_bootstrap = evidence / ".api-offline-bootstrap"
    server_event_log = offline_bootstrap / "offline-network-events.jsonl"
    (evidence / "runner-error.txt").unlink(missing_ok=True)
    server: subprocess.Popen[bytes] | None = None
    matrix_process: subprocess.CompletedProcess[str] | None = None
    result: dict[str, Any] | None = None
    error: str | None = None
    try:
        environment = os.environ.copy()
        for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
            environment.pop(key, None)
        environment.update(
            {
                "LANGGRAPH_RUNTIME_EDITION": "inmem",
                "LANGSMITH_TRACING": "false",
                "LANGGRAPH_CLI_NO_ANALYTICS": "1",
                "LANGGRAPH_AUTH_TYPE": "noop",
                "LANGGRAPH_NO_VERSION_CHECK": "1",
                "FF_OPTIMIZED_STREAMING": "true",
                "LANGGRAPH_INTEGRATION_URL": f"http://127.0.0.1:{port}",
                "PYTHONPATH": str(CONTROL_ROOT),
            }
        )
        server_event_log = offline.prepare_child_environment(environment, offline_bootstrap)
        server_command = [
            str(api_cli),
            "dev",
            "--config",
            str(config),
            "--no-browser",
            "--no-reload",
            "--server-log-level",
            "WARNING",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ]
        with api_log_path.open("w", encoding="utf-8") as api_log:
            server = subprocess.Popen(
                server_command,
                cwd=resolved_paths["API project"],
                env=environment,
                stdout=api_log,
                stderr=subprocess.STDOUT,
                start_new_session=os.name != "nt",
            )
            ready_url = f"http://127.0.0.1:{port}/ok"
            deadline = time.monotonic() + 180
            while time.monotonic() < deadline:
                if server.poll() is not None:
                    raise RuntimeError(
                        f"local API server exited with status {server.returncode}"
                    )
                try:
                    with urllib.request.urlopen(ready_url, timeout=2) as response:
                        if response.status == 200:
                            break
                except (OSError, urllib.error.URLError):
                    time.sleep(0.5)
            else:
                raise RuntimeError(f"local API server did not become ready at {ready_url}")

            command = [
                str(test_python),
                str(CONTROL_ROOT / "parity/matrix.py"),
                "--side",
                side,
                "--python",
                python_version,
                "--library",
                "sdk-py",
                "--lane",
                "integration",
                "--environment",
                str(resolved_paths["test environment"]),
                "--artifacts",
                str(artifacts),
                "--work-root",
                str(work_root),
                "--offline",
            ]
            if resume:
                command.append("--resume")
            matrix_process = subprocess.run(
                command,
                cwd=CONTROL_ROOT,
                env=environment,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=timeout,
            )
        (evidence / "matrix.stdout.json").write_text(
            matrix_process.stdout, encoding="utf-8"
        )
        (evidence / "matrix.stderr.log").write_text(
            matrix_process.stderr, encoding="utf-8"
        )
        try:
            result = json.loads(matrix_process.stdout)
        except json.JSONDecodeError as parse_error:
            raise RuntimeError("matrix runner did not return valid JSON") from parse_error
        events = _read_events(server_event_log)
        blocked = [event for event in events if event.get("kind") != "simulated_request"]
        result["api_server_blocked_attempts"] = blocked
        result["api_server_simulated_requests"] = [
            event for event in events if event.get("kind") == "simulated_request"
        ]
        result["api_server_command"] = server_command
        result["api_server_log"] = str(api_log_path)
        if blocked:
            result["errors"].append("local API server attempted external network access")
            result["status"] = "fail"
        (evidence / "result.json").write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    except (OSError, RuntimeError, subprocess.TimeoutExpired, ValueError) as run_error:
        error = str(run_error)
        (evidence / "runner-error.txt").write_text(error + "\n", encoding="utf-8")
        if matrix_process is not None:
            (evidence / "matrix.stdout.json").write_text(
                matrix_process.stdout, encoding="utf-8"
            )
            (evidence / "matrix.stderr.log").write_text(
                matrix_process.stderr, encoding="utf-8"
            )
    finally:
        if server is not None:
            _stop_process_group(server)
        events = _read_events(server_event_log)
        blocked = [event for event in events if event.get("kind") != "simulated_request"]
        (evidence / "api-server-offline-network.json").write_text(
            json.dumps(
                {
                    "schema": "juncture-offline-network-v1",
                    "blocked_attempts": blocked,
                    "simulated_requests": [
                        event for event in events if event.get("kind") == "simulated_request"
                    ],
                    "status": "pass" if not blocked else "fail",
                    "guard": "loopback-only Python sockets; child Python and package tools offline",
                },
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        shutil.rmtree(offline_bootstrap, ignore_errors=True)
        if result is not None:
            result["status"] = "pass" if result.get("status") == "pass" and not error and not blocked else "fail"
            if error:
                result.setdefault("errors", []).append(error)
            (evidence / "result.json").write_text(
                json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
    if error:
        raise RuntimeError(error)
    if result is None:
        raise RuntimeError("offline SDK matrix did not produce a result")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "oracle", "reference"), required=True)
    parser.add_argument("--python", choices=sorted(run.VERSIONS), required=True)
    parser.add_argument("--test-environment", type=Path, required=True)
    parser.add_argument("--api-environment", type=Path, required=True)
    parser.add_argument("--api-project", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--artifacts", type=Path, required=True)
    parser.add_argument("--work-root", type=Path, required=True)
    parser.add_argument("--port", type=int, default=2024)
    parser.add_argument("--timeout", type=int, default=3600)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = run_sdk_matrix(
            args.side,
            args.python,
            args.test_environment,
            args.api_environment,
            args.api_project,
            args.evidence,
            args.artifacts,
            args.work_root,
            port=args.port,
            timeout=args.timeout,
            resume=args.resume,
        )
    except (OSError, RuntimeError, ValueError) as error:
        print(f"offline SDK matrix failed: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
