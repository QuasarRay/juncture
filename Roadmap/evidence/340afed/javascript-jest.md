# JavaScript example Jest checks — pair `340afed`

This covers the two Jest assignments in the pinned LangGraph inventory: J001 (`tests/agent.test.ts`) and J002 (`tests/graph.int.test.ts`). Candidate and reference projects were copied from the exact pinned source trees into separate scratch directories.

## Frozen lockfile result

Both projects installed with the frozen `yarn.lock`, which selects TypeScript 7.0.2 and ts-jest 29.4.15. Both unit and integration Jest invocations fail while constructing the transformer, before any test executes. The error says TypeScript 7 no longer exposes the compiler API required by this ts-jest release. Candidate receipts and logs are in [the locked candidate run](clean/javascript-locked-candidate/frozen-lock-receipt.json); reference receipts and logs are in [the locked reference run](clean/javascript-locked-reference/frozen-lock-receipt.json). Each side records one failed suite and zero executed tests for each invocation. This is a matching failure in the pinned upstream example setup.

## Compatibility rerun

In each disposable scratch environment, `typescript` was aliased to the npm package `@typescript/typescript6` 6.0.2, which exposes compiler version 6.0.3. No source file, package manifest or frozen lockfile was changed. With that transformer compatibility alias, both checks pass on both projects:

| Assignment | Candidate | Reference | Exact comparison |
| --- | ---: | ---: | --- |
| J001 Jest unit | 1 passed | 1 passed | [pass](clean/javascript-jest-unit-compare.json) |
| J002 Jest integration | 1 passed | 1 passed | [pass](clean/javascript-jest-integration-compare.json) |

Candidate and reference Jest JSON reports are in `clean/javascript-example-{candidate,reference}/`. The tests exercise LangGraph's JavaScript example against its pinned npm package. They do not load a Juncture JavaScript binding. The frozen-lock startup failure remains an upstream dependency issue; the compatibility rerun shows the two graph checks themselves pass but does not make the unchanged frozen setup green.
