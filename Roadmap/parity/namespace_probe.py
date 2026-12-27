"""Build and install two local wheels into isolated roots to check namespace ownership."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path


def run(args, *, env=None, cwd=None):
    result = subprocess.run(args, capture_output=True, text=True, env=env, cwd=cwd)
    if result.returncode:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {args}\n{result.stdout}\n{result.stderr}"
        )
    return result.stdout.strip()


def project(path):
    data = tomllib.loads((path / "pyproject.toml").read_text(encoding="utf-8"))
    return data["project"]["name"], data["project"]["version"]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--temp-root", type=Path)
    args = parser.parse_args()
    candidate = args.candidate.resolve()
    if not candidate.is_dir():
        raise ValueError(f"Candidate directory does not exist: {candidate}")
    temp_root = args.temp_root.resolve() if args.temp_root else None
    if temp_root is not None and not temp_root.is_dir():
        raise ValueError(f"Temporary root does not exist: {temp_root}")
    revision = run(["git", "-C", str(candidate), "rev-parse", "HEAD"])
    status = run(
        [
            "git",
            "-C",
            str(candidate),
            "status",
            "--porcelain",
            "--untracked-files=all",
        ]
    )
    if status:
        raise ValueError("Candidate worktree must be clean before the wheel probe")

    core = candidate / "libs" / "langgraph"
    checkpoint = candidate / "libs" / "checkpoint"
    expected = {project(core), project(checkpoint)}
    with tempfile.TemporaryDirectory(
        prefix="juncture-namespace-", dir=temp_root
    ) as temporary:
        root = Path(temporary)
        wheels = root / "wheels"
        site_core = root / "site-core"
        site_checkpoint = root / "site-checkpoint"
        cache = root / "uv-cache"
        temporary_files = root / "uv-tmp"
        for directory in (wheels, site_core, site_checkpoint, cache, temporary_files):
            directory.mkdir()

        build_env = os.environ.copy()
        build_env["UV_CACHE_DIR"] = str(cache)
        build_env["TMPDIR"] = str(temporary_files)
        build_env["TMP"] = str(temporary_files)
        build_env["TEMP"] = str(temporary_files)
        run(
            [
                "uv",
                "build",
                "--wheel",
                "--no-cache",
                "--no-create-gitignore",
                "--out-dir",
                str(wheels),
                str(core),
            ],
            env=build_env,
        )
        run(
            [
                "uv",
                "build",
                "--wheel",
                "--no-cache",
                "--no-create-gitignore",
                "--out-dir",
                str(wheels),
                str(checkpoint),
            ],
            env=build_env,
        )
        artifacts = sorted(wheels.glob("*.whl"))
        if len(artifacts) != 2:
            raise ValueError(f"Expected two wheels, found {len(artifacts)}")

        wheel_for = {}
        for wheel in artifacts:
            stem = wheel.name.split("-", 1)[0].replace("_", "-")
            wheel_for[stem] = wheel
        expected_names = {name.lower().replace("_", "-") for name, _ in expected}
        if set(wheel_for) != expected_names:
            raise ValueError(f"Wheel names {sorted(wheel_for)} do not match {sorted(expected_names)}")

        core_name = next(name for name, _ in expected if name == "langgraph")
        checkpoint_name = next(name for name, _ in expected if name == "langgraph-checkpoint")
        core_wheel = wheel_for[core_name]
        checkpoint_wheel = wheel_for[checkpoint_name]
        run(
            ["uv", "pip", "install", "--no-deps", "--target", str(site_core), str(core_wheel)],
            env=build_env,
        )
        run(
            [
                "uv",
                "pip",
                "install",
                "--no-deps",
                "--target",
                str(site_checkpoint),
                str(checkpoint_wheel),
            ],
            env=build_env,
        )

        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join((str(site_core), str(site_checkpoint)))
        normal = r'''
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import sys
import langgraph

expected_roots = {
    str((Path(p) / "langgraph").resolve())
    for p in sys.path
    if (Path(p) / "langgraph").is_dir()
}
actual_roots = {str(Path(p).resolve()) for p in langgraph.__path__}
assert langgraph.__file__ is None, langgraph.__file__
assert langgraph.__spec__.origin is None, langgraph.__spec__.origin
assert actual_roots == expected_roots, (actual_roots, expected_roots)
assert len(actual_roots) == 2, actual_roots
assert (Path(next(p for p in actual_roots if "site-core" in p)) / "graph/state.py").is_file()
assert (Path(next(p for p in actual_roots if "site-checkpoint" in p)) / "checkpoint/base/__init__.py").is_file()
distributions = {
    distribution.metadata["Name"].lower().replace("_", "-"): distribution.version
    for distribution in importlib.metadata.distributions()
    if distribution.metadata.get("Name", "").lower().replace("_", "-")
    in {"langgraph", "langgraph-checkpoint"}
}
assert distributions == {"langgraph": "1.3.6", "langgraph-checkpoint": "4.4.2"}, distributions
print(json.dumps({"namespace": True, "roots": sorted(actual_roots), "distributions": distributions}))
'''
        normal_out = run([sys.executable, "-S", "-c", normal], env=env)

        namespace_initializer = site_core / "langgraph" / "__init__.py"
        namespace_initializer.write_text("# disposable negative control\n", encoding="utf-8")
        negative = r'''
import importlib.util
from pathlib import Path
import langgraph

assert langgraph.__file__ is not None
assert len(list(langgraph.__path__)) == 1, list(langgraph.__path__)
try:
    checkpoint = importlib.util.find_spec("langgraph.checkpoint")
except ModuleNotFoundError:
    checkpoint = None
assert checkpoint is None, checkpoint
print("root initializer masks the second wheel")
'''
        negative_out = run([sys.executable, "-S", "-c", negative], env=env)

        environment = root / "environment"
        sync_env = build_env.copy()
        sync_env.pop("PYTHONPATH", None)
        sync_env["UV_PROJECT_ENVIRONMENT"] = str(environment)
        run(
            [
                "uv",
                "sync",
                "--frozen",
                "--no-dev",
                "--python",
                sys.executable,
            ],
            env=sync_env,
            cwd=core,
        )
        clean_python = environment / (
            "Scripts/python.exe" if os.name == "nt" else "bin/python"
        )
        clean_install = r'''
import importlib.metadata
import inspect
import json
import os
from pathlib import Path
import langgraph
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import StateGraph

candidate = Path(os.environ["JUNCTURE_CANDIDATE_ROOT"]).resolve()
core = Path(inspect.getsourcefile(StateGraph)).resolve()
checkpoint = Path(inspect.getsourcefile(BaseCheckpointSaver)).resolve()
assert core.is_relative_to(candidate / "libs/langgraph")
assert checkpoint.is_relative_to(candidate / "libs/checkpoint")
assert langgraph.__file__ is None, langgraph.__file__
versions = {
    "langgraph": importlib.metadata.version("langgraph"),
    "langgraph-checkpoint": importlib.metadata.version("langgraph-checkpoint"),
}
assert versions == {"langgraph": "1.3.6", "langgraph-checkpoint": "4.4.2"}, versions
print(json.dumps({"api_imports": True, "versions": versions, "core_owner": str(core), "checkpoint_owner": str(checkpoint)}))
'''
        clean_env = build_env.copy()
        clean_env.pop("PYTHONPATH", None)
        clean_env["JUNCTURE_CANDIDATE_ROOT"] = str(candidate)
        source_out = run([str(clean_python), "-c", clean_install], env=clean_env)

        receipt = {
            "candidate": revision,
            "python": run([sys.executable, "--version"]),
            "wheels": {
                core_name: {"file": core_wheel.name, "sha256": sha256(core_wheel)},
                checkpoint_name: {
                    "file": checkpoint_wheel.name,
                    "sha256": sha256(checkpoint_wheel),
                },
            },
            "normal_install": json.loads(normal_out),
            "negative_control": negative_out,
            "clean_sync_import": json.loads(source_out),
        }
        print(json.dumps(receipt, sort_keys=True, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Namespace wheel probe failed: {error}", file=sys.stderr)
        raise SystemExit(1)
