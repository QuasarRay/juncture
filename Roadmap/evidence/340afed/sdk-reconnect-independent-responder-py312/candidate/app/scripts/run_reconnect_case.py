from __future__ import annotations

import argparse
import asyncio
import threading
import time

from _common import ASSISTANT_ID, check_api_reachable, make_async_client, make_sync_client
import test_reconnect

SYNC_RESPONDER_ERRORS: list[str] = []


async def independent_async_responder(thread, response="yes"):
    threads, raw = make_async_client()
    try:
        async with threads.stream(
            thread_id=thread.thread_id, assistant_id=ASSISTANT_ID
        ) as observer:
            deadline = time.monotonic() + 30
            while not observer.interrupted and time.monotonic() < deadline:
                await asyncio.sleep(0.05)
            assert observer.interrupted and observer.interrupts, (
                "independent stream did not observe the durable interrupt"
            )
            await observer.run.respond(response)
    finally:
        await raw.aclose()


def independent_sync_responder(thread, response="yes"):
    def observe_and_respond():
        threads, raw = make_sync_client()
        try:
            with threads.stream(
                thread_id=thread.thread_id, assistant_id=ASSISTANT_ID
            ) as observer:
                deadline = time.monotonic() + 30
                while not observer.interrupted and time.monotonic() < deadline:
                    time.sleep(0.05)
                assert observer.interrupted and observer.interrupts, (
                    "independent stream did not observe the durable interrupt"
                )
                observer.run.respond(response)
        except BaseException as error:
            SYNC_RESPONDER_ERRORS.append(repr(error))
        finally:
            raw.close()

    responder = threading.Thread(
        target=observe_and_respond, daemon=True, name="independent-auto-respond"
    )
    responder.start()
    return responder


test_reconnect.auto_respond_async = independent_async_responder
test_reconnect.auto_respond_sync = independent_sync_responder
check_api_reachable()

parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=("async", "sync"))
mode = parser.parse_args().mode
if mode == "async":
    asyncio.run(test_reconnect.run_async())
else:
    test_reconnect.run_sync()
    assert not SYNC_RESPONDER_ERRORS, SYNC_RESPONDER_ERRORS
