/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_helpers.py:23: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id=ASSISTANT_ID) as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_helpers.py:44: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id=ASSISTANT_ID) as thread:

====================================================
  async helpers (agent.get_tree, extensions cache)
====================================================
  get_tree() returned: nodes=[{'id': '__start__', 'type': 'runnable', 'data': {'name': '__start__'}}, {'id': 'stream_message', 'type': 'runnable', 'data': {'name': 'stream_message'}}, {'id': 'call_tool', 'type': 'runnable', 'data': {'name': 'call_tool'}}, {'id': 'ask_human', 'type': 'runnable', 'data': {'name': 'ask_human'}}, {'id': 'run_subgraph', 'type': 'runnable', 'data': {'name': 'run_subgraph'}}] ...
  get_tree(xray=True) returned keys: ['nodes', 'edges']
  extensions cache: OK (same projection instance reused)

===================================================
  sync helpers (agent.get_tree, extensions cache)
===================================================
  get_tree() returned: nodes=[{'id': '__start__', 'type': 'runnable', 'data': {'name': '__start__'}}, {'id': 'stream_message', 'type': 'runnable', 'data': {'name': 'stream_message'}}, {'id': 'call_tool', 'type': 'runnable', 'data': {'name': 'call_tool'}}, {'id': 'ask_human', 'type': 'runnable', 'data': {'name': 'ask_human'}}, {'id': 'run_subgraph', 'type': 'runnable', 'data': {'name': 'run_subgraph'}}] ...
  get_tree(xray=True) returned keys: ['nodes', 'edges']
  extensions cache: OK (same projection instance reused)
