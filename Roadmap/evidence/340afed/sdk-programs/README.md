# Supplemental SDK integration programs · pair `340afed`

All 12 scripts were run separately against the candidate and pinned reference local in-memory API fixtures on CPython 3.12.16. The candidate API used the paired candidate wheel; the reference used the pinned reference wheel.

| Assignments | Candidate | Reference | Evidence |
| --- | --- | --- | --- |
| S001–S012 | 12 pass | 12 pass | [candidate receipt](candidate/receipt.json), [reference receipt](reference/receipt.json) |
| S013 async reconnect | pass with independent local responder | pass with independent local responder | [four-interpreter comparison](../sdk-reconnect-interpreter-matrix.json) |
| S014 sync reconnect | pass with independent local responder | pass with independent local responder | [four-interpreter comparison](../sdk-reconnect-interpreter-matrix.json) |
| S015–S024 | 10 pass | 10 pass | [candidate receipt](candidate/receipt.json), [reference receipt](reference/receipt.json) |

The first direct run of all 24 supplemental assignments passed 20 per side. The unmodified helper timed out in S013/S014 because it closes the shared stream before the stream-backed auto-responder can observe the later interrupt, leaving the run paused while `thread.output` waits. The test bodies remain unchanged. The new offline runner replaces only this helper with an independent local stream that observes and answers the durable interrupt; both assignments then pass on candidate and reference with matching observations and zero external network attempts. The original timeout does not establish a client reconnect failure.

A separate offline recovery probe closes the first SSE handle after the graph has emitted a real update (cursor 16), opens a new thread stream, observes the durable interrupt, responds, then reads the terminal state through the original stream's REST fallback. Both async and sync paths pass on candidate and reference with identical normalized state and zero external network attempts. Both the standalone recovery probe and the unchanged S013/S014 test bodies now have paired offline evidence.

- [S013/S014 fixture adapter](../run-sdk-reconnect-halves-offline.py)
- [Four-interpreter S013/S014 comparison](../sdk-reconnect-interpreter-matrix.json)
- Individual paired receipts: [CPython 3.11](../sdk-reconnect-independent-responder-py311-v2/pair.json), [3.12](../sdk-reconnect-independent-responder-py312/pair.json), [3.13](../sdk-reconnect-independent-responder-py313/pair.json), [3.14](../sdk-reconnect-independent-responder-py314/pair.json)
- [Paired reconnect/resume comparison](../sdk-reconnect-resume-probe/pair.json)
- [Reusable local probe](../run-sdk-reconnect-resume-probe.py)
