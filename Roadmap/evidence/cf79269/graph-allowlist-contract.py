from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

control = Path(__file__).resolve().parents[3]
workspace = control.parent
original = workspace / "langgraph"
candidate = workspace / ".worktrees" / "juncture-langgraph-transcript"
artifact = control / "Roadmap" / "evidence" / "cf79269" / "native-cp312.so"

child = r"""
import json
import sys
from dataclasses import dataclass
from typing import Union
from langgraph._internal._serde import collect_allowlist_from_schemas

@dataclass
class Left:
    value: int

@dataclass
class Right:
    value: str

@dataclass
class OtherGraph:
    value: bool

pep604 = collect_allowlist_from_schemas(schemas=[Left | Right])
typing_union = collect_allowlist_from_schemas(schemas=[Union[Left, Right]])
other = collect_allowlist_from_schemas(schemas=[OtherGraph])
expected_pair = {
    ("__main__", "Left"),
    ("__main__", "Right"),
}
assert pep604 == expected_pair
assert typing_union == expected_pair
assert other == {("__main__", "OtherGraph")}
assert pep604.isdisjoint(other)

if "JUNCTURE_NATIVE_LIBRARY" in __import__("os").environ:
    native = sys.modules.get("_langgraph_native")
    assert native is not None
    assert hasattr(native, "checkpoint_serde_union_args")

print(json.dumps({
    "pep604": sorted(pep604),
    "typing_union": sorted(typing_union),
    "other_graph": sorted(other),
}, sort_keys=True))
"""

implementations = {
    "upstream": (original / "libs" / "checkpoint", original / "libs" / "langgraph"),
    "candidate-python": (
        candidate / "libs" / "checkpoint",
        candidate / "libs" / "langgraph",
    ),
    "candidate-native": (
        candidate / "libs" / "checkpoint",
        candidate / "libs" / "langgraph",
    ),
}

observed = {}
for name, paths in implementations.items():
    env = os.environ.copy()
    env.pop("JUNCTURE_NATIVE_LIBRARY", None)
    env["PYTHONPATH"] = os.pathsep.join(str(path) for path in paths)
    if name == "candidate-native":
        env["JUNCTURE_NATIVE_LIBRARY"] = str(artifact)
    result = subprocess.run(
        [sys.executable, "-c", child],
        cwd=workspace,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    observed[name] = json.loads(result.stdout)

assert observed["upstream"] == observed["candidate-python"]
assert observed["upstream"] == observed["candidate-native"]
print("graph union allowlists match upstream and remain graph-scoped")
