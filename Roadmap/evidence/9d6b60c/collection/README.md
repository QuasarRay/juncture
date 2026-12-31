# Pinned reference collection

`Roadmap/collect.py` collected the unchanged reference checkout at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26` with its frozen library locks. The capture records test node IDs, markers and parameter names for all eight libraries on every supported CPython version. It does not execute test bodies.

`Roadmap/guide.py compare Roadmap/evidence/9d6b60c/collection` reports identical node IDs, markers and parameter names across CPython 3.11, 3.12, 3.13 and 3.14. Counts are 8,976, 8,976, 8,976 and 8,974 items respectively. The CPython 3.14 prebuilt selection contains 459 items because the pinned inventory records two interpreter-specific exclusions.

| Library | 3.11 | 3.12 | 3.13 | 3.14 |
| --- | ---: | ---: | ---: | ---: |
| `langgraph` | 6,028 | 6,028 | 6,028 | 6,028 |
| `checkpoint` | 303 | 303 | 303 | 303 |
| `checkpoint-conformance` | 1 | 1 | 1 | 1 |
| `checkpoint-sqlite` | 197 | 197 | 197 | 197 |
| `checkpoint-postgres` | 436 | 436 | 436 | 436 |
| `prebuilt` | 461 | 461 | 461 | 459 |
| `sdk-py` | 766 | 766 | 766 | 766 |
| `cli` | 784 | 784 | 784 | 784 |
| **Total** | **8,976** | **8,976** | **8,976** | **8,974** |

Each version directory contains the per-library JSON collection and its collection log. This is reference-ledger evidence; candidate execution remains governed by the separate per-file matrix receipts.
