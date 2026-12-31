"""Compare the upstream M01 type-check probe on the exact candidate pair."""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
from pathlib import Path
from typing import Any


def run(side: str, project: Path, environment: Path) -> dict[str, Any]:
    ty = environment / "bin" / "ty"
    python = environment / "bin" / "python"
    cases: dict[str, dict[str, Any]] = {}
    for relative in ("tests/test_type_checking.py", "tests/test_stream_events_v3.py"):
        completed = subprocess.run(
            [
                str(ty),
                "check",
                "--python",
                str(python),
                "--output-format",
                "concise",
                relative,
            ],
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
    version = subprocess.run(
        [str(python), "--version"], capture_output=True, text=True, check=True
    ).stdout.strip()
    ty_version = subprocess.run(
        [str(ty), "--version"], capture_output=True, text=True, check=True
    ).stdout.strip()
    return {"side": side, "python": version, "ty": ty_version, "cases": cases}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-project", type=Path, required=True)
    parser.add_argument("--candidate-environment", type=Path, required=True)
    parser.add_argument("--reference-project", type=Path, required=True)
    parser.add_argument("--reference-environment", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    candidate = run("candidate", args.candidate_project, args.candidate_environment)
    reference = run("reference", args.reference_project, args.reference_environment)
    matching = candidate["cases"] == reference["cases"]
    receipt = {
        "schema": "juncture-typecheck-probe-v1",
        "pair": "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e",
        "python": platform.python_version(),
        "ty": candidate["ty"],
        "status": "pass" if matching else "fail",
        "candidate": candidate,
        "reference": reference,
        "comparison": "candidate and reference diagnostics match" if matching else "diagnostics differ",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"candidate", "reference"}}, indent=2))
    return 0 if matching else 1


if __name__ == "__main__":
    raise SystemExit(main())
