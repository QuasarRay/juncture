from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from parity import pair, stage


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def _repo(root: Path, test_body: str, package_body: str) -> tuple[Path, str, str]:
    root.mkdir(parents=True)
    files = {
        "libs/langgraph/pyproject.toml": '[project]\nname = "langgraph"\n',
        "libs/langgraph/uv.lock": "version = 1\n",
        "libs/langgraph/langgraph/__init__.py": package_body,
        "libs/langgraph/tests/conftest.py": "VALUE = 1\n",
        "libs/langgraph/tests/test_contract.py": test_body,
        "libs/langgraph/tests/snapshots/expected.json": '{"ok": true}\n',
        "libs/langgraph/.hidden": "hidden input\n",
        "libs/langgraph/examples/fixture.json": '{"example": true}\n',
        "libs/langgraph/graphs/example.json": '{"graph": true}\n',
        "libs/langgraph/benchmarks/data.txt": "benchmark input\n",
    }
    for relative, content in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "config", "user.name", "Stage test")
    _git(root, "config", "user.email", "stage-test@example.invalid")
    _git(root, "add", "--all")
    _git(root, "commit", "-qm", "pinned suite")
    revision = _git(root, "rev-parse", "HEAD")
    digest = hashlib.sha256((root / "libs/langgraph/uv.lock").read_bytes()).hexdigest()
    return root, revision, "sha256:" + digest


def _manifest(
    control_root: Path,
    reference: tuple[Path, str, str],
    candidate: tuple[Path, str, str],
) -> Path:
    roles = {}
    for role, record in (("reference", reference), ("candidate", candidate)):
        root, revision, digest = record
        roles[role] = {
            "path": root.relative_to(control_root).as_posix(),
            "revision": revision,
            "locks": {"libs/langgraph/uv.lock": digest},
        }
    manifest = control_root / "pins.json"
    manifest.write_text(
        json.dumps({"schema": "juncture-source-pins-v1", **roles}),
        encoding="utf-8",
    )
    return manifest


@pytest.fixture
def pinned_sides(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    reference = _repo(
        tmp_path / "reference", "def test_contract(): pass\n", "SIDE = 'reference'\n"
    )
    candidate = _repo(
        tmp_path / "candidate", "def test_contract(): pass\n", "SIDE = 'candidate'\n"
    )
    manifest = _manifest(tmp_path, reference, candidate)
    monkeypatch.setattr(stage, "CONTROL_ROOT", tmp_path, raising=False)
    monkeypatch.setattr(stage, "PINS_FILE", manifest, raising=False)
    return reference[0], candidate[0]


def test_stage_uses_each_pinned_side_and_removes_only_package_source(
    pinned_sides: tuple[Path, Path], tmp_path: Path
) -> None:
    reference_root, candidate_root = pinned_sides
    reference_project = stage.stage(
        "langgraph", "reference", tmp_path / "reference-stage"
    )
    candidate_project = stage.stage(
        "langgraph", "candidate", tmp_path / "candidate-stage"
    )

    assert reference_project == tmp_path / "reference-stage/libs/langgraph"
    assert candidate_project == tmp_path / "candidate-stage/libs/langgraph"
    assert not (reference_project / "langgraph").exists()
    assert not (candidate_project / "langgraph").exists()
    for project, root in (
        (reference_project, reference_root),
        (candidate_project, candidate_root),
    ):
        assert (project / "tests/test_contract.py").read_bytes() == (
            root / "libs/langgraph/tests/test_contract.py"
        ).read_bytes()
        assert (project / "tests/conftest.py").is_file()
        assert (project / "tests/snapshots/expected.json").is_file()
        assert (project / ".hidden").is_file()
        assert (project / "examples/fixture.json").is_file()
        assert (project / "graphs/example.json").is_file()
        assert (project / "benchmarks/data.txt").is_file()


def test_verify_staged_project_rejects_a_modified_staged_test(
    pinned_sides: tuple[Path, Path], tmp_path: Path
) -> None:
    project = stage.stage("langgraph", "candidate", tmp_path / "candidate-stage")
    stage.verify_staged_project("langgraph", "candidate", project)
    test = project / "tests/test_contract.py"
    test.write_text("def test_contract(): assert False\n", encoding="utf-8")

    with pytest.raises(
        pair.PairError, match="staged candidate/langgraph project differs"
    ):
        stage.verify_staged_project("langgraph", "candidate", project)


@pytest.mark.parametrize("candidate_change", ["changed", "missing", "extra"])
def test_stage_rejects_candidate_test_input_drift_without_oracle_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, candidate_change: str
) -> None:
    reference = _repo(
        tmp_path / "reference", "def test_contract(): pass\n", "SIDE = 'reference'\n"
    )
    candidate = _repo(
        tmp_path / "candidate", "def test_contract(): pass\n", "SIDE = 'candidate'\n"
    )
    test_path = candidate[0] / "libs/langgraph/tests/test_contract.py"
    if candidate_change == "changed":
        test_path.write_text("def test_contract(): assert False\n", encoding="utf-8")
    elif candidate_change == "missing":
        test_path.unlink()
    else:
        extra = candidate[0] / "libs/langgraph/tests/test_extra.py"
        extra.write_text("def test_extra(): pass\n", encoding="utf-8")
    _git(candidate[0], "add", "--all")
    _git(candidate[0], "commit", "-qm", f"candidate {candidate_change} test")
    revision = _git(candidate[0], "rev-parse", "HEAD")
    candidate = (candidate[0], revision, candidate[2])
    manifest = _manifest(tmp_path, reference, candidate)
    monkeypatch.setattr(stage, "CONTROL_ROOT", tmp_path, raising=False)
    monkeypatch.setattr(stage, "PINS_FILE", manifest, raising=False)
    destination = tmp_path / "stage"

    with pytest.raises(pair.PairError, match="test inputs differ"):
        stage.stage("langgraph", "candidate", destination)
    assert not destination.exists()
