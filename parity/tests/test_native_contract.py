import operator
import sys
import traceback

import pytest
from langchain_core.callbacks import (
    AsyncCallbackManager,
    BaseCallbackHandler,
    CallbackManager,
)
from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage
from langchain_core.runnables.config import var_child_runnable_config
from langgraph._internal._config import (
    DEFAULT_RECURSION_LIMIT,
    ensure_config,
    get_async_callback_manager_for_config,
    get_callback_manager_for_config,
    merge_configs,
)
from langgraph._internal._constants import OVERWRITE, ROOT
from langgraph._internal._typing import MISSING
from langgraph.channels.any_value import AnyValue
from langgraph.channels.binop import BinaryOperatorAggregate, _get_overwrite
from langgraph.channels.delta import DeltaChannel
from langgraph.channels.ephemeral_value import EphemeralValue
from langgraph.channels.last_value import LastValue, LastValueAfterFinish
from langgraph.channels.named_barrier_value import (
    NamedBarrierValue,
    NamedBarrierValueAfterFinish,
)
from langgraph.channels.topic import Topic
from langgraph.channels.transcript import TranscriptChannel, _written
from langgraph.channels.untracked_value import UntrackedValue
from langgraph.checkpoint.base.id import uuid6
from langgraph.checkpoint.serde.types import _TranscriptRef
from langgraph.errors import (
    EmptyChannelError,
    ErrorCode,
    InvalidUpdateError,
    create_error_message,
)
from langgraph.graph.message import REMOVE_ALL_MESSAGES, add_messages
from langgraph.types import Overwrite

_NATIVE_CALLS: list[str] = []


def _profile_native_calls(frame, event, argument):
    if (
        event == "c_call"
        and getattr(argument, "__module__", None) == "_langgraph_native"
    ):
        _NATIVE_CALLS.append(argument.__name__)


sys.setprofile(_profile_native_calls)


def native_count(function_name=None):
    if function_name is not None:
        return _NATIVE_CALLS.count(function_name)
    return len(_NATIVE_CALLS)


def test_native_error_message_matches_reference_contract():
    before = native_count("errors_create_error_message")

    message = create_error_message(
        message="A concise test message.",
        error_code=ErrorCode.INVALID_CONCURRENT_GRAPH_UPDATE,
    )

    assert message == (
        "A concise test message.\n"
        "For troubleshooting, visit: "
        "https://docs.langchain.com/oss/python/langgraph/"
        "errors/INVALID_CONCURRENT_GRAPH_UPDATE"
    )
    assert native_count("errors_create_error_message") == before + 1


def test_uuid6_checkpoint_identifiers_use_native_field_encoding():
    before = native_count("uuid6_int")

    first = uuid6(node=0x0001_0000_0000_0001, clock_seq=-1)
    second = uuid6(node=0xABCD_EF12_3456, clock_seq=0x7FFF)

    assert first.version == 6
    assert first.variant == "specified in RFC 4122"
    assert first.node == 1
    assert first.clock_seq == 0x3FFF
    assert second.node == 0xABCD_EF12_3456
    assert second.clock_seq == 0x3FFF
    assert second.time > first.time
    assert native_count("uuid6_int") == before + 2


def test_upstream_last_value_contract_runs_through_native():
    channel = LastValue(int, "numbers").from_checkpoint(MISSING)
    before = native_count()

    assert channel.update([]) is False
    assert native_count() == before + 2
    with pytest.raises(EmptyChannelError):
        channel.get()
    assert native_count() == before + 3

    values = [3]
    assert channel.update(values) is True
    assert native_count() == before + 5
    assert channel.get() == 3
    assert native_count() == before + 6

    previous = channel.value
    with pytest.raises(InvalidUpdateError):
        channel.update([5, 6])
    assert channel.value is previous
    assert native_count() == before + 8

    assert channel.update([4]) is True
    assert channel.checkpoint() == 4
    resumed = LastValue(int, "numbers").from_checkpoint(channel.checkpoint())
    assert resumed.get() == 4
    assert native_count() == before + 11


def test_last_value_error_preserves_python_exception_contract():
    channel = LastValue(int, "numbers")

    with pytest.raises(InvalidUpdateError) as raised:
        channel.update([5, 6])

    error = raised.value
    assert type(error) is InvalidUpdateError
    expected_message = (
        "At key 'numbers': Can receive only one value per step. Use an Annotated key to handle multiple values.\n"
        "For troubleshooting, visit: https://docs.langchain.com/oss/python/langgraph/errors/INVALID_CONCURRENT_GRAPH_UPDATE"
    )
    assert error.args == (expected_message,)
    assert error.__cause__ is None
    assert error.__context__ is None
    assert any(
        frame.name == "update" and frame.filename.endswith("/channels/last_value.py")
        for frame in traceback.extract_tb(error.__traceback__)
    )


def test_last_value_after_finish_contract_runs_through_native():
    channel = LastValueAfterFinish(int, "numbers").from_checkpoint(MISSING)
    before = native_count()

    assert channel.update([]) is False
    assert native_count() == before + 1
    assert channel.is_available() is False
    with pytest.raises(EmptyChannelError):
        channel.get()

    assert channel.update([11]) is True
    assert channel.is_available() is False
    with pytest.raises(EmptyChannelError):
        channel.get()

    assert channel.finish() is True
    assert channel.is_available() is True
    assert channel.get() == 11
    checkpoint = channel.checkpoint()
    assert checkpoint == (11, True)

    resumed = LastValueAfterFinish(int, "numbers").from_checkpoint(checkpoint)
    assert resumed.get() == 11
    assert resumed.finish() is False
    assert channel.consume() is True
    assert channel.consume() is False
    assert channel.is_available() is False
    assert native_count() == before + 15


def test_ephemeral_value_contract_runs_through_native():
    channel = EphemeralValue(int, guard=True)
    channel.key = "numbers"
    before = native_count()

    assert channel.update([]) is False
    assert native_count() == before + 1
    assert channel.is_available() is False
    assert channel.update([3]) is True
    assert channel.get() == 3
    assert channel.checkpoint() == 3
    assert channel.is_available() is True
    assert native_count() == before + 6

    previous = channel.value
    with pytest.raises(InvalidUpdateError):
        channel.update([5, 6])
    assert channel.value is previous
    assert native_count() == before + 7

    assert channel.update([]) is True
    with pytest.raises(EmptyChannelError):
        channel.get()
    assert channel.is_available() is False
    assert channel.update([]) is False
    assert native_count() == before + 11

    permissive = EphemeralValue(int, guard=False).from_checkpoint(MISSING)
    assert permissive.update([7, 8]) is True
    assert permissive.get() == 8
    assert native_count() == before + 13


