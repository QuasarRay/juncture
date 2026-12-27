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
import logging
from dataclasses import asdict, dataclass
import uuid
from langgraph.checkpoint.serde.encrypted import EncryptedSerializer
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

KEY = b"1234567890123456"
WRONG_KEY = b"abcdefghijklmnop"

@dataclass
class Sentinel:
    value: int

class Capture(logging.Handler):
    def __init__(self):
        super().__init__()
        self.messages = []
    def emit(self, record):
        self.messages.append(record.getMessage())

logger = logging.getLogger("langgraph.checkpoint.serde.jsonplus")
handler = Capture()
previous_level = logger.level
logger.setLevel(logging.WARNING)
logger.addHandler(handler)
try:
    inner = JsonPlusSerializer(allowed_msgpack_modules=None)
    encrypted = EncryptedSerializer.from_pycryptodome_aes(serde=inner, key=KEY)
    value = uuid.UUID(int=1)
    tag, ciphertext = encrypted.dumps_typed(value)
    assert tag == "msgpack+aes"
    assert len(ciphertext) > 32
    restored = encrypted.loads_typed((tag, ciphertext))
    assert type(restored) is uuid.UUID and restored == value

    wrong = EncryptedSerializer.from_pycryptodome_aes(
        serde=JsonPlusSerializer(allowed_msgpack_modules=None), key=WRONG_KEY
    )
    try:
        wrong.loads_typed((tag, ciphertext))
    except Exception as exc:
        wrong_key = {"exception": type(exc).__name__, "message": str(exc)}
    else:
        raise AssertionError("wrong AES key was accepted")

    handler.messages.clear()
    strict = EncryptedSerializer.from_pycryptodome_aes(
        serde=JsonPlusSerializer(allowed_msgpack_modules=None), key=KEY
    )
    strict_tag, strict_payload = strict.dumps_typed(Sentinel(value=7))
    strict_result = strict.loads_typed((strict_tag, strict_payload))
    assert type(strict_result) is dict and strict_result == {"value": 7}
    strict_warnings = list(handler.messages)

    handler.messages.clear()
    allowlisted = EncryptedSerializer.from_pycryptodome_aes(
        serde=JsonPlusSerializer(allowed_msgpack_modules=[("__main__", "Sentinel")]),
        key=KEY,
    )
    allowed_tag, allowed_payload = allowlisted.dumps_typed(Sentinel(value=7))
    allowed_result = allowlisted.loads_typed((allowed_tag, allowed_payload))
    assert type(allowed_result) is Sentinel and allowed_result.value == 7
    allowed_warnings = list(handler.messages)
finally:
    logger.removeHandler(handler)
    logger.setLevel(previous_level)

result = {
    "aes_tag": tag,
    "ciphertext_has_nonce_tag_and_body": len(ciphertext) > 32,
    "uuid_round_trip_type": type(restored).__name__,
    "wrong_key": wrong_key,
    "strict_fallback": {"type": type(strict_result).__name__, "value": strict_result},
    "strict_warnings": strict_warnings,
    "allowlisted": {"type": type(allowed_result).__name__, "value": asdict(allowed_result)},
    "allowlisted_warnings": allowed_warnings,
}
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
print("AES typed payload, wrong-key failure and inner allowlist policy match upstream")
