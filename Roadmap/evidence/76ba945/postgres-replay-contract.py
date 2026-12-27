"""Check PostgreSQL checkpoint replay, blob and task-path persistence."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager, contextmanager
from uuid import uuid4

from langgraph.checkpoint.base import create_checkpoint, empty_checkpoint
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.checkpoint.serde.types import TASKS
from psycopg import AsyncConnection, Connection
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool, ConnectionPool

ADMIN_URI = "postgres://postgres:postgres@localhost:5441/postgres?sslmode=disable"
DATABASE_ROOT_URI = "postgres://postgres:postgres@localhost:5441/"


def _database_uri(database: str) -> str:
    return f"{DATABASE_ROOT_URI}{database}?sslmode=disable"


@contextmanager
def _sync_saver(mode: str, database_uri: str):
    connection_kwargs = {
        "autocommit": True,
        "prepare_threshold": 0,
        "row_factory": dict_row,
    }
    if mode == "pool":
        with ConnectionPool(
            database_uri,
            min_size=1,
            max_size=2,
            kwargs={"autocommit": True, "row_factory": dict_row},
        ) as pool:
            saver = PostgresSaver(pool)
            saver.setup()
            yield saver
        return

    with Connection.connect(database_uri, **connection_kwargs) as conn:
        saver = PostgresSaver(conn)
        saver.setup()
        if mode == "pipeline":
            with conn.pipeline() as pipe:
                yield PostgresSaver(conn, pipe=pipe)
        else:
            yield saver


@asynccontextmanager
async def _async_saver(mode: str, database_uri: str):
    connection_kwargs = {
        "autocommit": True,
        "prepare_threshold": 0,
        "row_factory": dict_row,
    }
    if mode == "pool":
        async with AsyncConnectionPool(
            database_uri,
            min_size=1,
            max_size=2,
            kwargs={"autocommit": True, "row_factory": dict_row},
        ) as pool:
            saver = AsyncPostgresSaver(pool)
            await saver.setup()
            yield saver
        return

    async with await AsyncConnection.connect(database_uri, **connection_kwargs) as conn:
        saver = AsyncPostgresSaver(conn)
        await saver.setup()
        if mode == "pipeline":
            async with conn.pipeline() as pipe:
                yield AsyncPostgresSaver(conn, pipe=pipe)
        else:
            yield saver


def _assert_sync_replay(saver: PostgresSaver, thread_id: str) -> None:
    config = {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}}
    first = empty_checkpoint()
    first["id"] = f"{thread_id}-0"
    first["channel_values"] = {
        "changed": {"revision": 0},
        "stable": {"revision": "kept"},
    }
    first["channel_versions"] = {"changed": "v0", "stable": "s0"}
    first_config = saver.put(config, first, {}, {"changed": "v0", "stable": "s0"})
    saver.put_writes(
        first_config,
        [(TASKS, "queued")],
        task_id="dispatcher",
        task_path="0/0",
    )

    second = create_checkpoint(first, {}, 1)
    second["id"] = f"{thread_id}-1"
    second["channel_values"]["changed"] = {"revision": 1}
    second["channel_versions"]["changed"] = "v1"
    second_config = saver.put(first_config, second, {}, {"changed": "v1"})
    saver.put_writes(
        second_config,
        [("answer", {"result": 42})],
        task_id="worker",
        task_path="1/0/0",
    )

    third = create_checkpoint(second, {}, 2)
    third["id"] = f"{thread_id}-2"
    third_config = saver.put(second_config, third, {}, {})

    latest = saver.get_tuple(third_config)
    assert latest is not None
    assert latest.checkpoint["channel_values"] == {
        "changed": {"revision": 1},
        "stable": {"revision": "kept"},
    }

    replay = saver.get_tuple(second_config)
    assert replay is not None
    assert replay.checkpoint["channel_values"][TASKS] == ["queued"]
    assert replay.pending_writes == [("worker", "answer", {"result": 42})]
    with saver._cursor() as cur:
        cur.execute(
            "SELECT task_path FROM checkpoint_writes "
            "WHERE thread_id = %s AND checkpoint_id = %s AND task_id = %s",
            (thread_id, second["id"], "worker"),
        )
        assert cur.fetchone()["task_path"] == "1/0/0"


async def _assert_async_replay(saver: AsyncPostgresSaver, thread_id: str) -> None:
    config = {"configurable": {"thread_id": thread_id, "checkpoint_ns": ""}}
    first = empty_checkpoint()
    first["id"] = f"{thread_id}-0"
    first["channel_values"] = {
        "changed": {"revision": 0},
        "stable": {"revision": "kept"},
    }
    first["channel_versions"] = {"changed": "v0", "stable": "s0"}
    first_config = await saver.aput(
        config, first, {}, {"changed": "v0", "stable": "s0"}
    )
    await saver.aput_writes(
        first_config,
        [(TASKS, "queued")],
        task_id="dispatcher",
        task_path="0/0",
    )

    second = create_checkpoint(first, {}, 1)
    second["id"] = f"{thread_id}-1"
    second["channel_values"]["changed"] = {"revision": 1}
    second["channel_versions"]["changed"] = "v1"
    second_config = await saver.aput(first_config, second, {}, {"changed": "v1"})
    await saver.aput_writes(
        second_config,
        [("answer", {"result": 42})],
        task_id="worker",
        task_path="1/0/0",
    )

    third = create_checkpoint(second, {}, 2)
    third["id"] = f"{thread_id}-2"
    third_config = await saver.aput(second_config, third, {}, {})

    latest = await saver.aget_tuple(third_config)
    assert latest is not None
    assert latest.checkpoint["channel_values"] == {
        "changed": {"revision": 1},
        "stable": {"revision": "kept"},
    }

    replay = await saver.aget_tuple(second_config)
    assert replay is not None
    assert replay.checkpoint["channel_values"][TASKS] == ["queued"]
    assert replay.pending_writes == [("worker", "answer", {"result": 42})]
    async with saver._cursor() as cur:
        await cur.execute(
            "SELECT task_path FROM checkpoint_writes "
            "WHERE thread_id = %s AND checkpoint_id = %s AND task_id = %s",
            (thread_id, second["id"], "worker"),
        )
        assert (await cur.fetchone())["task_path"] == "1/0/0"


async def _run_async_modes(database_uri: str, prefix: str) -> None:
    for mode in ("base", "pool", "pipeline"):
        async with _async_saver(mode, database_uri) as saver:
            await _assert_async_replay(saver, f"{prefix}-{mode}")


def main() -> None:
    database = f"juncture_replay_{uuid4().hex[:16]}"
    created = False
    try:
        with Connection.connect(ADMIN_URI, autocommit=True) as conn:
            conn.execute(f'CREATE DATABASE "{database}"')
            created = True
        database_uri = _database_uri(database)
        prefix = uuid4().hex
        for mode in ("base", "pool", "pipeline"):
            with _sync_saver(mode, database_uri) as saver:
                _assert_sync_replay(saver, f"{prefix}-{mode}")
        asyncio.run(_run_async_modes(database_uri, prefix))
    finally:
        if created:
            with Connection.connect(ADMIN_URI, autocommit=True) as conn:
                conn.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE datname = %s AND pid <> pg_backend_pid()",
                    (database,),
                )
                conn.execute(f'DROP DATABASE "{database}"')
    print("PostgreSQL replay, blob and task-path contracts passed")


if __name__ == "__main__":
    main()
