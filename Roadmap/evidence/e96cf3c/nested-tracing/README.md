# Offline nested-tracing contract

The unchanged `tests/test_tracing_interops.py::test_nested_tracing` body passes on the e96cf3c candidate and pinned reference under CPython 3.12. Both runs use the local in-process LangSmith request simulator, reconcile multipart requests to the JSON view expected by the original assertions, and record zero external network attempts.

The test file hash is identical on both sides. See the [candidate receipt](candidate/result.json), [reference receipt](reference/result.json), and [paired comparison](compare.json). This is local tracing contract coverage, not hosted LangSmith service deployment evidence.
