# Identity audit: 9d6b60c

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Candidate API and layout

- Pair commit: `9d6b60c82670455753227f1e2c83980354e9ccb8`
- Candidate commit: `bb8df8f797b2f1cf98136d3ecef61a23af327f89`
- Candidate tree: `46d4f84dfef7b15e21ba8e3d170d27bd92181aaf`
- `python Roadmap/identity.py <candidate> --rev 9d6b60c82670455753227f1e2c83980354e9ccb8`: **0 static differences**.
- The sentinel operation is private to the existing native extension; no source-visible declaration or module path was added.

## Native projection

- Native source commit: `56d34fe7ffe7892267fcf5a33b76190866859e8c`
- Native source tree: `5f11df313535894e9bc1f03b1ffed69179cf7397`
- Required native paths: **199**.
- Present: **25**.
- Missing: **174**.
- Extra: **0**.
- Workspace membership mismatches: **1**.

`python Roadmap/identity.py <candidate> --rev 9d6b60c82670455753227f1e2c83980354e9ccb8 --paired` verifies the second-parent native input and reports the remaining projection differences. The incomplete Rust tree blocks full native API and repository parity.

## Roadmap 26.6 native follow-up

The latest native revision is `55fc1a7abab6b8b16a6d3066047d69c6f94dfed6`. It adds native `_copy_future_state` alongside concurrent future state copy, future loop lookup and exception conversion, error-message formatting, invalid-resume marking and checking, runtime config accessors and the owners listed in [the native verification](native-26.6-last-value.md). The audit reports **155 differences: 154 missing required paths, no extra paths and one workspace-membership mismatch**. Its locked workspace test command passes **46 Rust tests**, and formatting and Clippy pass.

## Latest xxh3 resume digest pair

