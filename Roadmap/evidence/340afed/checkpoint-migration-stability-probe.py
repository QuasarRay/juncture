from __future__ import annotations

import argparse
import asyncio
import copy
import json
import runpy
import sys
import types
from pathlib import Path


def load_test_helpers(test_file: Path) -> dict:
    package = types.ModuleType("tests")
    package.__path__ = [str(test_file.parent)]
    package.__package__ = "tests"
    sys.modules["tests"] = package
    return runpy.run_path(str(test_file))


def checkpoint_config(thread_id: str, checkpoint_id: str) -> dict:
    return {
        "configurable": {
            "thread_id": thread_id,
            "checkpoint_ns": "",
            "checkpoint_id": checkpoint_id,
        }
    }


def save_sync(records: list, saver, thread_id: str) -> None:
    from langgraph._internal._config import patch_configurable

    base = {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}}
    parent_id = None
    for record in reversed(records):
        grouped_writes: dict[str, list] = {}
        for task_id, channel, value in record.pending_writes:
            grouped_writes.setdefault(task_id, []).append((channel, value))
        for task_id, writes in grouped_writes.items():
            saver.put_writes(record.config, writes, task_id)
        saver.put(
            patch_configurable(base, {"checkpoint_id": parent_id}),
            record.checkpoint,
            record.metadata,
            record.checkpoint["channel_versions"],
        )
        parent_id = record.checkpoint["id"]


async def save_async(records: list, saver, thread_id: str) -> None:
    from langgraph._internal._config import patch_configurable

    base = {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}}
    parent_id = None
    for record in reversed(records):
        grouped_writes: dict[str, list] = {}
        for task_id, channel, value in record.pending_writes:
            grouped_writes.setdefault(task_id, []).append((channel, value))
        for task_id, writes in grouped_writes.items():
            await saver.aput_writes(record.config, writes, task_id)
        await saver.aput(
            patch_configurable(base, {"checkpoint_id": parent_id}),
            record.checkpoint,
            record.metadata,
            record.checkpoint["channel_versions"],
        )
        parent_id = record.checkpoint["id"]


def summarize(version: str, mode: str, records: list, before: dict, after: dict) -> dict:
    rows = []
    for record in records:
        checkpoint_id = record.checkpoint["id"]
        old = before[checkpoint_id]
        new = after[checkpoint_id]
        stable = old == new
        assert stable, f"{mode} {version}: saved checkpoint {checkpoint_id} changed"
        rows.append({
            "checkpoint_id": checkpoint_id,
            "checkpoint_version": old.get("v"),
            "had_pending_sends": bool(old.get("pending_sends")),
            "pending_sends_count": len(old.get("pending_sends", [])),
            "channel_versions_before": old.get("channel_versions", {}),
            "channel_versions_after": new.get("channel_versions", {}),
            "stable_after_history_and_resume": stable,
        })
    return {"fixture_version": version, "mode": mode, "records_checked": len(rows), "records": rows}


def run_sync(version: str, records: list, helpers: dict) -> dict:
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.types import Command

    saver = InMemorySaver()
    thread_id = f"migration-probe-sync-{version}"
    save_sync(records, saver, thread_id)
    before = {}
    for record in records:
        saved = saver.get_tuple(checkpoint_config(thread_id, record.checkpoint["id"]))
        assert saved is not None
        before[record.checkpoint["id"]] = copy.deepcopy(saved.checkpoint)
    app = helpers["make_state_graph"]().compile(checkpointer=saver)
    base = {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}}
    history = list(app.get_state_history(base))
    assert len(history) == 6, (version, "unexpected history length", len(history))
    resumed = list(app.stream(Command(resume=""), history[1].config))
    assert resumed == [{"qa": {"answer": "doc1,doc2,doc3,doc4"}}], resumed
    after = {}
    for record in records:
        saved = saver.get_tuple(checkpoint_config(thread_id, record.checkpoint["id"]))
        assert saved is not None
        after[record.checkpoint["id"]] = copy.deepcopy(saved.checkpoint)
    return summarize(version, "sync", records, before, after)


async def run_async(version: str, records: list, helpers: dict) -> dict:
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.types import Command

    saver = InMemorySaver()
    thread_id = f"migration-probe-async-{version}"
    await save_async(records, saver, thread_id)
    before = {}
    for record in records:
        saved = await saver.aget_tuple(checkpoint_config(thread_id, record.checkpoint["id"]))
        assert saved is not None
        before[record.checkpoint["id"]] = copy.deepcopy(saved.checkpoint)
    app = helpers["make_state_graph"]().compile(checkpointer=saver)
    base = {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}}
    history = [item async for item in app.aget_state_history(base)]
    assert len(history) == 6, (version, "unexpected async history length", len(history))
    resumed = [item async for item in app.astream(Command(resume=""), history[1].config)]
    assert resumed == [{"qa": {"answer": "doc1,doc2,doc3,doc4"}}], resumed
    after = {}
    for record in records:
        saved = await saver.aget_tuple(checkpoint_config(thread_id, record.checkpoint["id"]))
        assert saved is not None
        after[record.checkpoint["id"]] = copy.deepcopy(saved.checkpoint)
    return summarize(version, "async", records, before, after)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--side", required=True, choices=["candidate", "reference"])
    parser.add_argument("--test-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    import langgraph

    package_roots = [Path(p).resolve() for p in getattr(langgraph, "__path__", [])]
    assert package_roots, "langgraph package has no import location"
    for package_root in package_roots:
        assert package_root.is_relative_to(Path(sys.prefix).resolve()), (sys.prefix, package_root)
    helpers = load_test_helpers(args.test_file.resolve())
    output = {
        "schema": "juncture-checkpoint-migration-stability-v1",
        "side": args.side,
        "python": sys.version,
        "environment_prefix": str(Path(sys.prefix).resolve()),
        "langgraph_package_roots": [str(path) for path in package_roots],
        "test_fixture_file": str(args.test_file.resolve()),
        "runs": [],
    }
    for version in ["2-start:*", "2-quadratic"]:
        records = helpers["SAVED_CHECKPOINTS"][version]
        output["runs"].append(run_sync(version, records, helpers))
        output["runs"].append(asyncio.run(run_async(version, records, helpers)))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "side": args.side,
        "langgraph_package_roots": output["langgraph_package_roots"],
        "runs": [{"version": run["fixture_version"], "mode": run["mode"], "records_checked": run["records_checked"]} for run in output["runs"]],
        "output": str(args.output.resolve()),
    }, indent=2))


if __name__ == "__main__":
    main()
