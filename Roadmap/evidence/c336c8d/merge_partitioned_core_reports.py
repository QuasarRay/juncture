"""Reconcile a full core run split into a passed prefix and a file tail."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read(path: Path) -> tuple[dict[str, str], list[ET.Element], int]:
    root = ET.parse(path).getroot()
    cases: dict[str, str] = {}
    elements: list[ET.Element] = []
    incomplete_records = 0
    for case in root.iter("testcase"):
        name = case.attrib.get("name", "")
        if not name:
            if case.get("classname") or len(case) or set(case.attrib) - {"time"}:
                raise ValueError(f"{path}: malformed unnamed testcase")
            incomplete_records += 1
            continue
        terminals = [
            child.tag
            for child in case
            if child.tag in {"failure", "error", "skipped"}
        ]
        if len(terminals) > 1:
            raise ValueError(f"{path}: testcase has multiple outcomes: {name}")
        outcome = terminals[0] if terminals else "passed"
        classname = case.attrib.get("classname", "")
        if classname:
            identifier = f"{classname}::{name}"
        elif outcome == "skipped":
            identifier = f"@module::{name}"
        else:
            raise ValueError(f"{path}: passed testcase has no classname: {name}")
        if identifier in cases:
            raise ValueError(f"{path}: duplicate test ID: {identifier}")
        cases[identifier] = outcome
        elements.append(copy.deepcopy(case))
    if not cases:
        raise ValueError(f"{path}: no testcase records")
    return cases, elements, incomplete_records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=Path, required=True)
    parser.add_argument("--tail", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--merged", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()

    prefix_cases, prefix_elements, prefix_incomplete = read(args.prefix)
    tail_cases, tail_elements, tail_incomplete = read(args.tail)
    reference_cases, _, reference_incomplete = read(args.reference)
    if tail_incomplete or reference_incomplete:
        raise ValueError("only an interrupted prefix may contain an unnamed record")
    merged_cases = dict(prefix_cases)
    merged_elements = list(prefix_elements)
    duplicate_ids: list[str] = []
    for case, element in zip(tail_cases.items(), tail_elements, strict=True):
        identifier, outcome = case
        previous = merged_cases.get(identifier)
        if previous is not None:
            if previous != outcome:
                raise ValueError(
                    f"overlapping candidate outcome differs for {identifier}: "
                    f"{previous} != {outcome}"
                )
            duplicate_ids.append(identifier)
            continue
        merged_cases[identifier] = outcome
        merged_elements.append(element)

    candidate_ids = set(merged_cases)
    reference_ids = set(reference_cases)
    missing = sorted(reference_ids - candidate_ids)
    extra = sorted(candidate_ids - reference_ids)
    mismatches = [
        {
            "id": identifier,
            "candidate": merged_cases[identifier],
            "reference": reference_cases[identifier],
        }
        for identifier in sorted(candidate_ids & reference_ids)
        if merged_cases[identifier] != reference_cases[identifier]
    ]
    outcome_counts = Counter(merged_cases.values())
    suite = ET.Element(
        "testsuite",
        {
            "name": "pytest",
            "tests": str(len(merged_cases)),
            "failures": str(outcome_counts["failure"]),
            "errors": str(outcome_counts["error"]),
            "skipped": str(outcome_counts["skipped"]),
            "time": f"{sum(float(case.attrib.get('time', '0')) for case in merged_elements):.3f}",
        },
    )
    suite.extend(merged_elements)
    root = ET.Element("testsuites", {"name": "pytest tests"})
    root.append(suite)
    args.merged.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(args.merged, encoding="utf-8", xml_declaration=True)

    inputs = [args.prefix, args.tail]
    report: dict[str, Any] = {
        "schema": "juncture-partitioned-junit-compare-v1",
        "candidate_reports": [
            {"path": str(path.resolve()), "sha256": sha256(path)} for path in inputs
        ],
        "candidate_unique_tests": len(merged_cases),
        "candidate_outcomes": dict(sorted(outcome_counts.items())),
        "incomplete_prefix_records_dropped": prefix_incomplete,
        "identical_overlapping_ids": sorted(duplicate_ids),
        "reference_report": {
            "path": str(args.reference.resolve()),
            "sha256": sha256(args.reference),
            "tests": len(reference_cases),
            "outcomes": dict(sorted(Counter(reference_cases.values()).items())),
        },
        "merged_candidate_report": {
            "path": str(args.merged.resolve()),
            "sha256": sha256(args.merged),
        },
        "missing_candidate_ids": missing,
        "extra_candidate_ids": extra,
        "outcome_mismatches": mismatches,
        "status": "pass" if not missing and not extra and not mismatches else "fail",
    }
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    args.receipt.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
