"""Run exact pytest inventory selections against an isolated pinned side."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Any

if __package__:
    from . import offline as offline_guard, stage
else:
    import offline as offline_guard
    import stage

CONTROL_ROOT = Path(__file__).resolve().parents[1]
INVENTORY_FILE = CONTROL_ROOT / "Roadmap" / "inventory" / "pytest.tsv"
DEFAULT_ARTIFACT_ROOT = CONTROL_ROOT.parent / ".juncture-parity-artifacts"
DEFAULT_WORK_ROOT = CONTROL_ROOT.parent / ".juncture-parity-work"
SIDES = {"oracle": "reference", "reference": "reference", "candidate": "candidate"}
VERSIONS = {"3.11", "3.12", "3.13", "3.14"}
CASE_ID = re.compile(r"P[0-9]{4}\Z")
_SECRET_ASSIGNMENT = re.compile(
    r"(?i)(\b(?:access[_-]?token|api[_-]?key|authorization|password|secret|token)\b\s*[:=]\s*)(?:\"[^\"]*\"|'[^']*'|[^\s,;]+)"
)
_BEARER_SECRET = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+=*")


class RunError(RuntimeError):
    """The requested exact pytest assignment cannot be run safely."""


def _prepare_offline_cli_compose_shim(
    child_env: dict[str, str], temporary_root: Path
) -> None:
    """Provide only the Docker Compose version probe used by CLI unit tests."""

    shim_directory = temporary_root / "offline-cli-compose-shim"
    shim_directory.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        shim = shim_directory / "docker-compose.cmd"
        shim.write_text(
            '@echo off\r\n'
            'if "%~1"=="--version" if "%~2"=="--short" (\r\n'
            '  echo 2.27.0\r\n'
            '  exit /b 0\r\n'
            ')\r\n'
            'echo Offline CLI shim only supports the version probe 1>&2\r\n'
            'exit /b 127\r\n',
            encoding="utf-8",
        )
    else:
        shim = shim_directory / "docker-compose"
        shim.write_text(
            "#!/bin/sh\n"
            'if [ "$1" = "--version" ] && [ "$2" = "--short" ]; then\n'
            "  printf '%s\\n' '2.27.0'\n"
            "  exit 0\n"
            "fi\n"
            "printf '%s\\n' 'Offline CLI shim only supports the version probe' >&2\n"
            "exit 127\n",
            encoding="utf-8",
        )
        shim.chmod(0o755)
    child_env["PATH"] = str(shim_directory) + os.pathsep + child_env.get("PATH", "")


def load_case(case_id: str, python_version: str) -> dict[str, str]:
    """Read and validate one row from the upstream-derived TSV inventory."""

    if not CASE_ID.fullmatch(case_id):
        raise RunError(f"invalid pytest inventory ID: {case_id!r}")
    if python_version not in VERSIONS:
        raise RunError(f"unsupported Python version: {python_version!r}")
    try:
        with INVENTORY_FILE.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            required = {"id", "lib", "node", "versions", "marks", "params"}
            if reader.fieldnames is None or not required.issubset(reader.fieldnames):
                raise RunError("pytest inventory is missing required columns")
            matches = [row for row in reader if row.get("id") == case_id]
    except OSError as error:
        raise RunError(f"could not read pytest inventory: {INVENTORY_FILE}") from error
    if len(matches) != 1:
        raise RunError(
            f"expected exactly one inventory row for {case_id}, found {len(matches)}"
        )
    row = matches[0]
    library = row.get("lib", "")
    try:
        stage.suite_library(library)
    except stage.pair.PairError:
        raise RunError(
            f"inventory row {case_id} names an unsupported library: {library!r}"
        )
    if python_version not in row.get("versions", "").split(","):
        raise RunError(f"{case_id} is not inventoried for Python {python_version}")
    nodeid = row.get("node", "")
    test_path = PurePosixPath(nodeid.split("::", 1)[0])
    if (
        not nodeid
        or not nodeid.startswith("tests/")
        or test_path.is_absolute()
        or ".." in test_path.parts
        or test_path.suffix != ".py"
        or len(nodeid.split("::")) < 2
    ):
        raise RunError(f"inventory row {case_id} has an unsafe or malformed node ID")
    return row


def load_file(
    library: str, file_path: str, python_version: str, lane: str | None = None
) -> tuple[str, list[dict[str, str]]]:
    """Resolve one staged test file and its exact inventory rows."""

    try:
        inventory_library = stage.inventory_library(library)
        suite_library = stage.suite_library(library)
    except stage.pair.PairError as error:
        raise RunError(f"unknown test library: {library!r}") from error
    if python_version not in VERSIONS:
        raise RunError(f"unsupported Python version: {python_version!r}")
    if lane is not None and lane not in {"unit", "integration"}:
        raise RunError(f"unsupported test lane: {lane!r}")
    relative = PurePosixPath(file_path)
    library_dir = PurePosixPath(stage.SUITE_DIRS[suite_library]).name
    if relative.parts and relative.parts[0] == library_dir:
        relative = PurePosixPath(*relative.parts[1:])
    if (
        relative.is_absolute()
        or ".." in relative.parts
        or len(relative.parts) < 2
        or relative.parts[0] != "tests"
        or relative.suffix != ".py"
    ):
        raise RunError(f"test file must be a safe tests/*.py path: {file_path!r}")
    normalized = relative.as_posix()
    try:
        with INVENTORY_FILE.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            rows = [
                row
                for row in reader
                if row.get("lib") == inventory_library
                and python_version in row.get("versions", "").split(",")
                and row.get("node", "").split("::", 1)[0] == normalized
                and (lane is None or _lane(row) == lane)
            ]
    except OSError as error:
        raise RunError(f"could not read pytest inventory: {INVENTORY_FILE}") from error
    if not rows:
        raise RunError(
            f"no pinned pytest rows for {library}/{normalized} on Python {python_version}"
        )
    return normalized, rows


def _environment_python(environment: Path) -> Path:
    if os.name == "nt":
        return environment / "Scripts" / "python.exe"
    return environment / "bin" / "python"


def _python_version(interpreter: Path) -> str:
    result = subprocess.run(
        [str(interpreter), "--version"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise RunError(f"could not run the selected environment Python: {detail}")
    output = (result.stdout or result.stderr).strip()
    match = re.fullmatch(r"Python ([0-9]+\.[0-9]+\.[0-9]+(?:[A-Za-z0-9.+-]*))", output)
    if match is None:
        raise RunError(f"unrecognized Python version response: {output!r}")
    return match.group(1)


def _scrub_log(value: str | None) -> str:
    """Redact common credential forms before storing pytest output."""

    if not value:
        return ""
    cleaned = _BEARER_SECRET.sub("Bearer <redacted>", value)
    return _SECRET_ASSIGNMENT.sub(r"\1<redacted>", cleaned)


def _pinned_roots() -> tuple[Path, ...]:
    try:
        manifest = json.loads(
            (CONTROL_ROOT / "parity" / "pins.json").read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as error:
        raise RunError("could not read the pinned source manifest") from error
    roots: list[Path] = []
    for role in ("reference", "candidate"):
        record = manifest.get(role)
        if not isinstance(record, dict) or not isinstance(record.get("path"), str):
            raise RunError(f"source pin has no valid {role} repository path")
        path = Path(record["path"])
        if path.is_absolute():
            raise RunError(f"source pin has an unsafe {role} repository path")
        try:
            roots.append((CONTROL_ROOT / path).resolve(strict=True))
        except OSError as error:
            raise RunError(f"pinned {role} source checkout is missing") from error
    return tuple(roots)


def _outside_sources(path: Path, label: str, roots: tuple[Path, ...]) -> Path:
    supplied = Path(path)
    if supplied.is_symlink():
        raise RunError(f"{label} directory must not be a symlink: {supplied}")
    resolved = supplied.resolve(strict=False)
    if any(resolved.is_relative_to(root) for root in roots):
        raise RunError(f"{label} directory must be outside the pinned source trees")
    return resolved


def _pytest_command(
    interpreter: Path,
    row: dict[str, str],
    report_path: Path,
    *,
    offline: bool = False,
) -> list[str]:
    nodeid = row["node"]
    test_file = nodeid.split("::", 1)[0]
    command = [
        str(interpreter),
        "-m",
        "pytest",
        "-p",
        "parity.report",
        "-p",
        "parity.selector",
        "-vv",
        "-ra",
        "--strict-markers",
        "--strict-config",
        "--juncture-report",
        str(report_path),
        "--juncture-exact-nodeid",
        nodeid,
    ]
    if offline:
        command.extend(("-p", "parity.offline"))
    if "integration" in row.get("marks", "").split(","):
        command.extend(("-m", "integration"))
    if row["lib"] in {"langgraph", "prebuilt"}:
        command.append("--snapshot-warn-unused")
    command.append(test_file)
    return command


def _pytest_file_command(
    interpreter: Path,
    library: str,
    file_path: str,
    lane: str,
    report_path: Path,
    *,
    offline: bool = False,
) -> list[str]:
    command = [
        str(interpreter),
        "-m",
        "pytest",
        "-p",
        "parity.report",
        "-p",
        "parity.selector",
        "-vv",
        "-ra",
        "--strict-markers",
        "--strict-config",
        "--juncture-report",
        str(report_path),
        "--juncture-exact-file",
        file_path,
    ]
    if offline:
        command.extend(("-p", "parity.offline"))
    if lane == "integration":
        command.extend(("-m", "integration"))
    elif lane == "unit":
        command.extend(("-m", "not integration"))
    if library in {"langgraph", "prebuilt"}:
        command.append("--snapshot-warn-unused")
    command.append(file_path)
    return command


def _lane(row: dict[str, str]) -> str:
    return "integration" if "integration" in row.get("marks", "").split(",") else "unit"


def _read_events(report_path: Path) -> list[dict[str, Any]]:
    try:
        with report_path.open(encoding="utf-8") as stream:
            return [json.loads(line) for line in stream if line.strip()]
    except (OSError, json.JSONDecodeError) as error:
        raise RunError(
            f"pytest did not produce a valid event report: {report_path}"
        ) from error


def _read_offline_report(report_path: Path, *, required: bool) -> dict[str, Any] | None:
    if not report_path.exists():
        if required:
            raise RunError(f"offline pytest process did not write network evidence: {report_path}")
        return None
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RunError(f"offline network evidence is invalid: {report_path}") from error
    if not isinstance(report, dict) or report.get("schema") != "juncture-offline-network-v1":
        raise RunError(f"offline network evidence has an unrecognized schema: {report_path}")
    if report.get("status") != "pass":
        raise RunError(f"offline network policy failed: {report_path}")
    return report


def _receipt_status(returncode: int, terminals: list[dict[str, Any]]) -> str:
    if len(terminals) != 1:
        return "fail"
    terminal = terminals[0].get("status")
    if terminal == "skipped" and returncode == 0:
        return "upstream-skip"
    if terminal == "passed" and returncode == 0:
        return "pass"
    return "fail"


def run_case(
    case_id: str,
    side: str,
    python_version: str,
    environment: Path,
    *,
    artifacts: Path | None = None,
    work_root: Path | None = None,
    offline: bool = False,
) -> dict[str, Any]:
    """Stage and execute one exact row with no shell or approximate selector."""

    row = load_case(case_id, python_version)
    if side not in SIDES:
        raise RunError(f"unsupported side {side!r}; choose oracle or candidate")
    normalized_side = SIDES[side]
    roots = _pinned_roots()
    environment_root = Path(environment).resolve(strict=True)
    if not environment_root.is_dir():
        raise RunError(f"selected environment is not a directory: {environment_root}")
    if any(environment_root.is_relative_to(root) for root in roots):
        raise RunError("selected environment must be outside both source checkouts")
    interpreter = _environment_python(environment_root)
    if not interpreter.is_file():
        raise RunError(f"selected environment has no Python executable: {interpreter}")
    actual_version = _python_version(interpreter)
    if ".".join(actual_version.split(".")[:2]) != python_version:
        raise RunError(
            f"selected environment is Python {actual_version}, requested {python_version}"
        )

    artifact_root = _outside_sources(
        artifacts or DEFAULT_ARTIFACT_ROOT, "artifact", roots
    )
    workspace_root = _outside_sources(work_root or DEFAULT_WORK_ROOT, "work", roots)
    artifact_root.mkdir(parents=True, exist_ok=True)
    workspace_root.mkdir(parents=True, exist_ok=True)
    run_token = uuid.uuid4().hex
    stem = (
        f"{case_id}-{normalized_side}-py{python_version.replace('.', '')}-{run_token}"
    )
    report_path = artifact_root / f"{stem}.jsonl"
    log_path = artifact_root / f"{stem}.log"
    receipt_path = artifact_root / f"{stem}.json"
    network_report_path = artifact_root / f"{stem}.offline-network.json"

    child_env = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
        child_env.pop(key, None)
    child_env["PYTHONPATH"] = str(CONTROL_ROOT)
    child_env["PYTHONNOUSERSITE"] = "1"
    if offline:
        child_env["JUNCTURE_OFFLINE_REPORT"] = str(network_report_path)

    started = datetime.now(UTC).isoformat()
    with tempfile.TemporaryDirectory(
        prefix="juncture-one-case-", dir=workspace_root
    ) as temporary:
        if offline:
            offline_guard.prepare_child_environment(child_env, Path(temporary))
            if row["lib"] == "cli":
                _prepare_offline_cli_compose_shim(child_env, Path(temporary))
        stage_root = Path(temporary) / "stage"
        suite_library = stage.suite_library(row["lib"])
        project = stage.stage(suite_library, normalized_side, stage_root)
        test_file = project.joinpath(
            *PurePosixPath(row["node"].split("::", 1)[0]).parts
        )
        if not test_file.is_file():
            raise RunError(f"the pinned staged test file is missing: {test_file}")
        command = _pytest_command(interpreter, row, report_path, offline=offline)
        completed = subprocess.run(
            command,
            check=False,
            cwd=project,
            env=child_env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    stdout = _scrub_log(completed.stdout)
    stderr = _scrub_log(completed.stderr)
    log_path.write_text(
        "".join(
            part
            for part in (
                "[stdout]\n" + stdout if stdout else "",
                "[stderr]\n" + stderr if stderr else "",
            )
        ),
        encoding="utf-8",
    )
    events = _read_events(report_path) if report_path.exists() else []
    offline_report = _read_offline_report(network_report_path, required=offline)
    collections = [
        event
        for event in events
        if event.get("phase") == "collection" and event.get("nodeid") == row["node"]
    ]
    terminals = [
        event
        for event in events
        if event.get("phase") == "terminal" and event.get("nodeid") == row["node"]
    ]
    status = _receipt_status(completed.returncode, terminals)
    finished = datetime.now(UTC).isoformat()
    pins = json.loads(
        (CONTROL_ROOT / "parity" / "pins.json").read_text(encoding="utf-8")
    )
    receipt = {
        "schema": "juncture-pytest-run-v1",
        "id": case_id,
        "requested_side": side,
        "side": normalized_side,
        "python": python_version,
        "python_full_version": actual_version,
        "library": row["lib"],
        "lane": _lane(row),
        "nodeid": row["node"],
        "parameters": row.get("params", "-"),
        "markers": row.get("marks", "-"),
        "collection_matches": len(collections),
        "terminal_records": len(terminals),
        "terminal_status": terminals[-1].get("status") if terminals else None,
        "status": status,
        "returncode": completed.returncode,
        "attempt": 1,
        "source_sha": pins["reference"]["revision"],
        "candidate_sha": pins["candidate"]["revision"],
        "native_sha": pins["native"]["revision"],
        "control_sha": pins["control"]["revision"],
        "source_tree": pins["reference"]["tree"],
        "candidate_tree": pins["candidate"]["tree"],
        "native_tree": pins["native"]["tree"],
        "control_tree": pins["control"]["tree"],
        "lock_sha256": pins[normalized_side]["locks"][
            f"{stage.SUITE_DIRS[stage.suite_library(row['lib'])]}/uv.lock"
        ],
        "environment": str(environment_root),
        "offline": offline,
        "offline_network_report": str(network_report_path) if offline else None,
        "offline_blocked_attempts": (
            offline_report.get("blocked_attempts", []) if offline_report else []
        ),
        "offline_simulated_requests": (
            offline_report.get("simulated_requests", []) if offline_report else []
        ),
        "command": command,
        "report": str(report_path),
        "log": str(log_path),
        "started_at": started,
        "finished_at": finished,
    }
    temporary_receipt = receipt_path.with_name(receipt_path.name + ".tmp")
    temporary_receipt.write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    temporary_receipt.replace(receipt_path)
    receipt["receipt"] = str(receipt_path)
    return receipt


def run_file(
    library: str,
    file_path: str,
    side: str,
    python_version: str,
    environment: Path,
    *,
    lane: str | None = None,
    artifacts: Path | None = None,
    work_root: Path | None = None,
    offline: bool = False,
) -> dict[str, Any]:
    """Run every pinned ID from one exact test file as one file assignment."""

    normalized_file, rows = load_file(library, file_path, python_version, lane)
    if side not in SIDES:
        raise RunError(f"unsupported side {side!r}; choose oracle or candidate")
    normalized_side = SIDES[side]
    lanes = {_lane(row) for row in rows}
    if len(lanes) != 1:
        raise RunError(
            f"one file cannot mix test lanes without an explicit --lane: {sorted(lanes)}"
        )
    lane = next(iter(lanes))
    roots = _pinned_roots()
    environment_root = Path(environment).resolve(strict=True)
    if not environment_root.is_dir():
        raise RunError(f"selected environment is not a directory: {environment_root}")
    if any(environment_root.is_relative_to(root) for root in roots):
        raise RunError("selected environment must be outside both source checkouts")
    interpreter = _environment_python(environment_root)
    if not interpreter.is_file():
        raise RunError(f"selected environment has no Python executable: {interpreter}")
    actual_version = _python_version(interpreter)
    if ".".join(actual_version.split(".")[:2]) != python_version:
        raise RunError(
            f"selected environment is Python {actual_version}, requested {python_version}"
        )

    artifact_root = _outside_sources(
        artifacts or DEFAULT_ARTIFACT_ROOT, "artifact", roots
    )
    workspace_root = _outside_sources(work_root or DEFAULT_WORK_ROOT, "work", roots)
    artifact_root.mkdir(parents=True, exist_ok=True)
    workspace_root.mkdir(parents=True, exist_ok=True)
    run_token = uuid.uuid4().hex
    file_token = re.sub(r"[^A-Za-z0-9._-]+", "_", normalized_file)
    stem = (
        f"FILE-{library}-{file_token}-{normalized_side}-py"
        f"{python_version.replace('.', '')}-{run_token}"
    )
    report_path = artifact_root / f"{stem}.jsonl"
    log_path = artifact_root / f"{stem}.log"
    receipt_path = artifact_root / f"{stem}.json"
    network_report_path = artifact_root / f"{stem}.offline-network.json"
    child_env = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
        child_env.pop(key, None)
    child_env["PYTHONPATH"] = str(CONTROL_ROOT)
    child_env["PYTHONNOUSERSITE"] = "1"
    if offline:
        child_env["JUNCTURE_OFFLINE_REPORT"] = str(network_report_path)

    started = datetime.now(UTC).isoformat()
    with tempfile.TemporaryDirectory(
        prefix="juncture-test-file-", dir=workspace_root
    ) as temporary:
        if offline:
            offline_guard.prepare_child_environment(child_env, Path(temporary))
            if library == "cli":
                _prepare_offline_cli_compose_shim(child_env, Path(temporary))
        suite_library = stage.suite_library(library)
        inventory_library = stage.inventory_library(library)
        project = stage.stage(suite_library, normalized_side, Path(temporary) / "stage")
        staged_file = project.joinpath(*PurePosixPath(normalized_file).parts)
        if not staged_file.is_file():
            raise RunError(f"the pinned staged test file is missing: {staged_file}")
        command = _pytest_file_command(
            interpreter,
            inventory_library,
            normalized_file,
            lane,
            report_path,
            offline=offline,
        )
        completed = subprocess.run(
            command,
            check=False,
            cwd=project,
            env=child_env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    stdout = _scrub_log(completed.stdout)
    stderr = _scrub_log(completed.stderr)
    log_path.write_text(
        "".join(
            part
            for part in (
                "[stdout]\n" + stdout if stdout else "",
                "[stderr]\n" + stderr if stderr else "",
            )
        ),
        encoding="utf-8",
    )
    events = _read_events(report_path) if report_path.exists() else []
    offline_report = _read_offline_report(network_report_path, required=offline)
    expected_by_node = {row["node"]: row for row in rows}
    collection_events = [
        event
        for event in events
        if event.get("phase") == "collection" and event.get("status") == "collected"
    ]
    observed_nodes = [str(event.get("nodeid", "")) for event in collection_events]
    observed_counts = Counter(observed_nodes)
    unexpected_nodes = sorted(set(observed_nodes) - set(expected_by_node))
    duplicate_nodes = sorted(
        nodeid for nodeid, count in observed_counts.items() if count > 1
    )
    terminals_by_node: dict[str, list[dict[str, Any]]] = {}
    for event in events:
        if event.get("phase") == "terminal":
            terminals_by_node.setdefault(str(event.get("nodeid", "")), []).append(event)
    missing_terminal = sorted(
        nodeid
        for nodeid in expected_by_node
        if len(terminals_by_node.get(nodeid, [])) != 1
    )
    terminal_statuses = {
        nodeid: records[-1].get("status")
        for nodeid, records in terminals_by_node.items()
        if nodeid in expected_by_node and records
    }
    sessions = [event for event in events if event.get("phase") == "session"]
    expected_nodes = set(expected_by_node)
    unexpected_terminal_nodes = sorted(set(terminals_by_node) - expected_nodes)
    observed_set = set(observed_nodes)
    missing_nodes = sorted(expected_nodes - observed_set)
    all_terminals_accepting = (
        not missing_terminal
        and all(
            status in {"passed", "skipped"} for status in terminal_statuses.values()
        )
        and len(terminal_statuses) == len(expected_nodes)
    )
    session_passed = (
        len(sessions) == 1
        and sessions[0].get("status") == "passed"
        and sessions[0].get("exit_status") == 0
    )
    passed = (
        completed.returncode == 0
        and not missing_nodes
        and not unexpected_nodes
        and not unexpected_terminal_nodes
        and not duplicate_nodes
        and all_terminals_accepting
        and session_passed
        and (offline_report is not None if offline else True)
    )
    skipped_count = sum(status == "skipped" for status in terminal_statuses.values())
    status = (
        "pass"
        if passed and skipped_count == 0
        else ("upstream-skip" if passed else "fail")
    )
    finished = datetime.now(UTC).isoformat()
    pins = json.loads(
        (CONTROL_ROOT / "parity" / "pins.json").read_text(encoding="utf-8")
    )
    receipt = {
        "schema": "juncture-pytest-file-run-v1",
        "file": normalized_file,
        "library": inventory_library,
        "lane": lane,
        "requested_side": side,
        "side": normalized_side,
        "python": python_version,
        "python_full_version": actual_version,
        "expected_ids": [row["id"] for row in rows],
        "expected_nodes": sorted(expected_nodes),
        "observed_nodes": sorted(observed_nodes),
        "missing_nodes": missing_nodes,
        "unexpected_nodes": unexpected_nodes,
        "unexpected_terminal_nodes": unexpected_terminal_nodes,
        "duplicate_nodes": duplicate_nodes,
        "terminal_statuses": terminal_statuses,
        "terminal_records": sum(len(records) for records in terminals_by_node.values()),
        "skipped": skipped_count,
        "status": status,
        "returncode": completed.returncode,
        "attempt": 1,
        "source_sha": pins["reference"]["revision"],
        "candidate_sha": pins["candidate"]["revision"],
        "native_sha": pins["native"]["revision"],
        "control_sha": pins["control"]["revision"],
        "source_tree": pins["reference"]["tree"],
        "candidate_tree": pins["candidate"]["tree"],
        "native_tree": pins["native"]["tree"],
        "control_tree": pins["control"]["tree"],
        "lock_sha256": pins[normalized_side]["locks"][
            f"{stage.SUITE_DIRS[suite_library]}/uv.lock"
        ],
        "environment": str(environment_root),
        "offline": offline,
        "offline_network_report": str(network_report_path) if offline else None,
        "offline_blocked_attempts": (
            offline_report.get("blocked_attempts", []) if offline_report else []
        ),
        "offline_simulated_requests": (
            offline_report.get("simulated_requests", []) if offline_report else []
        ),
        "command": command,
        "report": str(report_path),
        "log": str(log_path),
        "started_at": started,
        "finished_at": finished,
    }
    temporary_receipt = receipt_path.with_name(receipt_path.name + ".tmp")
    temporary_receipt.write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    temporary_receipt.replace(receipt_path)
    receipt["receipt"] = str(receipt_path)
    return receipt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=sorted(SIDES), required=True)
    parser.add_argument("--python", choices=sorted(VERSIONS), required=True)
    parser.add_argument("--environment", required=True, type=Path)
    parser.add_argument("--id", dest="case_id")
    parser.add_argument("--file")
    parser.add_argument("--lane", choices=("unit", "integration"))
    parser.add_argument("--library", choices=stage.INVENTORY_LIBRARIES)
    parser.add_argument("--artifacts", type=Path, default=DEFAULT_ARTIFACT_ROOT)
    parser.add_argument("--work-root", type=Path, default=DEFAULT_WORK_ROOT)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="block outbound sockets and simulate the five pinned template HEAD checks",
    )
    args = parser.parse_args(argv)
    if bool(args.case_id) == bool(args.file):
        parser.error("choose exactly one of --id or --file")
    try:
        if args.case_id:
            if args.library or args.lane:
                parser.error("--library and --lane are only used with --file")
            receipt = run_case(
                args.case_id,
                args.side,
                args.python,
                args.environment,
                artifacts=args.artifacts,
                work_root=args.work_root,
                offline=args.offline,
            )
        else:
            if args.library is None:
                parser.error("--library is required with --file")
            receipt = run_file(
                args.library,
                args.file,
                args.side,
                args.python,
                args.environment,
                lane=args.lane,
                artifacts=args.artifacts,
                work_root=args.work_root,
                offline=args.offline,
            )
    except (OSError, RunError, stage.pair.PairError) as error:
        print(f"parity run error: {error}", file=sys.stderr)
        return 2
    framework_log = Path(receipt["log"]).read_text(encoding="utf-8")
    if framework_log:
        print(framework_log, end="", file=sys.stderr)
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0 if receipt["status"] in {"pass", "upstream-skip"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
