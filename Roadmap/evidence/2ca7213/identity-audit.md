# Native projection audit: 2ca7213

The exact pair is `2ca72136f757847eb76990b61ca84e916775a11a`; its native parent is `dd0f0a83ee5665716c776bd67b938154fd621afe`. The candidate tree remains `cefc3b9e16cec9ef7a37b9ab01f2770e9156379c`.

`python Roadmap/identity.py <candidate-worktree> --native --rev dd0f0a83ee5665716c776bd67b938154fd621afe` reports 180 differences:

- 179 required native paths missing
- 0 extra native paths
- 1 workspace-membership mismatch

The native projection requires 199 paths: 190 Rust module projections, seven library manifests, the workspace manifest and the lockfile. Twenty required paths are present. The API declaration comparison for the paired Python candidate remains at zero differences. Native path and workspace parity are incomplete.