def test_untracked_value_contract_runs_through_native():
    channel = UntrackedValue(dict, guard=True)
    channel.key = "session"
    before = native_count()

    assert channel.update([]) is False
    assert channel.is_available() is False
    with pytest.raises(EmptyChannelError):
        channel.get()
    data = {"session": "first"}
    assert channel.update([data]) is True
    assert channel.get() is data
    assert channel.checkpoint() is MISSING
    assert channel.is_available() is True
    assert channel.update([]) is False
    assert channel.get() is data

    with pytest.raises(InvalidUpdateError):
        channel.update([data, {"session": "rejected"}])
    assert channel.get() is data

    permissive = UntrackedValue(dict, guard=False)
    assert permissive.update([data, {"session": "last"}]) is True
    assert permissive.get() == {"session": "last"}
    restored = UntrackedValue(dict).from_checkpoint(permissive.checkpoint())
    with pytest.raises(EmptyChannelError):
        restored.get()
    assert native_count() == before + 15


def test_topic_contract_runs_through_native():
    channel = Topic(str).from_checkpoint(MISSING)
    before = native_count()

    assert channel.update([]) is False
    with pytest.raises(EmptyChannelError):
        channel.get()
    assert channel.is_available() is False
    assert native_count() == before + 3

    assert channel.update(["a", ["b", "c"]]) is True
    returned = channel.get()
    assert returned == ["a", "b", "c"]
    returned.append("outside")
    assert channel.get() == ["a", "b", "c"]
    checkpoint = channel.checkpoint()
    resumed = Topic(str).from_checkpoint(checkpoint)
    assert resumed.get() == ["a", "b", "c"]
    assert native_count() == before + 8

    assert channel.update([[]]) is True
    assert channel.is_available() is False
    assert channel.update([]) is False
    with pytest.raises(EmptyChannelError):
        channel.get()

    accumulating = Topic(str, accumulate=True).from_checkpoint(MISSING)
    assert accumulating.update(["x", ["y"]]) is True
    assert accumulating.update([]) is False
    assert accumulating.get() == ["x", "y"]
    accumulated_checkpoint = accumulating.checkpoint()
    assert accumulating.update(["z"]) is True
    assert accumulated_checkpoint == ["x", "y", "z"]
    assert Topic(str, accumulate=True).from_checkpoint(
        accumulated_checkpoint
    ).get() == ["x", "y", "z"]
    assert native_count() == before + 18


def test_binary_operator_contract_runs_through_native():
    channel = BinaryOperatorAggregate(int, operator.add)
    before = native_count()

    assert channel.update([]) is False
    assert channel.get() == 0
    assert channel.is_available() is True
    assert channel.checkpoint() == 0
    assert channel.update([1, 2, 3]) is True
    assert channel.get() == 6
    assert channel.update([4]) is True
    checkpoint = channel.checkpoint()
    resumed = BinaryOperatorAggregate(int, operator.add).from_checkpoint(checkpoint)
    assert resumed.get() == 10

    assert channel.update([5, Overwrite(100), 200]) is True
    assert channel.get() == 100
    with pytest.raises(InvalidUpdateError):
        channel.update([Overwrite(8), Overwrite(9)])
    assert channel.get() == 8
    assert native_count() == before + 18

    failure = RuntimeError("reducer failed")

    def fail_on_two(left, right):
        if right == 2:
            raise failure
        return left + right

    partial = BinaryOperatorAggregate(int, fail_on_two)
    with pytest.raises(RuntimeError, match="reducer failed") as caught:
        partial.update([1, 2])
    assert caught.value is failure
    assert partial.value == 1
    assert native_count() == before + 20


def test_binary_operator_overwrite_decoder_runs_through_native():
    channel = BinaryOperatorAggregate(int, operator.add)
    before = native_count()

    assert _get_overwrite(Overwrite(12)) == (True, 12)
    assert _get_overwrite({OVERWRITE: 13}) == (True, 13)
    assert _get_overwrite({"type": OVERWRITE, "value": 14}) == (True, 14)
    assert _get_overwrite({"type": "human", "value": 15}) == (False, None)
    assert native_count() == before + 4

    assert channel.update([2, {OVERWRITE: 10}, 99]) is True
    assert channel.get() == 10
    assert native_count() == before + 7


def test_named_barrier_contract_runs_through_native():
    channel = NamedBarrierValue(str, {"a", "b"})
    channel.key = "barrier"
    before = native_count()

    assert channel.update(["a", "a"]) is True
    checkpoint = channel.checkpoint()
    assert channel.is_available() is False
    with pytest.raises(EmptyChannelError):
        channel.get()
    assert channel.update(["b"]) is True
    assert checkpoint == {"a", "b"}
    assert channel.is_available() is True
    assert channel.get() is None
    assert channel.consume() is True
    assert checkpoint == {"a", "b"}
    assert channel.is_available() is False
    assert channel.consume() is False

    with pytest.raises(InvalidUpdateError):
        channel.update(["c"])
    assert channel.checkpoint() == set()
    with pytest.raises(InvalidUpdateError):
        channel.update(["a", "c"])
    assert channel.checkpoint() == {"a"}
    assert native_count() == before + 14


def test_named_barrier_after_finish_contract_runs_through_native():
    channel = NamedBarrierValueAfterFinish(str, {"done"})
    before = native_count()

    assert channel.update([]) is False
    assert channel.finish() is False
    assert channel.is_available() is False
    with pytest.raises(EmptyChannelError):
        channel.get()
    assert channel.update(["done"]) is True
    assert channel.finish() is True
    assert channel.is_available() is True
    assert channel.get() is None
    checkpoint = channel.checkpoint()
    assert checkpoint == ({"done"}, True)
    resumed = NamedBarrierValueAfterFinish(str, {"done"}).from_checkpoint(checkpoint)
    assert resumed.is_available() is True
    assert resumed.finish() is False
    assert channel.consume() is True
    assert channel.is_available() is False
    assert channel.consume() is False
    assert channel.finish() is False

    empty = NamedBarrierValueAfterFinish(str, set())
    assert empty.finish() is True
    assert empty.is_available() is True
    assert empty.get() is None
    assert native_count() == before + 18


def test_any_value_contract_runs_through_native():
    channel = AnyValue(object, "any").from_checkpoint(MISSING)
    before = native_count()

    assert channel.update([]) is False
    with pytest.raises(EmptyChannelError):
        channel.get()
    assert channel.is_available() is False
    assert channel.update([1, 2]) is True
    assert channel.get() == 2
    assert channel.checkpoint() == 2
    assert channel.update([]) is True
    assert channel.is_available() is False
    assert channel.checkpoint() is MISSING
    assert channel.update([None]) is True
    assert channel.get() is None
    assert channel.is_available() is True
    assert native_count() == before + 12


