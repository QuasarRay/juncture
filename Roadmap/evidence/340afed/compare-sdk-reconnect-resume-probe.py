"""Compare semantic candidate/reference results from the reconnect probe."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent / "sdk-reconnect-resume-probe"


def _read(side: str) -> dict[str, Any]:
    return json.loads((ROOT / side / "result.json").read_text(encoding="utf-8"))


def _semantic(result: dict[str, Any]) -> list[dict[str, Any]]:
    events = [ast.literal_eval(line) for line in result["stdout"].splitlines() if line.strip()]
    normalized = []
    for event in events:
        first = event["first_snapshot"]
        messages = first.get("messages", [])
        normalized.append(
            {
                "mode": event["mode"],
                "cursor_at_close": event["cursor_at_close"],
                "first_snapshot": {
                    "value": first.get("value"),
                    "items": first.get("items"),
                    "messages": [
                        {"type": message.get("type"), "content": message.get("content")}
                        for message in messages
                    ],
                },
                "final_items": event["final_items"],
                "status": event["status"],
            }
        )
    return normalized


def main() -> int:
    candidate = _read("candidate")
    reference = _read("reference")
    candidate_semantics = _semantic(candidate)
    reference_semantics = _semantic(reference)
    errors = []
    if candidate["status"] != "pass" or reference["status"] != "pass":
        errors.append("one or both reconnect probes failed")
    if candidate["external_network_attempts"] or reference["external_network_attempts"]:
        errors.append("offline guard recorded an external network attempt")
    if candidate_semantics != reference_semantics:
        errors.append("normalized reconnect observations differ")
    expected_modes = ["async", "sync"]
    if [event["mode"] for event in candidate_semantics] != expected_modes:
        errors.append("candidate did not cover both async and sync reconnect paths")
    if any(event["cursor_at_close"] <= 0 for event in candidate_semantics):
        errors.append("candidate closed before receiving a graph event")
    if any(event["final_items"] != ["streamed", "tool", "asked", "sub"] for event in candidate_semantics):
        errors.append("candidate did not observe the complete terminal graph state")
    report = {
        "schema": "juncture-sdk-reconnect-resume-comparison-v1",
        "scope": "close the first SSE handle after a graph event, join on a new handle, resume the durable interrupt, and fetch final state",
        "expected_paths": ["async", "sync"],
        "candidate_reference_semantics_match": candidate_semantics == reference_semantics,
        "candidate_external_network_attempts": candidate["external_network_attempts"],
        "reference_external_network_attempts": reference["external_network_attempts"],
        "errors": errors,
        "status": "pass" if not errors else "fail",
        "candidate": candidate_semantics,
        "reference": reference_semantics,
        "known_helper_issue": "The original supplemental script closes the stream before its stream-backed auto-responder observes the interrupt; that unchanged script still times out on both sides. This probe uses a new stream handle to observe and answer the durable interrupt.",
    }
    (ROOT / "pair.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("expected_paths", "candidate_reference_semantics_match", "candidate_external_network_attempts", "reference_external_network_attempts", "errors", "status")}, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
