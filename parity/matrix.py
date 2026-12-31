"""Run a complete library/interpreter/lane as exact per-file pytest jobs."""

from __future__ import annotations

import argparse
import json
import re
import sys
import uuid
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

if __package__:
    from . import reconcile, run, stage
else:
    import reconcile
    import run
    import stage


class MatrixError(RuntimeError):
    """The selected suite matrix cannot be reconciled safely."""


def _expected_provenance() -> dict[str, str]:
    manifest_path = run.CONTROL_ROOT / "parity" / "pins.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise MatrixError(f"could not read source pins: {manifest_path}") from error
    result: dict[str, str] = {}
    for role, prefix in (
        ("reference", "source"),
        ("candidate", "candidate"),
        ("native", "native"),
        ("control", "control"),
    ):
        record = manifest.get(role)
        if not isinstance(record, dict):
            raise MatrixError(f"source pin has no {role!r} role")
        revision = record.get("revision")
        tree = record.get("tree")
        if not isinstance(revision, str) or not isinstance(tree, str):
            raise MatrixError(f"source pin has malformed {role!r} provenance")
        result[f"{prefix}_sha"] = revision
        result[f"{prefix}_tree"] = tree
    return result


def _reusable_receipt(
    artifact_root: Path,
    library: str,
    side: str,
    python_version: str,
    lane: str,
    file_path: str,
    rows: list[dict[str, Any]],
    offline: bool,
    provenance: dict[str, str],
) -> Path | None:
    """Find a complete receipt for this exact pinned file assignment."""

    safe_file = re.sub(r"[^A-Za-z0-9._-]+", "_", file_path)
    side_name = run.SIDES.get(side, side)
    pattern = (
        f"FILE-{library}-{safe_file}-{side_name}-py"
        f"{python_version.replace('.', '')}-*.json"
    )
    expected_ids = {str(row["id"]) for row in rows}
    expected_nodes = {str(row["node"]) for row in rows}
    candidates = (
        item
        for item in artifact_root.glob(pattern)
        if not item.name.endswith(".offline-network.json") and not item.is_symlink()
    )
    for path in sorted(candidates, key=lambda item: item.stat().st_mtime_ns, reverse=True):
        try:
            receipt = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(receipt, dict):
                continue
            if any(
                receipt.get(field) != expected
                for field, expected in (
                    ("schema", "juncture-pytest-file-run-v1"),
                    ("library", library),
                    ("side", side_name),
                    ("python", python_version),
                    ("lane", lane),
                    ("file", file_path),
                    ("offline", offline),
                )
            ):
                continue
            if receipt.get("status") not in {"pass", "upstream-skip"}:
                continue
            if any(receipt.get(field) != value for field, value in provenance.items()):
                continue
            receipt_ids = receipt.get("expected_ids")
            receipt_expected = receipt.get("expected_nodes")
            observed = receipt.get("observed_nodes")
            if not all(isinstance(value, list) for value in (receipt_ids, receipt_expected, observed)):
                continue
            if (
                len(receipt_ids) != len(expected_ids)
                or set(receipt_ids) != expected_ids
                or len(receipt_expected) != len(expected_nodes)
                or set(receipt_expected) != expected_nodes
                or len(observed) != len(expected_nodes)
                or set(observed) != expected_nodes
            ):
                continue
            if receipt.get("terminal_records") != len(expected_nodes):
                continue
            if any(
                receipt.get(field) != []
                for field in (
                    "missing_nodes",
                    "unexpected_nodes",
                    "duplicate_nodes",
                    "unexpected_terminal_nodes",
                )
            ):
                continue
            statuses = receipt.get("terminal_statuses")
            if not isinstance(statuses, dict) or set(statuses) != expected_nodes:
                continue
            if any(status not in {"passed", "skipped"} for status in statuses.values()):
                continue
            if offline:
                raw_report = receipt.get("offline_network_report")
                if not isinstance(raw_report, str) or not raw_report:
                    continue
                report_path = Path(raw_report)
                if report_path.is_symlink() or not report_path.is_file():
                    continue
                report = json.loads(report_path.read_text(encoding="utf-8"))
                if (
                    report.get("schema") != "juncture-offline-network-v1"
                    or report.get("status") != "pass"
                    or report.get("blocked_attempts") != []
                ):
                    continue
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            continue
        return path
    return None


