"""Build role-specific frozen environments for downstream package matrices."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


PACKAGES = (
    "langgraph-checkpoint",
    "langgraph-checkpoint-conformance",
    "langgraph-checkpoint-postgres",
    "langgraph-checkpoint-sqlite",
    "langgraph-cli",
    "langgraph-prebuilt",
    "langgraph-sdk",
)
PROJECT_DIRS = {
    "langgraph-checkpoint": "checkpoint",
    "langgraph-checkpoint-conformance": "checkpoint-conformance",
    "langgraph-checkpoint-postgres": "checkpoint-postgres",
    "langgraph-checkpoint-sqlite": "checkpoint-sqlite",
    "langgraph-cli": "cli",
    "langgraph-prebuilt": "prebuilt",
    "langgraph-sdk": "sdk-py",
}


def run(command: list[str], log: Path) -> None:
    result = subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(
            f"command failed with exit {result.returncode}; see {log}: {command}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", choices=("3.13", "3.14"), required=True)
    parser.add_argument("--only-side", choices=("candidate", "reference"))
    args = parser.parse_args()

    control = Path(__file__).resolve().parents[3]
    work_root = control.parent / ".juncture-parity-work"
    clean_root = work_root / f"clean-origin-340afed-cp{args.python.replace('.', '')}"
    wheel_source_root = work_root / "clean-origin-340afed-cp311"
    interpreter = (
        Path("/home/astral/.local/share/uv/python/cpython-3.13.18-linux-x86_64-gnu/bin/python3.13")
        if args.python == "3.13"
        else Path("/usr/bin/python3.14")
    )
    sides = (args.only_side,) if args.only_side else ("candidate", "reference")
    version_digits = args.python.replace(".", "")
    evidence_root = control / "Roadmap/evidence/340afed/clean"
    built: list[dict[str, str]] = []

    for side in sides:
        wheel_root = wheel_source_root / f"wheels-{side}"
        for library in PACKAGES:
            destination = clean_root / f"stage-{library}-{side}"
            environment = clean_root / f"env-{library}-{side}"
            stage_log = evidence_root / f"stage-{library}-{side}-py{version_digits}.log"
            env_receipt = evidence_root / f"environment-{library}-{side}-cp{version_digits}.json"
            env_log = evidence_root / f"environment-{library}-{side}-cp{version_digits}.log"
            project = destination / "libs" / PROJECT_DIRS[library]
            if not destination.exists():
                run(
                    [
                        sys.executable,
                        "-m",
                        "parity.stage",
                        "--side",
                        side,
                        "--library",
                        library,
                        "--destination",
                        str(destination),
                    ],
                    stage_log,
                )
            if not env_receipt.exists():
                run(
                    [
                        sys.executable,
                        "-m",
                        "parity.env",
                        "--library",
                        library,
                        "--side",
                        side,
                        "--project",
                        str(project),
                        "--python",
                        str(interpreter),
                        "--destination",
                        str(environment),
                        "--allow-network",
                        "--receipt",
                        str(env_receipt),
                    ],
                    env_log,
                )
            python = environment / "bin/python"
            wheels = sorted(wheel_root.glob("*.whl"))
            if side == "candidate":
                candidate_core = clean_root / "wheel-candidate" / (
                    f"langgraph-1.3.6-cp{version_digits}-cp{version_digits}-linux_x86_64.whl"
                )
                wheels.append(candidate_core)
            if len(wheels) != 8:
                raise RuntimeError(f"expected 8 {side} product wheels in {wheel_root}")
            install_log = evidence_root / f"install-products-{side}-cp{version_digits}.log"
            install_log.parent.mkdir(parents=True, exist_ok=True)
            install_parts: list[str] = []
            for wheel in wheels:
                result = subprocess.run(
                    [
                        "uv",
                        "pip",
                        "install",
                        "--offline",
                        "--no-deps",
                        "--python",
                        str(python),
                        str(wheel),
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )
                install_parts.append(result.stdout + result.stderr)
                if result.returncode:
                    install_log.write_text("\n".join(install_parts), encoding="utf-8")
                    raise RuntimeError(
                        f"wheel install failed with exit {result.returncode}; see {install_log}"
                    )
            install_log.write_text("\n".join(install_parts), encoding="utf-8")
            support_result = subprocess.run(
                [
                    "uv",
                    "pip",
                    "install",
                    "--offline",
                    "--no-deps",
                    "--python",
                    str(python),
                    "httpx==0.29.0",
                ],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            support_log = evidence_root / f"install-core-test-support-{side}-cp{version_digits}.log"
            support_log.write_text(
                support_result.stdout + support_result.stderr, encoding="utf-8"
            )
            if support_result.returncode:
                raise RuntimeError(
                    f"core test support install failed with exit {support_result.returncode}; see {support_log}"
                )
            built.append(
                {
                    "side": side,
                    "library": library,
                    "environment": str(environment),
                    "project": str(project),
                    "python": str(interpreter),
                }
            )

    summary = {
        "schema": "juncture-downstream-environments-v1",
        "python": args.python,
        "environments": built,
    }
    destination = evidence_root / f"downstream-environments-cp{version_digits}.json"
    destination.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "pass", "receipt": str(destination), "count": len(built)}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError) as error:
        print(f"environment build error: {error}", file=sys.stderr)
        raise SystemExit(2)
