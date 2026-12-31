from __future__ import annotations

import base64
import hashlib
import importlib
import sys
from pathlib import Path

import pytest

from parity import origin


def _package(root: Path, name: str, *, namespace: bool = False) -> Path:
    package = root / name
    package.mkdir(parents=True)
    if not namespace:
        (package / "__init__.py").write_text("SIDE = 'probe'\n", encoding="utf-8")
    return package


def test_import_origin_accepts_module_under_approved_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    name = "juncture_origin_approved_probe"
    root = tmp_path / "approved"
    package = _package(root, name)
    monkeypatch.syspath_prepend(str(root))
    monkeypatch.delitem(sys.modules, name, raising=False)
    importlib.invalidate_caches()

    report = origin.verify_import_origins((name,), (root,))

    assert Path(report[name]["origin"]).resolve() == (package / "__init__.py").resolve()


def test_import_origin_checks_every_namespace_search_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    name = "juncture_origin_namespace_probe"
    first = tmp_path / "first"
    second = tmp_path / "second"
    _package(first, name, namespace=True)
    _package(second, name, namespace=True)
    monkeypatch.syspath_prepend(str(second))
    monkeypatch.syspath_prepend(str(first))
    monkeypatch.delitem(sys.modules, name, raising=False)
    importlib.invalidate_caches()

    report = origin.verify_import_origins((name,), (first, second))

    assert set(report[name]["search_locations"]) == {
        str((first / name).resolve()),
        str((second / name).resolve()),
    }


def test_import_origin_rejects_an_oracle_package(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    name = "juncture_origin_oracle_probe"
    candidate = tmp_path / "candidate"
    oracle = tmp_path / "oracle"
    _package(candidate, name)
    oracle_package = _package(oracle, name)
    monkeypatch.syspath_prepend(str(candidate))
    monkeypatch.syspath_prepend(str(oracle))
    monkeypatch.delitem(sys.modules, name, raising=False)
    importlib.invalidate_caches()

    with pytest.raises(origin.OriginError, match=str(oracle_package / "__init__.py")):
        origin.verify_import_origins((name,), (candidate,))


class _FakeDistribution:
    def __init__(self, root: Path, record: str) -> None:
        self.root = root
        self.record = record
        self.metadata = {"Name": "origin-probe"}
        self.version = "1.0.0"
        self.direct_url: str | None = None

    def read_text(self, filename: str) -> str | None:
        if filename == "RECORD":
            return self.record
        return self.direct_url if filename == "direct_url.json" else None

    def locate_file(self, path: str) -> Path:
        return self.root / path


def test_distribution_record_checks_paths_hashes_and_sizes(tmp_path: Path) -> None:
    root = tmp_path / "site-packages"
    payload = root / "origin_probe" / "__init__.py"
    metadata = root / "origin_probe-1.0.0.dist-info" / "METADATA"
    record_path = "origin_probe-1.0.0.dist-info/RECORD"
    payload.parent.mkdir(parents=True)
    metadata.parent.mkdir(parents=True)
    payload.write_bytes(b"probe = True\n")
    metadata.write_bytes(b"Name: origin-probe\nVersion: 1.0.0\n")

    def row(path: str, data: bytes) -> str:
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest())
        return f"{path},sha256={digest.rstrip(b'=').decode()},{len(data)}\n"

    record = (
        row("origin_probe/__init__.py", payload.read_bytes())
        + row("origin_probe-1.0.0.dist-info/METADATA", metadata.read_bytes())
        + f"{record_path},,\n"
    )
    (root / record_path).write_text(record, encoding="utf-8")
    distribution = _FakeDistribution(root, record)

    receipt = origin.verify_distribution_record(distribution, (root,))

    assert receipt["name"] == "origin-probe"
    assert receipt["record_files_checked"] == 3
    payload.write_bytes(b"probe = Nope\n")
    with pytest.raises(origin.OriginError, match="hash mismatch"):
        origin.verify_distribution_record(distribution, (root,))


def test_distribution_record_accepts_console_script_under_environment_root(
    tmp_path: Path,
) -> None:
    environment = tmp_path / "environment"
    site_packages = environment / "lib/python3.11/site-packages"
    script = environment / "bin/langgraph"
    script.parent.mkdir(parents=True)
    site_packages.mkdir(parents=True)
    script.write_bytes(b"#!/usr/bin/python\n")
    digest = base64.urlsafe_b64encode(hashlib.sha256(script.read_bytes()).digest())
    record_path = "origin_probe-1.0.0.dist-info/RECORD"
    record = (
        f"../../../bin/langgraph,sha256={digest.rstrip(b'=').decode()},{script.stat().st_size}\n"
        f"{record_path},,\n"
    )
    record_file = site_packages / record_path
    record_file.parent.mkdir(parents=True)
    record_file.write_text(record, encoding="utf-8")
    distribution = _FakeDistribution(site_packages, record)

    receipt = origin.verify_distribution_record(distribution, (environment,))

    assert receipt["record_files_checked"] == 2
    with pytest.raises(origin.OriginError, match="escaped approved roots"):
        origin.verify_distribution_record(distribution, (site_packages,))


def test_child_probe_names_oracle_file_after_import_path_injection(
    tmp_path: Path,
) -> None:
    name = "langgraph"
    candidate = tmp_path / "candidate-site-packages"
    oracle = tmp_path / "oracle-source"
    _package(candidate, name)
    oracle_package = _package(oracle, name)

    with pytest.raises(origin.OriginError, match=str(oracle_package / "__init__.py")):
        origin.probe_child(
            Path(sys.executable),
            (name,),
            (),
            (candidate,),
            injected_paths=(oracle, candidate),
        )


def test_only_test_and_conformance_paths_may_be_exempt(tmp_path: Path) -> None:
    approved = tmp_path / "approved"
    approved.mkdir()
    tests = tmp_path / "libs/example/tests"
    tests.mkdir(parents=True)
    conformance = tmp_path / "parity/conformance.py"
    conformance.parent.mkdir(parents=True)
    conformance.write_text("\n", encoding="utf-8")

    assert origin._exempt_roots((tests, conformance)) == (
        tests.resolve(),
        conformance.resolve(),
    )
    with pytest.raises(
        origin.OriginError, match="only test code and the conformance runner"
    ):
        origin._exempt_roots((approved,))


def test_distribution_record_rejects_an_editable_install(tmp_path: Path) -> None:
    root = tmp_path / "site-packages"
    root.mkdir()
    distribution = _FakeDistribution(root, "")
    distribution.direct_url = '{"dir_info":{"editable":true}}'

    with pytest.raises(origin.OriginError, match="editable distribution"):
        origin.verify_distribution_record(distribution, (root,))
