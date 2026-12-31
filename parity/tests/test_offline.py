from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from parity import offline, run


@pytest.mark.parametrize("host", ["localhost", "127.0.0.1", "::1", "[::1]"])
def test_loopback_hosts_are_allowed(host: str) -> None:
    assert offline._is_local_host(host)


@pytest.mark.parametrize("host", ["example.com", "8.8.8.8", "192.168.1.1"])
def test_non_loopback_hosts_are_not_allowed(host: str) -> None:
    assert not offline._is_local_host(host)


def test_non_loopback_socket_address_is_blocked() -> None:
    with pytest.raises(offline.OfflineEgressError, match="blocked outbound connect"):
        offline._check_address("connect", ("8.8.8.8", 53))


def test_local_socket_address_is_allowed() -> None:
    offline._check_address("connect", ("127.0.0.1", 2024))


def test_template_url_allowlist_has_five_pinned_entries() -> None:
    assert len(offline._TEMPLATE_HEAD_URLS) == 5
    assert all(
        url.startswith("https://github.com/langchain-ai/")
        for url in offline._TEMPLATE_HEAD_URLS
    )


def test_offline_pytest_command_loads_network_guard(tmp_path) -> None:
    command = run._pytest_command(
        Path("/venv/bin/python"),
        {"node": "tests/test_network.py::test_case", "lib": "sdk-py", "marks": "-"},
        tmp_path / "events.jsonl",
        offline=True,
    )
    assert "parity.offline" in command


def test_offline_guard_is_inherited_by_python_child_process(tmp_path: Path) -> None:
    child_env = os.environ.copy()
    child_env["PYTHONPATH"] = str(offline.CONTROL_ROOT)
    event_log = offline.prepare_child_environment(child_env, tmp_path)
    assert child_env["LANGGRAPH_CLI_NO_ANALYTICS"] == "1"
    assert child_env["LANGGRAPH_NO_VERSION_CHECK"] == "1"
    script = """
import socket
from parity.offline import OfflineEgressError

try:
    with socket.socket() as connection:
        connection.connect(("203.0.113.1", 65000))
except OfflineEgressError:
    print("blocked")
else:
    raise SystemExit("offline child process allowed external traffic")
"""

    result = subprocess.run(
        [sys.executable, "-c", script],
        check=False,
        env=child_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "blocked"
    records = [json.loads(line) for line in event_log.read_text().splitlines()]
    assert records == [
        {"pid": records[0]["pid"], "operation": "connect", "host": "203.0.113.1"}
    ]


@pytest.mark.parametrize("host", ["test", "nonexistent"])
def test_reserved_test_hostname_uses_offline_nxdomain_simulator(
    tmp_path: Path, host: str
) -> None:
    child_env = os.environ.copy()
    child_env["PYTHONPATH"] = str(offline.CONTROL_ROOT)
    event_log = offline.prepare_child_environment(child_env, tmp_path)
    script = f"""
import socket

try:
    socket.getaddrinfo({host!r}, 80)
except socket.gaierror as error:
    print("simulated-nxdomain:" + str(error.errno))
else:
    raise SystemExit("offline test sentinel unexpectedly resolved")
"""

    result = subprocess.run(
        [sys.executable, "-c", script],
        check=False,
        env=child_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("simulated-nxdomain:")
    records = [json.loads(line) for line in event_log.read_text().splitlines()]
    assert len(records) == 1
    assert records[0]["kind"] == "simulated_request"
    assert records[0]["operation"] == "DNS lookup"
    assert records[0]["host"] == host
    assert records[0]["result"] == "NXDOMAIN"
