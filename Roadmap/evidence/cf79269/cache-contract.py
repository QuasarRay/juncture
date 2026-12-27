"""Exercise the shared cache contract against memory and SQLite backends."""

from __future__ import annotations

import asyncio
import json
import time
from typing import Any

from langgraph.cache.base import BaseCache
from langgraph.cache.memory import InMemoryCache
from langgraph.cache.sqlite import SqliteCache


def run_sync(cache: BaseCache[Any]) -> None:
    ns_a = ("tenant-a", "node")
    ns_b = ("tenant-b", "node")
    key_a = (ns_a, "same-user-key")
    key_b = (ns_b, "same-user-key")
    key_missing = (("tenant-missing", "node"), "same-user-key")
    key_ttl = (("tenant-expiring", "node"), "short-lived")
    values = {key_a: {"owner": "a"}, key_b: {"owner": "b"}}

    cache.set({key_a: (values[key_a], None), key_b: (values[key_b], None)})
    assert cache.get([key_a, key_b, key_missing]) == values
    cache.set({key_ttl: ("live", 0.2)})
    assert cache.get([key_ttl]) == {key_ttl: "live"}
    time.sleep(0.25)
    assert key_ttl not in cache.get([key_ttl])

    cache.clear([ns_a])
    assert cache.get([key_a, key_b]) == {key_b: values[key_b]}
    cache.clear()
    assert cache.get([key_b]) == {}


async def run_async(cache: BaseCache[Any]) -> None:
    ns_a = ("tenant-a", "node")
    ns_b = ("tenant-b", "node")
    key_a = (ns_a, "same-user-key")
    key_b = (ns_b, "same-user-key")
    key_missing = (("tenant-missing", "node"), "same-user-key")
    key_ttl = (("tenant-expiring", "node"), "short-lived")
    values = {key_a: {"owner": "a"}, key_b: {"owner": "b"}}

    await cache.aset({key_a: (values[key_a], None), key_b: (values[key_b], None)})
    assert await cache.aget([key_a, key_b, key_missing]) == values
    await cache.aset({key_ttl: ("live", 0.2)})
    assert await cache.aget([key_ttl]) == {key_ttl: "live"}
    await asyncio.sleep(0.25)
    assert key_ttl not in await cache.aget([key_ttl])

    await cache.aclear([ns_a])
    assert await cache.aget([key_a, key_b]) == {key_b: values[key_b]}
    await cache.aclear()
    assert await cache.aget([key_b]) == {}


def main() -> None:
    outcomes = []
    for name, factory in (
        ("memory", InMemoryCache),
        ("sqlite", lambda: SqliteCache(path=":memory:")),
    ):
        cache = factory()
        run_sync(cache)
        asyncio.run(run_async(cache))
        outcomes.append({"backend": name, "sync": "pass", "async": "pass"})
    print(json.dumps(outcomes, sort_keys=True))


if __name__ == "__main__":
    main()
