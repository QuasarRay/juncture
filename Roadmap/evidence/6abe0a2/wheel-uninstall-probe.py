import importlib
import sys

mode = sys.argv[1]
if mode == "checkpoint-removed":
    from langgraph.graph import StateGraph
    try:
        importlib.import_module("langgraph.checkpoint.memory")
    except ModuleNotFoundError:
        pass
    else:
        raise AssertionError("checkpoint package remained importable after uninstall")
    graph = StateGraph(dict)
    graph.add_node("step", lambda state: {"ok": True})
    graph.set_entry_point("step")
    graph.set_finish_point("step")
    assert graph.compile().invoke({}) == {"ok": True}
    assert sys.modules.get("_langgraph_native") is not None
    print("checkpoint uninstall left core package and native graph execution usable")
elif mode == "core-removed":
    assert importlib.import_module("langgraph.checkpoint.memory").InMemorySaver
    try:
        importlib.import_module("langgraph.graph")
    except ModuleNotFoundError:
        pass
    else:
        raise AssertionError("core package remained importable after uninstall")
    assert importlib.import_module("langgraph_sdk")
    print("core uninstall left checkpoint and SDK packages usable")
else:
    raise SystemExit(f"unknown mode {mode}")
