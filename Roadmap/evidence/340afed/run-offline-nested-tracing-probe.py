"""Run the skipped nested-tracing body through a local LangSmith request simulator."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

CONTROL_ROOT = Path(__file__).resolve().parents[3]
WORK_ROOT = CONTROL_ROOT.parent / ".juncture-parity-work"
VERSIONS = ("3.11", "3.12", "3.13", "3.14")

PROBE = r'''import asyncio
import json
import threading
from email import policy
from email.parser import BytesParser
from unittest.mock import call

import requests
import langsmith as ls
import tests.test_tracing_interops as tracing_test


class RequestRecorder:
    def __init__(self):
        self.mock_calls = []
        self.lock = threading.Lock()

    def __call__(self, *args, **kwargs):
        method = str(args[0]).upper() if args else str(kwargs.get("method", "GET")).upper()
        body = kwargs.get("data", b"")
        headers = kwargs.get("headers") or {}
        content_type = next(
            (value for key, value in headers.items() if key.lower() == "content-type"),
            "",
        )
        normalized = {**kwargs}
        if isinstance(body, str):
            body_bytes = body.encode("utf-8")
        elif isinstance(body, (bytes, bytearray)):
            body_bytes = bytes(body)
        else:
            body_bytes = b""
        operations = {"post": {}, "patch": {}}
        if "multipart/form-data" in content_type:
            envelope = (
                f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode()
                + body_bytes
            )
            message = BytesParser(policy=policy.default).parsebytes(envelope)
            for part in message.iter_parts():
                field = part.get_param("name", header="Content-Disposition") or ""
                payload = part.get_payload(decode=True) or b""
                pieces = field.split(".", 2)
                if len(pieces) < 2 or pieces[0] not in operations:
                    continue
                operation, run_id = pieces[:2]
                target = operations[operation].setdefault(run_id, {})
                value = json.loads(payload.decode("utf-8"))
                if len(pieces) == 3:
                    target[pieces[2]] = value
                elif isinstance(value, dict):
                    target.update(value)
            normalized["data"] = json.dumps(
                {operation: list(rows.values()) for operation, rows in operations.items()}
            )
        else:
            normalized["data"] = body.decode("utf-8") if isinstance(body, bytes) else body
        with self.lock:
            self.mock_calls.append(call(*args, **normalized))
        response = requests.Response()
        response.status_code = 200
        response._content = b"{}"
        response.headers["Content-Type"] = "application/json"
        if len(args) > 1:
            response.url = str(args[1])
            response.request = requests.Request(method, response.url).prepare()
        return response


def make_simulated_client(**kwargs):
    session = requests.Session()
    session.request = RequestRecorder()
    return ls.Client(
        session=session,
        api_key="local-test-key",
        api_url="http://127.0.0.1:8124",
        **kwargs,
    )


tracing_test._get_mock_client = make_simulated_client
asyncio.run(tracing_test.test_nested_tracing())
print("nested tracing assertions passed through local multipart simulator")
'''


def _paths(version: str, side: str) -> tuple[Path, Path]:
    if version == "3.12":
        base = WORK_ROOT / "clean-origin-340afed-cp312"
        env_name = "candidate-env" if side == "candidate" else "reference-env"
        project = CONTROL_ROOT / ".juncture-parity-work" / f"langgraph-{side}-stage-exact-cp312" / "libs/langgraph"
    else:
        digits = version.replace(".", "")
        base = WORK_ROOT / f"clean-origin-340afed-cp{digits}"
        env_name = f"core-env-{side}"
        stage_name = "stage-candidate" if side == "candidate" else "stage-reference"
        project = base / stage_name / "libs/langgraph"
        if version == "3.11":
            project = project / "libs/langgraph"
    return base / env_name / "bin/python", project


def _read_events(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--python", choices=VERSIONS, required=True)
    parser.add_argument("--timeout", type=int, default=45)
    args = parser.parse_args()
    python, project = _paths(args.python, args.side)
    test_file = project / "tests/test_tracing_interops.py"
    if not python.is_file() or not test_file.is_file():
        raise SystemExit(f"missing isolated test environment or source: {python} / {test_file}")

    evidence = CONTROL_ROOT / "Roadmap/evidence/340afed" / f"offline-nested-tracing-py{args.python.replace('.', '')}" / args.side
    evidence.mkdir(parents=True, exist_ok=True)
    bootstrap = evidence / ".bootstrap"
    stdout_path = evidence / "probe.stdout.log"
    stderr_path = evidence / "probe.stderr.log"
    environment = os.environ.copy()
    for key in ("PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
        environment.pop(key, None)
    environment.update(
        {
            "LANGSMITH_TRACING": "false",
            "LANGCHAIN_TRACING_V2": "false",
            "LANGSMITH_API_KEY": "local-test-key",
            "LANGCHAIN_API_KEY": "local-test-key",
            "PYTHONPATH": os.pathsep.join((str(project), str(CONTROL_ROOT))),
            "UV_OFFLINE": "1",
            "PIP_NO_INDEX": "1",
            "CARGO_NET_OFFLINE": "true",
        }
    )
    if str(CONTROL_ROOT) not in sys.path:
        sys.path.insert(0, str(CONTROL_ROOT))
    from parity.offline import prepare_child_environment

    event_log = prepare_child_environment(environment, bootstrap)
    result = subprocess.run(
        [str(python), "-c", PROBE],
        cwd=project,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=args.timeout,
        check=False,
    )
    stdout_path.write_text(result.stdout, encoding="utf-8")
    stderr_path.write_text(result.stderr, encoding="utf-8")
    events = _read_events(event_log)
    summary = {
        "schema": "juncture-offline-nested-tracing-probe-v1",
        "side": args.side,
        "python": args.python,
        "test": "tests/test_tracing_interops.py::test_nested_tracing",
        "test_file_sha256": hashlib.sha256(test_file.read_bytes()).hexdigest(),
        "adapter": "local in-process LangSmith simulator parses multipart operations to the upstream test's normalized JSON view",
        "status": "pass" if result.returncode == 0 and not events else "fail",
        "test_returncode": result.returncode,
        "external_network_attempts": len(events),
        "network_events": events,
        "stdout": str(stdout_path),
        "stderr": str(stderr_path),
    }
    (evidence / "result.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if summary["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
