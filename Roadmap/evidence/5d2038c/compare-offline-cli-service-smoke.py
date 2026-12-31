"""Compare paired CLI service-start protocol simulator receipts."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "offline-cli-service-simulator"


def load(side: str, version: str) -> dict:
    return json.loads((ROOT / side / f"py{version.replace('.', '')}" / "result.json").read_text())


def _case(side: str, version: str, case_id: str) -> dict:
    return json.loads(
        (ROOT / side / f"py{version.replace('.', '')}" / case_id / "result.json").read_text()
    )


def _normalized(case: dict) -> dict:
    events = case["compose_events"]
    up = next((event for event in events if event.get("result") == "simulated-compose-up-ready"), {})
    down = next((event for event in events if event.get("result") == "simulated-compose-down"), {})
    service = [(event.get("request"), event.get("status")) for event in case["service_events"]]
    config = case["config"].split("libs/cli", maxsplit=1)[-1]
    return {
        "id": case["id"],
        "tag": case["tag"],
        "config_suffix": config,
        "status": case["status"],
        "return_code": case["return_code"],
        "timed_out": case["timed_out"],
        "external_credentials_present": case["external_credentials_present"],
        "external_network_attempts": case["external_network_attempts"],
        "compose_transitions": [event.get("result") for event in events],
        "normalized_compose_input": up.get("compose_input_normalized_sha256"),
        "down_clean": down.get("clean"),
        "service_responses": service,
        "ready_message": "/ok: 200 OK" in case["stdout"],
    }


def main() -> int:
    versions = ("3.11", "3.14")
    comparisons: list[dict] = []
    errors: list[str] = []
    for version in versions:
        candidate_matrix = load("candidate", version)
        reference_matrix = load("reference", version)
        if candidate_matrix["status"] != "pass" or reference_matrix["status"] != "pass":
            errors.append(f"Python {version}: one or both side matrices did not pass")
        candidate_ids = {row["id"] for row in candidate_matrix["results"]}
        reference_ids = {row["id"] for row in reference_matrix["results"]}
        if candidate_ids != reference_ids or len(candidate_ids) != 8:
            errors.append(f"Python {version}: candidate/reference service inventory differs")
        for case_id in sorted(candidate_ids | reference_ids):
            candidate = _normalized(_case("candidate", version, case_id))
            reference = _normalized(_case("reference", version, case_id))
            matches = candidate == reference
            if not matches:
                errors.append(f"Python {version} {case_id}: normalized simulator receipts differ")
            if candidate["status"] != "pass" or candidate["external_network_attempts"] != 0:
                errors.append(f"Python {version} {case_id}: candidate readiness or offline guard failed")
            if reference["status"] != "pass" or reference["external_network_attempts"] != 0:
                errors.append(f"Python {version} {case_id}: reference readiness or offline guard failed")
            if candidate["down_clean"] is not True or reference["down_clean"] is not True:
                errors.append(f"Python {version} {case_id}: simulator cleanup did not complete")
            comparisons.append(
                {
                    "id": case_id,
                    "python": version,
                    "normalized_receipts_match": matches,
                    "candidate": candidate,
                    "reference": reference,
                }
            )
    report = {
        "schema": "juncture-cli-offline-service-smoke-comparison-v1",
        "scope": "CLI Compose wait and /ok readiness contract through a loopback-only simulator",
        "hosted_control_plane_or_licensed_runtime_claimed": False,
        "expected_ids": 16,
        "observed_ids": len(comparisons),
        "errors": errors,
        "status": "pass" if len(comparisons) == 16 and not errors else "fail",
        "comparisons": comparisons,
    }
    output = ROOT / "compare.json"
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("expected_ids", "observed_ids", "errors", "status")}, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
