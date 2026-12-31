"""Capture the pinned draining-subgraph fixture state on a selected install."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any


TEST_RUNTIME = Path(
    "/home/astral/AI/langgraph/libs/langgraph/tests/test_runtime.py"
)


def load_fixture() -> Any:
    spec = importlib.util.spec_from_file_location(
        "pinned_langgraph_runtime_fixture", TEST_RUNTIME
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load pinned fixture module: {TEST_RUNTIME}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def plain(value: Any) -> Any:
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    if isinstance(value, dict):
        return {str(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return repr(value)


def interrupt_record(interrupt: Any) -> dict[str, Any]:
    return {
        "id": getattr(interrupt, "id", None),
        "value": plain(getattr(interrupt, "value", None)),
    }


def snapshot_record(snapshot: Any, depth: int = 0) -> dict[str, Any]:
    config = getattr(snapshot, "config", {}) or {}
    configurable = config.get("configurable", {}) if isinstance(config, dict) else {}
    result: dict[str, Any] = {
        "values": plain(getattr(snapshot, "values", None)),
        "next": list(getattr(snapshot, "next", ()) or ()),
        "interrupts": [
            interrupt_record(item)
            for item in (getattr(snapshot, "interrupts", ()) or ())
        ],
        "metadata": plain(getattr(snapshot, "metadata", None)),
        "checkpoint": {
            key: configurable.get(key)
            for key in ("thread_id", "checkpoint_ns", "checkpoint_id")
        },
        "tasks": [],
    }
    if depth >= 3:
        return result
    for task in getattr(snapshot, "tasks", ()) or ():
        nested = getattr(task, "state", None)
        result["tasks"].append(
            {
                "id": getattr(task, "id", None),
                "name": getattr(task, "name", None),
                "path": plain(getattr(task, "path", None)),
                "result": plain(getattr(task, "result", None)),
                "error": (
                    type(task.error).__name__
                    if getattr(task, "error", None) is not None
                    else None
                ),
                "interrupts": [
                    interrupt_record(item)
                    for item in (getattr(task, "interrupts", ()) or ())
                ],
                "state": snapshot_record(nested, depth + 1)
                if nested is not None and hasattr(nested, "next")
                else plain(nested),
            }
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--durability", choices=("sync", "async", "exit"), required=True)
    parser.add_argument("--breakpoint", choices=("before", "after"), required=True)
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    fixture = load_fixture()
    native = sys.modules.get("_langgraph_native")
    if args.expect_native and (native is None or not hasattr(native, "types_validate_resume")):
        raise AssertionError("the paired native extension did not load")
    if not args.expect_native and native is not None:
        raise AssertionError("the pinned reference unexpectedly loaded a native extension")

    child_runs: list[str] = []
    breakpoint = (
        {"interrupt_before": ["second"]}
        if args.breakpoint == "before"
        else {"interrupt_after": ["first"]}
    )
    child = fixture._drain_before_breakpoint_builder(child_runs).compile(**breakpoint)
    parent = fixture.StateGraph(fixture._BreakpointState)
    parent.add_node("child", child)
    parent.add_edge(fixture.START, "child")
    graph = parent.compile(checkpointer=fixture.MemorySaver())
    config = {"configurable": {"thread_id": f"roadmap-11.9-{args.durability}"}}

    first_result = graph.invoke(
        {},
        config,
        control=fixture.RunControl(),
        durability=args.durability,
    )
    before_resume = snapshot_record(graph.get_state(config, subgraphs=True))
    second_result = graph.invoke(None, config, durability=args.durability)
    after_resume = snapshot_record(graph.get_state(config, subgraphs=True))
    print(
        json.dumps(
            {
                "durability": args.durability,
                "breakpoint": args.breakpoint,
                "native_loaded": native is not None,
                "fixture_source": str(TEST_RUNTIME),
                "first_result": plain(first_result),
                "second_result": plain(second_result),
                "child_runs": child_runs,
                "before_resume": before_resume,
                "after_resume": after_resume,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
