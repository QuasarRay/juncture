# JavaScript example suite evidence: 5398c88

The upstream LangGraph.js project is a separately maintained repository. The
pinned Python LangGraph tree contains the `libs/cli/js-examples` template and
its two local test files, so this check covers those files only.

## Result

Both local Jest test files passed (2 suites, 2 tests, 0 failures):

- `tests/agent.test.ts`: 1 passed
- `tests/graph.int.test.ts`: 1 passed

The test JSON captured zero open handles and no snapshot updates. This is a
local-template check, not the LangGraph.js repository's full unit or integration
suite.

## Environment limitation

The committed example setup did not run cleanly as locked. Jest 30 rejects the
legacy `--testPathPattern` option in both package scripts; the declared
TypeScript 7.0.2 is incompatible with the locked `ts-jest` 29.4.15; and the
resolution pins `@langchain/langgraph-checkpoint` to 1.0.4 while the declared
`@langchain/langgraph` 1.7.7 requires `^1.2.3`.

For the two-file check, the dependencies were temporarily replaced with
TypeScript 5.9.3 and `@langchain/langgraph-checkpoint` 1.2.3, and Jest was
invoked directly with the template's TypeScript test configuration. The
tracked package manifest and lockfile were restored after the run. The shipped
script/lock incompatibilities remain open for the roadmap.
