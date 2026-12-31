from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
from pathlib import Path

control = Path(__file__).resolve().parents[3]
workspace = control.parent
candidate = workspace / ".worktrees" / "juncture-langgraph-transcript"
artifact = control / "Roadmap" / "evidence" / "ce23ad1" / "native-cp312.so"
env = os.environ.copy()
env["JUNCTURE_NATIVE_LIBRARY"] = str(artifact)
env["PYTHONPATH"] = os.pathsep.join(
    (
        str(candidate / "libs" / "checkpoint"),
        str(candidate / "libs" / "langgraph"),
    )
)

child = r'''
import base64
import json
import sys
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

serde = JsonPlusSerializer()
mode = sys.argv[1]
if mode == "produce":
    tag, payload = serde.dumps_typed(None)
    assert tag == "null"
    assert type(payload) is bytes and payload == b""
    result = {"tag": tag, "payload": base64.b64encode(payload).decode("ascii")}
elif mode == "consume-reemit":
    record = json.load(sys.stdin)
    value = serde.loads_typed((record["tag"], base64.b64decode(record["payload"])))
    assert value is None and type(value) is type(None)
    tag, payload = serde.dumps_typed(value)
    result = {"tag": tag, "payload": base64.b64encode(payload).decode("ascii")}
elif mode == "consume":
    record = json.load(sys.stdin)
    value = serde.loads_typed((record["tag"], base64.b64decode(record["payload"])))
    assert value is None and type(value) is type(None)
    result = {"type": type(value).__name__, "value_is_none": value is None}
else:
    raise AssertionError(mode)
native = sys.modules["_langgraph_native"]
assert hasattr(native, "checkpoint_serde_dump_null")
print(json.dumps(result, sort_keys=True))
'''

first = subprocess.run(
    [sys.executable, "-c", child, "produce"],
    env=env,
    capture_output=True,
    text=True,
    check=True,
)
second = subprocess.run(
    [sys.executable, "-c", child, "consume-reemit"],
    env=env,
    input=first.stdout,
    capture_output=True,
    text=True,
    check=True,
)
third = subprocess.run(
    [sys.executable, "-c", child, "consume"],
    env=env,
    input=second.stdout,
    capture_output=True,
    text=True,
    check=True,
)
assert json.loads(third.stdout) == {"type": "NoneType", "value_is_none": True}
print("native null typed serialization passed across isolated Python processes")
