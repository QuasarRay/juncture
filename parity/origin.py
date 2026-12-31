"""Check import provenance and installed wheel RECORD contents."""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import importlib
import importlib.metadata
import json
import os
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import Any

CONTROL_ROOT = Path(__file__).resolve().parents[1]
_TEST_DIRECTORY_NAMES = {"test", "tests", "__tests__"}


class OriginError(RuntimeError):
    """An import or installed distribution came from an unapproved path."""


def _roots(paths: tuple[Path, ...] | list[Path]) -> tuple[Path, ...]:
    roots: list[Path] = []
    for path in paths:
        supplied = Path(path)
        if supplied.is_symlink():
            raise OriginError(f"approved root is a symlink: {supplied}")
        try:
            resolved = supplied.resolve(strict=True)
        except OSError as error:
            raise OriginError(f"approved root is missing: {supplied}") from error
        if not resolved.is_dir():
            raise OriginError(f"approved root is not a directory: {resolved}")
        if resolved not in roots:
            roots.append(resolved)
    if not roots:
        raise OriginError("at least one approved import root is required")
    return tuple(roots)


def _exempt_roots(paths: tuple[Path, ...] | list[Path]) -> tuple[Path, ...]:
    roots: list[Path] = []
    for path in paths:
        supplied = Path(path)
        if supplied.is_symlink():
            raise OriginError(f"exemption path is a symlink: {supplied}")
        try:
            resolved = supplied.resolve(strict=True)
        except OSError as error:
            raise OriginError(f"exemption path is missing: {supplied}") from error
        test_code = any(
            part.lower() in _TEST_DIRECTORY_NAMES for part in resolved.parts
        )
        conformance_runner = resolved.is_file() and resolved.name == "conformance.py"
        if not (test_code or conformance_runner):
            raise OriginError(
                f"only test code and the conformance runner can be exempt: {resolved}"
            )
        if resolved not in roots:
            roots.append(resolved)
    return tuple(roots)


def _check_path(label: str, raw_path: str | Path, roots: tuple[Path, ...]) -> Path:
    path = Path(raw_path)
    try:
        resolved = path.resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise OriginError(f"{label} is missing or invalid: {path}") from error
    if not any(resolved.is_relative_to(root) for root in roots):
        raise OriginError(f"{label} escaped approved roots: {resolved}")
    return resolved


def verify_import_origins(
    module_names: tuple[str, ...] | list[str],
    approved_roots: tuple[Path, ...] | list[Path],
    *,
    exempt_paths: tuple[Path, ...] | list[Path] = (),
) -> dict[str, dict[str, Any]]:
    """Import named modules and require every file/search root to be approved."""

    roots = (*_roots(approved_roots), *_exempt_roots(exempt_paths))
    report: dict[str, dict[str, Any]] = {}
    for name in module_names:
        if not isinstance(name, str) or not name or name.startswith("."):
            raise OriginError(f"invalid module name: {name!r}")
        try:
            module = importlib.import_module(name)
        except Exception as error:
            raise OriginError(f"could not import {name}: {error}") from error
        spec = getattr(module, "__spec__", None)
        if spec is None:
            raise OriginError(f"imported module has no spec: {name}")
        origin: str | None = spec.origin
        if origin not in (None, "built-in", "frozen"):
            origin = str(_check_path(f"{name} origin", origin, roots))
        elif origin in ("built-in", "frozen"):
            raise OriginError(f"{name} has a non-file origin: {origin}")
        raw_locations = getattr(module, "__path__", None)
        if raw_locations is None:
            raw_locations = spec.submodule_search_locations
        locations = []
        for location in raw_locations or ():
            locations.append(
                str(_check_path(f"{name} namespace search path", location, roots))
            )
        if origin is None and not locations:
            raise OriginError(f"{name} has no file origin or namespace search path")
        report[name] = {"origin": origin, "search_locations": locations}
    return report


