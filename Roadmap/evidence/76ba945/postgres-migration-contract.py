"""Check sync and async PostgreSQL checkpoint migration markers and data."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from uuid import uuid4

from langgraph.checkpoint.base import copy_checkpoint, empty_checkpoint
from psycopg import AsyncConnection, Connection, sql
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

ADMIN_URI = "postgres://postgres:postgres@localhost:5441/postgres?sslmode=disable"
MIGRATIONS = PostgresSaver.MIGRATIONS


def uri(database: str) -> str:
    return f"postgres://postgres:postgres@localhost:5441/{database}?sslmode=disable"


def create_database(database: str) -> None:
    with Connection.connect(ADMIN_URI, autocommit=True) as connection:
        connection.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database)))


def drop_database(database: str) -> None:
    with Connection.connect(ADMIN_URI, autocommit=True) as connection:
        connection.execute(
            sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(database))
        )


def markers_sync(connection: Connection) -> list[int]:
    rows = connection.execute(
        "SELECT v FROM checkpoint_migrations ORDER BY v"
    ).fetchall()
    return [row["v"] for row in rows]


def check_schema_sync(connection: Connection) -> None:
    rows = connection.execute(
        "SELECT table_name, column_name, data_type, is_nullable, column_default "
        "FROM information_schema.columns WHERE table_schema = current_schema()"
    ).fetchall()
    columns = {
        (row["table_name"], row["column_name"]): row
        for row in rows
    }
    expected = {
        ("checkpoint_migrations", "v"): ("integer", "NO"),
        ("checkpoints", "checkpoint"): ("jsonb", "NO"),
        ("checkpoints", "metadata"): ("jsonb", "NO"),
        ("checkpoint_blobs", "blob"): ("bytea", "YES"),
        ("checkpoint_writes", "blob"): ("bytea", "NO"),
        ("checkpoint_writes", "task_path"): ("text", "NO"),
    }
    for key, (data_type, nullable) in expected.items():
        row = columns[key]
        assert (row["data_type"], row["is_nullable"]) == (data_type, nullable)
    assert columns[("checkpoint_writes", "task_path")]["column_default"].startswith("''")


def verify_fresh_sync(database: str) -> None:
    with Connection.connect(uri(database), autocommit=True, prepare_threshold=0, row_factory=dict_row) as connection:
        saver = PostgresSaver(connection)
        saver.setup()
        expected_markers = list(range(len(MIGRATIONS)))
        assert markers_sync(connection) == expected_markers
        check_schema_sync(connection)
        saver.setup()
        assert markers_sync(connection) == expected_markers

        config = saver.put(
            {"configurable": {"thread_id": "sync-json", "checkpoint_ns": ""}},
            empty_checkpoint(),
            {"my_key": "\u0000abc"},
            {},
        )
        saved = saver.get_tuple(config)
        assert saved is not None
        assert saved.metadata["my_key"] == "abc"
        json_types = connection.execute(
            "SELECT jsonb_typeof(checkpoint) AS checkpoint_type, "
            "jsonb_typeof(metadata) AS metadata_type FROM checkpoints "
            "WHERE thread_id = %s",
            ("sync-json",),
        ).fetchone()
        assert json_types == {"checkpoint_type": "object", "metadata_type": "object"}


def verify_previous_sync(database: str) -> None:
    with Connection.connect(uri(database), autocommit=True, prepare_threshold=0, row_factory=dict_row) as connection:
        for version, migration in enumerate(MIGRATIONS[:-1]):
            connection.execute(migration)
            connection.execute(
                "INSERT INTO checkpoint_migrations (v) VALUES (%s)", (version,)
            )
            assert markers_sync(connection) == list(range(version + 1))

        connection.execute(
            "INSERT INTO checkpoints "
            "(thread_id, checkpoint_ns, checkpoint_id, type, checkpoint, metadata) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (
                "prior-thread",
                "",
                "prior-checkpoint",
                "json",
                Jsonb({"v": 1, "id": "prior-checkpoint", "channel_values": {}}),
                Jsonb({"source": "legacy"}),
            ),
        )
        connection.execute(
            "INSERT INTO checkpoint_writes "
            "(thread_id, checkpoint_ns, checkpoint_id, task_id, idx, channel, type, blob) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            ("prior-thread", "", "prior-checkpoint", "prior-task", 0, "answer", "bytes", b"old"),
        )

        saver = PostgresSaver(connection)
        saver.setup()
        assert markers_sync(connection) == list(range(len(MIGRATIONS)))
        check_schema_sync(connection)
        assert connection.execute(
            "SELECT task_id, task_path, blob FROM checkpoint_writes "
            "WHERE thread_id = %s",
            ("prior-thread",),
        ).fetchall() == [{"task_id": "prior-task", "task_path": "", "blob": b"old"}]
        assert connection.execute(
            "SELECT checkpoint ->> 'id' AS checkpoint_id, metadata ->> 'source' AS source "
            "FROM checkpoints WHERE thread_id = %s",
            ("prior-thread",),
        ).fetchall() == [{"checkpoint_id": "prior-checkpoint", "source": "legacy"}]


async def markers_async(connection: AsyncConnection) -> list[int]:
    cursor = await connection.execute(
        "SELECT v FROM checkpoint_migrations ORDER BY v"
    )
    rows = await cursor.fetchall()
    return [row["v"] for row in rows]


async def check_schema_async(connection: AsyncConnection) -> None:
    cursor = await connection.execute(
        "SELECT table_name, column_name, data_type, is_nullable, column_default "
        "FROM information_schema.columns WHERE table_schema = current_schema()"
    )
    rows = await cursor.fetchall()
    columns = {
        (row["table_name"], row["column_name"]): row
        for row in rows
    }
    expected = {
        ("checkpoint_migrations", "v"): ("integer", "NO"),
        ("checkpoints", "checkpoint"): ("jsonb", "NO"),
        ("checkpoints", "metadata"): ("jsonb", "NO"),
        ("checkpoint_blobs", "blob"): ("bytea", "YES"),
        ("checkpoint_writes", "blob"): ("bytea", "NO"),
        ("checkpoint_writes", "task_path"): ("text", "NO"),
    }
    for key, (data_type, nullable) in expected.items():
        row = columns[key]
        assert (row["data_type"], row["is_nullable"]) == (data_type, nullable)
    assert columns[("checkpoint_writes", "task_path")]["column_default"].startswith("''")


async def verify_fresh_async(database: str) -> None:
    async with await AsyncConnection.connect(
        uri(database), autocommit=True, prepare_threshold=0, row_factory=dict_row
    ) as connection:
        saver = AsyncPostgresSaver(connection)
        await saver.setup()
        expected_markers = list(range(len(MIGRATIONS)))
        assert await markers_async(connection) == expected_markers
        await check_schema_async(connection)
        await saver.setup()
        assert await markers_async(connection) == expected_markers

        config = await saver.aput(
            {"configurable": {"thread_id": "async-json", "checkpoint_ns": ""}},
            empty_checkpoint(),
            {"my_key": "\u0000abc"},
            {},
        )
        saved = await saver.aget_tuple(config)
        assert saved is not None
        assert saved.metadata["my_key"] == "abc"
        cursor = await connection.execute(
            "SELECT jsonb_typeof(checkpoint) AS checkpoint_type, "
            "jsonb_typeof(metadata) AS metadata_type FROM checkpoints "
            "WHERE thread_id = %s",
            ("async-json",),
        )
        assert await cursor.fetchone() == {
            "checkpoint_type": "object",
            "metadata_type": "object",
        }


async def verify_previous_async(database: str) -> None:
    async with await AsyncConnection.connect(
        uri(database), autocommit=True, prepare_threshold=0, row_factory=dict_row
    ) as connection:
        for version, migration in enumerate(MIGRATIONS[:-1]):
            await connection.execute(migration)
            await connection.execute(
                "INSERT INTO checkpoint_migrations (v) VALUES (%s)", (version,)
            )
            assert await markers_async(connection) == list(range(version + 1))

        await connection.execute(
            "INSERT INTO checkpoints "
            "(thread_id, checkpoint_ns, checkpoint_id, type, checkpoint, metadata) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (
                "prior-thread",
                "",
                "prior-checkpoint",
                "json",
                Jsonb({"v": 1, "id": "prior-checkpoint", "channel_values": {}}),
                Jsonb({"source": "legacy"}),
            ),
        )
        await connection.execute(
            "INSERT INTO checkpoint_writes "
            "(thread_id, checkpoint_ns, checkpoint_id, task_id, idx, channel, type, blob) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            ("prior-thread", "", "prior-checkpoint", "prior-task", 0, "answer", "bytes", b"old"),
        )

        saver = AsyncPostgresSaver(connection)
        await saver.setup()
        assert await markers_async(connection) == list(range(len(MIGRATIONS)))
        await check_schema_async(connection)
        cursor = await connection.execute(
            "SELECT task_id, task_path, blob FROM checkpoint_writes "
            "WHERE thread_id = %s",
            ("prior-thread",),
        )
        assert await cursor.fetchall() == [
            {"task_id": "prior-task", "task_path": "", "blob": b"old"}
        ]
        cursor = await connection.execute(
            "SELECT checkpoint ->> 'id' AS checkpoint_id, metadata ->> 'source' AS source "
            "FROM checkpoints WHERE thread_id = %s",
            ("prior-thread",),
        )
        assert await cursor.fetchall() == [
            {"checkpoint_id": "prior-checkpoint", "source": "legacy"}
        ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    assert copy_checkpoint(empty_checkpoint())
    assert PostgresSaver.MIGRATIONS == AsyncPostgresSaver.MIGRATIONS

    names = [f"juncture06_{uuid4().hex[:12]}" for _ in range(4)]
    for database in names:
        create_database(database)
    try:
        verify_fresh_sync(names[0])
        verify_previous_sync(names[1])
        asyncio.run(verify_fresh_async(names[2]))
        asyncio.run(verify_previous_async(names[3]))
    finally:
        for database in names:
            drop_database(database)

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "sync_fresh_markers_and_schema": "pass",
                "sync_prior_database_upgrade": "pass",
                "async_fresh_markers_and_schema": "pass",
                "async_prior_database_upgrade": "pass",
                "jsonb_and_embedded_null": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
