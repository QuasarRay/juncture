# JavaScript example probes

The upstream candidate `libs/cli/js-examples` copy was staged into a disposable
directory. `npx yarn@1.22.22 install --frozen-lockfile --non-interactive`
completed without changing the lockfile. The installed versions were
TypeScript 7.0.2, ts-jest 29.4.15, and `@langchain/langgraph` 1.7.7.

Both direct Jest commands from the Runbook fail before executing a test. ts-jest
rejects the TypeScript 7 compiler API, and Jest reports zero tests in each
file. The J001 router test is not counted as passed. J002 also cannot establish
native Juncture execution because the candidate has no Node binding. Raw Jest
JSON is retained in [J001](J001-agent-test.json) and
[J002](J002-graph-test.json), with the pinned reference runs in
[J001](J-agent-reference.json) and [J002](J-graph.int-reference.json).

The candidate and pinned reference have identical SHA-256 values for the
example `package.json`, `yarn.lock`, both Jest test files, and `src/agent/graph.ts`.
This identifies the failure as a locked upstream JS test-toolchain issue. Both
J assignments remain open until the test runner can execute the unchanged
suite and the graph test can load the Juncture binding.
