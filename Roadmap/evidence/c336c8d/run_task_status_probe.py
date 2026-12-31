"""Run the pinned interrupt-state tests with a paired Juncture wheel loaded."""

from __future__ import annotations

import argparse
import importlib.util
import os
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--package-dir", required=True, type=Path)
    parser.add_argument("--native-extension", required=True, type=Path)
    parser.add_argument("--tests", required=True, type=Path)
    parser.add_argument("--junitxml", required=True, type=Path)
    parser.add_argument("--keyword", default="not postgres")
    parser.add_argument("--ignore", action="append", default=[], type=Path)
    args = parser.parse_args()

    package_dir = str(args.package_dir.resolve())
    sys.path.insert(0, package_dir)
    child_path = os.environ.get("PYTHONPATH")
    os.environ["PYTHONPATH"] = (
        package_dir if not child_path else package_dir + os.pathsep + child_path
    )
    spec = importlib.util.spec_from_file_location(
        "_langgraph_native", args.native_extension.resolve()
    )
    if spec is None or spec.loader is None:
        parser.error(f"cannot load native extension: {args.native_extension}")
    native = importlib.util.module_from_spec(spec)
    sys.modules["_langgraph_native"] = native
    spec.loader.exec_module(native)

    import pytest

    pytest_args = [
        str(args.tests.resolve()),
        "-q",
        "-k",
        args.keyword,
        "--tb=no",
        f"--junitxml={args.junitxml.resolve()}",
    ]
    for ignored in args.ignore:
        pytest_args.extend(("--ignore", str(ignored.resolve())))
    return int(pytest.main(pytest_args))


if __name__ == "__main__":
    raise SystemExit(main())
