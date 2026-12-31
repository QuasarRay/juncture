# Verified test environment — pair `340afed`

## Why the first results were replaced

The first CPython 3.12.16 candidate and reference environments contained editable `langgraph-checkpoint`, SQLite, PostgreSQL, prebuilt, CLI and SDK distributions from an older Juncture checkout. Their source paths appeared in `direct_url.json` and on `sys.path`. Those first run receipts and probes are retained in the parent evidence directory, but they are **not counted** as parity results.

All selected Python checks for this pair were rerun with fresh environments built from the pinned staged projects and frozen `libs/langgraph/uv.lock`, then installed with wheels from the corresponding candidate or reference revision. No product package was installed editable.

## Origin and artifact checks

The [candidate environment receipt](clean/environment-candidate-cp312.json) and [reference environment receipt](clean/environment-reference-cp312.json) record the project, interpreter, lock digest and dependency installation. `parity/origin.py` then checked the installed core, checkpoint, checkpoint-SQLite, checkpoint-PostgreSQL, prebuilt and SDK distributions and their wheel `RECORD` files. The [candidate report](clean/origin-candidate-cp312.json) verifies 90, 31, 17, 19, 16 and 57 files respectively; the [reference report](clean/origin-reference-cp312.json) verifies 89, 31, 17, 19, 16 and 57. Every module origin and namespace search location resolves inside its role environment.

The exact candidate/native core wheel is paired with candidate source `7a62e2483574c51133cebdad4c5762c3e5e735ca` and native source `559c0cefffb58fff6bdabcf52ff7747bfccd9444`; the reference wheel is built from `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. The [wheel hash record](clean/package-wheels.json) lists the wheel bytes installed in both environments. The clean response probe also confirms that the candidate's native validator loaded from its wheel and ran three calls; the reference loaded no extension.

## Clean reruns

The linked comparisons under [clean evidence](clean/README.md) include all current-pair selections used for Roadmap 11.1, 11.2, 11.3, 11.4, 11.8 and 11.9, plus the full service-backed LangGraph core unit lane. Each exact pytest selector has one candidate and one reference receipt plus its JSON Lines events and raw log. The complete unchanged `test_runtime.py` file has 49 passing items on each side. Supplemental durability, response-validation, drain/breakpoint and legacy-checkpoint probes were also rerun against these clean imports. The service-backed lane has separate role-matched CLI/API environments and origin audits in [core-unit evidence](core-unit.md).
