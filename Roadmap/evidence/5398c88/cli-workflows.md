# CLI workflow evidence: exact pair 5398c88

Reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.
Workflow: candidate `.github/workflows/_integration_test.yml`, CLI integration matrix.

## Image builds

The workflow has 11 build rows for each of CPython 3.11 and 3.14. All 22
completed with the expected outcome. Rows W015 and W034 are the intentional
prerelease dependency-conflict case; both exited 1 as accepted by the workflow.

| Python | Rows | Result |
| --- | --- | --- |
| 3.11 | W001 A, W003 B, W005 C, W007 D, W009 JS, W010 JS monorepo, W011 Python monorepo, W013 prerelease pins, W016 uv simple, W018 uv monorepo | All 10 builds exited 0 |
| 3.11 | W015 prerelease conflict | Exited 1 for the intended unsatisfiable local dependency constraints |
| 3.14 | W020 A, W022 B, W024 C, W026 D, W028 JS, W029 JS monorepo, W030 Python monorepo, W032 prerelease pins, W035 uv simple, W037 uv monorepo | All 10 builds exited 0 |
| 3.14 | W034 prerelease conflict | Exited 1 for the intended unsatisfiable local dependency constraints |

The JS monorepo build used the workflow's `yarn run turbo build` and `yarn
install` commands. The UV monorepo build used the workflow's app directory and
default build command. Image tags match the upstream workflow (`langgraph-test-a`
through `langgraph-test-i`, `langgraph-test-uv-simple`, and
`langgraph-test-uv-monorepo`).

## Licensed service checks

The workflow gates all 16 service-start rows on `LANGSMITH_API_KEY`:

`W002`, `W004`, `W006`, `W008`, `W012`, `W014`, `W017`, `W019`, `W021`, `W023`,
`W025`, `W027`, `W031`, `W033`, `W036`, and `W038`.

The key is absent in this environment, so CI would skip these rows. W002 was
also attempted locally with Docker Compose and stopped at API startup with
`License verification failed` because no LangSmith API key was available. No
licensed success result is claimed for any service row. The prerequisite is a
valid user-provided key; no placeholder or fabricated credential was used.

## Scope

This verifies the candidate CLI workflow's image builds and expected resolution
failure behavior. It does not establish Juncture CLI parity or complete the
licensed service-start checks. Full API, runtime, native layout, and test-suite
parity remain open; see [the exact-pair summary](README.md) and
[native identity audit](identity-audit.md).
