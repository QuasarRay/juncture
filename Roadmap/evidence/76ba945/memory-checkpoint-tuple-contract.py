"""Check InMemorySaver PUT and GET_TUPLE namespace and parent behavior."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys

from langgraph.checkpoint.base import copy_checkpoint
from langgraph.checkpoint.memory import InMemorySaver

from langgraph.pregel._checkpoint import empty_checkpoint


def checkpoint(checkpoint_id: str, value: str, version: str) -> dict:
    result = empty_checkpoint()
    result.update(
        {
            "id": checkpoint_id,
            "ts": f"2026-01-02T03:04:{version[-1]}+00:00",
            "channel_values": {"answer": value},
            "channel_versions": {"answer": version},
            "versions_seen": {"worker": {"answer": version}},
            "pending_sends": [],
            "updated_channels": ["answer"],
        }
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()

    # Load the optional projection in the native run while retaining the same
    # checkpoint value for the storage checks below.
    assert copy_checkpoint(empty_checkpoint())
    saver = InMemorySaver()
    thread_id = "thread-shared"
    root_config = {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}}
    inner_config = {"configurable": {"thread_id": thread_id, "checkpoint_ns": "inner"}}

    first = checkpoint("checkpoint-1", "root-one", "v1")
    first_metadata = {"source": "input", "step": 0}
    first_config = saver.put(root_config, first, first_metadata, first["channel_versions"])
    assert first_config == {
        "configurable": {
            "thread_id": thread_id,
            "checkpoint_ns": "",
            "checkpoint_id": "checkpoint-1",
        }
    }
    first_read = saver.get_tuple(first_config)
    assert first_read is not None
    assert first_read.checkpoint["channel_values"] == {"answer": "root-one"}
    assert first_read.metadata == first_metadata
    assert first_read.parent_config is None

    second = checkpoint("checkpoint-2", "root-two", "v2")
    second_metadata = {"source": "loop", "step": 1}
    second_config = saver.put(
        first_config, second, second_metadata, second["channel_versions"]
    )
    second_read = saver.get_tuple(second_config)
    assert second_read is not None
    assert second_read.parent_config == first_config
    assert second_read.metadata == second_metadata

    latest = saver.get_tuple(root_config)
    assert latest is not None
    assert latest.checkpoint["id"] == "checkpoint-2"
    assert latest.checkpoint["channel_values"] == {"answer": "root-two"}
    assert saver.get_tuple(first_config).checkpoint["id"] == "checkpoint-1"

    retry = checkpoint("checkpoint-2", "root-two-retry", "v3")
    retry_metadata = {"source": "loop", "step": 1, "retry": True}
    retry_config = saver.put(
        first_config, retry, retry_metadata, retry["channel_versions"]
    )
    assert retry_config == second_config
    assert len(saver.storage[thread_id][""]) == 2
    retried = saver.get_tuple(second_config)
    assert retried is not None
    assert retried.checkpoint["channel_values"] == {"answer": "root-two-retry"}
    assert retried.metadata == retry_metadata
    assert retried.parent_config == first_config

    inner = checkpoint("checkpoint-1", "inner-one", "inner-v1")
    inner_metadata = {"source": "input", "namespace": "inner"}
    inner_saved_config = saver.put(
        inner_config, inner, inner_metadata, inner["channel_versions"]
    )
    inner_read = saver.get_tuple(inner_saved_config)
    assert inner_read is not None
    assert inner_read.checkpoint["channel_values"] == {"answer": "inner-one"}
    assert inner_read.metadata == inner_metadata
    assert inner_read.parent_config is None
    assert saver.get_tuple(first_config).checkpoint["channel_values"] == {
        "answer": "root-one"
    }

    async def verify_async_gets() -> None:
        async_root = await saver.aget_tuple(second_config)
        async_inner = await saver.aget_tuple(inner_saved_config)
        assert async_root is not None and async_root.checkpoint["id"] == "checkpoint-2"
        assert async_root.checkpoint["channel_values"] == {"answer": "root-two-retry"}
        assert async_inner is not None
        assert async_inner.checkpoint["channel_values"] == {"answer": "inner-one"}

    asyncio.run(verify_async_gets())
    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "derived_config": "pass",
                "explicit_and_latest_get": "pass",
                "same_id_retry": "pass",
                "parent_link": "pass",
                "namespace_isolation": "pass",
                "async_get": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
