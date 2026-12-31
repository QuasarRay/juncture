"""Select one exact pytest node or every item from one complete staged file."""

from __future__ import annotations

from pathlib import Path, PurePosixPath
from typing import Any

import pytest


class SelectionError(ValueError):
    """The requested node ID did not identify exactly one collected item."""


def exact_items(items: list[Any], nodeid: str) -> tuple[list[Any], list[Any]]:
    """Return one exact match and all other items, or reject an ambiguous ID."""

    matches = [item for item in items if item.nodeid == nodeid]
    if len(matches) != 1:
        raise SelectionError(
            f"expected exactly one collected item for {nodeid!r}, found {len(matches)}"
        )
    selected = matches[0]
    return [selected], [item for item in items if item is not selected]


def exact_file_items(
    items: list[Any], relative_path: str
) -> tuple[list[Any], list[Any]]:
    """Keep every item from one exact staged file and reject an empty file."""

    relative = PurePosixPath(relative_path)
    if relative.is_absolute() or ".." in relative.parts:
        raise SelectionError(f"unsafe test file path: {relative_path!r}")
    expected = (Path.cwd() / Path(*relative.parts)).resolve()
    matches = [Path(item.path).resolve() == expected for item in items]
    selected = [
        item for item, matches_file in zip(items, matches, strict=True) if matches_file
    ]
    if not selected:
        raise SelectionError(
            f"expected collected items from {relative_path!r}, found 0"
        )
    return selected, [
        item
        for item, matches_file in zip(items, matches, strict=True)
        if not matches_file
    ]


def pytest_addoption(parser: Any) -> None:
    group = parser.getgroup("juncture parity")
    group.addoption("--juncture-exact-nodeid", action="store", default=None)
    group.addoption("--juncture-exact-file", action="store", default=None)


def pytest_configure(config: Any) -> None:
    """Keep the inventory's shared lane marker valid under strict markers."""

    marker_names = {
        marker.split(":", 1)[0].split("(", 1)[0].strip()
        for marker in config.getini("markers")
    }
    if "integration" not in marker_names:
        config.addinivalue_line(
            "markers", "integration: integration tests selected by the parity lane"
        )


def pytest_collection_modifyitems(config: Any, items: list[Any]) -> None:
    nodeid = config.getoption("juncture_exact_nodeid", default=None)
    relative_path = config.getoption("juncture_exact_file", default=None)
    if nodeid is not None and relative_path is not None:
        pytest.exit(
            "choose one exact pytest selector", returncode=pytest.ExitCode.USAGE_ERROR
        )
    if nodeid is None and relative_path is None:
        return
    try:
        selected, deselected = (
            exact_items(items, nodeid)
            if nodeid is not None
            else exact_file_items(items, relative_path)
        )
    except SelectionError as error:
        pytest.exit(str(error), returncode=pytest.ExitCode.USAGE_ERROR)
    items[:] = selected
    if deselected:
        config.hook.pytest_deselected(items=deselected)
