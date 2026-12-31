from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from parity.junit_compare import compare, read_report


def write_report(path: Path, cases: list[tuple[str, str, str]]) -> Path:
    root = ET.Element("testsuites")
    suite = ET.SubElement(root, "testsuite")
    for classname, name, outcome in cases:
        case = ET.SubElement(suite, "testcase", classname=classname, name=name)
        if outcome != "passed":
            ET.SubElement(case, outcome)
    counts = {"failure": 0, "error": 0, "skipped": 0, "passed": 0}
    for _, _, outcome in cases:
        counts[outcome] += 1
    suite.attrib.update(
        tests=str(len(cases)),
        failures=str(counts["failure"]),
        errors=str(counts["error"]),
        skipped=str(counts["skipped"]),
    )
    root.attrib.update(suite.attrib)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)
    return path


def test_compare_matches_exact_ids_and_outcomes(tmp_path: Path) -> None:
    cases = [
        ("tests.test_api", "test_ok", "passed"),
        ("tests.test_api", "test_skip", "skipped"),
    ]
    result = compare(
        write_report(tmp_path / "candidate.xml", cases),
        write_report(tmp_path / "reference.xml", cases),
    )

    assert result["status"] == "pass"
    assert result["candidate"]["tests"] == 2
    assert result["candidate"]["outcomes"] == {"passed": 1, "skipped": 1}


def test_compare_reports_missing_extra_and_outcome_differences(tmp_path: Path) -> None:
    candidate = write_report(
        tmp_path / "candidate.xml",
        [
            ("tests.test_api", "test_same", "failure"),
            ("tests.test_api", "test_extra", "passed"),
        ],
    )
    reference = write_report(
        tmp_path / "reference.xml",
        [
            ("tests.test_api", "test_same", "passed"),
            ("tests.test_api", "test_missing", "passed"),
        ],
    )

    result = compare(candidate, reference)

    assert result["status"] == "fail"
    assert result["missing_candidate_ids"] == ["tests.test_api::test_missing"]
    assert result["extra_candidate_ids"] == ["tests.test_api::test_extra"]
    assert result["outcome_mismatches"] == [
        {
            "id": "tests.test_api::test_same",
            "candidate": "failure",
            "reference": "passed",
        }
    ]


def test_read_report_rejects_duplicate_ids(tmp_path: Path) -> None:
    report = write_report(
        tmp_path / "duplicate.xml",
        [
            ("tests.test_api", "test_same", "passed"),
            ("tests.test_api", "test_same", "passed"),
        ],
    )

    with pytest.raises(ValueError, match="duplicate test ID"):
        read_report(report)


def test_read_report_accepts_pytest_module_level_skip(tmp_path: Path) -> None:
    report = write_report(
        tmp_path / "module-skip.xml",
        [("", "tests.test_remote_graph", "skipped")],
    )

    result = read_report(report)

    assert result["cases"] == {"@module::tests.test_remote_graph": "skipped"}


def test_read_report_rejects_classless_non_skip(tmp_path: Path) -> None:
    report = write_report(
        tmp_path / "classless-pass.xml",
        [("", "test_sample", "passed")],
    )

    with pytest.raises(ValueError, match="testcase has no classname or name"):
        read_report(report)


def test_read_report_rejects_incomplete_summary(tmp_path: Path) -> None:
    report = write_report(
        tmp_path / "invalid-count.xml",
        [("tests.test_api", "test_ok", "passed")],
    )
    root = ET.parse(report).getroot()
    root.attrib["tests"] = "2"
    ET.ElementTree(root).write(report, encoding="utf-8", xml_declaration=True)

    with pytest.raises(ValueError, match="declared tests=2"):
        read_report(report)


def test_read_report_checks_nested_suite_summary(tmp_path: Path) -> None:
    report = write_report(
        tmp_path / "nested-counts.xml",
        [("tests.test_api", "test_ok", "passed")],
    )
    root = ET.parse(report).getroot()
    root.attrib.clear()
    ET.ElementTree(root).write(report, encoding="utf-8", xml_declaration=True)

    assert read_report(report)["tests"] == 1
