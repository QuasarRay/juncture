"""Check InMemorySaver pending writes and base fallback history behavior."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys

from langgraph.checkpoint.base import BaseCheckpointSaver, copy_checkpoint
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.types import ERROR, INTERRUPT, RESUME, SCHEDULED

from langgraph.pregel._checkpoint import empty_checkpoint


def checkpoint(checkpoint_id: str) -> dict:
    result = empty_checkpoint()
    result["id"] = checkpoint_id
    return result


class BaseFallbackSaver(InMemorySaver):
    """Use BaseCheckpointSaver's default sync and async history walkers."""

    get_delta_channel_history = BaseCheckpointSaver.get_delta_channel_history
    aget_delta_channel_history = BaseCheckpointSaver.aget_delta_channel_history


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()

    assert copy_checkpoint(empty_checkpoint())
    saver = InMemorySaver()
    thread_id = "pending-writes-thread"
    root = saver.put(
        {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}},
        checkpoint("checkpoint-main"),
        {},
        {},
    )
    saver.put_writes(
        root,
        [
            ("messages", "regular-zero"),
            (ERROR, "error-first"),
            (SCHEDULED, "scheduled-first"),
            (INTERRUPT, "interrupt-first"),
            (RESUME, "resume-first"),
            ("other", "regular-five"),
        ],
        "task-retry",
        task_path="middle",
    )
    saver.put_writes(
        root,
        [
            ("messages", "regular-overwrite"),
            (ERROR, "error-retry"),
            (SCHEDULED, "scheduled-retry"),
            (INTERRUPT, "interrupt-retry"),
            (RESUME, "resume-retry"),
            ("other", "other-overwrite"),
        ],
        "task-retry",
        task_path="middle",
    )
    saver.put_writes(
        root, [("messages", "task-b")], "task-b", task_path="a"
    )
    saver.put_writes(
        root,
        [("messages", "task-a"), ("summary", "task-a-summary")],
        "task-a",
        task_path="a",
    )
    saver.put_writes(
        root, [("messages", "task-z")], "task-z", task_path="z"
    )

    expected_pending = [
        ("task-a", "messages", "task-a"),
        ("task-a", "summary", "task-a-summary"),
        ("task-b", "messages", "task-b"),
        ("task-retry", RESUME, "resume-retry"),
        ("task-retry", INTERRUPT, "interrupt-retry"),
        ("task-retry", SCHEDULED, "scheduled-retry"),
        ("task-retry", ERROR, "error-retry"),
        ("task-retry", "messages", "regular-zero"),
        ("task-retry", "other", "regular-five"),
        ("task-z", "messages", "task-z"),
    ]
    tuple_read = saver.get_tuple(root)
    listed = list(saver.list(root))
    assert tuple_read is not None
    assert len(listed) == 1
    assert tuple_read.pending_writes == expected_pending
    assert listed[0].pending_writes == expected_pending
    assert listed[0].pending_writes == tuple_read.pending_writes
    stored = saver.writes[(thread_id, "", "checkpoint-main")]
    assert {key[1] for key in stored if key[0] == "task-retry"} == {
        -4,
        -3,
        -2,
        -1,
        0,
        5,
    }
    assert {value[3] for value in stored.values()} == {"a", "middle", "z"}

    fallback = BaseFallbackSaver()
    chain_thread = "fallback-thread"
    first = fallback.put(
        {"configurable": {"thread_id": chain_thread, "checkpoint_ns": ""}},
        checkpoint("chain-1"),
        {},
        {},
    )
    second = fallback.put(first, checkpoint("chain-2"), {}, {})
    target = fallback.put(second, checkpoint("chain-3"), {}, {})
    fallback.put_writes(first, [("messages", "first")], "first-task")
    fallback.put_writes(second, [("messages", "second")], "second-task")
    fallback.put_writes(target, [("messages", "target-pending")], "target-task")

    expected_history = {
        "messages": {
            "writes": [
                ("first-task", "messages", "first"),
                ("second-task", "messages", "second"),
            ]
        }
    }
    sync_history = fallback.get_delta_channel_history(
        config=target, channels=["messages"]
    )
    root_history = fallback.get_delta_channel_history(
        config=first, channels=["messages"]
    )
    assert sync_history == expected_history
    assert root_history == {"messages": {"writes": []}}

    async def verify_async_fallback() -> None:
        async_history = await fallback.aget_delta_channel_history(
            config=target, channels=["messages"]
        )
        async_root_history = await fallback.aget_delta_channel_history(
            config=first, channels=["messages"]
        )
        assert async_history == expected_history
        assert async_root_history == {"messages": {"writes": []}}

    asyncio.run(verify_async_fallback())

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "task_path_and_order": "pass",
                "ordinary_retry_keeps_first_write": "pass",
                "reserved_retry_replaces_write": "pass",
                "reserved_indices": "pass",
                "get_tuple_and_list_pending_writes": "pass",
                "base_sync_and_async_history_fallback": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
