/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_websocket.py:25: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_websocket.py:61: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(

=============================
  async websocket transport
=============================
  ws values snapshot items=None
  ws values snapshot items=[]
  ws values snapshot items=['streamed']
  ws values snapshot items=['streamed', 'tool']
  final via ws: items=['streamed', 'tool', 'asked', 'sub']

============================
  sync websocket transport
============================
  ws values snapshot items=None
  ws values snapshot items=[]
  ws values snapshot items=['streamed']
  ws values snapshot items=['streamed', 'tool']
  final via ws: items=['streamed', 'tool', 'asked', 'sub']
