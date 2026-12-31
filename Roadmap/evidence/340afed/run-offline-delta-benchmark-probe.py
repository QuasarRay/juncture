"""Run the manual DeltaChannel sweep and require memory plus PostgreSQL rows."""

from __future__ import annotations

import argparse
import hashlib
import importlib
import io
import json
import platform
import runpy
import sys
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

CONTROL_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(CONTROL_ROOT))
offline_guard = importlib.import_module("parity.offline")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--python", required=True)
    parser.add_argument("--test-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    test_file = args.test_file.resolve(strict=True)
    offline_guard._install_socket_guard()
    namespace = runpy.run_path(str(test_file))
    output = io.StringIO()
    with redirect_stdout(output):
        rows: list[dict[str, Any]] = namespace["run_benchmark"]()
    keys = [(row["saver"], row["scenario"], row["turns"]) for row in rows]
    expected = {
        (saver, scenario, turns)
        for saver in ("InMemory", "Postgres")
        for scenario in (
            "K=1, freq=50",
            "K=3, freq=50 uniform",
            "K=3, freq=mixed",
            "K=8, freq=50 uniform",
            "K=8, freq=mixed",
        )
        for turns in (100, 500)
    }
    actual = set(keys)
    if len(rows) != 20 or len(actual) != 20 or actual != expected:
        raise RuntimeError(
            f"benchmark coverage mismatch: rows={len(rows)}, unique={len(actual)}, "
            f"missing={sorted(expected - actual)}, extra={sorted(actual - expected)}"
        )
    blocked_attempts = list(offline_guard._REPORT["blocked_attempts"])
    if blocked_attempts:
        raise RuntimeError(
            f"benchmark attempted external network access: {blocked_attempts}"
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    log_path = args.output.with_suffix(".log")
    log_path.write_text(output.getvalue(), encoding="utf-8")
    receipt = {
        "schema": "juncture-offline-delta-benchmark-probe-v1",
        "pair": "340afed07e1b7e40544f5cfdf6a2e02ecd50a39b",
        "side": args.side,
        "python": args.python,
        "runtime_python": platform.python_version(),
        "postgres_image": "postgres:16",
        "offline_guard": True,
        "blocked_attempts": blocked_attempts,
        "test_file_sha256": hashlib.sha256(test_file.read_bytes()).hexdigest(),
        "expected_rows": 20,
        "actual_rows": len(rows),
        "status": "pass",
        "log": str(log_path.resolve()),
        "rows": rows,
    }
    args.output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "rows"}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
