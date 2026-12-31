"""Stage each pinned side's unchanged upstream tests outside package source."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path
from typing import Any

if __package__:
    from . import pair, pins
else:
    import pair
    import pins

CONTROL_ROOT = Path(__file__).resolve().parents[1]
PINS_FILE = Path(__file__).with_name("pins.json")
SUITE_DIRS = {
    **pair.LIBRARY_DIRS,
    "langgraph-checkpoint-conformance": "libs/checkpoint-conformance",
}
INVENTORY_TO_SUITE = {
    "langgraph": "langgraph",
    "checkpoint": "langgraph-checkpoint",
    "checkpoint-postgres": "langgraph-checkpoint-postgres",
    "checkpoint-sqlite": "langgraph-checkpoint-sqlite",
    "cli": "langgraph-cli",
    "prebuilt": "langgraph-prebuilt",
    "sdk-py": "langgraph-sdk",
    "checkpoint-conformance": "langgraph-checkpoint-conformance",
}
SUITE_TO_INVENTORY = {
    suite: inventory for inventory, suite in INVENTORY_TO_SUITE.items()
}
INVENTORY_LIBRARIES = tuple(sorted(INVENTORY_TO_SUITE))


def suite_library(library: str) -> str:
    """Resolve an inventory or distribution label to a stage library key."""

    if library in SUITE_DIRS:
        return library
    try:
        return INVENTORY_TO_SUITE[library]
    except KeyError as error:
        raise pair.PairError(f"unknown test library: {library}") from error


def inventory_library(library: str) -> str:
    """Resolve an inventory or distribution label to its inventory label."""

    suite = suite_library(library)
    return SUITE_TO_INVENTORY[suite]


PACKAGE_SOURCES = {
    "langgraph": ("langgraph",),
    "langgraph-checkpoint": ("langgraph",),
    "langgraph-checkpoint-postgres": ("langgraph",),
    "langgraph-checkpoint-sqlite": ("langgraph",),
    "langgraph-checkpoint-conformance": ("langgraph",),
    "langgraph-cli": ("langgraph_cli",),
    "langgraph-prebuilt": ("langgraph",),
    "langgraph-sdk": ("langgraph_sdk",),
}


def _read_manifest() -> dict[str, Any]:
    try:
        value = json.loads(PINS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise pair.PairError(f"could not read source pins: {PINS_FILE}") from error
    if not isinstance(value, dict) or value.get("schema") != "juncture-source-pins-v1":
        raise pair.PairError("unsupported source pin manifest")
    return value


def _role_input(manifest: dict[str, Any], side: str) -> tuple[Path, str]:
    record = manifest.get(side)
    if not isinstance(record, dict):
        raise pair.PairError(f"source pin manifest has no {side!r} role")
    relative = record.get("path")
    revision = record.get("revision")
    if not isinstance(relative, str) or not isinstance(revision, str):
        raise pair.PairError(f"source pin manifest has a malformed {side!r} role")
    root = Path(relative)
    if root.is_absolute():
        raise pair.PairError(f"unsafe {side!r} repository path in source pins")
    try:
        resolved = (CONTROL_ROOT / root).resolve(strict=True)
    except OSError as error:
        raise pair.PairError(
            f"pinned {side!r} repository does not exist: {root}"
        ) from error
    workspace = CONTROL_ROOT.resolve().parent
    if not resolved.is_relative_to(workspace):
        raise pair.PairError(
            f"pinned {side!r} repository escapes the workspace: {root}"
        )
    return resolved, revision


def _tree_inputs(
    root: Path,
    revision: str,
    library_dir: str,
    package_sources: tuple[str, ...],
) -> dict[bytes, tuple[bytes, bytes, bytes]]:
    result = subprocess.run(
        ["git", "-C", str(root), "ls-tree", "-r", "-z", revision, "--", library_dir],
        check=False,
        capture_output=True,
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise pair.PairError(f"could not inspect {library_dir} at {revision}: {detail}")
    prefix = os.fsencode(library_dir.rstrip("/")) + b"/"
    excluded = tuple(os.fsencode(name.rstrip("/")) for name in package_sources)
    entries: dict[bytes, tuple[bytes, bytes, bytes]] = {}
    for record in result.stdout.split(b"\0"):
        if not record:
            continue
        try:
            metadata, path = record.split(b"\t", 1)
            mode, kind, object_id = metadata.split(b" ", 2)
        except ValueError as error:
            raise pair.PairError(
                "Git returned a malformed library tree entry"
            ) from error
        if not path.startswith(prefix):
            raise pair.PairError(f"Git returned a path outside {library_dir}: {path!r}")
        relative = path[len(prefix) :]
        if any(
            relative == source or relative.startswith(source + b"/")
            for source in excluded
        ):
            continue
        entries[relative] = (mode, kind, object_id)
    return entries


def _assert_test_inputs_match(
    reference: tuple[Path, str], candidate: tuple[Path, str], library: str
) -> None:
    library_dir = SUITE_DIRS[library]
    package_sources = PACKAGE_SOURCES[library]
    reference_inputs = _tree_inputs(
        reference[0], reference[1], library_dir, package_sources
    )
    candidate_inputs = _tree_inputs(
        candidate[0], candidate[1], library_dir, package_sources
    )
    reference_paths = set(reference_inputs)
    candidate_paths = set(candidate_inputs)
    reference_only = sorted(reference_paths - candidate_paths)
    candidate_only = sorted(candidate_paths - reference_paths)
    changed = sorted(
        path
        for path in reference_paths & candidate_paths
        if reference_inputs[path] != candidate_inputs[path]
    )
    if reference_only or candidate_only or changed:
        detail = (
            f"reference-only={len(reference_only)}, candidate-only={len(candidate_only)}, "
            f"changed={len(changed)}"
        )
        examples = [*reference_only[:2], *candidate_only[:2], *changed[:2]]
        if examples:
            detail += "; paths=" + ", ".join(os.fsdecode(path) for path in examples)
        raise pair.PairError(
            f"{library} test inputs differ from the pinned reference ({detail})"
        )


def stage(lib: str, side: str, dest: Path) -> Path:
    """Stage one side's tests and support files, with package source removed."""

    if lib not in SUITE_DIRS:
        raise pair.PairError(f"unknown test library: {lib}")
    if side not in {"reference", "candidate"}:
        raise pair.PairError(f"unknown stage side: {side}")
    manifest = _read_manifest()
    reference_root, reference_revision = _role_input(manifest, "reference")
    candidate_root, candidate_revision = _role_input(manifest, "candidate")
    pins.verify_role(
        reference_root, PINS_FILE, "reference", revision=reference_revision
    )
    pins.verify_role(
        candidate_root, PINS_FILE, "candidate", revision=candidate_revision
    )
    reference = (reference_root, reference_revision)
    candidate = (candidate_root, candidate_revision)
    _assert_test_inputs_match(reference, candidate, lib)

    root, revision = reference if side == "reference" else candidate
    destination = Path(dest).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    library_dir = SUITE_DIRS[lib]
    pair.archive_library(root, revision, library_dir, destination)
    project = destination / library_dir

    for package_source in PACKAGE_SOURCES[lib]:
        source = project / package_source
        if not source.is_dir():
            raise pair.PairError(f"{side} package source is missing: {source}")
        shutil.rmtree(source)

    if not (project / "pyproject.toml").is_file() or not (project / "tests").is_dir():
        raise pair.PairError(f"staged {side} project is missing its pyproject or tests")
    return project


