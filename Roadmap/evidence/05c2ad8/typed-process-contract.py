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
artifact = control / "Roadmap" / "evidence" / "05c2ad8" / "native-cp312.so"
env = os.environ.copy()
env["JUNCTURE_NATIVE_LIBRARY"] = str(artifact)
env["PYTHONPATH"] = os.pathsep.join(
    (
        str(candidate / "libs" / "checkpoint"),
        str(candidate / "libs" / "langgraph"),
    )
)

child = r"""
import base64
import json
import sys
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer, _msgpack_enc

kind, mode = sys.argv[1:]
fixture_bytes = b"fixture-bytes\x00\xff"
strings = {
    "empty": "",
    "short": "langgraph",
    "fixstr-max": "x" * 31,
    "str8-min": "x" * 32,
    "str8-max": "x" * 255,
    "str16-min": "x" * 256,
    "unicode": "Junção 🦀",
}
expected = {
    "null": None,
    "bytes": fixture_bytes,
    "bytearray": bytearray(fixture_bytes),
    **strings,
}[kind]
expected_tag = kind if kind in {"null", "bytes", "bytearray"} else "msgpack"
serde = JsonPlusSerializer()

def assert_value(value):
    assert type(value) is type(expected) and value == expected

def assert_string_bytes(payload):
    assert type(expected) is str
    assert payload == _msgpack_enc(expected)

if mode == "produce":
    tag, payload = serde.dumps_typed(expected)
    assert tag == expected_tag
    if kind == "null":
        assert type(payload) is bytes and payload == b""
    elif kind in {"bytes", "bytearray"}:
        assert type(payload) is type(expected) and bytes(payload) == fixture_bytes
    else:
        assert type(payload) is bytes
        assert_string_bytes(payload)
    result = {"tag": tag, "payload": base64.b64encode(payload).decode("ascii")}
elif mode == "consume-reemit":
    record = json.load(sys.stdin)
    payload = base64.b64decode(record["payload"])
    value = serde.loads_typed((record["tag"], payload))
    assert_value(value)
    tag, payload = serde.dumps_typed(value)
    assert tag == expected_tag
    if kind in strings:
        assert_string_bytes(payload)
    result = {"tag": tag, "payload": base64.b64encode(payload).decode("ascii")}
elif mode == "consume":
    record = json.load(sys.stdin)
    value = serde.loads_typed(
        (record["tag"], base64.b64decode(record["payload"]))
    )
    assert_value(value)
    result = {"type": type(value).__name__, "round_trip": True}
else:
    raise AssertionError(mode)

native = sys.modules["_langgraph_native"]
for name in (
    "checkpoint_serde_dump_null",
    "checkpoint_serde_dump_bytes",
    "checkpoint_serde_dump_bytearray",
    "checkpoint_serde_dump_msgpack_string",
):
    assert hasattr(native, name), name
print(json.dumps(result, sort_keys=True))
"""

for kind in (
    "null",
    "bytes",
    "bytearray",
    "empty",
    "short",
    "fixstr-max",
    "str8-min",
    "str8-max",
    "str16-min",
    "unicode",
):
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

print("native null, bytes, bytearray and MessagePack string serde passed across isolated processes")
