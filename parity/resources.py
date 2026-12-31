"""Start disposable LangGraph test services and own their complete lifetime."""

from __future__ import annotations

import argparse
import ipaddress
import os
import select
import shutil
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Self

CONTROL_ROOT = Path(__file__).resolve().parents[1]


class ResourceError(RuntimeError):
    """A service could not be allocated, checked, or stopped safely."""


class _LoopbackRelay:
    """Forward one loopback port to a service on an internal Docker network."""

    def __init__(
        self,
        host: str,
        host_port: int,
        target_host: str,
        target_port: int,
    ) -> None:
        self.target = (target_host, target_port)
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._connections: set[socket.socket] = set()
        self._listener = socket.socket(
            socket.AF_INET6 if ipaddress.ip_address(host).version == 6 else socket.AF_INET,
            socket.SOCK_STREAM,
        )
        self._listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if self._listener.family == socket.AF_INET6:
            self._listener.bind((host, host_port, 0, 0))
        else:
            self._listener.bind((host, host_port))
        self._listener.listen(256)
        self._listener.settimeout(0.25)
        self._thread = threading.Thread(
            target=self._serve, name=f"juncture-relay-{host_port}", daemon=True
        )
        self._thread.start()

    def _serve(self) -> None:
        while not self._stop.is_set():
            try:
                client, _address = self._listener.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            worker = threading.Thread(
                target=self._forward, args=(client,), daemon=True
            )
            worker.start()

    def _forward(self, client: socket.socket) -> None:
        upstream: socket.socket | None = None
        with self._lock:
            self._connections.add(client)
        try:
            upstream = socket.create_connection(self.target, timeout=10)
            with self._lock:
                self._connections.add(upstream)
            client.settimeout(None)
            upstream.settimeout(None)
            while not self._stop.is_set():
                readable, _writable, _exceptional = select.select(
                    (client, upstream), (), (), 0.5
                )
                for source in readable:
                    data = source.recv(65536)
                    if not data:
                        return
                    destination = upstream if source is client else client
                    destination.sendall(data)
        except OSError:
            return
        finally:
            for connection in (client, upstream):
                if connection is not None:
                    try:
                        connection.close()
                    except OSError:
                        pass
                    with self._lock:
                        self._connections.discard(connection)

    def stop(self) -> None:
        self._stop.set()
        try:
            self._listener.close()
        except OSError:
            pass
        with self._lock:
            connections = tuple(self._connections)
        for connection in connections:
            try:
                connection.close()
            except OSError:
                pass
        self._thread.join(timeout=2)


@dataclass(frozen=True)
class ServiceSpec:
    """One disposable container and the command used to check its readiness."""

    name: str
    image: str
    container_port: int
    host_port: int
    health_command: tuple[str, ...]
    environment: tuple[tuple[str, str], ...] = ()
    command: tuple[str, ...] = ()
    tmpfs: tuple[str, ...] = ()


def _postgres(
    image: str,
    port: int,
    *,
    vector: bool = False,
    max_connections: int | None = None,
    tmpfs: bool = False,
) -> ServiceSpec:
    command = ["postgres"]
    if vector:
        command.extend(("-c", "shared_preload_libraries=vector"))
    if max_connections is not None:
        command.extend(("-c", f"max_connections={max_connections}"))
    return ServiceSpec(
        name="postgres",
        image=image,
        container_port=5432,
        host_port=port,
        health_command=("pg_isready", "-U", "postgres", "-d", "postgres"),
        environment=(
            ("POSTGRES_DB", "postgres"),
            ("POSTGRES_USER", "postgres"),
            ("POSTGRES_PASSWORD", "postgres"),
        ),
        command=tuple(command),
        tmpfs=("/var/lib/postgresql/data",) if tmpfs else (),
    )


def _redis(port: int) -> ServiceSpec:
    return ServiceSpec(
        name="redis",
        image="redis:7-alpine",
        container_port=6379,
        host_port=port,
        health_command=("redis-cli", "ping"),
        command=(
            "redis-server",
            "--maxmemory",
            "256mb",
            "--maxmemory-policy",
            "allkeys-lru",
        ),
        tmpfs=("/data",),
    )


