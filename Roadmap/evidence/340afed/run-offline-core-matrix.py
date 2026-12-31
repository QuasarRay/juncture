"""Run one complete LangGraph core unit matrix with outbound sockets blocked."""

from __future__ import annotations

import argparse
import json
import os
import signal
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

CONTROL_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(CONTROL_ROOT))

from parity import offline as offline_guard
from parity.resources import ResourceSession


def stop_process_group(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--library", choices=("langgraph", "sdk-py"), default="langgraph")
    parser.add_argument("--lane", choices=("unit", "integration"), default="unit")
    parser.add_argument("--port", type=int, default=2024)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()

    control = CONTROL_ROOT
    workspace = control.parent
    work = workspace / ".juncture-parity-work/clean-origin-340afed-cp312"
    if args.library == "langgraph":
        test_environment = work / (
            "candidate-env" if args.side == "candidate" else "reference-env"
        )
        project = control / ".juncture-parity-work" / (
            f"langgraph-{args.side}-stage-exact-cp312/libs/langgraph"
        )
        evidence = control / "Roadmap/evidence/340afed/offline-core-py312" / args.side
    else:
        test_environment = work / f"sdk-env-{args.side}"
        project = work / f"sdk-stage-{args.side}/libs/sdk-py"
        api_project = project / "integration"
        api_environment = work / f"sdk-api-env-{args.side}"
        evidence = control / "Roadmap/evidence/340afed/offline-e2e-py312" / args.side
        api_config = "langgraph.json"
    if args.library == "langgraph":
        api_environment = work / (
            "api-env-candidate" if args.side == "candidate" else "api-env-reference-pinned"
        )
        api_project = control / ".juncture-parity-work" / (
            f"langgraph-{args.side}-stage-exact-cp312/libs/langgraph"
        )
        api_config = "tests/example_app/langgraph.json"
    artifacts = evidence / "artifacts"
    matrix_work = evidence / "work"
    evidence.mkdir(parents=True, exist_ok=True)

    for path in (
        test_environment / "bin/python",
        api_environment / "bin/langgraph",
        api_project / api_config,
    ):
        if not path.exists():
            raise SystemExit(f"required local input is missing: {path}")

    api_log = (evidence / "api-server.log").open("w", encoding="utf-8")
    resources = ResourceSession("core", health_timeout=120)
    server: subprocess.Popen[bytes] | None = None
    offline_bootstrap = evidence / ".api-offline-bootstrap"
    server_event_log = offline_bootstrap / "offline-network-events.jsonl"
    matrix_result: subprocess.CompletedProcess[str] | None = None
    try:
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
            raise RuntimeError("the disposable service network is not internal-only")
        (evidence / "service-containers.json").write_text(
            json.dumps(
                {
                    "group": args.library,
                    "containers": list(resources.created_containers),
                    "images": ["postgres:16", "redis:7-alpine"],
                    "network": resources._network_name,
                    "network_internal": True,
                    "container_addresses": sorted(resources._container_ips.values()),
                    "loopback_relays": sorted(resources._relays),
                    "network_policy": "internal Docker network; loopback-only relays; cached images",
                },
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        environment = resources.child_environment()
        for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
            environment.pop(key, None)
        environment.update(
            {
                "LANGGRAPH_RUNTIME_EDITION": "inmem",
                "LANGSMITH_TRACING": "false",
                # The CLI starts an analytics thread unless explicitly disabled.
                # Keep the canonical CLI path under test while making the local
                # server wholly self-contained and deterministic offline.
                "LANGGRAPH_CLI_NO_ANALYTICS": "1",
                "LANGGRAPH_AUTH_TYPE": "noop",
                "LANGGRAPH_NO_VERSION_CHECK": "1",
                "PYTHONPATH": str(control),
            }
        )
        if args.library == "sdk-py":
            environment["LANGGRAPH_INTEGRATION_URL"] = f"http://127.0.0.1:{args.port}"
            environment["FF_OPTIMIZED_STREAMING"] = "true"
        server_event_log = offline_guard.prepare_child_environment(
            environment, offline_bootstrap
        )
        server_command = [
            str(api_environment / "bin/langgraph"),
            "dev",
            "--config",
            api_config,
            "--no-browser",
            "--no-reload",
            "--server-log-level",
            "WARNING",
            "--port",
            str(args.port),
        ]
        server = subprocess.Popen(
            server_command,
            cwd=api_project,
            env=environment,
            stdout=api_log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        ready_url = f"http://127.0.0.1:{args.port}/ok"
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            if server.poll() is not None:
                raise RuntimeError(f"local API server exited with status {server.returncode}")
            try:
                with urllib.request.urlopen(ready_url, timeout=2) as response:
                    if response.status == 200:
                        break
            except (OSError, urllib.error.URLError):
                time.sleep(0.5)
        else:
            raise RuntimeError(f"local API server did not become ready at {ready_url}")

        matrix_command = [
            str(test_environment / "bin/python"),
            str(control / "parity/matrix.py"),
            "--side",
            args.side,
            "--python",
            "3.12",
            "--library",
            args.library,
            "--lane",
            args.lane,
            "--environment",
            str(test_environment),
            "--artifacts",
            str(artifacts),
            "--work-root",
            str(matrix_work),
            "--offline",
        ]
        matrix_result = subprocess.run(
            matrix_command,
            cwd=control,
            env=environment,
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
        try:
            summary = json.loads(matrix_result.stdout)
        except json.JSONDecodeError as error:
            raise RuntimeError("matrix runner did not return valid JSON") from error
        server_blocked_attempts = []
        if server_event_log.is_file():
            server_blocked_attempts = [
                json.loads(line)
                for line in server_event_log.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
        summary["api_server_blocked_attempts"] = server_blocked_attempts
        if server_blocked_attempts:
            summary["errors"].append("local API server attempted external network access")
            summary["status"] = "fail"
        summary["api_server_command"] = server_command
        summary["api_server_log"] = str(evidence / "api-server.log")
        (evidence / "result.json").write_text(
            json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        print(json.dumps({"matrix": summary, "runner_exit_code": matrix_result.returncode}))
        return (
            0
            if matrix_result.returncode == 0 and summary["status"] == "pass"
            else 1
        )
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        (evidence / "runner-error.txt").write_text(str(error) + "\n", encoding="utf-8")
        if matrix_result is not None:
            (evidence / "matrix.stdout.json").write_text(
                matrix_result.stdout, encoding="utf-8"
            )
            (evidence / "matrix.stderr.log").write_text(
                matrix_result.stderr, encoding="utf-8"
            )
        print(f"offline core matrix failed: {error}", file=sys.stderr)
        return 2
    finally:
        if server is not None:
            stop_process_group(server)
        api_log.close()
        resources.stop()
        blocked_attempts = []
        if server_event_log.is_file():
            blocked_attempts = [
                json.loads(line)
                for line in server_event_log.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
        (evidence / "api-server-offline-network.json").write_text(
            json.dumps(
                {
                    "schema": "juncture-offline-network-v1",
                    "blocked_attempts": blocked_attempts,
                    "status": "pass" if not blocked_attempts else "fail",
                    "guard": "loopback-only Python sockets; child Python and package tools offline",
                },
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        shutil.rmtree(offline_bootstrap, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
