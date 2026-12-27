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
artifact = control / "Roadmap" / "evidence" / "08e6aea" / "native-cp312.so"

child = r"""
import json
import os
import sys
from datetime import datetime, timezone
import ormsgpack
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

value = datetime(2024, 4, 19, 23, 4, 57, 51022, timezone.max)
tag, payload = JsonPlusSerializer().dumps_typed(value)
constructor = ormsgpack.unpackb(
    payload,
    ext_hook=lambda code, data: {
        "code": code,
        "fields": ormsgpack.unpackb(data),
    },
)
restored = JsonPlusSerializer().loads_typed((tag, payload))
assert tag == "msgpack"
assert constructor == {
    "code": 3,
    "fields": [
        "datetime",
        "datetime",
        "2024-04-19T23:04:57.051022+23:59",
        "fromisoformat",
    ],
}
assert type(restored) is datetime and restored == value
if "JUNCTURE_NATIVE_LIBRARY" in os.environ:
    native = sys.modules.get("_langgraph_native")
    assert native is not None
    assert hasattr(native, "checkpoint_serde_dump_datetime")
print(
    json.dumps(
        {"tag": tag, "payload": payload.hex(), "constructor": constructor},
        sort_keys=True,
    )
)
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
print("timezone-aware datetime extension bytes and round-trip match upstream")
