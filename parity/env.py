"""Build a frozen, isolated test environment without a source checkout import."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from parity import pair, stage

CONTROL_ROOT = Path(__file__).resolve().parents[1]
PINS_FILE = Path(__file__).with_name("pins.json")
PRODUCT_DISTRIBUTIONS = (
    "langgraph",
    "langgraph-checkpoint",
    "langgraph-checkpoint-conformance",
    "langgraph-checkpoint-postgres",
    "langgraph-checkpoint-sqlite",
    "langgraph-cli",
    "langgraph-prebuilt",
    "langgraph-sdk",
)
PRODUCT_MODULES = ("langgraph", "langgraph_cli", "langgraph_sdk")
TEST_GROUPS = {library: "test" for library in stage.SUITE_DIRS}
TEST_GROUPS["langgraph-checkpoint"] = "dev"
TEST_GROUPS["langgraph-sdk"] = "dev"


class EnvError(RuntimeError):
    """The locked test environment cannot be built or safely isolated."""


def _read_manifest() -> dict[str, Any]:
    try:
        value = json.loads(PINS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise EnvError(f"could not read source pins: {PINS_FILE}") from error
    if not isinstance(value, dict) or value.get("schema") != "juncture-source-pins-v1":
        raise EnvError("unsupported source pin manifest")
    return value


def _source_root(manifest: dict[str, Any], side: str) -> tuple[Path, str]:
    record = manifest.get(side)
    if not isinstance(record, dict):
        raise EnvError(f"source pin manifest has no {side!r} role")
    relative = record.get("path")
    revision = record.get("revision")
    if not isinstance(relative, str) or not isinstance(revision, str):
        raise EnvError(f"source pin manifest has a malformed {side!r} role")
    relative_path = Path(relative)
    if relative_path.is_absolute():
        raise EnvError(f"unsafe {side!r} repository path in source pins")
    try:
        root = (CONTROL_ROOT / relative_path).resolve(strict=True)
    except OSError as error:
        raise EnvError(f"pinned {side!r} repository is missing") from error
    if not root.is_relative_to(CONTROL_ROOT.resolve().parent):
        raise EnvError(f"pinned {side!r} repository escapes the workspace")
    return root, revision


def _python_version(python: Path) -> str:
    result = subprocess.run(
        [str(python), "--version"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise EnvError(f"could not run the selected Python interpreter: {detail}")
    return (result.stdout or result.stderr).strip()


def _environment_python(environment: Path) -> Path:
    if os.name == "nt":
        return environment / "Scripts" / "python.exe"
    return environment / "bin" / "python"


def _prepare_dependency_sources(project: Path, source_root: Path) -> list[Path]:
    """Expose same-side sibling project metadata for the frozen lock only."""

    library_dir = next(
        (
            path
            for path in stage.SUITE_DIRS.values()
            if project.name == Path(path).name and project.parent.name == "libs"
        ),
        None,
    )
    if library_dir is None:
        raise EnvError("staged project must retain its libs/<package> relative path")
    libraries_root = project.parent
    created: list[Path] = []
    try:
        for relative in sorted(set(stage.SUITE_DIRS.values())):
            if relative == library_dir:
                continue
            target = source_root / relative
            link = libraries_root / Path(relative).name
            if not target.is_dir():
                raise EnvError(f"pinned dependency project is missing: {relative}")
            if link.exists() or link.is_symlink():
                if not link.is_symlink() or link.resolve() != target.resolve():
                    raise EnvError(
                        f"dependency project path is already occupied: {link}"
                    )
                continue
            link.symlink_to(target, target_is_directory=True)
            created.append(link)
    except (OSError, EnvError):
        for link in created:
            link.unlink(missing_ok=True)
        raise
    return created


def _probe_script(blocked_roots: tuple[str, ...]) -> str:
    return "\n".join(
        (
            "import importlib.metadata as metadata",
            "import importlib.util",
            "import json",
            "import sys",
            f"module_names = {PRODUCT_MODULES!r}",
            f"blocked_roots = {blocked_roots!r}",
            "modules = {}",
            "for name in module_names:",
            "    spec = importlib.util.find_spec(name)",
            "    if spec is not None:",
            "        modules[name] = spec.origin or list(spec.submodule_search_locations or ())",
            "distributions = []",
            "for dist in metadata.distributions():",
            "    name = dist.metadata.get('Name') or ''",
            "    direct_url = dist.read_text('direct_url.json')",
            "    editable = False",
            "    if direct_url:",
            "        editable = bool(json.loads(direct_url).get('dir_info', {}).get('editable'))",
            "    distributions.append({",
            "        'name': name,",
            "        'version': dist.version,",
            "        'location': str(dist.locate_file('')),",
            "        'editable': editable,",
            "    })",
            "print(json.dumps({",
            "    'modules': modules,",
            "    'distributions': sorted(distributions, key=lambda row: row['name'].lower()),",
            "    'sys_path': sys.path,",
            "    'blocked_roots': blocked_roots,",
            "}))",
        )
    )


def _run_probe(python: Path, blocked_roots: tuple[Path, ...]) -> dict[str, Any]:
    script = _probe_script(tuple(str(root) for root in blocked_roots))
    result = subprocess.run(
        [str(python), "-I", "-c", script],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise EnvError(f"fresh-environment import probe failed: {detail}")
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise EnvError("fresh-environment probe returned invalid JSON") from error
    if not isinstance(report, dict):
        raise EnvError("fresh-environment probe returned an invalid report")
    if report.get("modules"):
        found = ", ".join(sorted(report["modules"]))
        raise EnvError(f"product modules import before wheel installation: {found}")
    distribution_names = {
        str(row.get("name", "")).lower().replace("_", "-")
        for row in report.get("distributions", [])
    }
    products = {name.lower().replace("_", "-") for name in PRODUCT_DISTRIBUTIONS}
    installed = sorted(distribution_names & products)
    if installed:
        raise EnvError(
            "product distributions are installed before wheel installation: "
            + ", ".join(installed)
        )
    if any(row.get("editable") for row in report.get("distributions", [])):
        raise EnvError("editable package paths remain in the test environment")
    blocked = tuple(Path(root).resolve() for root in report.get("blocked_roots", []))
    for raw_path in report.get("sys_path", []):
        path = Path(raw_path)
        try:
            resolved = path.resolve(strict=False)
        except (OSError, RuntimeError):
            continue
        if any(resolved.is_relative_to(root) for root in blocked):
            raise EnvError(f"source checkout leaked into sys.path: {resolved}")
    return report


def build_environment(
    library: str,
    side: str,
    project: Path,
    python: Path,
    destination: Path,
    *,
    uv: str = "uv",
    offline: bool = True,
) -> dict[str, Any]:
    """Sync one staged test project from its frozen lock into a fresh venv."""

    if library not in stage.SUITE_DIRS:
        raise EnvError(f"unknown test library: {library}")
    if side not in {"reference", "candidate"}:
        raise EnvError(f"unknown test side: {side}")
    manifest = _read_manifest()
    source_root, revision = _source_root(manifest, side)
    source_roots = tuple(
        _source_root(manifest, role)[0] for role in ("reference", "candidate")
    )
    project_input = Path(project)
    if project_input.is_symlink():
        raise EnvError(f"staged test project is a symlink: {project_input}")
    project_root = project_input.resolve(strict=True)
    if any(project_root.is_relative_to(root) for root in source_roots):
        raise EnvError("staged test project must be outside both source checkouts")
    try:
        stage.verify_staged_project(library, side, project_root)
    except pair.PairError as error:
        raise EnvError(str(error)) from error
    if not (project_root / "pyproject.toml").is_file():
        raise EnvError(f"staged test project has no pyproject.toml: {project_root}")
    if not (project_root / "tests").is_dir():
        raise EnvError(f"staged test project has no tests directory: {project_root}")
    lock_path = project_root / "uv.lock"
    if not lock_path.is_file():
        raise EnvError(f"staged test project has no uv.lock: {project_root}")
    library_dir = stage.SUITE_DIRS[library]
    lock_key = f"{library_dir}/uv.lock"
    role_record = manifest[side]
    locks = role_record.get("locks")
    if not isinstance(locks, dict):
        raise EnvError(f"source pin has no lock digests for {side}")
    expected_lock = locks.get(lock_key)
    actual_lock = "sha256:" + hashlib.sha256(lock_path.read_bytes()).hexdigest()
    if expected_lock != actual_lock:
        raise EnvError(f"staged lockfile digest does not match {side} pin: {lock_key}")

    try:
        interpreter = Path(python).resolve(strict=True)
    except OSError as error:
        raise EnvError(f"selected Python interpreter is missing: {python}") from error
    if not interpreter.is_file():
        raise EnvError(f"selected Python interpreter is not a file: {interpreter}")
    version = _python_version(interpreter)

    destination_input = Path(destination)
    if destination_input.is_symlink() or destination_input.exists():
        raise EnvError(f"environment destination already exists: {destination_input}")
    destination = destination_input.resolve()
    blocked_roots = (*source_roots, project_root)
    if any(destination.is_relative_to(root) for root in blocked_roots):
        raise EnvError(
            "environment destination must be outside staged and source trees"
        )
    uv_path = (
        shutil.which(uv) if not Path(uv).is_absolute() else str(Path(uv).resolve())
    )
    if not uv_path:
        raise EnvError(f"uv executable was not found: {uv}")

    group = TEST_GROUPS[library]
    command = [
        uv_path,
        "sync",
        "--project",
        str(project_root),
        "--frozen",
    ]
    if offline:
        command.append("--offline")
    command.extend(
        [
            "--no-default-groups",
            "--group",
            group,
            "--all-extras",
            "--no-install-project",
            "--no-install-workspace",
            "--no-editable",
            "--python",
            str(interpreter),
        ]
    )
    for package in PRODUCT_DISTRIBUTIONS:
        command.extend(("--no-install-package", package))

    child_env = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
        child_env.pop(key, None)
    child_env["PYTHONNOUSERSITE"] = "1"
    child_env["UV_PROJECT_ENVIRONMENT"] = str(destination)
    child_env["UV_NO_PROGRESS"] = "1"
    dependency_links = _prepare_dependency_sources(project_root, source_root)
    try:
        result = subprocess.run(
            command,
            check=False,
            cwd=project_root,
            env=child_env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if result.returncode:
            detail = (result.stderr or result.stdout).strip().splitlines()
            message = "\n".join(detail[-20:])
            raise EnvError(f"uv sync failed for {side}/{library}:\n{message}")
        venv_python = _environment_python(destination)
        if not venv_python.is_file():
            raise EnvError(
                f"uv did not create the requested environment: {destination}"
            )
        report = _run_probe(venv_python, blocked_roots)
    except (OSError, subprocess.SubprocessError) as error:
        if destination.is_dir():
            shutil.rmtree(destination)
        raise EnvError(
            f"could not build {side}/{library} test environment: {error}"
        ) from error
    except EnvError:
        if destination.is_dir():
            shutil.rmtree(destination)
        raise
    finally:
        for link in dependency_links:
            link.unlink(missing_ok=True)

    return {
        "schema": "juncture-test-environment-v1",
        "library": library,
        "side": side,
        "source_revision": revision,
        "lockfile": lock_key,
        "lock_sha256": actual_lock,
        "python": str(interpreter),
        "python_version": version,
        "environment": str(destination),
        "offline": offline,
        "project": str(project_root),
        "dependency_source_links": [
            str(source_root / relative)
            for relative in sorted(set(stage.SUITE_DIRS.values()))
            if relative != library_dir
        ],
        "uv_command": command,
        "pre_wheel_probe": {
            "product_modules": report["modules"],
            "distributions": report["distributions"],
            "sys_path": report["sys_path"],
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", choices=sorted(stage.SUITE_DIRS), required=True)
    parser.add_argument("--side", choices=("reference", "candidate"), required=True)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--python", required=True, type=Path)
    parser.add_argument("--destination", required=True, type=Path)
    parser.add_argument("--uv", default="uv")
    parser.add_argument(
        "--allow-network",
        action="store_true",
        help="allow downloads for dependencies pinned in the frozen lockfile",
    )
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args(argv)
    try:
        report = build_environment(
            args.library,
            args.side,
            args.project,
            args.python,
            args.destination,
            uv=args.uv,
            offline=not args.allow_network,
        )
    except (EnvError, OSError) as error:
        print(f"environment error: {error}", file=sys.stderr)
        return 2
    output = json.dumps(report, indent=2, sort_keys=True)
    if args.receipt is not None:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(output + "\n", encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