def test_delta_channel_contract_runs_through_native():
    def reducer(state, values):
        return state + values

    channel = DeltaChannel(reducer, list).from_checkpoint(MISSING)
    before = native_count()

    assert channel.update([]) is False
    assert channel.update(["a", "b"]) is True
    assert channel.get() == ["a", "b"]
    assert channel.is_available() is True
    assert channel.checkpoint() is MISSING
    assert channel.update([Overwrite(["reset"]), "ignored"]) is True
    assert channel.get() == ["reset"]
    with pytest.raises(InvalidUpdateError):
        channel.update([Overwrite(["first"]), Overwrite(["second"])])
    assert channel.value == ["reset"]

    assert (
        channel.replay_writes([("task-a", "items", "x"), ("task-b", "items", "y")])
        is None
    )
    assert channel.get() == ["reset", "x", "y"]
    assert (
        channel.replay_writes(
            [
                ("task-a", "items", "ignored"),
                ("task-b", "items", Overwrite(["base"])),
                ("task-c", "items", "z"),
            ]
        )
        is None
    )
    assert channel.get() == ["base", "z"]
    assert native_count() == before + 27


@pytest.mark.parametrize(
    "value",
    [None, False, 0, b"\x00\xff", object()],
    ids=["none", "false", "zero", "bytes", "opaque-object"],
)
def test_native_values_preserve_identity_without_conflating_missing(value):
    channel = LastValue(object).from_checkpoint(MISSING)
    before = native_count()

    assert channel.is_available() is False
    with pytest.raises(EmptyChannelError):
        channel.get()
    assert channel.update([value]) is True
    assert channel.is_available() is True
    assert channel.get() is value
    assert channel.checkpoint() is value
    assert native_count() == before + 6


def test_add_messages_merge_runs_through_native_and_preserves_contract():
    original = HumanMessage(content="old", id=None)
    appended = HumanMessage(content="new", id=None)
    base = [original]
    before = native_count()

    merged = add_messages(base, [appended])
    assert merged is not base
    assert merged == [original, appended]
    assert isinstance(original.id, str)
    assert isinstance(appended.id, str)
    assert native_count() == before + 1

    replacement = AIMessage(content="updated", id=original.id)
    replaced = add_messages(merged, [replacement])
    assert replaced[0] is replacement
    assert replaced[1] is appended
    assert native_count() == before + 2

    with pytest.raises(
        ValueError,
        match=r"Attempting to delete a message with an ID that doesn't exist \('missing'\)",
    ):
        add_messages(replaced, [RemoveMessage(id="missing")])
    assert native_count() == before + 3

    tail = HumanMessage(content="after reset", id="tail")
    reset = add_messages(
        replaced,
        [RemoveMessage(id=REMOVE_ALL_MESSAGES), tail],
    )
    assert reset == [tail]
    assert reset[0] is tail
    assert native_count() == before + 4


def test_add_messages_indexed_runs_through_native_and_preserves_cache_contract():
    indexed = add_messages._langgraph_indexed_reducer
    original = HumanMessage(content="original", id="message-1")
    second = AIMessage(content="second", id="message-2")
    before = native_count()

    merged, index, obj_ids = indexed([], [original])
    assert merged == [original]
    assert index == {"message-1": 0}
    assert obj_ids == {id(original)}
    assert native_count() == before + 1

    cached = (merged, index, obj_ids)
    replacement = AIMessage(content="replacement", id="message-1")
    reused, reused_index, reused_obj_ids = indexed(
        [object()], [replacement, second], cached
    )
    assert reused is merged
    assert reused_index is index
    assert reused_obj_ids is obj_ids
    assert reused == [replacement, second]
    assert reused_obj_ids == {id(replacement), id(second)}
    assert native_count() == before + 2

    removed, removed_index, removed_obj_ids = indexed(
        [object()], [RemoveMessage(id="message-1")], cached
    )
    assert removed == [second]
    assert removed_index == {"message-2": 0}
    assert removed_obj_ids == {id(second)}
    assert removed_index is index
    assert removed_obj_ids is obj_ids
    assert native_count() == before + 3

    empty_cached = (removed, removed_index, removed_obj_ids)
    empty_right = indexed([object()], [], empty_cached)
    assert empty_right == empty_cached
    assert empty_right is empty_cached
    assert empty_right[0] is removed
    assert native_count() == before + 4

    with pytest.raises(
        ValueError,
        match=r"Attempting to delete a message with an ID that doesn't exist \('missing'\)",
    ):
        indexed([], [RemoveMessage(id="missing")])
    assert native_count() == before + 5

    changing = HumanMessage(content="changes ID", id="before")
    stale, stale_index, stale_obj_ids = indexed([], [changing])
    assert native_count() == before + 6
    changing.id = "after"
    rebuilt, rebuilt_index, rebuilt_obj_ids = indexed(
        [], [changing], (stale, stale_index, stale_obj_ids)
    )
    assert rebuilt is not stale
    assert rebuilt == [changing]
    assert rebuilt_index == {"after": 0}
    assert rebuilt_obj_ids == {id(changing)}
    assert native_count() == before + 7

    duplicate_left = [
        HumanMessage(content="first duplicate", id="duplicate"),
        AIMessage(content="second duplicate", id="duplicate"),
    ]
    duplicated, duplicate_index, duplicate_obj_ids = indexed(duplicate_left, [])
    assert duplicated == duplicate_left
    assert duplicate_index is None
    assert duplicate_obj_ids is None
    assert native_count() == before + 8

    reset_tail = HumanMessage(content="after reset", id="reset-tail")
    reset, reset_index, reset_obj_ids = indexed(
        [HumanMessage(content="discarded", id=None)],
        [RemoveMessage(id=REMOVE_ALL_MESSAGES), reset_tail],
    )
    assert reset == [reset_tail]
    assert reset_index is None
    assert reset_obj_ids is None
    assert native_count() == before + 9


def test_async_callback_manager_configuration_runs_through_native():
    before = native_count()

    manager = get_async_callback_manager_for_config(
        {"callbacks": None}, tags=["x", "y"]
    )
    assert isinstance(manager, AsyncCallbackManager)
    assert manager.inheritable_tags == ["x", "y"]
    assert native_count() == before + 1

    merged = get_async_callback_manager_for_config(
        {"callbacks": None, "tags": ["a"]}, tags=["b"]
    )
    assert isinstance(merged, AsyncCallbackManager)
    assert merged.inheritable_tags == ["a", "b"]
    assert native_count() == before + 2

    existing = AsyncCallbackManager.configure(
        inheritable_tags=["base"], inheritable_metadata={"base": "value"}
    )
    reused = get_async_callback_manager_for_config(
        {
            "callbacks": existing,
            "tags": ["config"],
            "metadata": {"call": "value"},
        },
        tags=["extra"],
    )
    assert reused is existing
    assert reused.inheritable_tags == ["base", "config", "extra"]
    assert reused.inheritable_metadata == {"base": "value", "call": "value"}
    assert native_count() == before + 3


