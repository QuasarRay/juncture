import importlib
import importlib.util
import sys
from pathlib import Path

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph


def assert_private_extension_unimportable():
    assert importlib.util.find_spec("langgraph.channels._langgraph_native") is None
    try:
        importlib.import_module("langgraph.channels._langgraph_native")
    except ModuleNotFoundError:
        return
    raise AssertionError("native payload imported through the public package path")


assert "site-packages" in str(Path(importlib.import_module("langgraph.graph.state").__file__))
assert "site-packages" in str(Path(importlib.import_module("langgraph.checkpoint.memory").__file__))
assert_private_extension_unimportable()

class State(dict):
    pass

graph = StateGraph(dict)
graph.add_node("step", lambda state: {"value": state.get("value", 0) + 1})
graph.set_entry_point("step")
graph.set_finish_point("step")
app = graph.compile(checkpointer=InMemorySaver())
result = app.invoke({"value": 0}, {"configurable": {"thread_id": "wheel-probe"}})
assert result == {"value": 1}, result
native = sys.modules.get("_langgraph_native")
assert native is not None, "runtime did not load the native extension"
assert "/langgraph/.native/" in str(Path(native.__file__).as_posix()), native.__file__
assert_private_extension_unimportable()
print("installed package imports, native-backed graph execution, checkpoint, and private payload checks passed")
print("native payload:", native.__file__)
