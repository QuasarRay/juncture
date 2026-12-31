"""Run interrupt/task-status tests with PostgreSQL and Redis on both sides."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from parity.resources import ResourceSession


def run_side(side: str, project: Path, interpreter: Path, report: Path) -> int:
    report.parent.mkdir(parents=True, exist_ok=True)
    command = [
        str(interpreter),
        "-m",
        "pytest",
        "-q",
        f"--junitxml={report}",
        "tests/test_interrupt_state.py",
    ]
    with ResourceSession("core", health_timeout=120.0) as services:
        environment = services.child_environment()
        for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
            environment.pop(key, None)
        environment["PYTHONNOUSERSITE"] = "1"
        environment["LOG_LEVEL"] = "warning"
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
    for side in ("candidate", "reference"):
        parser.add_argument(f"--{side}-project", type=Path, required=True)
        parser.add_argument(f"--{side}-python", type=Path, required=True)
        parser.add_argument(f"--{side}-report", type=Path, required=True)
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
