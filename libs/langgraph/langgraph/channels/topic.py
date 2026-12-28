from __future__ import annotations

from collections.abc import Iterator, Sequence
from typing import Any, Generic, Self

from langgraph._internal._typing import MISSING
from langgraph.channels.base import BaseChannel, Value
from langgraph.errors import EmptyChannelError

__all__ = ("Topic",)


def _flatten(values: Sequence[Value | list[Value]]) -> Iterator[Value]:
    for value in values:
        if isinstance(value, list):
            yield from value
        else:
            yield value


class Topic(
    Generic[Value],
    BaseChannel[Sequence[Value], Value | list[Value], list[Value]],
):
    """A configurable PubSub Topic.

    Args:
        typ: The type of the value stored in the channel.
        accumulate: Whether to accumulate values across steps. If `False`, the channel will be emptied after each step.
    """

    __slots__ = ("values", "accumulate")

    def __init__(self, typ: type[Value], accumulate: bool = False) -> None:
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
        super().__init__(typ)
        # attrs
        self.accumulate = accumulate
        # state
        self.values = list[Value]()

    def __eq__(self, value: object) -> bool:
        return isinstance(value, Topic) and value.accumulate == self.accumulate

    @property
    def ValueType(self) -> Any:
        """The type of the value stored in the channel."""
        return Sequence[self.typ]  # type: ignore[name-defined]

    @property
    def UpdateType(self) -> Any:
        """The type of the update received by the channel."""
        return self.typ | list[self.typ]  # type: ignore[name-defined]

    def copy(self) -> Self:
        """Return a copy of the channel."""
        empty = self.__class__(self.typ, self.accumulate)
        empty.key = self.key
        empty.values = self.values.copy()
        return empty

    def checkpoint(self) -> list[Value]:
        import sys

        return sys.modules["_langgraph_native"].topic_checkpoint(self.values)

    def from_checkpoint(self, checkpoint: list[Value]) -> Self:
        empty = self.__class__(self.typ, self.accumulate)
        empty.key = self.key
        if checkpoint is not MISSING:
            if isinstance(checkpoint, tuple):
                # backwards compatibility
                empty.values = checkpoint[1]
            else:
                empty.values = checkpoint
        return empty

    def update(self, values: Sequence[Value | list[Value]]) -> bool:
        import sys

        self.values, updated = sys.modules["_langgraph_native"].topic_update(
            self.values, values, self.accumulate
        )
        return updated

    def get(self) -> Sequence[Value]:
        import sys

        return sys.modules["_langgraph_native"].topic_get(
            self.values, EmptyChannelError
        )

    def is_available(self) -> bool:
        import sys

        return sys.modules["_langgraph_native"].topic_is_available(self.values)
