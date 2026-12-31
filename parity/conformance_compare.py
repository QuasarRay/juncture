"""Compare separate oracle and candidate conformance evidence."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ORACLE_COMMIT = "2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26"


class ConformanceMismatch(RuntimeError):
    """The two conformance runs do not describe the same product contract."""


def load_report(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ConformanceMismatch(f"cannot read report {path}: {error}") from error
    if not isinstance(value, dict):
        raise ConformanceMismatch(f"report must contain a JSON object: {path}")
    return value


def expected_cases(backend: str) -> Counter[tuple[str, str]]:
    path = ROOT / "Roadmap" / "inventory" / "other.tsv"
    with path.open(encoding="utf-8", newline="") as stream:
        rows = csv.DictReader(stream, delimiter="\t")
        result = Counter()
        for row in rows:
            if (
                row["track"] == "07"
                and row["lane"] == backend
                and row["check"].startswith("Product callback.")
            ):
                capability, separator, name = row["case"].partition("::")
                if not separator:
                    raise ConformanceMismatch(f"invalid C row: {row['id']}")
                result[capability, name] += 1
    if not result:
        raise ConformanceMismatch(f"no product callback rows for backend {backend}")
    return result


def inventory_case(identifier: str) -> tuple[str, str, str, str]:
    path = ROOT / "Roadmap" / "inventory" / "other.tsv"
    with path.open(encoding="utf-8", newline="") as stream:
        rows = [
            row
            for row in csv.DictReader(stream, delimiter="\t")
            if row["id"] == identifier
        ]
    if len(rows) != 1 or not identifier.startswith("C"):
        raise ConformanceMismatch(f"unknown conformance ID: {identifier}")
    row = rows[0]
    capability, separator, name = row["case"].partition("::")
    if not separator or row["track"] != "07":
        raise ConformanceMismatch(f"invalid conformance inventory row: {identifier}")
    profile = "product" if row["check"].startswith("Product callback.") else "extended"
    return row["lane"], profile, capability, name


def expected_extended_cases(backend: str) -> dict[str, str]:
    path = ROOT / "Roadmap" / "inventory" / "other.tsv"
    with path.open(encoding="utf-8", newline="") as stream:
        rows = csv.DictReader(stream, delimiter="\t")
        result = {}
        for row in rows:
            if (
                row["track"] != "07"
                or row["lane"] != backend
                or row["check"].startswith("Product callback.")
            ):
                continue
            result[row["id"]] = row["case"]
    if not result:
        raise ConformanceMismatch(f"no extended conformance rows for {backend}")
    return result


def observed_cases(report: dict[str, Any]) -> Counter[tuple[str, str]]:
    events = report.get("events")
    if not isinstance(events, list):
        raise ConformanceMismatch("conformance report has no event list")
    result: Counter[tuple[str, str]] = Counter()
    for event in events:
        if not isinstance(event, dict) or event.get("event") != "test_result":
            continue
        if event.get("passed") is not True:
            raise ConformanceMismatch(
                f"case failed: {event.get('capability')}::{event.get('test')}"
            )
        result[event["capability"], event["test"]] += 1
    return result


def reconcile_callbacks(
    expected: Counter[tuple[str, str]],
    observed: Counter[tuple[str, str]],
    side: str,
) -> None:
    if observed != expected:
        raise ConformanceMismatch(
            f"{side} callback inventory mismatch: missing={expected - observed}, "
            f"extra={observed - expected}"
        )


def reconcile_capabilities(
    expected: set[str], observed: set[str], context: str
) -> None:
    if observed != expected:
        raise ConformanceMismatch(
            f"{context} capability mismatch: missing={expected - observed}, "
            f"extra={observed - expected}"
        )


def source_is_current(report: dict[str, Any], side: str) -> Path:
    if report.get("source_side") != side:
        raise ConformanceMismatch(f"expected {side} report")
    root = Path(report["source_root"]).resolve()
    actual_commit = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    actual_tree = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD^{tree}"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if actual_commit.returncode or actual_tree.returncode:
        raise ConformanceMismatch(f"cannot verify {side} source identity: {root}")
    if actual_commit.stdout.strip() != report.get("source_commit"):
        raise ConformanceMismatch(f"{side} commit changed since report creation")
    if actual_tree.stdout.strip() != report.get("source_tree"):
        raise ConformanceMismatch(f"{side} tree changed since report creation")
    if side == "oracle" and report.get("source_commit") != ORACLE_COMMIT:
        raise ConformanceMismatch(
            "oracle report is not from the pinned LangGraph commit"
        )
    return root


def normalized_origins(report: dict[str, Any], root: Path) -> dict[str, str]:
    origins = report.get("module_origins")
    if not isinstance(origins, dict) or not origins:
        raise ConformanceMismatch("report has no module-origin evidence")
    normalized = {}
    for name, value in origins.items():
        path = Path(value).resolve()
        try:
            normalized[name] = path.relative_to(root).as_posix()
        except ValueError as error:
            raise ConformanceMismatch(
                f"module origin escapes {root}: {name}={path}"
            ) from error
    return normalized


def compare(candidate_path: Path, oracle_path: Path) -> dict[str, Any]:
    candidate = load_report(candidate_path)
    oracle = load_report(oracle_path)
    backend = candidate.get("backend")
    if not isinstance(backend, str) or oracle.get("backend") != backend:
        raise ConformanceMismatch("candidate and oracle backends differ")
    if candidate.get("profile") != oracle.get("profile"):
        raise ConformanceMismatch("candidate and oracle profiles differ")
    if candidate.get("python", {}).get("version") != oracle.get("python", {}).get(
        "version"
    ):
        raise ConformanceMismatch("candidate and oracle Python versions differ")

    candidate_root = source_is_current(candidate, "candidate")
    oracle_root = source_is_current(oracle, "oracle")
    candidate_network = candidate.get("offline_network")
    oracle_network = oracle.get("offline_network")
    if candidate_network is not None or oracle_network is not None:
        if not isinstance(candidate_network, dict) or not isinstance(
            oracle_network, dict
        ):
            raise ConformanceMismatch("both reports need offline network evidence")
        if candidate_network.get("blocked_attempts") != []:
            raise ConformanceMismatch("candidate report records blocked outbound access")
        if oracle_network.get("blocked_attempts") != []:
            raise ConformanceMismatch("oracle report records blocked outbound access")
        if candidate_network != oracle_network:
            raise ConformanceMismatch("candidate and oracle offline network evidence differs")
    candidate_origins = normalized_origins(candidate, candidate_root)
    oracle_origins = normalized_origins(oracle, oracle_root)
    if candidate_origins != oracle_origins:
        raise ConformanceMismatch("candidate and oracle module owners differ")
    if candidate.get("backend_metadata") != oracle.get("backend_metadata"):
        raise ConformanceMismatch("candidate and oracle backend metadata differ")
    if candidate.get("profile") == "extended":
        expected = expected_extended_cases(backend)
        if "cases" in candidate or "cases" in oracle:
            candidate_cases = candidate.get("cases")
            oracle_cases = oracle.get("cases")
            if not isinstance(candidate_cases, list) or not isinstance(
                oracle_cases, list
            ):
                raise ConformanceMismatch("both extended reports need a case list")
            candidate_by_id = {item.get("id"): item for item in candidate_cases}
            oracle_by_id = {item.get("id"): item for item in oracle_cases}
            if (
                len(candidate_by_id) != len(candidate_cases)
                or len(oracle_by_id) != len(oracle_cases)
                or set(candidate_by_id) != set(expected)
                or set(oracle_by_id) != set(expected)
            ):
                raise ConformanceMismatch("extended case inventory is incomplete")
            for identifier, expected_case in expected.items():
                left = candidate_by_id[identifier]
                right = oracle_by_id[identifier]
                if (
                    left.get("case") != expected_case
                    or right.get("case") != expected_case
                ):
                    raise ConformanceMismatch(
                        f"{identifier} resolved to a different case"
                    )
                for field in ("outcome", "exception_type", "exception_message"):
                    if left.get(field) != right.get(field):
                        raise ConformanceMismatch(f"{identifier} {field} differs")
            if candidate.get("baseline_probe_complete") != oracle.get(
                "baseline_probe_complete"
            ):
                raise ConformanceMismatch("aggregate baseline probe status differs")
            identifier = None
            expected_case = None
            baseline_outcomes_match = True
        else:
            identifier = candidate.get("id")
            if identifier != oracle.get("id") or not isinstance(identifier, str):
                raise ConformanceMismatch("candidate and oracle extended IDs differ")
            case_backend, profile, capability, name = inventory_case(identifier)
            if case_backend != backend or profile != "extended":
                raise ConformanceMismatch(f"{identifier} is not an extended row")
            expected_case = f"{capability}::{name}"
            if (
                candidate.get("case") != expected_case
                or oracle.get("case") != expected_case
            ):
                raise ConformanceMismatch(f"{identifier} resolved to a different case")
            if candidate.get("outcome") != oracle.get("outcome"):
                raise ConformanceMismatch(f"{identifier} baseline outcomes differ")
            for field in ("exception_type", "exception_message"):
                if candidate.get(field) != oracle.get(field):
                    raise ConformanceMismatch(f"{identifier} {field} differs")
            baseline_outcomes_match = True
        if (
            candidate.get("extended_profile_passed") is not False
            or oracle.get("extended_profile_passed") is not False
        ):
            raise ConformanceMismatch(
                "an inherited-baseline probe cannot count as an extended profile pass"
            )
        return {
            "backend": backend,
            "profile": "extended",
            "id": identifier,
            "case": expected_case,
            "baseline_case_count": len(expected) if identifier is None else 1,
            "baseline_probe_complete": candidate.get("baseline_probe_complete"),
            "baseline_outcomes_match": baseline_outcomes_match,
            "extended_profile_passed": False,
            "candidate_commit": candidate["source_commit"],
            "oracle_commit": oracle["source_commit"],
            "candidate_report_sha256": hashlib.sha256(
                candidate_path.read_bytes()
            ).hexdigest(),
            "oracle_report_sha256": hashlib.sha256(
                oracle_path.read_bytes()
            ).hexdigest(),
        }
    if candidate.get("profile") != "product":
        raise ConformanceMismatch(f"unknown profile: {candidate.get('profile')}")
    candidate_report = candidate.get("report")
    oracle_report = oracle.get("report")
    if not isinstance(candidate_report, dict) or not isinstance(oracle_report, dict):
        raise ConformanceMismatch("conformance report is missing")
    candidate_results = candidate_report.get("results", {})
    oracle_results = oracle_report.get("results", {})
    candidate_detected = {
        name for name, result in candidate_results.items() if result.get("detected")
    }
    oracle_detected = {
        name for name, result in oracle_results.items() if result.get("detected")
    }
    reconcile_capabilities(oracle_detected, candidate_detected, "candidate vs oracle")
    if candidate_report != oracle_report:
        raise ConformanceMismatch("capability detection or conformance results differ")
    if candidate.get("events") != oracle.get("events"):
        raise ConformanceMismatch("ProgressCallbacks differ")

    expected = expected_cases(backend)
    candidate_cases = observed_cases(candidate)
    oracle_cases = observed_cases(oracle)
    reconcile_callbacks(expected, candidate_cases, "candidate")
    reconcile_callbacks(expected, oracle_cases, "oracle")

    return {
        "backend": backend,
        "profile": "product",
        "callback_count": sum(expected.values()),
        "callbacks_reconciled": True,
        "capabilities_and_events_match": True,
        "backend_metadata": candidate["backend_metadata"],
        "source_paths_match": True,
        "candidate_commit": candidate["source_commit"],
        "oracle_commit": oracle["source_commit"],
        "candidate_report_sha256": hashlib.sha256(
            candidate_path.read_bytes()
        ).hexdigest(),
        "oracle_report_sha256": hashlib.sha256(oracle_path.read_bytes()).hexdigest(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--oracle", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = compare(args.candidate, args.oracle)
    except (ConformanceMismatch, OSError) as error:
        print(f"conformance comparison failed: {error}", file=sys.stderr)
        return 2
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.resolve().write_text(rendered, encoding="utf-8")
        summary = {
            "evidence": str(args.output.resolve()),
            "sha256": hashlib.sha256(rendered.encode()).hexdigest(),
            "backend": result["backend"],
            "profile": result["profile"],
        }
        if "callback_count" in result:
            summary["callback_count"] = result["callback_count"]
        if "case" in result:
            summary["case"] = result["case"]
        print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
