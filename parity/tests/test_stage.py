from argparse import Namespace
from pathlib import Path

import pytest
import stage


@pytest.mark.parametrize(
    ("library", "library_dir", "package_source"),
    [
        ("langgraph", "libs/langgraph", "langgraph"),
        ("langgraph-checkpoint", "libs/checkpoint", "langgraph"),
        (
            "langgraph-checkpoint-postgres",
            "libs/checkpoint-postgres",
            "langgraph",
        ),
        ("langgraph-checkpoint-sqlite", "libs/checkpoint-sqlite", "langgraph"),
        (
            "langgraph-checkpoint-conformance",
            "libs/checkpoint-conformance",
            "langgraph",
        ),
        ("langgraph-cli", "libs/cli", "langgraph_cli"),
        ("langgraph-prebuilt", "libs/prebuilt", "langgraph"),
        ("langgraph-sdk", "libs/sdk-py", "langgraph_sdk"),
    ],
)
def test_staging_removes_only_the_package_source(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    library: str,
    library_dir: str,
    package_source: str,
) -> None:
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    destination = tmp_path / "stage"
    monkeypatch.setattr(stage.pair, "resolve_commit", lambda _root, _rev: "commit")

    def fake_archive(
        _root: Path, _revision: str, relative_dir: str, target: Path
    ) -> None:
        assert relative_dir == library_dir
        project = target / relative_dir
        (project / "tests").mkdir(parents=True)
        (project / "tests" / "test_example.py").write_text("def test_example(): pass\n")
        (project / package_source).mkdir(parents=True)
        (project / package_source / "__init__.py").write_text("")
        (project / "pyproject.toml").write_text("[project]\nname='example'\n")

    monkeypatch.setattr(stage.pair, "archive_library", fake_archive)
    record = stage.stage_tests(
        Namespace(
            candidate=str(candidate),
            revision="HEAD",
            library=library,
            destination=str(destination),
        )
    )

    project = destination / library_dir
    assert not (project / package_source).exists()
    assert (project / "tests" / "test_example.py").is_file()
    assert record["test_root"] == str(project / "tests")
