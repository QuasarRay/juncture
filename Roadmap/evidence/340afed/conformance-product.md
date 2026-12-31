# Product checkpoint conformance · exact pair 340afed

Candidate pair `340afed07e1b7e40544f5cfdf6a2e02ecd50a39b`; pinned LangGraph `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`. Candidate and reference ran in separate, role-specific processes with module-origin checks. Each report used the full unmodified `product` validator.

CPython 3.11.18 has the same 343 callback total; see [its report and comparison index](clean/conformance-callbacks-py311/README.md). The table below is CPython 3.12.16.

| Backend | Product callback events | Passed | Failed | Skipped | Comparison |
| --- | ---: | ---: | ---: | ---: | --- |
| Memory | 120 | 120 | 0 | 3 | [compare](clean/conformance-callbacks/compare-memory.json) |
| SQLite | 69 | 69 | 0 | 4 | [compare](clean/conformance-callbacks/compare-sqlite.json) |
| PostgreSQL 15.20 | 77 | 77 | 0 | 3 | [compare](clean/conformance-callbacks/compare-postgres15.json) |
| PostgreSQL 16.16 | 77 | 77 | 0 | 3 | [compare](clean/conformance-callbacks/compare-postgres16.json) |
| **Total** | **343** | **343** | **0** | **13** | **All four pairs match** |

Every comparison reconciles the exact callback count, capability detection, event order and normalized module paths against the pinned reference. The skip counts are capabilities absent from the original product interface and match the reference. Candidate and oracle JSON reports, including event payloads, are indexed in [the evidence directory](clean/conformance-callbacks/README.md).

Across CPython 3.11.18 and 3.12.16, all 686 candidate product callbacks pass with zero failures, and the same callback sequences and capability decisions reconcile against the pinned reference. The per-run skipped capabilities are matching product absences. These results do not establish that each product callback enters Rust; the independent Rust-backed extended fixture remains open.

## CPython 3.13.18 and 3.14.10

Both newer interpreter matrices also complete all four backend profiles. Each side reports 343 callbacks: memory 120, SQLite 69, PostgreSQL 15 77, and PostgreSQL 16 77. All callbacks pass, and the exact callback, capability, event, and normalized source-path comparisons pass. See the [3.13 comparison set](clean/conformance-comparisons-cp313.json) and [3.14 comparison set](clean/conformance-comparisons-cp314.json), with per-profile reports in `conformance-callbacks-py313/` and `conformance-callbacks-py314/`.

Product callback conformance is now covered on CPython 3.11–3.14 for this pair. The independent Rust-backed extended fixture remains open.

## Offline runner guard check

The conformance runner now blocks non-loopback sockets and records blocked and
simulated requests in each report. A fresh memory product-profile run passed
all 120 callbacks per side under that guard; the comparison has no capability,
event-order, source-path or callback differences. This checks the runner's
offline boundary. It does not replace the four-interpreter service matrices or
close the separate extended fixture.

- [Candidate report](conformance-product-guard-candidate.json)
- [Reference report](conformance-product-guard-reference.json)
- [120-callback comparison](conformance-product-guard-compare.json)
