from __future__ import annotations

import io
import tarfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from parity import pair


def _archive(files: dict[str, bytes]) -> bytes:
    rendered = io.BytesIO()
    with tarfile.open(fileobj=rendered, mode="w") as archive:
        for name, content in files.items():
            member = tarfile.TarInfo(name)
            member.mode = 0o644
            member.size = len(content)
            archive.addfile(member, io.BytesIO(content))
    return rendered.getvalue()


def _git_archive(monkeypatch: pytest.MonkeyPatch, files: dict[str, bytes]) -> list[str]:
    command: list[str] = []

    def run(argv: list[str], **_: object) -> SimpleNamespace:
        command.extend(argv)
        return SimpleNamespace(returncode=0, stdout=_archive(files), stderr=b"")

    monkeypatch.setattr(pair.subprocess, "run", run)
    return command


def test_native_archive_includes_the_complete_workspace(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    command = _git_archive(
        monkeypatch,
        {
            "Cargo.toml": b"[workspace]\n",
            "Cargo.lock": b"version = 4\n",
            "libs/langgraph/Cargo.toml": b'[package]\nname = "langgraph"\n',
            "libs/langgraph/langgraph/channels/last_value.rs": b"fn update() {}\n",
            "libs/checkpoint/Cargo.toml": b'[package]\nname = "langgraph-checkpoint"\n',
            "libs/checkpoint/langgraph/checkpoint/base/__init__.rs": b"fn register() {}\n",
        },
    )

    pair.archive_library(
        Path("/source"),
        "native-commit",
        "libs/langgraph",
        tmp_path,
        include_workspace=True,
    )

    assert command[-3:] == ["Cargo.toml", "Cargo.lock", "libs"]
    assert (tmp_path / "Cargo.toml").read_bytes() == b"[workspace]\n"
    assert (tmp_path / "Cargo.lock").read_bytes() == b"version = 4\n"
    assert (tmp_path / "libs/langgraph/Cargo.toml").is_file()
    assert (tmp_path / "libs/langgraph/langgraph/channels/last_value.rs").is_file()
    assert (tmp_path / "libs/checkpoint/Cargo.toml").is_file()
    assert (
        tmp_path / "libs/checkpoint/langgraph/checkpoint/base/__init__.rs"
    ).is_file()


def test_candidate_library_archive_does_not_require_workspace_files(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    command = _git_archive(
        monkeypatch,
        {"libs/langgraph/pyproject.toml": b'[project]\nname = "langgraph"\n'},
    )

    pair.archive_library(
        Path("/source"), "candidate-commit", "libs/langgraph", tmp_path
    )

    assert command[-1] == "libs/langgraph"
    assert not (tmp_path / "Cargo.toml").exists()
    assert not (tmp_path / "Cargo.lock").exists()
    assert (tmp_path / "libs/langgraph/pyproject.toml").is_file()


def test_native_archive_rejects_paths_outside_workspace(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _git_archive(
        monkeypatch,
        {
            "Cargo.toml": b"[workspace]\n",
            "Cargo.lock": b"version = 4\n",
            "libs/langgraph/Cargo.toml": b"[package]\n",
            "vendor/escape.rs": b"bad",
        },
    )

    with pytest.raises(pair.PairError, match="unsafe archive path"):
        pair.archive_library(
            Path("/source"),
            "native-commit",
            "libs/langgraph",
            tmp_path,
            include_workspace=True,
        )
