/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_values.py:34: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id=ASSISTANT_ID) as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_values.py:61: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id=ASSISTANT_ID) as thread:

================
  async values
================
  values snapshot: items=[] value=None
  values snapshot: items=[] value='init'
  values snapshot: items=['streamed'] value='x'
  values snapshot: items=['streamed', 'tool'] value='x'
  final output items=['streamed', 'tool', 'asked', 'sub']

===============
  sync values
===============
  values snapshot: items=None value=None
  values snapshot: items=[] value='init'
  values snapshot: items=['streamed'] value='x'
  values snapshot: items=['streamed', 'tool'] value='x'
  final output items=['streamed', 'tool', 'asked', 'sub']
