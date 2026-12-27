from __future__ import annotations

import inspect
import sys
from collections.abc import Sequence
from types import ModuleType
from typing import Any

import pytest
from langgraph._internal._typing import MISSING
from langgraph.channels.base import BaseChannel
from langgraph.channels.last_value import LastValue
from langgraph.errors import EmptyChannelError


class ProbeChannel(BaseChannel[Any, Any, Any]):
    __slots__ = ("error", "restored", "value")

    def __init__(self, value: Any = MISSING, error: BaseException | None = None):
        super().__init__(object, "probe")
        self.value = value
        self.error = error
        self.restored = False

    @property
    def ValueType(self) -> type:
        return object

    @property
    def UpdateType(self) -> type:
        return object

    def from_checkpoint(self, checkpoint: Any) -> ProbeChannel:
        restored = ProbeChannel(checkpoint)
        restored.restored = True
        return restored

    def get(self) -> Any:
        if self.error is not None:
            raise self.error
        if self.value is MISSING:
            raise EmptyChannelError()
        return self.value

    def update(self, values: Sequence[Any]) -> bool:
        if not values:
            return False
        self.value = values[-1]
        return True


def _load_native() -> ModuleType:
    LastValue(int)
    module = sys.modules.get("_langgraph_native")
    assert module is not None
    return module


def test_native_channel_base_default_state_and_copy() -> None:
    native = _load_native()
    assert inspect.isbuiltin(native.base_channel_copy)
    assert inspect.isbuiltin(native.base_channel_checkpoint)
    assert inspect.isbuiltin(native.base_channel_is_available)
    assert inspect.isbuiltin(native.base_channel_noop)

    missing = ProbeChannel()
    assert missing.checkpoint() is MISSING
    assert not missing.is_available()
    assert missing.consume() is False
    assert missing.finish() is False

    value = object()
    populated = ProbeChannel(value)
    assert populated.checkpoint() is value
    assert populated.is_available()

    copied = populated.copy()
    assert copied is not populated
    assert copied.value is value
    assert copied.restored


def test_native_channel_base_only_swallows_empty_channel_error() -> None:
    _load_native()
    error = ValueError("channel failure")
    channel = ProbeChannel(error=error)

    with pytest.raises(ValueError, match="channel failure") as checkpoint_error:
        channel.checkpoint()
    assert checkpoint_error.value is error

    with pytest.raises(ValueError, match="channel failure") as availability_error:
        channel.is_available()
    assert availability_error.value is error


def test_channel_base_python_fallback_works_without_loaded_extension() -> None:
    native = _load_native()
    del sys.modules["_langgraph_native"]
    try:
        missing = ProbeChannel()
        assert missing.checkpoint() is MISSING
        assert not missing.is_available()
        assert missing.consume() is False
        assert missing.finish() is False

        value = object()
        populated = ProbeChannel(value)
        assert populated.checkpoint() is value
        assert populated.is_available()
        assert populated.copy().value is value
    finally:
        sys.modules["_langgraph_native"] = native
