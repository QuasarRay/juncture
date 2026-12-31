from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from parity import pins


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def _repo(root: Path, files: dict[str, str]) -> tuple[Path, str]:
    root.mkdir(parents=True)
    for relative, content in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "config", "user.name", "Pin test")
    _git(root, "config", "user.email", "pin-test@example.invalid")
    _git(root, "add", "--all")
    _git(root, "commit", "-qm", "pinned tree")
    return root, _git(root, "rev-parse", "HEAD")


def test_verify_tree_accepts_an_unchanged_pinned_checkout(tmp_path: Path) -> None:
    root, revision = _repo(
        tmp_path / "repo",
        {
            "libs/example/pyproject.toml": '[project]\nname = "example"\n',
            "libs/example/tests/test_contract.py": "def test_contract(): pass\n",
        },
    )

    pins.verify_tree(root, revision)


def test_verify_tree_rejects_a_modified_test(tmp_path: Path) -> None:
    root, revision = _repo(
        tmp_path / "repo",
        {"libs/example/tests/test_contract.py": "def test_contract(): pass\n"},
    )
    (root / "libs/example/tests/test_contract.py").write_text(
        "def test_contract(): assert False\n", encoding="utf-8"
    )

    with pytest.raises(pins.PinError, match="test or package inputs changed"):
        pins.verify_tree(root, revision)


def test_verify_tree_rejects_an_untracked_test(tmp_path: Path) -> None:
    root, revision = _repo(
        tmp_path / "repo",
        {"libs/example/tests/test_contract.py": "def test_contract(): pass\n"},
    )
    (root / "libs/example/tests/test_unpinned.py").write_text(
        "def test_unpinned(): pass\n", encoding="utf-8"
    )

    with pytest.raises(pins.PinError, match="test or package inputs changed"):
        pins.verify_tree(root, revision)


def test_verify_tree_allows_unrelated_control_evidence(tmp_path: Path) -> None:
    root, revision = _repo(
        tmp_path / "repo",
        {"libs/example/tests/test_contract.py": "def test_contract(): pass\n"},
    )
    evidence = root / "Roadmap/evidence/result.json"
    evidence.parent.mkdir(parents=True)
    evidence.write_text("{}\n", encoding="utf-8")

    pins.verify_tree(root, revision)


def test_verify_tree_allows_control_staging_copies(tmp_path: Path) -> None:
    root, revision = _repo(
        tmp_path / "repo",
        {"libs/example/tests/test_contract.py": "def test_contract(): pass\n"},
    )
    staged = root / ".superpowers/sdd/stage/libs/example"
    staged.mkdir(parents=True)
    (staged / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    (staged / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    (staged / "tests").mkdir()
    (staged / "tests/conftest.py").write_text("\n", encoding="utf-8")

    pins.verify_tree(root, revision)


def test_verify_tree_rejects_an_escaping_tracked_symlink(tmp_path: Path) -> None:
    outside = tmp_path / "outside.txt"
    outside.write_text("outside\n", encoding="utf-8")
    root = tmp_path / "repo"
    root.mkdir()
    link = root / "libs/example/tests/outside.txt"
    link.parent.mkdir(parents=True)
    link.symlink_to(outside)
    _git(root, "init", "-q")
    _git(root, "config", "user.name", "Pin test")
    _git(root, "config", "user.email", "pin-test@example.invalid")
    _git(root, "add", "--all")
    _git(root, "commit", "-qm", "pinned escaping link")
    revision = _git(root, "rev-parse", "HEAD")

    with pytest.raises(pins.PinError, match="escaping symlink"):
        pins.verify_tree(root, revision)


def test_verify_lock_digests_accepts_exact_content_and_rejects_changes(
    tmp_path: Path,
) -> None:
    root, _ = _repo(tmp_path / "repo", {"libs/example/uv.lock": "version = 1\n"})
    path = root / "libs/example/uv.lock"
    expected = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()

    pins.verify_lock_digests(root, {"libs/example/uv.lock": expected})
    with pytest.raises(pins.PinError, match="lockfile digest changed"):
        pins.verify_lock_digests(root, {"libs/example/uv.lock": "sha256:" + "0" * 64})


def test_verify_role_checks_revision_tree_and_locks(tmp_path: Path) -> None:
    root, revision = _repo(
        tmp_path / "repo",
        {
            "libs/example/tests/test_contract.py": "def test_contract(): pass\n",
            "libs/example/uv.lock": "version = 1\n",
        },
    )
    lock = root / "libs/example/uv.lock"
    manifest = tmp_path / "pins.json"
    manifest.write_text(
        json.dumps(
            {
                "schema": "juncture-source-pins-v1",
                "candidate": {
                    "revision": revision,
                    "locks": {
                        "libs/example/uv.lock": "sha256:"
                        + hashlib.sha256(lock.read_bytes()).hexdigest()
                    },
                },
            }
        ),
        encoding="utf-8",
    )

    pins.verify_role(root, manifest, "candidate", revision=revision)
    with pytest.raises(pins.PinError, match="does not match pinned"):
        pins.verify_role(root, manifest, "candidate", revision="0" * 40)


def test_verify_role_rejects_an_omitted_tracked_lockfile(tmp_path: Path) -> None:
    root, revision = _repo(
        tmp_path / "repo",
        {
            "Cargo.lock": "version = 1\n",
            "libs/example/uv.lock": "version = 1\n",
        },
    )
    lock = root / "libs/example/uv.lock"
    manifest = tmp_path / "pins.json"
    manifest.write_text(
        json.dumps(
            {
                "schema": "juncture-source-pins-v1",
                "candidate": {
                    "revision": revision,
                    "locks": {
                        "libs/example/uv.lock": "sha256:"
                        + hashlib.sha256(lock.read_bytes()).hexdigest()
                    },
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(pins.PinError, match="lock manifest does not match pinned tree"):
        pins.verify_role(root, manifest, "candidate", revision=revision)
