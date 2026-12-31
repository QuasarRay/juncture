from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

from parity import run


def _inventory(
    path: Path,
    *,
    nodeid: str,
    library: str = "langgraph",
    versions: str = "3.11,3.12",
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=("id", "track", "lib", "node", "versions", "marks", "params"),
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerow(
            {
                "id": "P0001",
                "track": "01",
                "lib": library,
                "node": nodeid,
                "versions": versions,
                "marks": "-",
                "params": "-",
            }
        )


def test_load_case_reads_tsv_and_preserves_complete_node_id(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    nodeid = "tests/test_select.py::test_value[case with spaces [and brackets]]"
    inventory = tmp_path / "pytest.tsv"
    _inventory(inventory, nodeid=nodeid)
    monkeypatch.setattr(run, "INVENTORY_FILE", inventory)

    row = run.load_case("P0001", "3.12")

    assert row["node"] == nodeid
    assert row["lib"] == "langgraph"


def test_load_case_accepts_short_inventory_library_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    inventory = tmp_path / "pytest.tsv"
    _inventory(
        inventory,
        nodeid="tests/test_sdk.py::test_sdk",
        library="sdk-py",
    )
    monkeypatch.setattr(run, "INVENTORY_FILE", inventory)

    row = run.load_case("P0001", "3.12")

    assert row["lib"] == "sdk-py"
    assert run.stage.suite_library(row["lib"]) == "langgraph-sdk"


def test_load_file_resolves_all_rows_for_one_test_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    inventory = tmp_path / "pytest.tsv"
    inventory.parent.mkdir(parents=True, exist_ok=True)
    with inventory.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=("id", "track", "lib", "node", "versions", "marks", "params"),
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        for case_id, nodeid in (
            ("P0001", "tests/test_channels.py::test_first"),
            ("P0002", "tests/test_channels.py::test_second[value with spaces]"),
            ("P0003", "tests/test_other.py::test_other"),
        ):
            writer.writerow(
                {
                    "id": case_id,
                    "track": "01",
                    "lib": "langgraph",
                    "node": nodeid,
                    "versions": "3.11,3.12",
                    "marks": "-",
                    "params": "-",
                }
            )
    monkeypatch.setattr(run, "INVENTORY_FILE", inventory)

    file_path, rows = run.load_file(
        "langgraph", "langgraph/tests/test_channels.py", "3.12"
    )

    assert file_path == "tests/test_channels.py"
    assert [row["id"] for row in rows] == ["P0001", "P0002"]


def test_load_file_filters_mixed_files_to_one_lane(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    inventory = tmp_path / "pytest.tsv"
    inventory.parent.mkdir(parents=True, exist_ok=True)
    with inventory.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=("id", "track", "lib", "node", "versions", "marks", "params"),
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        for case_id, nodeid, marks in (
            ("P0001", "tests/test_sdk.py::test_unit", "-"),
            ("P0002", "tests/test_sdk.py::test_live", "integration"),
        ):
            writer.writerow(
                {
                    "id": case_id,
                    "track": "01",
                    "lib": "sdk-py",
                    "node": nodeid,
                    "versions": "3.11,3.12",
                    "marks": marks,
                    "params": "-",
                }
            )
    monkeypatch.setattr(run, "INVENTORY_FILE", inventory)

    _file, rows = run.load_file("langgraph-sdk", "tests/test_sdk.py", "3.12", "unit")

    assert [row["id"] for row in rows] == ["P0001"]


@pytest.mark.parametrize(
    ("case_id", "python_version", "message"),
    [
        ("P9999", "3.12", "found 0"),
        ("P0001", "3.14", "not inventoried"),
        ("bad id", "3.12", "invalid pytest inventory ID"),
    ],
)
def test_load_case_rejects_unknown_id_or_unavailable_python(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case_id: str,
    python_version: str,
    message: str,
) -> None:
    inventory = tmp_path / "pytest.tsv"
    _inventory(inventory, nodeid="tests/test_select.py::test_value")
    monkeypatch.setattr(run, "INVENTORY_FILE", inventory)

    with pytest.raises(run.RunError, match=message):
        run.load_case(case_id, python_version)


def test_pytest_command_uses_arguments_and_exact_selection(tmp_path: Path) -> None:
    nodeid = "tests/test_select.py::test_value[with spaces [and brackets]]"
    row = {
        "node": nodeid,
        "lib": "langgraph",
        "marks": "-",
    }

    command = run._pytest_command(
        Path("/venv/bin/python"), row, tmp_path / "events.jsonl"
    )

    assert isinstance(command, list)
    assert "--juncture-exact-nodeid" in command
    assert command[command.index("--juncture-exact-nodeid") + 1] == nodeid
    assert command[-1] == "tests/test_select.py"
    assert "--snapshot-warn-unused" in command
    assert not any("-k" == part for part in command)


def test_pytest_command_adds_offline_policy_only_when_requested(
    tmp_path: Path,
) -> None:
    row = {"node": "tests/test_select.py::test_value", "lib": "sdk-py", "marks": "-"}

    online_command = run._pytest_command(
        Path("/venv/bin/python"), row, tmp_path / "online.jsonl"
    )
    offline_command = run._pytest_command(
        Path("/venv/bin/python"), row, tmp_path / "offline.jsonl", offline=True
    )

    assert "parity.offline" not in online_command
    assert "parity.offline" in offline_command


def test_file_pytest_command_uses_one_exact_staged_file(tmp_path: Path) -> None:
    command = run._pytest_file_command(
        Path("/venv/bin/python"),
        "langgraph",
        "tests/test_channels.py",
        "unit",
        tmp_path / "events.jsonl",
    )

    assert "--juncture-exact-file" in command
    assert (
        command[command.index("--juncture-exact-file") + 1] == "tests/test_channels.py"
    )
    assert command[-1] == "tests/test_channels.py"
    assert "--juncture-exact-nodeid" not in command
    marker_option = [index for index, value in enumerate(command) if value == "-m"][-1]
    assert command[marker_option + 1] == "not integration"


def test_offline_cli_compose_shim_only_answers_version_probe(tmp_path: Path) -> None:
    environment = {"PATH": os.environ.get("PATH", "")}

    run._prepare_offline_cli_compose_shim(environment, tmp_path)

    shim = shutil.which("docker-compose", path=environment["PATH"])
    assert shim is not None
    result = subprocess.run(
        ["docker-compose", "--version", "--short"],
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "2.27.0"


def test_integration_file_pytest_command_applies_integration_marker(
    tmp_path: Path,
) -> None:
    command = run._pytest_file_command(
        Path("/venv/bin/python"),
        "langgraph-sdk",
        "tests/test_live.py",
        "integration",
        tmp_path / "events.jsonl",
    )

    marker_option = [index for index, value in enumerate(command) if value == "-m"][-1]
    assert command[marker_option + 1] == "integration"


def test_run_case_records_one_selected_terminal_event(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    nodeid = "tests/test_contract.py::test_contract"
    inventory = tmp_path / "pytest.tsv"
    _inventory(inventory, nodeid=nodeid)
    monkeypatch.setattr(run, "INVENTORY_FILE", inventory)
    monkeypatch.setattr(run, "CONTROL_ROOT", tmp_path)
    manifest = {
        "reference": {
            "revision": "a" * 40,
            "path": "reference",
            "tree": "e" * 40,
            "locks": {"libs/langgraph/uv.lock": "sha256:reference"},
        },
        "candidate": {
            "revision": "b" * 40,
            "path": "candidate",
            "tree": "f" * 40,
            "locks": {"libs/langgraph/uv.lock": "sha256:candidate"},
        },
        "native": {"revision": "c" * 40, "tree": "1" * 40},
        "control": {"revision": "d" * 40, "tree": "2" * 40},
    }
    (tmp_path / "parity").mkdir()
    (tmp_path / "parity/pins.json").write_text(json.dumps(manifest), encoding="utf-8")
    (tmp_path / "reference").mkdir()
    (tmp_path / "candidate").mkdir()
    environment = tmp_path / "environment"
    (environment / "bin").mkdir(parents=True)
    interpreter = environment / "bin/python"
    interpreter.write_text("mock interpreter", encoding="utf-8")
    stage_project = tmp_path / "libs" / "langgraph"
    (stage_project / "tests").mkdir(parents=True)
    (stage_project / "tests/test_contract.py").write_text(
        "def test_contract(): pass\n", encoding="utf-8"
    )
    monkeypatch.setattr(
        run.stage,
        "stage",
        lambda _lib, _side, dest: _make_stage(dest, stage_project),
    )
    monkeypatch.setattr(run, "_python_version", lambda _interpreter: "3.12.8")
    calls: list[tuple[list[str], dict[str, Any]]] = []

    def fake_run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append((command, kwargs))
        report_path = Path(command[command.index("--juncture-report") + 1])
        report_path.write_text(
            json.dumps({"phase": "collection", "nodeid": nodeid})
            + "\n"
            + json.dumps({"phase": "terminal", "nodeid": nodeid, "status": "passed"})
            + "\n",
            encoding="utf-8",
        )
        return subprocess.CompletedProcess(command, 0, "1 passed\n", "")

    monkeypatch.setattr(run.subprocess, "run", fake_run)
    receipt = run.run_case(
        "P0001",
        "candidate",
        "3.12",
        environment,
        artifacts=tmp_path / "artifacts",
        work_root=tmp_path / "work",
    )

    assert receipt["status"] == "pass"
    assert receipt["lane"] == "unit"
    assert receipt["collection_matches"] == 1
    assert receipt["terminal_records"] == 1
    assert receipt["python_full_version"] == "3.12.8"
    assert len(calls) == 1
    command, options = calls[0]
    assert isinstance(command, list)
    assert options["cwd"].name == "langgraph"
    assert options["env"]["PYTHONPATH"] == str(tmp_path)
    assert (tmp_path / "artifacts" / Path(receipt["receipt"]).name).is_file()
    assert "1 passed" in Path(receipt["log"]).read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("collected_count", "expected_status"), [(2, "pass"), (1, "fail")]
)
def test_run_file_requires_every_inventory_item_to_be_collected(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    collected_count: int,
    expected_status: str,
) -> None:
    nodeids = [
        "tests/test_file.py::test_first",
        "tests/test_file.py::test_second[value with spaces]",
    ]
    inventory = tmp_path / "pytest.tsv"
    inventory.parent.mkdir(parents=True, exist_ok=True)
    with inventory.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=("id", "track", "lib", "node", "versions", "marks", "params"),
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        for index, nodeid in enumerate(nodeids, start=1):
            writer.writerow(
                {
                    "id": f"P{index:04d}",
                    "track": "01",
                    "lib": "langgraph",
                    "node": nodeid,
                    "versions": "3.11,3.12",
                    "marks": "-",
                    "params": "-",
                }
            )
    monkeypatch.setattr(run, "INVENTORY_FILE", inventory)
    monkeypatch.setattr(run, "CONTROL_ROOT", tmp_path)
    manifest = {
        "reference": {
            "revision": "a" * 40,
            "path": "reference",
            "tree": "e" * 40,
            "locks": {"libs/langgraph/uv.lock": "sha256:reference"},
        },
        "candidate": {
            "revision": "b" * 40,
            "path": "candidate",
            "tree": "f" * 40,
            "locks": {"libs/langgraph/uv.lock": "sha256:candidate"},
        },
        "native": {"revision": "c" * 40, "tree": "1" * 40},
        "control": {"revision": "d" * 40, "tree": "2" * 40},
    }
    (tmp_path / "parity").mkdir()
    (tmp_path / "parity/pins.json").write_text(json.dumps(manifest), encoding="utf-8")
    (tmp_path / "reference").mkdir()
    (tmp_path / "candidate").mkdir()
    environment = tmp_path / "environment"
    (environment / "bin").mkdir(parents=True)
    (environment / "bin/python").write_text("mock interpreter", encoding="utf-8")
    project = tmp_path / "libs" / "langgraph"
    (project / "tests").mkdir(parents=True)
    (project / "tests/test_file.py").write_text(
        "def test_first(): pass\n", encoding="utf-8"
    )
    monkeypatch.setattr(
        run.stage,
        "stage",
        lambda _lib, _side, dest: _make_stage(dest, project),
    )
    monkeypatch.setattr(run, "_python_version", lambda _interpreter: "3.12.8")

    def fake_run(
        command: list[str], **_kwargs: Any
    ) -> subprocess.CompletedProcess[str]:
        report_path = Path(command[command.index("--juncture-report") + 1])
        events = []
        for nodeid in nodeids[:collected_count]:
            events.append(
                {"phase": "collection", "status": "collected", "nodeid": nodeid}
            )
            for phase in ("setup", "call", "teardown"):
                events.append({"phase": phase, "outcome": "passed", "nodeid": nodeid})
            events.append({"phase": "terminal", "status": "passed", "nodeid": nodeid})
        events.append({"phase": "session", "status": "passed", "exit_status": 0})
        report_path.write_text(
            "".join(json.dumps(event) + "\n" for event in events), encoding="utf-8"
        )
        return subprocess.CompletedProcess(command, 0, "pytest done\n", "")

    monkeypatch.setattr(run.subprocess, "run", fake_run)
    receipt = run.run_file(
        "langgraph",
        "tests/test_file.py",
        "candidate",
        "3.12",
        environment,
        artifacts=tmp_path / "artifacts",
        work_root=tmp_path / "work",
    )

    assert receipt["status"] == expected_status
    assert receipt["expected_ids"] == ["P0001", "P0002"]
    if expected_status == "pass":
        assert receipt["missing_nodes"] == []
        assert receipt["terminal_records"] == 2
    else:
        assert receipt["missing_nodes"] == [nodeids[1]]


def test_scrub_log_redacts_assignment_and_bearer_credentials() -> None:
    log = 'token="top-secret" Authorization: Bearer abc.def.ghi\n'

    cleaned = run._scrub_log(log)

    assert "top-secret" not in cleaned
    assert "abc.def.ghi" not in cleaned
    assert "<redacted>" in cleaned


def _make_stage(destination: Path, project: Path) -> Path:
    destination.mkdir(parents=True)
    return project