def test_callback_manager_configuration_runs_through_native():
    before = native_count()

    manager = get_callback_manager_for_config({"callbacks": None}, tags=["x", "y"])
    assert isinstance(manager, CallbackManager)
    assert manager.inheritable_tags == ["x", "y"]
    assert native_count() == before + 1

    merged = get_callback_manager_for_config(
        {"callbacks": None, "tags": ["a"]}, tags=["b"]
    )
    assert isinstance(merged, CallbackManager)
    assert merged.inheritable_tags == ["a", "b"]
    assert native_count() == before + 2

    existing = CallbackManager.configure(
        inheritable_tags=["base"], inheritable_metadata={"base": "value"}
    )
    reused = get_callback_manager_for_config(
        {
            "callbacks": existing,
            "tags": ["config"],
            "metadata": {"call": "value"},
        },
        tags=["extra"],
    )
    assert reused is existing
    assert reused.inheritable_tags == ["base", "config", "extra"]
    assert reused.inheritable_metadata == {"base": "value", "call": "value"}
    assert native_count() == before + 3


def test_explicit_thread_coordinate_clears_ambient_namespace_through_native():
    ambient = {
        "configurable": {
            "thread_id": "parent",
            "checkpoint_ns": "parent:task",
            "checkpoint_id": "checkpoint-1",
        }
    }
    explicit = {"configurable": {"thread_id": "child"}}
    token = var_child_runnable_config.set(ambient)
    before = native_count()
    try:
        merged = ensure_config(explicit)
    finally:
        var_child_runnable_config.reset(token)

    assert merged["configurable"] == {"thread_id": "child"}
    assert ambient["configurable"]["checkpoint_ns"] == "parent:task"
    assert explicit == {"configurable": {"thread_id": "child"}}
    assert (
        _NATIVE_CALLS[before:].count("config_has_explicit_checkpoint_coordinate") == 1
    )
    assert _NATIVE_CALLS[before:].count("config_merge_configurable") == 1


def test_ensure_config_tag_merge_preserves_order_and_duplicates_through_native():
    first = {"tags": ["shared", "alpha"]}
    second = {"tags": ["shared", "beta"]}
    before = native_count()

    merged = ensure_config(first, second)

    assert merged["tags"] == ["shared", "alpha", "shared", "beta"]
    assert first == {"tags": ["shared", "alpha"]}
    assert second == {"tags": ["shared", "beta"]}
    assert native_count() == before + 2


def test_ensure_config_skips_ambient_tags_without_mutating_inputs_through_native():
    ambient = {"tags": ["inherited"]}
    explicit = {"tags": ["inherited", "own"]}
    token = var_child_runnable_config.set(ambient)
    before = native_count()
    try:
        merged = ensure_config(explicit)
    finally:
        var_child_runnable_config.reset(token)

    assert merged["tags"] == ["inherited", "own"]
    assert ambient == {"tags": ["inherited"]}
    assert explicit == {"tags": ["inherited", "own"]}
    assert native_count() == before + 1


def test_ensure_config_configurable_merge_preserves_ambient_values_through_native():
    ambient = {
        "configurable": {
            "thread_id": "parent",
            "checkpoint_ns": "parent:task",
            "ls_agent_type": "parent",
        }
    }
    explicit = {"configurable": {"ls_agent_type": "subagent", "request_id": "r-1"}}
    token = var_child_runnable_config.set(ambient)
    before = native_count()
    try:
        merged = ensure_config(explicit)
    finally:
        var_child_runnable_config.reset(token)

    assert merged["configurable"] == {
        "thread_id": "parent",
        "checkpoint_ns": "parent:task",
        "ls_agent_type": "subagent",
        "request_id": "r-1",
    }
    assert ambient["configurable"]["ls_agent_type"] == "parent"
    assert explicit["configurable"] == {
        "ls_agent_type": "subagent",
        "request_id": "r-1",
    }
    assert native_count() == before + 2


def test_ensure_config_merges_callback_lists_through_native():
    a = object()
    b = object()
    first = {"callbacks": [a]}
    second = {"callbacks": [b]}
    before = native_count()

    merged = ensure_config(first, second)

    assert merged["callbacks"] == [a, b]
    assert merged["callbacks"] is not first["callbacks"]
    assert first["callbacks"] == [a]
    assert second["callbacks"] == [b]
    assert _NATIVE_CALLS[before:].count("config_copy_callbacks") == 1
    assert _NATIVE_CALLS[before:].count("config_merge_callback_lists") == 1


def test_ensure_config_merges_callback_list_into_manager_through_native():
    callback_a = BaseCallbackHandler()
    callback_b = BaseCallbackHandler()
    manager = CallbackManager.configure(inheritable_callbacks=[callback_b])
    first = {"callbacks": [callback_a]}
    second = {"callbacks": manager}
    before = native_count()

    merged = ensure_config(first, second)

    assert isinstance(merged["callbacks"], CallbackManager)
    assert callback_a in merged["callbacks"].handlers
    assert callback_b in merged["callbacks"].handlers
    assert manager.handlers == [callback_b]
    assert first["callbacks"] == [callback_a]
    assert _NATIVE_CALLS[before:].count("config_copy_callbacks") == 1
    assert _NATIVE_CALLS[before:].count("config_merge_callback_list_into_manager") == 1


def test_ensure_config_merges_manager_with_callback_list_through_native():
    callback_a = BaseCallbackHandler()
    callback_b = BaseCallbackHandler()
    manager = CallbackManager.configure(inheritable_callbacks=[callback_a])
    first = {"callbacks": manager}
    second = {"callbacks": [callback_b]}
    before = native_count()

    merged = ensure_config(first, second)

    assert isinstance(merged["callbacks"], CallbackManager)
    assert callback_a in merged["callbacks"].handlers
    assert callback_b in merged["callbacks"].handlers
    assert manager.handlers == [callback_a]
    assert second["callbacks"] == [callback_b]
    assert _NATIVE_CALLS[before:].count("config_copy_callbacks") == 1
    assert _NATIVE_CALLS[before:].count("config_merge_callback_manager_with_list") == 1


def test_ensure_config_merges_callback_managers_through_native():
    callback_a = BaseCallbackHandler()
    callback_b = BaseCallbackHandler()
    manager_a = CallbackManager.configure(inheritable_callbacks=[callback_a])
    manager_b = CallbackManager.configure(inheritable_callbacks=[callback_b])
    first = {"callbacks": manager_a}
    second = {"callbacks": manager_b}
    before = native_count()

    merged = ensure_config(first, second)

    assert isinstance(merged["callbacks"], CallbackManager)
    assert callback_a in merged["callbacks"].handlers
    assert callback_b in merged["callbacks"].handlers
    assert manager_a.handlers == [callback_a]
    assert manager_b.handlers == [callback_b]
    assert _NATIVE_CALLS[before:].count("config_copy_callbacks") == 1
    assert _NATIVE_CALLS[before:].count("config_merge_callback_managers") == 1