- Pair commit: `5a761790db6bd27fc1e729a8b98c993bdf62cadc`
- Candidate source/tree: `e7d38adef3e84fd29f72fc1f7dc4afa5e0e21938` / `1a38f221e36223827d144e80ac7602edaf416782`
- Native source/tree: `4487b2d0608b6058cbc69d68091b7c7c790e2600` / `7f484378f5213d857bdf96167655279200cc8cd8`
- Pair inspection passes. Static candidate API/layout comparison reports **0 differences**. The paired native audit reports **151 differences**: **150 required paths missing**, no extras and one workspace-membership mismatch. **49 of 199 paths are present**.
- The native `pregel_is_xxh3_128_hexdigest` helper preserves the exact Python `re.fullmatch` pattern, including type errors. Rust formatting, Clippy with warnings denied and the locked crate suite (**52 tests**) pass. Four paired wheel receipts and embedded native digests verify.
- Native smoke checks and the complete no-service core suite pass on CPython 3.11–3.14. Each core run reports **3,524 passed, 43 skipped, 0 failures and all 58 snapshots passing**. See the [pair evidence](README.md#roadmap-266-xxh3-resume-digest-pair).
- The complete candidate core service suite matches the pinned reference by all **6,028 IDs and terminal outcomes** on CPython 3.11–3.14. M01's direct type check and M04's manual benchmark also pass/reconcile on both sides on CPython 3.12; the two Python 3.14 remote-graph E2E cases pass on both sides in a focused run. The normal pytest items retain their upstream skip markers. M02's directly run tracing body fails with the same upstream JSON parse error on both sides. The `checkpoint-sqlite`, checkpoint-conformance, CLI, SDK unit and prebuilt matrices match across all four interpreters: **2,154 IDs across 82 files per side and interpreter** on 3.11–3.13, and 2,152 on 3.14 due to three matching prebuilt skips. Redis matches **303 IDs/five files** per interpreter; PostgreSQL 15/16 match **436 IDs/eight files** on all four interpreters; SDK live integration matches **55 IDs/19 files** per interpreter; product conformance matches **343 callbacks per side and interpreter** ([current-pair matrix evidence](matrix/5a76179-candidate/README.md)). M03 licensed deployment, SDK reconnect programs S013/S014, extended conformance, non-Linux builds, JavaScript example tests, CLI image/service workflows, isolated distribution checks, general benchmarks, latency probes, docstring examples and full native projection remain open for this pair. See the [manual-probe record](manual-probes-5a76179.md).

## Previous Pregel debug write aggregation pair

- Pair commit: `7924ecbdd5c9cce742c95ddfb74a8b710a128e37`
- Candidate source/tree: `b10431cd51e7a3f049c8e869ecb5140eb8137c8f` / `50acba3ef61e3088e5ca0231934a14e738846017`
- Native source/tree: `bf18a1d5869791fa11eb88f1da5f162053c825f7` / `2ac476dc092c14c6ede94ce235659a9f6b1641b3`
- Static candidate API/layout comparison reports **0 differences**. Rust formatting, Clippy and the locked crate suite (**51 tests**) pass. The full no-service core suite passes on CPython 3.11–3.14 with **3,524 passed, 43 skipped and all 58 snapshots** on each.
- The native projection reports **152 differences**: 151 required paths missing, no extras and one workspace-membership mismatch. Service-backed and downstream lanes were not rerun on this pair.

## Previous serde cycle detection pair

- Pair commit: `0c8672fb09214181a445a955f5cd0b44aaadf6df`
- Candidate source/tree: `5c7cdac478437d41940cbfe2895e8bf03725038a` / `a889d2a9f33fcc4678938cd02221c908781f9f8f`
- Native source/tree: `c42062d16f61cd23f6add8a2c9734cd0d0629b89` / `bbc4aaa9a6dc089ad9d0762d713e4b83524373a1`
- Pair inspection passes. Static candidate API/layout comparison reports **0 differences**. The paired native audit reports **153 differences**: **152 required paths missing**, no extras and one workspace-membership mismatch.
- Native `internal_serde_already_seen` preserves set membership for hashable types and falls back to object identity for unhashable types. Its Rust contract passes. Formatting, Clippy with warnings denied and the locked crate suite (**50 tests**) pass.
- Paired wheel receipts and their embedded native digests verify for CPython 3.11–3.14. The complete no-service core suite passes **3,524 tests, skips 43 and verifies all 58 snapshots**, with zero failures on each interpreter. With the native extension preloaded, `test_serde_allowlist.py` passes **12 tests per interpreter**; the combined serde/Pydantic/state selection passes **45 tests** on CPython 3.12. See the [run evidence](README.md#roadmap-266-serde-cycle-detection-pair).
- Service-backed, downstream package, E2E, integration, conformance, non-Linux and deployment gates remain open for this exact pair.

## Previous Pydantic support pair

- Pair commit: `726b1821953ce9cd8372281cdf3a003b28f19e9f`
- Candidate source/tree: `f1af336b9af1bdc01314e86d0c01d67dcc49da85` / `fc936d1f27e777add75202dbf29df9c9a0e5fa10`
- Native source/tree: `91275b2f961702d5c13ab3744b35d5203a4a7aba` / `f61d46a13c94a8db8d6424a84ac2a107c0ce8451`
- Pair inspection passes. Static candidate API/layout comparison reports **0 differences**. The paired native audit reports **154 differences**: **153 required paths missing**, no extras and one workspace-membership mismatch.
- The new native `internal_pydantic_is_supported` predicate covers dataclasses, Pydantic models, `typing_extensions.TypedDict`, and builtin `typing.TypedDict` only on Python 3.12 or later. Rust formatting and Clippy with warnings denied pass; `cargo test -p langgraph --locked -- --test-threads=1` passes **49 tests**.
- Paired wheels and their embedded native payload digests verify for CPython 3.11–3.14. The complete no-service core suite passes on all four versions: **3,524 passed, 43 skipped, 0 failures, all 58 snapshots passing**. The unchanged Pydantic/state files pass **33 tests per interpreter**. See the [run evidence](README.md#roadmap-266-pydantic-support-pair) and the [CPython 3.11](pair-build-726b182-cp311.json), [3.12](pair-build-726b182-cp312.json), [3.13](pair-build-726b182-cp313.json), and [3.14](pair-build-726b182-cp314.json) build receipts.
- Service-backed, downstream package, E2E, integration, conformance, non-Linux and deployment gates remain open for this pair.

## Constants compatibility pair

- Pair commit: `41d798ef75fcc957f3dc34bb426830872b382d8e`
- Candidate source commit/tree: `c11c005cf2234686f717e94341587eb45c9dd40a` / `994f28f6c5ce4c2cf2a95138e924c5217e5f391e`
- Native source commit/tree: `7dd1b8682493856d2f3504cbcd50c2de4aa5989d` / `bdac53e92d63aa3727c6de2f554ff4213c2b11da`
- `parity/pair.py inspect` and receipt verification pass. `python Roadmap/identity.py <candidate-worktree> --rev 41d798ef75fcc957f3dc34bb426830872b382d8e` reports **0 static API and layout differences**.
- The paired LangGraph deprecation file passes **27 tests, 0 failures** on CPython 3.12.16 with the paired native artifact loaded. See the [build receipt](pair-41d798e-cp312.json) and [JUnit report](test-deprecation-native-cp312.xml).
- The complete no-service core suite passes on CPython 3.12.16 with the same pair and native artifact loaded: **3,524 passed, 43 skipped, 0 failures, and all 58 snapshots passed**. A fresh locked environment imports `constants.py` from candidate `c11c005`; the run used four pytest workers and `NO_DOCKER=true`. See [run details](core-41d798e-cp312.md) and the [JUnit report](test-langgraph-core-nodocker-native-cp312-clean.xml).

This verifies the constants integration and no-service core lane on CPython 3.12 only. The remaining native path audit and full cross-interpreter, service, E2E, integration, and conformance gates remain open.

## Public typing native projection pair

- Pair commit: `3db1c6c60a4643067c1c883294b94b9cd2269c5a`
- Candidate source/tree: `c11c005cf2234686f717e94341587eb45c9dd40a` / `994f28f6c5ce4c2cf2a95138e924c5217e5f391e`
- Native source/tree: `4ccd533c09d19989d8ed44661ff518f21b13d2a3` / `046f382a5bf3b68ba4690483f085d0952dc9fde1`
- `parity/pair.py inspect` and receipt verification pass. Static candidate API/layout remains **0 differences**.
- The paired extension smoke check confirms all nine native TypeVars match their declared bounds, variance, defaults, `__module__` and export tuple. The complete no-service core suite passes on CPython 3.12.16: **3,524 passed, 43 skipped, 0 failed**, and all 58 snapshots pass. See [build receipt](pair-build-3db1c6c-cp312.json) and [JUnit report](test-langgraph-core-nodocker-native-cp312-3db1.xml).

The Rust typing submodule is available in the paired extension; the upstream Python `langgraph.typing` source and its runtime TypeVar objects remain unchanged. Full native cutover, remaining path projection and all other parity gates remain open.

## Runtime config accessor pair

- Pair commit: `cd08350e6393c6956c007711d196fe3a3186ab9d`
- Candidate source/tree: `8f5f93ffde51bfc83d1d58ad698ac51a36de8b3d` / `a71ac82ffe03263de02352fa32b8adc0b9c10746`
- Native source/tree: `fc21bb7a72585bca6675227245cb086c0b8e34a2` / `1c99ec832298570a97fe15710ddbe20e8cdf8713`
- Pair build receipt verification passes for CPython 3.12.16. Static candidate API and layout remain **0 differences**.
- The config accessor smoke check passes; focused upstream config/runtime tests pass **106 tests**, and the complete no-service core suite passes **3,524 tests, skips 43 and verifies all 58 snapshots**, with no failures. See [build receipt](pair-build-cd08350-cp312.json) and [run record](core-cd08350-cp312.md).

The Python config functions keep their existing declarations and fallback bodies and delegate to the native methods when the extension is loaded. Other interpreter, service-backed, downstream and full native-projection gates remain open.

## Invalid resume marker pair

- Pair commit: `43ff5adc97059e1cc21f85452c5505ce2ae7d5e5`
- Candidate source/tree: `e7249231affb1ac5c4eed5accc170b0b24855309` / `28a99093add52e5c4a3138e6b1974af042ed1c59`
- Native source/tree: `8976b406edceb6cceacdb80e1162057d94623bc2` / `b48ca39a86ebaf76d7789ae79d818dc054d04071`
- Pair build receipt verification passes on CPython 3.12.16. Static candidate API and layout remain **0 differences**.
- Native Rust contract tests pass, and the focused upstream interruption selection passes **15 tests**. The full no-service core suite passes **3,524**, skips **43** and verifies **58 snapshots**, with no failures. See [build receipt](pair-build-43ff5adc-cp312.json) and [run record](core-43ff5adc-cp312.md).

`errors.is_invalid_resume` delegates to the paired Rust method when the extension is loaded and retains the Python fallback otherwise. Rust and Python both require the marker to be the exact `True` singleton.

## Invalid resume mark and check pair

- Pair commit: `a035b05ff6460c3046c30b7f115c9319f0d4f2eb`
- Candidate source/tree: `a39a66ac66ca6991a3c2d3a22c8a7e110f9e3f76` / `540db4ba79d9741187380d089584f1b2c9fd54d8`
- Native source/tree: `b23f7fda9a122515463877a96337cbb9a968dc46` / `b0af78c656950b3c2a551d81de52422aa530b92c`
- Pair build receipt verification passes on CPython 3.12.16. Static candidate API and layout remain **0 differences**.
- The native setter and predicate smoke check passes. The focused upstream interruption selection passes **15 tests**, and the complete no-service core suite passes **3,524**, skips **43** and verifies **58 snapshots**, with no failures. See [build receipt](pair-build-a035b05-cp312.json) and [run record](core-a035b05-cp312.md).

Both `_mark_invalid_resume` and `is_invalid_resume` delegate to native code when the extension is loaded. Their Python implementations remain available as fallback.

## Error message formatter pair

- Pair commit: `ab22b82871013dbbe6c8448cb42a69d926364006`
- Candidate source/tree: `95d9de1537a553e8dac6b576fce0cab8d3988233` / `a32165e3e7a4bfd9278d7b3cae83e6de6a154bfc`
- Native source/tree: `c1236c28281bfc1a40ffd6fe23eebf1359f60d62` / `512e1b0c266e256057aaefe7096d67a1dc564c6a`
- Pair build receipt verification passes on CPython 3.12.16. Static candidate API and layout remain **0 differences**.
- The Rust formatter contract and runtime smoke check pass; `test_channels.py` passes **39 tests**, and the full no-service core suite passes **3,524**, skips **43** and verifies **58 snapshots**, with no failures. The full service-enabled core suite passes **6,024**, skips **4** and verifies all **58 snapshots**, including all remote-graph and database-backed cases; the focused live remote-graph E2E selection passes **2 tests**. See [build receipt](pair-build-ab22b828-cp312.json), [run record](core-ab22b828-cp312.md), [service JUnit report](test-langgraph-service-native-cp312-ab22b.xml), and [remote graph JUnit report](remote-graph-e2e-native-cp312-ab22b.xml).

`create_error_message` retains its existing Python declaration and delegates to the paired native method when loaded. Formatting uses Python's empty format spec for both inputs and propagates missing `.value` errors.

## Future exception conversion pair

- Pair commit: `5fb522fba5adbed61de810a46c72ac402df3b09f`
- Candidate source/tree: `538442850244e563fa4a7d8a236455bc4bb693bd` / `059544217baed9b4d612b66216fe3742df550a62`
- Native source/tree: `9b4adf7ef0907b5d4833f8b9acf82e8f2a91b362` / `5086650bfe2c7e8b539fc734a83568f720d8fe52`
- Pair inspection and the CPython 3.12.16 build receipt verify. Static candidate API and layout report **0 differences**. The native audit reports **154 required paths missing**, no extra paths and one workspace-membership mismatch.
- The native helper converts only exact `concurrent.futures.CancelledError`, `TimeoutError` and `InvalidStateError` types; it preserves constructor arguments and returns unrelated or subclass exceptions unchanged. Its Rust contract test passes. `test_channels.py` passes **39 tests**; the complete no-service core suite passes **3,524**, skips **43** and verifies **58 snapshots**; the full service-enabled core suite passes **6,024**, skips **4** and verifies **58 snapshots**. All **43 Rust tests**, formatting and Clippy pass. See [build receipt](pair-build-5fb522f-cp312.json), [run record](core-5fb522f-cp312.md), [no-service JUnit report](test-langgraph-core-nodocker-native-cp312-5fb522f.xml) and [service JUnit report](test-langgraph-service-native-cp312-5fb522f.xml).

## Future loop lookup pair

- Pair commit: `71ec52436a9b5b669648a6b8b655a501e6a8312b`
- Candidate source/tree: `3df50e73c02018aac767ae3df1d57b891a95c216` / `9646f72f86194cf4aba6f92e1db93e72b995367a`
- Native source/tree: `9a92dfa61b46ae8643ef7cf4e51b726eb05ff2aa` / `b8508be5a1f1bef8d87a2b7e24daaad2a8f4f089`
- Pair inspection and the CPython 3.12.16 build receipt verify. Static candidate API and layout report **0 differences**. The native audit reports **154 required paths missing**, no extra paths and one workspace-membership mismatch.
- The Rust helper preserves `Future.get_loop()` calls, uses `_loop` only when getter lookup raises `AttributeError`, and propagates non-callable and method-call errors. Its Rust contract and native smoke tests pass. `test_channels.py` passes **39 tests**, the service-enabled core suite passes **6,024**, skips **4** and verifies **58 snapshots**, and all **44 Rust tests**, formatting and Clippy pass. See [build receipt](pair-build-71ec524-cp312.json), [run record](core-71ec524-cp312.md), [channel JUnit report](test-channels-native-71ec524-cp312.xml) and [service JUnit report](test-langgraph-service-native-cp312-71ec524.xml).

## Concurrent future state copy pair

- Pair commit: `018eb1744d9194571e91d325ebd4060f4994c933`
- Candidate source/tree: `90f696ab257bb1f393211e6bf1ae3eeaf6a4731b` / `a3ffe60c0b5e5d376395a53801864a7d8e0c467c`
- Native source/tree: `473104490d860b900695d9e59622c1c76c8aff80` / `97521ee176090b581deba3c4d6c3493c887259eb`
- Pair inspection and the CPython 3.12.16 build receipt verify. Static candidate API and layout report **0 differences**. The native audit reports **154 required paths missing**, no extra paths and one workspace-membership mismatch.
- The native helper copies successful results, converts exceptions with the existing exact-type rule, preserves cancellation and propagates the pending-source assertion. Rust contract and native smoke tests pass. `test_channels.py` passes **39 tests**. The full service-enabled core suite passes on CPython 3.11–3.13 with **6,024 passed, 4 skipped and 58 snapshots**; CPython 3.14’s two version-skipped remote-graph cases pass in a focused run, giving the same complete coverage. All **45 Rust tests**, formatting and Clippy pass. See the [run record](core-018eb17-cp312.md), [channel JUnit report](test-channels-native-018eb17-cp312.xml), [CPython 3.14 remote-graph report](remote-graph-e2e-native-cp314-018eb17.xml) and the interpreter-specific suite reports linked there.

## Async future-chain pair

- Pair commit: `c5b18ecd875edbf79bda0ce05adbaea63f6718e9` (candidate tree `8e0a907e30cc429761b5c9248ee17f3230f52b69`); native source/tree: `2f5fe717251aca10a15c6820cde2c799f2735359` / `3cfd6bb7c9c5aca80de701f925f01d4f85a641e7`.
- Pair inspection and all four CPython 3.11–3.14 native build receipts verify. Static candidate API/layout comparison reports **0 differences**. The native audit reports **154 required paths missing**, no extra paths and one workspace-membership mismatch.
- The eight-case `_chain_future` smoke check passes on all four interpreters, the sync and async refcount checks pass, and `test_channels.py` passes **39 tests**. The service-enabled core suite covers **6,028 collected IDs** on each interpreter: CPython 3.11–3.13 each have **6,024 passed, 4 skipped, 0 failures and 58 passing snapshots**; CPython 3.14 has **6,022 passed, 6 skipped, 0 failures and 58 passing snapshots**. Its two additional version-skipped remote-graph tests pass separately against the local API. Formatting, Clippy with warnings denied and all **47 Rust tests** pass; the Rust test target passed 30 consecutive repeat runs after isolating its warning assertion from Python's process-wide warning recorder. See the [run record](core-c5b18ec-cp312.md), [channel JUnit report](test-channels-native-c5b18ec-cp312.xml), [refcount JUnit report](future-refcount-native-cp311-c5b18ec.xml), [CPython 3.14 remote-graph report](remote-graph-e2e-native-cp314-c5b18ec.xml) and interpreter-specific service reports linked there.

The earlier pair `0b8247e` retained future objects inside opaque C callback closures. Its CPython 3.11 service run exposed 158 retained `SyncPregelLoop` objects in `test_pregel_loop_refcount` (6,023 passed, 4 skipped, 1 failed). That failed report is preserved at [test-langgraph-service-native-cp311-0b8247e.xml](test-langgraph-service-native-cp311-0b8247e.xml). Pair `30e0b8c` uses Python-managed closures for callbacks that capture futures; the focused sync/async regression checks and complete service suites pass. A repeated Rust run on that pair exposed intermittent warning-capture interference in its existing constants test; pair `c5b18ec` removes the shared recorder and keeps the warning assertion local.

## Constants partial-initialization follow-up pair

- Pair commit: `5500acf7fca56d4dfe0fbe644899b757579d8dfe`; candidate tree: `8e0a907e30cc429761b5c9248ee17f3230f52b69`.
- Native source/tree: `1885b9d8d93f9482067f87c38c752c6a5e56ccc3` / `8c6403615d5883a98f8135d960d42f2525c58845`.
- Pair inspection passes and verifies the native source linkage. Static API and layout comparison reports **0 differences**. The paired native identity check reports **154 required paths missing**, no extras and one workspace membership mismatch.
- The native warning category resolver handles partially initialized `langgraph.constants`. Its regression passes, the complete `test_jsonplus.py` module passes on CPython 3.11 and 3.13 (**126 each**) and passes on 3.14 (**121 passed, 5 skipped**). The CPython 3.12 full Redis checkpoint lane passes **303 tests**.
- Receipt-verified native wheels build for CPython 3.11–3.14: [3.11](pair-build-5500acf-cp311.json), [3.12](pair-build-5500acf-cp312.json), [3.13](pair-build-5500acf-cp313.json), [3.14](pair-build-5500acf-cp314.json). The full service-enabled core suite passes on CPython 3.11–3.13 (**6,024 passed, 4 skipped, all 58 snapshots**) and 3.14 (**6,022 passed, 6 skipped, all 58 snapshots**). The two additional 3.14 remote-graph E2E cases pass separately. The full product conformance matrix compares **343 callbacks** on CPython 3.12. See the [complete current-pair run record](core-5500acf-cp312.md).

