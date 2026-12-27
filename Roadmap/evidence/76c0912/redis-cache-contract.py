"""Check Redis key projection and the exact upstream parsing behavior."""

from __future__ import annotations

import argparse
import json
import sys

from langgraph.cache.redis import RedisCache


def reference_make_key(prefix: str, namespace: tuple[str, ...], key: str) -> str:
    ns_str = ":".join(namespace) if namespace else ""
    return f"{prefix}{ns_str}:{key}" if ns_str else f"{prefix}{key}"


def reference_parse_key(prefix: str, redis_key: str) -> tuple[tuple[str, ...], str]:
    if not redis_key.startswith(prefix):
        raise ValueError(f"Key {redis_key} does not start with prefix {prefix}")
    remaining = redis_key[len(prefix) :]
    if ":" in remaining:
        parts = remaining.split(":")
        return tuple(parts[:-1]), parts[-1]
    return (), remaining


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()

    cases = (
        ("test:cache:", (), "empty_ns"),
        ("test:cache:", ("graph", "node"), "key"),
        (
            "test:cache:",
            ("graph:with:colons", "node-with-dashes"),
            "key_with_underscores",
        ),
        ("test:cache:", ("",), ""),
        ("test:cache:", ("graph", ""), ""),
        ("", (), "user:key:with:colons"),
        ("custom:prefix:", ("one", "two"), "three"),
    )

    for prefix, namespace, key in cases:
        cache = RedisCache(object(), prefix=prefix)
        redis_key = cache._make_key(namespace, key)
        expected_key = reference_make_key(prefix, namespace, key)
        assert redis_key == expected_key
        assert cache._parse_key(redis_key) == reference_parse_key(prefix, expected_key)

    cache = RedisCache(object(), prefix="expected:")
    try:
        cache._parse_key("other:key")
    except ValueError as error:
        assert str(error) == "Key other:key does not start with prefix expected:"
    else:
        raise AssertionError("a key with the wrong prefix was accepted")

    native = sys.modules.get("_langgraph_native")
    projected = native is not None and hasattr(native, "cache_redis_make_key")
    assert projected is args.expect_native
    print(json.dumps({"cases": len(cases) + 1, "native_projection": projected}))


if __name__ == "__main__":
    main()
