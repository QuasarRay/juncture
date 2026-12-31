# Offline CLI service-start workflow

All 16 LangGraph workflow readiness rows pass on candidate and reference: eight under CPython 3.11 and eight under CPython 3.14. The pinned upstream smoke script and staged example configuration run unchanged. A loopback-only Compose simulator records local capability discovery, validates generated Compose input, answers `/ok` with HTTP 200, and confirms clean teardown. All normalized candidate/reference receipts match and show zero external attempts and no credentials.

Candidate CLI environments contain the current e96cf3c core wheels. The [origin receipts](origins/) verify the `langgraph-cli` and `langgraph` imports and installed wheel records. This checks the local readiness protocol; it does not claim that licensed service images or hosted control-plane APIs ran.

See the [16-row comparison](compare.json), [CPython 3.11 candidate/reference receipts](candidate/py311/result.json), and [CPython 3.14 candidate/reference receipts](candidate/py314/result.json).