def run_matrix(
    library: str,
    side: str,
    python_version: str,
    lane: str,
    environment: Path,
    *,
    artifacts: Path | None = None,
    work_root: Path | None = None,
    offline: bool = False,
    resume: bool = False,
) -> dict[str, Any]:
    """Run each inventoried file once and reconcile the requested matrix lane."""

    rows = reconcile.expected_rows(library, python_version, lane)
    if not rows:
        raise MatrixError(f"no inventory rows for {library}/{python_version}/{lane}")
    expected_ids = [str(row.get("id", "")) for row in rows]
    expected_nodes = [str(row.get("node", "")) for row in rows]
    duplicate_ids = sorted(
        identifier
        for identifier, count in Counter(expected_ids).items()
        if not identifier or count > 1
    )
    duplicate_nodes = sorted(
        nodeid
        for nodeid, count in Counter(expected_nodes).items()
        if not nodeid or count > 1
    )
    if duplicate_ids or duplicate_nodes:
        raise MatrixError(
            f"inventory has duplicate or empty IDs/nodes: IDs={duplicate_ids}, nodes={duplicate_nodes}"
        )

    files: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        nodeid = str(row["node"])
        file_path = nodeid.split("::", 1)[0]
        files.setdefault(file_path, []).append(row)

    roots = run._pinned_roots()
    artifact_root = run._outside_sources(
        artifacts or run.DEFAULT_ARTIFACT_ROOT, "artifact", roots
    )
    workspace_root = run._outside_sources(
        work_root or run.DEFAULT_WORK_ROOT, "work", roots
    )
    artifact_root.mkdir(parents=True, exist_ok=True)
    started = datetime.now(UTC).isoformat()
    file_results: list[dict[str, Any]] = []
    observed_nodes: list[str] = []
    provenance = _expected_provenance() if resume else {}
    for file_path in sorted(files):
        if resume:
            reusable = _reusable_receipt(
                artifact_root,
                library,
                side,
                python_version,
                lane,
                file_path,
                files[file_path],
                offline,
                provenance,
            )
            if reusable is not None:
                receipt_data = json.loads(reusable.read_text(encoding="utf-8"))
                statuses = receipt_data["terminal_statuses"]
                observed = [str(node) for node in receipt_data["observed_nodes"]]
                observed_nodes.extend(observed)
                file_results.append(
                    {
                        "file": file_path,
                        "expected": len(files[file_path]),
                        "observed": len(observed),
                        "skipped": sum(
                            status == "skipped" for status in statuses.values()
                        ),
                        "status": receipt_data["status"],
                        "receipt": str(reusable),
                        "resumed": True,
                    }
                )
                continue
        try:
            receipt = run.run_file(
                library,
                file_path,
                side,
                python_version,
                environment,
                lane=lane,
                artifacts=artifact_root,
                work_root=workspace_root,
                offline=offline,
            )
        except (OSError, run.RunError, stage.pair.PairError) as error:
            file_results.append(
                {
                    "file": file_path,
                    "expected": len(files[file_path]),
                    "observed": 0,
                    "status": "fail",
                    "error": str(error),
                }
            )
            continue
        observed_nodes.extend(str(node) for node in receipt["observed_nodes"])
        file_results.append(
            {
                "file": file_path,
                "expected": len(files[file_path]),
                "observed": len(receipt["observed_nodes"]),
                "skipped": receipt["skipped"],
                "status": receipt["status"],
                "receipt": receipt["receipt"],
                "resumed": False,
            }
        )

    expected_set = set(expected_nodes)
    observed_counts = Counter(observed_nodes)
    observed_set = set(observed_nodes)
    missing_nodes = sorted(expected_set - observed_set)
    unexpected_nodes = sorted(observed_set - expected_set)
    duplicate_observed_nodes = sorted(
        nodeid for nodeid, count in observed_counts.items() if count > 1
    )
    failed_files = [
        item["file"]
        for item in file_results
        if item["status"] not in {"pass", "upstream-skip"}
    ]
    errors = []
    if failed_files:
        errors.append(f"files did not pass: {failed_files}")
    if missing_nodes:
        errors.append(f"missing expected nodes: {missing_nodes}")
    if unexpected_nodes:
        errors.append(f"unexpected observed nodes: {unexpected_nodes}")
    if duplicate_observed_nodes:
        errors.append(f"duplicate observed nodes: {duplicate_observed_nodes}")

    summary = {
        "schema": "juncture-pytest-matrix-run-v1",
        "library": library,
        "side": run.SIDES.get(side, side),
        "requested_side": side,
        "python": python_version,
        "lane": lane,
        "offline": offline,
        "environment": str(Path(environment).resolve(strict=False)),
        "expected_ids": len(expected_ids),
        "observed_nodes": len(observed_nodes),
        "passed_files": sum(item["status"] == "pass" for item in file_results),
        "upstream_skip_files": sum(
            item["status"] == "upstream-skip" for item in file_results
        ),
        "failed_files": failed_files,
        "missing_nodes": missing_nodes,
        "unexpected_nodes": unexpected_nodes,
        "duplicate_observed_nodes": duplicate_observed_nodes,
        "files": file_results,
        "resumed_files": sum(bool(item.get("resumed")) for item in file_results),
        "errors": errors,
        "started_at": started,
        "finished_at": datetime.now(UTC).isoformat(),
        "status": "pass" if not errors else "fail",
    }
    token = uuid.uuid4().hex
    summary_path = artifact_root / (
        f"MATRIX-{library}-{run.SIDES.get(side, side)}-py"
        f"{python_version.replace('.', '')}-{lane}-{token}.json"
    )
    summary["receipt"] = str(summary_path)
    temporary_path = summary_path.with_name(summary_path.name + ".tmp")
    temporary_path.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    temporary_path.replace(summary_path)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", choices=stage.INVENTORY_LIBRARIES, required=True)
    parser.add_argument("--side", choices=sorted(run.SIDES), required=True)
    parser.add_argument("--python", choices=sorted(run.VERSIONS), required=True)
    parser.add_argument("--lane", choices=("unit", "integration"), required=True)
    parser.add_argument("--environment", type=Path, required=True)
    parser.add_argument("--artifacts", type=Path, default=run.DEFAULT_ARTIFACT_ROOT)
    parser.add_argument("--work-root", type=Path, default=run.DEFAULT_WORK_ROOT)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="block outbound sockets and simulate the five pinned template HEAD checks",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="reuse only complete successful receipts from the same pinned matrix",
    )
    args = parser.parse_args(argv)
    try:
        summary = run_matrix(
            args.library,
            args.side,
            args.python,
            args.lane,
            args.environment,
            artifacts=args.artifacts,
            work_root=args.work_root,
            offline=args.offline,
            resume=args.resume,
        )
    except (OSError, MatrixError, reconcile.ReconcileError) as error:
        print(f"parity matrix error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if summary["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
