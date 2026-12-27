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
artifact = control / "Roadmap" / "evidence" / "bd26c04" / "native-cp312.so"

child = r"""
import json
import logging
import os
import sys
from dataclasses import asdict, dataclass
from langgraph.checkpoint.serde.event_hooks import register_serde_event_listener
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

@dataclass
class Sentinel:
    value: int

scenario = sys.argv[1]
policies = {
    "explicit-allow": [("__main__", "Sentinel")],
    "explicit-block": [("__main__", "Different")],
    "strict-block": None,
    "permissive": True,
}
events = []
messages = []
class Capture(logging.Handler):
    def emit(self, record):
        messages.append(record.getMessage())

logger = logging.getLogger("langgraph.checkpoint.serde.jsonplus")
handler = Capture()
previous_level = logger.level
logger.setLevel(logging.WARNING)
logger.addHandler(handler)
unregister = register_serde_event_listener(events.append)
try:
    serde = JsonPlusSerializer(allowed_msgpack_modules=policies[scenario])
    dumped = serde.dumps_typed(Sentinel(value=7))
    value = serde.loads_typed(dumped)
    if scenario == "explicit-allow" or scenario == "permissive":
        assert type(value) is Sentinel and value.value == 7
        outcome = {"type": type(value).__name__, "value": asdict(value)}
    else:
        assert type(value) is dict and value == {"value": 7}
        outcome = {"type": type(value).__name__, "value": value}
    if scenario == "explicit-block":
        assert len(messages) == 1 and "Blocked deserialization" in messages[0]
        assert events == [{
            "kind": "msgpack_blocked",
            "module": "__main__",
            "name": "Sentinel",
        }]
        second = serde.loads_typed(dumped)
        assert second == {"value": 7}
        assert len(messages) == 1
        assert len(events) == 2
    elif scenario == "strict-block":
        assert len(messages) == 1 and "Blocked deserialization" in messages[0]
        assert len(events) == 1 and events[0]["kind"] == "msgpack_blocked"
    elif scenario == "permissive":
        assert len(messages) == 1 and "unregistered type" in messages[0].lower()
        assert len(events) == 1 and events[0]["kind"] == "msgpack_unregistered_allowed"
    else:
        assert messages == [] and events == []
    if scenario.startswith("explicit-") and "JUNCTURE_NATIVE_LIBRARY" in os.environ:
        native = sys.modules.get("_langgraph_native")
        assert native is not None
        assert hasattr(native, "checkpoint_serde_allowlist_contains")
finally:
    unregister()
    logger.removeHandler(handler)
    logger.setLevel(previous_level)

print(json.dumps({"outcome": outcome, "warnings": messages, "events": events}, sort_keys=True))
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

for scenario in ("explicit-allow", "explicit-block", "strict-block", "permissive"):
    observed = {}
    for name, paths in implementations.items():
        env = os.environ.copy()
        env.pop("JUNCTURE_NATIVE_LIBRARY", None)
        env["PYTHONPATH"] = os.pathsep.join(str(path) for path in paths)
        if name == "candidate-native":
            env["JUNCTURE_NATIVE_LIBRARY"] = str(artifact)
        result = subprocess.run(
            [sys.executable, "-c", child, scenario],
            cwd=workspace,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        observed[name] = json.loads(result.stdout)
    assert observed["upstream"] == observed["candidate-python"]
    assert observed["upstream"] == observed["candidate-native"]

print("strict, permissive and exact MsgPack allowlist behavior matches upstream")
