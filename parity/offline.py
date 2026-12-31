"""Pytest plugin that blocks outbound sockets for hermetic offline runs."""

from __future__ import annotations

import ipaddress
import json
import os
import socket
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

_TEMPLATE_HEAD_URLS = frozenset(
    {
        "https://github.com/langchain-ai/deep-agent-template/archive/refs/heads/main.zip",
        "https://github.com/langchain-ai/deep-agent-template-js/archive/refs/heads/main.zip",
        "https://github.com/langchain-ai/simple-agent-template/archive/refs/heads/main.zip",
        "https://github.com/langchain-ai/new-langgraph-project/archive/refs/heads/main.zip",
        "https://github.com/langchain-ai/new-langgraphjs-project/archive/refs/heads/main.zip",
    }
)
_LOCAL_HOSTS = frozenset({"localhost", "localhost.localdomain"})
_RESERVED_TEST_HOSTS = frozenset({"test", "nonexistent"})
_REPORT: dict[str, Any] = {
    "schema": "juncture-offline-network-v1",
    "blocked_attempts": [],
    "simulated_requests": [],
}
_INSTALLED = False
CONTROL_ROOT = Path(__file__).resolve().parents[1]


class OfflineEgressError(OSError):
    """Raised when a test tries to connect outside the local machine."""


def _is_local_host(host: object) -> bool:
    if isinstance(host, bytes):
        try:
            host = host.decode("ascii")
        except UnicodeDecodeError:
            return False
    if not isinstance(host, str):
        return False
    normalized = host.strip().lower().rstrip(".")
    if normalized in _LOCAL_HOSTS:
        return True
    allowed = {
        value.strip().lower().rstrip(".")
        for value in os.environ.get("JUNCTURE_OFFLINE_ALLOWED_HOSTS", "").split(",")
        if value.strip()
    }
    if normalized in allowed:
        return True
    if normalized.startswith("[") and normalized.endswith("]"):
        normalized = normalized[1:-1]
    try:
        address = ipaddress.ip_address(normalized)
        return address.is_loopback or bool(
            isinstance(address, ipaddress.IPv6Address)
            and address.ipv4_mapped
            and address.ipv4_mapped.is_loopback
        )
    except ValueError:
        return False


def _is_reserved_test_host(host: object) -> bool:
    if isinstance(host, bytes):
        try:
            host = host.decode("ascii")
        except UnicodeDecodeError:
            return False
    return (
        isinstance(host, str)
        and host.strip().lower().rstrip(".") in _RESERVED_TEST_HOSTS
    )


def _simulate_reserved_test_host(host: object) -> socket.gaierror:
    """Return deterministic NXDOMAIN for known unreachable test sentinels."""

    record = {
        "operation": "DNS lookup",
        "host": str(host),
        "result": "NXDOMAIN",
    }
    _REPORT["simulated_requests"].append(record)
    event_log = os.environ.get("JUNCTURE_OFFLINE_EVENT_LOG")
    if event_log:
        path = Path(event_log)
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(path, os.O_APPEND | os.O_CREAT | os.O_WRONLY, 0o600)
        try:
            event = {"kind": "simulated_request", **record}
            os.write(descriptor, (json.dumps(event, sort_keys=True) + "\n").encode())
        finally:
            os.close(descriptor)
    return socket.gaierror(
        getattr(socket, "EAI_NONAME", -2), "offline test hostname resolved as NXDOMAIN"
    )


def _blocked(operation: str, host: object) -> OfflineEgressError:
    record = {"pid": os.getpid(), "operation": operation, "host": str(host)}
    _REPORT["blocked_attempts"].append(record)
    event_log = os.environ.get("JUNCTURE_OFFLINE_EVENT_LOG")
    if event_log:
        path = Path(event_log)
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(path, os.O_APPEND | os.O_CREAT | os.O_WRONLY, 0o600)
        try:
            os.write(descriptor, (json.dumps(record, sort_keys=True) + "\n").encode())
        finally:
            os.close(descriptor)
    return OfflineEgressError(
        f"offline test run blocked outbound {operation} to {record['host']!r}"
    )


def _check_address(operation: str, address: object) -> None:
    if isinstance(address, tuple) and address and not _is_local_host(address[0]):
        if _is_reserved_test_host(address[0]):
            raise _simulate_reserved_test_host(address[0])
        raise _blocked(operation, address[0])


