# Candidate and native identity audit · pair 76ba945

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

Candidate: `76ba94590d56512edd65440aae468078aa216118` (`3159ed41a4495ed47724b0f92386c9fbe18c57f3`). Native source: `f06c0c94afb644cf5da4b6874551b206a643ba3d`. Candidate and native tree receipts are `a42b10182cd865680b602954dfabea5c56dd2798` and `024cce8dbf9797e0d09bc27a516a3b38f3a2bbd5`.

The control checkout and candidate worktree are separate, the pinned oracle is clean, and pair inspection resolves the exact native second parent and `Native-Source` trailer. Commands run from the control checkout:

```text
python Roadmap/identity.py /home/astral/AI/.worktrees/juncture-langgraph-transcript --rev 76ba94590d56512edd65440aae468078aa216118
python Roadmap/identity.py /home/astral/AI/.worktrees/juncture-langgraph-transcript --rev 76ba94590d56512edd65440aae468078aa216118 --paired
python Roadmap/identity.py /home/astral/AI/.worktrees/juncture-langgraph-transcript --rev 76ba94590d56512edd65440aae468078aa216118 --native
```

The candidate retains all **714** required reference paths, but its source/API comparison reports **four extra module-level helper functions**:

- `libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py`: `_native_serde_module`
- `libs/langgraph/langgraph/_internal/_config.py`: `_get_native_extension`
- `libs/langgraph/langgraph/_internal/_serde.py`: `_union_args`
- `libs/langgraph/langgraph/graph/state.py`: `_visible_channel_names`

They are private names, but private declarations are included in the roadmap's exact surface comparison. The candidate API comparison reports **4** declaration differences. The native source comparison reports **901** differences; together, the paired comparison reports **905**. Both findings remain open; passing behavioral suites do not close them.

## Layout foundation · 26.1–26.2

The recorded starting revision is `6e71ee71d6868d3d3117c3952e7b4c53cee19809`. Compared with the pinned LangGraph tree, it has **709 missing paths**, **454 surplus paths** and **five shared entries requiring review**: `.github/dependabot.yml`, `.github/workflows/ci.yml`, `.gitignore`, `LICENSE` and `README.md`. The required path and ownership inventory remains in `Roadmap/inventory/layout.tsv`.

For the current exact pair, separate `git ls-tree -rz --full-tree` captures contain 714 entries per side. Raw path bytes, object kinds and Git modes match for all entries. Two disposable worktree mutants verify that the comparator catches both failure shapes: changing `libs/langgraph/langgraph/constants.py` to `Constants.py` produces exactly one missing and one extra path; changing that file to executable produces exactly one wrong-mode finding (`expected 100644`). The mutant worktrees were removed after the checks.

These observations close the layout-baseline and raw-tree/mode checks in 26.1 and 26.2. The exact candidate still has four declaration differences and the native tree has 901 projection differences; the paired total is 905.

The unchanged LangGraph test files in the covered packages are byte-identical to the pinned reference. This audit is static and does not replace runtime owner/signature probes, a downstream Rust API audit, packaging checks or the extended native-backed conformance fixture.

## Starting-path ownership and test crosswalk · 26.3

The [path crosswalk](path-crosswalk.tsv) joins every historical X row to its disposition, any native declaration IDs, relevant target pytest IDs, migration track, and either a replacement F owner or explicit archive/control/retirement status. The existing F inventory supplies all 714 target paths; together the ledgers contain **1,168** decisions covering the **459** starting paths and the **714** pinned target paths. The 454 X rows have **62 port**, **260 archive**, **41 control-only**, and **91 explicit-retirement** decisions.

Validation command:

```text
python Roadmap/parity/path_crosswalk.py
```

It checked the X paths and policies against `layout.tsv`, verified each port destination against its F owner, resolved every crosswalk N and P ID against the inventories, reconciled declared pytest tracks, and verified that all **3,401** native declaration IDs link to exactly one historical path. The 62 port paths link to **7,720 unique** pytest IDs from the complete **8,976-ID** upstream test inventory. The other 1,256 IDs are still in the full test ledger and matrix; the crosswalk does not claim that they map to a historical Juncture source path. Historical Juncture test files are retained in the external control history under their archive policy and reviewed in 30.1/30.4.

Six port mappings needed an additional source-body review because their implementation owner is private or split across the Rust modules. The validator loads the pinned upstream test functions and checks the named operation terms for `X0201`/`X0203` branch routing, `X0210` graph drawing, `X0211` scratchpad handling, and `X0216`/`X0217` node registration. All linked IDs resolved to source functions and matched their recorded category. No suite item was removed or filtered by this crosswalk.

A disposable candidate worktree changed `.gitignore` to ignore `.parity-ignore-probe/`, force-tracked `.parity-ignore-probe/unknown.py`, and committed the fixture as `05bb9c9befb5f1e03103ad89a765068c35c8730b`. `identity.py` reported both `.parity-ignore-probe/unknown.py` as an **extra path** and `.gitignore` as changed. The four pre-existing helper differences also remained visible. The disposable worktree was removed after the check. This proves a tracked surplus path cannot hide behind an ignore edit.

These checks close Roadmap 26.3. They do not close API identity or native projection: the exact candidate still has the four listed extra helpers, and the native revision still has **901** static projection differences (**905** combined with the candidate declarations).

## Frozen-file controls · 26.4

