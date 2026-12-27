# SDK example programs

Ran the unchanged SDK scripts against the local `langgraph-api==0.20.1` in-memory `langgraph dev` server with the four integration graphs registered. Each script calls its async and sync half. **Eleven scripts passed both halves: 22 of 24 assignments.** Logs are stored beside this file. The production-shaped Postgres+Redis integration stack was not available because its licensed API image needs a credential not present in this environment; the two reconnect assignments therefore remain open on the required production shape too.

| Script | Assignments | Result |
| --- | --- | --- |
| `test_cancel.py` | S001–S002 | Passed |
| `test_concurrent.py` | S003–S004 | Passed |
| `test_extensions.py` | S005–S006 | Passed |
| `test_helpers.py` | S007–S008 | Passed |
| `test_lifecycle.py` | S009–S010 | Passed |
| `test_messages.py` | S011–S012 | Passed |
| `test_reconnect.py` | S013–S014 | Open: async half timed out at 60 seconds after closing the shared stream at cursor 3; separate sync-half diagnostic timed out at cursor 0. Both stalled before `thread.output` returned. |
| `test_subgraphs.py` | S015–S016 | Passed |
| `test_tools.py` | S017–S018 | Passed |
| `test_update_state.py` | S019–S020 | Passed |
| `test_values.py` | S021–S022 | Passed |
| `test_websocket.py` | S023–S024 | Passed |

The upstream SDK integration pytest lane separately passes all 55 tests. Its close-mid-iteration cases do not assert this script's terminal-state REST fallback, so they do not close S013–S014.
