# Execution record

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

Current candidate pair:

- Candidate: `18c522a9aa2921abcb2d5a89f66ca36e0c1c1772`
- Native source: `8af0a355789275fddc98c1c6d67e710b5681c470`
- Candidate tree hash: `85ced9e2c877440d21c789cdb35bbd1c48fccd6e`
- Native tree: `c9f0a7044c57db65cab4d364f87d9db282bd4e80`
- Candidate tree: 714 paths, matching the pinned LangGraph path set.
- `Roadmap/identity.py` reports zero static candidate differences, including Python declarations and manifest tables.

## Verified

- The native source contains eight Rust channel projections plus the Rust `add_messages` merge operation, the LangGraph crate manifest and its lockfile. Rust formatting, tests, Clippy with warnings denied, documentation generation and an offline build pass. The crate has no Rust unit tests yet; behavior is checked through the Python boundary.
- `parity/pair.py` verifies the candidate's second-parent and `Native-Source` trailer, stages native source from the immutable commit, builds offline for a selected Python interpreter, and records the binary digest. A clean staged build, receipt verification and tampered-revision rejection pass.
- An external process (PID `328287`) loaded artifact SHA-256 `cb735025dabdcaed0a0011ae4c63e96b2fc5ec6955254bb426e975f7dfd529f1`; Python profiling observed `last_value_update` and `last_value_get`. With no library path or adjacent payload, construction raises `ImportError`.
- `parity/wheels.py` built and validated CPython 3.11, 3.12, 3.13 and 3.14 wheels from the exact pair. Each wheel has an interpreter-specific `linux_x86_64` tag, the native payload beside the channel modules, and valid `RECORD` hashes. No-dependency installs for all four imported `LastValue` from the wheel and observed native calls with `JUNCTURE_NATIVE_LIBRARY` unset.

| Python | Wheel tag | Wheel SHA-256 |
| --- | --- | --- |
| 3.11 | `cp311-cp311-linux_x86_64` | `a4deb2788cf856ce90c8ed327054dfd58bbbe8a415fe5a8696c55ca0439dc324` |
| 3.12 | `cp312-cp312-linux_x86_64` | `2f614c164ef2538936bf846dd7a8afe785e57bf62c1d41e03587641e54102039` |
| 3.13 | `cp313-cp313-linux_x86_64` | `353c6cea462ce8deec0ad5f257dbbc447bac6d347e99d1e6a6e29def63553fb5` |
| 3.14 | `cp314-cp314-linux_x86_64` | `dea769fcf8d3ef8cb13c87619c21f68bbbe168635a55372ffe12abf461e557d9` |
- Sixteen external native contract cases pass on every CPython wheel. They cover the eight channel operations, native call observation, sentinel/value identity, preserved Python reducer exceptions, and message merge ID assignment, replacement order, and removal behavior.
- The pinned LangGraph core suite passes with the paired artifact and locked Python environment on Python 3.12: **3,524 passed, 43 skipped, 354 warnings**. `NO_DOCKER=true` was set; service-gated cases were skipped.
- `parity/stage.py` stages committed tests and project metadata without the Python package source. The exact core suite passes against the installed wheel on Python 3.11–3.14 with default pytest import mode, source shadowing excluded and `JUNCTURE_NATIVE_LIBRARY` unset: **3,524 passed, 43 skipped, 354 warnings on each interpreter**. The 58 recorded snapshots passed on each run. `NO_DOCKER=true` was set, so service-gated cases remain unverified.
- The roadmap checks pass: nine identity-regression tests, and `guide.py check --render` verifies 23,717 prompts, 3,359 pytest definitions and the four-interpreter collection counts.

## Open gates

- The complete Rust projection is not implemented. The native inventory requires 190 Rust module projections, seven library manifests, one workspace manifest and one lockfile. The current native tree has nine `.rs` files and eleven relevant files total.
- The latest paired static native audit reports 904 differences, mostly missing projected owners and workspace/package manifests.
- Most LangGraph runtime owners still execute the upstream Python implementation. The passing core suite proves behavior for the current candidate and native channel slices; it does not establish native execution for every runtime test.
- The external core wheel builder is implemented and verified on CPython 3.11–3.14/Linux. Ordinary package build targets and source-install builds are not integrated yet; other distributions and platforms remain open.
- Full package, interpreter, downstream SDK, CLI, JavaScript, conformance, live API, database and deployment matrices are not complete on this candidate pair. Docker and external service lanes need the exact disposable services prescribed by the runbook.
- API and repository identity are not signed off. Dynamic, downstream, platform-specific and native API probes remain open, as do most of the 23,717 assignable roadmap prompts.

## Next work

1. Integrate the paired build into the existing package build targets and verify a clean wheel installation with no environment-variable path.
2. Finish the remaining channel and message-reducer operations, including indexed reducers, with one native call receipt per behavior slice.
3. Implement and verify the remaining state, scheduler, persistence, stream, SDK, CLI and deployment owners in track order.
4. Run each upstream test inventory row and interpreter/service lane, reconcile skipped and blocked cases, then repeat the exact API, layout and pairing audits. Most of the 23,717 assignable prompts remain open.
