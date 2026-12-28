from typing import Annotated

from langgraph._internal._scratchpad import PregelScratchpad
from langgraph.managed.base import ManagedValue

__all__ = ("IsLastStep", "RemainingStepsManager")


class IsLastStepManager(ManagedValue[bool]):
    @staticmethod
    def get(scratchpad: PregelScratchpad) -> bool:
        native = __import__("sys").modules.get("_langgraph_native")
        if native is not None and hasattr(native, "managed_is_last_step"):
            return native.managed_is_last_step(scratchpad)
        return scratchpad.step == scratchpad.stop - 1


IsLastStep = Annotated[bool, IsLastStepManager]


class RemainingStepsManager(ManagedValue[int]):
    @staticmethod
    def get(scratchpad: PregelScratchpad) -> int:
        native = __import__("sys").modules.get("_langgraph_native")
        if native is not None and hasattr(native, "managed_remaining_steps"):
            return native.managed_remaining_steps(scratchpad)
        return scratchpad.stop - scratchpad.step


RemainingSteps = Annotated[int, RemainingStepsManager]
