"""Build one pinned CLI integration image through the candidate CLI module."""

from __future__ import annotations

import argparse
import importlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


PAIR = "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e"


def inspect_image(tag: str) -> dict[str, Any] | None:
    result = subprocess.run(
        [
            "docker",
            "image",
            "inspect",
            "--format",
            "{{.Id}}|{{.Size}}|{{json .RepoDigests}}",
            tag,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        return None
    image_id, size, digests = result.stdout.strip().split("|", 2)
    return {"image_id": image_id, "size_bytes": int(size), "repo_digests": json.loads(digests)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--cli-args-json")
    parser.add_argument("--expected-exit", type=int, default=0)
    parser.add_argument("--expect-image", choices=("present", "absent"), default="present")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--replace-existing", action="store_true")
    args = parser.parse_args()
    source_root = args.source_root.resolve()
    workdir = args.workdir.resolve()
    if not (source_root / "langgraph_cli" / "cli.py").is_file():
        raise FileNotFoundError(source_root / "langgraph_cli" / "cli.py")
    if not workdir.is_dir():
        raise NotADirectoryError(workdir)

    sys.path.insert(0, str(source_root))
    cli_module = importlib.import_module("langgraph_cli.cli")
    package_module = importlib.import_module("langgraph_cli")
    cli_origin = Path(cli_module.__file__).resolve()
    package_origin = Path(package_module.__file__).resolve()
    if not cli_origin.is_relative_to(source_root) or not package_origin.is_relative_to(source_root):
        raise RuntimeError(f"candidate CLI source did not load: {cli_origin}")
    cli_executable = Path(sys.prefix) / "bin" / "langgraph"
    if not cli_executable.is_file():
        raise FileNotFoundError(cli_executable)
    shebang = cli_executable.read_text(encoding="utf-8").splitlines()[0]
    if not shebang.startswith("#!") or Path(shebang[2:]).resolve() != Path(sys.executable).resolve():
        raise RuntimeError(f"CLI executable does not target this interpreter: {shebang}")

    before = inspect_image(args.tag)
    if before and not args.replace_existing:
        raise RuntimeError(f"image tag already exists; refusing to overwrite: {args.tag}")
    cli_args = (
        json.loads(args.cli_args_json)
        if args.cli_args_json
        else ["build", "-t", args.tag]
    )
    if not isinstance(cli_args, list) or not all(isinstance(item, str) for item in cli_args):
        raise ValueError("--cli-args-json must be a JSON string array")
    start = time.perf_counter()
    exit_code = 0
    environment = os.environ.copy()
    environment["PYTHONPATH"] = os.pathsep.join(
        part for part in (str(source_root), environment.get("PYTHONPATH", "")) if part
    )
    try:
        result = subprocess.run(
            [str(cli_executable), *cli_args],
            cwd=workdir,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=900,
        )
        exit_code = result.returncode
        captured_text = result.stdout + result.stderr
    except subprocess.TimeoutExpired as exc:
        exit_code = 124
        stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        captured_text = stdout + stderr + "\nCLI build timed out after 900 seconds.\n"
    except Exception as exc:  # noqa: BLE001
        exit_code = 1
        captured_text = f"{type(exc).__name__}: {exc}\n"
    elapsed = time.perf_counter() - start
    after = inspect_image(args.tag)
    image_matches = (after is not None) if args.expect_image == "present" else (after is None)
    status = "pass" if exit_code == args.expected_exit and image_matches else "fail"
    args.log.parent.mkdir(parents=True, exist_ok=True)
    args.log.write_text(captured_text, encoding="utf-8")
    receipt = {
        "schema": "juncture-cli-image-build-receipt-v1",
        "pair": PAIR,
        "status": status,
        "exit_code": exit_code,
        "expected_exit": args.expected_exit,
        "python": platform.python_version(),
        "cli_version": getattr(package_module, "__version__", None),
        "cli_module_origin": str(cli_origin),
        "cli_package_origin": str(package_origin),
        "cli_executable": str(cli_executable.resolve()),
        "cli_executable_shebang": shebang,
        "execution_method": "venv-console-script",
        "candidate_cli_source": str(source_root),
        "workdir": str(workdir),
        "tag": args.tag,
        "cli_arguments": cli_args,
        "expected_image": args.expect_image,
        "elapsed_seconds": elapsed,
        "image_before": before,
        "image_after": after,
        "log": str(args.log.resolve()),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0 if status == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
