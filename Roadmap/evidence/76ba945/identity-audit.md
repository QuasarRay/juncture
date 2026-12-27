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

They are private names, but private declarations are included in the roadmap's exact surface comparison. The paired native projection audit reports **905 static differences**, including missing projected Rust owners and package manifests. Both findings remain open; passing behavioral suites do not close them.

## Layout foundation · 26.1–26.2

The recorded starting revision is `6e71ee71d6868d3d3117c3952e7b4c53cee19809`. Compared with the pinned LangGraph tree, it has **709 missing paths**, **454 surplus paths** and **five shared entries requiring review**: `.github/dependabot.yml`, `.github/workflows/ci.yml`, `.gitignore`, `LICENSE` and `README.md`. The required path and ownership inventory remains in `Roadmap/inventory/layout.tsv`.

For the current exact pair, separate `git ls-tree -rz --full-tree` captures contain 714 entries per side. Raw path bytes, object kinds and Git modes match for all entries. Two disposable worktree mutants verify that the comparator catches both failure shapes: changing `libs/langgraph/langgraph/constants.py` to `Constants.py` produces exactly one missing and one extra path; changing that file to executable produces exactly one wrong-mode finding (`expected 100644`). The mutant worktrees were removed after the checks.

These observations close the layout-baseline and raw-tree/mode checks in 26.1 and 26.2. The exact candidate still has four declaration differences and the native tree still has 905 projection differences, so 26.3 and full identity remain open.

The unchanged LangGraph test files in the covered packages are byte-identical to the pinned reference. This audit is static and does not replace runtime owner/signature probes, a downstream Rust API audit, packaging checks or the extended native-backed conformance fixture.
