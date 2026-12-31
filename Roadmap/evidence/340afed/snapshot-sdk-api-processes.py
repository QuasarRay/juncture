"""Record native-library mappings in one local SDK integration API process tree."""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any


def _processes() -> dict[int, dict[str, Any]]:
    result: dict[int, dict[str, Any]] = {}
    for path in Path("/proc").iterdir():
        if not path.name.isdigit():
            continue
        pid = int(path.name)
        try:
            status = (path / "status").read_text(encoding="utf-8")
            parent_line = next(line for line in status.splitlines() if line.startswith("PPid:"))
            parent_pid = int(parent_line.split()[1])
            command = (path / "cmdline").read_bytes().replace(b"\0", b" ").decode(
                "utf-8", errors="replace"
            ).strip()
            maps = (path / "maps").read_text(encoding="utf-8", errors="replace")
        except (OSError, StopIteration, ValueError):
            continue
        native_paths = sorted(
            {
                line.split()[-1]
                for line in maps.splitlines()
                if line.split()
                and "_langgraph_native" in line.split()[-1]
                and not line.split()[-1].endswith("(deleted)")
            }
        )
        result[pid] = {
            "pid": pid,
            "parent_pid": parent_pid,
            "command": command,
            "loaded_native_paths": native_paths,
        }
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-pid", type=int, required=True)
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--api-environment", required=True)
    parser.add_argument("--matrix-receipt", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    processes = _processes()
    tree = {args.root_pid}
    changed = True
    while changed:
        changed = False
        for pid, record in processes.items():
            if record["parent_pid"] in tree and pid not in tree:
                tree.add(pid)
                changed = True
    selected = [processes[pid] for pid in sorted(tree) if pid in processes]
    native_loaded = any(record["loaded_native_paths"] for record in selected)
    if not selected or (args.side == "candidate") != native_loaded:
        expectation = "loaded for candidate" if args.side == "candidate" else "absent for reference"
        raise SystemExit(f"native library mapping did not meet expected state: {expectation}")

    receipt = {
        "schema": "juncture-sdk-api-process-snapshot-v1",
        "side": args.side,
        "api_environment": args.api_environment,
        "root_pid": args.root_pid,
        "native_loaded": native_loaded,
        "processes": selected,
        "matrix_receipt": args.matrix_receipt,
        "captured_at_unix": time.time(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
