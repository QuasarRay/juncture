from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from parity import env, stage


def _setup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    modules: dict[str, Any] | None = None,
    distributions: list[dict[str, Any]] | None = None,
) -> tuple[Path, Path, list[tuple[list[str], dict[str, Any]]]]:
    source = tmp_path / "candidate"
    source.mkdir()
    reference = tmp_path / "reference"
    reference.mkdir()
    for relative in set(stage.SUITE_DIRS.values()):
        (source / relative).mkdir(parents=True, exist_ok=True)
    project = tmp_path / "staged" / "libs" / "langgraph"
    (project / "tests").mkdir(parents=True)
    (project / "pyproject.toml").write_text(
        "[project]\nname='langgraph'\n", encoding="utf-8"
    )
    (project / "tests/test_sample.py").write_text(
        "def test_sample(): pass\n", encoding="utf-8"
    )
    lock = project / "uv.lock"
    lock.write_text("version = 1\n", encoding="utf-8")
    digest = "sha256:" + hashlib.sha256(lock.read_bytes()).hexdigest()
    manifest = tmp_path / "pins.json"
    manifest.write_text(
        json.dumps(
            {
                "schema": "juncture-source-pins-v1",
                "reference": {
                    "path": "reference",
                    "revision": "r" * 40,
                    "locks": {"libs/langgraph/uv.lock": digest},
                },
                "candidate": {
                    "path": "candidate",
                    "revision": "c" * 40,
                    "locks": {"libs/langgraph/uv.lock": digest},
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(env, "CONTROL_ROOT", tmp_path)
    monkeypatch.setattr(env, "PINS_FILE", manifest)
    monkeypatch.setattr(env.stage, "verify_staged_project", lambda *args: None)
    monkeypatch.setattr(env.shutil, "which", lambda _name: "/mock/uv")
    calls: list[tuple[list[str], dict[str, Any]]] = []
    probe = {
        "modules": modules or {},
        "distributions": distributions
        if distributions is not None
        else [
            {
                "name": "pytest",
                "version": "9.0.0",
                "location": "/candidate-env/site-packages",
                "editable": False,
            }
        ],
        "sys_path": [],
        "blocked_roots": [],
    }

    def fake_run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append((command, kwargs))
        if command[0] == str(Path(sys.executable).resolve()) and command[1:] == [
            "--version"
        ]:
            return subprocess.CompletedProcess(command, 0, "Python 3.11.18\n", "")
        if command[0] == "/mock/uv":
            destination = Path(kwargs["env"]["UV_PROJECT_ENVIRONMENT"])
            python_path = destination / "bin/python"
            python_path.parent.mkdir(parents=True)
            python_path.write_text("mock interpreter\n", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0, "synced\n", "")
        if len(command) >= 4 and command[1:3] == ["-I", "-c"]:
            return subprocess.CompletedProcess(command, 0, json.dumps(probe), "")
        raise AssertionError(f"unexpected process: {command}")

    monkeypatch.setattr(env.subprocess, "run", fake_run)
    return project, source, calls


def test_build_environment_uses_frozen_test_deps_and_records_locations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, source, calls = _setup(tmp_path, monkeypatch)
    monkeypatch.setenv("PYTHONPATH", str(source))
    destination = tmp_path / "candidate-env"

    record = env.build_environment(
        "langgraph", "candidate", project, Path(sys.executable), destination
    )

    assert record["schema"] == "juncture-test-environment-v1"
    assert record["pre_wheel_probe"]["product_modules"] == {}
    assert record["pre_wheel_probe"]["distributions"] == [
        {
            "name": "pytest",
            "version": "9.0.0",
            "location": "/candidate-env/site-packages",
            "editable": False,
        }
    ]
    sync_command, sync_kwargs = calls[1]
    assert "--frozen" in sync_command
    assert "--offline" in sync_command
    assert "--group" in sync_command
    assert sync_command[sync_command.index("--group") + 1] == "test"
    assert "--all-extras" in sync_command
    assert "--no-editable" in sync_command
    assert "--no-install-project" in sync_command
    assert "--no-install-package" in sync_command
    assert sync_kwargs["env"]["PYTHONNOUSERSITE"] == "1"
    assert "PYTHONPATH" not in sync_kwargs["env"]
    assert "VIRTUAL_ENV" not in sync_kwargs["env"]
    assert not (project.parent / "prebuilt").exists()


def test_build_environment_can_download_only_frozen_dependencies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, _, calls = _setup(tmp_path, monkeypatch)

    record = env.build_environment(
        "langgraph",
        "candidate",
        project,
        Path(sys.executable),
        tmp_path / "env",
        offline=False,
    )

    sync_command, _ = calls[1]
    assert "--frozen" in sync_command
    assert "--offline" not in sync_command
    assert record["offline"] is False


def test_build_environment_rejects_an_importable_product_module(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, _, _ = _setup(
        tmp_path, monkeypatch, modules={"langgraph": "/somewhere/langgraph/__init__.py"}
    )
    destination = tmp_path / "candidate-env"

    with pytest.raises(
        env.EnvError, match="product modules import before wheel installation"
    ):
        env.build_environment(
            "langgraph", "candidate", project, Path(sys.executable), destination
        )
    assert not destination.exists()


def test_build_environment_rejects_an_editable_distribution(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, _, _ = _setup(
        tmp_path,
        monkeypatch,
        distributions=[
            {
                "name": "pytest",
                "version": "9.0.0",
                "location": "/venv/site-packages",
                "editable": True,
            }
        ],
    )
    destination = tmp_path / "candidate-env"

    with pytest.raises(env.EnvError, match="editable package paths remain"):
        env.build_environment(
            "langgraph", "candidate", project, Path(sys.executable), destination
        )
    assert not destination.exists()


def test_build_environment_rejects_a_changed_staged_lockfile(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project, _, calls = _setup(tmp_path, monkeypatch)
    (project / "uv.lock").write_text("version = 2\n", encoding="utf-8")

    with pytest.raises(env.EnvError, match="staged lockfile digest does not match"):
        env.build_environment(
            "langgraph", "candidate", project, Path(sys.executable), tmp_path / "env"
        )
    assert calls == []
