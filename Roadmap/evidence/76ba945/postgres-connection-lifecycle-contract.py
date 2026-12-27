"""Exercise PostgreSQL saver connection modes against a disposable database."""

from __future__ import annotations

import asyncio
import warnings
from uuid import uuid4

from langgraph.checkpoint.base import create_checkpoint, empty_checkpoint
from langgraph.checkpoint.postgres import PostgresSaver, ShallowPostgresSaver
from langgraph.checkpoint.postgres.aio import (
    AsyncPostgresSaver,
    AsyncShallowPostgresSaver,
)
from psycopg import AsyncConnection, Connection
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool, ConnectionPool

ADMIN_URI = "postgres://postgres:postgres@localhost:5441/postgres?sslmode=disable"
DATABASE_ROOT_URI = "postgres://postgres:postgres@localhost:5441/"


class InjectedFailure(Exception):
    """Signal the rollback path after a write in an open transaction."""


def _database_uri(database: str) -> str:
    return f"{DATABASE_ROOT_URI}{database}?sslmode=disable"


def _checkpoint(step: int):
    return create_checkpoint(empty_checkpoint(), {}, step)


def _assert_pool_commit_rollback_and_return(database_uri: str) -> None:
    with ConnectionPool(
        database_uri,
        min_size=1,
        max_size=1,
        kwargs={"autocommit": True, "row_factory": dict_row},
    ) as pool:
        saver = PostgresSaver(pool)
        saver.setup()
        with saver._cursor() as cur:
            backend_pid = cur.execute("SELECT pg_backend_pid() AS pid").fetchone()[
                "pid"
            ]
            cur.execute("CREATE TEMP TABLE lifecycle_probe (value INTEGER NOT NULL)")
            try:
                with cur.connection.transaction():
                    cur.execute("INSERT INTO lifecycle_probe VALUES (1)")
                    raise InjectedFailure
            except InjectedFailure:
                pass
            else:
                raise AssertionError("the injected transaction failure did not escape")

            rolled_back = cur.execute(
                "SELECT count(*) AS count FROM lifecycle_probe"
            ).fetchone()["count"]
            assert rolled_back == 0, rolled_back
            with cur.connection.transaction():
                cur.execute("INSERT INTO lifecycle_probe VALUES (2)")
            committed = cur.execute(
                "SELECT count(*) AS count FROM lifecycle_probe"
            ).fetchone()["count"]
            assert committed == 1, committed

        # A single-connection pool must hand the healthy connection back after
        # the failed transaction; the temporary table makes identity observable.
        with saver._cursor() as cur:
            returned_pid = cur.execute("SELECT pg_backend_pid() AS pid").fetchone()[
                "pid"
            ]
            assert returned_pid == backend_pid, (backend_pid, returned_pid)
            assert (
                cur.execute("SELECT value FROM lifecycle_probe").fetchone()["value"]
                == 2
            )


def _assert_borrowed_and_pipeline_connections(database_uri: str) -> None:
    config = {"configurable": {"thread_id": "borrowed", "checkpoint_ns": ""}}
    checkpoint = _checkpoint(1)
    with Connection.connect(
        database_uri,
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    ) as conn:
        saver = PostgresSaver(conn)
        saver.setup()
        saved = saver.put(config, checkpoint, {}, {})
        assert saver.get_tuple(saved).checkpoint["id"] == checkpoint["id"]
        assert conn.execute("SELECT 1 AS usable").fetchone()["usable"] == 1
        assert not conn.closed

        with conn.pipeline() as pipe:
            piped_saver = PostgresSaver(conn, pipe=pipe)
            piped_config = {
                "configurable": {"thread_id": "pipeline", "checkpoint_ns": ""}
            }
            piped_checkpoint = _checkpoint(2)
            piped_saved = piped_saver.put(piped_config, piped_checkpoint, {}, {})
            pipe.sync()
            piped_tuple = piped_saver.get_tuple(piped_saved)
            assert piped_tuple is not None
            assert piped_tuple.checkpoint["id"] == piped_checkpoint["id"]
            pipe.sync()
        assert conn.execute("SELECT 1 AS usable").fetchone()["usable"] == 1
        assert not conn.closed


def _assert_shallow_history(database_uri: str) -> None:
    config = {"configurable": {"thread_id": "shallow", "checkpoint_ns": ""}}
    first = _checkpoint(1)
    second = _checkpoint(2)
    with Connection.connect(
        database_uri,
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    ) as conn:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            saver = ShallowPostgresSaver(conn)
        saver.setup()
        first_config = saver.put(config, first, {}, {})
        second_config = saver.put(first_config, second, {}, {})
        rows = list(saver.list(config))
        assert [row.checkpoint["id"] for row in rows] == [second["id"]]
        # Shallow reads return the current checkpoint even when the caller's
        # config names a checkpoint that was replaced.
        old_config = {
            "configurable": {
                "thread_id": "shallow",
                "checkpoint_ns": "",
                "checkpoint_id": first["id"],
            }
        }
        current = saver.get_tuple(old_config)
        assert current is not None
        assert current.checkpoint["id"] == second["id"]
        assert second_config["configurable"]["checkpoint_id"] == second["id"]


