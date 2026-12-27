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
artifact = control / "Roadmap" / "evidence" / "bd1d352" / "native-cp312.so"

child = r"""
import json
import os
import sys
import uuid
import ormsgpack
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

operation = __import__("sys").argv[1]
serde = JsonPlusSerializer()
if operation == "uuid":
    value = uuid.UUID(int=1)
    tag, payload = serde.dumps_typed(value)
    constructor = ormsgpack.unpackb(
        payload,
        ext_hook=lambda code, data: {
            "code": code,
            "fields": ormsgpack.unpackb(data),
        },
    )
    restored = serde.loads_typed((tag, payload))
    assert tag == "msgpack"
    assert constructor == {
        "code": 0,
        "fields": ["uuid", "UUID", "00000000000000000000000000000001"],
    }
    assert type(restored) is uuid.UUID and restored == value
    if "JUNCTURE_NATIVE_LIBRARY" in os.environ:
        native = sys.modules.get("_langgraph_native")
        assert native is not None
        assert hasattr(native, "checkpoint_serde_dump_uuid")
    result = {"tag": tag, "payload": payload.hex(), "constructor": constructor}
elif operation == "unknown-extension":
    payload = ormsgpack.packb(ormsgpack.Ext(99, b"future-extension"))
    value = serde.loads_typed(("msgpack", payload))
    assert value is None
    result = {"type": type(value).__name__, "value": value}
elif operation == "unknown-tag":
    try:
        serde.loads_typed(("future-tag", b"payload"))
    except Exception as exc:
        result = {"exception": type(exc).__name__, "message": str(exc)}
    else:
        raise AssertionError("unknown typed tag was accepted")
elif operation == "malformed-msgpack":
    try:
        serde.loads_typed(("msgpack", b"\xc7"))
    except Exception as exc:
        result = {"exception": type(exc).__name__, "message": str(exc)}
    else:
        raise AssertionError("truncated extension was accepted")
else:
    raise AssertionError(operation)
print(json.dumps(result, sort_keys=True))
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

for operation in ("uuid", "unknown-extension", "unknown-tag", "malformed-msgpack"):
    observed = {}
    for name, paths in implementations.items():
        env = os.environ.copy()
        env.pop("JUNCTURE_NATIVE_LIBRARY", None)
        env["PYTHONPATH"] = os.pathsep.join(str(path) for path in paths)
        if name == "candidate-native":
            env["JUNCTURE_NATIVE_LIBRARY"] = str(artifact)
        result = subprocess.run(
            [sys.executable, "-c", child, operation],
            cwd=workspace,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        observed[name] = json.loads(result.stdout)
    assert observed["upstream"] == observed["candidate-python"]
    assert observed["upstream"] == observed["candidate-native"]

print("UUID constructor bytes and unknown/malformed behavior match upstream")
