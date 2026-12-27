"""Check fresh and repeated SqliteSaver setup against the reference schema."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

from langgraph.checkpoint.base import copy_checkpoint

from langgraph.checkpoint.sqlite import SqliteSaver


def table_info(connection: sqlite3.Connection, table: str) -> list[tuple]:
    return [tuple(row) for row in connection.execute(f"PRAGMA table_info({table})")]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    assert copy_checkpoint(
        {
            "v": 1,
            "ts": "2026-01-02T03:04:05+00:00",
            "id": "projection-probe",
            "channel_values": {},
            "channel_versions": {},
            "versions_seen": {},
            "pending_sends": [],
            "updated_channels": None,
        }
    )

    with tempfile.TemporaryDirectory() as temporary_directory:
        database_path = Path(temporary_directory) / "fresh.sqlite"
        connection = sqlite3.connect(database_path)
        try:
            saver = SqliteSaver(connection)
            saver.setup()

            table_names = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table' "
                    "AND name NOT LIKE 'sqlite_%' ORDER BY name"
                )
            }
            assert table_names == {"checkpoints", "writes"}

            checkpoint_columns = table_info(connection, "checkpoints")
            write_columns = table_info(connection, "writes")
            assert [(row[1], row[2], row[3], row[4], row[5]) for row in checkpoint_columns] == [
                ("thread_id", "TEXT", 1, None, 1),
                ("checkpoint_ns", "TEXT", 1, "''", 2),
                ("checkpoint_id", "TEXT", 1, None, 3),
                ("parent_checkpoint_id", "TEXT", 0, None, 0),
                ("type", "TEXT", 0, None, 0),
                ("checkpoint", "BLOB", 0, None, 0),
                ("metadata", "BLOB", 0, None, 0),
            ]
            assert [(row[1], row[2], row[3], row[4], row[5]) for row in write_columns] == [
                ("thread_id", "TEXT", 1, None, 1),
                ("checkpoint_ns", "TEXT", 1, "''", 2),
                ("checkpoint_id", "TEXT", 1, None, 3),
                ("task_id", "TEXT", 1, None, 4),
                ("task_path", "TEXT", 1, "''", 0),
                ("idx", "INTEGER", 1, None, 5),
                ("channel", "TEXT", 1, None, 0),
                ("type", "TEXT", 0, None, 0),
                ("value", "BLOB", 0, None, 0),
            ]

            connection.execute(
                "INSERT INTO checkpoints VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("keep-thread", "", "keep-checkpoint", None, "json", b"checkpoint", b"metadata"),
            )
            connection.execute(
                "INSERT INTO writes "
                "(thread_id, checkpoint_ns, checkpoint_id, task_id, idx, channel, type, value) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                ("keep-thread", "", "keep-checkpoint", "keep-task", 0, "answer", "null", b"write"),
            )
            connection.commit()
            schema_version = connection.execute("PRAGMA schema_version").fetchone()[0]

            # A new saver instance runs CREATE IF NOT EXISTS and the guarded
            # task_path ALTER again, matching fresh setup without data loss.
            SqliteSaver(connection).setup()
            assert connection.execute("PRAGMA schema_version").fetchone()[0] == schema_version
            checkpoint_row = connection.execute(
                "SELECT thread_id, checkpoint_ns, checkpoint_id, parent_checkpoint_id, "
                "type, checkpoint, metadata FROM checkpoints"
            ).fetchall()
            write_row = connection.execute(
                "SELECT thread_id, checkpoint_ns, checkpoint_id, task_id, task_path, "
                "idx, channel, type, value FROM writes"
            ).fetchall()
            assert checkpoint_row == [
                ("keep-thread", "", "keep-checkpoint", None, "json", b"checkpoint", b"metadata")
            ]
            assert write_row == [
                ("keep-thread", "", "keep-checkpoint", "keep-task", "", 0, "answer", "null", b"write")
            ]
        finally:
            connection.close()

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                "fresh_reference_tables_and_columns": "pass",
                "task_path_non_null_empty_default": "pass",
                "repeat_setup_schema_noop": "pass",
                "existing_checkpoint_and_write_preserved": "pass",
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
