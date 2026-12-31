"""Reconcile exact pytest inventory IDs with receipts and phase event logs."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable
from pathlib import Path
from typing import Any

if __package__:
    from . import stage
else:
    import stage

CONTROL_ROOT = Path(__file__).resolve().parents[1]
INVENTORY_FILE = CONTROL_ROOT / "Roadmap" / "inventory" / "pytest.tsv"
LANES = {"unit", "integration"}


class ReconcileError(RuntimeError):
    """The observed test receipts do not satisfy their inventory lane."""


def _lane(row: dict[str, Any]) -> str:
    return (
        "integration"
        if "integration" in str(row.get("marks", "")).split(",")
        else "unit"
    )


def expected_rows(library: str, python_version: str, lane: str) -> list[dict[str, str]]:
    """Load exact expected inventory rows for one library/version/lane."""

    try:
        inventory_library = stage.inventory_library(library)
    except stage.pair.PairError as error:
        raise ReconcileError(f"unsupported test library: {library!r}") from error
    if python_version not in {"3.11", "3.12", "3.13", "3.14"}:
        raise ReconcileError(f"unsupported Python version: {python_version!r}")
    if lane not in LANES:
        raise ReconcileError(f"unsupported test lane: {lane!r}")
    try:
        with INVENTORY_FILE.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            required = {"id", "lib", "node", "versions", "marks"}
            if reader.fieldnames is None or not required.issubset(reader.fieldnames):
                raise ReconcileError("pytest inventory is missing required columns")
            return [
                row
                for row in reader
                if row.get("lib") == inventory_library
                and python_version in row.get("versions", "").split(",")
                and _lane(row) == lane
            ]
    except OSError as error:
        raise ReconcileError(
            f"could not read pytest inventory: {INVENTORY_FILE}"
        ) from error


def _load_json(path: Path) -> dict[str, Any]:
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ReconcileError(f"could not read receipt {path}: {error}") from error
    if not isinstance(record, dict):
        raise ReconcileError(f"receipt is not a JSON object: {path}")
    return record


def _events(receipt: dict[str, Any]) -> list[dict[str, Any]]:
    report_value = receipt.get("report")
    if not isinstance(report_value, str) or not report_value:
        raise ReconcileError(
            f"{receipt.get('id', '<unknown>')} has no event report path"
        )
    report = Path(report_value)
    paths = [report]
    if report.suffix:
        paths.extend(sorted(report.parent.glob(f"{report.stem}.gw*{report.suffix}")))
    records: list[dict[str, Any]] = []
    for path in paths:
        if not path.is_file():
            continue
        try:
            with path.open(encoding="utf-8") as stream:
                for line_number, line in enumerate(stream, start=1):
                    if not line.strip():
                        continue
                    event = json.loads(line)
                    if not isinstance(event, dict):
                        raise ReconcileError(
                            f"non-object event in {path}:{line_number}"
                        )
                    if event.get("schema") != "juncture-pytest-event-v1":
                        raise ReconcileError(
                            f"wrong event schema in {path}:{line_number}"
                        )
                    records.append(event)
        except (OSError, json.JSONDecodeError) as error:
            raise ReconcileError(
                f"could not read event report {path}: {error}"
            ) from error
    return records


def _check_case(
    row: dict[str, Any],
    receipt: dict[str, Any],
    events: list[dict[str, Any]],
    python_version: str,
    lane: str,
    expected_workers: set[str],
) -> list[str]:
    case_id = str(row["id"])
    nodeid = str(row["node"])
    errors: list[str] = []
    for key, expected in (
        ("python", python_version),
        ("library", str(row["lib"])),
        ("lane", lane),
        ("nodeid", nodeid),
    ):
        if receipt.get(key) != expected:
            errors.append(
                f"{case_id} receipt {key}={receipt.get(key)!r}, expected {expected!r}"
            )

    collection_by_worker: Counter[str] = Counter()
    phases_by_attempt: dict[tuple[str, int], dict[str, str]] = defaultdict(dict)
    terminals: list[dict[str, Any]] = []
    sessions: list[dict[str, Any]] = []
    for event in events:
        event_node = str(event.get("nodeid", ""))
        phase = event.get("phase")
        worker = str(event.get("worker_id") or "master")
        if phase == "collection":
            if event_node == nodeid:
                collection_by_worker[worker] += 1
            elif event_node:
                errors.append(
                    f"{case_id} report contains unexpected collected node {event_node!r}"
                )
        elif phase == "session":
            sessions.append(event)
        elif event_node == nodeid and phase == "terminal":
            terminals.append(event)
        elif event_node == nodeid and phase in {"setup", "call", "teardown"}:
            try:
                attempt = int(event.get("attempt", 1))
            except (TypeError, ValueError):
                errors.append(f"{case_id} has a non-integer attempt number")
                continue
            phases_by_attempt[(worker, attempt)][str(phase)] = str(event.get("outcome"))
        elif event_node and phase not in {"deselection", "collection"}:
            errors.append(
                f"{case_id} report contains unexpected event for {event_node!r}"
            )

    if not collection_by_worker:
        errors.append(f"{case_id} has no collected item record")
    for worker, count in collection_by_worker.items():
        if count != 1:
            errors.append(
                f"{case_id} has {count} collection records for worker {worker}"
            )
    observed_workers = set(collection_by_worker)
    missing_workers = expected_workers - observed_workers
    if missing_workers:
        errors.append(
            f"{case_id} has incomplete worker collection logs: {sorted(missing_workers)}"
        )

    if (
        len(sessions) != 1
        or sessions[0].get("status") != "passed"
        or sessions[0].get("exit_status") != 0
    ):
        errors.append(f"{case_id} is missing one successful pytest session record")
    if not terminals:
        errors.append(f"{case_id} has no terminal test outcome")
    terminal_keys: Counter[tuple[str, int]] = Counter()
    for terminal in terminals:
        try:
            attempt = int(terminal.get("attempt", 1))
        except (TypeError, ValueError):
            errors.append(f"{case_id} has a non-integer terminal attempt")
            continue
        key = (str(terminal.get("worker_id") or "master"), attempt)
        terminal_keys[key] += 1
        if terminal.get("status") == "failed":
            errors.append(
                f"{case_id} failed on attempt {attempt}; a later retry cannot erase it"
            )
        if terminal.get("status") not in {"passed", "skipped"}:
            errors.append(
                f"{case_id} has invalid terminal status {terminal.get('status')!r}"
            )
    for key, count in terminal_keys.items():
        if count != 1:
            errors.append(f"{case_id} has duplicate terminal report for {key}")

    for terminal in terminals:
        worker = str(terminal.get("worker_id") or "master")
        try:
            attempt = int(terminal.get("attempt", 1))
        except (TypeError, ValueError):
            continue
        phases = phases_by_attempt.get((worker, attempt), {})
        terminal_status = terminal.get("status")
        if terminal_status == "passed" and any(
            phases.get(phase) != "passed" for phase in ("setup", "call", "teardown")
        ):
            errors.append(
                f"{case_id} passed without successful setup, call and teardown"
            )
        if terminal_status == "skipped" and "skipped" not in phases.values():
            errors.append(f"{case_id} was marked skipped without a skipped phase")

    expected_terminal_count = receipt.get("terminal_records")
    if expected_terminal_count != len(terminals):
        errors.append(
            f"{case_id} receipt says {expected_terminal_count!r} terminal records, observed {len(terminals)}"
        )
    receipt_status = receipt.get("status")
    terminal_statuses = [event.get("status") for event in terminals]
    if receipt_status == "pass" and terminal_statuses != ["passed"]:
        errors.append(
            f"{case_id} receipt says pass but terminal outcomes are {terminal_statuses}"
        )
    elif receipt_status == "upstream-skip" and terminal_statuses != ["skipped"]:
        errors.append(
            f"{case_id} receipt says upstream-skip but terminal outcomes are {terminal_statuses}"
        )
    elif receipt_status not in {"pass", "upstream-skip"}:
        errors.append(f"{case_id} receipt has non-accepting status {receipt_status!r}")
    if receipt.get("collection_matches") != sum(collection_by_worker.values()):
        errors.append(
            f"{case_id} receipt collection count does not match its event logs"
        )
    return errors


def reconcile(
    expected: Iterable[dict[str, Any]],
    receipts: Iterable[dict[str, Any]],
    *,
    python_version: str,
    lane: str,
    expected_workers: set[str] | None = None,
) -> dict[str, Any]:
    """Require exact expected and observed ID multisets and complete test phases."""

    expected_rows = list(expected)
    observed_receipts = list(receipts)
    errors: list[str] = []
    expected_ids = [str(row.get("id", "")) for row in expected_rows]
    if any(not identifier for identifier in expected_ids):
        raise ReconcileError("expected inventory row has no ID")
    duplicate_expected = sorted(
        identifier for identifier, count in Counter(expected_ids).items() if count > 1
    )
    if duplicate_expected:
        errors.append(f"duplicate expected inventory IDs: {duplicate_expected}")
    expected_by_id = {str(row["id"]): row for row in expected_rows}
    observed_ids = [str(receipt.get("id", "")) for receipt in observed_receipts]
    counts = Counter(observed_ids)
    duplicates = sorted(identifier for identifier, count in counts.items() if count > 1)
    if duplicates:
        errors.append(f"duplicate receipt IDs: {duplicates}")
    unknown = sorted(set(observed_ids) - set(expected_by_id))
    if unknown:
        errors.append(f"unknown receipt IDs: {unknown}")
    missing = sorted(set(expected_by_id) - set(observed_ids))
    if missing:
        errors.append(f"missing expected IDs: {missing}")

    workers = expected_workers or set()
    for receipt in observed_receipts:
        identifier = str(receipt.get("id", ""))
        row = expected_by_id.get(identifier)
        if row is None:
            continue
        try:
            events = _events(receipt)
        except ReconcileError as error:
            errors.append(str(error))
            continue
        errors.extend(_check_case(row, receipt, events, python_version, lane, workers))

    summary = {
        "schema": "juncture-reconciliation-v1",
        "lane": lane,
        "python": python_version,
        "expected": len(expected_rows),
        "observed": len(observed_receipts),
        "unique_observed": len(set(observed_ids)),
        "passed": sum(receipt.get("status") == "pass" for receipt in observed_receipts),
        "skipped": sum(
            receipt.get("status") == "upstream-skip" for receipt in observed_receipts
        ),
        "errors": errors,
        "status": "pass" if not errors else "fail",
    }
    if errors:
        raise ReconcileError("; ".join(errors))
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", choices=stage.INVENTORY_LIBRARIES, required=True)
    parser.add_argument(
        "--python", choices=("3.11", "3.12", "3.13", "3.14"), required=True
    )
    parser.add_argument("--lane", choices=sorted(LANES), required=True)
    parser.add_argument("--receipt", action="append", type=Path, required=True)
    parser.add_argument("--worker", action="append", default=[])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        rows = expected_rows(args.library, args.python, args.lane)
        receipts = [_load_json(path) for path in args.receipt]
        summary = reconcile(
            rows,
            receipts,
            python_version=args.python,
            lane=args.lane,
            expected_workers=set(args.worker),
        )
    except (OSError, ReconcileError) as error:
        print(f"reconciliation failed: {error}", file=sys.stderr)
        return 2
    output = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
