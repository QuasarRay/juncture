# `InMemoryCache` runtime bridge checks

The exact `76948b8` CPython 3.12 native wheel and matching checkpoint wheel were installed into the disposable candidate environment. Importing `InMemoryCache` constructed `_NativeInMemoryCache`, confirming that the Rust-backed implementation was active.

The unchanged LangGraph `test_delta_channel_node_cache.py` ran with the offline socket guard: **8 passed**, zero failed, zero blocked requests. See [offline-network.json](offline-network.json).

A separate environment with no native extension installed confirmed `InMemoryCache._native is None` and passed a pure-Python `set`, `get`, and `clear` round trip. No network access was used.

The focused checks do not replace the complete core or package matrices. The preceding `b26ef3f` pair passed the complete CPython 3.12 core matrix; replay on `76948b8` remains open.
