"""Check InMemorySaver list order, filters, before, and pagination."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys

from langgraph.checkpoint.base import copy_checkpoint
from langgraph.checkpoint.memory import InMemorySaver

from langgraph.pregel._checkpoint import empty_checkpoint


def checkpoint(checkpoint_id: str, ts: str) -> dict:
    result = empty_checkpoint()
    result["id"] = checkpoint_id
    result["ts"] = ts
    return result


def checkpoint_ids(tuples: list) -> list[str]:
    return [item.config["configurable"]["checkpoint_id"] for item in tuples]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()

    assert copy_checkpoint(empty_checkpoint())
    saver = InMemorySaver()
    root = {"configurable": {"thread_id": "list-thread", "checkpoint_ns": ""}}
    rows = [
        ("cp-1", "2026-12-31T23:59:59+00:00", {"kind": "blue", "rank": 1}),
        ("cp-2", "2026-06-30T12:00:00+00:00", {"kind": "blue", "rank": 2}),
        ("cp-3", "2026-01-01T00:00:01+00:00", {"kind": "red", "rank": 3}),
    ]
    for checkpoint_id, ts, metadata in rows:
        saver.put(root, checkpoint(checkpoint_id, ts), metadata, {})

    other_namespace = {
        "configurable": {"thread_id": "other-thread", "checkpoint_ns": "inner"}
    }
    saver.put(
        other_namespace,
        checkpoint("other-1", "2025-01-01T00:00:00+00:00"),
        {"kind": "blue", "rank": 4},
        {},
    )

    descending = list(saver.list(root))
    assert checkpoint_ids(descending) == ["cp-3", "cp-2", "cp-1"]
    assert [item.checkpoint["ts"] for item in descending] == [
        "2026-01-01T00:00:01+00:00",
        "2026-06-30T12:00:00+00:00",
        "2026-12-31T23:59:59+00:00",
    ]

    global_items = list(saver.list(None))
    assert len(global_items) == 4
    assert {
        (
            item.config["configurable"]["thread_id"],
            item.config["configurable"]["checkpoint_ns"],
            item.config["configurable"]["checkpoint_id"],
        )
        for item in global_items
    } == {
        ("list-thread", "", "cp-1"),
        ("list-thread", "", "cp-2"),
        ("list-thread", "", "cp-3"),
        ("other-thread", "inner", "other-1"),
    }

    before = {
        "configurable": {
            "thread_id": "list-thread",
            "checkpoint_ns": "",
            "checkpoint_id": "cp-3",
        }
    }
    assert checkpoint_ids(list(saver.list(root, before=before))) == ["cp-2", "cp-1"]
    assert checkpoint_ids(list(saver.list(root, limit=2))) == ["cp-3", "cp-2"]
    assert checkpoint_ids(list(saver.list(root, filter={"kind": "blue"}))) == [
        "cp-2",
        "cp-1",
    ]
    assert checkpoint_ids(
        list(saver.list(root, filter={"kind": "blue"}, limit=1))
    ) == ["cp-2"]
    assert checkpoint_ids(
        list(saver.list(root, filter={"kind": "blue"}, before=before, limit=1))
    ) == ["cp-2"]
    assert list(saver.list(root, limit=0)) == []

    async def verify_async_listing() -> None:
        async_items = [
            item
            async for item in saver.alist(root, filter={"kind": "blue"}, limit=2)
        ]
        assert checkpoint_ids(async_items) == ["cp-2", "cp-1"]

    asyncio.run(verify_async_listing())

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "id_order_with_inverted_timestamps": "pass",
                "global_all_namespaces": "pass",
                "before_exclusion": "pass",
                "metadata_filter": "pass",
                "filter_before_limit": "pass",
                "combined_before_filter_limit": "pass",
                "zero_limit": "pass",
                "async_list": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
