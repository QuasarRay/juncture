from __future__ import annotations

import os
from collections import Counter
from pathlib import Path

import pytest

from parity.conformance import prepare_source
from parity.conformance_compare import (
    ConformanceMismatch,
    reconcile_callbacks,
    reconcile_capabilities,
)


def _candidate_types():
    root = Path(os.environ["JUNCTURE_CANDIDATE_ROOT"])
    prepare_source(root, "candidate")
    from langgraph.checkpoint.base import BaseCheckpointSaver
    from langgraph.checkpoint.conformance.capabilities import DetectedCapabilities
    from langgraph.checkpoint.memory import InMemorySaver

    return BaseCheckpointSaver, DetectedCapabilities, InMemorySaver


def test_missing_callback_is_rejected() -> None:
    expected = Counter({("put", "test_put_returns_config"): 1})
    observed = Counter()
    with pytest.raises(ConformanceMismatch, match="missing="):
        reconcile_callbacks(expected, observed, "candidate")


def test_duplicate_callback_is_rejected() -> None:
    expected = Counter({("put", "test_put_returns_config"): 1})
    observed = Counter({("put", "test_put_returns_config"): 2})
    with pytest.raises(ConformanceMismatch, match="extra="):
        reconcile_callbacks(expected, observed, "candidate")


def test_missing_required_override_is_rejected() -> None:
    base, detector, saver_type = _candidate_types()
    expected = {item.value for item in detector.from_instance(saver_type()).detected}

    class MissingPutSaver(saver_type):
        aput = base.aput

    actual = {item.value for item in detector.from_instance(MissingPutSaver()).detected}
    with pytest.raises(ConformanceMismatch, match="missing={'put'}"):
        reconcile_capabilities(expected, actual, "removed required override")


def test_added_unsupported_override_is_rejected() -> None:
    _, detector, saver_type = _candidate_types()
    expected = {item.value for item in detector.from_instance(saver_type()).detected}

    class AddedCopyThreadSaver(saver_type):
        async def acopy_thread(self, source: str, target: str) -> None:
            return None

    actual = {
        item.value for item in detector.from_instance(AddedCopyThreadSaver()).detected
    }
    with pytest.raises(ConformanceMismatch, match="extra={'copy_thread'}"):
        reconcile_capabilities(expected, actual, "added unsupported override")