def verify_staged_project(lib: str, side: str, project: Path) -> None:
    """Require staged files to match the selected pinned side byte for byte."""

    if lib not in SUITE_DIRS:
        raise pair.PairError(f"unknown test library: {lib}")
    if side not in {"reference", "candidate"}:
        raise pair.PairError(f"unknown stage side: {side}")
    manifest = _read_manifest()
    reference_root, reference_revision = _role_input(manifest, "reference")
    candidate_root, candidate_revision = _role_input(manifest, "candidate")
    pins.verify_role(
        reference_root, PINS_FILE, "reference", revision=reference_revision
    )
    pins.verify_role(
        candidate_root, PINS_FILE, "candidate", revision=candidate_revision
    )
    reference = (reference_root, reference_revision)
    candidate = (candidate_root, candidate_revision)
    _assert_test_inputs_match(reference, candidate, lib)
    root, revision = reference if side == "reference" else candidate
    library_dir = SUITE_DIRS[lib]
    expected = _tree_inputs(root, revision, library_dir, PACKAGE_SOURCES[lib])
    object_format = pair.run_git(root, "rev-parse", "--show-object-format")
    actual: dict[bytes, tuple[bytes, bytes, bytes]] = {}
    project_root = Path(project).resolve(strict=True)
    for path in project_root.rglob("*"):
        if path.is_dir() and not path.is_symlink():
            continue
        relative = os.fsencode(path.relative_to(project_root).as_posix())
        if path.is_symlink():
            mode = b"120000"
            data = os.fsencode(os.readlink(path))
        elif path.is_file():
            permissions = stat.S_IMODE(path.stat().st_mode)
            mode = b"100755" if permissions & 0o111 else b"100644"
            data = path.read_bytes()
        else:
            raise pair.PairError(f"unsupported staged file type: {path}")
        digest = hashlib.new(object_format)
        digest.update(f"blob {len(data)}\0".encode("ascii"))
        digest.update(data)
        actual[relative] = (mode, b"blob", digest.hexdigest().encode("ascii"))

    expected_paths = set(expected)
    actual_paths = set(actual)
    missing = sorted(expected_paths - actual_paths)
    extra = sorted(actual_paths - expected_paths)
    changed = sorted(
        path for path in expected_paths & actual_paths if expected[path] != actual[path]
    )
    if missing or extra or changed:
        sample = [*missing[:2], *extra[:2], *changed[:2]]
        detail = f"missing={len(missing)}, extra={len(extra)}, changed={len(changed)}"
        if sample:
            detail += "; paths=" + ", ".join(os.fsdecode(path) for path in sample)
        raise pair.PairError(
            f"staged {side}/{lib} project differs from pinned tree ({detail})"
        )


def stage_tests(args: Any) -> dict[str, str]:
    """Return a JSON-ready receipt for a staged side."""

    project = stage(args.library, args.side, Path(args.destination))
    return {
        "library": args.library,
        "project_root": str(project),
        "side": args.side,
        "test_root": str(project / "tests"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("reference", "candidate"), required=True)
    parser.add_argument("--library", choices=sorted(SUITE_DIRS), required=True)
    parser.add_argument("--destination", required=True)
    args = parser.parse_args(argv)
    try:
        record = stage_tests(args)
    except (OSError, pair.PairError, pins.PinError) as error:
        print(f"stage error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
