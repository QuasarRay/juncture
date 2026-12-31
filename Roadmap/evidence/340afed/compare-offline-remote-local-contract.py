"""Compare adapted local RemoteGraph cloud-integration contract receipts."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "offline-remote-probe-local-contract"


def main() -> int:
    candidate = json.loads((ROOT / "candidate" / "result.json").read_text())
    reference = json.loads((ROOT / "reference" / "result.json").read_text())
    errors = []
    for side, result in (("candidate", candidate), ("reference", reference)):
        if result["status"] != "pass" or result["test_returncode"] != 0:
            errors.append(f"{side} local RemoteGraph contract probe failed")
        if result["blocked_attempts"]:
            errors.append(f"{side} made an external network attempt")
        if result.get("test_adapter") != "astream_events-v2-to-astream-v2":
            errors.append(f"{side} did not use the documented streaming adapter")
        if result.get("precreated_update_thread") is not True:
            errors.append(f"{side} did not prepare the local update_state thread")
    report = {
        "schema": "juncture-offline-remote-local-contract-comparison-v1",
        "candidate_status": candidate["status"],
        "reference_status": reference["status"],
        "same_test_adapter": candidate.get("test_adapter") == reference.get("test_adapter"),
        "same_local_server_contract": candidate["server_url"] == reference["server_url"],
        "candidate_external_attempts": len(candidate["blocked_attempts"]),
        "reference_external_attempts": len(reference["blocked_attempts"]),
        "errors": errors,
        "status": "pass" if not errors else "fail",
        "scope": "RemoteGraph invoke, stream, v2 stream projection, state read/update/history, and graph retrieval against pinned local Agent Server",
        "limitations": [
            "The upstream manual test remains skipped and its stale astream_events(version='v2') call is retained in the original matched-failure receipt.",
            "The local fixture creates the update_state thread explicitly because the local API returns 404 for an update to a nonexistent thread.",
            "This is local Agent Server protocol coverage, not managed LangGraph Cloud deployment evidence.",
        ],
    }
    (ROOT / "compare.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("candidate_status", "reference_status", "candidate_external_attempts", "reference_external_attempts", "errors", "status")}, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
