"""Verify a candidate/native pair and build a native input from that pair."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any

SCHEMA = "juncture-native-build-v1"
NATIVE_TRAILER = re.compile(r"^Native-Source:\s*([0-9a-f]{40})\s*$", re.MULTILINE)
LIBRARY_DIRS = {
    "langgraph": "libs/langgraph",
    "langgraph-checkpoint": "libs/checkpoint",
    "langgraph-checkpoint-postgres": "libs/checkpoint-postgres",
    "langgraph-checkpoint-sqlite": "libs/checkpoint-sqlite",
    "langgraph-cli": "libs/cli",
    "langgraph-prebuilt": "libs/prebuilt",
    "langgraph-sdk": "libs/sdk-py",
}


class PairError(RuntimeError):
    """The selected candidate/native input cannot be safely used."""


def run_git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise PairError(f"git {' '.join(args)} failed: {detail}")
    return result.stdout.strip()


def resolve_commit(root: Path, revision: str) -> str:
    commit = run_git(root, "rev-parse", "--verify", f"{revision}^{{commit}}")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise PairError(f"Git returned a non-full commit ID for {revision!r}")
    return commit


def inspect_pair(root: Path, revision: str) -> dict[str, str]:
    candidate = resolve_commit(root, revision)
    parent_line = run_git(root, "rev-list", "--parents", "-n", "1", candidate)
    fields = parent_line.split()
    if len(fields) != 3 or fields[0] != candidate:
        raise PairError("candidate commit must have exactly two parents")
    first_parent, native = fields[1:]
    message = run_git(root, "show", "-s", "--format=%B", candidate)
    trailers = NATIVE_TRAILER.findall(message)
    if len(trailers) != 1:
        raise PairError("candidate commit must contain one full Native-Source trailer")
    if trailers[0] != native:
        raise PairError("Native-Source trailer does not match the second parent")
    run_git(root, "cat-file", "-e", f"{native}^{{commit}}")

    candidate_tree = run_git(root, "rev-parse", f"{candidate}^{{tree}}")
    first_parent_tree = run_git(root, "rev-parse", f"{first_parent}^{{tree}}")
    if candidate_tree != first_parent_tree:
        raise PairError("pairing commit changed the candidate tree")
    native_tree = run_git(root, "rev-parse", f"{native}^{{tree}}")
    return {
        "schema": SCHEMA,
        "candidate_commit": candidate,
        "candidate_tree": candidate_tree,
        "native_commit": native,
        "native_tree": native_tree,
    }


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def archive_library(
    root: Path,
    native: str,
    library_dir: str,
    destination: Path,
    *,
    include_workspace: bool = False,
) -> None:
    paths = [library_dir]
    if include_workspace:
        # Cargo resolves every member declared by the root workspace, even when
        # building only one package. Stage the complete native workspace so a
        # paired build cannot depend on files from the developer checkout.
        paths = ["Cargo.toml", "Cargo.lock", "libs"]
    result = subprocess.run(
        ["git", "-C", str(root), "archive", "--format=tar", native, *paths],
        check=False,
        capture_output=True,
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise PairError(f"could not stage native sources: {detail}")
    expected_prefix = PurePosixPath(library_dir)
    archive_prefix = PurePosixPath("libs") if include_workspace else expected_prefix
    workspace_files = {
        PurePosixPath("Cargo.toml"),
        PurePosixPath("Cargo.lock"),
    }
    with tarfile.open(fileobj=io.BytesIO(result.stdout), mode="r:") as archive:
        members = archive.getmembers()
        if not members:
            raise PairError(f"native input has no files at {library_dir}")
        for member in members:
            name = PurePosixPath(member.name)
            is_expected_directory = (
                member.isdir() and archive_prefix.parts[: len(name.parts)] == name.parts
            )
            is_expected_path = (
                name.parts[: len(archive_prefix.parts)] == archive_prefix.parts
            )
            is_workspace_file = (
                include_workspace and member.isfile() and name in workspace_files
            )
            if (
                name.is_absolute()
                or ".." in name.parts
                or not (is_expected_directory or is_expected_path or is_workspace_file)
            ):
                raise PairError(f"unsafe archive path: {member.name}")
            if not (member.isdir() or member.isfile()):
                raise PairError(f"unsupported archive entry: {member.name}")
        for member in members:
            target = destination.joinpath(*PurePosixPath(member.name).parts)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            source = archive.extractfile(member)
            if source is None:
                raise PairError(f"archive entry has no file data: {member.name}")
            with source, target.open("wb") as output:
                shutil.copyfileobj(source, output)
            target.chmod(member.mode & 0o777)
    if not any(
        PurePosixPath(path).parts[: len(expected_prefix.parts)] == expected_prefix.parts
        for path in (member.name for member in members)
    ):
        raise PairError(f"native input has no files at {library_dir}")


def rust_tool_version(tool: str) -> str:
    result = subprocess.run(
        [tool, "--version"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        raise PairError(f"{tool} is required and must run successfully")
    return result.stdout.strip()


def build(args: argparse.Namespace) -> dict[str, Any]:
    root = Path(args.candidate).resolve()
    pair = inspect_pair(root, args.revision)
    library_dir = LIBRARY_DIRS[args.library]
    python = Path(args.python).resolve()
    if not python.is_file():
        raise PairError(f"Python interpreter does not exist: {python}")

    with tempfile.TemporaryDirectory(prefix="juncture-pair-") as temporary:
        stage = Path(temporary)
        archive_library(
            root,
            pair["native_commit"],
            library_dir,
            stage,
            include_workspace=True,
        )
        manifest = stage / library_dir / "Cargo.toml"
        lockfile = stage / "Cargo.lock"
        if not manifest.is_file() or not lockfile.is_file():
            raise PairError(f"paired native crate is incomplete: {library_dir}")

        cargo_target = stage / "target"
        environment = os.environ.copy()
        environment["PYO3_PYTHON"] = str(python)
        environment["PYO3_BUILD_EXTENSION_MODULE"] = "1"
        environment["CARGO_TARGET_DIR"] = str(cargo_target)
        environment["CARGO_NET_OFFLINE"] = "true"
        command = [
            "cargo",
            "build",
            "--locked",
            "--offline",
            "--manifest-path",
            str(manifest),
        ]
        result = subprocess.run(
            command,
            cwd=stage,
            env=environment,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
        )
        if result.returncode:
            raise PairError(f"paired native build failed:\n{result.stdout}")

        debug = cargo_target / "debug"
        names = (
            "liblanggraph.so",
            "liblanggraph.dylib",
            "langgraph.dll",
            "liblanggraph.dll",
        )
        built = next((debug / name for name in names if (debug / name).is_file()), None)
        if built is None:
            raise PairError(f"Cargo built no loadable library in {debug}")
        output = Path(args.output).resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(built, output)
        record: dict[str, Any] = {
            **pair,
            "library": args.library,
            "python": str(python),
            "rustc": rust_tool_version("rustc"),
            "cargo": rust_tool_version("cargo"),
            "artifact_path": str(output),
            "artifact_sha256": sha256(output),
        }
        if args.receipt:
            write_json(Path(args.receipt).resolve(), record)
        return record


def verify_receipt(root: Path, receipt_path: Path) -> dict[str, Any]:
    try:
        record = json.loads(receipt_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise PairError(f"cannot read receipt {receipt_path}: {error}") from error
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        raise PairError("receipt has an unsupported schema")
    pair = inspect_pair(root, str(record.get("candidate_commit", "")))
    for key, value in pair.items():
        if record.get(key) != value:
            raise PairError(f"receipt {key} does not match the paired Git objects")
    artifact = Path(str(record.get("artifact_path", "")))
    if not artifact.is_file():
        raise PairError(f"receipt artifact does not exist: {artifact}")
    if sha256(artifact) != record.get("artifact_sha256"):
        raise PairError("receipt artifact digest does not match the file")
    return record


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    subcommands = result.add_subparsers(dest="command", required=True)

    inspect = subcommands.add_parser("inspect", help="verify the candidate/native link")
    inspect.add_argument("candidate")
    inspect.add_argument("--revision", default="HEAD")

    compile_native = subcommands.add_parser(
        "build", help="build a paired crate offline"
    )
    compile_native.add_argument("candidate")
    compile_native.add_argument("--revision", default="HEAD")
    compile_native.add_argument(
        "--library", choices=sorted(LIBRARY_DIRS), default="langgraph"
    )
    compile_native.add_argument("--python", required=True)
    compile_native.add_argument("--output", required=True)
    compile_native.add_argument("--receipt")

    verify = subcommands.add_parser("verify", help="verify a build receipt and binary")
    verify.add_argument("candidate")
    verify.add_argument("receipt")
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "inspect":
            record: dict[str, Any] = inspect_pair(
                Path(args.candidate).resolve(), args.revision
            )
        elif args.command == "build":
            record = build(args)
        else:
            record = verify_receipt(
                Path(args.candidate).resolve(), Path(args.receipt).resolve()
            )
    except PairError as error:
        print(f"pair error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
