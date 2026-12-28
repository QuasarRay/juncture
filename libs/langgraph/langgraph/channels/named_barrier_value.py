from collections.abc import Sequence
from typing import Generic, Self

from langgraph._internal._typing import MISSING
from langgraph.channels.base import BaseChannel, Value
from langgraph.errors import EmptyChannelError, InvalidUpdateError

__all__ = ("NamedBarrierValue", "NamedBarrierValueAfterFinish")


class NamedBarrierValue(Generic[Value], BaseChannel[Value, Value, set[Value]]):
    """A channel that waits until all named values are received before making the value available."""

    __slots__ = ("names", "seen")

    names: set[Value]
    seen: set[Value]

    def __init__(self, typ: type[Value], names: set[Value]) -> None:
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
        self.names = names
        self.seen: set[str] = set()

    def __eq__(self, value: object) -> bool:
        return isinstance(value, NamedBarrierValue) and value.names == self.names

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
        empty = self.__class__(self.typ, self.names)
        empty.key = self.key
        empty.seen = self.seen.copy()
        return empty

    def checkpoint(self) -> set[Value]:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_checkpoint(self.seen)

    def from_checkpoint(self, checkpoint: set[Value]) -> Self:
        empty = self.__class__(self.typ, self.names)
        empty.key = self.key
        if checkpoint is not MISSING:
            empty.seen = checkpoint
        return empty

    def update(self, values: Sequence[Value]) -> bool:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_update(
            self, values, self.names, InvalidUpdateError
        )

    def get(self) -> Value:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_get(
            self.seen, self.names, False, False, EmptyChannelError
        )

    def is_available(self) -> bool:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_is_available(
            self.seen, self.names, False, False
        )

    def consume(self) -> bool:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_consume(
            self, self.names, False
        )


class NamedBarrierValueAfterFinish(
    Generic[Value], BaseChannel[Value, Value, set[Value]]
):
    """A channel that waits until all named values are received before making the value ready to be made available. It is only made available after finish() is called."""

    __slots__ = ("names", "seen", "finished")

    names: set[Value]
    seen: set[Value]

    def __init__(self, typ: type[Value], names: set[Value]) -> None:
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
        self.names = names
        self.seen: set[str] = set()
        self.finished = False

    def __eq__(self, value: object) -> bool:
        return (
            isinstance(value, NamedBarrierValueAfterFinish)
            and value.names == self.names
        )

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
        empty = self.__class__(self.typ, self.names)
        empty.key = self.key
        empty.seen = self.seen.copy()
        empty.finished = self.finished
        return empty

    def checkpoint(self) -> tuple[set[Value], bool]:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_after_finish_checkpoint(
            self.seen, self.finished
        )

    def from_checkpoint(self, checkpoint: tuple[set[Value], bool]) -> Self:
        empty = self.__class__(self.typ, self.names)
        empty.key = self.key
        if checkpoint is not MISSING:
            empty.seen, empty.finished = checkpoint
        return empty

    def update(self, values: Sequence[Value]) -> bool:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_update(
            self, values, self.names, InvalidUpdateError
        )

    def get(self) -> Value:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_get(
            self.seen, self.names, self.finished, True, EmptyChannelError
        )

    def is_available(self) -> bool:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_is_available(
            self.seen, self.names, self.finished, True
        )

    def consume(self) -> bool:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_consume(
            self, self.names, True
        )

    def finish(self) -> bool:
        import sys

        return sys.modules["_langgraph_native"].named_barrier_finish(self, self.names)
