# Native projection audit: 5398c88

Pair commit: `5398c880d3475813ec5f072aa22fd07ebdf82fec`. Its native parent is `76fc0d246053eaef7900cbfc260d155b6065776b`; its candidate tree is `430f81b517f5351b55315051e0af8e7c670159d4`.

`python Roadmap/identity.py <candidate-worktree> --native --rev 76fc0d246053eaef7900cbfc260d155b6065776b` reports 178 static differences:

- 177 required native paths are missing.
- 0 extra native paths are present.
- 1 workspace-membership mismatch remains.

The native projection requires 199 paths: 190 Rust module projections, seven library manifests, the workspace manifest and the lockfile. Twenty-two required paths are present. The static Python declaration comparison reports zero differences. Native path and workspace parity remain incomplete under Roadmap 26.6.
