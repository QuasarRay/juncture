Using CPython 3.13.18
Removed virtual environment at: .venv
Creating virtual environment at: .venv
Installed 52 packages in 23ms
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_cancel.py:56: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id=ASSISTANT_ID) as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_cancel.py:126: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id=ASSISTANT_ID) as thread:

========================
  async mid-run cancel
========================
  snapshots before cancel: 4
  thread.thread_id=2b0043aa-fee9-47b5-819e-accba813ef75
  iteration_error=None
  persisted status='interrupted'

=======================
  sync mid-run cancel
=======================
  snapshots before cancel: 4
  thread.thread_id=97522179-9cc2-4282-a7ab-44e3dd23a2e3
  iteration_error=None
  persisted status='interrupted'
