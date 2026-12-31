from __future__ import annotations

import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

from parity import resources


def _free_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return int(listener.getsockname()[1])


def _fake_docker(path: Path, log: Path, state: Path) -> Path:
    path.write_text(
        "#!/bin/sh\n"
        'echo "$*" >> "$DOCKER_LOG"\n'
        'case "$1" in\n'
        '  network) echo fake-network-id; exit 0 ;;\n'
        '  inspect) echo 172.18.0.2; exit 0 ;;\n'
        "  run)\n"
        "    count=0\n"
        '    if [ -f "$DOCKER_STATE" ]; then count=$(cat "$DOCKER_STATE"); fi\n'
        "    count=$((count + 1))\n"
        '    echo "$count" > "$DOCKER_STATE"\n'
        '    if [ "$count" -eq 2 ]; then echo "second start failed" >&2; exit 1; fi\n'
        "    echo fake-container-id\n"
        "    exit 0\n"
        "    ;;\n"
        "  exec) exit 0 ;;\n"
        "  stop) exit 0 ;;\n"
        "  *) exit 2 ;;\n"
        "esac\n",
        encoding="utf-8",
    )
    path.chmod(0o755)
    return path


def test_refuses_occupied_port_before_running_docker(tmp_path: Path) -> None:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = int(listener.getsockname()[1])
        manager = resources.ResourceSession(
            "redis",
            docker="docker",
            host="127.0.0.1",
            port_overrides={"redis": port},
        )

        with pytest.raises(resources.ResourceError, match="occupied"):
            manager.start()

        listener.settimeout(0.02)
        with pytest.raises(TimeoutError):
            listener.accept()


@pytest.mark.parametrize("group", ("core", "prebuilt", "checkpoint-postgres"))
def test_postgres_service_data_uses_ephemeral_tmpfs(group: str) -> None:
    postgres = next(
        service for service in resources._services(group, postgres_version="16")
        if service.name == "postgres"
    )
    assert "/var/lib/postgresql/data" in postgres.tmpfs


def test_start_failure_stops_only_containers_created_by_the_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    log = tmp_path / "docker.log"
    state = tmp_path / "docker.state"
    docker = _fake_docker(tmp_path / "docker", log, state)
    monkeypatch.setenv("DOCKER_LOG", str(log))
    monkeypatch.setenv("DOCKER_STATE", str(state))
    manager = resources.ResourceSession(
        "core",
        docker=str(docker),
        port_overrides={"postgres": _free_port(), "redis": _free_port()},
        health_timeout=0.2,
        health_interval=0.01,
    )

    with pytest.raises(resources.ResourceError, match="second start failed"):
        manager.start()

    calls = log.read_text(encoding="utf-8").splitlines()
    runs = [call for call in calls if call.startswith("run ")]
    assert runs
    assert all("--pull never" in call for call in runs)
    assert all("--network juncture-parity-" in call for call in runs)
    assert all("--publish" not in call for call in runs)
    assert any(call.startswith("network create --internal ") for call in calls)
    stops = [call for call in calls if call.startswith("stop ")]
    assert len(stops) == 1
    assert any(call.startswith("network rm juncture-parity-") for call in calls)
    assert manager.created_containers == ()


def test_sigterm_stops_the_child_and_owned_service(tmp_path: Path) -> None:
    log = tmp_path / "docker.log"
    state = tmp_path / "docker.state"
    docker = _fake_docker(tmp_path / "docker", log, state)
    port = _free_port()
    environment = os.environ.copy()
    environment["DOCKER_LOG"] = str(log)
    environment["DOCKER_STATE"] = str(state)
    command = [
        sys.executable,
        str(resources.CONTROL_ROOT / "parity" / "resources.py"),
        "--group",
        "redis",
        "--docker",
        str(docker),
        "--port",
        f"redis={port}",
        "--",
        sys.executable,
        "-c",
        "import time; time.sleep(60)",
    ]
    process = subprocess.Popen(command, env=environment)
    deadline = time.monotonic() + 5
    try:
        while time.monotonic() < deadline:
            if log.exists() and any(
                line.startswith("exec ")
                for line in log.read_text(encoding="utf-8").splitlines()
            ):
                break
            if process.poll() is not None:
                pytest.fail("resource wrapper exited before health check")
            time.sleep(0.01)
        else:
            pytest.fail("resource wrapper did not reach service health check")

        process.send_signal(signal.SIGTERM)
        assert process.wait(timeout=5) == 143
    finally:
        if process.poll() is None:
            process.kill()
            process.wait(timeout=5)

    calls = log.read_text(encoding="utf-8").splitlines()
    assert any(call.startswith("run ") for call in calls)
    assert any(call.startswith("stop ") for call in calls)
