"""Build and validate the pinned candidate's local release artifacts."""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import zipfile
from email.parser import BytesParser
from pathlib import Path
from typing import Any

CONTROL = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(CONTROL))
sys.path.insert(0, str(CONTROL / "parity"))

from parity import pair, wheels


PAIR = "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e"
PACKAGES = (
    ("langgraph", "libs/langgraph"),
    ("langgraph-checkpoint", "libs/checkpoint"),
    ("langgraph-checkpoint-conformance", "libs/checkpoint-conformance"),
    ("langgraph-checkpoint-postgres", "libs/checkpoint-postgres"),
    ("langgraph-checkpoint-sqlite", "libs/checkpoint-sqlite"),
    ("langgraph-cli", "libs/cli"),
    ("langgraph-prebuilt", "libs/prebuilt"),
    ("langgraph-sdk", "libs/sdk-py"),
)


class ReleaseBuildError(RuntimeError):
    """The selected candidate release artifact failed validation."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_wheel(path: Path, expected_name: str) -> dict[str, Any]:
    with zipfile.ZipFile(path, "r") as wheel:
        names = wheel.namelist()
        metadata_paths = [
            name for name in names if name.endswith(".dist-info/METADATA")
        ]
        record_paths = [name for name in names if name.endswith(".dist-info/RECORD")]
        if len(metadata_paths) != 1 or len(record_paths) != 1:
            raise ReleaseBuildError(f"unexpected wheel metadata layout: {path.name}")
        metadata = BytesParser().parsebytes(wheel.read(metadata_paths[0]))
        if metadata.get("Name") != expected_name:
            raise ReleaseBuildError(
                f"wheel name mismatch: expected {expected_name}, got {metadata.get('Name')}"
            )
        record_path = record_paths[0]
        rows = list(csv.reader(io.StringIO(wheel.read(record_path).decode("utf-8"))))
        records = {row[0]: (row[1], row[2]) for row in rows if len(row) == 3}
        if len(records) != len(rows) or set(records) != set(names):
            raise ReleaseBuildError(f"wheel RECORD does not cover every file: {path.name}")
        if records[record_path] != ("", ""):
            raise ReleaseBuildError(f"wheel RECORD hashes itself: {path.name}")
        checked = 0
        for name in names:
            if name == record_path:
                continue
            data = wheel.read(name)
            expected_hash = "sha256=" + base64.urlsafe_b64encode(
                hashlib.sha256(data).digest()
            ).rstrip(b"=").decode("ascii")
            if records[name] != (expected_hash, str(len(data))):
                raise ReleaseBuildError(f"wheel RECORD digest mismatch: {path.name}:{name}")
            checked += 1
    return {
        "path": str(path),
        "sha256": sha256(path),
        "name": metadata.get("Name"),
        "version": metadata.get("Version"),
        "record_files_checked": checked,
    }


def build(candidate: Path, python: Path, output: Path) -> dict[str, Any]:
    candidate = candidate.resolve(strict=True)
    python = python.resolve(strict=True)
    output = output.resolve()
    if output.exists():
        raise ReleaseBuildError(f"output directory already exists: {output}")
    pair_record = pair.inspect_pair(candidate, PAIR)
    output.mkdir(parents=True)
    wheel_dir = output / "wheels"
    sdist_dir = output / "sdists"
    wheel_dir.mkdir()
    sdist_dir.mkdir()
    records: list[dict[str, Any]] = []

    for package, project_relative in PACKAGES:
        project = candidate / project_relative
        if package == "langgraph":
            args = argparse.Namespace(
                candidate=str(candidate),
                revision=PAIR,
                library="langgraph",
                python=str(python),
                out_dir=str(wheel_dir),
                receipt=None,
            )
            core = wheels.build_wheel(args)
            wheel_path = Path(core["wheel_path"])
            wheel_record = validate_wheel(wheel_path, package)
            wheel_record["native_artifact_sha256"] = core["native_artifact_sha256"]
        else:
            command = [
                "uv",
                "build",
                "--wheel",
                "--offline",
                "--python",
                str(python),
                "--out-dir",
                str(wheel_dir),
                str(project),
            ]
            result = subprocess.run(
                command,
                cwd=CONTROL,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            if result.returncode:
                raise ReleaseBuildError(
                    f"wheel build failed for {package}:\n{result.stdout}\n{result.stderr}"
                )
            matches = [
                path
                for path in wheel_dir.glob("*.whl")
                if path.name.lower().startswith(package.replace("-", "_").lower() + "-")
            ]
            if len(matches) != 1:
                raise ReleaseBuildError(
                    f"expected one {package} wheel, found {len(matches)}"
                )
            wheel_record = validate_wheel(matches[0], package)

        command = [
            "uv",
            "build",
            "--sdist",
            "--offline",
            "--python",
            str(python),
            "--out-dir",
            str(sdist_dir),
            str(project),
        ]
        result = subprocess.run(
            command,
            cwd=CONTROL,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if result.returncode:
            raise ReleaseBuildError(
                f"sdist build failed for {package}:\n{result.stdout}\n{result.stderr}"
            )
        sdists = list(sdist_dir.glob("*.tar.gz"))
        matching_sdists = [
            path
            for path in sdists
            if path.name.lower().startswith(package.replace("-", "_").lower() + "-")
        ]
        if len(matching_sdists) != 1:
            raise ReleaseBuildError(
                f"expected one {package} source distribution, found {len(matching_sdists)}"
            )
        with tarfile.open(matching_sdists[0], "r:gz") as archive:
            if not any(member.isfile() and member.name.endswith("/pyproject.toml") for member in archive):
                raise ReleaseBuildError(f"source distribution has no pyproject.toml: {package}")
        records.append(
            {
                "package": package,
                "project": project_relative,
                "wheel": wheel_record,
                "sdist": {
                    "path": str(matching_sdists[0]),
                    "sha256": sha256(matching_sdists[0]),
                },
            }
        )

    if len(list(wheel_dir.glob("*.whl"))) != len(PACKAGES):
        raise ReleaseBuildError("wheel output contains missing or extra distributions")
    if len(list(sdist_dir.glob("*.tar.gz"))) != len(PACKAGES):
        raise ReleaseBuildError("source distribution output contains missing or extra packages")
    return {
        **pair_record,
        "schema": "juncture-local-release-artifacts-v1",
        "python": str(python),
        "wheel_count": len(PACKAGES),
        "sdist_count": len(PACKAGES),
        "packages": records,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = build(args.candidate, args.python, args.output)
    except (OSError, pair.PairError, ReleaseBuildError) as error:
        print(f"release artifact error: {error}", file=sys.stderr)
        return 2
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    args.receipt.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
