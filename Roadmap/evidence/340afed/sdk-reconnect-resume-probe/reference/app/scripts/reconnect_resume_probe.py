from __future__ import annotations

import asyncio
import contextlib
import time

from _common import ASSISTANT_ID, make_async_client, make_sync_client

EXPECTED = ["streamed", "tool", "asked", "sub"]


async def run_async() -> None:
    threads, raw = make_async_client()
    try:
        async with threads.stream(assistant_id=ASSISTANT_ID) as thread:
            await thread.run.start(input={"messages": [], "value": "init", "items": []})
            values = thread.values.__aiter__()
            first = None
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                snapshot = await asyncio.wait_for(values.__anext__(), 15)
                if snapshot.get("items"):
                    first = snapshot
                    break
            assert isinstance(first, dict), "run did not emit a non-empty snapshot"
            original = thread._shared_stream
            assert original is not None, "no shared SSE stream was opened"
            cursor_at_close = thread._cursor
            assert cursor_at_close is not None and cursor_at_close > 0, cursor_at_close
            await original.close()
            with contextlib.suppress(Exception):
                await values.aclose()

            async with threads.stream(
                thread_id=thread.thread_id, assistant_id=ASSISTANT_ID
            ) as recovery:
                deadline = time.monotonic() + 20
                while not recovery.interrupted and time.monotonic() < deadline:
                    await asyncio.sleep(0.05)
                assert recovery.interrupted and recovery.interrupts, (
                    "resumed handle did not observe the durable interrupt"
                )
                await recovery.run.respond("yes")

            final = await asyncio.wait_for(thread.output, 20)
            assert final.get("items") == EXPECTED, final
            print({"mode": "async", "cursor_at_close": cursor_at_close, "first_snapshot": first, "final_items": final.get("items"), "status": "pass"})
    finally:
        await raw.aclose()


def run_sync() -> None:
    threads, raw = make_sync_client()
    try:
        with threads.stream(assistant_id=ASSISTANT_ID) as thread:
            thread.run.start(input={"messages": [], "value": "init", "items": []})
            values = iter(thread.values)
            first = None
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                snapshot = next(values)
                if snapshot.get("items"):
                    first = snapshot
                    break
            assert isinstance(first, dict), "run did not emit a non-empty snapshot"
            controller = thread._controller
            original = controller._shared_stream
            assert original is not None, "no shared SSE stream was opened"
            cursor_at_close = controller._cursor
            assert cursor_at_close is not None and cursor_at_close > 0, cursor_at_close
            original.close()
            with contextlib.suppress(Exception):
                values.close()

            with threads.stream(
                thread_id=thread.thread_id, assistant_id=ASSISTANT_ID
            ) as recovery:
                deadline = time.monotonic() + 20
                while not recovery.interrupted and time.monotonic() < deadline:
                    time.sleep(0.05)
                assert recovery.interrupted and recovery.interrupts, (
                    "resumed handle did not observe the durable interrupt"
                )
                recovery.run.respond("yes")

            final = thread.output
            assert final.get("items") == EXPECTED, final
            print({"mode": "sync", "cursor_at_close": cursor_at_close, "first_snapshot": first, "final_items": final.get("items"), "status": "pass"})
    finally:
        with contextlib.suppress(Exception):
            raw.close()


if __name__ == "__main__":
    asyncio.run(run_async())
    run_sync()
