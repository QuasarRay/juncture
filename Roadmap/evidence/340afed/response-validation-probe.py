"""Verify native dispatch and the response-validation exception boundary."""

from __future__ import annotations

import argparse
import inspect
import json
import sys
from typing import Any

from pydantic import TypeAdapter, ValidationError

from langgraph.errors import is_invalid_resume
from langgraph.types import _interrupt_id, _validate_resume


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-native", action="store_true")
    args = parser.parse_args()
    _interrupt_id("task:response-validation", 0)
    native = sys.modules.get("_langgraph_native")
    calls: list[dict[str, str]] = []
    if args.expect_native:
        if native is None or not hasattr(native, "types_validate_resume"):
            raise AssertionError("the paired response validator did not load")
        native_validate = native.types_validate_resume

        def record_call(
            adapter: Any,
            value: Any,
            validation_error_type: type[BaseException],
            mark_invalid_resume: Any,
        ) -> Any:
            calls.append({"value_type": type(value).__name__})
            return native_validate(
                adapter, value, validation_error_type, mark_invalid_resume
            )

        native.types_validate_resume = record_call
    elif native is not None:
        raise AssertionError("the pinned reference unexpectedly loaded a native module")

    accepted = _validate_resume(TypeAdapter(int), "7")
    if accepted != 7:
        raise AssertionError(f"valid response was not adapted: {accepted!r}")

    try:
        _validate_resume(TypeAdapter(int), "not an integer")
    except ValidationError as error:
        if not is_invalid_resume(error):
            raise AssertionError("Pydantic response errors lost their invalid-resume marker")
        pydantic_error = type(error).__name__
    else:
        raise AssertionError("invalid response schema value was accepted")

    class OtherAdapter:
        def validate_python(self, value: Any) -> Any:
            raise ValueError("unrelated adapter error")

    try:
        _validate_resume(OtherAdapter(), None)  # type: ignore[arg-type]
    except ValueError as error:
        if str(error) != "unrelated adapter error" or is_invalid_resume(error):
            raise AssertionError("unrelated errors changed classification")
    else:
        raise AssertionError("unrelated adapter error did not propagate")

    if args.expect_native and len(calls) != 3:
        raise AssertionError(f"expected three native calls, observed {calls}")
    print(
        json.dumps(
            {
                "native_extension": native.__file__ if native else None,
                "function_module": _validate_resume.__module__,
                "function_signature": str(inspect.signature(_validate_resume)),
                "native_calls": calls,
                "valid_result": accepted,
                "invalid_error_type": pydantic_error,
                "invalid_error_classified": True,
                "unrelated_error_propagated_unmarked": True,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
