from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from parity import selector

CONTROL_ROOT = Path(__file__).resolve().parents[2]


def test_exact_items_handles_spaces_and_brackets_without_expression_parsing() -> None:
    nodeid = "test_select.py::test_value[case with spaces [and brackets]]"
    selected_item = SimpleNamespace(nodeid=nodeid)
    other_item = SimpleNamespace(nodeid="test_select.py::test_other")

    selected, deselected = selector.exact_items([other_item, selected_item], nodeid)

    assert selected == [selected_item]
    assert deselected == [other_item]


def test_exact_file_items_keeps_all_items_from_only_the_staged_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first_path = tmp_path / "tests/test_one.py"
    other_path = tmp_path / "tests/test_two.py"
    first_path.parent.mkdir(parents=True)
    first_path.write_text("", encoding="utf-8")
    other_path.write_text("", encoding="utf-8")
    first = SimpleNamespace(path=first_path)
    second = SimpleNamespace(path=first_path)
    other = SimpleNamespace(path=other_path)
    monkeypatch.chdir(tmp_path)

    selected, deselected = selector.exact_file_items(
        [first, other, second], "tests/test_one.py"
    )

    assert selected == [first, second]
    assert deselected == [other]


def test_exact_file_items_rejects_empty_or_unsafe_paths(tmp_path: Path) -> None:
    with pytest.raises(selector.SelectionError, match="found 0"):
        selector.exact_file_items([], "tests/test_empty.py")
    with pytest.raises(selector.SelectionError, match="unsafe"):
        selector.exact_file_items([], "tests/../test_escape.py")


@pytest.mark.parametrize("count", [0, 2])
def test_exact_items_rejects_zero_or_multiple_matches(count: int) -> None:
    nodeid = "test_select.py::test_duplicate"
    items = [SimpleNamespace(nodeid=nodeid) for _ in range(count)]

    with pytest.raises(selector.SelectionError, match="expected exactly one"):
        selector.exact_items(items, nodeid)


def test_pytest_plugin_runs_only_the_complete_node_id(tmp_path: Path) -> None:
    test_file = tmp_path / "test_select.py"
    test_file.write_text(
        "import pytest\n"
        "@pytest.mark.parametrize('value', ['safe'], ids=['case with spaces [and brackets]'])\n"
        "def test_value(value): assert value == 'safe'\n"
        "def test_other(): assert False\n",
        encoding="utf-8",
    )
    nodeid = "test_select.py::test_value[case with spaces [and brackets]]"
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(CONTROL_ROOT)
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "parity.selector",
            "--juncture-exact-nodeid",
            nodeid,
            "-q",
            test_file.name,
        ],
        check=False,
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "1 passed, 1 deselected" in result.stdout


def test_pytest_plugin_runs_every_item_from_the_complete_file_path(
    tmp_path: Path,
) -> None:
    first_file = tmp_path / "test_first.py"
    second_file = tmp_path / "test_second.py"
    first_file.write_text(
        "def test_first(): assert True\ndef test_second(): assert True\n",
        encoding="utf-8",
    )
    second_file.write_text("def test_outside(): assert False\n", encoding="utf-8")
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(CONTROL_ROOT)
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "parity.selector",
            "--juncture-exact-file",
            first_file.name,
            "-q",
            first_file.name,
            second_file.name,
        ],
        check=False,
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "2 passed, 1 deselected" in result.stdout


@pytest.mark.parametrize(
    ("marker_expression", "expected_summary"),
    [
        ("not integration", "1 passed, 1 deselected"),
        ("integration", "1 passed, 1 deselected"),
    ],
)
def test_strict_marker_lanes_select_unit_or_integration_items(
    tmp_path: Path, marker_expression: str, expected_summary: str
) -> None:
    test_file = tmp_path / "test_lanes.py"
    test_file.write_text(
        "import pytest\n"
        "def test_unit(): assert True\n"
        "@pytest.mark.integration\n"
        "def test_integration(): assert True\n",
        encoding="utf-8",
    )
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(CONTROL_ROOT)
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "parity.selector",
            "--strict-markers",
            "-m",
            marker_expression,
            "-q",
            test_file.name,
        ],
        check=False,
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert expected_summary in result.stdout
