"""Check InMemorySaver delete_thread cleanup and thread isolation."""

from __future__ import annotations

import argparse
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
            "ts": "2026-01-02T03:04:05+00:00",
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

    assert copy_checkpoint(empty_checkpoint())
    saver = InMemorySaver()
    thread_a = "delete-thread-a"
    thread_b = "keep-thread-b"

    a_root = saver.put(
        {"configurable": {"thread_id": thread_a, "checkpoint_ns": ""}},
        checkpoint("a-root", "a-root-value", "a-v1"),
        {"owner": "a"},
        {"answer": "a-v1"},
    )
    a_inner = saver.put(
        {"configurable": {"thread_id": thread_a, "checkpoint_ns": "inner"}},
        checkpoint("a-inner", "a-inner-value", "a-v1"),
        {"owner": "a"},
        {"answer": "a-v1"},
    )
    b_root = saver.put(
        {"configurable": {"thread_id": thread_b, "checkpoint_ns": ""}},
        checkpoint("b-root", "b-root-value", "b-v1"),
        {"owner": "b"},
        {"answer": "b-v1"},
    )
    b_inner = saver.put(
        {"configurable": {"thread_id": thread_b, "checkpoint_ns": "inner"}},
        checkpoint("b-inner", "b-inner-value", "b-v1"),
        {"owner": "b"},
        {"answer": "b-v1"},
    )
    saver.put_writes(a_root, [("answer", "a-write")], "a-task")
    saver.put_writes(a_inner, [("answer", "a-inner-write")], "a-inner-task")
    saver.put_writes(b_root, [("answer", "b-write")], "b-task", task_path="b/root")
    saver.put_writes(
        b_inner,
        [("answer", "b-inner-write")],
        "b-inner-task",
        task_path="b/inner",
    )

    # These stores use the same three-part key shape: (thread, namespace, id).
    a_transcript_key = (thread_a, "", "a-transcript")
    b_transcript_key = (thread_b, "", "b-transcript")
    saver.transcripts[a_transcript_key] = None
    saver.transcript_entries[a_transcript_key] = {
        1: ("a-message", saver.serde.dumps_typed("a-entry"))
    }
    saver.transcripts[b_transcript_key] = None
    saver.transcript_entries[b_transcript_key] = {
        1: ("b-message", saver.serde.dumps_typed("b-entry"))
    }

    # A missing read creates a lazy defaultdict namespace that deletion must
    # remove along with populated namespaces and all auxiliary records.
    missing = saver.get_tuple(
        {
            "configurable": {
                "thread_id": thread_a,
                "checkpoint_ns": "created-on-read",
                "checkpoint_id": "missing",
            }
        }
    )
    assert missing is None
    assert "created-on-read" in saver.storage[thread_a]

    for key in saver.writes:
        assert len(key) == 3 and isinstance(key[0], str) and isinstance(key[1], str)
    for key in saver.blobs:
        assert len(key) == 4 and isinstance(key[0], str) and isinstance(key[1], str)
    for key in saver.transcripts:
        assert len(key) == 3 and isinstance(key[0], str) and isinstance(key[1], str)
    for key in saver.transcript_entries:
        assert len(key) == 3 and isinstance(key[0], str) and isinstance(key[1], str)

    saver.delete_thread(thread_a)
    assert thread_a not in saver.storage
    assert all(key[0] != thread_a for key in saver.writes)
    assert all(key[0] != thread_a for key in saver.blobs)
    assert all(key[0] != thread_a for key in saver.transcripts)
    assert all(key[0] != thread_a for key in saver.transcript_entries)

    b_root_read = saver.get_tuple(b_root)
    b_inner_read = saver.get_tuple(b_inner)
    assert b_root_read is not None
    assert b_inner_read is not None
    assert b_root_read.checkpoint["channel_values"] == {"answer": "b-root-value"}
    assert b_root_read.pending_writes == [("b-task", "answer", "b-write")]
    assert b_inner_read.checkpoint["channel_values"] == {"answer": "b-inner-value"}
    assert b_inner_read.pending_writes == [
        ("b-inner-task", "answer", "b-inner-write")
    ]
    assert saver.transcripts[b_transcript_key] is None
    assert saver.serde.loads_typed(saver.transcript_entries[b_transcript_key][1][1]) == (
        "b-entry"
    )

    saver.delete_thread(thread_a)
    assert thread_a not in saver.storage
    assert saver.get_tuple(b_root) is not None
    assert saver.get_tuple(b_inner) is not None
    assert all(key[0] == thread_b for key in saver.writes)
    assert all(key[0] == thread_b for key in saver.blobs)

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "all_thread_a_namespaces_deleted": "pass",
                "lazy_namespace_deleted": "pass",
                "writes_blobs_and_transcripts_deleted": "pass",
                "tuple_key_shape": "pass",
                "thread_b_values_and_writes_preserved": "pass",
                "repeated_delete_is_harmless": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
