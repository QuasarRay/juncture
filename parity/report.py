"""Write pytest collection and per-phase events as newline-delimited JSON."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import pytest

SCHEMA = "juncture-pytest-event-v1"
_SENSITIVE_PARAMETER = re.compile(
    r"token|secret|password|api[_-]?key|authorization", re.IGNORECASE
)


def _safe_value(value: Any, *, key: str = "", depth: int = 0) -> Any:
    if _SENSITIVE_PARAMETER.search(key):
        return "<redacted>"
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, bytes):
        return {
            "type": "bytes",
            "size": len(value),
            "sha256": hashlib.sha256(value).hexdigest(),
        }
    if isinstance(value, Path):
        return str(value)
    if depth >= 5:
        return {"type": type(value).__qualname__, "truncated": True}
    if isinstance(value, dict):
        return {
            str(child_key): _safe_value(child, key=str(child_key), depth=depth + 1)
            for child_key, child in value.items()
        }
    if isinstance(value, (list, tuple, set, frozenset)):
        values = list(value)
        safe = [_safe_value(child, depth=depth + 1) for child in values[:100]]
        if len(values) > 100:
            safe.append({"truncated_items": len(values) - 100})
        return safe
    return {"type": f"{type(value).__module__}.{type(value).__qualname__}"}


def _metadata(item: Any) -> dict[str, Any]:
    callspec = getattr(item, "callspec", None)
    parameters = {} if callspec is None else _safe_value(callspec.params)
    markers = []
    for mark in item.iter_markers():
        markers.append(
            {
                "name": mark.name,
                "args": _safe_value(mark.args),
                "kwargs": _safe_value(mark.kwargs),
            }
        )
    return {"parameters": parameters, "markers": markers}


def _report_metadata(report: Any) -> dict[str, Any]:
    for key, value in getattr(report, "user_properties", ()):
        if key == "juncture_metadata":
            try:
                metadata = json.loads(value)
            except (TypeError, json.JSONDecodeError):
                break
            if isinstance(metadata, dict):
                return metadata
    return {"parameters": {}, "markers": []}


class JunctureReport:
    """Pytest plugin that records collection, phase, and terminal events."""

    def __init__(self, path: Path, config: Any) -> None:
        self.path = path
        self.config = config
        workerinput = getattr(config, "workerinput", None)
        self.is_worker = isinstance(workerinput, dict)
        self.worker_id = (
            workerinput.get("workerid")
            if self.is_worker
            else os.environ.get("PYTEST_XDIST_WORKER", "master")
        )
        try:
            process_count = config.getoption("numprocesses", default=0)
        except (AttributeError, ValueError):
            process_count = 0
        self.has_xdist = self.is_worker or bool(process_count)
        self._item_metadata: dict[str, dict[str, Any]] = {}
        self._states: dict[tuple[str, str, int], dict[str, Any]] = {}

    def _output_path(self) -> Path:
        if not self.has_xdist or self.worker_id == "master":
            return self.path
        return self.path.with_name(
            f"{self.path.stem}.{self.worker_id}{self.path.suffix or '.jsonl'}"
        )

    def _write(self, record: dict[str, Any]) -> None:
        output = self._output_path()
        output.parent.mkdir(parents=True, exist_ok=True)
        row = {"schema": SCHEMA, **record}
        with output.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")

    def _collection_on_this_process(self) -> bool:
        return not self.has_xdist or self.is_worker

    def _metadata_for_report(self, report: Any) -> dict[str, Any]:
        metadata = _report_metadata(report)
        if not metadata["parameters"] and not metadata["markers"]:
            metadata = self._item_metadata.get(report.nodeid, metadata)
        return metadata

    def pytest_itemcollected(self, item: Any) -> None:
        self._item_metadata[item.nodeid] = _metadata(item)

    def pytest_collection_finish(self, session: Any) -> None:
        if not self._collection_on_this_process():
            return
        for item in session.items:
            metadata = self._item_metadata.get(item.nodeid, _metadata(item))
            self._write(
                {
                    "nodeid": item.nodeid,
                    "phase": "collection",
                    "outcome": "collected",
                    "status": "collected",
                    "worker_id": self.worker_id,
                    **metadata,
                }
            )

    def pytest_collectreport(self, report: Any) -> None:
        if not self._collection_on_this_process() or report.outcome == "passed":
            return
        self._write(
            {
                "nodeid": report.nodeid,
                "phase": "collection",
                "outcome": report.outcome,
                "status": report.outcome,
                "worker_id": self.worker_id,
            }
        )

    def pytest_deselected(self, items: list[Any]) -> None:
        if not self._collection_on_this_process():
            return
        for item in items:
            metadata = self._item_metadata.get(item.nodeid, _metadata(item))
            self._write(
                {
                    "nodeid": item.nodeid,
                    "phase": "deselection",
                    "outcome": "deselected",
                    "status": "deselected",
                    "worker_id": self.worker_id,
                    **metadata,
                }
            )

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item: Any, call: Any) -> Any:
        outcome = yield
        report = outcome.get_result()
        report.user_properties.append(
            ("juncture_metadata", json.dumps(_metadata(item), sort_keys=True))
        )

    def pytest_runtest_logreport(self, report: Any) -> None:
        # xdist workers write collection rows to their own file. The controller
        # receives phase reports from workers and writes those exactly once.
        if self.has_xdist and self.is_worker:
            return
        worker_id = getattr(report, "worker_id", None) or self.worker_id
        try:
            attempt = int(getattr(report, "rerun", 0)) + 1
        except (TypeError, ValueError):
            attempt = 1
        key = (report.nodeid, str(worker_id), attempt)
        state = self._states.setdefault(
            key,
            {"phases": {}, "metadata": self._metadata_for_report(report)},
        )
        state["phases"][report.when] = report.outcome
        metadata = state["metadata"]
        self._write(
            {
                "nodeid": report.nodeid,
                "phase": report.when,
                "outcome": report.outcome,
                "status": report.outcome,
                "worker_id": str(worker_id),
                "attempt": attempt,
                "duration_seconds": report.duration,
                "wasxfail": getattr(report, "wasxfail", None),
                **metadata,
            }
        )
        if report.when == "teardown":
            self._write_terminal(report.nodeid, str(worker_id), attempt, state)

    @staticmethod
    def _terminal_status(phases: dict[str, str]) -> str:
        outcomes = set(phases.values())
        if "failed" in outcomes:
            return "failed"
        if "skipped" in outcomes:
            return "skipped"
        if all(
            phases.get(phase) == "passed" for phase in ("setup", "call", "teardown")
        ):
            return "passed"
        return "incomplete"

    def _write_terminal(
        self,
        nodeid: str,
        worker_id: str,
        attempt: int,
        state: dict[str, Any],
    ) -> None:
        status = self._terminal_status(state["phases"])
        self._write(
            {
                "nodeid": nodeid,
                "phase": "terminal",
                "outcome": status,
                "status": status,
                "worker_id": worker_id,
                "attempt": attempt,
                "phases": dict(state["phases"]),
                **state["metadata"],
            }
        )

    def pytest_sessionfinish(self, session: Any, exitstatus: int) -> None:
        if self.has_xdist and self.is_worker:
            return
        for (nodeid, worker_id, attempt), state in self._states.items():
            if "teardown" not in state["phases"]:
                self._write_terminal(nodeid, worker_id, attempt, state)
        self._write(
            {
                "nodeid": "",
                "phase": "session",
                "outcome": "passed" if exitstatus == 0 else "failed",
                "status": "passed" if exitstatus == 0 else "failed",
                "worker_id": self.worker_id,
                "exit_status": int(exitstatus),
            }
        )


def pytest_addoption(parser: Any) -> None:
    group = parser.getgroup("juncture parity")
    group.addoption("--juncture-report", action="store", default=None)


def pytest_configure(config: Any) -> None:
    raw_path = config.getoption("juncture_report", default=None)
    if not raw_path:
        return
    plugin = JunctureReport(Path(raw_path), config)
    config.pluginmanager.register(plugin, "juncture-report-writer")


def pytest_unconfigure(config: Any) -> None:
    plugin = config.pluginmanager.getplugin("juncture-report-writer")
    if plugin is not None:
        config.pluginmanager.unregister(plugin)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate", required=True, type=Path)
    args = parser.parse_args(argv)
    valid = 0
    try:
        with args.validate.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                record = json.loads(line)
                if record.get("schema") != SCHEMA:
                    raise ValueError(f"line {line_number} has the wrong event schema")
                valid += 1
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"report error: {error}", file=sys.stderr)
        return 2
    print(f"validated {valid} pytest event records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
