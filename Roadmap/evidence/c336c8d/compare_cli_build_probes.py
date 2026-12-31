"""Reconcile the build-only CLI workflow rows and expected negative fixture."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


PAIR = "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e"
ROWS = {
    "W001": ("W001-cp311.json", "langgraph-test-a", "3.11.18", True),
    "W003": ("W003-cp311.json", "langgraph-test-b", "3.11.18", True),
    "W005": ("W005-cp311.json", "langgraph-test-c", "3.11.18", True),
    "W007": ("W007-cp311.json", "langgraph-test-d", "3.11.18", True),
    "W009": ("W009-cp311.json", "langgraph-test-e", "3.11.18", True),
    "W010": ("W010-cp311.json", "langgraph-test-f", "3.11.18", True),
    "W011": ("W011-cp311.json", "langgraph-test-g", "3.11.18", True),
    "W013": ("W013-cp311.json", "langgraph-test-h", "3.11.18", True),
    "W015": ("W015-cp311.json", "langgraph-test-i", "3.11.18", False),
    "W016": ("W016-cp311.json", "langgraph-test-uv-simple", "3.11.18", True),
    "W018": ("W018-cp311.json", "langgraph-test-uv-monorepo", "3.11.18", True),
    "W020": ("W020-cp314.json", "langgraph-test-a", "3.14.10", True),
    "W022": ("W022-cp314.json", "langgraph-test-b", "3.14.10", True),
    "W024": ("W024-cp314.json", "langgraph-test-c", "3.14.10", True),
    "W026": ("W026-cp314.json", "langgraph-test-d", "3.14.10", True),
    "W028": ("W028-cp314.json", "langgraph-test-e", "3.14.10", True),
    "W029": ("W029-cp314.json", "langgraph-test-f", "3.14.10", True),
    "W030": ("W030-cp314.json", "langgraph-test-g", "3.14.10", True),
    "W032": ("W032-cp314.json", "langgraph-test-h", "3.14.10", True),
    "W034": ("W034-cp314.json", "langgraph-test-i", "3.14.10", False),
    "W035": ("W035-cp314.json", "langgraph-test-uv-simple", "3.14.10", True),
    "W037": ("W037-cp314.json", "langgraph-test-uv-monorepo", "3.14.10", True),
}
PENDING_SERVICE_IDS = [
    "W002", "W004", "W006", "W008", "W012", "W014", "W017", "W019",
    "W021", "W023", "W025", "W027", "W031", "W033", "W036", "W038",
]


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("evidence_dir", type=Path)
    parser.add_argument("--candidate-cli-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    evidence_dir = args.evidence_dir.resolve()
    cli_source = args.candidate_cli_source.resolve()
    results: dict[str, dict[str, Any]] = {}
    failures: list[str] = []

    for row_id, (filename, expected_tag, expected_python, expect_image) in ROWS.items():
        path = evidence_dir / filename
        if not path.is_file():
            failures.append(f"{row_id}: missing receipt")
            continue
        receipt = load(path)
        expected_exit = 0 if expect_image else 1
        origin = Path(receipt.get("cli_module_origin", "")).resolve()
        origin_matches = origin.is_relative_to(cli_source)
        executable = Path(receipt.get("cli_executable", "")).resolve()
        executable_matches = (
            executable.name == "langgraph"
            and executable.parent.name == "bin"
            and receipt.get("execution_method") == "venv-console-script"
            and receipt.get("cli_executable_shebang", "").startswith("#!")
        )
        image_present = receipt.get("image_after") is not None
        row_ok = (
            receipt.get("pair") == PAIR
            and receipt.get("status") == "pass"
            and receipt.get("exit_code") == expected_exit
            and receipt.get("expected_exit") == expected_exit
            and receipt.get("python") == expected_python
            and receipt.get("tag") == expected_tag
            and image_present == expect_image
            and origin_matches
            and executable_matches
        )
        if not expect_image:
            log_path = Path(receipt.get("log", ""))
            log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else ""
            row_ok = row_ok and "langgraph==1.1.2" in log and re.search(
                r"langgraph>=[0-9.]+,<2", log
            ) is not None
        results[row_id] = {
            "status": "pass" if row_ok else "fail",
            "receipt": str(path),
            "image_present": image_present,
            "cli_origin_verified": origin_matches,
            "candidate_executable_verified": executable_matches,
            "expected_exit": expected_exit,
            "expected_image": expect_image,
        }
        if not row_ok:
            failures.append(f"{row_id}: receipt or expected workflow outcome mismatch")

    passed = len(results) == len(ROWS) and not failures
    receipt = {
        "schema": "juncture-cli-build-matrix-compare-v1",
        "pair": PAIR,
        "status": "pass" if passed else "fail",
        "build_rows_expected": len(ROWS),
        "build_rows_present": len(results),
        "build_rows_passed": sum(item["status"] == "pass" for item in results.values()),
        "service_rows_pending": PENDING_SERVICE_IDS,
        "service_rows_pending_count": len(PENDING_SERVICE_IDS),
        "candidate_cli_source": str(cli_source),
        "results": results,
        "failures": failures,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
