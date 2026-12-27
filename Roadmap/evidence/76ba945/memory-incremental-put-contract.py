"""Check incremental InMemorySaver PUT channel and metadata behavior."""

from __future__ import annotations

import argparse
import json
import sys

from langgraph.checkpoint.base import copy_checkpoint
from langgraph.checkpoint.memory import InMemorySaver

from langgraph.pregel._checkpoint import empty_checkpoint


def checkpoint(
    checkpoint_id: str,
    values: dict[str, str],
    versions: dict[str, str],
    versions_seen: dict[str, dict[str, str]],
) -> dict:
    result = empty_checkpoint()
    result.update(
        {
            "id": checkpoint_id,
            "ts": "2026-01-02T03:04:05+00:00",
            "channel_values": values,
            "channel_versions": versions,
            "versions_seen": versions_seen,
            "pending_sends": [],
            "updated_channels": list(values),
        }
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()

    # Exercise the native copy projection when it is present in this process.
    assert copy_checkpoint(empty_checkpoint())
    saver = InMemorySaver()
    thread_id = "incremental-thread"
    root_config = {
        "configurable": {
            "thread_id": thread_id,
            "checkpoint_ns": "",
            "__private_value": "excluded",
            "checkpoint_map": {"excluded": "from-metadata"},
            "config_label": "config\u0000label",
            "priority": 2,
            "ignored_object": {"nested": "value"},
        },
        "metadata": {
            "run_id": "config-run",
            "metadata_label": "metadata\u0000label",
        },
    }
    root = checkpoint(
        "cp-1",
        {"stable": "stable-v1", "removed": "removed-v1"},
        {"stable": "v1", "removed": "v1"},
        {"worker": {"stable": "v1", "removed": "v1"}},
    )
    root_metadata = {
        "source": "input\u0000source",
        "step": -1,
        "run_id": "explicit-run",
    }
    root_saved = saver.put(
        root_config, root, root_metadata, root["channel_versions"]
    )

    # Mutating caller-owned data after put must not rewrite the saved record.
    root["channel_versions"]["stable"] = "caller-mutated"
    root["versions_seen"]["worker"]["stable"] = "caller-mutated"
    root["channel_values"]["stable"] = "caller-mutated"

    incremental = checkpoint(
        "cp-2",
        {"added": "added-v1"},
        {"stable": "v1", "added": "v1"},
        {"worker": {"stable": "v1", "added": "v1"}},
    )
    incremental_saved = saver.put(
        root_saved,
        incremental,
        {"source": "loop", "step": 0},
        {"added": "v1"},
    )
    incremental["versions_seen"]["worker"]["added"] = "caller-mutated"

    removed = checkpoint(
        "cp-3",
        {},
        {"stable": "v1"},
        {"worker": {"stable": "v1"}},
    )
    removed_saved = saver.put(
        incremental_saved,
        removed,
        {"source": "loop", "step": 1},
        {},
    )

    root_read = saver.get_tuple(root_saved)
    incremental_read = saver.get_tuple(incremental_saved)
    removed_read = saver.get_tuple(removed_saved)
    assert root_read is not None
    assert incremental_read is not None
    assert removed_read is not None

    assert root_read.checkpoint["channel_values"] == {
        "stable": "stable-v1",
        "removed": "removed-v1",
    }
    assert root_read.checkpoint["channel_versions"] == {
        "stable": "v1",
        "removed": "v1",
    }
    assert root_read.checkpoint["versions_seen"] == {
        "worker": {"stable": "v1", "removed": "v1"}
    }
    assert incremental_read.checkpoint["channel_values"] == {
        "stable": "stable-v1",
        "added": "added-v1",
    }
    assert incremental_read.checkpoint["channel_versions"] == {
        "stable": "v1",
        "added": "v1",
    }
    assert incremental_read.checkpoint["versions_seen"] == {
        "worker": {"stable": "v1", "added": "v1"}
    }
    assert removed_read.checkpoint["channel_values"] == {"stable": "stable-v1"}
    assert removed_read.checkpoint["channel_versions"] == {"stable": "v1"}
    assert removed_read.checkpoint["versions_seen"] == {"worker": {"stable": "v1"}}

    assert root_read.metadata == {
        "source": "inputsource",
        "step": -1,
        "run_id": "explicit-run",
        "metadata_label": "metadatalabel",
        "config_label": "configlabel",
        "priority": 2,
    }
    assert incremental_read.metadata == {"source": "loop", "step": 0}

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "unchanged_channel_version": "pass",
                "channel_addition_and_removal": "pass",
                "versions_seen": "pass",
                "older_checkpoint_isolation": "pass",
                "metadata_merge_and_sanitization": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
