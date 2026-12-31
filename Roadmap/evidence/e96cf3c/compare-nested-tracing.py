"""Compare exact-pair nested-tracing simulator receipts."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "nested-tracing"


def main() -> int:
    candidate = json.loads((ROOT / "candidate" / "result.json").read_text(encoding="utf-8"))
    reference = json.loads((ROOT / "reference" / "result.json").read_text(encoding="utf-8"))
    required = ("python", "test", "test_file_sha256", "adapter")
    shared_inputs_match = all(candidate.get(key) == reference.get(key) for key in required)
    both_pass = all(
        item.get("status") == "pass"
        and item.get("test_returncode") == 0
        and item.get("external_network_attempts") == 0
        for item in (candidate, reference)
    )
    report = {
        "schema": "juncture-nested-tracing-comparison-v1",
        "candidate_status": candidate.get("status"),
        "reference_status": reference.get("status"),
        "shared_inputs_match": shared_inputs_match,
        "candidate_external_network_attempts": candidate.get("external_network_attempts"),
        "reference_external_network_attempts": reference.get("external_network_attempts"),
        "status": "pass" if shared_inputs_match and both_pass else "fail",
    }
    (ROOT / "compare.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
