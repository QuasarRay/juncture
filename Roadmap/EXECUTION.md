# Execution record

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

Current candidate pair:

- Candidate: `dc2ca20c049e872870971698114afc2ca84ed0e4`
- Native source: `c258dc6877fdf548a182bd6bb68fa9197e23642b`
- Candidate tree: 714 paths, matching the pinned LangGraph path set.
- `Roadmap/identity.py` reports zero static candidate differences, including Python declarations and manifest tables.

## Verified

- The native source contains eight Rust channel projections, the LangGraph crate manifest and its lockfile. Rust formatting, tests, Clippy with warnings denied, documentation generation and an offline build pass. The crate has no Rust unit tests yet; behavior is checked through the Python boundary.
- `parity/pair.py` verifies the candidate's second-parent and `Native-Source` trailer, stages native source from the immutable commit, builds offline for a selected Python interpreter, and records the binary digest. A clean staged build, receipt verification and tampered-revision rejection pass.
- An external process (PID `328287`) loaded artifact SHA-256 `cb735025dabdcaed0a0011ae4c63e96b2fc5ec6955254bb426e975f7dfd529f1`; Python profiling observed `last_value_update` and `last_value_get`. With no library path or adjacent payload, construction raises `ImportError`.
- `parity/wheels.py` built and validated CPython 3.11, 3.12, 3.13 and 3.14 wheels from the exact pair. Each wheel has an interpreter-specific `linux_x86_64` tag, the native payload beside the channel modules, and valid `RECORD` hashes. No-dependency installs for all four imported `LastValue` from the wheel and observed native calls with `JUNCTURE_NATIVE_LIBRARY` unset.

| Python | Wheel tag | Wheel SHA-256 |
| --- | --- | --- |
| 3.11 | `cp311-cp311-linux_x86_64` | `714bb34aba3523becb2d9b8e3d0ce15215ba0e1e275ea905e8e5a56a6f59fe3b` |
| 3.12 | `cp312-cp312-linux_x86_64` | `e79d4c5e9f2852ffe816a1fa0d0199c2bf47c0e7145bd82d3f587b5bbdbad513` |
| 3.13 | `cp313-cp313-linux_x86_64` | `d241bbf01dbe6eb7e085425255546445cb0f109c5ebf773f71b5fdad56905a56` |
| 3.14 | `cp314-cp314-linux_x86_64` | `1b6a73ffca07caa915ba98cb48c0ab205f6282413ccc32b13734833a23b8e1de` |
- Fifteen external native contract cases pass on every CPython wheel. They cover LastValue, EphemeralValue, UntrackedValue, Topic, BinaryOperatorAggregate, NamedBarrierValue, AnyValue and DeltaChannel, native call observation, sentinel/value identity and preserved Python reducer exceptions.
- The pinned LangGraph core suite passes with the paired artifact and locked Python environment on Python 3.12: **3,524 passed, 43 skipped, 354 warnings**. `NO_DOCKER=true` was set; service-gated cases were skipped.
- `parity/stage.py` stages committed tests and project metadata without the Python package source. The exact core suite passes against the installed wheel on Python 3.11–3.14 with default pytest import mode, source shadowing excluded and `JUNCTURE_NATIVE_LIBRARY` unset: **3,524 passed, 43 skipped, 354 warnings on each interpreter**.
- The roadmap checks pass: nine identity-regression tests, and `guide.py check --render` verifies 23,717 prompts, 3,359 pytest definitions and the four-interpreter collection counts.

## Open gates

- The complete Rust projection is not implemented. The native inventory requires 190 Rust module projections, seven library manifests, one workspace manifest and one lockfile. The current native tree has eight `.rs` files and ten relevant files total.
- The latest paired static native audit reports 905 differences, mostly missing projected owners and workspace/package manifests.
- Most LangGraph runtime owners still execute the upstream Python implementation. The passing core suite proves behavior for the current candidate and native channel slices; it does not establish native execution for every runtime test.
- The external core wheel builder is implemented and verified on CPython 3.11–3.14/Linux. Ordinary package build targets and source-install builds are not integrated yet; other distributions and platforms remain open.
- Full package, interpreter, downstream SDK, CLI, JavaScript, conformance, live API, database and deployment matrices are not complete on this candidate pair. Docker and external service lanes need the exact disposable services prescribed by the runbook.
- API and repository identity are not signed off. Dynamic, downstream, platform-specific and native API probes remain open, as do the remaining 23,702 engineering prompts.

## Next work

1. Integrate the paired build into the existing package build targets and verify a clean wheel installation with no environment-variable path.
2. Finish the remaining channel and message-reducer operations, including indexed reducers and `add_messages`, with one native call receipt per behavior slice.
3. Implement and verify the remaining state, scheduler, persistence, stream, SDK, CLI and deployment owners in track order.
4. Run each upstream test inventory row and interpreter/service lane, reconcile skipped and blocked cases, then repeat the exact API, layout and pairing audits. Most of the 23,717 assignable prompts remain open.
