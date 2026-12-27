/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_concurrent.py:37: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id=ASSISTANT_ID) as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_concurrent.py:74: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id=ASSISTANT_ID) as thread:

========================================
  async concurrent threads.stream (x2)
========================================
  [B] thread_id=179eab90-7fbc-406b-b88d-17d10c3ac8f1 items=['streamed', 'tool', 'asked', 'sub']
  [A] thread_id=d06ec7c4-6a61-4d78-aa87-46ffe72e049c items=['streamed', 'tool', 'asked', 'sub']

=======================================
  sync concurrent threads.stream (x2)
=======================================
  [A] thread_id=bae5320c-bcd2-43dd-b319-4d243ed0e172 items=['streamed', 'tool', 'asked', 'sub']
  [B] thread_id=15b79294-270c-4b26-8fba-872224e7e92a items=['streamed', 'tool', 'asked', 'sub']
