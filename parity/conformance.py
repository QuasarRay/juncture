"""Run pinned checkpoint conformance cases against one source checkout.

The runner imports the pinned conformance specification from the selected
source tree. Oracle and candidate runs use separate processes and imports.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import importlib
import inspect
import json
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

CONTROL_ROOT = Path(__file__).resolve().parents[1]
if str(CONTROL_ROOT) not in sys.path:
    sys.path.insert(0, str(CONTROL_ROOT))
offline_guard = importlib.import_module("parity.offline")
offline_guard._install_socket_guard()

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

EXTENDED_UNSUPPORTED = {
    "delete_for_runs": NotImplementedError,
    "copy_thread": NotImplementedError,
    "prune": NotImplementedError,
    "transcript": (NotImplementedError, TypeError),
}
TRANSCRIPT_UNSUPPORTED_MESSAGE = "this checkpointer does not store transcripts"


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


def prepare_source(root: Path, side: str) -> dict[str, str]:
    root = root.resolve()
    if not (root / ".git").exists() and not (root / ".git").is_file():
        raise ValueError(f"not a candidate checkout: {root}")

    # Keep the candidate's split namespace packages together and ahead of any
    # separately installed LangGraph distribution.
    for relative in (
        "libs/langgraph",
        "libs/checkpoint",
        "libs/checkpoint-conformance",
        "libs/checkpoint-postgres",
        "libs/checkpoint-sqlite",
    ):
        path = str((root / relative).resolve())
        if path not in sys.path:
            sys.path.insert(0, path)

    return {
        "source_root": str(root),
        "source_side": side,
        "source_commit": git_value(root, "rev-parse", "HEAD"),
        "source_tree": git_value(root, "rev-parse", "HEAD^{tree}"),
    }


def module_origins(root: Path, backend: str) -> dict[str, str]:
    saver_module = {
        "memory": "langgraph.checkpoint.memory",
        "sqlite": "langgraph.checkpoint.sqlite.aio",
        "postgres": "langgraph.checkpoint.postgres.aio",
    }[backend]
    origins = {}
    for name in (
        "langgraph.checkpoint.base",
        saver_module,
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


def inventory_cases(backend: str, profile: str) -> list[tuple[str, str, str]]:
    inventory = (
        Path(__file__).resolve().parents[1] / "Roadmap" / "inventory" / "other.tsv"
    )
    with inventory.open(encoding="utf-8", newline="") as stream:
        rows = csv.DictReader(stream, delimiter="\t")
        selected = []
        for row in rows:
            row_profile = (
                "product"
                if row["check"].startswith("Product callback.")
                else "extended"
            )
            if row["track"] != "07" or row["lane"] != backend or row_profile != profile:
                continue
            capability, separator, name = row["case"].partition("::")
            if not separator:
                raise ValueError(f"invalid conformance inventory row: {row['id']}")
            selected.append((row["id"], capability, name))
    if not selected:
        raise ValueError(f"no {profile} conformance cases for backend {backend}")
    return selected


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


def registered_saver(backend: str) -> Any:
    from langgraph.checkpoint.conformance.initializer import checkpointer_test

    if backend == "memory":
        from langgraph.checkpoint.memory import InMemorySaver

        async def memory_factory():
            yield InMemorySaver()

        return checkpointer_test(name="InMemorySaver")(memory_factory)

    if backend == "sqlite":
        from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

        async def sqlite_factory():
            async with AsyncSqliteSaver.from_conn_string(":memory:") as saver:
                await saver.setup()
                yield saver

        return checkpointer_test(name="AsyncSqliteSaver")(sqlite_factory)

    if backend == "postgres":
        from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

        conn_string = os.environ.get("TEST_POSTGRES_URL")
        if not conn_string:
            raise ValueError("postgres backend requires TEST_POSTGRES_URL")

        async def postgres_factory():
            async with AsyncPostgresSaver.from_conn_string(conn_string) as saver:
                await saver.setup()
                yield saver

        return checkpointer_test(name="AsyncPostgresSaver")(postgres_factory)

    raise ValueError(f"unsupported backend: {backend}")


async def backend_metadata(backend: str) -> dict[str, Any]:
    if backend != "postgres":
        return {"backend": backend}
    from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

    conn_string = os.environ.get("TEST_POSTGRES_URL")
    if not conn_string:
        raise ValueError("postgres backend requires TEST_POSTGRES_URL")
    async with AsyncPostgresSaver.from_conn_string(conn_string) as saver:
        return {
            "backend": backend,
            "postgres_server_version_num": saver.conn.info.server_version,
        }


async def run_case(capability: str, name: str, saver: Any) -> None:
    function = case_function(capability, name)
    result = function(saver)
    if inspect.isawaitable(result):
        await result


async def run_product(root: Path, backend: str) -> dict[str, Any]:
    from langgraph.checkpoint.conformance.report import ProgressCallbacks
    from langgraph.checkpoint.conformance.validate import validate

    registered = registered_saver(backend)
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
        "module_origins": module_origins(root, backend),
        "backend_metadata": await backend_metadata(backend),
    }


async def run_selected_case(
    root: Path, backend: str, capability: str, name: str
) -> dict[str, Any]:
    function = case_function(capability, name)
    registered = registered_saver(backend)
    async with registered.enter_lifespan(), registered.create() as saver:
        await run_case(capability, name, saver)
    return {
        "case": f"{capability}::{name}",
        "passed": True,
        "function": f"{function.__module__}.{function.__qualname__}",
        "module_origins": module_origins(root, backend),
        "backend_metadata": await backend_metadata(backend),
    }


async def run_extended_case(
    root: Path, backend: str, capability: str, name: str
) -> dict[str, Any]:
    expected_exception = EXTENDED_UNSUPPORTED.get(capability)
    if expected_exception is None:
        raise ValueError(f"no extended expectation for capability: {capability}")
    try:
        result = await run_selected_case(root, backend, capability, name)
    except expected_exception as error:
        if (
            capability == "transcript"
            and isinstance(error, TypeError)
            and TRANSCRIPT_UNSUPPORTED_MESSAGE not in str(error)
        ):
            raise RuntimeError(
                f"{capability}::{name} raised an unexpected TypeError: {error}"
            ) from error
        return {
            "case": f"{capability}::{name}",
            "outcome": "inherited_unsupported",
            "exception_type": type(error).__name__,
            "exception_message": str(error),
            "extended_profile_passed": False,
            "note": "product probe only; isolated extended fixture is not installed",
            "module_origins": module_origins(root, backend),
            "backend_metadata": await backend_metadata(backend),
        }
    except AssertionError as error:
        return {
            "case": f"{capability}::{name}",
            "outcome": "assertion_failed",
            "exception_type": type(error).__name__,
            "exception_message": str(error),
            "extended_profile_passed": False,
            "note": "product baseline failure; isolated extended fixture is not installed",
            "module_origins": module_origins(root, backend),
            "backend_metadata": await backend_metadata(backend),
        }
    result["outcome"] = "passed"
    result["extended_profile_passed"] = False
    result["note"] = "product probe only; isolated extended fixture is not installed"
    return result


async def run_extended_all_probe(root: Path, backend: str) -> dict[str, Any]:
    case_results = []
    for identifier, capability, name in inventory_cases(backend, "extended"):
        try:
            result = await run_extended_case(root, backend, capability, name)
        except Exception as error:  # noqa: BLE001 - keep the remaining cases visible
            result = {
                "case": f"{capability}::{name}",
                "outcome": "unexpected_error",
                "exception_type": type(error).__name__,
                "exception_message": str(error),
                "extended_profile_passed": False,
                "note": "product probe only; isolated extended fixture is not installed",
            }
        result["id"] = identifier
        case_results.append(result)
    counts: dict[str, int] = {}
    for result in case_results:
        outcome = result["outcome"]
        counts[outcome] = counts.get(outcome, 0) + 1
    return {
        "baseline_probe_complete": all(
            result["outcome"] in {"inherited_unsupported", "passed"}
            for result in case_results
        ),
        "case_count": len(case_results),
        "case_outcomes": counts,
        "cases": case_results,
        "extended_profile_passed": False,
        "module_origins": module_origins(root, backend),
        "backend_metadata": await backend_metadata(backend),
        "note": "product baseline probes only; isolated extended fixture is not installed",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument("--candidate", type=Path)
    source_group.add_argument("--oracle", type=Path)
    parser.add_argument(
        "--backend", choices=("memory", "sqlite", "postgres"), default="memory"
    )
    parser.add_argument("--profile", choices=("product", "extended"), default="product")
    parser.add_argument(
        "--id", help="Run the exact C ID in Roadmap/inventory/other.tsv"
    )
    parser.add_argument("--case", help="Run exactly CAPABILITY::TEST_NAME")
    parser.add_argument("--all", action="store_true", help="Run the complete profile")
    parser.add_argument("--output", type=Path, help="Write the full JSON evidence")
    args = parser.parse_args(argv)
    try:
        source_side = "oracle" if args.oracle is not None else "candidate"
        source_root = args.oracle if args.oracle is not None else args.candidate
        provenance = prepare_source(source_root, source_side)
        if args.all and (args.id or args.case):
            raise ValueError("--all cannot be combined with --id or --case")
        identifier = None
        if args.id:
            if args.case:
                raise ValueError("choose --id or --case, not both")
            backend, profile, capability, name = inventory_case(args.id)
            if backend != args.backend or profile != args.profile:
                raise ValueError(
                    f"{args.id} requires backend={backend} profile={profile}"
                )
            identifier = args.id
        elif args.case:
            if args.profile != "product":
                raise ValueError("--case only supports the product profile")
            capability, separator, name = args.case.partition("::")
            if not separator or not capability or not name:
                raise ValueError("--case must be CAPABILITY::TEST_NAME")
        else:
            capability = name = ""
        if args.id or args.case:
            case_runner = (
                run_extended_case if args.profile == "extended" else run_selected_case
            )
            result = asyncio.run(
                case_runner(source_root, args.backend, capability, name)
            )
            if identifier is not None:
                result["id"] = identifier
        else:
            if args.profile == "extended" and args.all:
                result = asyncio.run(run_extended_all_probe(source_root, args.backend))
                capability = name = ""
            elif args.profile != "product":
                raise ValueError("--profile extended requires an exact --id or --all")
            else:
                result = asyncio.run(run_product(source_root, args.backend))
        output = {**provenance, "backend": args.backend, "profile": args.profile}
        output["python"] = {
            "executable": sys.executable,
            "version": sys.version.split()[0],
        }
        output.update(result)
        output["offline_network"] = {
            "blocked_attempts": list(offline_guard._REPORT["blocked_attempts"]),
            "simulated_requests": list(offline_guard._REPORT["simulated_requests"]),
        }
    except (
        ImportError,
        OSError,
        RuntimeError,
        ValueError,
        subprocess.SubprocessError,
    ) as error:
        print(
            f"conformance runner error: {type(error).__name__}: {error!r}",
            file=sys.stderr,
        )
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
                    "source_commit": output["source_commit"],
                    "source_side": output["source_side"],
                    "profile": output["profile"],
                },
                sort_keys=True,
            )
        )
    if output["offline_network"]["blocked_attempts"]:
        return 2
    if output.get("extended_profile_passed") is False:
        return 1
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
