"""Run the pinned package-release wheel install checks without publishing."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

CONTROL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CONTROL / "parity"))

from parity import env, origin, pair, pins, stage, wheels


PRODUCTS = (
    "langgraph",
    "langgraph-checkpoint",
    "langgraph-checkpoint-conformance",
    "langgraph-checkpoint-postgres",
    "langgraph-checkpoint-sqlite",
    "langgraph-cli",
    "langgraph-prebuilt",
    "langgraph-sdk",
)
MODULES = {
    "langgraph": ("langgraph",),
    "checkpoint": ("langgraph.checkpoint",),
    "checkpoint-conformance": ("langgraph.checkpoint.conformance",),
    "checkpoint-postgres": ("langgraph.checkpoint.postgres",),
    "checkpoint-sqlite": ("langgraph.checkpoint.sqlite",),
    "cli": ("langgraph_cli",),
    "prebuilt": ("langgraph.prebuilt",),
    "sdk-py": ("langgraph_sdk",),
}


class ReleaseError(RuntimeError):
    """The clean package release check cannot be completed safely."""


def _python_version(python: Path) -> tuple[str, str]:
    result = subprocess.run(
        [str(python), "-c", "import sys; print(sys.version_info[0], sys.version_info[1])"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        raise ReleaseError(result.stderr.strip() or "selected Python did not start")
    major, minor = result.stdout.split()
    if major != "3" or minor not in {"11", "12", "13", "14"}:
        raise ReleaseError(f"unsupported Python interpreter: {major}.{minor}")
    return major, minor


def _site_packages(environment: Path, minor: str) -> Path:
    if os.name == "nt":
        return environment / "Lib" / "site-packages"
    return environment / "lib" / f"python3.{minor}" / "site-packages"


def _scripts(environment: Path) -> Path:
    return environment / ("Scripts" if os.name == "nt" else "bin")


def _wheel_set(wheel_dir: Path) -> list[Path]:
    by_name: dict[str, Path] = {}
    for path in wheel_dir.glob("*.whl"):
        name, _ = wheels.wheel_identity(path)
        normalized = name.lower().replace("_", "-")
        if normalized in by_name:
            raise ReleaseError(f"duplicate wheel for {name}: {path}")
        by_name[normalized] = path.resolve(strict=True)
    missing = [name for name in PRODUCTS if name not in by_name]
    extra = sorted(set(by_name) - set(PRODUCTS))
    if missing or extra:
        raise ReleaseError(f"candidate wheel set mismatch: missing={missing}, extra={extra}")
    return [by_name[name] for name in PRODUCTS]


def _sync(
    *,
    project: Path,
    environment: Path,
    python: Path,
    group: str | None,
    source_root: Path,
    uv: str,
) -> dict[str, Any]:
    command = [
        uv,
        "sync",
        "--project",
        str(project),
        "--frozen",
        "--offline",
        "--no-default-groups",
        "--no-install-project",
        "--no-install-workspace",
        "--no-editable",
        "--python",
        str(python),
    ]
    if group:
        command.extend(("--group", group, "--all-extras"))
    for product in PRODUCTS:
        command.extend(("--no-install-package", product))

    child_env = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
        child_env.pop(key, None)
    child_env["PYTHONNOUSERSITE"] = "1"
    child_env["UV_PROJECT_ENVIRONMENT"] = str(environment)
    child_env["UV_NO_PROGRESS"] = "1"
    links = env._prepare_dependency_sources(project, source_root)
    try:
        result = subprocess.run(
            command,
            cwd=project,
            env=child_env,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    finally:
        for link in links:
            link.unlink(missing_ok=True)
    if result.returncode:
        detail = (result.stderr or result.stdout).strip().splitlines()
        raise ReleaseError("frozen sync failed:\n" + "\n".join(detail[-24:]))
    executable = env._environment_python(environment)
    if not executable.is_file():
        raise ReleaseError(f"uv did not create an environment: {environment}")
    return {
        "command": command,
        "returncode": result.returncode,
        "stdout_sha256": __import__("hashlib").sha256(result.stdout.encode()).hexdigest(),
        "stderr_sha256": __import__("hashlib").sha256(result.stderr.encode()).hexdigest(),
        "python": str(executable),
        "group": group,
    }


def _install_wheels(
    python: Path,
    candidates: list[Path],
    uv: str,
) -> dict[str, Any]:
    wheelhouse = str(candidates[0].parent)

    def install(command: list[str], label: str) -> dict[str, Any]:
        result = subprocess.run(
            command,
            cwd=CONTROL,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if result.returncode:
            detail = (result.stderr or result.stdout).strip().splitlines()
            raise ReleaseError(
                f"{label} failed:\n" + "\n".join(detail[-24:])
            )
        return {
            "command": command,
            "returncode": result.returncode,
            "stdout_sha256": __import__("hashlib").sha256(
                result.stdout.encode()
            ).hexdigest(),
            "stderr_sha256": __import__("hashlib").sha256(
                result.stderr.encode()
            ).hexdigest(),
        }

    local_command = [
        uv,
        "pip",
        "install",
        "--python",
        str(python),
        "--offline",
        "--no-deps",
        "--reinstall",
        *[str(path) for path in candidates],
    ]
    local = install(local_command, "candidate wheel set install")
    dependency_command = [
        uv,
        "pip",
        "install",
        "--python",
        str(python),
        "--find-links",
        wheelhouse,
        *[str(path) for path in candidates],
    ]
    # Keep compatible versions selected by the package lock. Reinstalling the
    # full transitive set here can split psycopg from psycopg-binary even when
    # both already satisfy the candidate wheels' requirements.
    dependencies = install(dependency_command, "candidate wheel dependency install")
    return {"candidate_wheel_set": local, "target_with_dependencies": dependencies}


def _verify(
    library: str,
    python: Path,
    environment: Path,
    minor: str,
    wheel_paths: list[Path],
) -> dict[str, Any]:
    report = origin.probe_child(
        python,
        MODULES[library],
        PRODUCTS,
        [_site_packages(environment, minor), _scripts(environment)],
        injected_paths=(),
    )
    installed = {row["name"].lower().replace("_", "-") for row in report["distributions"]}
    if installed != set(PRODUCTS):
        raise ReleaseError("installed candidate wheel names do not match the wheel set")
    return {
        "modules": report["modules"],
        "distributions": report["distributions"],
        "wheel_sha256": {path.name: pair.sha256(path) for path in wheel_paths},
    }


def prepare(
    library: str,
    python: Path,
    wheel_dir: Path,
    environment: Path,
    stage_root: Path,
    *,
    artifacts: Path,
    uv: str = "uv",
) -> dict[str, Any]:
    if library not in MODULES:
        raise ReleaseError(f"unknown release library: {library}")
    python = python.resolve(strict=True)
    wheel_dir = wheel_dir.resolve(strict=True)
    environment = environment.resolve()
    stage_root = stage_root.resolve()
    artifacts = artifacts.resolve()
    _, minor = _python_version(python)
    source_root, source_revision = env._source_root(env._read_manifest(), "candidate")
    pair_record = pair.inspect_pair(source_root, source_revision)
    pins.verify_role(source_root, env.PINS_FILE, "candidate", revision=source_revision)

    for path in (environment, stage_root):
        if path.exists() or path.is_symlink():
            raise ReleaseError(f"release path already exists: {path}")
    wheel_paths = _wheel_set(wheel_dir.resolve(strict=True))
    suite_library = stage.suite_library(library)
    project = stage.stage(suite_library, "candidate", stage_root)
    group = env.TEST_GROUPS[suite_library]
    receipts: dict[str, Any] = {}

    receipts["base_sync"] = _sync(
        project=project,
        environment=environment,
        python=python,
        group=None,
        source_root=source_root,
        uv=uv,
    )
    environment_python = env._environment_python(environment)
    receipts["base_wheel_install"] = _install_wheels(environment_python, wheel_paths, uv)
    base_import_blocked = False
    try:
        receipts["base_origin"] = {
            "status": "pass",
            **_verify(library, environment_python, environment, minor, wheel_paths),
        }
    except origin.OriginError as error:
        if library != "checkpoint-postgres" or "no pq wrapper available" not in str(error):
            raise
        base_import_blocked = True
        receipts["base_origin"] = {
            "status": "blocked",
            "error": str(error),
            "reason": "the host has neither the psycopg binary extra nor system libpq",
        }

    receipts["test_dependency_sync"] = _sync(
        project=project,
        environment=environment,
        python=python,
        group=group,
        source_root=source_root,
        uv=uv,
    )
    receipts["test_wheel_reinstall"] = _install_wheels(environment_python, wheel_paths, uv)
    receipts["test_origin"] = {
        "status": "pass",
        **_verify(library, environment_python, environment, minor, wheel_paths),
    }

    record = {
        **pair_record,
        "schema": "juncture-release-lane-setup-v1",
        "candidate_source": source_revision,
        "library": library,
        "python": str(python),
        "environment": str(environment.resolve()),
        "staged_project": str(project.resolve()),
        "test_group": group,
        "wheel_set": [
            {"path": str(path), "sha256": pair.sha256(path)} for path in wheel_paths
        ],
        "phases": receipts,
        "status": "blocked" if base_import_blocked else "pass",
        "created_at": datetime.now(UTC).isoformat(),
    }
    artifacts.mkdir(parents=True, exist_ok=True)
    receipt = artifacts / f"release-{library}-candidate-cp{minor}-{uuid.uuid4().hex[:8]}.json"
    receipt.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    record["receipt"] = str(receipt)
    return record


def verify_after_tests(
    library: str,
    python: Path,
    wheel_dir: Path,
    environment: Path,
    *,
    artifacts: Path,
) -> dict[str, Any]:
    """Recheck wheel provenance after the selected package suite has run."""

    if library not in MODULES:
        raise ReleaseError(f"unknown release library: {library}")
    python = python.resolve(strict=True)
    environment = environment.resolve(strict=True)
    wheel_dir = wheel_dir.resolve(strict=True)
    artifacts = artifacts.resolve()
    _, minor = _python_version(python)
    wheel_paths = _wheel_set(wheel_dir)
    environment_python = env._environment_python(environment)
    if not environment_python.is_file():
        raise ReleaseError(f"release environment has no Python executable: {environment}")
    source_root, source_revision = env._source_root(env._read_manifest(), "candidate")
    pair_record = pair.inspect_pair(source_root, source_revision)
    pins.verify_role(source_root, env.PINS_FILE, "candidate", revision=source_revision)
    report = _verify(library, environment_python, environment, minor, wheel_paths)
    record = {
        **pair_record,
        "schema": "juncture-release-post-test-origin-v1",
        "candidate_source": source_revision,
        "library": library,
        "python": str(python),
        "environment": str(environment),
        "wheel_set": {path.name: pair.sha256(path) for path in wheel_paths},
        "origin": report,
        "status": "pass",
        "created_at": datetime.now(UTC).isoformat(),
    }
    artifacts.mkdir(parents=True, exist_ok=True)
    receipt = artifacts / f"release-post-test-origin-{library}-candidate-cp{minor}-{uuid.uuid4().hex[:8]}.json"
    receipt.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    record["receipt"] = str(receipt)
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", choices=sorted(MODULES), required=True)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--wheel-dir", type=Path, required=True)
    parser.add_argument("--environment", type=Path, required=True)
    parser.add_argument("--stage-root", type=Path)
    parser.add_argument("--artifacts", type=Path, required=True)
    parser.add_argument("--verify-after-tests", action="store_true")
    parser.add_argument("--uv", default="uv")
    args = parser.parse_args(argv)
    try:
        if args.verify_after_tests:
            report = verify_after_tests(
                args.library,
                args.python,
                args.wheel_dir,
                args.environment,
                artifacts=args.artifacts,
            )
        else:
            if args.stage_root is None:
                parser.error("--stage-root is required unless --verify-after-tests is set")
            report = prepare(
                args.library,
                args.python,
                args.wheel_dir,
                args.environment,
                args.stage_root,
                artifacts=args.artifacts,
                uv=args.uv,
            )
    except (OSError, pair.PairError, env.EnvError, origin.OriginError, ReleaseError) as error:
        print(f"release lane error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
