"""Stage committed upstream tests separately from an installed candidate wheel."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import pair


def stage_tests(args: Any) -> dict[str, str]:
    candidate_root = Path(args.candidate).resolve()
    revision = pair.resolve_commit(candidate_root, args.revision)
    library_dir = pair.LIBRARY_DIRS[args.library]
    destination = Path(args.destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    pair.archive_library(candidate_root, revision, library_dir, destination)
    project = destination / library_dir

    package_sources = project / "langgraph"
    if not package_sources.is_dir():
        raise pair.PairError(f"candidate package source is missing: {package_sources}")
    shutil.rmtree(package_sources)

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
    parser.add_argument(
        "--library", choices=sorted(pair.LIBRARY_DIRS), default="langgraph"
    )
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
