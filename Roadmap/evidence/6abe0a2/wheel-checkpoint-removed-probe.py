import importlib
from importlib.metadata import distribution, PackageNotFoundError
from pathlib import Path

try:
    distribution("langgraph-checkpoint")
except PackageNotFoundError:
    pass
else:
    raise AssertionError("checkpoint distribution is still registered")
core = distribution("langgraph")
source = core.locate_file("langgraph/graph/state.py")
native_dir = source.parents[1] / ".native"
assert source.is_file(), source
payloads = list(native_dir.glob("_langgraph_native*.so"))
assert len(payloads) == 1, payloads
try:
    importlib.import_module("langgraph.graph")
except ModuleNotFoundError as error:
    assert error.name in {"langgraph.cache", "langgraph.cache.base"}, error
    print("graph import is blocked by its uninstalled checkpoint dependency")
else:
    raise AssertionError("graph unexpectedly imported without its declared checkpoint dependency")
print("core-owned source and native payload remain after checkpoint uninstall")

