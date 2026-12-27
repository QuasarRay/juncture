/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_extensions.py:25: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id=ASSISTANT_ID) as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_extensions.py:45: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id=ASSISTANT_ID) as thread:

==============================
  async extensions[progress]
==============================
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'stream_message', 'phase': 'start'}}
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'stream_message', 'phase': 'end'}}
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'call_tool', 'phase': 'start'}}
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'call_tool', 'phase': 'end'}}
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'ask_human', 'phase': 'start'}}
  total progress events: 5
  step sequence: ['stream_message', 'stream_message', 'call_tool', 'call_tool', 'ask_human']

=============================
  sync extensions[progress]
=============================
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'stream_message', 'phase': 'start'}}
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'stream_message', 'phase': 'end'}}
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'call_tool', 'phase': 'start'}}
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'call_tool', 'phase': 'end'}}
  progress: {'name': 'progress', 'payload': {'name': 'progress', 'step': 'ask_human', 'phase': 'start'}}
  total progress events: 5
  step sequence: ['stream_message', 'stream_message', 'call_tool', 'call_tool', 'ask_human']
