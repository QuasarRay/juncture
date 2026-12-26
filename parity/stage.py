"""Stage committed upstream tests separately from an installed candidate wheel."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import pair

SUITE_DIRS = {
    **pair.LIBRARY_DIRS,
    "langgraph-checkpoint-conformance": "libs/checkpoint-conformance",
}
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


def stage_tests(args: Any) -> dict[str, str]:
    candidate_root = Path(args.candidate).resolve()
    revision = pair.resolve_commit(candidate_root, args.revision)
    library_dir = SUITE_DIRS[args.library]
    destination = Path(args.destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    pair.archive_library(candidate_root, revision, library_dir, destination)
    project = destination / library_dir

    for package_source in PACKAGE_SOURCES[args.library]:
        source = project / package_source
        if not source.is_dir():
            raise pair.PairError(f"candidate package source is missing: {source}")
        shutil.rmtree(source)

    if not (project / "pyproject.toml").is_file() or not (project / "tests").is_dir():
        raise pair.PairError("staged project is missing its pyproject or tests")
    return {
        "candidate_commit": revision,
        "library": args.library,
        "project_root": str(project),
        "test_root": str(project / "tests"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--library", choices=sorted(SUITE_DIRS), default="langgraph")
    parser.add_argument("--destination", required=True)
    args = parser.parse_args(argv)
    try:
        record = stage_tests(args)
    except (OSError, pair.PairError) as error:
        print(f"stage error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
