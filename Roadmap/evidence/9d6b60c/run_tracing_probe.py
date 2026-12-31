"""Run the upstream skipped nested tracing test with its skip marker removed."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--test-project", type=Path, required=True)
    parser.add_argument("--test-environment", type=Path, required=True)
    parser.add_argument("--artifact-root", type=Path, required=True)
    args = parser.parse_args()

    args.artifact_root.mkdir(parents=True, exist_ok=True)
    report = args.artifact_root / f"nested-tracing-5a76179-{args.side}-py312.xml"
    run_log = args.artifact_root / f"nested-tracing-5a76179-{args.side}-py312.log"
    environment = os.environ.copy()
    environment.update(
        {
            "LANGSMITH_TRACING": "false",
            "PYTHONNOUSERSITE": "1",
            "PYTHONPATH": str(Path(__file__).parent),
        }
    )
    command = [
        str(args.test_environment / "bin" / "python"),
        "-m",
        "pytest",
        "tests/test_tracing_interops.py",
        "-vv",
        "-ra",
        "-n",
        "0",
        "-p",
        "unskip_remote_graph_314",
        "-k",
        "test_nested_tracing",
        f"--junitxml={report}",
    ]
    try:
        completed = subprocess.run(
            command,
            cwd=args.test_project,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=45,
            check=False,
        )
        stdout, stderr, returncode = completed.stdout, completed.stderr, completed.returncode
    except subprocess.TimeoutExpired as error:
        stdout = error.stdout.decode(errors="replace") if isinstance(error.stdout, bytes) else (error.stdout or "")
        stderr = error.stderr.decode(errors="replace") if isinstance(error.stderr, bytes) else (error.stderr or "")
        returncode = 124
    run_log.write_text(stdout + stderr, encoding="utf-8")
    summary = {
        "side": args.side,
        "python": "3.12",
        "returncode": returncode,
        "status": "pass" if returncode == 0 else "failed",
        "timed_out": returncode == 124,
        "target": "tests/test_tracing_interops.py::test_nested_tracing",
        "removed_skip_marker": "skip on exactly the selected nested tracing ID",
        "report": str(report) if report.is_file() else None,
        "run_log": str(run_log),
    }
    if report.is_file():
        root = ET.parse(report).getroot()
        suites = list(root.iter("testsuite"))

        def reported_count(attribute: str) -> int:
            if attribute in root.attrib:
                return int(root.attrib[attribute])
            return sum(int(suite.attrib.get(attribute, "0")) for suite in suites)

        summary.update(
            {
                "tests": sum(1 for _ in root.iter("testcase")),
                "failures": reported_count("failures"),
                "errors": reported_count("errors"),
                "skipped": reported_count("skipped"),
            }
        )
    receipt = args.artifact_root / f"nested-tracing-5a76179-{args.side}-py312.json"
    receipt.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
