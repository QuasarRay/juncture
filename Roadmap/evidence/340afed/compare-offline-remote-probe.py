"""Compare candidate/reference outcomes for the skipped local RemoteGraph probe."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "offline-remote-probe"


def load(side: str) -> tuple[dict[str, object], str]:
    side_root = ROOT / side
    result = json.loads((side_root / "result.json").read_text(encoding="utf-8"))
    log = (side_root / "probe.log").read_text(encoding="utf-8")
    error_lines = [line.strip() for line in log.splitlines() if line.startswith("TypeError:")]
    return result, error_lines[-1] if error_lines else ""


def main() -> int:
    candidate, candidate_error = load("candidate")
    reference, reference_error = load("reference")
    same = (
        candidate.get("test") == reference.get("test")
        and candidate.get("test_returncode") == reference.get("test_returncode") == 1
        and candidate.get("blocked_attempts") == reference.get("blocked_attempts") == []
        and candidate_error == reference_error
        and "async for" in candidate_error
        and "got coroutine" in candidate_error
    )
    report = {
        "schema": "juncture-offline-remote-probe-comparison-v1",
        "candidate": str(ROOT / "candidate/result.json"),
        "reference": str(ROOT / "reference/result.json"),
        "candidate_error": candidate_error,
        "reference_error": reference_error,
        "same_failure_and_no_egress": same,
        "status": "matched-upstream-stale-contract" if same else "mismatch",
    }
    destination = ROOT / "compare.json"
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