async def _assert_async_pool_commit_rollback_and_return(database_uri: str) -> None:
    async with AsyncConnectionPool(
        database_uri,
        min_size=1,
        max_size=1,
        kwargs={"autocommit": True, "row_factory": dict_row},
    ) as pool:
        saver = AsyncPostgresSaver(pool)
        await saver.setup()
        async with saver._cursor() as cur:
            await cur.execute("SELECT pg_backend_pid() AS pid")
            backend_pid = (await cur.fetchone())["pid"]
            await cur.execute(
                "CREATE TEMP TABLE lifecycle_probe (value INTEGER NOT NULL)"
            )
            try:
                async with cur.connection.transaction():
                    await cur.execute("INSERT INTO lifecycle_probe VALUES (1)")
                    raise InjectedFailure
            except InjectedFailure:
                pass
            else:
                raise AssertionError("the injected transaction failure did not escape")

            await cur.execute("SELECT count(*) AS count FROM lifecycle_probe")
            rolled_back = (await cur.fetchone())["count"]
            assert rolled_back == 0, rolled_back
            async with cur.connection.transaction():
                await cur.execute("INSERT INTO lifecycle_probe VALUES (2)")
            await cur.execute("SELECT count(*) AS count FROM lifecycle_probe")
            committed = (await cur.fetchone())["count"]
            assert committed == 1, committed

        async with saver._cursor() as cur:
            await cur.execute("SELECT pg_backend_pid() AS pid")
            returned_pid = (await cur.fetchone())["pid"]
            assert returned_pid == backend_pid, (backend_pid, returned_pid)
            await cur.execute("SELECT value FROM lifecycle_probe")
            assert (await cur.fetchone())["value"] == 2


async def _assert_async_borrowed_and_pipeline_connections(database_uri: str) -> None:
    config = {"configurable": {"thread_id": "borrowed-async", "checkpoint_ns": ""}}
    checkpoint = _checkpoint(1)
    async with await AsyncConnection.connect(
        database_uri,
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    ) as conn:
        saver = AsyncPostgresSaver(conn)
        await saver.setup()
        saved = await saver.aput(config, checkpoint, {}, {})
        restored = await saver.aget_tuple(saved)
        assert restored is not None
        assert restored.checkpoint["id"] == checkpoint["id"]
        cur = await conn.execute("SELECT 1 AS usable")
        assert (await cur.fetchone())["usable"] == 1
        assert not conn.closed

        async with conn.pipeline() as pipe:
            piped_saver = AsyncPostgresSaver(conn, pipe=pipe)
            piped_config = {
                "configurable": {
                    "thread_id": "pipeline-async",
                    "checkpoint_ns": "",
                }
            }
            piped_checkpoint = _checkpoint(2)
            piped_saved = await piped_saver.aput(piped_config, piped_checkpoint, {}, {})
            await pipe.sync()
            piped_tuple = await piped_saver.aget_tuple(piped_saved)
            assert piped_tuple is not None
            assert piped_tuple.checkpoint["id"] == piped_checkpoint["id"]
            await pipe.sync()
        cur = await conn.execute("SELECT 1 AS usable")
        assert (await cur.fetchone())["usable"] == 1
        assert not conn.closed


async def _assert_async_shallow_history(database_uri: str) -> None:
    config = {"configurable": {"thread_id": "shallow-async", "checkpoint_ns": ""}}
    first = _checkpoint(1)
    second = _checkpoint(2)
    async with await AsyncConnection.connect(
        database_uri,
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    ) as conn:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            saver = AsyncShallowPostgresSaver(conn)
        await saver.setup()
        first_config = await saver.aput(config, first, {}, {})
        second_config = await saver.aput(first_config, second, {}, {})
        rows = [row async for row in saver.alist(config)]
        assert [row.checkpoint["id"] for row in rows] == [second["id"]]
        old_config = {
            "configurable": {
                "thread_id": "shallow-async",
                "checkpoint_ns": "",
                "checkpoint_id": first["id"],
            }
        }
        current = await saver.aget_tuple(old_config)
        assert current is not None
        assert current.checkpoint["id"] == second["id"]
        assert second_config["configurable"]["checkpoint_id"] == second["id"]


async def _run_async_contracts(database_uri: str, shallow_database_uri: str) -> None:
    await _assert_async_pool_commit_rollback_and_return(database_uri)
    await _assert_async_borrowed_and_pipeline_connections(database_uri)
    await _assert_async_shallow_history(shallow_database_uri)


def main() -> None:
    database = f"juncture_contract_{uuid4().hex[:16]}"
    shallow_database = f"juncture_shallow_{uuid4().hex[:16]}"
    created: list[str] = []
    try:
        with Connection.connect(ADMIN_URI, autocommit=True) as conn:
            conn.execute(f'CREATE DATABASE "{database}"')
            created.append(database)
            conn.execute(f'CREATE DATABASE "{shallow_database}"')
            created.append(shallow_database)
        database_uri = _database_uri(database)
        shallow_database_uri = _database_uri(shallow_database)
        _assert_pool_commit_rollback_and_return(database_uri)
        _assert_borrowed_and_pipeline_connections(database_uri)
        _assert_shallow_history(shallow_database_uri)
        asyncio.run(_run_async_contracts(database_uri, shallow_database_uri))
    finally:
        for created_database in reversed(created):
            with Connection.connect(ADMIN_URI, autocommit=True) as conn:
                conn.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE datname = %s AND pid <> pg_backend_pid()",
                    (created_database,),
                )
                conn.execute(f'DROP DATABASE "{created_database}"')
    print("PostgreSQL connection lifecycle and shallow-history contracts passed")


if __name__ == "__main__":
    main()
