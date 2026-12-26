"""Reproduce the upstream-only *inventory*. No tests or implementation generated."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent.parent / "langgraph"
PIN = "2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26"
LIBS = (
    "langgraph",
    "checkpoint",
    "checkpoint-conformance",
    "checkpoint-sqlite",
    "checkpoint-postgres",
    "prebuilt",
    "sdk-py",
    "cli",
)
VERSIONS = ("3.11", "3.12", "3.13", "3.14")


def check_source():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=SOURCE, text=True).strip()

    if git("rev-parse", "HEAD") != PIN or git(
        "status", "--porcelain", "--untracked-files=all"
    ):
        sys.exit(
            f"Expected a clean sibling langgraph at {PIN}. Review drift before refresh."
        )


def in_venv(result):
    # This process runs from the scratch library, just like running pytest there.
    lib = Path.cwd().name
    if lib in ("checkpoint-sqlite", "checkpoint-postgres"):
        # Keep each saver's own lock first. Expose optional graph dependencies last.
        version = f"python{sys.version_info.major}.{sys.version_info.minor}"
        sys.path.append(
            str(Path.cwd().parent / "langgraph/.venv/lib" / version / "site-packages")
        )
    import pytest

    class Collector:
        def pytest_collection_finish(self, session):
            rows = []
            for item in session.items:
                marks = [
                    m.name
                    for m in item.iter_markers()
                    if m.name in ("skip", "skipif", "xfail", "integration")
                ]
                params = list(item.callspec.params) if hasattr(item, "callspec") else []
                rows.append([item.nodeid, item.originalname, marks, params])
            result.write_text(json.dumps(rows, ensure_ascii=False) + "\n")

    args = [
        "--collect-only",
        "-qq",
        "-o",
        "addopts=--strict-config --strict-markers",
        "tests",
        "-rs",
    ]
    if lib in ("prebuilt", "langgraph"):
        args.append("--snapshot-warn-unused")
    sys.exit(pytest.main(args, plugins=[Collector()]))


def collect(dest, version):
    dest = dest.resolve() / version
    dest.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as work:
        archive = Path(work) / "libs.tar"
        subprocess.run(
            ["git", "archive", "-o", archive, PIN, "libs"], cwd=SOURCE, check=True
        )
        subprocess.run(["tar", "-xf", archive], cwd=work, check=True)
        for lib in LIBS:
            cwd = Path(work) / "libs" / lib
            groups = (
                ["--group", "dev"]
                if lib == "sdk-py"
                else ["--no-dev", "--group", "test"]
            )
            env = {
                k: v
                for k, v in os.environ.items()
                if not k.startswith(
                    ("PYTEST_", "LANGCHAIN_", "LANGSMITH_", "LANGGRAPH_")
                )
                and k not in ("VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT", "PYTHONPATH")
            }
            subprocess.run(
                ["uv", "sync", "--frozen", "--python", version, *groups],
                cwd=cwd,
                env=env,
                check=True,
            )
            search = [cwd]
            if lib in ("checkpoint-postgres", "checkpoint-sqlite"):
                search.extend(
                    cwd.parent / k for k in ("langgraph", "prebuilt", "sdk-py")
                )
            env.update(
                LANGGRAPH_TEST_FAST="0",
                NO_DOCKER="false",
                LANGSMITH_TRACING="false",
                PYTHONPATH=os.pathsep.join(map(str, search)),
            )
            log = dest / (lib + ".log")
            with log.open("w") as stream:
                subprocess.run(
                    [
                        cwd / ".venv/bin/python",
                        Path(__file__).resolve(),
                        "--worker",
                        dest / (lib + ".json"),
                    ],
                    cwd=cwd,
                    env=env,
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                    check=True,
                )
            if "SKIPPED [" in log.read_text():
                sys.exit(f"Incomplete collection, see {log}")
            print(version, lib, len(json.loads((dest / (lib + ".json")).read_text())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    parser.add_argument(
        "out", nargs="?", type=Path, help="fresh folder for JSON and logs"
    )
    parser.add_argument("--python", choices=VERSIONS, action="append")
    options = parser.parse_args()
    if options.worker:
        in_venv(options.worker)
    if not options.out:
        parser.error("specify an output directory")
    check_source()
    for py in options.python or VERSIONS:
        collect(options.out, py)
