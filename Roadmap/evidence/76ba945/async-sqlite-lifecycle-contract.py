"""Check AsyncSqliteSaver connection ownership and event-loop behavior."""

from __future__ import annotations

import argparse
import asyncio
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

import aiosqlite
from langgraph.checkpoint.base import copy_checkpoint, empty_checkpoint

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver


def checkpoint(checkpoint_id: str, value: str) -> dict:
    result = empty_checkpoint()
    result.update(
        {
            "id": checkpoint_id,
            "ts": "2026-03-04T05:06:07+00:00",
            "channel_values": {"answer": value},
            "channel_versions": {"answer": "v1"},
            "versions_seen": {"worker": {"answer": "v1"}},
            "pending_sends": [],
            "updated_channels": ["answer"],
        }
    )
    return result


async def verify() -> dict[str, str]:
    with tempfile.TemporaryDirectory() as temporary_directory:
        database_path = Path(temporary_directory) / "external.sqlite"
        async with aiosqlite.connect(database_path) as connection:
            saver = AsyncSqliteSaver(connection)
            thread_config = {
                "configurable": {"thread_id": "async-sqlite", "checkpoint_ns": ""}
            }
            root = await saver.aput(
                thread_config,
                checkpoint("async-1", "first"),
                {"source": "input"},
                {"answer": "v1"},
            )
            child = await saver.aput(
                root,
                checkpoint("async-2", "second"),
                {"source": "loop"},
                {"answer": "v1"},
            )
            await saver.aput_writes(
                child, [("answer", {"pending": b"async\x00bytes"})], "async-task", "node/a"
            )
            loaded = await saver.aget_tuple(child)
            assert loaded is not None
            assert loaded.checkpoint["channel_values"] == {"answer": "second"}
            assert loaded.parent_config == root
            assert loaded.pending_writes == [
                ("async-task", "answer", {"pending": b"async\x00bytes"})
            ]
            async_items = [item async for item in saver.alist(thread_config)]
            assert [item.checkpoint["id"] for item in async_items] == ["async-2", "async-1"]

            try:
                saver.get_tuple(child)
            except asyncio.InvalidStateError as error:
                assert "Synchronous calls to AsyncSqliteSaver" in str(error)
            else:
                raise AssertionError("sync get_tuple did not reject loop-thread use")

            try:
                next(saver.list(child))
            except asyncio.InvalidStateError as error:
                assert "Synchronous calls to AsyncSqliteSaver" in str(error)
            else:
                raise AssertionError("sync list did not reject loop-thread use")

            async with connection.execute("SELECT 1") as cursor:
                assert await cursor.fetchone() == (1,)

        managed_path = Path(temporary_directory) / "managed.sqlite"
        async with AsyncSqliteSaver.from_conn_string(str(managed_path)) as managed_saver:
            await managed_saver.aput(
                {"configurable": {"thread_id": "managed", "checkpoint_ns": ""}},
                checkpoint("managed-1", "managed-value"),
                {},
                {"answer": "v1"},
            )
            owned_connection = managed_saver.conn

        try:
            await owned_connection.execute("SELECT 1")
        except (ValueError, sqlite3.Error):
            connection_closed = True
        else:
            connection_closed = False
        assert connection_closed

    return {
        "actual_aiosqlite_connection": "pass",
        "async_iteration": "pass",
        "sync_loop_rejection": "pass",
        "externally_owned_connection_preserved": "pass",
        "factory_context_closes_owned_connection": "pass",
        "pending_writes_and_parent": "pass",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    assert copy_checkpoint(empty_checkpoint())
    results = asyncio.run(verify())
    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(json.dumps({**results, "native_projection": projected}, sort_keys=True))


if __name__ == "__main__":
    main()
