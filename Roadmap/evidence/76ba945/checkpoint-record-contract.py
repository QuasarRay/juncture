"""Check Checkpoint copies, optional-field presence, and tuple metadata."""

from __future__ import annotations

import argparse
import json
import sys

from langgraph.checkpoint.base import (
    Checkpoint,
    CheckpointMetadata,
    CheckpointTuple,
    copy_checkpoint,
)
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from langgraph.pregel._checkpoint import empty_checkpoint


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()

    serde = JsonPlusSerializer(pickle_fallback=False)
    assert set(Checkpoint.__annotations__) == {
        "v",
        "id",
        "ts",
        "channel_values",
        "channel_versions",
        "versions_seen",
        "updated_channels",
    }
    assert CheckpointTuple._fields == (
        "config",
        "checkpoint",
        "metadata",
        "parent_config",
        "pending_writes",
    )

    empty = empty_checkpoint()
    empty_restored = serde.loads_typed(serde.dumps_typed(empty))
    assert empty_restored == empty
    assert "pending_sends" not in empty_restored
    assert "updated_channels" not in empty_restored

    empty_copy = copy_checkpoint(empty_restored)
    assert set(empty_copy) == {
        "v",
        "ts",
        "id",
        "channel_values",
        "channel_versions",
        "versions_seen",
        "pending_sends",
        "updated_channels",
    }
    assert empty_copy["pending_sends"] == []
    assert empty_copy["updated_channels"] is None

    full: Checkpoint = {
        "v": 4,
        "id": "checkpoint-1",
        "ts": "2026-01-02T03:04:05+00:00",
        "channel_values": {"answer": 42},
        "channel_versions": {"answer": 3},
        "versions_seen": {"worker": {"answer": 3}},
        "pending_sends": ["send-1"],
        "updated_channels": [],
    }
    restored = serde.loads_typed(serde.dumps_typed(full))
    assert restored == full
    full_copy = copy_checkpoint(restored)
    assert full_copy == full
    assert full_copy["channel_values"] is not restored["channel_values"]
    assert full_copy["channel_versions"] is not restored["channel_versions"]
    assert full_copy["versions_seen"] is not restored["versions_seen"]
    assert full_copy["versions_seen"]["worker"] is not restored["versions_seen"]["worker"]
    assert full_copy["pending_sends"] is not restored["pending_sends"]
    assert full_copy["updated_channels"] is restored["updated_channels"]

    config = {
        "configurable": {
            "thread_id": "thread-1",
            "checkpoint_ns": "scope",
            "checkpoint_id": "checkpoint-1",
        }
    }
    parent_config = {
        "configurable": {
            "thread_id": "thread-1",
            "checkpoint_ns": "scope",
            "checkpoint_id": "checkpoint-0",
        }
    }
    metadata: CheckpointMetadata = {"source": "loop", "step": 3, "run_id": "run-1"}
    pending_writes = [("task-1", "answer", 42)]
    checkpoint_tuple = CheckpointTuple(
        config, restored, metadata, parent_config, pending_writes
    )
    assert checkpoint_tuple.config["configurable"]["checkpoint_ns"] == "scope"
    assert checkpoint_tuple.checkpoint == full
    assert checkpoint_tuple.metadata == metadata
    assert checkpoint_tuple.parent_config == parent_config
    assert checkpoint_tuple.pending_writes == pending_writes

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "empty_record": "pass",
                "full_record": "pass",
                "tuple_fields": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
