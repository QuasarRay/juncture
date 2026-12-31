"""Loopback-only Docker Compose protocol simulator for CLI readiness checks.

This module implements only the commands used by the pinned CLI smoke script:
Docker capability discovery, Compose ``up --wait``, ``ps``, ``logs`` and
``down``. The simulated service exposes only ``GET /ok`` on loopback. It does
not emulate a hosted control plane or the licensed Agent Server runtime.
"""

from __future__ import annotations

import hashlib
import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


def _env_path(key: str) -> Path:
    value = os.environ.get(key)
    if not value:
        raise RuntimeError(f"missing simulator setting {key}")
    return Path(value)


def _append(path: Path, event: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event, sort_keys=True) + "\n")


class _HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler API
        if self.path != "/ok":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")
        event_path = os.environ.get("JUNCTURE_OFFLINE_COMPOSE_SERVICE_EVENTS")
        if event_path:
            _append(Path(event_path), {"request": "GET /ok", "status": 200})

    def log_message(self, fmt: str, *args: object) -> None:
        return


def _serve(port: int) -> int:
    server = ThreadingHTTPServer(("127.0.0.1", port), _HealthHandler)
    server.serve_forever(poll_interval=0.1)
    return 0


def _stop_existing(state: Path) -> None:
    if not state.exists():
        return
    try:
        data = json.loads(state.read_text(encoding="utf-8"))
        pid = int(data["pid"])
        os.kill(pid, signal.SIGTERM)
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.02)
        else:
            os.kill(pid, signal.SIGKILL)
    except (FileNotFoundError, ProcessLookupError, KeyError, ValueError, json.JSONDecodeError):
        pass
    finally:
        state.unlink(missing_ok=True)


def _wait_ready(port: int, timeout: float = 5.0) -> None:
    deadline = time.monotonic() + timeout
    error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ok", timeout=0.3) as response:
                if response.status == 200 and response.read() == b"ok":
                    return
                error = RuntimeError(f"unexpected /ok response: {response.status}")
        except (OSError, urllib.error.URLError) as exc:
            error = exc
        time.sleep(0.05)
    raise RuntimeError(f"local /ok simulator did not become ready: {error}")


def _wait_stopped(port: int, timeout: float = 3.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            connection = socket.create_connection(("127.0.0.1", port), timeout=0.1)
        except OSError:
            return
        else:
            connection.close()
        time.sleep(0.05)
    raise RuntimeError("local /ok simulator remained reachable after Compose down")


def docker_main(args: list[str]) -> int:
    """Handle one invocation of the fake ``docker`` executable."""

    state = _env_path("JUNCTURE_OFFLINE_COMPOSE_STATE")
    events = _env_path("JUNCTURE_OFFLINE_COMPOSE_EVENTS")
    port = int(os.environ.get("JUNCTURE_OFFLINE_COMPOSE_PORT", "0"))
    command = ["docker", *args]
    stdin_text = sys.stdin.read()
    event: dict[str, Any] = {
        "command": command,
        "stdin_sha256": hashlib.sha256(stdin_text.encode()).hexdigest()
        if stdin_text
        else None,
    }

    if args == ["info", "-f", "{{json .}}"]:
        event["result"] = "local-capability-profile"
        _append(events, event)
        print(
            json.dumps(
                {
                    "ServerVersion": "27.1.1",
                    "ClientInfo": {
                        "Plugins": [{"Name": "compose", "Version": "2.27.0"}]
                    },
                }
            )
        )
        return 0

    if args and args[0] == "compose":
        action = next(
            (name for name in ("up", "down", "ps", "logs") if name in args),
            None,
        )
        if action == "up":
            if port <= 0 or "--wait" not in args or "--wait-timeout" not in args:
                event["result"] = "rejected-invalid-up-contract"
                _append(events, event)
                return 2
            if (
                not stdin_text.strip()
                or "langgraph-api" not in stdin_text
                or f"{port}:8000" not in stdin_text
            ):
                event["result"] = "rejected-invalid-compose-input"
                _append(events, event)
                return 2
            _stop_existing(state)
            service_events = os.environ.get("JUNCTURE_OFFLINE_COMPOSE_SERVICE_EVENTS")
            child_env = dict(os.environ)
            process = subprocess.Popen(
                [sys.executable, str(Path(__file__).resolve()), "serve", str(port)],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                env=child_env,
                start_new_session=True,
            )
            state.parent.mkdir(parents=True, exist_ok=True)
            state.write_text(json.dumps({"pid": process.pid}), encoding="utf-8")
            try:
                _wait_ready(port)
            except Exception:
                _stop_existing(state)
                raise
            event.update(
                {
                    "result": "simulated-compose-up-ready",
                    "bound_host": "127.0.0.1",
                    "port": port,
                    "compose_input_sha256": hashlib.sha256(
                        stdin_text.encode()
                    ).hexdigest(),
                    "compose_input_normalized_sha256": hashlib.sha256(
                        stdin_text.replace(f"{port}:8000", "<PORT>:8000").encode()
                    ).hexdigest(),
                    "service_event_path": service_events,
                }
            )
            _append(events, event)
            print("Local Compose protocol simulator: services healthy")
            return 0

        if action == "down":
            _stop_existing(state)
            _wait_stopped(port)
            event.update({"result": "simulated-compose-down", "clean": not state.exists()})
            _append(events, event)
            print("Local Compose protocol simulator: services stopped")
            return 0

        if action in {"ps", "logs"}:
            event["result"] = f"simulated-compose-{action}"
            _append(events, event)
            print(f"Local Compose protocol simulator: {action}")
            return 0

    event["result"] = "rejected-unsupported-command"
    _append(events, event)
    sys.stderr.write(f"unsupported Docker simulator command: {command!r}\n")
    return 2


def main(argv: list[str] | None = None) -> int:
    values = list(sys.argv[1:] if argv is None else argv)
    if values and values[0] == "serve" and len(values) == 2:
        return _serve(int(values[1]))
    return docker_main(values)


if __name__ == "__main__":
    raise SystemExit(main())
