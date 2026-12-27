/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_messages.py:37: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id=ASSISTANT_ID) as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_messages.py:60: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id=ASSISTANT_ID) as thread:

==================
  async messages
==================
  total streams: 1
  message lc_run--01a2b88d-a9f7-72f6-bc28-0c276d60c0b2: 'Hello, world!'

=================
  sync messages
=================
  total streams: 1
  message lc_run--01a2b88d-aa84-77b4-8ac4-2c6936d0356a: 'Hello, world!'
