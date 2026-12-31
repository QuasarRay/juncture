"""Compare complete JUnit reports by exact test ID and terminal outcome."""

from __future__ import annotations

import argparse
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


def read_report(path: Path) -> dict[str, Any]:
    """Read a JUnit report and reject incomplete or ambiguous inventories."""
    root = ET.parse(path).getroot()
    cases: dict[str, str] = {}
    outcomes: Counter[str] = Counter()
    for case in root.iter("testcase"):
        classname = case.attrib.get("classname", "")
        name = case.attrib.get("name", "")
        if not name:
            raise ValueError(f"{path}: testcase has no classname or name")
        terminal = [
            child.tag for child in case if child.tag in {"failure", "error", "skipped"}
        ]
        if len(terminal) > 1:
            raise ValueError(
                f"{path}: multiple terminal outcomes for testcase {name}"
            )
        outcome = terminal[0] if terminal else "passed"
        if classname:
            identifier = f"{classname}::{name}"
        elif outcome == "skipped":
            # Pytest emits a module-level skip as a testcase with an empty
            # classname and the module name in `name`.
            identifier = f"@module::{name}"
        else:
            raise ValueError(f"{path}: testcase has no classname or name")
        if identifier in cases:
            raise ValueError(f"{path}: duplicate test ID {identifier}")
        cases[identifier] = outcome
        outcomes[outcome] += 1

    if not cases:
        raise ValueError(f"{path}: report contains no testcase nodes")
    suites = list(root.iter("testsuite"))

    def declared_total(attribute: str) -> int | None:
        if attribute in root.attrib:
            return int(root.attrib[attribute])
        suite_values = [
            int(suite.attrib[attribute])
            for suite in suites
            if attribute in suite.attrib
        ]
        return sum(suite_values) if suite_values else None

    for attribute, outcome in (
        ("failures", "failure"),
        ("errors", "error"),
        ("skipped", "skipped"),
    ):
        declared = declared_total(attribute)
        if declared is not None and declared != outcomes[outcome]:
            raise ValueError(
                f"{path}: declared {attribute}={declared} but found {outcomes[outcome]}"
            )
    declared_tests = declared_total("tests")
    if declared_tests is not None and declared_tests != len(cases):
        raise ValueError(
            f"{path}: declared tests={declared_tests} but found {len(cases)}"
        )
    return {
        "path": str(path.resolve()),
        "sha256": sha256(path),
        "tests": len(cases),
        "outcomes": dict(sorted(outcomes.items())),
        "cases": cases,
    }


def compare(candidate_path: Path, reference_path: Path) -> dict[str, Any]:
    candidate = read_report(candidate_path)
    reference = read_report(reference_path)
    candidate_ids = set(candidate["cases"])
    reference_ids = set(reference["cases"])
    missing = sorted(reference_ids - candidate_ids)
    extra = sorted(candidate_ids - reference_ids)
    outcome_mismatches = [
        {
            "id": identifier,
            "candidate": candidate["cases"][identifier],
            "reference": reference["cases"][identifier],
        }
        for identifier in sorted(candidate_ids & reference_ids)
        if candidate["cases"][identifier] != reference["cases"][identifier]
    ]
    passed = not missing and not extra and not outcome_mismatches
    return {
        "status": "pass" if passed else "fail",
        "candidate": {key: value for key, value in candidate.items() if key != "cases"},
        "reference": {key: value for key, value in reference.items() if key != "cases"},
        "missing_candidate_ids": missing,
        "extra_candidate_ids": extra,
        "outcome_mismatches": outcome_mismatches,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = compare(args.candidate, args.reference)
    except (OSError, ET.ParseError, ValueError) as error:
        result = {"status": "invalid", "error": str(error)}
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