def test_ensure_config_metadata_later_values_win_without_mutating_inputs_through_native():
    first = {"metadata": {"shared": "from-a", "only_a": {"source": "a"}}}
    second = {"metadata": {"shared": "from-b", "only_b": {"source": "b"}}}
    before = native_count()

    merged = ensure_config(first, second)

    assert merged["metadata"] == {
        "shared": "from-b",
        "only_a": {"source": "a"},
        "only_b": {"source": "b"},
    }
    assert merged["metadata"]["only_a"] is not first["metadata"]["only_a"]
    assert merged["metadata"]["only_b"] is not second["metadata"]["only_b"]
    assert first["metadata"]["shared"] == "from-a"
    assert second["metadata"]["shared"] == "from-b"
    assert _NATIVE_CALLS[before:].count("config_merge_metadata") == 2


def test_merge_configs_skips_injected_default_recursion_limit_through_native():
    before = native_count()

    merged = merge_configs({"recursion_limit": 50}, ensure_config())

    assert merged["recursion_limit"] == 50
    assert isinstance(DEFAULT_RECURSION_LIMIT, int)
    assert _NATIVE_CALLS[before:].count("config_is_default_recursion_limit") == 2


def test_merge_configs_merges_tags_and_configurable_through_native():
    first = {"tags": ["alpha"], "configurable": {"shared": "a", "only_a": 1}}
    second = {"tags": ["beta"], "configurable": {"shared": "b", "only_b": 2}}
    before = native_count()

    merged = merge_configs(first, second)

    assert merged["tags"] == ["alpha", "beta"]
    assert merged["configurable"] == {"shared": "b", "only_a": 1, "only_b": 2}
    assert first == {"tags": ["alpha"], "configurable": {"shared": "a", "only_a": 1}}
    assert second == {"tags": ["beta"], "configurable": {"shared": "b", "only_b": 2}}
    assert _NATIVE_CALLS[before:].count("config_merge_tags") == 1
    assert _NATIVE_CALLS[before:].count("config_merge_configurable") == 1


def test_merge_configs_copies_initial_callback_list_through_native():
    callback = object()
    callbacks = [callback]
    before = native_count()

    merged = merge_configs({"callbacks": callbacks})

    assert merged["callbacks"] == [callback]
    assert merged["callbacks"] is not callbacks
    assert callbacks == [callback]
    assert native_count() == before + 1


def test_merge_configs_copies_initial_callback_manager_through_native():
    callback = BaseCallbackHandler()
    manager = CallbackManager.configure(inheritable_callbacks=[callback])
    before = native_count()

    merged = merge_configs({"callbacks": manager})

    assert isinstance(merged["callbacks"], CallbackManager)
    assert merged["callbacks"] is not manager
    assert callback in merged["callbacks"].handlers
    assert manager.handlers == [callback]
    assert native_count() == before + 1


def test_transcript_change_scan_runs_through_native():
    channel = TranscriptChannel(list)
    original = HumanMessage(content="same", id="message-1")
    equal_copy = HumanMessage(content="same", id="message-1")
    channel._log = [original]
    before = native_count()

    assert channel._first_change([equal_copy]) == (None, [(0, original, equal_copy)])
    assert native_count() == before + 3

    changed = HumanMessage(content="changed", id="message-1")
    assert channel._first_change([changed]) == (0, [])
    assert native_count() == before + 6

    appended = HumanMessage(content="appended", id="message-2")
    assert channel._first_change([original, appended]) == (1, [])
    assert native_count() == before + 7

    assert channel._first_change([original]) == (None, [])
    assert native_count() == before + 8


def test_transcript_in_place_scan_runs_through_native():
    channel = TranscriptChannel(list)
    first = HumanMessage(content="first", id="message-1")
    second = HumanMessage(content="second", id="message-2")
    channel._log = [first, second]
    channel._copies = {
        id(first): (first, HumanMessage(content="first", id="message-1")),
        id(second): (second, HumanMessage(content="second", id="message-2")),
    }
    before = native_count()

    assert channel._first_changed_in_place({}) is None
    assert native_count() == before + 1

    second.content = "changed second"
    assert channel._first_changed_in_place({id(second): second}) == 1
    assert native_count() == before + 4

    first.content = "changed first"
    assert channel._first_changed_in_place({id(second): second, id(first): first}) == 0
    assert native_count() == before + 9

    untracked = HumanMessage(content="untracked", id="message-3")
    assert channel._first_changed_in_place({id(untracked): untracked}) is None
    assert native_count() == before + 10


def test_transcript_written_values_run_through_native():
    first = HumanMessage(content="first", id="message-1")
    second = HumanMessage(content="second", id="message-2")
    third = HumanMessage(content="third", id="message-3")
    fourth = HumanMessage(content="fourth", id="message-4")
    fifth = HumanMessage(content="fifth", id="message-5")
    sixth = HumanMessage(content="sixth", id="message-6")
    seventh = HumanMessage(content="seventh", id="message-7")
    nested = [HumanMessage(content="nested", id="message-8")]
    values = [
        first,
        [second, third],
        Overwrite([fourth, fifth]),
        {OVERWRITE: sixth},
        {"value": seventh, "type": OVERWRITE},
        [nested],
    ]
    before = native_count()

    written = _written(values)
    expected = [first, second, third, fourth, fifth, sixth, seventh, nested]
    assert list(written) == [id(message) for message in expected]
    assert all(written[id(message)] is message for message in expected)
    # One transcript_written call and one native overwrite check per input.
    assert native_count() == before + 7


def test_transcript_recorded_copy_lookup_runs_through_native():
    channel = TranscriptChannel(list)
    original = HumanMessage(content="written", id="message-1")
    snapshot = HumanMessage(content="snapshot", id="message-1")
    untracked = HumanMessage(content="untracked", id="message-2")
    channel._copies = {id(original): (original, snapshot)}
    before = native_count()

    assert channel._recorded(original) is snapshot
    assert channel._recorded(untracked) is untracked
    assert native_count() == before + 2


