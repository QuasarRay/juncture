# Native projection audit: efdead3

Pair commit: `efdead34969892ab2d2715f4c1b601795fde640b`. Its native parent is `48a8bdeae86747a5e8bd5398bbdeee348683af40`; its candidate tree is `430f81b517f5351b55315051e0af8e7c670159d4`.

`python Roadmap/identity.py <candidate-worktree> --native --rev 48a8bdeae86747a5e8bd5398bbdeee348683af40` reports 179 static differences:

- 178 required native paths are missing.
- 0 extra native paths are present.
- 1 workspace-membership mismatch remains.

The native projection requires 199 paths: 190 Rust module projections, seven library manifests, the workspace manifest and the lockfile. Twenty-one required paths are present. The static Python declaration comparison reports zero differences. Native path and workspace parity remain incomplete under Roadmap 26.6.
