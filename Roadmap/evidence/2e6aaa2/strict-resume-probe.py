"""Exercise the extra mixed-map transition against the pinned product wheel."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import UnknownInterruptError
from langgraph.types import Command


def load_upstream_fixture(path: Path) -> Any:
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
    fixture = load_upstream_fixture(fixture_path)
    saver = MemorySaver()
    graph = fixture._parallel(saver)
    config = fixture._config()
    graph.invoke({"log": []}, config)
    before = graph.get_state(config)
    checkpoint_count = len(list(saver.list(config)))
    ids = fixture._pending_ids(graph, config)

    native = sys.modules.get("_langgraph_native")
    native_calls: list[dict[str, int]] = []
    if args.expect_native:
        if native is None or not hasattr(native, "pregel_validate_strict_resume_map"):
            raise AssertionError("the paired native validator did not load")
        native_validator = native.pregel_validate_strict_resume_map

        def record_native_call(
            resume: dict[str, str], pending: set[str], error_type: type
        ) -> None:
            native_calls.append({"resume_keys": len(resume), "pending_ids": len(pending)})
            native_validator(resume, pending, error_type)

        native.pregel_validate_strict_resume_map = record_native_call
    elif native is not None:
        raise AssertionError("the pinned reference unexpectedly loaded a native module")
    try:
        graph.invoke(
            Command(
                resume={
                    fixture.UNKNOWN_ID: "stale answer",
                    ids["a?"]: "yes",
                }
            ),
            config,
        )
    except UnknownInterruptError as error:
        refused = error
    else:
        raise AssertionError("a stale ID beside a valid ID was accepted")

    expected_pending = tuple(sorted(ids.values()))
    if (
        refused.reason != "not_pending"
        or refused.interrupt_ids != (fixture.UNKNOWN_ID,)
        or refused.pending_ids != expected_pending
    ):
        raise AssertionError("the mixed map produced a noncanonical refusal")
    after_refusal = graph.get_state(config)
    if len(list(saver.list(config))) != checkpoint_count:
        raise AssertionError("the refused map wrote a new checkpoint")
    if (after_refusal.values, after_refusal.next, after_refusal.interrupts) != (
        before.values,
        before.next,
        before.interrupts,
    ):
        raise AssertionError("the refused map changed the pending graph state")

    graph.invoke(Command(resume={ids["a?"]: "yes"}), config)
    after_valid = graph.get_state(config)
    remaining = {interrupt.value: interrupt.id for interrupt in after_valid.interrupts}
    if remaining != {"b?": ids["b?"]}:
        raise AssertionError(f"valid answer advanced the wrong question: {remaining}")
    if after_valid.values.get("log") != ["a:yes"]:
        raise AssertionError(f"valid answer produced an unexpected log: {after_valid.values}")
    if args.expect_native and len(native_calls) != 2:
        raise AssertionError(f"expected two native validations, observed {native_calls}")

    print(
        json.dumps(
            {
                "fixture": str(fixture_path),
                "fixture_sha256": hashlib.sha256(fixture_path.read_bytes()).hexdigest(),
                "native_extension": native.__file__ if native else None,
                "native_calls": native_calls,
                "refusal": {
                    "reason": refused.reason,
                    "interrupt_ids": refused.interrupt_ids,
                    "pending_ids": refused.pending_ids,
                    "checkpoint_count_unchanged": True,
                    "state_unchanged": True,
                },
                "valid_resume": {
                    "advanced_question": "a?",
                    "answer": "yes",
                    "remaining_pending": remaining,
                    "log": after_valid.values["log"],
                },
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
