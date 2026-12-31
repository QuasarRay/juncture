from __future__ import annotations

import datetime
import threading
from collections.abc import Mapping, Sequence

from langgraph.cache.base import BaseCache, FullKey, Namespace, ValueT
from langgraph.checkpoint.serde.base import SerializerProtocol


class InMemoryCache(BaseCache[ValueT]):
    def __init__(self, *, serde: SerializerProtocol | None = None):
        super().__init__(serde=serde)
        import importlib.machinery
        import importlib.util
        import os
        import pathlib
        import sys

        name = "_langgraph_native"
        native = sys.modules.get(name)
        if native is None:
            library = os.environ.get("JUNCTURE_NATIVE_LIBRARY")
            if library is None:
                import langgraph

                library = next(
                    (
                        str(native_dir / f"{name}{suffix}")
                        for root in langgraph.__path__
                        for native_dir in (
                            pathlib.Path(root) / ".native",
                            pathlib.Path(root) / "channels",
                        )
                        for suffix in importlib.machinery.EXTENSION_SUFFIXES
                        if (native_dir / f"{name}{suffix}").is_file()
                    ),
                    None,
                )
            if library is not None:
                spec = importlib.util.spec_from_file_location(name, library)
                if spec is not None and spec.loader is not None:
                    native = importlib.util.module_from_spec(spec)
                    sys.modules[name] = native
                    try:
                        spec.loader.exec_module(native)
                    except BaseException:
                        sys.modules.pop(name, None)
                        raise
        native_cache_type = getattr(native, "_NativeInMemoryCache", None)
        self._native = native_cache_type(self.serde) if native_cache_type is not None else None
        if self._native is None:
            self._cache: dict[Namespace, dict[str, tuple[str, bytes, float | None]]] = {}
            self._lock = threading.RLock()

    def get(self, keys: Sequence[FullKey]) -> dict[FullKey, ValueT]:
        """Get the cached values for the given keys."""
        if self._native is not None:
            return self._native.get(keys)
        with self._lock:
            if not keys:
                return {}
            now = datetime.datetime.now(datetime.UTC).timestamp()
            values: dict[FullKey, ValueT] = {}
            for ns_tuple, key in keys:
                ns = Namespace(ns_tuple)
                if ns in self._cache and key in self._cache[ns]:
                    enc, val, expiry = self._cache[ns][key]
                    if expiry is None or now < expiry:
                        values[(ns, key)] = self.serde.loads_typed((enc, val))
                    else:
                        del self._cache[ns][key]
            return values

    async def aget(self, keys: Sequence[FullKey]) -> dict[FullKey, ValueT]:
        """Asynchronously get the cached values for the given keys."""
        return self.get(keys)

    def set(self, keys: Mapping[FullKey, tuple[ValueT, int | None]]) -> None:
        """Set the cached values for the given keys."""
        if self._native is not None:
            self._native.set(keys)
            return
        with self._lock:
            now = datetime.datetime.now(datetime.UTC)
            for (ns, key), (value, ttl) in keys.items():
                if ttl is not None:
                    delta = datetime.timedelta(seconds=ttl)
                    expiry: float | None = (now + delta).timestamp()
                else:
                    expiry = None
                if ns not in self._cache:
                    self._cache[ns] = {}
                self._cache[ns][key] = (
                    *self.serde.dumps_typed(value),
                    expiry,
                )

    async def aset(self, keys: Mapping[FullKey, tuple[ValueT, int | None]]) -> None:
        """Asynchronously set the cached values for the given keys."""
        self.set(keys)

    def clear(self, namespaces: Sequence[Namespace] | None = None) -> None:
        """Delete the cached values for the given namespaces.
        If no namespaces are provided, clear all cached values."""
        if self._native is not None:
            self._native.clear(namespaces)
            return
        with self._lock:
            if namespaces is None:
                self._cache.clear()
            else:
                for ns in namespaces:
                    if ns in self._cache:
                        del self._cache[ns]

    async def aclear(self, namespaces: Sequence[Namespace] | None = None) -> None:
        """Asynchronously delete the cached values for the given namespaces.
        If no namespaces are provided, clear all cached values."""
        self.clear(namespaces)