def _services(group: str, postgres_version: str) -> tuple[ServiceSpec, ...]:
    if group in {"core", "prebuilt"}:
        return (_postgres("postgres:16", 5442, tmpfs=True), _redis(6379))
    if group in {"checkpoint", "redis"}:
        return (_redis(6379),)
    if group == "checkpoint-postgres":
        return (
            _postgres(
                f"pgvector/pgvector:pg{postgres_version}",
                5441,
                vector=True,
                tmpfs=True,
            ),
        )
    if group == "sdk-integration":
        return (
            _postgres(
                "pgvector/pgvector:pg16",
                5443,
                vector=True,
                max_connections=150,
                tmpfs=True,
            ),
            _redis(6380),
        )
    raise ResourceError(f"unknown service group: {group!r}")


GROUPS = (
    "checkpoint",
    "checkpoint-postgres",
    "core",
    "prebuilt",
    "redis",
    "sdk-integration",
)


def _receive_exact(connection: socket.socket, length: int) -> bytes:
    chunks: list[bytes] = []
    remaining = length
    while remaining:
        chunk = connection.recv(remaining)
        if not chunk:
            raise ConnectionError("service closed the health check connection")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


class ResourceSession:
    """Own only one invocation's internal network, containers and loopback relays."""

    def __init__(
        self,
        group: str,
        *,
        docker: str = "docker",
        host: str = "127.0.0.1",
        port_overrides: dict[str, int] | None = None,
        postgres_version: str = "16",
        health_timeout: float = 60.0,
        health_interval: float = 0.5,
        command_timeout: float = 120.0,
        shutdown_timeout: float = 5.0,
    ) -> None:
        if group not in GROUPS:
            raise ResourceError(f"unknown service group: {group!r}")
        if postgres_version not in {"15", "16"}:
            raise ResourceError("PostgreSQL version must be 15 or 16")
        try:
            host_address = ipaddress.ip_address(host)
        except ValueError as error:
            raise ResourceError("service host must be a loopback IP address") from error
        if not host_address.is_loopback:
            raise ResourceError("service host must be a loopback IP address")
        if health_timeout <= 0 or health_interval <= 0 or command_timeout <= 0:
            raise ResourceError("service timeouts and health interval must be positive")
        if shutdown_timeout <= 0:
            raise ResourceError("shutdown timeout must be positive")

        self.group = group
        self.docker = docker
        self.host = host
        self.postgres_version = postgres_version
        self.health_timeout = health_timeout
        self.health_interval = health_interval
        self.command_timeout = command_timeout
        self.shutdown_timeout = shutdown_timeout
        self.session_id = uuid.uuid4().hex
        self._specs = _services(group, postgres_version)
        self._network_name = f"juncture-parity-{self.session_id[:12]}-internal"
        self._network_created = False
        self._container_ips: dict[str, str] = {}
        self._relays: dict[str, _LoopbackRelay] = {}
        self._previous_allowed_hosts = os.environ.get("JUNCTURE_OFFLINE_ALLOWED_HOSTS")

        overrides = port_overrides or {}
        known_services = {spec.name for spec in self._specs}
        unknown_services = set(overrides) - known_services
        if unknown_services:
            names = ", ".join(sorted(unknown_services))
            raise ResourceError(f"unknown service port override: {names}")
        self._specs = tuple(
            ServiceSpec(
                name=spec.name,
                image=spec.image,
                container_port=spec.container_port,
                host_port=overrides.get(spec.name, spec.host_port),
                health_command=spec.health_command,
                environment=spec.environment,
                command=spec.command,
                tmpfs=spec.tmpfs,
            )
            for spec in self._specs
        )
        for spec in self._specs:
            if not 1 <= spec.host_port <= 65535:
                raise ResourceError(
                    f"invalid host port for {spec.name}: {spec.host_port}"
                )

        self._created_containers: list[str] = []

    @property
    def created_containers(self) -> tuple[str, ...]:
        """Names of currently owned containers, in creation order."""

        return tuple(self._created_containers)

    def _port_bind_address(
        self, port: int
    ) -> tuple[int, tuple[str, int] | tuple[str, int, int, int]]:
        address = ipaddress.ip_address(self.host)
        if address.version == 4:
            return socket.AF_INET, (self.host, port)
        return socket.AF_INET6, (self.host, port, 0, 0)

    def _check_ports_available(self) -> None:
        """Refuse the entire group before Docker is contacted if any port is busy."""

        for spec in self._specs:
            family, address = self._port_bind_address(spec.host_port)
            try:
                with socket.socket(family, socket.SOCK_STREAM) as listener:
                    listener.bind(address)
            except OSError as error:
                raise ResourceError(
                    f"service port {self.host}:{spec.host_port} is occupied"
                ) from error

    def _container_name(self, service: str) -> str:
        return f"juncture-parity-{self.session_id[:12]}-{service}"

    def _create_internal_network(self) -> None:
        result = self._docker(
            (
                "network",
                "create",
                "--internal",
                "--label",
                f"io.juncture.parity.session={self.session_id}",
                self._network_name,
            )
        )
        if result.returncode:
            detail = self._detail(result)
            message = "could not create isolated internal service network"
            if detail:
                message += f": {detail}"
            raise ResourceError(message)
        self._network_created = True

    def _container_address(self, container: str) -> str:
        result = self._docker(
            (
                "inspect",
                "--format",
                "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
                container,
            )
        )
        if result.returncode:
            detail = self._detail(result)
            raise ResourceError(
                f"could not inspect test service container address: {detail}"
            )
        address = result.stdout.strip()
        try:
            parsed = ipaddress.ip_address(address)
        except ValueError as error:
            raise ResourceError(
                f"Docker returned an invalid internal service address: {address!r}"
            ) from error
        if not parsed.is_private:
            raise ResourceError(
                f"Docker service address is not private: {address!r}"
            )
        return str(parsed)

    def _allow_internal_service(self, address: str) -> None:
        self._container_ips[address] = address
        current = {
            value.strip()
            for value in os.environ.get("JUNCTURE_OFFLINE_ALLOWED_HOSTS", "").split(",")
            if value.strip()
        }
        current.add(address)
        os.environ["JUNCTURE_OFFLINE_ALLOWED_HOSTS"] = ",".join(sorted(current))

    def _remove_internal_allowlist(self) -> None:
        owned = set(self._container_ips.values())
        if not owned:
            return
        current = {
            value.strip()
            for value in os.environ.get("JUNCTURE_OFFLINE_ALLOWED_HOSTS", "").split(",")
            if value.strip()
        }
        current.difference_update(owned)
        if current:
            os.environ["JUNCTURE_OFFLINE_ALLOWED_HOSTS"] = ",".join(sorted(current))
        else:
            os.environ.pop("JUNCTURE_OFFLINE_ALLOWED_HOSTS", None)
        self._container_ips.clear()

    def _docker(self, arguments: Sequence[str]) -> subprocess.CompletedProcess[str]:
        try:
            return subprocess.run(
                [self.docker, *arguments],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=self.command_timeout,
            )
        except FileNotFoundError as error:
            raise ResourceError(
                f"Docker executable not found: {self.docker}"
            ) from error
        except subprocess.TimeoutExpired as error:
            raise ResourceError(
                f"Docker command timed out after {self.command_timeout:g}s"
            ) from error
        except OSError as error:
            raise ResourceError(f"could not run Docker: {error}") from error

    @staticmethod
    def _detail(result: subprocess.CompletedProcess[str]) -> str:
        return (result.stderr or result.stdout).strip()

    def _run_container(self, spec: ServiceSpec) -> str:
        name = self._container_name(spec.name)
        arguments = [
            "run",
            "--detach",
            "--rm",
            "--pull",
            "never",
            "--network",
            self._network_name,
            "--name",
            name,
            "--label",
            f"io.juncture.parity.session={self.session_id}",
            "--label",
            f"io.juncture.parity.service={spec.name}",
        ]
        for key, value in spec.environment:
            arguments.extend(("--env", f"{key}={value}"))
        for path in spec.tmpfs:
            arguments.extend(("--tmpfs", path))
        arguments.append(spec.image)
        arguments.extend(spec.command)

        result = self._docker(arguments)
        if result.returncode:
            detail = self._detail(result)
            message = f"could not start {spec.name} service"
            if detail:
                message += f": {detail}"
            raise ResourceError(message)
        self._created_containers.append(name)
        return name

    def _start_relay(self, spec: ServiceSpec, container: str) -> None:
        address = self._container_address(container)
        self._allow_internal_service(address)
        try:
            self._relays[spec.name] = _LoopbackRelay(
                self.host, spec.host_port, address, spec.container_port
            )
        except OSError as error:
            raise ResourceError(
                f"could not bind loopback relay for {spec.name}: {error}"
            ) from error

    def _wait_healthy(self, spec: ServiceSpec, name: str) -> None:
        deadline = time.monotonic() + self.health_timeout
        last_detail = ""
        while True:
            try:
                result = self._docker(("exec", name, *spec.health_command))
                if result.returncode == 0:
                    return
                last_detail = self._detail(result)
            except ResourceError as error:
                last_detail = str(error)
            try:
                if self._probe_service(spec):
                    return
            except OSError as error:
                last_detail = str(error) or last_detail
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                detail = f"; last health check: {last_detail}" if last_detail else ""
                raise ResourceError(
                    f"{spec.name} service did not become healthy in "
                    f"{self.health_timeout:g}s{detail}"
                )
            time.sleep(min(self.health_interval, remaining))

    def _probe_service(self, spec: ServiceSpec) -> bool:
        """Check readiness through the host-only loopback relay as a fallback."""

        address = (self.host, spec.host_port)
        with socket.create_connection(
            address, timeout=min(1.0, self.health_interval)
        ) as connection:
            connection.settimeout(min(1.0, self.health_interval))
            if spec.name == "redis":
                connection.sendall(b"*1\r\n$4\r\nPING\r\n")
                return _receive_exact(connection, 7) == b"+PONG\r\n"

            startup_payload = struct.pack("!I", 196608) + (
                b"user\0postgres\0database\0postgres\0client_encoding\0UTF8\0\0"
            )
            connection.sendall(
                struct.pack("!I", len(startup_payload) + 4) + startup_payload
            )
            message_type = _receive_exact(connection, 1)
            if message_type != b"R":
                return False
            length = _receive_exact(connection, 4)
            response_length = struct.unpack("!I", length)[0]
            if response_length < 8 or response_length > 1024 * 1024:
                return False
            _receive_exact(connection, response_length - 4)
            return True

    def start(self) -> None:
        """Start every requested service, checking readiness before returning."""

        if self._created_containers:
            raise ResourceError("service session has already been started")
        self._check_ports_available()
        try:
            self._create_internal_network()
            for spec in self._specs:
                name = self._run_container(spec)
                self._start_relay(spec, name)
                self._wait_healthy(spec, name)
        except ResourceError as error:
            try:
                self.stop()
            except ResourceError as cleanup_error:
                raise ResourceError(
                    f"{error}; cleanup also failed: {cleanup_error}"
                ) from error
            raise

    def stop(self) -> None:
        """Stop and forget only containers started by this session."""

        failures: list[str] = []
        for relay in self._relays.values():
            relay.stop()
        self._relays.clear()
        for name in reversed(self._created_containers.copy()):
            removed = False
            detail = ""
            try:
                result = self._docker(("stop", "--time", "2", name))
                if result.returncode == 0:
                    removed = True
                else:
                    detail = self._detail(result) or f"exit {result.returncode}"
            except ResourceError as error:
                detail = str(error)
            if not removed and "no such container" not in detail.lower():
                try:
                    result = self._docker(("rm", "--force", name))
                    if result.returncode == 0:
                        removed = True
                    else:
                        detail = self._detail(result) or f"exit {result.returncode}"
                except ResourceError as error:
                    detail = str(error)
            if not removed and "no such container" in detail.lower():
                removed = True
            if removed:
                self._created_containers.remove(name)
            else:
                failures.append(f"{name}: {detail}")
        if self._network_created:
            try:
                result = self._docker(("network", "rm", self._network_name))
                detail = self._detail(result)
                if result.returncode == 0 or "not found" in detail.lower():
                    self._network_created = False
                else:
                    detail = detail or f"exit {result.returncode}"
                    failures.append(
                        f"{self._network_name}: {detail}"
                    )
            except ResourceError as error:
                failures.append(f"{self._network_name}: {error}")
        if not self._network_created:
            if self._previous_allowed_hosts is None:
                os.environ.pop("JUNCTURE_OFFLINE_ALLOWED_HOSTS", None)
            else:
                os.environ["JUNCTURE_OFFLINE_ALLOWED_HOSTS"] = (
                    self._previous_allowed_hosts
                )
            self._container_ips.clear()
        if failures:
            raise ResourceError(
                "could not stop owned service containers: " + "; ".join(failures)
            )

    def child_environment(self) -> dict[str, str]:
        """Return the inherited environment with this group’s test settings."""

        environment = os.environ.copy()
        if self.group in {"core", "prebuilt"}:
            environment["NO_DOCKER"] = "false"
            environment["LANGGRAPH_TEST_FAST"] = "0"
        if self.group == "checkpoint-postgres":
            postgres = next(spec for spec in self._specs if spec.name == "postgres")
            environment["POSTGRES_VERSION"] = self.postgres_version
            environment["TEST_POSTGRES_URL"] = (
                f"postgres://postgres:postgres@{self.host}:{postgres.host_port}/"
                "postgres?sslmode=disable"
            )
        if self.group == "sdk-integration":
            environment["FF_OPTIMIZED_STREAMING"] = "true"
            environment["LANGGRAPH_INTEGRATION_URL"] = "http://localhost:2024"
        return environment

    def __enter__(self) -> Self:
        self.start()
        return self

    def __exit__(self, _exc_type: object, _exc: object, _traceback: object) -> None:
        self.stop()


