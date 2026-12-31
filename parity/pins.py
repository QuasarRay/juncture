"""Verify pinned source trees and lockfile digests before test collection."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from collections.abc import Mapping
from pathlib import Path, PurePosixPath


class PinError(RuntimeError):
    """A pinned checkout or one of its test inputs changed."""


_FULL_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_LOCK_NAMES = {
    "Cargo.lock",
    "uv.lock",
    "yarn.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "poetry.lock",
    "bun.lock",
    "bun.lockb",
}
_BUILD_AND_TEST_CONFIG = {
    "Cargo.toml",
    "conftest.py",
    "package.json",
    "pyproject.toml",
    "pytest.ini",
    "pytest.toml",
    "tox.ini",
}


def _git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=False,
        capture_output=True,
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise PinError(f"git {' '.join(args)} failed: {detail}")
    return result.stdout


def _repo_root(root: Path) -> Path:
    supplied = Path(root)
    if supplied.is_symlink():
        raise PinError(f"repository root is a symlink: {supplied}")
    try:
        resolved = supplied.resolve(strict=True)
    except OSError as error:
        raise PinError(f"repository root does not exist: {supplied}") from error
    if not resolved.is_dir():
        raise PinError(f"repository root is not a directory: {resolved}")
    reported = Path(os.fsdecode(_git(resolved, "rev-parse", "--show-toplevel")).strip())
    if reported.resolve() != resolved:
        raise PinError(f"expected the Git root, got {resolved}")
    return resolved


def _is_pinned_input(relative: str) -> bool:
    path = PurePosixPath(relative)
    parts = path.parts
    if not parts or path.is_absolute() or ".." in parts:
        return False
    # Staged copies under the control checkout are isolated validation inputs,
    # not changes to any pinned repository role.
    if parts[0] == ".superpowers":
        return False
    # The control checkout's parity/tests are the independent verifier suite,
    # not tests copied from either product repository for collection.
    if parts[:2] == ("parity", "tests"):
        return False
    if parts[0] in {"libs", "crates", "src"}:
        return True
    if parts[0] in {"examples", "benchmarks", "tests", "test", "__tests__"}:
        return True
    if path.name in _LOCK_NAMES or path.name.endswith(".lock"):
        return True
    if path.name in _BUILD_AND_TEST_CONFIG:
        return True
    return bool(path.name.startswith("test_") or path.name.endswith("_test.py"))


def _changed_paths(root: Path, commit: str) -> set[str]:
    paths: set[str] = set()
    for raw in _git(root, "diff", "--name-only", "-z", commit, "--").split(b"\0"):
        if raw:
            paths.add(os.fsdecode(raw))
    for raw in _git(root, "ls-files", "--others", "--exclude-standard", "-z").split(
        b"\0"
    ):
        if raw:
            paths.add(os.fsdecode(raw))
    return paths


def _ensure_symlink_stays_inside(root: Path, relative: str) -> None:
    path = root.joinpath(*PurePosixPath(relative).parts)
    if not path.is_symlink():
        return
    try:
        target = path.resolve(strict=False)
    except (OSError, RuntimeError) as error:
        raise PinError(f"invalid symlink in pinned tree: {relative}") from error
    if not target.is_relative_to(root):
        raise PinError(f"escaping symlink in pinned tree: {relative} -> {target}")


def _tracked_symlinks(root: Path, commit: str) -> set[str]:
    symlinks: set[str] = set()
    output = _git(root, "ls-tree", "-r", "-z", "--full-tree", commit)
    for record in output.split(b"\0"):
        if not record:
            continue
        try:
            metadata, raw_path = record.split(b"\t", 1)
            mode = metadata.split(b" ", 1)[0]
        except ValueError as error:
            raise PinError("Git returned a malformed tree entry") from error
        if mode == b"120000":
            symlinks.add(os.fsdecode(raw_path))
    return symlinks


def _tracked_lockfiles(root: Path, commit: str) -> set[str]:
    lockfiles: set[str] = set()
    output = _git(root, "ls-tree", "-r", "-z", "--full-tree", commit)
    for record in output.split(b"\0"):
        if not record:
            continue
        try:
            metadata, raw_path = record.split(b"\t", 1)
            _, kind, _ = metadata.split(b" ", 2)
        except ValueError as error:
            raise PinError("Git returned a malformed tree entry") from error
        if kind != b"blob":
            continue
        relative = os.fsdecode(raw_path)
        name = PurePosixPath(relative).name
        if name in _LOCK_NAMES or name.endswith(".lock"):
            lockfiles.add(relative)
    return lockfiles


def verify_tree(root: Path, sha: str) -> None:
    """Require the checkout to match a pinned commit and protect test inputs.

    The worktree may contain unrelated control-checkout notes or evidence. Any
    changed or untracked package source, test, test configuration, or lockfile
    fails before staging. Every tracked symlink is checked after resolution so
    it cannot make a collection import or read files outside the checkout.
    """

    if not _FULL_COMMIT.fullmatch(sha):
        raise PinError("expected a full 40-character commit SHA")
    repo = _repo_root(root)
    commit = os.fsdecode(
        _git(repo, "rev-parse", "--verify", f"{sha}^{{commit}}")
    ).strip()
    if commit != sha:
        raise PinError(f"pin does not resolve to the requested commit: {sha}")
    expected_tree = os.fsdecode(_git(repo, "rev-parse", f"{commit}^{{tree}}")).strip()
    head_tree = os.fsdecode(_git(repo, "rev-parse", "HEAD^{tree}")).strip()
    if head_tree != expected_tree:
        raise PinError(f"checkout tree {head_tree} does not match pin {expected_tree}")

    changed = sorted(
        path for path in _changed_paths(repo, commit) if _is_pinned_input(path)
    )
    for relative in changed:
        _ensure_symlink_stays_inside(repo, relative)
    if changed:
        raise PinError(
            "pinned test or package inputs changed: " + ", ".join(changed[:8])
        )

    for relative in sorted(_tracked_symlinks(repo, commit)):
        _ensure_symlink_stays_inside(repo, relative)


def verify_lock_digests(root: Path, lock_digests: Mapping[str, str]) -> None:
    """Check every declared lockfile digest against the current checkout."""

    repo = _repo_root(root)
    for relative, expected in sorted(lock_digests.items()):
        path = PurePosixPath(relative)
        if path.is_absolute() or ".." in path.parts or not path.parts:
            raise PinError(f"unsafe lockfile path: {relative}")
        target = repo.joinpath(*path.parts)
        try:
            resolved = target.resolve(strict=True)
        except OSError as error:
            raise PinError(f"pinned lockfile is missing: {relative}") from error
        if not resolved.is_relative_to(repo) or not resolved.is_file():
            raise PinError(
                f"pinned lockfile escapes the checkout or is not a file: {relative}"
            )
        actual = "sha256:" + hashlib.sha256(resolved.read_bytes()).hexdigest()
        if actual != expected:
            raise PinError(f"lockfile digest changed: {relative}")


def verify_role(
    root: Path,
    pins_file: Path,
    role: str,
    *,
    revision: str | None = None,
) -> None:
    """Verify one repository role from the checked-in pin manifest."""

    try:
        record = json.loads(Path(pins_file).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise PinError(f"could not read source pin manifest: {pins_file}") from error
    if (
        not isinstance(record, dict)
        or record.get("schema") != "juncture-source-pins-v1"
    ):
        raise PinError("unsupported source pin manifest")
    pinned = record.get(role)
    if not isinstance(pinned, dict):
        raise PinError(f"missing repository role in source pin manifest: {role}")
    pinned_revision = pinned.get("revision")
    locks = pinned.get("locks")
    if not isinstance(pinned_revision, str) or not isinstance(locks, dict):
        raise PinError(f"malformed repository pin for role: {role}")
    if revision is not None and revision != pinned_revision:
        raise PinError(f"selected revision does not match pinned {role} revision")
    verify_tree(root, pinned_revision)
    expected_locks = _tracked_lockfiles(_repo_root(root), pinned_revision)
    declared_locks = set(locks)
    missing_locks = sorted(expected_locks - declared_locks)
    extra_locks = sorted(declared_locks - expected_locks)
    if missing_locks or extra_locks:
        details = []
        if missing_locks:
            details.append("missing=" + ", ".join(missing_locks[:8]))
        if extra_locks:
            details.append("untracked=" + ", ".join(extra_locks[:8]))
        raise PinError(
            "lock manifest does not match pinned tree: " + "; ".join(details)
        )
    verify_lock_digests(root, locks)
