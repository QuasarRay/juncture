from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from parity.report import JunctureReport

CONTROL_ROOT = Path(__file__).resolve().parents[2]


def _pytest(
    test_file: Path,
    report_file: Path,
    *arguments: str,
) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(CONTROL_ROOT)
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "parity.report",
            "--juncture-report",
            str(report_file),
            "--rootdir",
            str(test_file.parent),
            *arguments,
            str(test_file),
        ],
        check=False,
        cwd=CONTROL_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _records(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_report_keeps_setup_skip_and_teardown_failure_nonpassing(
    tmp_path: Path,
) -> None:
    tests = tmp_path / "test_phases.py"
    tests.write_text(
        "import pytest\n"
        "@pytest.fixture\n"
        "def setup_skip():\n"
        "    pytest.skip('setup was skipped')\n"
        "@pytest.fixture\n"
        "def teardown_error():\n"
        "    yield\n"
        "    raise RuntimeError('teardown failed')\n"
        "def test_setup_skip(setup_skip): pass\n"
        "def test_teardown_failure(teardown_error): pass\n"
        "@pytest.mark.parametrize('value', ['alpha'])\n"
        "def test_parameter(value): assert value == 'alpha'\n",
        encoding="utf-8",
    )
    report = tmp_path / "phases.jsonl"

    result = _pytest(tests, report)

    assert result.returncode == 1
    rows = _records(report)
    by_test: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_test.setdefault(row["nodeid"], []).append(row)
    skipped = by_test["test_phases.py::test_setup_skip"]
    assert any(
        row["phase"] == "setup" and row["outcome"] == "skipped" for row in skipped
    )
    assert not any(row["phase"] == "call" for row in skipped)
    assert [row["status"] for row in skipped if row["phase"] == "terminal"] == [
        "skipped"
    ]

    failed = by_test["test_phases.py::test_teardown_failure"]
    assert any(row["phase"] == "call" and row["outcome"] == "passed" for row in failed)
    assert any(
        row["phase"] == "teardown" and row["outcome"] == "failed" for row in failed
    )
    assert [row["status"] for row in failed if row["phase"] == "terminal"] == ["failed"]

    parameter = by_test["test_phases.py::test_parameter[alpha]"]
    collected = next(row for row in parameter if row["phase"] == "collection")
    assert collected["parameters"] == {"value": "alpha"}
    assert "parametrize" in {mark["name"] for mark in collected["markers"]}
    assert all(row["worker_id"] == "master" for row in rows)


def test_report_captures_collection_failures_and_deselection(tmp_path: Path) -> None:
    broken = tmp_path / "test_broken.py"
    broken.write_text("def test_broken(:\n", encoding="utf-8")
    broken_report = tmp_path / "broken.jsonl"
    result = _pytest(broken, broken_report)
    assert result.returncode != 0
    assert any(
        row["phase"] == "collection" and row["outcome"] == "failed"
        for row in _records(broken_report)
    )

    selectable = tmp_path / "test_selectable.py"
    selectable.write_text(
        "def test_keep(): pass\ndef test_drop(): pass\n",
        encoding="utf-8",
    )
    selected_report = tmp_path / "selected.jsonl"
    selected = _pytest(selectable, selected_report, "-k", "keep")
    assert selected.returncode == 0
    rows = _records(selected_report)
    assert any(
        row["nodeid"] == "test_selectable.py::test_drop"
        and row["phase"] == "deselection"
        and row["status"] == "deselected"
        for row in rows
    )


def test_report_keeps_worker_identity_from_xdist_reports(tmp_path: Path) -> None:
    class PluginManager:
        @staticmethod
        def hasplugin(name: str) -> bool:
            return name == "xdist"

    config = SimpleNamespace(
        pluginmanager=PluginManager(),
        getoption=lambda _name, default=0: 2,
    )
    report_file = tmp_path / "workers.jsonl"
    plugin = JunctureReport(report_file, config)
    metadata = json.dumps({"parameters": {"value": 4}, "markers": []})

    for phase in ("setup", "call", "teardown"):
        report = SimpleNamespace(
            nodeid="test_workers.py::test_worker[4]",
            when=phase,
            outcome="passed",
            duration=0.01,
            user_properties=[("juncture_metadata", metadata)],
            worker_id="gw3",
            rerun=0,
        )
        plugin.pytest_runtest_logreport(report)
    plugin.pytest_runtest_logreport(
        SimpleNamespace(
            nodeid="test_workers.py::test_worker[4]",
            when="call",
            outcome="passed",
            duration=0.01,
            user_properties=[("juncture_metadata", metadata)],
            worker_id="gw3",
            rerun=1,
        )
    )

    rows = _records(report_file)
    assert any(row["worker_id"] == "gw3" and row["phase"] == "call" for row in rows)
    assert any(row["phase"] == "call" and row["attempt"] == 2 for row in rows)
    terminal = next(row for row in rows if row["phase"] == "terminal")
    assert terminal["worker_id"] == "gw3"
    assert terminal["status"] == "passed"
