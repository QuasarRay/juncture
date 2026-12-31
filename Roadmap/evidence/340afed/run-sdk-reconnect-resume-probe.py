"""Probe remote-agent resume after a client closes its first stream handle."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

CONTROL_ROOT = Path(__file__).resolve().parents[3]
WORKSPACE_ROOT = CONTROL_ROOT.parent
WORK_ROOT = WORKSPACE_ROOT / ".juncture-parity-work" / "clean-origin-340afed-cp312"
EXPECTED = ["streamed", "tool", "asked", "sub"]

PROBE_SCRIPT = '''from __future__ import annotations

import asyncio
import contextlib
import time

from _common import ASSISTANT_ID, make_async_client, make_sync_client

EXPECTED = ["streamed", "tool", "asked", "sub"]


async def run_async() -> None:
    threads, raw = make_async_client()
    try:
        async with threads.stream(assistant_id=ASSISTANT_ID) as thread:
            await thread.run.start(input={"messages": [], "value": "init", "items": []})
            values = thread.values.__aiter__()
            first = None
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                snapshot = await asyncio.wait_for(values.__anext__(), 15)
                if snapshot.get("items"):
                    first = snapshot
                    break
            assert isinstance(first, dict), "run did not emit a non-empty snapshot"
            original = thread._shared_stream
            assert original is not None, "no shared SSE stream was opened"
            cursor_at_close = thread._cursor
            assert cursor_at_close is not None and cursor_at_close > 0, cursor_at_close
            await original.close()
            with contextlib.suppress(Exception):
                await values.aclose()

            async with threads.stream(
                thread_id=thread.thread_id, assistant_id=ASSISTANT_ID
            ) as recovery:
                deadline = time.monotonic() + 20
                while not recovery.interrupted and time.monotonic() < deadline:
                    await asyncio.sleep(0.05)
                assert recovery.interrupted and recovery.interrupts, (
                    "resumed handle did not observe the durable interrupt"
                )
                await recovery.run.respond("yes")

            final = await asyncio.wait_for(thread.output, 20)
            assert final.get("items") == EXPECTED, final
            print({"mode": "async", "cursor_at_close": cursor_at_close, "first_snapshot": first, "final_items": final.get("items"), "status": "pass"})
    finally:
        await raw.aclose()


def run_sync() -> None:
    threads, raw = make_sync_client()
    try:
        with threads.stream(assistant_id=ASSISTANT_ID) as thread:
            thread.run.start(input={"messages": [], "value": "init", "items": []})
            values = iter(thread.values)
            first = None
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                snapshot = next(values)
                if snapshot.get("items"):
                    first = snapshot
                    break
            assert isinstance(first, dict), "run did not emit a non-empty snapshot"
            controller = thread._controller
            original = controller._shared_stream
            assert original is not None, "no shared SSE stream was opened"
            cursor_at_close = controller._cursor
            assert cursor_at_close is not None and cursor_at_close > 0, cursor_at_close
            original.close()
            with contextlib.suppress(Exception):
                values.close()

            with threads.stream(
                thread_id=thread.thread_id, assistant_id=ASSISTANT_ID
            ) as recovery:
                deadline = time.monotonic() + 20
                while not recovery.interrupted and time.monotonic() < deadline:
                    time.sleep(0.05)
                assert recovery.interrupted and recovery.interrupts, (
                    "resumed handle did not observe the durable interrupt"
                )
                recovery.run.respond("yes")

            final = thread.output
            assert final.get("items") == EXPECTED, final
            print({"mode": "sync", "cursor_at_close": cursor_at_close, "first_snapshot": first, "final_items": final.get("items"), "status": "pass"})
    finally:
        with contextlib.suppress(Exception):
            raw.close()


if __name__ == "__main__":
    asyncio.run(run_async())
    run_sync()
'''


def _wait_api(url: str, process: subprocess.Popen[Any], timeout: float = 90) -> None:
    deadline = time.monotonic() + timeout
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"API worker exited early with {process.returncode}")
        try:
            with urllib.request.urlopen(f"{url}/ok", timeout=1) as response:
                if response.status == 200:
                    return
        except (OSError, urllib.error.URLError) as exc:
            last_error = exc
        time.sleep(0.2)
    raise RuntimeError(f"local API did not become ready: {last_error}")


def _read_events(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def run_side(side: str, output_root: Path) -> dict[str, Any]:
    source = WORK_ROOT / f"sdk-stage-{side}" / "libs" / "sdk-py" / "integration"
    sdk_python = WORK_ROOT / f"sdk-env-{side}" / "bin" / "python"
    api_command = WORK_ROOT / f"sdk-api-env-{side}" / "bin" / "langgraph"
    if not source.is_dir() or not sdk_python.is_file() or not api_command.is_file():
        raise FileNotFoundError(f"incomplete pinned SDK inputs for {side}")

    run_root = output_root / side
    if run_root.exists():
        shutil.rmtree(run_root)
    app = run_root / "app"
    shutil.copytree(source, app)
    script = app / "scripts" / "reconnect_resume_probe.py"
    script.write_text(PROBE_SCRIPT, encoding="utf-8")
    api_out = run_root / "api.out.log"
    api_err = run_root / "api.err.log"
    client_out = run_root / "client.out.log"
    client_err = run_root / "client.err.log"
    env = dict(os.environ)
    env.update(
        {
            "LANGGRAPH_RUNTIME_EDITION": "inmem",
            "LANGSMITH_TRACING": "false",
            "LANGGRAPH_AUTH_TYPE": "noop",
            "LANGGRAPH_INTEGRATION_URL": "http://127.0.0.1:2024",
            "LANGGRAPH_NO_VERSION_CHECK": "true",
            "FF_OPTIMIZED_STREAMING": "true",
            "LANGGRAPH_CLI_DISABLE_ANALYTICS": "1",
            "UV_OFFLINE": "1",
            "PIP_NO_INDEX": "1",
            "CARGO_NET_OFFLINE": "true",
            "YARN_OFFLINE": "1",
            "npm_config_offline": "true",
        }
    )
    if str(CONTROL_ROOT) not in env.get("PYTHONPATH", ""):
        env["PYTHONPATH"] = str(CONTROL_ROOT) + (
            os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
        )
    if str(CONTROL_ROOT) not in sys.path:
        sys.path.insert(0, str(CONTROL_ROOT))
    from parity.offline import prepare_child_environment

    network_events = prepare_child_environment(env, run_root)
    api = subprocess.Popen(
        [
            str(api_command),
            "dev",
            "--config",
            "langgraph.json",
            "--no-browser",
            "--no-reload",
            "--server-log-level",
            "WARNING",
            "--port",
            "2024",
        ],
        cwd=app,
        env=env,
        stdout=api_out.open("w", encoding="utf-8"),
        stderr=api_err.open("w", encoding="utf-8"),
        start_new_session=True,
    )
    try:
        _wait_api("http://127.0.0.1:2024", api)
        client = subprocess.run(
            [str(sdk_python), str(script)],
            cwd=script.parent,
            env=env,
            text=True,
            capture_output=True,
            timeout=90,
            check=False,
        )
        client_out.write_text(client.stdout, encoding="utf-8")
        client_err.write_text(client.stderr, encoding="utf-8")
        events = _read_events(network_events)
        blocked = [
            event
            for event in events
            if event.get("kind") == "blocked_attempt"
            or (event.get("operation") and event.get("kind") != "simulated_request")
        ]
        passed = client.returncode == 0 and not blocked
        result = {
            "schema": "juncture-sdk-reconnect-resume-probe-v1",
            "pair_commit": "340afed07e1b7e40544f5cfdf6a2e02ecd50a39b",
            "side": side,
            "python": "3.12.16",
            "runtime": "inmem",
            "status": "pass" if passed else "fail",
            "return_code": client.returncode,
            "external_network_attempts": len(blocked),
            "network_events": events,
            "stdout": client.stdout,
            "stderr": client.stderr,
            "api_stdout": str(api_out),
            "api_stderr": str(api_err),
        }
    finally:
        if api.poll() is None:
            api.terminate()
            try:
                api.wait(timeout=10)
            except subprocess.TimeoutExpired:
                api.kill()
                api.wait(timeout=10)
    (run_root / "result.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference", "both"), default="both")
    parser.add_argument(
        "--output",
        type=Path,
        default=CONTROL_ROOT / "Roadmap" / "evidence" / "340afed" / "sdk-reconnect-resume-probe",
    )
    args = parser.parse_args(argv)
    sides = ("candidate", "reference") if args.side == "both" else (args.side,)
    results = [run_side(side, args.output) for side in sides]
    report = {
        "schema": "juncture-sdk-reconnect-resume-pair-v1",
        "expected_sides": len(sides),
        "observed_sides": len(results),
        "candidate_reference_match": len(results) != 2 or results[0]["status"] == results[1]["status"],
        "status": "pass" if len(results) == len(sides) and all(item["status"] == "pass" for item in results) else "fail",
        "results": results,
    }
    if len(results) == 2 and not report["candidate_reference_match"]:
        report["status"] = "fail"
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "pair.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("expected_sides", "observed_sides", "candidate_reference_match", "status")}, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
