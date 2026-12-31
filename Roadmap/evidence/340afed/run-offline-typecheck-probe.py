"""Run the manual core typing checks with the cached checker and interpreter."""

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

CONTROL_ROOT = Path(__file__).resolve().parents[3]
WORK_ROOT = CONTROL_ROOT.parent / ".juncture-parity-work"
VERSIONS = ("3.11", "3.12", "3.13", "3.14")
FILES = ("tests/test_type_checking.py", "tests/test_stream_events_v3.py")


def _paths(version: str, side: str) -> tuple[Path, Path]:
    if version == "3.12":
        base = WORK_ROOT / "clean-origin-340afed-cp312"
        environment_name = "candidate-env" if side == "candidate" else "reference-env"
        project = CONTROL_ROOT / ".juncture-parity-work" / f"langgraph-{side}-stage-exact-cp312" / "libs/langgraph"
    else:
        digits = version.replace(".", "")
        base = WORK_ROOT / f"clean-origin-340afed-cp{digits}"
        environment_name = f"core-env-{side}"
        stage_name = "stage-candidate" if side == "candidate" else "stage-reference"
        project = base / stage_name / "libs/langgraph"
        if version == "3.11":
            project = project / "libs/langgraph"
    return base / environment_name, project


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--python", choices=VERSIONS, required=True)
    args = parser.parse_args()
    environment, project = _paths(args.python, args.side)
    python = environment / "bin/python"
    if not python.is_file() or not all((project / relative).is_file() for relative in FILES):
        raise SystemExit(f"missing isolated typing inputs: {python} / {project}")
    uvx = shutil.which("uvx")
    if not uvx:
        raise SystemExit("uvx is required to invoke the cached checker with --offline")

    evidence = CONTROL_ROOT / "Roadmap/evidence/340afed" / f"offline-typecheck-py{args.python.replace('.', '')}" / args.side
    evidence.mkdir(parents=True, exist_ok=True)
    cases: dict[str, dict[str, Any]] = {}
    for relative in FILES:
        completed = subprocess.run(
            [uvx, "--offline", "--from", "ty==0.0.95", "ty", "check", "--python", str(python), "--output-format", "concise", relative],
            cwd=project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        cases[relative] = {
            "exit_code": completed.returncode,
            "stdout": completed.stdout.strip(),
            "stderr": completed.stderr.strip(),
        }
    version = subprocess.run([str(python), "--version"], capture_output=True, text=True, check=True).stdout.strip()
    file_hashes = {
        relative: hashlib.sha256((project / relative).read_bytes()).hexdigest()
        for relative in FILES
    }
    receipt = {
        "schema": "juncture-offline-typecheck-probe-v1",
        "side": args.side,
        "python": args.python,
        "python_version": version,
        "ty": "ty 0.0.95 (cached; uvx --offline)",
        "test_files": file_hashes,
        "cases": cases,
        "status": "pass" if cases[FILES[0]]["exit_code"] == 0 else "fail",
    }
    destination = evidence / "result.json"
    destination.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0 if receipt["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
