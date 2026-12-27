"""Check locked, retryable SQLite task_path migration and bound writes."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

from langgraph.checkpoint.base import copy_checkpoint, empty_checkpoint

from langgraph.checkpoint.sqlite import SqliteSaver

LEGACY_WRITES_SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE writes (
    thread_id TEXT NOT NULL,
    checkpoint_ns TEXT NOT NULL DEFAULT '',
    checkpoint_id TEXT NOT NULL,
    task_id TEXT NOT NULL,
    idx INTEGER NOT NULL,
    channel TEXT NOT NULL,
    type TEXT,
    value BLOB,
    PRIMARY KEY (thread_id, checkpoint_ns, checkpoint_id, task_id, idx)
);
INSERT INTO writes VALUES ('keep-thread', '', 'legacy-checkpoint', 'legacy-task', 0, 'answer', 'null', X'6F6C64');
"""


def has_task_path(connection: sqlite3.Connection) -> bool:
    return any(row[1] == "task_path" for row in connection.execute("PRAGMA table_info(writes)"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    assert copy_checkpoint(empty_checkpoint())

    with tempfile.TemporaryDirectory() as temporary_directory:
        database_path = Path(temporary_directory) / "legacy.sqlite"
        with sqlite3.connect(database_path) as connection:
            connection.executescript(LEGACY_WRITES_SCHEMA)

        blocker = sqlite3.connect(database_path, timeout=0, isolation_level=None)
        migration_connection = sqlite3.connect(database_path, timeout=0)
        try:
            blocker.execute("BEGIN IMMEDIATE")
            saver = SqliteSaver(migration_connection)
            try:
                saver.setup()
            except sqlite3.OperationalError as error:
                assert "locked" in str(error).lower()
            else:
                raise AssertionError("setup unexpectedly wrote through an active writer lock")

            migration_connection.rollback()
            assert not has_task_path(migration_connection)
            assert migration_connection.execute(
                "SELECT task_id, value FROM writes WHERE task_id = ?", ("legacy-task",)
            ).fetchall() == [("legacy-task", b"old")]
            table_names = {
                row[0]
                for row in migration_connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table' "
                    "AND name NOT LIKE 'sqlite_%'"
                )
            }
            assert table_names == {"writes"}

            blocker.rollback()
            saver.setup()
            assert has_task_path(migration_connection)
            assert migration_connection.execute(
                "SELECT task_id, task_path, value FROM writes WHERE task_id = ?",
                ("legacy-task",),
            ).fetchall() == [("legacy-task", "", b"old")]

            schema_version = migration_connection.execute(
                "PRAGMA schema_version"
            ).fetchone()[0]
            SqliteSaver(migration_connection).setup()
            assert migration_connection.execute(
                "PRAGMA schema_version"
            ).fetchone()[0] == schema_version

            config = saver.put(
                {"configurable": {"thread_id": "bound-thread", "checkpoint_ns": ""}},
                empty_checkpoint(),
                {},
                {},
            )
            task_id = "task'; DROP TABLE writes; --"
            task_path = "~__pregel_pull, node'); DELETE FROM writes; --"
            saver.put_writes(
                config,
                [("channel'quoted", {"payload": "value'quoted"})],
                task_id,
                task_path,
            )
            bound_row = migration_connection.execute(
                "SELECT task_id, task_path, channel, type, value FROM writes "
                "WHERE task_id = ?",
                (task_id,),
            ).fetchall()
            assert len(bound_row) == 1
            assert bound_row[0][:3] == (task_id, task_path, "channel'quoted")
            assert migration_connection.execute(
                "SELECT count(*) FROM writes WHERE task_id = ?", ("legacy-task",)
            ).fetchone()[0] == 1
            assert migration_connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'writes'"
            ).fetchone() == ("writes",)
        finally:
            blocker.rollback()
            blocker.close()
            migration_connection.close()

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "locked_migration_fails_without_partial_schema": "pass",
                "legacy_row_survives_retry_and_default": "pass",
                "repeat_migration_is_schema_noop": "pass",
                "task_path_and_values_use_bound_parameters": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
