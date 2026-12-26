"""Build a platform-specific wheel from immutable paired Git inputs."""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from argparse import Namespace
from email.parser import BytesParser
from pathlib import Path
from typing import Any

import pair


def python_build_facts(python: Path) -> dict[str, str]:
    code = (
        "import json, sys, sysconfig; "
        "print(json.dumps({'implementation': sys.implementation.name, "
        "'version': ''.join(map(str, sys.version_info[:2])), "
        "'platform': sysconfig.get_platform(), "
        "'suffix': sysconfig.get_config_var('EXT_SUFFIX') or ''}))"
    )
    result = subprocess.run(
        [str(python), "-c", code],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        raise pair.PairError(f"could not inspect Python build tags: {result.stderr}")
    facts = json.loads(result.stdout)
    if facts["implementation"] != "cpython" or not facts["suffix"]:
        raise pair.PairError("native wheels currently require CPython")
    return facts


def digest_record(data: bytes) -> tuple[str, str]:
    encoded = base64.urlsafe_b64encode(hashlib.sha256(data).digest())
    return "sha256=" + encoded.rstrip(b"=").decode("ascii"), str(len(data))


def wheel_identity(path: Path) -> tuple[str, str]:
    with zipfile.ZipFile(path, "r") as wheel:
        names = [
            name for name in wheel.namelist() if name.endswith(".dist-info/METADATA")
        ]
        if len(names) != 1:
            raise pair.PairError("built wheel has an unexpected metadata layout")
        metadata = BytesParser().parsebytes(wheel.read(names[0]))
    distribution = re.sub(r"[-_.]+", "_", metadata["Name"])
    return distribution, metadata["Version"]


def platform_tag(facts: dict[str, str]) -> str:
    platform = re.sub(r"[-.]", "_", facts["platform"])
    interpreter = "cp" + facts["version"]
    return f"{interpreter}-{interpreter}-{platform}"


def retag_wheel(source: Path, destination: Path, extension: Path, tag: str) -> None:
    with zipfile.ZipFile(source, "r") as wheel:
        files = {item.filename: wheel.read(item.filename) for item in wheel.infolist()}

    metadata_names = [name for name in files if name.endswith(".dist-info/METADATA")]
    wheel_names = [name for name in files if name.endswith(".dist-info/WHEEL")]
    record_names = [name for name in files if name.endswith(".dist-info/RECORD")]
    if len(metadata_names) != 1 or len(wheel_names) != 1 or len(record_names) != 1:
        raise pair.PairError("built wheel has an unexpected dist-info layout")
    extension_name = "langgraph/channels/" + extension.name
    files[extension_name] = extension.read_bytes()

    wheel_text = files[wheel_names[0]].decode("utf-8")
    wheel_lines = [
        line
        for line in wheel_text.splitlines()
        if not line.startswith("Root-Is-Purelib:") and not line.startswith("Tag:")
    ]
    wheel_lines.extend(("Root-Is-Purelib: false", f"Tag: {tag}"))
    files[wheel_names[0]] = ("\n".join(wheel_lines) + "\n").encode("utf-8")

    record_name = record_names[0]
    rows = []
    for name in sorted(files):
        if name == record_name:
            continue
        digest, size = digest_record(files[name])
        rows.append((name, digest, size))
    rows.append((record_name, "", ""))
    record = io.StringIO(newline="")
    csv.writer(record, lineterminator="\n").writerows(rows)
    files[record_name] = record.getvalue().encode("utf-8")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as wheel:
        for name, data in sorted(files.items()):
            wheel.writestr(name, data)


def validate_wheel(path: Path, extension_name: str, expected_tag: str) -> None:
    with zipfile.ZipFile(path, "r") as wheel:
        names = wheel.namelist()
        metadata_names = [
            name for name in names if name.endswith(".dist-info/METADATA")
        ]
        wheel_names = [name for name in names if name.endswith(".dist-info/WHEEL")]
        record_names = [name for name in names if name.endswith(".dist-info/RECORD")]
        if len(metadata_names) != 1 or len(wheel_names) != 1 or len(record_names) != 1:
            raise pair.PairError("retagged wheel has an unexpected dist-info layout")
        if extension_name not in names:
            raise pair.PairError("retagged wheel omitted the native extension")

        metadata = BytesParser().parsebytes(wheel.read(metadata_names[0]))
        if metadata["Name"] != "langgraph" or metadata["Version"] != "1.3.6":
            raise pair.PairError("retagged wheel changed public package metadata")
        wheel_metadata = wheel.read(wheel_names[0]).decode("utf-8").splitlines()
        if "Root-Is-Purelib: false" not in wheel_metadata:
            raise pair.PairError("wheel is incorrectly marked as pure Python")
        if f"Tag: {expected_tag}" not in wheel_metadata:
            raise pair.PairError("wheel tag does not match the selected interpreter")

        record_name = record_names[0]
        rows = list(csv.reader(io.StringIO(wheel.read(record_name).decode("utf-8"))))
        if any(len(row) != 3 for row in rows):
            raise pair.PairError("wheel RECORD contains a malformed row")
        row_map = {row[0]: (row[1], row[2]) for row in rows}
        if len(row_map) != len(rows) or set(row_map) != set(names):
            raise pair.PairError(
                "wheel RECORD does not cover every wheel file exactly once"
            )
        if row_map[record_name] != ("", ""):
            raise pair.PairError("wheel RECORD must not hash itself")
        for name in names:
            if name == record_name:
                continue
            data = wheel.read(name)
            if row_map[name] != digest_record(data):
                raise pair.PairError(f"wheel RECORD digest mismatch for {name}")


def build_wheel(args: Any) -> dict[str, Any]:
    candidate_root = Path(args.candidate).resolve()
    candidate = pair.resolve_commit(candidate_root, args.revision)
    native_pair = pair.inspect_pair(candidate_root, candidate)
    if args.library != "langgraph":
        raise pair.PairError(
            "only the LangGraph core wheel has a native package projection yet"
        )
    library_dir = pair.LIBRARY_DIRS[args.library]
    python = Path(args.python).resolve()
    facts = python_build_facts(python)
    tag = platform_tag(facts)

    with tempfile.TemporaryDirectory(prefix="juncture-wheel-") as temporary:
        stage = Path(temporary)
        project = stage / library_dir
        pair.archive_library(candidate_root, candidate, library_dir, stage)
        if not (project / "pyproject.toml").is_file():
            raise pair.PairError(f"candidate project is missing: {library_dir}")

        native_output = stage / "native-extension"
        native_args = Namespace(
            candidate=str(candidate_root),
            revision=candidate,
            library=args.library,
            python=str(python),
            output=str(native_output),
            receipt=None,
        )
        native = pair.build(native_args)

        extension = (
            project / "langgraph" / "channels" / ("_langgraph_native" + facts["suffix"])
        )
        extension.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(native_output, extension)

        wheelhouse = stage / "wheelhouse"
        command = [
            "uv",
            "build",
            "--wheel",
            "--offline",
            "--python",
            str(python),
            "--out-dir",
            str(wheelhouse),
            str(project),
        ]
        result = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if result.returncode:
            raise pair.PairError(
                f"Python wheel build failed:\n{result.stdout}\n{result.stderr}"
            )
        built = list(wheelhouse.glob("*.whl"))
        if len(built) != 1:
            raise pair.PairError(f"expected one wheel, found {len(built)}")

        output_dir = Path(args.out_dir).resolve()
        output_dir.mkdir(parents=True, exist_ok=True)
        distribution, version = wheel_identity(built[0])
        filename = f"{distribution}-{version}-{tag}.whl"
        output = output_dir / filename
        retag_wheel(built[0], output, extension, tag)
        validate_wheel(output, "langgraph/channels/" + extension.name, tag)

        record: dict[str, Any] = {
            **native_pair,
            "library": args.library,
            "python": str(python),
            "python_tag": tag,
            "native_artifact_sha256": native["artifact_sha256"],
            "wheel_path": str(output),
            "wheel_sha256": pair.sha256(output),
        }
        if args.receipt:
            pair.write_json(Path(args.receipt).resolve(), record)
        return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument(
        "--library", choices=sorted(pair.LIBRARY_DIRS), default="langgraph"
    )
    parser.add_argument("--python", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--receipt")
    args = parser.parse_args(argv)
    try:
        record = build_wheel(args)
    except pair.PairError as error:
        print(f"wheel build error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