def verify_distribution_record(
    distribution: importlib.metadata.Distribution,
    approved_roots: tuple[Path, ...] | list[Path],
) -> dict[str, Any]:
    """Validate every installed file path, hash and size in a wheel RECORD."""

    roots = _roots(approved_roots)
    name = distribution.metadata.get("Name") or "<unknown>"
    direct_url = distribution.read_text("direct_url.json")
    if direct_url:
        try:
            editable = json.loads(direct_url).get("dir_info", {}).get("editable")
        except (json.JSONDecodeError, AttributeError) as error:
            raise OriginError(
                f"installed direct_url metadata is malformed for {name}"
            ) from error
        if editable:
            raise OriginError(f"editable distribution is not an approved wheel: {name}")
    record = distribution.read_text("RECORD")
    if record is None:
        raise OriginError(f"distribution has no wheel RECORD: {name}")
    seen: set[str] = set()
    record_files = 0
    try:
        rows = list(csv.reader(record.splitlines()))
    except csv.Error as error:
        raise OriginError(f"wheel RECORD is malformed for {name}: {error}") from error
    for row in rows:
        if len(row) != 3:
            raise OriginError(f"wheel RECORD row has {len(row)} fields for {name}")
        raw_path, encoded_hash, raw_size = row
        relative = PurePosixPath(raw_path)
        if relative.is_absolute() or not relative.parts:
            raise OriginError(
                f"wheel RECORD contains an unsafe path for {name}: {raw_path}"
            )
        if raw_path in seen:
            raise OriginError(
                f"wheel RECORD contains a duplicate path for {name}: {raw_path}"
            )
        seen.add(raw_path)
        target = _check_path(
            f"{name} RECORD entry {raw_path}",
            distribution.locate_file(raw_path),
            roots,
        )
        if not target.is_file():
            raise OriginError(f"wheel RECORD file is missing for {name}: {raw_path}")
        record_files += 1
        if raw_size:
            try:
                expected_size = int(raw_size)
            except ValueError as error:
                raise OriginError(
                    f"wheel RECORD size is invalid for {name}: {raw_path}"
                ) from error
            if target.stat().st_size != expected_size:
                raise OriginError(f"wheel RECORD size mismatch for {name}: {raw_path}")
        if encoded_hash:
            try:
                algorithm, encoded_digest = encoded_hash.split("=", 1)
                expected_digest = base64.urlsafe_b64decode(
                    encoded_digest + "=" * (-len(encoded_digest) % 4)
                )
                digest = hashlib.new(algorithm, target.read_bytes()).digest()
            except (ValueError, TypeError) as error:
                raise OriginError(
                    f"wheel RECORD hash is invalid for {name}: {raw_path}"
                ) from error
            if digest != expected_digest:
                raise OriginError(f"wheel RECORD hash mismatch for {name}: {raw_path}")
    if not rows:
        raise OriginError(f"wheel RECORD is empty for {name}")
    if not any(path.endswith(".dist-info/RECORD") for path in seen):
        raise OriginError(f"wheel RECORD does not list itself for {name}")
    return {
        "name": name,
        "version": distribution.version,
        "location": str(distribution.locate_file("")),
        "record_files_checked": record_files,
    }


def verify_installed(
    module_names: tuple[str, ...] | list[str],
    distribution_names: tuple[str, ...] | list[str],
    approved_roots: tuple[Path, ...] | list[Path],
    *,
    exempt_paths: tuple[Path, ...] | list[Path] = (),
) -> dict[str, Any]:
    """Verify installed module imports and the RECORDs of named distributions."""

    roots = _roots(approved_roots)
    modules = verify_import_origins(module_names, roots, exempt_paths=exempt_paths)
    records = []
    for name in distribution_names:
        try:
            distribution = importlib.metadata.distribution(name)
        except importlib.metadata.PackageNotFoundError as error:
            raise OriginError(f"distribution is not installed: {name}") from error
        records.append(verify_distribution_record(distribution, roots))
    return {"modules": modules, "distributions": records}


def probe_child(
    python: Path,
    module_names: tuple[str, ...] | list[str],
    distribution_names: tuple[str, ...] | list[str],
    approved_roots: tuple[Path, ...] | list[Path],
    *,
    injected_paths: tuple[Path, ...] | list[Path],
    exempt_paths: tuple[Path, ...] | list[Path] = (),
) -> dict[str, Any]:
    """Run provenance checks in a fresh child with explicit import injection."""

    # Keep a venv's interpreter symlink path; resolving it launches the base
    # interpreter and loses the candidate environment's site-packages.
    interpreter = Path(python).expanduser().absolute()
    if not interpreter.is_file():
        raise OriginError(f"child Python interpreter is missing: {interpreter}")
    payload = {
        "module_names": list(module_names),
        "distribution_names": list(distribution_names),
        "approved_roots": [str(path) for path in approved_roots],
        "exempt_paths": [str(path) for path in exempt_paths],
    }
    script = "\n".join(
        (
            "import json, sys",
            "from parity.origin import OriginError, verify_installed",
            f"payload = json.loads({json.dumps(json.dumps(payload))})",
            "try:",
            "    report = verify_installed(",
            "        payload['module_names'], payload['distribution_names'],",
            "        payload['approved_roots'], exempt_paths=payload['exempt_paths'],",
            "    )",
            "except OriginError as error:",
            "    print(str(error), file=sys.stderr)",
            "    raise SystemExit(41)",
            "print(json.dumps(report))",
        )
    )
    environment = os.environ.copy()
    for key in ("PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
        environment.pop(key, None)
    if injected_paths:
        environment["PYTHONPATH"] = os.pathsep.join(
            str(Path(path)) for path in injected_paths
        )
    else:
        environment.pop("PYTHONPATH", None)
    result = subprocess.run(
        [str(interpreter), "-c", script],
        check=False,
        cwd=CONTROL_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise OriginError(f"child provenance check failed: {detail}")
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise OriginError("child provenance probe returned invalid JSON") from error
    if not isinstance(report, dict):
        raise OriginError("child provenance probe returned an invalid report")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", required=True, type=Path)
    parser.add_argument("--module", action="append", default=[])
    parser.add_argument("--distribution", action="append", default=[])
    parser.add_argument("--approved-root", action="append", type=Path, default=[])
    parser.add_argument("--inject", action="append", type=Path, default=[])
    parser.add_argument("--exempt", action="append", type=Path, default=[])
    args = parser.parse_args(argv)
    try:
        report = probe_child(
            args.python,
            args.module,
            args.distribution,
            args.approved_root,
            injected_paths=args.inject,
            exempt_paths=args.exempt,
        )
    except (OSError, OriginError) as error:
        print(f"origin error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
