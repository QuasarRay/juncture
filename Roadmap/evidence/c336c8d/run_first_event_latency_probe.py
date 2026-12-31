"""Run the four first-event helpers omitted by the pinned pyperf registry."""

from __future__ import annotations

import ast
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

from pyperf._runner import Runner


PAIR = "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e"
TARGETS = {
    "sequential_1000",
    "pydantic_state_25x300",
}
EXPECTED = {
    "sequential_1000_first_event_latency",
    "sequential_1000_first_event_latency_sync",
    "pydantic_state_25x300_first_event_latency",
    "pydantic_state_25x300_first_event_latency_sync",
}
SOURCE_MODULES = {
    "graph_state": "langgraph/graph/state.py",
    "pregel_main": "langgraph/pregel/main.py",
    "run_stream": "langgraph/stream/run_stream.py",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract_benchmark_definitions(source: Path) -> dict[str, Any]:
    tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
    imports = [
        node
        for node in tree.body
        if isinstance(node, (ast.Import, ast.ImportFrom))
    ]
    assignment = next(
        node
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "benchmarks"
            for target in node.targets
        )
    )
    helpers = [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name in {"arun_first_event_latency", "run_first_event_latency"}
    ]
    if len(helpers) != 2:
        raise RuntimeError(f"expected two latency helper definitions in {source}")
    module = ast.Module(body=[*imports, assignment, *helpers], type_ignores=[])
    ast.fix_missing_locations(module)
    namespace: dict[str, Any] = {"__name__": "juncture_latency_probe"}
    exec(compile(module, str(source), "exec"), namespace)
    return namespace


def event_shape(event: Any) -> dict[str, Any]:
    result: dict[str, Any] = {"type": type(event).__qualname__}
    if isinstance(event, dict):
        result["keys"] = sorted(str(key) for key in event)
    return result


def first_event_sync(graph: Any, input_value: dict[str, Any]) -> dict[str, Any]:
    from uuid import uuid4

    stream = graph.stream(
        input_value,
        {
            "configurable": {"thread_id": str(uuid4())},
            "recursion_limit": 1_000_000_000,
        },
        durability="exit",
    )
    try:
        return event_shape(next(stream))
    finally:
        stream.close()


async def first_event_async(graph: Any, input_value: dict[str, Any]) -> dict[str, Any]:
    from uuid import uuid4

    stream = graph.astream(
        input_value,
        {
            "configurable": {"thread_id": str(uuid4())},
            "recursion_limit": 1_000_000_000,
        },
        durability="exit",
    )
    try:
        return event_shape(await anext(stream))
    finally:
        await stream.aclose()


def write_receipt(
    receipt_path: Path,
    *,
    side: str,
    benchmark_source: Path,
    product_source: Path,
    benchmark_names: list[str],
    event_shapes: dict[str, dict[str, Any]],
) -> None:
    import langgraph.graph.state as graph_state
    import langgraph.pregel.main as pregel_main
    import langgraph.stream.run_stream as run_stream

    modules = {
        "graph_state": graph_state,
        "pregel_main": pregel_main,
        "run_stream": run_stream,
    }
    origins = {name: Path(module.__file__).resolve() for name, module in modules.items()}
    expected_hashes = {
        name: sha256(product_source / relative)
        for name, relative in SOURCE_MODULES.items()
    }
    installed_hashes = {name: sha256(path) for name, path in origins.items()}
    receipt = {
        "schema": "juncture-first-event-latency-receipt-v1",
        "pair": PAIR,
        "side": side,
        "status": "complete",
        "python": sys.version,
        "benchmark_source": str(benchmark_source.resolve()),
        "benchmark_source_sha256": sha256(benchmark_source),
        "product_source": str(product_source.resolve()),
        "module_origins": {name: str(path) for name, path in origins.items()},
        "product_source_hashes": expected_hashes,
        "installed_source_hashes": installed_hashes,
        "source_projection_verified": expected_hashes == installed_hashes,
        "registered_latency_names": benchmark_names,
        "event_shapes": event_shapes,
    }
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    side = os.environ["JUNCTURE_LATENCY_SIDE"]
    package_root = Path(os.environ["JUNCTURE_LATENCY_PACKAGE_ROOT"]).resolve()
    product_source = Path(os.environ["JUNCTURE_LATENCY_PRODUCT_SOURCE"]).resolve()
    receipt_path = Path(os.environ["JUNCTURE_LATENCY_RECEIPT"]).resolve()
    if side not in {"candidate", "reference"}:
        raise RuntimeError(f"invalid side: {side}")
    sys.path.insert(0, str(package_root))
    os.environ["PYTHONPATH"] = os.pathsep.join(
        part
        for part in (str(package_root), os.environ.get("PYTHONPATH", ""))
        if part
    )

    benchmark_source = package_root / "bench" / "__main__.py"
    namespace = extract_benchmark_definitions(benchmark_source)
    benchmarks = namespace["benchmarks"]
    latency_names: list[str] = []
    event_shapes: dict[str, dict[str, Any]] = {}
    selected = 0
    for name, async_graph, sync_graph, input_value in benchmarks:
        if name not in TARGETS:
            continue
        selected += 1
        event_shapes[f"{name}_first_event_latency"] = __import__("asyncio").run(
            first_event_async(async_graph, input_value)
        )
        event_shapes[f"{name}_first_event_latency_sync"] = first_event_sync(
            sync_graph, input_value
        )

    if selected != len(TARGETS):
        raise RuntimeError(f"expected {len(TARGETS)} source fixtures, selected {selected}")

    from uvloop import new_event_loop

    runner = Runner()
    for name, async_graph, sync_graph, input_value in benchmarks:
        if name not in TARGETS:
            continue
        async_name = name + "_first_event_latency"
        sync_name = name + "_first_event_latency_sync"
        latency_names.extend((async_name, sync_name))
        runner.bench_async_func(
            async_name,
            namespace["arun_first_event_latency"],
            async_graph,
            input_value,
            loop_factory=new_event_loop,
        )
        runner.bench_func(
            sync_name,
            namespace["run_first_event_latency"],
            sync_graph,
            input_value,
        )

    if set(latency_names) != EXPECTED:
        raise RuntimeError(f"registered latency names differ: {sorted(latency_names)}")
    write_receipt(
        receipt_path,
        side=side,
        benchmark_source=benchmark_source,
        product_source=product_source,
        benchmark_names=latency_names,
        event_shapes=event_shapes,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