def _install_socket_guard() -> None:
    global _INSTALLED
    if _INSTALLED:
        return

    original_connect = socket.socket.connect
    original_connect_ex = socket.socket.connect_ex
    original_sendto = socket.socket.sendto
    original_getaddrinfo = socket.getaddrinfo
    original_gethostbyname = socket.gethostbyname

    def guarded_connect(sock: socket.socket, address: object) -> Any:
        if sock.family != socket.AF_UNIX:
            _check_address("connect", address)
        return original_connect(sock, address)  # type: ignore[arg-type]

    def guarded_connect_ex(sock: socket.socket, address: object) -> int:
        if sock.family != socket.AF_UNIX:
            _check_address("connect_ex", address)
        return original_connect_ex(sock, address)  # type: ignore[arg-type]

    def guarded_sendto(sock: socket.socket, data: bytes, *args: Any) -> int:
        if sock.family != socket.AF_UNIX and args:
            _check_address("sendto", args[-1])
        return original_sendto(sock, data, *args)

    def guarded_getaddrinfo(host: object, *args: Any, **kwargs: Any) -> Any:
        if host is not None and not _is_local_host(host):
            if _is_reserved_test_host(host):
                raise _simulate_reserved_test_host(host)
            raise _blocked("DNS lookup", host)
        return original_getaddrinfo(host, *args, **kwargs)  # type: ignore[arg-type]

    def guarded_gethostbyname(host: str) -> str:
        if not _is_local_host(host):
            if _is_reserved_test_host(host):
                raise _simulate_reserved_test_host(host)
            raise _blocked("DNS lookup", host)
        return original_gethostbyname(host)

    socket.socket.connect = guarded_connect  # type: ignore[method-assign]
    socket.socket.connect_ex = guarded_connect_ex  # type: ignore[method-assign]
    socket.socket.sendto = guarded_sendto  # type: ignore[method-assign]
    socket.getaddrinfo = guarded_getaddrinfo  # type: ignore[assignment]
    socket.gethostbyname = guarded_gethostbyname  # type: ignore[assignment]
    _INSTALLED = True


def prepare_child_environment(
    child_env: dict[str, str], temporary_root: Path
) -> Path:
    """Install the socket guard in Python children and force package tools offline."""

    bootstrap = temporary_root / "offline-python-bootstrap"
    bootstrap.mkdir(parents=True, exist_ok=True)
    (bootstrap / "sitecustomize.py").write_text(
        "from parity.offline import _install_socket_guard\n"
        "_install_socket_guard()\n",
        encoding="utf-8",
    )
    existing = child_env.get("PYTHONPATH", "")
    child_env["PYTHONPATH"] = str(bootstrap) + (
        os.pathsep + existing if existing else ""
    )
    event_log = temporary_root / "offline-network-events.jsonl"
    event_log.unlink(missing_ok=True)
    child_env["JUNCTURE_OFFLINE_EVENT_LOG"] = str(event_log)
    child_env["UV_OFFLINE"] = "1"
    child_env["PIP_NO_INDEX"] = "1"
    child_env["CARGO_NET_OFFLINE"] = "true"
    child_env["YARN_OFFLINE"] = "1"
    child_env["npm_config_offline"] = "true"
    # LangGraph CLI starts a background analytics request unless disabled.
    # This optional telemetry must not add an online dependency to an offline run.
    child_env["LANGGRAPH_CLI_NO_ANALYTICS"] = "1"
    # The local API starts a PyPI version check in a background thread unless
    # disabled. Acceptance runs use the locked API wheel already in the env.
    child_env["LANGGRAPH_NO_VERSION_CHECK"] = "1"
    return event_log


def _install_template_head_simulator() -> None:
    try:
        import requests
    except ImportError:
        return

    original_request = requests.sessions.Session.request

    def simulated_template_head(method: str, url: str) -> Any | None:
        if method.upper() != "HEAD" or url not in _TEMPLATE_HEAD_URLS:
            return None
        response = requests.Response()
        response.status_code = 302
        response.reason = "Found"
        response.url = url
        response.headers["Location"] = "/offline-template-redirect"
        response._content = b""
        response.request = requests.Request("HEAD", url).prepare()
        _REPORT["simulated_requests"].append(
            {"method": "HEAD", "url": url, "status_code": 302}
        )
        return response

    def offline_request(
        session: Any,
        method: str,
        url: str,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        response = simulated_template_head(method, url)
        if response is not None:
            return response
        return original_request(session, method, url, *args, **kwargs)

    requests.sessions.Session.request = offline_request


def pytest_configure(config: Any) -> None:
    """Install loopback-only sockets and the pinned template URL simulator."""
    _install_socket_guard()
    _install_template_head_simulator()


def pytest_unconfigure(config: Any) -> None:
    """Write the network policy receipt for this pytest process."""
    destination = os.environ.get("JUNCTURE_OFFLINE_REPORT")
    if not destination:
        return
    event_log = os.environ.get("JUNCTURE_OFFLINE_EVENT_LOG")
    blocked_attempts = list(_REPORT["blocked_attempts"])
    simulated_requests = list(_REPORT["simulated_requests"])
    if event_log and Path(event_log).is_file():
        blocked_attempts = []
        with Path(event_log).open(encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    record = json.loads(line)
                    if record.pop("kind", None) == "simulated_request":
                        if record not in simulated_requests:
                            simulated_requests.append(record)
                    else:
                        blocked_attempts.append(record)
    report = {
        **_REPORT,
        "blocked_attempts": blocked_attempts,
        "simulated_requests": simulated_requests,
        "status": "pass" if not blocked_attempts else "fail",
        "simulator": "pinned LangGraph template URL HEAD responses",
        "guard": "loopback-only Python sockets; child Python and package tools offline",
    }
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)
