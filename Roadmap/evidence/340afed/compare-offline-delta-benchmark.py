"""Check complete candidate/reference DeltaChannel manual benchmark coverage."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
FILES = {
    "candidate": ROOT / "M04-candidate-py312-offline.json",
    "reference": ROOT / "M04-reference-py312-offline.json",
}


def load(side: str) -> dict[str, Any]:
    value = json.loads(FILES[side].read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected an object in {FILES[side]}")
    return value


def main() -> int:
    errors: list[str] = []
    receipts: dict[str, dict[str, Any]] = {}
    keys: dict[str, set[tuple[str, str, int]]] = {}
    for side in FILES:
        try:
            receipt = load(side)
        except (OSError, json.JSONDecodeError, ValueError) as error:
            errors.append(f"{side}: cannot read receipt: {error}")
            continue
        receipts[side] = receipt
        if receipt.get("side") != side or receipt.get("python") != "3.12":
            errors.append(f"{side}: receipt identity mismatch")
        if receipt.get("runtime_python") != "3.12.16":
            errors.append(f"{side}: runtime Python is not 3.12.16")
        if receipt.get("postgres_image") != "postgres:16":
            errors.append(f"{side}: receipt did not use PostgreSQL 16")
        if receipt.get("pair") != "340afed07e1b7e40544f5cfdf6a2e02ecd50a39b":
            errors.append(f"{side}: wrong candidate/reference pair")
        if receipt.get("status") != "pass" or receipt.get("actual_rows") != 20:
            errors.append(f"{side}: full 20-row benchmark did not pass")
        if receipt.get("offline_guard") is not True:
            errors.append(f"{side}: offline socket guard was not enabled")
        if receipt.get("blocked_attempts") != []:
            errors.append(f"{side}: outbound network attempts were recorded")
        keys[side] = {
            (str(row.get("saver")), str(row.get("scenario")), int(row.get("turns", 0)))
            for row in receipt.get("rows", [])
        }
        if len(keys[side]) != 20:
            errors.append(f"{side}: benchmark row keys are incomplete or duplicated")
    if set(receipts) == {"candidate", "reference"}:
        if keys["candidate"] != keys["reference"]:
            errors.append("candidate/reference benchmark scenarios differ")
        if receipts["candidate"].get("test_file_sha256") != receipts["reference"].get("test_file_sha256"):
            errors.append("candidate/reference benchmark test file hashes differ")
    report = {
        "schema": "juncture-offline-delta-benchmark-compare-v1",
        "pair": "340afed07e1b7e40544f5cfdf6a2e02ecd50a39b",
        "python": "3.12",
        "expected_rows_per_side": 20,
        "candidate_rows": len(keys.get("candidate", set())),
        "reference_rows": len(keys.get("reference", set())),
        "scenario_keys_match": keys.get("candidate") == keys.get("reference") and bool(keys.get("candidate")),
        "test_file_sha256": receipts.get("candidate", {}).get("test_file_sha256"),
        "status": "pass" if not errors else "fail",
        "errors": errors,
    }
    destination = ROOT / "offline-delta-benchmark-compare-py312.json"
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
