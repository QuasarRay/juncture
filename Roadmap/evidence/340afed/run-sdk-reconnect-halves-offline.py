"""Run the unchanged S013/S014 reconnect scripts with an independent responder.

The upstream helper listens for an interrupt on the same thread stream that
the reconnect scenario closes. This runner keeps the test body unchanged and
patches only the responder fixture so it observes the durable interrupt on a
second local stream. Both candidate and pinned reference run behind the
offline socket guard.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

CONTROL_ROOT = Path(__file__).resolve().parents[3]
WORK_ROOT = CONTROL_ROOT.parent / ".juncture-parity-work"
EVIDENCE_ROOT = CONTROL_ROOT / "Roadmap" / "evidence" / "340afed"
EXPECTED = ["streamed", "tool", "asked", "sub"]
CLIENT_INPUTS = {
    "3.11": ("cp311", "fresh-stage-langgraph-sdk", "sdk-py-env"),
    "3.12": ("cp312", "sdk-stage", "sdk-env"),
    "3.13": ("cp313", "stage-langgraph-sdk", "env-langgraph-sdk"),
    "3.14": ("cp314", "stage-langgraph-sdk", "env-langgraph-sdk"),
}

RUNNER_SOURCE = '''from __future__ import annotations

import argparse
import asyncio
import threading
import time

from _common import ASSISTANT_ID, check_api_reachable, make_async_client, make_sync_client
import test_reconnect

SYNC_RESPONDER_ERRORS: list[str] = []


async def independent_async_responder(thread, response="yes"):
    threads, raw = make_async_client()
    try:
        async with threads.stream(
            thread_id=thread.thread_id, assistant_id=ASSISTANT_ID
        ) as observer:
            deadline = time.monotonic() + 30
            while not observer.interrupted and time.monotonic() < deadline:
                await asyncio.sleep(0.05)
            assert observer.interrupted and observer.interrupts, (
                "independent stream did not observe the durable interrupt"
            )
            await observer.run.respond(response)
    finally:
        await raw.aclose()


def independent_sync_responder(thread, response="yes"):
    def observe_and_respond():
        threads, raw = make_sync_client()
        try:
            with threads.stream(
                thread_id=thread.thread_id, assistant_id=ASSISTANT_ID
            ) as observer:
                deadline = time.monotonic() + 30
                while not observer.interrupted and time.monotonic() < deadline:
                    time.sleep(0.05)
                assert observer.interrupted and observer.interrupts, (
                    "independent stream did not observe the durable interrupt"
                )
                observer.run.respond(response)
        except BaseException as error:
            SYNC_RESPONDER_ERRORS.append(repr(error))
        finally:
            raw.close()

    responder = threading.Thread(
        target=observe_and_respond, daemon=True, name="independent-auto-respond"
    )
    responder.start()
    return responder


test_reconnect.auto_respond_async = independent_async_responder
test_reconnect.auto_respond_sync = independent_sync_responder
check_api_reachable()

parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=("async", "sync"))
mode = parser.parse_args().mode
if mode == "async":
    asyncio.run(test_reconnect.run_async())
else:
    test_reconnect.run_sync()
    assert not SYNC_RESPONDER_ERRORS, SYNC_RESPONDER_ERRORS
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
        except (OSError, urllib.error.URLError) as error:
            last_error = error
        time.sleep(0.2)
    raise RuntimeError(f"local API did not become ready: {last_error}")


def _read_events(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _observations(stdout: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    snapshot = re.search(r"snapshots seen before drop: (\d+)", stdout)
    final = re.search(r"final items=(.+)", stdout)
    dedup = re.search(r"dedup drops=(\d+) yields=(\d+)", stdout)
    if snapshot:
        result["snapshots_before_drop"] = int(snapshot.group(1))
    if final:
        try:
            result["final_items"] = ast.literal_eval(final.group(1))
        except (SyntaxError, ValueError):
            result["final_items_parse_error"] = final.group(1)
    if dedup:
        result["dedup_drops"] = int(dedup.group(1))
        result["dedup_yields"] = int(dedup.group(2))
    return result


def _asserted_semantics(observations: dict[str, Any]) -> dict[str, Any]:
    return {
        "observed_snapshot": observations.get("snapshots_before_drop", 0) > 0,
        "final_items": observations.get("final_items"),
        "dedup_drops": observations.get("dedup_drops"),
    }


def run_side(side: str, python_version: str, output_root: Path) -> dict[str, Any]:
    work_suffix, stage_prefix, environment_prefix = CLIENT_INPUTS[python_version]
    client_work = WORK_ROOT / f"clean-origin-340afed-{work_suffix}"
    api_work = WORK_ROOT / "clean-origin-340afed-cp312"
    source = client_work / f"{stage_prefix}-{side}" / "libs" / "sdk-py" / "integration"
    sdk_python = client_work / f"{environment_prefix}-{side}" / "bin" / "python"
    api_command = api_work / f"sdk-api-env-{side}" / "bin" / "langgraph"
    run_root = output_root / side
    if not source.is_dir() or not sdk_python.is_file() or not api_command.is_file():
        raise FileNotFoundError(f"incomplete pinned SDK inputs for {side}")
    if run_root.exists():
        raise FileExistsError(f"refusing to overwrite reconnect evidence: {run_root}")

    app = run_root / "app"
    shutil.copytree(source, app)
    source_script = source / "scripts" / "test_reconnect.py"
    runner = app / "scripts" / "run_reconnect_case.py"
    runner.write_text(RUNNER_SOURCE, encoding="utf-8")
    api_out = run_root / "api.out.log"
    api_err = run_root / "api.err.log"
    network_events = run_root / "offline-network-events.jsonl"
    env = dict(os.environ)
    env.update(
        {
            "LANGGRAPH_RUNTIME_EDITION": "inmem",
            "LANGSMITH_TRACING": "false",
            "LANGGRAPH_AUTH_TYPE": "noop",
            "LANGGRAPH_INTEGRATION_URL": "http://127.0.0.1:2024",
            "LANGGRAPH_CLI_DISABLE_ANALYTICS": "1",
            "LANGGRAPH_NO_VERSION_CHECK": "true",
            "FF_OPTIMIZED_STREAMING": "true",
            "JUNCTURE_OFFLINE_EVENT_LOG": str(network_events),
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

    prepare_child_environment(env, run_root)
    api_stdout = api_out.open("w", encoding="utf-8")
    api_stderr = api_err.open("w", encoding="utf-8")
    api: subprocess.Popen[Any] | None = None
    cases: list[dict[str, Any]] = []
    error: str | None = None
    try:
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
            stdout=api_stdout,
            stderr=api_stderr,
            start_new_session=True,
        )
        _wait_api("http://127.0.0.1:2024", api)
        for case_id, mode in (("S013", "async"), ("S014", "sync")):
            client = subprocess.run(
                [str(sdk_python), str(runner), mode],
                cwd=runner.parent,
                env=env,
                text=True,
                capture_output=True,
                timeout=90,
                check=False,
            )
            out_path = run_root / f"{case_id.lower()}.out.log"
            err_path = run_root / f"{case_id.lower()}.err.log"
            out_path.write_text(client.stdout, encoding="utf-8")
            err_path.write_text(client.stderr, encoding="utf-8")
            observations = _observations(client.stdout)
            passed = (
                client.returncode == 0
                and observations.get("final_items") == EXPECTED
                and observations.get("dedup_drops") == 0
            )
            cases.append(
                {
                    "id": case_id,
                    "mode": mode,
                    "status": "pass" if passed else "fail",
                    "return_code": client.returncode,
                    "observations": observations,
                    "asserted_semantics": _asserted_semantics(observations),
                    "stdout": out_path.name,
                    "stderr": err_path.name,
                }
            )
    except Exception as caught:
        error = repr(caught)
    finally:
        if api is not None and api.poll() is None:
            api.terminate()
            try:
                api.wait(timeout=10)
            except subprocess.TimeoutExpired:
                api.kill()
                api.wait(timeout=10)
        api_stdout.close()
        api_stderr.close()

    events = _read_events(network_events)
    external_attempts = [
        event
        for event in events
        if event.get("kind") == "blocked_attempt"
        or (event.get("operation") and event.get("kind") != "simulated_request")
    ]
    passed = (
        len(cases) == 2
        and all(case["status"] == "pass" for case in cases)
        and not external_attempts
        and error is None
    )
    result = {
        "schema": "juncture-sdk-reconnect-independent-responder-v1",
        "pair_commit": "340afed07e1b7e40544f5cfdf6a2e02ecd50a39b",
        "side": side,
        "python": python_version,
        "runtime": "inmem",
        "test_body": "pinned test_reconnect.py copied unchanged",
        "test_reconnect_sha256": _sha256(source_script),
        "fixture_adapter": "independent local stream observes and answers the durable interrupt after the primary SSE handle closes",
        "cases": cases,
        "offline_network_events": events,
        "external_network_attempts": len(external_attempts),
        "error": error,
        "status": "pass" if passed else "fail",
    }
    (run_root / "result.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference", "both"), default="both")
    parser.add_argument("--python", choices=tuple(CLIENT_INPUTS), default="3.12")
    parser.add_argument(
        "--output",
        type=Path,
        default=EVIDENCE_ROOT / "sdk-reconnect-independent-responder-py312",
    )
    args = parser.parse_args(argv)
    args.output = args.output.resolve()
    sides = ("candidate", "reference") if args.side == "both" else (args.side,)
    results = [run_side(side, args.python, args.output) for side in sides]
    by_side = {result["side"]: result for result in results}
    semantics_match = len(results) != 2 or [
        (case["id"], case["status"], case["asserted_semantics"])
        for case in by_side["candidate"]["cases"]
    ] == [
        (case["id"], case["status"], case["asserted_semantics"])
        for case in by_side["reference"]["cases"]
    ]
    source_match = len(results) != 2 or by_side["candidate"]["test_reconnect_sha256"] == by_side["reference"]["test_reconnect_sha256"]
    passed = len(results) == len(sides) and all(item["status"] == "pass" for item in results) and semantics_match and source_match
    pair = {
        "schema": "juncture-sdk-reconnect-independent-responder-pair-v1",
        "python": args.python,
        "expected_sides": len(sides),
        "observed_sides": len(results),
        "candidate_reference_semantics_match": semantics_match,
        "unchanged_test_script_hashes_match": source_match,
        "status": "pass" if passed else "fail",
        "results": results,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "pair.json").write_text(
        json.dumps(pair, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({key: pair[key] for key in ("expected_sides", "observed_sides", "candidate_reference_semantics_match", "unchanged_test_script_hashes_match", "status")}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
