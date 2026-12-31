# Strict resume validation — pair `2e6aaa2`

## Scope and pinned owners

This closes Roadmap 11.6 for pinned LangGraph
`2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

- Candidate pair: `2e6aaa2ac915d4b693e4067b8fdee543cfb68447`, tree
  `76ed1eb93d2180ce233aed2fea51a1b611f956c1`.
- Candidate source: `ec246c432327bdbc99abd2993001bd4784268c0d`.
- Native source: `938190b2e7ce6a2896c68bcdc08b0051fabf3b02`, tree
  `0e8f60a69246cff9f4d1487e15760f5cdc50643b`.
- Candidate product owner: `libs/langgraph/langgraph/pregel/_loop.py` (F0409).
  The Python branch and signature are unchanged; it calls the paired helper
  only when the native module is loaded and keeps the existing Python fallback.
- Rust projection: `libs/langgraph/langgraph/pregel/_loop.rs`, registered from
  `libs/langgraph/langgraph/channels/last_value.rs`.
- Exact upstream owner: `test_strict_resume.py::test_unknown_id_is_refused_before_anything_is_written[memory-sync]`
  (P6834). The fixture is byte-identical on candidate and reference; its
  SHA-256 is `525b83d963b2449e1e18c8b8d61124d1f1cd17fab178d704b4997fd1b1784b01`.

`parity/pair.py inspect` and `verify` accept the pair. The candidate has two
parents and its `Native-Source` trailer matches the full second-parent SHA.
Candidate, native, and reference source pins verify from a clean native
worktree without touching the existing native build-artifact directory.
The paired CPython 3.12 artifact receipt records the native tree and binary
SHA-256 `b347328da4d3c6b7bace6285041bd4a4448dc1dcaf56ad2f1dd2053c20ef3f20`.
The wheel receipt records the candidate wheel SHA-256
`b703b68d92dcfccac4bf5a95da73cbd2e41df8cf561862c8e2e5223760e45910`.
See [pair build](pair-build-cp312.json), [wheel build](langgraph-wheel-cp312.json),
and [pinned reference wheel](reference-wheel-cp312.json).

## Expected and observed behavior

| Check | Expected | Observed |
| --- | --- | --- |
| Exact P6834 memory-sync case | The stale ID raises `UnknownInterruptError` before writes; the later valid full map completes both questions. | Passed once on candidate and once on the pinned reference. Receipts and pytest event records: [candidate](P6834-candidate-run.json), [reference](P6834-reference-run.json), [candidate events](P6834-candidate-events.jsonl), [reference events](P6834-reference-events.jsonl). |
| Mixed stale and valid map | Reject the whole map with reason `not_pending`, list only the stale ID, and preserve pending IDs, checkpoint count, and graph state. | Candidate and reference probes agree. The candidate native validator ran with two resume keys and two pending IDs. |
| Subsequent valid partial map | Answer only `a?`; emit `a:yes`; leave `b?` pending under its original ID. | Candidate and reference probes agree. The candidate native validator ran a second time with one resume key and two pending IDs. |

The comparison record is [strict-resume-probe-compare.json](strict-resume-probe-compare.json).
The original test remains unchanged. The additional probe reuses its graph,
config, and pending-ID helpers; it does not replace or monkeypatch graph
behavior. It wraps only the native module function to count calls, then invokes
the original function. See [probe source](strict-resume-probe.py),
[candidate observation](strict-resume-candidate-probe.json), and
[reference observation](strict-resume-reference-probe.json).

## Verification

- `cargo fmt --all -- --check` passes.
- `cargo test --workspace --all-targets --locked -- --test-threads=1` passes
  **57 Rust tests**; the checkpoint crate has no unit tests.
- `cargo clippy --workspace --all-targets --all-features --locked -- -D warnings`
  passes.
- `cargo doc --workspace --no-deps --locked` passes.
- The paired CPython 3.12 core wheel builds, installs into an isolated copy of
  the locked test environment, and imports the candidate `_loop.py` and paired
  native extension from that environment.
- Exact P6834 passes once on each side under CPython 3.12.16.
- Static candidate API/layout comparison reports **0 differences**. The
  paired native projection still has **148 differences**: **147 required
  paths missing**, no extras, one workspace-membership mismatch (**52 of 199
  paths present**). See [static identity](static-identity.txt) and
  [paired identity](paired-identity.txt).

## Changed paths

- Candidate: `libs/langgraph/langgraph/pregel/_loop.py`.
- Native source: `libs/langgraph/langgraph/pregel/_loop.rs` and
  `libs/langgraph/langgraph/channels/last_value.rs`.
- Control records: `parity/pins.json`, this evidence directory, and the Roadmap
  execution/status entries.

## Commands

```bash
cargo fmt --all -- --check
cargo test --workspace --all-targets --locked -- --test-threads=1
cargo clippy --workspace --all-targets --all-features --locked -- -D warnings
cargo doc --workspace --no-deps --locked
python parity/pair.py inspect ../.worktrees/juncture-task-status-candidate --revision 2e6aaa2ac915d4b693e4067b8fdee543cfb68447
python parity/pair.py verify ../.worktrees/juncture-task-status-candidate Roadmap/evidence/2e6aaa2/pair-build-cp312.json
python parity/run.py --side candidate --python 3.12 --environment /home/astral/AI/.venv-juncture-strict-resume-cp312 --id P6834
python parity/run.py --side reference --python 3.12 --environment /home/astral/AI/.venv-juncture-strict-resume-reference-cp312 --id P6834
```

## Outcome and next blocker

**11.6 is complete for this selected strict-resume slice.** The stale-plus-valid
map is refused before a write, and a valid one-question answer advances only
its intended question. The rest of `test_strict_resume.py`, including other
durability and checkpointer combinations, has not been rerun on this pair.
Roadmap 11.7 is next; the full LangGraph test matrix and native repository
projection remain open.