def test_transcript_record_updates_copy_index_through_native():
    channel = TranscriptChannel(list)
    original = HumanMessage(content="original", id="message-1")
    original_copy = HumanMessage(content="original", id="message-1")
    appended = AIMessage(content="appended", id="message-2")
    channel._log = [original]
    channel._copies = {id(original): (original, original_copy)}

    before = native_count()
    new = [original, appended]
    channel._record(new, 1, [], {id(appended): appended})

    assert native_count() == before + 1
    assert channel._log == new
    assert channel._log is not new
    assert channel._copies[id(original)] == (original, original_copy)
    appended_record = channel._copies[id(appended)]
    assert appended_record[0] is appended
    assert appended_record[1] == appended
    assert appended_record[1] is not appended

    equal_replacement = HumanMessage(content="original", id="message-1")
    before = native_count()
    channel._record(
        [equal_replacement, appended],
        2,
        [(0, original, equal_replacement)],
        {},
    )

    assert native_count() == before + 2
    assert channel._log[0] is equal_replacement
    assert id(original) not in channel._copies
    replacement_record = channel._copies[id(equal_replacement)]
    assert replacement_record[0] is equal_replacement
    assert replacement_record[1] is original_copy
    assert channel._copies[id(appended)] is appended_record


def test_transcript_message_comparison_runs_through_native():
    channel = TranscriptChannel(list)
    original = HumanMessage(content="saved", id="message-1")
    snapshot = HumanMessage(content="saved", id="message-1")
    channel._copies = {id(original): (original, snapshot)}

    before = native_count()
    assert (
        channel._differs(original, HumanMessage(content="saved", id="message-1"))
        is False
    )
    assert native_count() == before + 2

    assert (
        channel._differs(original, HumanMessage(content="changed", id="message-1"))
        is True
    )
    assert (
        channel._differs(original, HumanMessage(content="saved", id="message-2"))
        is True
    )
    assert native_count() == before + 6

    class CannotCompare:
        id = "message-3"

        def __ne__(self, other):
            raise ValueError("ambiguous comparison")

    incomparable = CannotCompare()
    channel._copies = {id(incomparable): (incomparable, incomparable)}
    assert channel._differs(incomparable, CannotCompare()) is True
    assert native_count() == before + 8

    class InterruptedCompare:
        id = "message-4"

        def __ne__(self, other):
            raise KeyboardInterrupt

    interrupted = InterruptedCompare()
    channel._copies = {id(interrupted): (interrupted, interrupted)}
    with pytest.raises(KeyboardInterrupt):
        channel._differs(interrupted, InterruptedCompare())
    assert native_count() == before + 10


def test_transcript_after_put_runs_through_native():
    channel = TranscriptChannel(list)
    channel.key = "messages"
    channel._transcript_id = "transcript-1"
    channel._log = [HumanMessage(content="first", id="message-1")]
    channel._has_later_entries = True

    first = _TranscriptRef("transcript-1", 1)
    before = native_count()
    channel.after_put(first)

    assert native_count() == before + 1
    assert channel._saved_id == "transcript-1"
    assert channel._base == 1
    assert channel._has_later_entries is False

    channel._log.append(AIMessage(content="second", id="message-2"))
    channel._has_later_entries = True
    second = _TranscriptRef("transcript-1", 2)
    before = native_count()
    channel.after_put(second)

    assert native_count() == before + 1
    assert channel._saved_id == "transcript-1"
    assert channel._base == 2
    assert channel._has_later_entries is True

    invalid = second._replace(head=3)
    before = native_count()
    with pytest.raises(ValueError) as caught:
        channel.after_put(invalid)

    assert native_count() == before + 1
    assert str(caught.value) == (
        f"Channel '{channel.key}' points at {channel._transcript_id!r} through "
        f"{len(channel._log)}, not at {invalid}"
    )
    assert channel._saved_id == "transcript-1"
    assert channel._base == 2
    assert channel._has_later_entries is True


def test_transcript_fork_decision_runs_through_native():
    channel = TranscriptChannel(list)
    original = HumanMessage(content="original", id="message-1")
    channel._value = [original]
    channel._log = [original]
    channel._copies = {
        id(original): (original, HumanMessage(content="original", id="message-1"))
    }
    channel._transcript_id = "transcript-1"
    channel._saved_id = "transcript-1"
    channel._base = 1
    channel._has_later_entries = True

    before = native_count()
    channel.update([[HumanMessage(content="edited once", id="message-1")]])
    first_calls = _NATIVE_CALLS[before:]

    assert "transcript_fork_plan" in first_calls
    fork_id = channel._transcript_id
    assert fork_id != "transcript-1"
    assert channel._base == 0

    before = native_count()
    channel.update([[HumanMessage(content="edited twice", id="message-1")]])

    assert "transcript_fork_plan" in _NATIVE_CALLS[before:]
    assert channel._transcript_id == fork_id
    assert channel._base == 0


def test_state_schema_order_uses_unbounded_native_field_table():
    from langgraph.graph.state import StateGraph
    from typing_extensions import TypedDict

    fields = {f"field_{index}": int for index in range(1200)}
    schema = TypedDict("WideState", fields)

    before = native_count()
    graph = StateGraph(schema)

    assert _NATIVE_CALLS[before:] == [
        "state_schema_is_valid",
        *("state_select_managed_value" for _ in fields),
        "state_field_table",
    ]
    assert list(graph.channels) == list(fields)

    ordered, changed = sys.modules["_langgraph_native"].state_field_table(
        tuple(fields), (64,)
    )
    assert len(ordered) == 1200
    assert [ordered[index] for index in (0, 63, 64, 1199)] == [
        "field_0",
        "field_63",
        "field_64",
        "field_1199",
    ]
    assert changed == ("field_64",)


def test_state_required_annotations_unwrap_through_native():
    from typing import Annotated, NotRequired, Required

    from langgraph.graph.state import StateGraph
    from typing_extensions import TypedDict

    class State(TypedDict, total=False):
        merged: Required[Annotated[dict[str, int], operator.or_]]
        optional: NotRequired[dict[str, int]]

    before = native_count()
    graph = StateGraph(State)

    assert _NATIVE_CALLS[before:] == [
        "state_schema_is_valid",
        "state_unwrap_required_annotation",
        "state_select_managed_value",
        "state_select_binop_reducer",
        "state_unwrap_required_annotation",
        "state_select_managed_value",
        "state_field_table",
    ]
    assert isinstance(graph.channels["merged"], BinaryOperatorAggregate)
    assert isinstance(graph.channels["optional"], LastValue)


def test_state_annotated_reducer_selection_runs_through_native():
    from typing import Annotated

    from langgraph.graph.state import StateGraph, _get_channel
    from typing_extensions import TypedDict

    class State(TypedDict):
        value: Annotated[int, operator.add]

    StateGraph(State)
    before = native_count()

    channel = _get_channel("value", State.__annotations__["value"])

    assert isinstance(channel, BinaryOperatorAggregate)
    assert channel.operator is operator.add
    assert channel.key == "value"
    assert _NATIVE_CALLS[before:] == [
        "state_select_managed_value",
        "state_select_binop_reducer",
    ]

    def invalid_reducer(value):
        return value

    with pytest.raises(ValueError, match="Invalid reducer signature"):
        _get_channel("invalid", Annotated[int, invalid_reducer])
    assert _NATIVE_CALLS[before:] == [
        "state_select_managed_value",
        "state_select_binop_reducer",
        "state_select_managed_value",
        "state_select_binop_reducer",
    ]


