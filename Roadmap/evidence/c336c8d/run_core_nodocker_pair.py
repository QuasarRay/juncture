"""Run the no-service core suite against the pinned pair."""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path


def run_side(side: str, project: Path, interpreter: Path, report: Path) -> int:
    report.parent.mkdir(parents=True, exist_ok=True)
    command = [
        str(interpreter),
        "-m",
        "pytest",
        "-q",
        "--snapshot-warn-unused",
        f"--junitxml={report}",
        "tests",
    ]
    environment = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
        environment.pop(key, None)
    environment["PYTHONNOUSERSITE"] = "1"
    environment["NO_DOCKER"] = "true"
    environment["LANGGRAPH_TEST_FAST"] = "0"
    result = subprocess.run(
        command,
        cwd=project,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    report.with_suffix(".log").write_text(
        "[stdout]\n" + result.stdout + "\n[stderr]\n" + result.stderr,
        encoding="utf-8",
    )
    summaries = [line.strip() for line in result.stdout.splitlines() if " passed" in line and " in " in line]
    print(f"{side}: {summaries[-1] if summaries else 'pytest summary missing'}", flush=True)
    if result.returncode:
        print(result.stdout[-12000:])
        print(result.stderr[-12000:])
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-project", type=Path, required=True)
    parser.add_argument("--candidate-python", type=Path, required=True)
    parser.add_argument("--candidate-report", type=Path, required=True)
    parser.add_argument("--reference-project", type=Path, required=True)
    parser.add_argument("--reference-python", type=Path, required=True)
    parser.add_argument("--reference-report", type=Path, required=True)
    args = parser.parse_args()
    outcomes = []
    for side in ("candidate", "reference"):
        outcomes.append(
            run_side(
                side,
                getattr(args, f"{side}_project").resolve(strict=True),
                Path(os.path.abspath(getattr(args, f"{side}_python"))),
                getattr(args, f"{side}_report").resolve(),
            )
        )
    return 0 if all(outcome == 0 for outcome in outcomes) else 1


if __name__ == "__main__":
    raise SystemExit(main())
