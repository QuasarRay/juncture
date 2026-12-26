"""Run pinned checkpoint conformance cases against an installed candidate.

The runner imports the pinned conformance specification from the candidate's
own library tree. It never imports the reference checkout.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import importlib
import inspect
import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

CAPABILITIES = (
    "put",
    "put_writes",
    "get_tuple",
    "list",
    "delete_thread",
    "delete_for_runs",
    "copy_thread",
    "prune",
    "delta_channel_history",
    "transcript",
)


def git_value(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "git command failed")
    return result.stdout.strip()


def prepare_candidate(root: Path) -> dict[str, str]:
    root = root.resolve()
    if not (root / ".git").exists() and not (root / ".git").is_file():
        raise ValueError(f"not a candidate checkout: {root}")

    # Keep the candidate's split namespace packages together and ahead of any
    # separately installed LangGraph distribution.
    for relative in (
        "libs/langgraph",
        "libs/checkpoint",
        "libs/checkpoint-conformance",
    ):
        path = str((root / relative).resolve())
        if path not in sys.path:
            sys.path.insert(0, path)

    return {
        "candidate_root": str(root),
        "candidate_commit": git_value(root, "rev-parse", "HEAD"),
        "candidate_tree": git_value(root, "rev-parse", "HEAD^{tree}"),
    }


def module_origins(root: Path) -> dict[str, str]:
    origins = {}
    for name in (
        "langgraph.checkpoint.base",
        "langgraph.checkpoint.memory",
        "langgraph.checkpoint.conformance.validate",
    ):
        module = importlib.import_module(name)
        origin = Path(module.__file__).resolve()
        if not origin.is_relative_to(root.resolve()):
            raise RuntimeError(f"candidate provenance failed for {name}: {origin}")
        origins[name] = str(origin)
    return origins


def inventory_case(identifier: str) -> tuple[str, str, str, str]:
    inventory = (
        Path(__file__).resolve().parents[1] / "Roadmap" / "inventory" / "other.tsv"
    )
    with inventory.open(encoding="utf-8", newline="") as stream:
        rows = [
            row
            for row in csv.DictReader(stream, delimiter="\t")
            if row["id"] == identifier
        ]
    if len(rows) != 1 or not identifier.startswith("C"):
        raise ValueError(f"unknown conformance ID: {identifier}")
    row = rows[0]
    capability, separator, name = row["case"].partition("::")
    if not separator or row["track"] != "07":
        raise ValueError(f"invalid conformance inventory row: {identifier}")
    profile = "product" if row["check"].startswith("Product callback.") else "extended"
    return row["lane"], profile, capability, name


def case_function(capability: str, name: str) -> Callable[..., Any]:
    if capability not in CAPABILITIES:
        raise ValueError(f"unknown capability: {capability}")
    module = importlib.import_module(
        f"langgraph.checkpoint.conformance.spec.test_{capability}"
    )
    candidates: list[Callable[..., Any]] = []
    for value in vars(module).values():
        if callable(value):
            candidates.append(value)
        elif isinstance(value, (tuple, list)):
            candidates.extend(item for item in value if callable(item))
    matches = {id(fn): fn for fn in candidates if getattr(fn, "__name__", None) == name}
    if len(matches) != 1:
        raise ValueError(
            f"expected one conformance case {capability}::{name}, found {len(matches)}"
        )
    return next(iter(matches.values()))


def registered_memory_saver() -> Any:
    from langgraph.checkpoint.conformance.initializer import checkpointer_test
    from langgraph.checkpoint.memory import InMemorySaver

    async def memory_factory():
        yield InMemorySaver()

    return checkpointer_test(name="InMemorySaver")(memory_factory)


async def run_case(capability: str, name: str, saver: Any) -> None:
    function = case_function(capability, name)
    result = function(saver)
    if inspect.isawaitable(result):
        await result


async def run_product(root: Path) -> dict[str, Any]:
    from langgraph.checkpoint.conformance.report import ProgressCallbacks
    from langgraph.checkpoint.conformance.validate import validate

    registered = registered_memory_saver()
    events: list[dict[str, Any]] = []

    def on_capability_start(name: str, detected: bool) -> None:
        events.append(
            {"event": "capability_start", "capability": name, "detected": detected}
        )

    def on_test_result(
        capability: str, test_name: str, passed: bool, error: str | None
    ) -> None:
        events.append(
            {
                "event": "test_result",
                "capability": capability,
                "test": test_name,
                "passed": passed,
                "error": error,
            }
        )

    report = await validate(
        registered,
        progress=ProgressCallbacks(
            on_capability_start=on_capability_start,
            on_test_result=on_test_result,
        ),
    )
    return {
        "report": report.to_dict(),
        "events": events,
        "module_origins": module_origins(root),
    }


async def run_selected_case(root: Path, capability: str, name: str) -> dict[str, Any]:
    function = case_function(capability, name)
    registered = registered_memory_saver()
    async with registered.enter_lifespan(), registered.create() as saver:
        await run_case(capability, name, saver)
    return {
        "case": f"{capability}::{name}",
        "passed": True,
        "function": f"{function.__module__}.{function.__qualname__}",
        "module_origins": module_origins(root),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--backend", choices=("memory",), default="memory")
    parser.add_argument("--profile", choices=("product",), default="product")
    parser.add_argument(
        "--id", help="Run the exact C ID in Roadmap/inventory/other.tsv"
    )
    parser.add_argument("--case", help="Run exactly CAPABILITY::TEST_NAME")
    parser.add_argument("--output", type=Path, help="Write the full JSON evidence")
    args = parser.parse_args(argv)
    try:
        provenance = prepare_candidate(args.candidate)
        identifier = None
        if args.id:
            if args.case:
                raise ValueError("choose --id or --case, not both")
            backend, profile, capability, name = inventory_case(args.id)
            if backend != args.backend or profile != args.profile:
                raise ValueError(
                    f"{args.id} requires backend={backend} profile={profile}"
                )
            if profile != "product":
                raise ValueError(
                    "extended conformance fixtures are not implemented yet"
                )
            identifier = args.id
        elif args.case:
            capability, separator, name = args.case.partition("::")
            if not separator or not capability or not name:
                raise ValueError("--case must be CAPABILITY::TEST_NAME")
        else:
            capability = name = ""
        if args.id or args.case:
            result = asyncio.run(run_selected_case(args.candidate, capability, name))
            if identifier is not None:
                result["id"] = identifier
        else:
            result = asyncio.run(run_product(args.candidate))
        output = {**provenance, "backend": args.backend, "profile": args.profile}
        output["python"] = {
            "executable": sys.executable,
            "version": sys.version.split()[0],
        }
        output.update(result)
    except (
        ImportError,
        OSError,
        RuntimeError,
        ValueError,
        subprocess.SubprocessError,
    ) as error:
        print(f"conformance runner error: {error}", file=sys.stderr)
        return 2

    rendered = json.dumps(output, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        destination = args.output.resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
        print(
            json.dumps(
                {
                    "evidence": str(destination),
                    "sha256": hashlib.sha256(rendered.encode()).hexdigest(),
                    "candidate_commit": output["candidate_commit"],
                    "profile": output["profile"],
                },
                sort_keys=True,
            )
        )
    report = output.get("report")
    if report is not None and report["conformance_level"] == "NONE":
        return 1
    if report is not None and any(
        item["detected"] and item["passed"] is not True
        for item in report["results"].values()
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
