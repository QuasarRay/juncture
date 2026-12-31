import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from langgraph.managed.base import ManagedValue, is_managed_value

calls = []
def profile(frame, event, argument):
    if event == "c_call" and getattr(argument, "__name__", "") == "managed_is_value":
        calls.append(argument.__name__)

sys.setprofile(profile)
assert is_managed_value(ManagedValue)
assert is_managed_value(ManagedValue)
sys.setprofile(None)
assert len(calls) == 2, calls
native = Path(sys.modules["_langgraph_native"].__file__)
record = {
    "pid": os.getpid(),
    "native_path": str(native),
    "native_sha256": hashlib.sha256(native.read_bytes()).hexdigest(),
    "operation": "managed_is_value",
    "calls": len(calls),
}
backup = native.with_suffix(native.suffix + ".held")
assert not backup.exists()
os.replace(native, backup)
try:
    code = "from langgraph.managed.base import ManagedValue, is_managed_value; is_managed_value(ManagedValue)"
    child = subprocess.run([sys.executable, "-c", code], cwd="/tmp", capture_output=True, text=True)
    record["missing_payload_exit"] = child.returncode
    record["missing_payload_error"] = child.stderr.strip().splitlines()[-1]
    assert child.returncode != 0 and "Juncture native extension is not installed" in child.stderr
finally:
    os.replace(backup, native)
print(json.dumps(record, sort_keys=True, indent=2))
