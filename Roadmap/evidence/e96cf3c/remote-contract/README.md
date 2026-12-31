# Offline local RemoteGraph contract

The unchanged `tests/test_remote_graph.py::test_langgraph_cloud_integration` body passes on the e96cf3c candidate and pinned LangGraph reference against each side's local in-memory Agent Server. The test file SHA-256 is `548f1d07df38ee217ab5d87ba9f8e53029948426766cae82a438ff5afe942361`; both receipts record zero blocked network attempts.

The probe applies the two documented local-fixture adaptations: it maps the stale upstream `astream_events(version="v2")` call to the supported `RemoteGraph.astream(version="v2")` API and creates the thread before the test's `update_state` assertion. The probe covers invoke, stream, state read/update/history and graph retrieval. The original upstream test remains an expected skip in pytest; this receipt is independent local protocol coverage and does not claim licensed hosted deployment behavior.

See the [candidate receipt](candidate/result.json), [reference receipt](reference/result.json), and [paired comparison](compare.json). The runner is [run-remote-probe.py](../run-remote-probe.py).
