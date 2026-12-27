# Supplemental SDK reconnect programs S013–S014

Candidate `3920568a9618cb3cbe647a03405ce4002cdb0c1c` was tested against the paired native source `b09ca7762268cd8c46fad602f221d76008a8f067` and local `langgraph-api==0.20.1`. The candidate SDK, candidate core and CPython 3.12.16 were selected explicitly; the local integration graph configuration was unchanged.

## Unchanged programs

- **S013 (`run_async`)** did not complete. With the candidate core first on the API worker's import path, it closed the shared values stream at cursor 16 and remained at `await thread.output` for more than 60 seconds before interruption.
- **S014 (`run_sync`)** did not complete. With the same worker setup, it closed the shared values stream at cursor 0 and remained at `thread.output` for more than 60 seconds before interruption.

The supplemental helper ends its responder when its values iterator ends. Closing the shared stream ends that iterator before the later interrupt arrives, so the responder can exit without replying. The graph then remains paused. These observations explain the stall but do not turn either unchanged program into a pass.

## Diagnostic recovery

A temporary harness used the same candidate SDK, candidate core first on the API worker's import path, native artifact and API server, but waited for the thread's lifecycle interrupt flag before sending the response. Both async and sync runs then returned the expected terminal values:

```text
['streamed', 'tool', 'asked', 'sub']
```

This verifies the close-and-recover path with a responder that remains active. It is diagnostic evidence only. S013 and S014 remain open until the unchanged programs exit successfully. No candidate or reference source file was changed for this probe.
