/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_lifecycle.py:31: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id=ASSISTANT_ID) as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_lifecycle.py:64: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id=ASSISTANT_ID) as thread:

=============================
  async lifecycle + respond
=============================
  thread.interrupted = True
  thread.interrupts  = [{'interrupt_id': '28aab9a7f51d93fdff9d16642f69d9d0', 'value': None, 'namespace': []}]
  final output items: ['streamed', 'tool', 'asked', 'sub']
  saw_interrupt before respond = False

============================
  sync lifecycle + respond
============================
  thread.interrupted = True
  thread.interrupts  = [{'interrupt_id': '6e57e03a7a5ca644b470b5be3b368870', 'value': None, 'namespace': []}]
  final output items: ['streamed', 'tool', 'asked', 'sub']
  saw_interrupt before respond = False
