"""Check InMemorySaver aliases, async wrappers, iterators, and lifecycles."""

from __future__ import annotations

import argparse
import asyncio
import inspect
import itertools
import json
import sys
import tempfile
from contextlib import aclosing
from pathlib import Path
from typing import Any

from langgraph.checkpoint.base import copy_checkpoint
from langgraph.checkpoint.memory import InMemorySaver, MemorySaver, PersistentDict

from langgraph.pregel._checkpoint import empty_checkpoint


def checkpoint(checkpoint_id: str, value: str = "value") -> dict:
    result = empty_checkpoint()
    result.update(
        {
            "id": checkpoint_id,
            "ts": "2026-01-02T03:04:05+00:00",
            "channel_values": {"answer": value},
            "channel_versions": {"answer": "v1"},
            "versions_seen": {"worker": {"answer": "v1"}},
            "pending_sends": [],
            "updated_channels": ["answer"],
        }
    )
    return result


def persistent_factory(directory: Path):
    counter = itertools.count()

    def factory(*args: Any) -> PersistentDict:
        filename = directory / f"store-{next(counter)}.pckl"
        result = PersistentDict(*args, filename=str(filename))
        if filename.exists():
            result.load()
        return result

    return factory


class ObservedSaver(InMemorySaver):
    def __init__(self) -> None:
        super().__init__()
        self.put_calls = 0
        self.put_writes_calls = 0
        self.get_tuple_calls = 0
        self.list_calls = 0
        self.list_closed = False

    def put(self, *args: Any, **kwargs: Any):
        self.put_calls += 1
        return super().put(*args, **kwargs)

    def put_writes(self, *args: Any, **kwargs: Any) -> None:
        self.put_writes_calls += 1
        return super().put_writes(*args, **kwargs)

    def get_tuple(self, *args: Any, **kwargs: Any):
        self.get_tuple_calls += 1
        return super().get_tuple(*args, **kwargs)

    def list(self, *args: Any, **kwargs: Any):
        try:
            self.list_calls += 1
            yield from super().list(*args, **kwargs)
        finally:
            self.list_closed = True


class FailingSaver(InMemorySaver):
    def __init__(self) -> None:
        super().__init__()
        self.put_error = RuntimeError("put failure sentinel")
        self.write_error = RuntimeError("write failure sentinel")

    def put(self, *args: Any, **kwargs: Any):
        raise self.put_error

    def put_writes(self, *args: Any, **kwargs: Any) -> None:
        raise self.write_error


async def verify_async_behavior() -> dict[str, str]:
    saver = ObservedSaver()
    assert MemorySaver is InMemorySaver
    assert inspect.isasyncgenfunction(saver.alist)
    config = {"configurable": {"thread_id": "lifecycle", "checkpoint_ns": ""}}

    saved = await saver.aput(config, checkpoint("async-1"), {}, {"answer": "v1"})
    await saver.aput_writes(saved, [("answer", "pending")], "task-1")
    loaded = await saver.aget_tuple(saved)
    assert loaded is not None
    assert loaded.pending_writes == [("task-1", "answer", "pending")]
    async_items = [item async for item in saver.alist(config)]
    sync_items = list(saver.list(config))
    assert len(async_items) == len(sync_items) == 1
    assert async_items[0].checkpoint == sync_items[0].checkpoint
    assert saver.put_calls == 1
    assert saver.put_writes_calls == 1
    assert saver.get_tuple_calls == 1
    assert saver.list_calls == 2

    failing = FailingSaver()
    try:
        await failing.aput(config, checkpoint("fail"), {}, {})
    except RuntimeError as error:
        assert error is failing.put_error
    else:
        raise AssertionError("aput did not propagate its original exception")
    try:
        await failing.aput_writes(saved, [("answer", "fail")], "task-fail")
    except RuntimeError as error:
        assert error is failing.write_error
    else:
        raise AssertionError("aput_writes did not propagate its original exception")

    cancel_saver = ObservedSaver()
    cancel_saver.put(config, checkpoint("cancel-1"), {}, {"answer": "v1"})
    started = asyncio.Event()

    async def consume_until_cancelled() -> None:
        async with aclosing(cancel_saver.alist(config)) as items:
            async for _item in items:
                started.set()
                await asyncio.Future()

    consumer = asyncio.create_task(consume_until_cancelled())
    await started.wait()
    consumer.cancel()
    try:
        await consumer
    except asyncio.CancelledError:
        pass
    else:
        raise AssertionError("consumer cancellation did not propagate")
    assert cancel_saver.list_closed

    return {
        "alias_and_async_dispatch": "pass",
        "sync_and_async_iterators": "pass",
        "subclass_override_dispatch": "pass",
        "async_save_exception_identity": "pass",
        "cancelled_iterator_cleanup": "pass",
    }


def verify_context_managers() -> dict[str, str]:
    with tempfile.TemporaryDirectory() as temporary_directory:
        root = Path(temporary_directory)
        sync_directory = root / "sync"
        sync_directory.mkdir()
        sync_factory = persistent_factory(sync_directory)
        config = {"configurable": {"thread_id": "sync-context", "checkpoint_ns": ""}}
        with InMemorySaver(factory=sync_factory) as saver:
            saved = saver.put(config, checkpoint("sync-1", "sync-value"), {}, {"answer": "v1"})
            saver.put_writes(saved, [("answer", "sync-pending")], "sync-task")
        with InMemorySaver(factory=persistent_factory(sync_directory)) as reopened:
            loaded = reopened.get_tuple(saved)
            assert loaded is not None
            assert loaded.checkpoint["channel_values"] == {"answer": "sync-value"}
            assert loaded.pending_writes == [("sync-task", "answer", "sync-pending")]

        async_directory = root / "async"
        async_directory.mkdir()
        async_config = {
            "configurable": {"thread_id": "async-context", "checkpoint_ns": ""}
        }

        async def persist_async_context() -> dict:
            async with InMemorySaver(factory=persistent_factory(async_directory)) as saver:
                saved_config = await saver.aput(
                    async_config,
                    checkpoint("async-context-1", "async-context-value"),
                    {},
                    {"answer": "v1"},
                )
                await saver.aput_writes(
                    saved_config,
                    [("answer", "async-context-pending")],
                    "async-context-task",
                )
                return saved_config

        saved_async = asyncio.run(persist_async_context())
        with InMemorySaver(factory=persistent_factory(async_directory)) as reopened:
            loaded_async = reopened.get_tuple(saved_async)
            assert loaded_async is not None
            assert loaded_async.checkpoint["channel_values"] == {
                "answer": "async-context-value"
            }
            assert loaded_async.pending_writes == [
                ("async-context-task", "answer", "async-context-pending")
            ]
    return {"sync_and_async_context_managers": "pass"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    assert copy_checkpoint(empty_checkpoint())

    context_results = verify_context_managers()
    async_results = asyncio.run(verify_async_behavior())
    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "checkpoint_record_copy")
    assert projected is args.expect_native
    print(
        json.dumps(
            {
                **context_results,
                **async_results,
                "native_projection": projected,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
