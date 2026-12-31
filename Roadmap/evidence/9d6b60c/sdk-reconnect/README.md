# SDK reconnect programs on pair 5a76179

The supplemental S013/S014 script was attempted on CPython 3.11 against both the exact candidate and pinned reference. The runs used the paired SDK wheel, a side-matched core wheel, PostgreSQL 16, Redis 7 and local `langgraph-api==0.20.1`.

| Side | Interpreter | Run evidence |
| --- | --- | --- |
| candidate | 3.11 | [API log](5a76179-20261229T163635-candidate-cp311/api.err.log), [script log](5a76179-20261229T163635-candidate-cp311/test-reconnect.log) |
| reference | 3.11 | [API log](5a76179-20261229T164210-reference-cp311/api.err.log), [script log](5a76179-20261229T164210-reference-cp311/test-reconnect.log) |

Both API logs report `interrupt_lookup_failed` with HTTP 404 for the thread when the helper sends its interrupt response. Neither script reached its final assertions before being stopped. The same failure occurred on the reference, so these attempts do not count as passing runs.

The direct local API process was not the integration Compose image. Its API version did not support this response timing in either side. The upstream Compose fixture uses a licensed API image; this session did not have that fixture available. Keep S013/S014 open until they finish on the supported integration API fixture for both sides and all required interpreters.
