# SDK integration program evidence

Candidate `f460b71977b32d493cbddf42359b6224d20f1764` and native source `33becdcdadde9e084e8f41ec4b818be6bc6330db` were tested against the four graph fixtures in `libs/sdk-py/integration` using the local in-memory `langgraph-api==0.20.1` server. Candidate core, checkpoint and SDK sources were on the server import path and the paired native payload was loaded.

Each script runs its async and sync program halves. The 11 non-reconnect scripts exited successfully, covering S001–S012 and S015–S024 (22 program assignments).

| Script | IDs | Result | Log |
| --- | --- | --- | --- |
| `test_cancel.py` | S001–S002 | Passed | [log](test_cancel.log) |
| `test_concurrent.py` | S003–S004 | Passed | [log](test_concurrent.log) |
| `test_extensions.py` | S005–S006 | Passed | [log](test_extensions.log) |
| `test_helpers.py` | S007–S008 | Passed | [log](test_helpers.log) |
| `test_lifecycle.py` | S009–S010 | Passed | [log](test_lifecycle.log) |
| `test_messages.py` | S011–S012 | Passed | [log](test_messages.log) |
| `test_subgraphs.py` | S015–S016 | Passed | [log](test_subgraphs.log) |
| `test_tools.py` | S017–S018 | Passed | [log](test_tools.log) |
| `test_update_state.py` | S019–S020 | Passed | [log](test_update_state.log) |
| `test_values.py` | S021–S022 | Passed | [log](test_values.log) |
| `test_websocket.py` | S023–S024 | Passed | [log](test_websocket.log) |
| `test_reconnect.py` async | S013 | Exceeded the 60-second guard after closing the shared stream at cursor 16 | [log](test_reconnect_async.log) |
| `test_reconnect.py` sync | S014 | Exceeded the 60-second guard after closing the shared stream at cursor 0 | [log](test_reconnect_sync.log) |

S013 and S014 remain open. The same reconnect assignments timed out on the preceding candidate and pinned-reference processes; the API logs also reported a 404 while the auto-responder posted its interrupt command. The broader SDK integration pytest lane passes, but it does not close these two extra program assignments.
