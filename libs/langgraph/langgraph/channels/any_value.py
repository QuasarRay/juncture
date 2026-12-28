from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Generic, Self

from langgraph._internal._typing import MISSING
from langgraph.channels.base import BaseChannel, Value
from langgraph.errors import EmptyChannelError

__all__ = ("AnyValue",)


class AnyValue(Generic[Value], BaseChannel[Value, Value, Value]):
    """Stores the last value received, assumes that if multiple values are
    received, they are all equal."""

    __slots__ = ("typ", "value")

    value: Value | Any

    def __init__(self, typ: Any, key: str = "") -> None:
        import importlib.machinery
        import importlib.util
        import os
        import sys
        from pathlib import Path

        name = "_langgraph_native"
        if name not in sys.modules:
            library = os.environ.get("JUNCTURE_NATIVE_LIBRARY")
            if library is None:
                native_dirs = (
                    Path(__file__).resolve().parents[1] / ".native",
                    Path(__file__).parent,
                )
                library = next(
                    (
                        str(native_dir / f"{name}{suffix}")
                        for native_dir in native_dirs
                        for suffix in importlib.machinery.EXTENSION_SUFFIXES
                        if (native_dir / f"{name}{suffix}").is_file()
                    ),
                    None,
                )
            if library is None:
                raise ImportError("Juncture native extension is not installed")
            spec = importlib.util.spec_from_file_location(name, library)
            if spec is None or spec.loader is None:
                raise ImportError(
                    f"Cannot load Juncture native extension from {library}"
                )
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            try:
                spec.loader.exec_module(module)
            except BaseException:
                sys.modules.pop(name, None)
                raise
        super().__init__(typ, key)
        self.value = MISSING

    def __eq__(self, value: object) -> bool:
        return isinstance(value, AnyValue)

    @property
    def ValueType(self) -> type[Value]:
        """The type of the value stored in the channel."""
        return self.typ

    @property
    def UpdateType(self) -> type[Value]:
        """The type of the update received by the channel."""
        return self.typ

    def copy(self) -> Self:
        """Return a copy of the channel."""
        empty = self.__class__(self.typ, self.key)
        empty.value = self.value
        return empty

    def from_checkpoint(self, checkpoint: Value) -> Self:
        empty = self.__class__(self.typ, self.key)
        if checkpoint is not MISSING:
            empty.value = checkpoint
        return empty

    def update(self, values: Sequence[Value]) -> bool:
        import sys

        self.value, changed = sys.modules["_langgraph_native"].any_value_update(
            self.value, values, MISSING
        )
        return changed

    def get(self) -> Value:
        import sys

        return sys.modules["_langgraph_native"].any_value_get(
            self.value, MISSING, EmptyChannelError
        )

    def is_available(self) -> bool:
        import sys

        return sys.modules["_langgraph_native"].any_value_is_available(
            self.value, MISSING
        )

    def checkpoint(self) -> Value:
        import sys

        return sys.modules["_langgraph_native"].any_value_checkpoint(self.value)
