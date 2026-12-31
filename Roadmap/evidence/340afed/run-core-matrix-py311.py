"""Run the CPython 3.11 core matrix with its required local graph server."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    args = parser.parse_args()
    control = Path(__file__).resolve().parents[3]
    root = control.parent
    work = root / ".juncture-parity-work/clean-origin-340afed-cp311"
    evidence = control / "Roadmap/evidence/340afed/core-py311-full" / args.side
    environment = work / f"core-env-{args.side}"
    python = environment / "bin/python"
    langgraph = environment / "bin/langgraph"
    project = work / f"stage-{args.side}/libs/langgraph/libs/langgraph"
    evidence.mkdir(parents=True, exist_ok=True)
    api_out = (evidence / "api.out.log").open("w", encoding="utf-8")
    api_err = (evidence / "api.err.log").open("w", encoding="utf-8")
    child_env = os.environ.copy()
    child_env.update(
        {
            "NO_DOCKER": "false",
            "LANGGRAPH_TEST_FAST": "0",
            "LANGGRAPH_RUNTIME_EDITION": "inmem",
            "LANGSMITH_TRACING": "false",
            "LANGGRAPH_AUTH_TYPE": "noop",
        }
    )
    api: subprocess.Popen[bytes] | None = None
    try:
        api = subprocess.Popen(
            [
                str(langgraph),
                "dev",
                "--config",
                "tests/example_app/langgraph.json",
                "--no-browser",
                "--no-reload",
                "--server-log-level",
                "WARNING",
                "--port",
                "2024",
            ],
            cwd=project,
            env=child_env,
            stdout=api_out,
            stderr=api_err,
        )
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            if api.poll() is not None:
                raise RuntimeError(f"local graph server exited with {api.returncode}")
            try:
                with urllib.request.urlopen("http://127.0.0.1:2024/ok", timeout=2) as response:
                    if response.status == 200:
                        break
            except Exception:
                time.sleep(1)
        else:
            raise RuntimeError("local graph server did not become ready")

        command = [
            str(python),
            str(control / "parity/matrix.py"),
            "--side",
            args.side,
            "--python",
            "3.11",
            "--library",
            "langgraph",
            "--lane",
            "unit",
            "--environment",
            str(environment),
            "--artifacts",
            str(evidence / "artifacts"),
            "--work-root",
            str(work / "core-py311-full-work"),
        ]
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
            raise RuntimeError("matrix runner did not return valid JSON") from error

        snapshot = subprocess.run(
            [
                str(python),
                str(control / "Roadmap/evidence/340afed/snapshot-sdk-api-processes.py"),
                "--root-pid",
                str(api.pid),
                "--side",
                args.side,
                "--api-environment",
                str(environment),
                "--matrix-receipt",
                str(summary.get("receipt", "")),
                "--output",
                str(evidence / "api-process-snapshot.json"),
            ],
            cwd=control,
            env=child_env,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        (evidence / "api-snapshot.log").write_text(
            snapshot.stdout + snapshot.stderr, encoding="utf-8"
        )
        print(json.dumps({"matrix": summary, "api_snapshot_status": snapshot.returncode}))
        return 0 if result.returncode == 0 and snapshot.returncode == 0 else 1
    finally:
        if api is not None and api.poll() is None:
            api.terminate()
            try:
                api.wait(timeout=10)
            except subprocess.TimeoutExpired:
                api.kill()
                api.wait()
        api_out.close()
        api_err.close()


if __name__ == "__main__":
    raise SystemExit(main())
