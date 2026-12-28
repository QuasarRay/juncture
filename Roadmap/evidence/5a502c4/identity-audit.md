# Identity audit: 5a502c4

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Candidate

- Pair commit: `5a502c4b019479af1f1767e35791830dab91d26b`
- Candidate tree: `e7367f1ad492dff277859fcc2ffacd74f30bab33`
- `python Roadmap/identity.py <candidate>`: **0 static differences**.
- `python Roadmap/identity.py <candidate> --file libs/langgraph/langgraph/managed/base.py`: **0 declaration differences**.

The candidate retains the upstream Python owner, names, signatures, exports and package layout. The change is confined to the existing `is_managed_value` implementation body.

## Native projection

- Native commit: `2827438c57b99e2787955d5ccf9e0225408239b4`
- Native tree: `7d06b9fefc1b1a07169a7e2d7e4f339b68a35e55`
- Required native paths: **199**.
- Present: **24** (20 Rust modules, 2 library manifests, workspace manifest and lockfile).
- Missing: **175**; extra: **0**; workspace-membership mismatches: **1**.
- `python Roadmap/identity.py <candidate> --paired` verifies this exact native input and reports 0 candidate declaration differences.

The native owner set remains incomplete. The audit is a blocker for Roadmap 26.6 and for any full native API or repository parity claim.
