"""Reconcile the four manually registered first-event latency measurements."""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any


PAIR = "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e"
EXPECTED = {
    "sequential_1000_first_event_latency",
    "sequential_1000_first_event_latency_sync",
    "pydantic_state_25x300_first_event_latency",
    "pydantic_state_25x300_first_event_latency_sync",
}


def load_run(path: Path) -> tuple[dict[str, Any], dict[str, list[float]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    values: dict[str, list[float]] = {}
    for benchmark in raw.get("benchmarks", []):
        name = benchmark.get("metadata", {}).get("name")
        samples = [
            value
            for run in benchmark.get("runs", [])
            for value in run.get("values", [])
        ]
        if not name or not samples or name in values:
            raise RuntimeError(f"missing, empty or duplicate benchmark in {path}: {name}")
        values[name] = samples
    return raw.get("metadata", {}), values


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate_json", type=Path)
    parser.add_argument("reference_json", type=Path)
    parser.add_argument("candidate_receipt", type=Path)
    parser.add_argument("reference_receipt", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    candidate_meta, candidate = load_run(args.candidate_json)
    reference_meta, reference = load_run(args.reference_json)
    candidate_receipt = json.loads(args.candidate_receipt.read_text(encoding="utf-8"))
    reference_receipt = json.loads(args.reference_receipt.read_text(encoding="utf-8"))
    candidate_names = set(candidate)
    reference_names = set(reference)
    env_keys = ("python_version", "platform", "cpu_model_name", "perf_version")
    same_environment = all(candidate_meta.get(key) == reference_meta.get(key) for key in env_keys)
    same_benchmark_source = (
        candidate_receipt.get("benchmark_source_sha256")
        == reference_receipt.get("benchmark_source_sha256")
    )
    same_first_event_shapes = (
        candidate_receipt.get("event_shapes") == reference_receipt.get("event_shapes")
    )
    receipts_valid = all(
        receipt.get("pair") == PAIR
        and receipt.get("status") == "complete"
        and receipt.get("source_projection_verified") is True
        and set(receipt.get("registered_latency_names", [])) == EXPECTED
        for receipt in (candidate_receipt, reference_receipt)
    )
    passed = (
        candidate_names == reference_names == EXPECTED
        and same_environment
        and same_benchmark_source
        and same_first_event_shapes
        and receipts_valid
        and candidate_receipt.get("side") == "candidate"
        and reference_receipt.get("side") == "reference"
    )
    measurements = {}
    for name in sorted(EXPECTED):
        if name not in candidate or name not in reference:
            continue
        candidate_median = statistics.median(candidate[name])
        reference_median = statistics.median(reference[name])
        measurements[name] = {
            "candidate_samples": len(candidate[name]),
            "reference_samples": len(reference[name]),
            "candidate_median_ms": candidate_median * 1000,
            "reference_median_ms": reference_median * 1000,
            "candidate_over_reference": candidate_median / reference_median,
        }

    receipt = {
        "schema": "juncture-first-event-latency-compare-v1",
        "pair": PAIR,
        "status": "pass" if passed else "fail",
        "expected_names": sorted(EXPECTED),
        "candidate_names": sorted(candidate_names),
        "reference_names": sorted(reference_names),
        "same_python_platform_cpu_and_pyperf": same_environment,
        "same_benchmark_source": same_benchmark_source,
        "same_first_event_shapes": same_first_event_shapes,
        "source_provenance_verified": receipts_valid,
        "measurements": measurements,
        "candidate_json": str(args.candidate_json.resolve()),
        "reference_json": str(args.reference_json.resolve()),
        "candidate_receipt": str(args.candidate_receipt.resolve()),
        "reference_receipt": str(args.reference_receipt.resolve()),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
