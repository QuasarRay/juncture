"""Check SqliteSaver caller connection and disk checkpoint round-trips."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

from langgraph.checkpoint.base import copy_checkpoint, empty_checkpoint

from langgraph.checkpoint.sqlite import SqliteSaver


def checkpoint(
    checkpoint_id: str,
    answer: object,
    version: str,
) -> dict:
    result = empty_checkpoint()
    result.update(
        {
            "id": checkpoint_id,
            "ts": "2026-03-04T05:06:07+00:00",
            "channel_values": {"answer": answer},
            "channel_versions": {"answer": version},
            "versions_seen": {"worker": {"answer": version}},
            "pending_sends": [b"send\x00bytes"],
            "updated_channels": ["answer"],
        }
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    assert copy_checkpoint(empty_checkpoint())

    thread_id = "sqlite-roundtrip-thread"
    temporary_directory = tempfile.TemporaryDirectory()
    database_path = Path(temporary_directory.name) / "checkpoint.sqlite"
    connection = sqlite3.connect(database_path)
    saver = SqliteSaver(connection)

    root = saver.put(
        {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}},
        checkpoint("checkpoint-1", b"root\x00\xffbytes", "v1"),
        {"source": "input", "step": -1, "label": "root"},
        {"answer": "v1"},
    )
    child = saver.put(
        root,
        checkpoint("checkpoint-2", {"nested": [1, b"child\x00bytes"]}, "v2"),
        {"source": "loop", "step": 0, "label": "child"},
        {"answer": "v2"},
    )
    inner = saver.put(
        {"configurable": {"thread_id": thread_id, "checkpoint_ns": "inner"}},
        checkpoint("checkpoint-1", b"inner\x00bytes", "inner-v1"),
        {"source": "input", "step": -1, "label": "inner"},
        {"answer": "inner-v1"},
    )
    pending = {"payload": b"pending\x00\xffbytes"}
    saver.put_writes(child, [("answer", pending)], "task-child", "~node child")

    explicit_root = saver.get_tuple(root)
    explicit_child = saver.get_tuple(child)
    head = saver.get_tuple({"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}})
    inner_head = saver.get_tuple(
        {"configurable": {"thread_id": thread_id, "checkpoint_ns": "inner"}}
    )
    assert explicit_root is not None
    assert explicit_child is not None
    assert head is not None
    assert inner_head is not None
    assert explicit_root.checkpoint["channel_values"] == {"answer": b"root\x00\xffbytes"}
    assert explicit_root.metadata == {"source": "input", "step": -1, "label": "root"}
    assert explicit_root.parent_config is None
    assert explicit_child.checkpoint["channel_values"] == {
        "answer": {"nested": [1, b"child\x00bytes"]}
    }
    assert explicit_child.metadata == {"source": "loop", "step": 0, "label": "child"}
    assert explicit_child.parent_config == root
    assert explicit_child.pending_writes == [("task-child", "answer", pending)]
    assert head.checkpoint["id"] == "checkpoint-2"
    assert head.pending_writes == explicit_child.pending_writes
    assert inner_head.checkpoint["id"] == "checkpoint-1"
    assert inner_head.checkpoint["channel_values"] == {"answer": b"inner\x00bytes"}
    assert inner_head.config == inner

    connection.close()
    reopened_connection = sqlite3.connect(database_path)
    try:
        reopened = SqliteSaver(reopened_connection)
        reopened_root = reopened.get_tuple(root)
        reopened_child = reopened.get_tuple(child)
        reopened_head = reopened.get_tuple(
            {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}}
        )
        reopened_inner = reopened.get_tuple(
            {"configurable": {"thread_id": thread_id, "checkpoint_ns": "inner"}}
        )
        assert reopened_root is not None
        assert reopened_child is not None
        assert reopened_head is not None
        assert reopened_inner is not None
        assert reopened_root.checkpoint["channel_values"] == explicit_root.checkpoint[
            "channel_values"
        ]
        assert reopened_root.metadata == explicit_root.metadata
        assert reopened_child.checkpoint == explicit_child.checkpoint
        assert reopened_child.metadata == explicit_child.metadata
        assert reopened_child.parent_config == root
        assert reopened_child.pending_writes == explicit_child.pending_writes
        assert reopened_head.checkpoint["id"] == "checkpoint-2"
        assert reopened_inner.checkpoint["channel_values"] == {
            "answer": b"inner\x00bytes"
        }
    finally:
        reopened_connection.close()

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "caller_supplied_connection": "pass",
                "explicit_id_and_head_reads": "pass",
                "namespace_isolation": "pass",
                "bytes_metadata_pending_writes_parent": "pass",
                "close_and_reopen_roundtrip": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
