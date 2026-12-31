# LangGraph core unit matrix · CPython 3.13 and 3.14 · pair `340afed`

Candidate `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b` and pinned LangGraph
`2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26` each ran the complete 68-file,
6,028-ID service-backed core unit inventory on CPython 3.13 and 3.14. Both
candidate/reference comparisons report identical inventory IDs, nodes,
terminal outcomes and source provenance, with no missing or extra files.

| Python | Side | IDs observed | Passed | Matching upstream skips | Comparison |
| --- | --- | ---: | ---: | ---: | --- |
| 3.13 | Candidate | 6,028 | 6,024 | 4 | [pass](clean/core-unit-api-compare-py313.json) |
| 3.13 | Reference | 6,028 | 6,024 | 4 | [pass](clean/core-unit-api-compare-py313.json) |
| 3.14 | Candidate | 6,028 | 6,024 | 4 | [pass](clean/core-unit-api-compare-py314.json) |
| 3.14 | Reference | 6,028 | 6,024 | 4 | [pass](clean/core-unit-api-compare-py314.json) |

The candidate core environments install the CPython-specific native wheel;
the reference environments install the pinned Python wheel. Candidate API
process snapshots show the paired native extension loaded, while reference
snapshots show no native mapping. On CPython 3.14, both local example API
fixtures ran under the corresponding CPython 3.13 environment because the
locked CPython 3.14 test environment does not include `click`, which the CLI
entry point needs. The actual candidate and reference test matrices still ran
under CPython 3.14 with their separate CPython 3.14 package environments.

## Receipts

- [CPython 3.13 candidate matrix and per-file artifacts](core-py313-full/candidate/)
- [CPython 3.13 reference matrix and per-file artifacts](core-py313-full/reference/)
- [CPython 3.14 candidate matrix and per-file artifacts](core-py314-full/candidate/)
- [CPython 3.14 reference matrix and per-file artifacts](core-py314-full/reference/)
- [Candidate CPython 3.13 native wheel](clean/core-wheel-candidate-cp313.json)
- [Candidate CPython 3.14 native wheel](clean/core-wheel-candidate-cp314.json)
- [Core matrix runner](run-core-matrix-interpreter.py)

These results close the current-pair core unit lanes for CPython 3.13 and 3.14.
The downstream unit, CLI template URL, SDK local API integration and product
callback lanes for these interpreters are recorded in
[package-matrices-py313-py314.md](package-matrices-py313-py314.md). CI workflow
and deployment checks, the other-interpreter supplemental SDK program matrix,
independent Rust-backed extended conformance and the incomplete native
repository projection remain open. S013/S014 have paired CPython 3.12 results
with the offline responder fixture.