On candidate `76ba94590d56512edd65440aae468078aa216118`, the individual frozen-file comparison passes for `F0555` (`libs/prebuilt/tests/test_injected_state_not_required.py`, blob `b30731480868e90fdc36ed69f29fd747f6868ade`, mode `100644`) and snapshot `F0443` (`libs/langgraph/tests/__snapshots__/test_large_cases.ambr`, blob `04fa49990e1af8aec0c7bac1b431e6e85cbf8149`, mode `100644`). Each `identity.py --file` command reports **0 static differences** against the pinned LangGraph blob.

The upstream test module contains `from .model import FakeToolCallingModel` on line 23, with dependency `F0553` at blob `54518b3bad9212060330e78fe462b3bf0f79da83`. A disposable worktree removed that dependency and committed control `1c4301655956c61be6258d17cd85306418180c50`; the full identity comparison reported `libs/prebuilt/tests/model.py` as a **missing path**. A separate disposable worktree appended a line to the F0443 snapshot and committed control `9040d5346b2477d7acf5eeb32c1f8cb7af43bd48`; the comparison reported `libs/langgraph/tests/__snapshots__/test_large_cases.ambr` as a **frozen file changed**. Both controls also reported the four pre-existing private helper differences, exited 1, and were removed. The candidate worktree stayed clean.

This closes the representative frozen-path and negative-control check in 26.4. It does not replace the final all-path comparison in 30.5 or resolve the four Python declaration differences and 901 native projection differences.

## Package-root and namespace check · 26.5

The [namespace wheel probe](namespace-wheel-probe.json) and control script [`namespace_probe.py`](../../parity/namespace_probe.py) use candidate `76ba94590d56512edd65440aae468078aa216118` under CPython 3.14.10. The command was `python Roadmap/parity/namespace_probe.py --candidate /home/astral/AI/.worktrees/juncture-langgraph-transcript --temp-root /home/astral/AI`. The probe built fresh wheels for `langgraph` 1.3.6 and `langgraph-checkpoint` 4.4.2, installed them with no dependencies into two separate empty target roots, and checked the shared top-level `langgraph` namespace. The root has no `__init__.py` or origin, both package roots appear in its namespace search path, both expected module files are present, and installed distribution names/versions match the pinned project metadata.

The root-initializer negative control adds a disposable `langgraph/__init__.py` to the core target. The fresh process then sees a regular package rooted only at that wheel and cannot find `langgraph.checkpoint` in the second target. The probe also creates a dependency-complete environment outside the candidate with `uv sync --frozen --no-dev`; importing `StateGraph` and `BaseCheckpointSaver` succeeds, their source files resolve under the candidate's `libs/langgraph` and `libs/checkpoint` owners, and installed versions remain 1.3.6 and 4.4.2. The candidate worktree stays clean and the temporary wheels/environments are removed after the receipt is written.

This closes the selected-library root, metadata, namespace boundary and clean import check in 26.5. The probe covers the core and checkpoint roots; all eight standalone wheel/install modes and their combined uninstall/import-order behavior remain in 29.2 and 29.8.

## Native projection baseline · 26.6 remains open

The exact candidate's second parent and `Native-Source` trailer point to `f06c0c94afb644cf5da4b6874551b206a643ba3d`. Its native audit expects **199** paths. The current native tree has **733** paths, with **16** exact expected paths, **183** missing expected paths and **717** extras. The missing set consists of **177** Rust projections and six package manifests; the seven-member workspace currently has only the `libs/langgraph` manifest. The extras consist of all **714** Python/reference paths plus three Rust files under the wrong checkpoint ownership paths (`libs/langgraph/langgraph/checkpoint/{cache/redis.rs,record.rs,serde.rs}`). The root manifest also reports one workspace-membership difference. The native comparison therefore has **901** differences; paired with the four candidate declaration differences, the total is **905**.

The current source does contain `libs/langgraph/langgraph/channels/last_value.rs` and a matching `libs/langgraph/Cargo.toml` for `langgraph` 1.3.6. With an external `CARGO_TARGET_DIR`, `cargo test --locked --manifest-path /home/astral/AI/.worktrees/juncture-native-26.6/Cargo.toml` compiles this crate and passes **11 tests**. Clean CPython 3.11.18, 3.12.16, 3.13.18, and 3.14.10 environments run the complete unchanged `tests/test_channels.py` file with the exact native source revision selected through `JUNCTURE_NATIVE_LIBRARY`: **39 passed, zero skips or failures on each interpreter**. The exact **P1767** item also passes (**1 passed**) on CPython 3.12.16. Artifact hashes, build receipts, and JUnit reports are recorded in [the LastValue receipt](last-value-native.json); the interpreter reports are [3.11](test-channels-native-cp311.xml), [3.12](test-channels-native-cp312.xml), [3.13](test-channels-native-cp313.xml), and [3.14](test-channels-native-cp314.xml). Each run emits one AnyIO pytest plugin warning for importing deprecated `CallSpec2`.

A disposable rename of `last_value.rs` to `LastValue.rs` was detected as both a missing expected native path and an extra path; that worktree was removed. The current native source worktree and candidate worktree are clean.

This is evidence for the existing LastValue behavior slice only. No replacement native revision has yet been prepared with the exact 199-path tree and seven package manifests, so **26.6 stays open**. The module stem, package ownership, and every remaining projected owner must be corrected before 26.7 can pair a new source revision.
