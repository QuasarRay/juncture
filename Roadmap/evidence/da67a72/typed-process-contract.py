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
artifact = control / "Roadmap" / "evidence" / "da67a72" / "native-cp312.so"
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

kind, mode = sys.argv[1:]
expected = None if kind == "null" else b"fixture-bytes\x00\xff"
expected_tag = "null" if kind == "null" else "bytes"
serde = JsonPlusSerializer()
if mode == "produce":
    tag, payload = serde.dumps_typed(expected)
    assert tag == expected_tag
    assert type(payload) is bytes
    assert payload == (b"" if kind == "null" else expected)
    result = {"tag": tag, "payload": base64.b64encode(payload).decode("ascii")}
elif mode == "consume-reemit":
    record = json.load(sys.stdin)
    value = serde.loads_typed((record["tag"], base64.b64decode(record["payload"])))
    assert type(value) is type(expected) and value == expected
    tag, payload = serde.dumps_typed(value)
    result = {"tag": tag, "payload": base64.b64encode(payload).decode("ascii")}
elif mode == "consume":
    record = json.load(sys.stdin)
    value = serde.loads_typed((record["tag"], base64.b64decode(record["payload"])))
    assert type(value) is type(expected) and value == expected
    result = {"type": type(value).__name__, "round_trip": True}
else:
    raise AssertionError(mode)
native = sys.modules["_langgraph_native"]
assert hasattr(native, "checkpoint_serde_dump_null")
assert hasattr(native, "checkpoint_serde_dump_bytes")
print(json.dumps(result, sort_keys=True))
'''

for kind in ("null", "bytes"):
    first = subprocess.run(
        [sys.executable, "-c", child, kind, "produce"],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    second = subprocess.run(
        [sys.executable, "-c", child, kind, "consume-reemit"],
        env=env,
        input=first.stdout,
        capture_output=True,
        text=True,
        check=True,
    )
    third = subprocess.run(
        [sys.executable, "-c", child, kind, "consume"],
        env=env,
        input=second.stdout,
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(third.stdout)["round_trip"] is True

print("native null and bytes typed serde passed across isolated Python processes")
