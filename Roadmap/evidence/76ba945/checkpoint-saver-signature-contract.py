"""Check checkpoint saver sync and async API signatures and task paths."""

from __future__ import annotations

import argparse
import asyncio
import inspect
import json
import sys

from langgraph.checkpoint.base import BaseCheckpointSaver, copy_checkpoint
from langgraph.checkpoint.memory import InMemorySaver

from langgraph.pregel._checkpoint import empty_checkpoint

EXPECTED = {
    "put": ("self", "config", "checkpoint", "metadata", "new_versions"),
    "put_writes": ("self", "config", "writes", "task_id", "task_path"),
    "aput": ("self", "config", "checkpoint", "metadata", "new_versions"),
    "aput_writes": ("self", "config", "writes", "task_id", "task_path"),
}


def check_signatures() -> None:
    for owner in (BaseCheckpointSaver, InMemorySaver):
        for name, expected in EXPECTED.items():
            method = getattr(owner, name)
            signature = inspect.signature(method)
            assert tuple(signature.parameters) == expected, (owner, name, signature)
            assert inspect.iscoroutinefunction(method) is name.startswith("a")
            if name.endswith("put_writes"):
                assert signature.parameters["task_path"].default == ""
            else:
                assert signature.parameters.get("task_path") is None


def verify_stored_paths() -> None:
    saver = InMemorySaver()
    checkpoint = empty_checkpoint()
    config = {"configurable": {"thread_id": "sync-thread", "checkpoint_ns": ""}}
    stored = saver.put(config, checkpoint, {}, checkpoint["channel_versions"])
    checkpoint_id = stored["configurable"]["checkpoint_id"]

    saver.put_writes(stored, [("answer", 1)], "legacy-call")
    legacy = saver.writes[("sync-thread", "", checkpoint_id)][("legacy-call", 0)]
    assert legacy[3] == ""

    saver.put_writes(stored, [("answer", 2)], "path-call", "node/a")
    explicit = saver.writes[("sync-thread", "", checkpoint_id)][("path-call", 0)]
    assert explicit[3] == "node/a"


async def verify_async_paths() -> None:
    saver = InMemorySaver()
    checkpoint = empty_checkpoint()
    config = {"configurable": {"thread_id": "async-thread", "checkpoint_ns": ""}}
    stored = await saver.aput(config, checkpoint, {}, checkpoint["channel_versions"])
    checkpoint_id = stored["configurable"]["checkpoint_id"]

    await saver.aput_writes(stored, [("answer", 3)], "async-call", "node/b")
    saved = saver.writes[("async-thread", "", checkpoint_id)][("async-call", 0)]
    assert saved[3] == "node/b"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()

    check_signatures()
    verify_stored_paths()
    asyncio.run(verify_async_paths())
    assert copy_checkpoint(empty_checkpoint())
    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "signatures": "pass",
                "sync_paths": "pass",
                "async_paths": "pass",
                "native_projection": projected,
            }
        )
    )


if __name__ == "__main__":
    main()