def test_state_dataclass_defaults_run_through_native():
    from dataclasses import dataclass, field

    from langgraph._internal._fields import get_field_default
    from langgraph.graph.state import StateGraph

    @dataclass
    class State:
        count: int = 42
        items: list[int] = field(default_factory=list)

    StateGraph(State)
    before = native_count()

    assert get_field_default("count", State.__annotations__["count"], State) == 42
    first = get_field_default("items", State.__annotations__["items"], State)
    second = get_field_default("items", State.__annotations__["items"], State)

    assert first == []
    assert second == []
    assert first is not second
    assert _NATIVE_CALLS[before:] == [
        "state_dataclass_field_default",
        "state_dataclass_field_default",
        "state_dataclass_field_default",
    ]


def test_state_pydantic_json_schema_runs_through_native():
    from langgraph.graph.state import StateGraph, _get_json_schema
    from pydantic import BaseModel, Field

    class State(BaseModel):
        internal_name: int = Field(alias="externalName")

    StateGraph(State)
    before = native_count()

    schema = _get_json_schema(State, {}, {}, "State")

    assert schema["required"] == ["externalName"]
    assert set(schema["properties"]) == {"externalName"}
    assert _NATIVE_CALLS[before:] == ["state_pydantic_json_schema"]


def test_state_schema_validation_runs_through_native():
    import warnings
    from typing import Annotated

    from langgraph.graph.state import _warn_invalid_state_schema

    before = native_count()
    with pytest.warns(UserWarning, match="Invalid state_schema") as caught:
        _warn_invalid_state_schema({"field": "value"})
    assert len(caught) == 1
    assert _NATIVE_CALLS[before:] == ["state_schema_is_valid"]

    before = native_count()
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        _warn_invalid_state_schema(Annotated[int, operator.add])
    assert _NATIVE_CALLS[before:] == ["state_schema_is_valid"]


def test_invalid_state_graph_warns_before_schema_mapping():
    from langgraph.graph.state import StateGraph

    before = native_count()
    with pytest.warns(UserWarning, match="Invalid state_schema") as caught:
        graph = StateGraph(("not", "a", "schema"))

    assert len(caught) == 1
    assert graph.state_schema == ("not", "a", "schema")
    assert _NATIVE_CALLS[before:] == [
        "state_schema_is_valid",
        "state_select_managed_value",
        "state_field_table",
    ]


def test_state_schema_roles_keep_private_fields_out_of_public_output():
    from langgraph.graph import END, START, StateGraph
    from langgraph.runtime import Runtime
    from typing_extensions import TypedDict

    class State(TypedDict):
        value: int
        private: str

    class GraphInput(TypedDict):
        value: int

    class NodeInput(TypedDict):
        value: int
        private: str

    class GraphOutput(TypedDict):
        value: int

    class Context(TypedDict):
        label: str

    def add_private(state: GraphInput) -> dict[str, object]:
        return {"value": state["value"], "private": "node-only"}

    def read_private(state: NodeInput, runtime: Runtime[Context]) -> dict[str, object]:
        assert state["private"] == "node-only"
        assert runtime.context["label"] == "runtime-only"
        return {"value": state["value"] + 1}

    builder = StateGraph(
        State,
        context_schema=Context,
        input_schema=GraphInput,
        output_schema=GraphOutput,
    )
    builder.add_node("add_private", add_private, input_schema=GraphInput)
    builder.add_node("read_private", read_private, input_schema=NodeInput)
    builder.add_edge(START, "add_private")
    builder.add_edge("add_private", "read_private")
    builder.add_edge("read_private", END)

    before = native_count()
    graph = builder.compile()

    assert _NATIVE_CALLS[before:].count("state_visible_channel_names") == 2
    assert graph.invoke({"value": 4}, context={"label": "runtime-only"}) == {"value": 5}


def test_state_visible_channel_names_filter_managed_and_keep_root_contract():
    native = sys.modules["_langgraph_native"]
    before = native_count()

    assert native.state_visible_channel_names(
        ("public", "managed", "private"), ("managed",), ROOT
    ) == ["public", "private"]
    assert native.state_visible_channel_names((ROOT,), (), ROOT) == ROOT
    assert _NATIVE_CALLS[before:] == [
        "state_visible_channel_names",
        "state_visible_channel_names",
    ]


def test_runnable_callable_signature_selection_uses_native():
    from langchain_core.runnables import RunnableConfig
    from langgraph._internal._runnable import RunnableCallable
    from langgraph.runtime import Runtime
    from langgraph.store.base import BaseStore
    from langgraph.types import StreamWriter

    LastValue(int, "runnable-signature")

    class CallableNode:
        def __call__(
            self,
            state,
            *,
            config: RunnableConfig,
            writer: StreamWriter,
            store: BaseStore,
            previous: object,
            runtime: Runtime,
        ):
            return state, config, writer, store, previous, runtime

    before = native_count()
    runnable = RunnableCallable(CallableNode(), trace=False)

    assert set(runnable.func_accepts) == {
        "config",
        "writer",
        "store",
        "previous",
        "runtime",
    }
    assert runnable.func_accepts["config"][0] == "N/A"
    assert runnable.func_accepts["writer"][0] == "stream_writer"
    assert runnable.func_accepts["store"][0] == "store"
    assert runnable.func_accepts["previous"][0] == "previous"
    assert runnable.func_accepts["runtime"][0] == "N/A"
    assert _NATIVE_CALLS[before:] == ["runnable_select_injected_arguments"]

    stream_writer = lambda _: None
    runtime = Runtime(
        store=None,
        context=None,
        stream_writer=stream_writer,
        previous="previous",
    )
    result = runnable.invoke(
        "state",
        config={"configurable": {"__pregel_runtime": runtime}, "tags": ["selected"]},
    )
    assert result[0] == "state"
    assert result[1]["tags"] == ["selected"]
    assert result[2] is stream_writer
    assert result[3] is None
    assert result[4] == "previous"
    assert result[5] is runtime

    def wrong_config(state, config: str):
        return state

    before = native_count()
    with pytest.warns(UserWarning, match="config.*RunnableConfig"):
        invalid = RunnableCallable(wrong_config)
    assert "config" not in invalid.func_accepts
    assert _NATIVE_CALLS[before:] == ["runnable_select_injected_arguments"]


