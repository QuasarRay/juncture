"""Check explicit-null resume against the unchanged upstream two-question fixture."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command


def load_fixture(path: Path) -> Any:
    spec = importlib.util.spec_from_file_location("strict_resume_fixture", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load pinned upstream fixture: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    fixture_path = args.fixture.resolve(strict=True)
    fixture = load_fixture(fixture_path)
    saver = MemorySaver()
    graph = fixture._ask_twice(saver)
    config = fixture._config()
    graph.invoke({"log": []}, config)
    (first,) = graph.get_state(config).interrupts

    graph.invoke(Command(resume={first.id: None}), config)
    (second,) = graph.get_state(config).interrupts
    if second.value != "second?" or second.id == first.id:
        raise AssertionError("explicit-null answer did not advance to its own question")

    result = graph.invoke(Command(resume={second.id: "two"}), config)
    if result["log"] != ["None,two"]:
        raise AssertionError(f"resume values were not isolated per question: {result}")

    native = sys.modules.get("_langgraph_native")
    if args.expect_native and (native is None or not hasattr(native, "types_interrupt_id")):
        raise AssertionError("the paired interrupt-ID implementation did not load")
    if not args.expect_native and native is not None:
        raise AssertionError("the pinned reference unexpectedly loaded a native module")

    print(
        json.dumps(
            {
                "fixture": str(fixture_path),
                "fixture_sha256": hashlib.sha256(fixture_path.read_bytes()).hexdigest(),
                "native_extension": native.__file__ if native else None,
                "explicit_null_answer": None,
                "first_id_differs_from_second_id": first.id != second.id,
                "second_interrupt_value": second.value,
                "final_log": result["log"],
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
