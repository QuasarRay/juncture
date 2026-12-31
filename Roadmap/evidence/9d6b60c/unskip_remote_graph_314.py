"""Remove only explicitly selected upstream skip markers for direct probes."""


TARGETS = {
    "tests/test_remote_graph.py::test_remote_graph_basic_invoke",
    "tests/test_remote_graph.py::test_remote_graph_stream_messages_tuple",
    "tests/test_tracing_interops.py::test_nested_tracing",
}


def pytest_collection_modifyitems(items):
    for item in items:
        nodeid = item.nodeid.split("[", 1)[0]
        if nodeid not in TARGETS:
            continue
        item.own_markers = [
            mark for mark in item.own_markers if mark.name not in {"skip", "skipif"}
        ]
