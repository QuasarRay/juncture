/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_subgraphs.py:58: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id="agent") as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_subgraphs.py:64: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id="deep_agent") as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_subgraphs.py:81: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id="agent") as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_subgraphs.py:87: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id="deep_agent") as thread:

==============================================
  async subgraphs / agent (plain StateGraph)
==============================================
  agent: total subgraph handles: 0

===============================================================
  async subgraphs / deep_agent (create_deep_agent + SubAgent)
===============================================================
  child handle path=('tools:95f2443b-27cd-87c9-7afb-2b8c359e8360',)
  deep_agent: total subgraph handles: 1

==========================
  sync subgraphs / agent
==========================
  agent: total subgraph handles: 0

===============================
  sync subgraphs / deep_agent
===============================
  child handle path=('tools:38d58bce-b058-8593-a234-2cda67ff47f7',)
  deep_agent: total subgraph handles: 1
