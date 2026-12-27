# Exact pair identity audit

Pinned reference: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

The paired candidate commit is `f75340d09fea0beceab7646942b74dc01fed896e`, with tree `cefc3b9e16cec9ef7a37b9ab01f2770e9156379c`. Its candidate source commit is `c8486571f2ecc1ee239fc607f11a59cbf58c108c`. The second parent and `Native-Source` trailer both identify native commit `f06c0c94afb644cf5da4b6874551b206a643ba3d`, tree `024cce8dbf9797e0d09bc27a516a3b38f3a2bbd5`.

`identity.py --rev f75340d09fea0beceab7646942b74dc01fed896e --paired` found **zero Python declaration differences** and **901 native projection differences**. The native projection requires 199 paths: 190 Rust module projections, seven library manifests, the workspace manifest and the lockfile. The recorded differences are 183 missing native paths, 717 extra native paths and one workspace-membership mismatch. The full per-path diagnostic is in [identity-audit.tsv](identity-audit.tsv); the command summary is in [identity-audit-summary.txt](identity-audit-summary.txt).

The Python API comparison passes. The native tree and workspace-layout gate remains open under Roadmap 26.6. This audit does not claim complete repository or runtime parity.