def _parse_port(value: str) -> tuple[str, int]:
    service, separator, raw_port = value.partition("=")
    if not separator or not service:
        raise argparse.ArgumentTypeError("port must use SERVICE=PORT")
    try:
        port = int(raw_port)
    except ValueError as error:
        raise argparse.ArgumentTypeError("port must use SERVICE=PORT") from error
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("port must be between 1 and 65535")
    return service, port


def _signal_child(child: subprocess.Popen[bytes], signum: int) -> None:
    if os.name != "nt":
        try:
            os.killpg(child.pid, signum)
            return
        except ProcessLookupError:
            return
        except OSError:
            pass
    try:
        child.send_signal(signum)
    except ProcessLookupError:
        pass


def _run_child(
    manager: ResourceSession,
    command: list[str],
    cwd: Path | None = None,
) -> int:
    received_signal: int | None = None
    child: subprocess.Popen[bytes] | None = None
    termination_started: float | None = None
    forced = False
    previous_handlers: dict[int, object] = {}

    def record_signal(signum: int, _frame: object) -> None:
        nonlocal received_signal
        if received_signal is None:
            received_signal = signum

    for signum in (signal.SIGTERM, signal.SIGINT):
        previous_handlers[signum] = signal.signal(signum, record_signal)

    try:
        manager.start()
        if received_signal is not None:
            return 128 + received_signal
        child = subprocess.Popen(
            command,
            cwd=cwd,
            env=manager.child_environment(),
            start_new_session=os.name != "nt",
        )
        while True:
            try:
                return_code = child.wait(timeout=0.1)
                if received_signal is not None:
                    return 128 + received_signal
                return return_code if return_code >= 0 else 128 - return_code
            except subprocess.TimeoutExpired:
                if received_signal is None:
                    continue
                if termination_started is None:
                    termination_started = time.monotonic()
                    _signal_child(child, received_signal)
                elif (
                    not forced
                    and time.monotonic() - termination_started
                    >= manager.shutdown_timeout
                ):
                    forced = True
                    _signal_child(child, signal.SIGKILL)
    finally:
        if child is not None and child.poll() is None:
            _signal_child(child, signal.SIGKILL)
            child.wait()
        try:
            manager.stop()
        finally:
            for signum, previous in previous_handlers.items():
                signal.signal(signum, previous)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", required=True, choices=GROUPS)
    parser.add_argument("--docker", default=shutil.which("docker") or "docker")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--cwd", type=Path)
    parser.add_argument("--port", action="append", type=_parse_port, default=[])
    parser.add_argument("--postgres-version", choices=("15", "16"), default="16")
    parser.add_argument("--health-timeout", type=float, default=60.0)
    parser.add_argument("--health-interval", type=float, default=0.5)
    parser.add_argument("--command-timeout", type=float, default=120.0)
    parser.add_argument("--shutdown-timeout", type=float, default=5.0)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    arguments = parser.parse_args(argv)
    command = arguments.command
    if command[:1] == ["--"]:
        command = command[1:]
    if not command:
        parser.error("a child command is required after --")
    ports: dict[str, int] = {}
    for service, port in arguments.port:
        if service in ports:
            parser.error(f"duplicate port override for {service!r}")
        ports[service] = port
    try:
        cwd = arguments.cwd.resolve(strict=True) if arguments.cwd is not None else None
        if cwd is not None and not cwd.is_dir():
            raise ResourceError(f"child working directory is not a directory: {cwd}")
        manager = ResourceSession(
            arguments.group,
            docker=arguments.docker,
            host=arguments.host,
            port_overrides=ports,
            postgres_version=arguments.postgres_version,
            health_timeout=arguments.health_timeout,
            health_interval=arguments.health_interval,
            command_timeout=arguments.command_timeout,
            shutdown_timeout=arguments.shutdown_timeout,
        )
        return _run_child(manager, command, cwd)
    except (OSError, ResourceError) as error:
        print(f"resource error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
