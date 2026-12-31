from __future__ import annotations

import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

from parity import stage
from parity.conformance import prepare_source
from parity.conformance_compare import (
    ConformanceMismatch,
    compare,
    expected_extended_cases,
    inventory_case,
    reconcile_callbacks,
    reconcile_capabilities,
)


def _candidate_root() -> Path:
    configured = os.environ.get("JUNCTURE_CANDIDATE_ROOT")
    if configured:
        return Path(configured)
    return stage._role_input(stage._read_manifest(), "candidate")[0]


def _candidate_types():
    root = _candidate_root()
    prepare_source(root, "candidate")
    from langgraph.checkpoint.base import BaseCheckpointSaver
    from langgraph.checkpoint.conformance.capabilities import DetectedCapabilities
    from langgraph.checkpoint.memory import InMemorySaver

    return BaseCheckpointSaver, DetectedCapabilities, InMemorySaver


def test_missing_callback_is_rejected() -> None:
    expected = Counter({("put", "test_put_returns_config"): 1})
    observed = Counter()
    with pytest.raises(ConformanceMismatch, match="missing="):
        reconcile_callbacks(expected, observed, "candidate")


def test_duplicate_callback_is_rejected() -> None:
    expected = Counter({("put", "test_put_returns_config"): 1})
    observed = Counter({("put", "test_put_returns_config"): 2})
    with pytest.raises(ConformanceMismatch, match="extra="):
        reconcile_callbacks(expected, observed, "candidate")


def test_missing_required_override_is_rejected() -> None:
    base, detector, saver_type = _candidate_types()
    expected = {item.value for item in detector.from_instance(saver_type()).detected}

    class MissingPutSaver(saver_type):
        aput = base.aput

    actual = {item.value for item in detector.from_instance(MissingPutSaver()).detected}
    with pytest.raises(ConformanceMismatch, match="missing={'put'}"):
        reconcile_capabilities(expected, actual, "removed required override")


def test_added_unsupported_override_is_rejected() -> None:
    _, detector, saver_type = _candidate_types()
    expected = {item.value for item in detector.from_instance(saver_type()).detected}

    class AddedCopyThreadSaver(saver_type):
        async def acopy_thread(self, source: str, target: str) -> None:
            return None

    actual = {
        item.value for item in detector.from_instance(AddedCopyThreadSaver()).detected
    }
    with pytest.raises(ConformanceMismatch, match="extra={'copy_thread'}"):
        reconcile_capabilities(expected, actual, "added unsupported override")


def test_extended_inventory_resolves_an_inherited_case() -> None:
    assert inventory_case("C178") == (
        "memory",
        "extended",
        "delete_for_runs",
        "test_delete_for_runs_single",
    )


def test_extended_all_records_product_baseline_without_claiming_a_pass(
    tmp_path: Path,
) -> None:
    root = _candidate_root()
    evidence = tmp_path / "extended-memory.json"

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "parity.conformance",
            "--candidate",
            str(root),
            "--backend",
            "memory",
            "--profile",
            "extended",
            "--all",
            "--output",
            str(evidence),
        ],
        check=False,
        cwd=Path(__file__).resolve().parents[2],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 1, result.stderr
    report = json.loads(evidence.read_text(encoding="utf-8"))
    assert report["case_count"] == 23
    assert report["baseline_probe_complete"] is True
    assert report["case_outcomes"] == {"inherited_unsupported": 22, "passed": 1}
    assert report["extended_profile_passed"] is False


def test_extended_baseline_comparison_never_counts_as_a_profile_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    candidate_root = tmp_path / "candidate"
    oracle_root = tmp_path / "oracle"
    candidate_root.mkdir()
    oracle_root.mkdir()
    reports = {
        "candidate": {
            "source_side": "candidate",
            "source_root": str(candidate_root),
            "source_commit": "candidate-commit",
            "source_tree": "candidate-tree",
        },
        "oracle": {
            "source_side": "oracle",
            "source_root": str(oracle_root),
            "source_commit": "oracle-commit",
            "source_tree": "oracle-tree",
        },
    }
    for report in reports.values():
        report.update(
            {
                "backend": "memory",
                "profile": "extended",
                "python": {"version": "3.12.16"},
                "backend_metadata": {"backend": "memory"},
                "module_origins": {"saver": "source-relative"},
                "id": "C178",
                "case": "delete_for_runs::test_delete_for_runs_single",
                "outcome": "inherited_unsupported",
                "exception_type": "NotImplementedError",
                "exception_message": "",
                "extended_profile_passed": False,
                "offline_network": {
                    "blocked_attempts": [],
                    "simulated_requests": [],
                },
            }
        )
    paths = {}
    for side, report in reports.items():
        path = tmp_path / f"{side}.json"
        path.write_text(json.dumps(report), encoding="utf-8")
        paths[side] = path

    monkeypatch.setattr(
        "parity.conformance_compare.source_is_current",
        lambda report, side: Path(report["source_root"]),
    )
    monkeypatch.setattr(
        "parity.conformance_compare.normalized_origins",
        lambda report, root: {"saver": "langgraph/checkpoint/memory.py"},
    )

    result = compare(paths["candidate"], paths["oracle"])

    assert result["baseline_outcomes_match"] is True
    assert result["extended_profile_passed"] is False

    reports["candidate"]["offline_network"]["blocked_attempts"] = [
        {"operation": "DNS lookup", "host": "example.invalid"}
    ]
    paths["candidate"].write_text(
        json.dumps(reports["candidate"]), encoding="utf-8"
    )
    with pytest.raises(ConformanceMismatch, match="blocked outbound access"):
        compare(paths["candidate"], paths["oracle"])


def test_extended_aggregate_reconciles_every_inventory_id(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    paths = {}
    expected = expected_extended_cases("memory")
    for side in ("candidate", "oracle"):
        root = tmp_path / side
        root.mkdir()
        report = {
            "source_side": side,
            "source_root": str(root),
            "source_commit": f"{side}-commit",
            "source_tree": f"{side}-tree",
            "backend": "memory",
            "profile": "extended",
            "python": {"version": "3.12.16"},
            "backend_metadata": {"backend": "memory"},
            "module_origins": {"saver": "source-relative"},
            "baseline_probe_complete": True,
            "extended_profile_passed": False,
            "cases": [
                {
                    "id": identifier,
                    "case": case,
                    "outcome": "inherited_unsupported",
                    "exception_type": "NotImplementedError",
                    "exception_message": "",
                }
                for identifier, case in expected.items()
            ],
        }
        path = tmp_path / f"{side}-aggregate.json"
        path.write_text(json.dumps(report), encoding="utf-8")
        paths[side] = path

    monkeypatch.setattr(
        "parity.conformance_compare.source_is_current",
        lambda report, side: Path(report["source_root"]),
    )
    monkeypatch.setattr(
        "parity.conformance_compare.normalized_origins",
        lambda report, root: {"saver": "langgraph/checkpoint/memory.py"},
    )

    result = compare(paths["candidate"], paths["oracle"])

    assert result["baseline_case_count"] == 23
    assert result["baseline_probe_complete"] is True
    assert result["baseline_outcomes_match"] is True
    assert result["extended_profile_passed"] is False
