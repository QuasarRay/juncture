"""Run the manually skipped RemoteGraph deployment probe against local Agent Server."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

CONTROL_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(CONTROL_ROOT))

from parity import offline as offline_guard

_UUID_GRAPH = "fe096781-5601-53d2-b2f6-0d3403f7e9ca"


def _stop(process: subprocess.Popen[bytes]) -> None:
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
    parser.add_argument("--python", choices=("3.11", "3.12", "3.13", "3.14"), default="3.12")
    parser.add_argument("--port", type=int, default=8123)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument(
        "--adapter-legacy-v2",
        action="store_true",
        help="adapt the stale v2 astream_events call to the supported v2 astream API",
    )
    parser.add_argument(
        "--seed-update-thread",
        action="store_true",
        help="create the thread before the local API's update_state contract check",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="evidence directory; defaults to the historical matched-failure probe",
    )
    args = parser.parse_args()

    control = CONTROL_ROOT
    work = control.parent / ".juncture-parity-work/clean-origin-340afed-cp312"
    client_work_by_python = {
        "3.11": control.parent / ".juncture-parity-work/clean-origin-340afed-cp311",
        "3.12": work,
        "3.13": control.parent / ".juncture-parity-work/clean-origin-340afed-cp313",
        "3.14": control.parent / ".juncture-parity-work/clean-origin-340afed-cp314",
    }
    client_env_name_by_python = {
        "3.11": "core-env-{side}",
        "3.12": "candidate-env" if args.side == "candidate" else "reference-env",
        "3.13": "core-env-{side}",
        "3.14": "core-env-{side}",
    }
    client_work = client_work_by_python[args.python]
    environment_name = client_env_name_by_python[args.python]
    if "{side}" in environment_name:
        environment_name = environment_name.format(side=args.side)
    test_environment = client_work / environment_name
    api_environment = work / (
        "api-env-candidate" if args.side == "candidate" else "api-env-reference-pinned"
    )
    project = control / ".juncture-parity-work" / (
        f"langgraph-{args.side}-stage-exact-cp312/libs/langgraph"
    )
    if args.python == "3.12" and args.adapter_legacy_v2 and args.seed_update_thread:
        default_evidence_name = "offline-remote-probe-local-contract"
    elif args.python == "3.12":
        default_evidence_name = "offline-remote-probe"
    else:
        default_evidence_name = f"offline-remote-probe-py{args.python.replace('.', '')}"
    evidence_root = args.output_dir or control / "Roadmap/evidence/340afed" / default_evidence_name
    evidence = evidence_root / args.side
    evidence.mkdir(parents=True, exist_ok=True)
    app = evidence / "server-app"
    if app.exists():
        import shutil

        shutil.rmtree(app)
    (app / "tests").mkdir(parents=True)
    import shutil

    shutil.copytree(project / "tests/example_app", app / "tests/example_app")
    config = app / ".juncture-offline-remote-simulator.json"
    config_text = json.dumps(
        {
            "$schema": "https://langgra.ph/schema.json",
            "dependencies": ["tests/example_app"],
            "graphs": {
                "agent": "tests/example_app/example_graph.py:app",
                _UUID_GRAPH: "tests/example_app/example_graph.py:app",
            },
        },
        indent=2,
        sort_keys=True,
    ) + "\n"

    for path in (
        test_environment / "bin/python",
        api_environment / "bin/langgraph",
        project / "tests/example_app/example_graph.py",
        project / "tests/test_remote_graph.py",
    ):
        if not path.exists():
            raise SystemExit(f"required local input is missing: {path}")

    api_log = (evidence / "api-server.log").open("w", encoding="utf-8")
    probe_log = evidence / "probe.log"
    bootstrap = evidence / ".offline-bootstrap"
    server: subprocess.Popen[bytes] | None = None
    event_log = bootstrap / "offline-network-events.jsonl"
    try:
        config.write_text(config_text, encoding="utf-8")
        environment = os.environ.copy()
        for key in ("PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
            environment.pop(key, None)
        environment.update(
            {
                "LANGGRAPH_RUNTIME_EDITION": "inmem",
                "LANGSMITH_TRACING": "false",
                "LANGGRAPH_CLI_NO_ANALYTICS": "1",
                "LANGGRAPH_AUTH_TYPE": "noop",
                "LANGGRAPH_NO_VERSION_CHECK": "1",
                "PYTHONPATH": os.pathsep.join((str(project), str(control))),
                "JUNCTURE_OFFLINE_EVENT_LOG": str(event_log),
            }
        )
        os.environ["JUNCTURE_OFFLINE_EVENT_LOG"] = str(event_log)
        offline_guard._install_socket_guard()
        child_environment = environment.copy()
        event_log = offline_guard.prepare_child_environment(child_environment, bootstrap)
        os.environ["JUNCTURE_OFFLINE_EVENT_LOG"] = str(event_log)
        command = [
            str(api_environment / "bin/langgraph"),
            "dev",
            "--config",
            config.name,
            "--no-browser",
            "--no-reload",
            "--server-log-level",
            "WARNING",
            "--port",
            str(args.port),
        ]
        server = subprocess.Popen(
            command,
            cwd=app,
            env=child_environment,
            stdout=api_log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )

        ready_url = f"http://127.0.0.1:{args.port}/ok"
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            if server.poll() is not None:
                raise RuntimeError(f"local Agent Server exited with status {server.returncode}")
            try:
                with urllib.request.urlopen(ready_url, timeout=2) as response:
                    if response.status == 200:
                        break
            except (OSError, urllib.error.URLError):
                time.sleep(0.5)
        else:
            raise RuntimeError(f"local Agent Server did not become ready at {ready_url}")

        probe_environment = child_environment.copy()
        probe_environment["PYTHONPATH"] = os.pathsep.join(
            (str(bootstrap / "offline-python-bootstrap"), str(project), str(control))
        )
        probe_lines = ["import asyncio"]
        if args.adapter_legacy_v2:
            probe_lines.extend(
                [
                    "from langgraph.pregel.remote import RemoteGraph",
                    "_original = RemoteGraph.astream_events",
                    "def _v2_compat(self, input, config=None, *, version='v2', **kwargs):",
                    "    if version in ('v1', 'v2'):",
                    "        return self.astream(input, config, version=version, **kwargs)",
                    "    return _original(self, input, config, version=version, **kwargs)",
                    "RemoteGraph.astream_events = _v2_compat",
                ]
            )
        probe_lines.append("from tests.test_remote_graph import test_langgraph_cloud_integration")
        if args.seed_update_thread:
            probe_lines.extend(
                [
                    "from langgraph_sdk import get_client",
                    "async def _run_local_contract():",
                    "    client = get_client(url='http://127.0.0.1:" + str(args.port) + "')",
                    "    await client.threads.create(thread_id='6645e002-ed50-4022-92a3-d0d186fdf812', graph_id='agent')",
                    "    await test_langgraph_cloud_integration()",
                    "    await client.http.client.aclose()",
                    "asyncio.run(_run_local_contract())",
                ]
            )
        else:
            probe_lines.append("asyncio.run(test_langgraph_cloud_integration())")
        probe_code = "\n".join(probe_lines) + "\n"
        probe = subprocess.run(
            [
                str(test_environment / "bin/python"),
                "-c",
                probe_code,
            ],
            cwd=project,
            env=probe_environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=args.timeout,
            check=False,
        )
        probe_log.write_text(
            probe.stdout + ("\n" if probe.stdout and probe.stderr else "") + probe.stderr,
            encoding="utf-8",
        )
        blocked_attempts = []
        if event_log.is_file():
            blocked_attempts = [
                json.loads(line)
                for line in event_log.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
        summary = {
            "schema": "juncture-offline-remote-probe-v1",
            "side": args.side,
            "python": args.python,
            "test": "tests/test_remote_graph.py::test_langgraph_cloud_integration",
            "test_file_sha256": hashlib.sha256(
                (project / "tests/test_remote_graph.py").read_bytes()
            ).hexdigest(),
            "test_adapter": "astream_events-v2-to-astream-v2" if args.adapter_legacy_v2 else None,
            "precreated_update_thread": args.seed_update_thread,
            "server": "local langgraph dev with the upstream deterministic example graph",
            "server_url": f"http://127.0.0.1:{args.port}",
            "server_command": command,
            "test_returncode": probe.returncode,
            "blocked_attempts": blocked_attempts,
            "status": "pass" if probe.returncode == 0 and not blocked_attempts else "fail",
            "probe_log": str(probe_log),
            "api_server_log": str(evidence / "api-server.log"),
        }
        (evidence / "result.json").write_text(
            json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0 if summary["status"] == "pass" else 1
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        (evidence / "runner-error.txt").write_text(str(error) + "\n", encoding="utf-8")
        print(f"offline RemoteGraph probe failed: {error}", file=sys.stderr)
        return 2
    finally:
        if server is not None:
            _stop(server)
        api_log.close()
        config.unlink(missing_ok=True)
        shutil.rmtree(bootstrap, ignore_errors=True)
        shutil.rmtree(app, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
