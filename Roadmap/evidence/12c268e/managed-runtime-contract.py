import sys
from typing import NotRequired, Required, TypedDict, get_args, get_origin

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.managed import IsLastStep, RemainingSteps
from langgraph.managed.base import is_managed_value
from langgraph.managed.is_last_step import RemainingStepsManager


class SelectionState(TypedDict):
    remaining_steps: RemainingSteps


StateGraph(SelectionState)
native = sys.modules["_langgraph_native"]
for annotation in (
    RemainingSteps,
    Required[RemainingSteps],
    NotRequired[RemainingSteps],
):
    assert (
        native.state_select_managed_value(
            annotation, get_origin, get_args, is_managed_value
        )
        is RemainingStepsManager
    )


class State(TypedDict):
    value: int
    remaining_steps: RemainingSteps
    is_last_step: IsLastStep


class Input(TypedDict):
    value: int


class Output(TypedDict):
    value: int


seen: list[tuple[int, bool]] = []


def step(state: State) -> dict[str, int]:
    seen.append((state["remaining_steps"], state["is_last_step"]))
    return {"value": state["value"] + 1}


memory = MemorySaver()
builder = StateGraph(State, input_schema=Input, output_schema=Output)
builder.add_node("step", step)
builder.add_edge(START, "step")
builder.add_conditional_edges(
    "step", lambda state: END if state["remaining_steps"] <= 1 else "step"
)
app = builder.compile(checkpointer=memory)

assert set(app.get_input_jsonschema()["properties"]) == {"value"}
assert set(app.get_output_jsonschema()["properties"]) == {"value"}
result = app.invoke(
    {"value": 0},
    {"configurable": {"thread_id": "managed-contract"}, "recursion_limit": 3},
)
assert seen == [(2, False), (1, True)], seen
assert result == {"value": 2}, result
checkpoint = memory.get_tuple({"configurable": {"thread_id": "managed-contract"}})
assert checkpoint is not None
assert "remaining_steps" not in checkpoint.checkpoint["channel_values"]
assert "is_last_step" not in checkpoint.checkpoint["channel_values"]
assert checkpoint.checkpoint["channel_values"]["value"] == 2
print("managed runtime contract passed")
