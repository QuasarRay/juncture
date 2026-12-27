/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_tools.py:38: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  async with threads.stream(assistant_id=TOOLS_ASSISTANT_ID) as thread:
/home/astral/AI/.worktrees/juncture-langgraph-transcript/libs/sdk-py/integration/scripts/test_tools.py:67: DeprecationWarning: `client.threads.stream()` is deprecated and will be removed in langgraph-sdk 0.5.0. Use `client.runs.stream()` to start a run and stream it, `client.runs.join_stream()` to rejoin a run's stream, or `client.threads.join_stream()` to follow every run on a thread. See https://docs.langchain.com/oss/python/migrate/event-streaming
  with threads.stream(assistant_id=TOOLS_ASSISTANT_ID) as thread:

================================
  async tools_agent tool_calls
================================
  total handles: 1
  tool search(tc-1): args_stream='' output={'content': "result for 'v3'", 'additional_kwargs': {}, 'response_metadata': {}, 'type': 'tool', 'name': 'search', 'id': 'lc_88466910-c32f-4e67-8575-01e05fb0d328', 'tool_call_id': 'tc-1', 'artifact': None, 'status': 'success'}

===============================
  sync tools_agent tool_calls
===============================
  total handles: 1
  tool search(tc-1): args_stream='' output={'content': "result for 'v3'", 'additional_kwargs': {}, 'response_metadata': {}, 'type': 'tool', 'name': 'search', 'id': 'lc_81687914-b14d-419c-9694-f2e60e1b9f63', 'tool_call_id': 'tc-1', 'artifact': None, 'status': 'success'}
