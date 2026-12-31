"""Run the manual DeltaChannel benchmark and verify its 20 scenario rows."""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import platform
import runpy
from pathlib import Path
from typing import Any


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--side", choices=("candidate", "reference"), required=True)
    parser.add_argument("--test-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    namespace = runpy.run_path(str(args.test_file))
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        rows: list[dict[str, Any]] = namespace["run_benchmark"]()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    log_path = args.output.with_suffix(".log")
    log_path.write_text(output.getvalue(), encoding="utf-8")

    keys = [
        (row["saver"], row["scenario"], row["turns"])
        for row in rows
    ]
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
            f"benchmark coverage mismatch: rows={len(rows)}, "
            f"unique={len(actual)}, missing={sorted(expected - actual)}, "
            f"extra={sorted(actual - expected)}"
        )

    receipt = {
        "schema": "juncture-manual-delta-benchmark-v1",
        "pair": "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e",
        "side": args.side,
        "python": platform.python_version(),
        "postgres_image": "postgres:16",
        "expected_rows": 20,
        "actual_rows": len(rows),
        "status": "complete",
        "log": str(log_path.resolve()),
        "rows": rows,
    }
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
