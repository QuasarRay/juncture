"""Compare checkpoint ordering and interrupted persistence across durability modes."""

from __future__ import annotations

import argparse
import inspect
import json
import sys
import time
from typing import Any, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import _interrupt_id


class State(TypedDict):
    value: int


class CountingSaver(InMemorySaver):
    def __init__(self, events: list[dict[str, Any]]) -> None:
        super().__init__()
        self.events = events

    def put(self, config: Any, checkpoint: Any, metadata: Any, new_versions: Any) -> Any:
        details = {
            "step": metadata.get("step") if isinstance(metadata, dict) else None,
            "source": metadata.get("source") if isinstance(metadata, dict) else None,
            "value": checkpoint.get("channel_values", {}).get("value"),
        }
        self.events.append({"kind": "put_begin", **details})
        time.sleep(0.02)
        result = super().put(config, checkpoint, metadata, new_versions)
        self.events.append({"kind": "put_end", **details})
        return result


def build(events: list[dict[str, Any]], *, interrupt: bool) -> Any:
    def first(state: State) -> dict[str, int]:
        events.append({"kind": "node_start", "node": "first"})
        return {"value": state["value"] + 1}

    def second(state: State) -> dict[str, int]:
        events.append({"kind": "node_start", "node": "second"})
        return {"value": state["value"] + 1}

    builder = StateGraph(State)
    builder.add_node("first", first)
    builder.add_node("second", second)
    builder.add_edge(START, "first")
    builder.add_edge("first", "second")
    builder.add_edge("second", END)
    saver = CountingSaver(events)
    return builder.compile(
        checkpointer=saver,
        **({"interrupt_before": ["second"]} if interrupt else {}),
    ), saver


def invoke(graph: Any, input_value: Any, config: Any, durability: str | None) -> Any:
    if durability is None:
        return graph.invoke(input_value, config)
    return graph.invoke(input_value, config, durability=durability)


def run_one(durability: str | None, *, interrupt: bool) -> dict[str, Any]:
    events: list[dict[str, Any]] = []
    graph, saver = build(events, interrupt=interrupt)
    config = {
        "configurable": {
            "thread_id": f"counting-{durability or 'default'}-{int(interrupt)}"
        }
    }
    first_result = invoke(graph, {"value": 0}, config, durability)
    state_at_return = graph.get_state(config)
    puts_complete_at_return = sum(
        event["kind"] == "put_end" for event in events
    ) == sum(event["kind"] == "put_begin" for event in events)
    interrupted_checkpoint = {
        "values": state_at_return.values,
        "next": list(state_at_return.next),
        "interrupts": [
            {"id": item.id, "value": item.value}
            for item in state_at_return.interrupts
        ],
        "metadata": state_at_return.metadata,
        "checkpoint_count": len(list(saver.list(config))),
        "all_puts_finished_before_return": puts_complete_at_return,
    }
    resumed_result = None
    if interrupt:
        resumed_result = invoke(graph, None, config, durability)
    final_state = graph.get_state(config)
    return {
        "durability_argument": durability,
        "interrupt_before_second": interrupt,
        "first_result": first_result,
        "resumed_result": resumed_result,
        "interrupted_checkpoint": interrupted_checkpoint,
        "final_state": {
            "values": final_state.values,
            "next": list(final_state.next),
            "metadata": final_state.metadata,
        },
        "checkpoint_count_at_end": len(list(saver.list(config))),
        "events": events,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    _interrupt_id("task:durability-counting", 0)
    native = sys.modules.get("_langgraph_native")
    if args.expect_native and native is None:
        raise AssertionError("the paired native extension did not load")
    if not args.expect_native and native is not None:
        raise AssertionError("the pinned reference unexpectedly loaded a native extension")
    modes: list[str | None] = [None, "sync", "async", "exit"]
    observations = [
        {
            "mode": mode or "default",
            "effective_default": mode is None,
            "linear": run_one(mode, interrupt=False),
            "interrupted": run_one(mode, interrupt=True),
        }
        for mode in modes
    ]
    print(
        json.dumps(
            {
                "native_loaded": native is not None,
                "invoke_signature": str(inspect.signature(type(build([], interrupt=False)[0]).invoke)),
                "observations": observations,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