def test_runnable_callable_signature_filters_non_keyword_parameters():
    from langchain_core.runnables import RunnableConfig
    from langgraph._internal._runnable import RunnableCallable

    LastValue(int, "runnable-signature-filter")

    def positional_only(config: RunnableConfig, /):
        return config

    def variadic_keywords(state, **kwargs):
        return state

    before = native_count()
    positional = RunnableCallable(positional_only, trace=False)
    variadic = RunnableCallable(variadic_keywords, trace=False)

    assert "config" not in positional.func_accepts
    assert variadic.func_accepts == {}
    assert _NATIVE_CALLS[before:] == [
        "runnable_select_injected_arguments",
        "runnable_select_injected_arguments",
    ]


def test_runnable_callable_signature_handles_coroutines_and_generators():
    from langgraph._internal._runnable import RunnableCallable
    from langgraph.runtime import Runtime
    from langgraph.types import StreamWriter

    LastValue(int, "runnable-signature-callables")

    async def coroutine_node(state, *, runtime: Runtime):
        return state

    def generator_node(state, *, writer: StreamWriter):
        yield state

    before = native_count()
    coroutine = RunnableCallable(None, afunc=coroutine_node, trace=False)
    generator = RunnableCallable(generator_node, trace=False)

    assert set(coroutine.func_accepts) == {"runtime"}
    assert set(generator.func_accepts) == {"writer"}
    assert _NATIVE_CALLS[before:] == [
        "runnable_select_injected_arguments",
        "runnable_select_injected_arguments",
    ]


def test_state_graph_unknown_edge_source_validation_runs_through_native():
    from langgraph.graph import END, START, StateGraph
    from typing_extensions import TypedDict

    class State(TypedDict):
        value: int

    builder = StateGraph(State)
    builder.add_node("start", lambda state: state)
    builder.add_edge(START, "start")
    builder.add_edge("unknown", "start")
    builder.add_edge("start", END)

    before = len(_NATIVE_CALLS)
    with pytest.raises(
        ValueError, match="Found edge starting at unknown node 'unknown'"
    ):
        builder.compile()

    assert _NATIVE_CALLS[before:] == ["state_validate_sources"]


def test_state_graph_missing_entrypoint_validation_runs_through_native():
    from langgraph.graph import StateGraph
    from typing_extensions import TypedDict

    class State(TypedDict):
        value: int

    builder = StateGraph(State)
    builder.add_node("node", lambda state: state)

    before = len(_NATIVE_CALLS)
    with pytest.raises(
        ValueError,
        match=(
            "Graph must have an entrypoint: add at least one edge from START to "
            "another node"
        ),
    ):
        builder.compile()

    assert _NATIVE_CALLS[before:] == [
        "state_validate_sources",
        "state_validate_entrypoint",
    ]


def test_state_graph_unknown_branch_target_validation_runs_through_native():
    from langgraph.graph import START, StateGraph
    from typing_extensions import TypedDict

    class State(TypedDict):
        value: int

    def route(state: State) -> str:
        return "missing"

    builder = StateGraph(State)
    builder.add_node("start", lambda state: state)
    builder.add_edge(START, "start")
    builder.add_conditional_edges("start", route, {"missing": "ghost"})

    before = len(_NATIVE_CALLS)
    with pytest.raises(
        ValueError,
        match="At 'start' node, 'route' branch found unknown target 'ghost'",
    ):
        builder.compile()

    assert _NATIVE_CALLS[before:] == [
        "state_validate_sources",
        "state_validate_entrypoint",
        "state_validate_branch_targets",
    ]


def test_state_graph_unknown_edge_target_validation_runs_through_native():
    from langgraph.graph import START, StateGraph
    from typing_extensions import TypedDict

    class State(TypedDict):
        value: int

    builder = StateGraph(State)
    builder.add_node("start", lambda state: state)
    builder.add_edge(START, "start")
    builder.add_edge("start", "ghost")

    before = len(_NATIVE_CALLS)
    with pytest.raises(ValueError, match="Found edge ending at unknown node `ghost`"):
        builder.compile()

    assert _NATIVE_CALLS[before:] == [
        "state_validate_sources",
        "state_validate_entrypoint",
        "state_validate_edge_targets",
    ]


def test_state_graph_unknown_declared_command_target_validation_runs_through_native():
    from typing import Literal

    from langgraph.graph import START, StateGraph
    from langgraph.types import Command
    from typing_extensions import TypedDict

    class State(TypedDict):
        value: int

    def node(state: State) -> Command[Literal["ghost"]]:
        return Command(goto="ghost")

    builder = StateGraph(State)
    builder.add_node("start", node)
    builder.add_edge(START, "start")

    before = len(_NATIVE_CALLS)
    with pytest.raises(ValueError, match="Found edge ending at unknown node `ghost`"):
        builder.compile()

    assert _NATIVE_CALLS[before:] == [
        "state_validate_sources",
        "state_validate_entrypoint",
        "state_validate_edge_targets",
    ]


def test_state_graph_reserved_node_names_run_through_native():
    from langgraph._internal._constants import NS_END, NS_SEP
    from langgraph.graph import END, START, StateGraph
    from typing_extensions import TypedDict

    class State(TypedDict):
        value: int

    invalid_names = (
        (START, f"Node `{START}` is reserved."),
        (END, f"Node `{END}` is reserved."),
        (
            f"bad{NS_SEP}name",
            f"'{NS_SEP}' is a reserved character and is not allowed in the node names.",
        ),
        (
            f"bad{NS_END}name",
            f"'{NS_END}' is a reserved character and is not allowed in the node names.",
        ),
    )

    for name, expected in invalid_names:
        builder = StateGraph(State)
        before = len(_NATIVE_CALLS)
        with pytest.raises(ValueError) as caught:
            builder.add_node(name, lambda state: state)
        assert str(caught.value) == expected
        assert _NATIVE_CALLS[before:] == ["state_validate_node_name"]


def test_state_graph_post_compile_mutations_keep_warning_messages(caplog):
    from langgraph.graph import START, StateGraph
    from typing_extensions import TypedDict

    class State(TypedDict):
        value: int

    builder = StateGraph(State)
    builder.add_node("start", lambda state: state)
    builder.add_edge(START, "start")
    builder.compile()

    def route(state: State) -> str:
        return "late"

    with caplog.at_level(30, logger="langgraph.graph.state"):
        builder.add_node("late", lambda state: state)
        builder.add_edge("start", "late")
        builder.add_conditional_edges("start", route, {"late": "late"})

    assert [record.getMessage() for record in caplog.records] == [
        "Adding a node to a graph that has already been compiled. This will not be reflected in the compiled graph.",
        "Adding an edge to a graph that has already been compiled. This will not be reflected in the compiled graph.",
        "Adding an edge to a graph that has already been compiled. This will not be reflected in the compiled graph.",
    ]
