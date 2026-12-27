# Original checkpoint conformance wrappers · pair 76ba945

Ran the unchanged pytest wrappers from the candidate worktree with its matching native artifact selected. Every XML report contains one selected test, zero failures and zero errors.

| CPython | P0304 memory validator | P0783 SQLite delta | P0434 PostgreSQL 15.20 | P0434 PostgreSQL 16.16 |
| --- | --- | --- | --- | --- |
| 3.11.18 | [JUnit](memory-py311.xml) | [JUnit](sqlite-py311.xml) | [JUnit](postgres-py311.xml) | [JUnit](postgres16-py311.xml) |
| 3.12.16 | [JUnit](memory-py312.xml) | [JUnit](sqlite-py312.xml) | [JUnit](postgres-py312.xml) | [JUnit](postgres16-py312.xml) |
| 3.13.18 | [JUnit](memory-py313.xml) | [JUnit](sqlite-py313.xml) | [JUnit](postgres-py313.xml) | [JUnit](postgres16-py313.xml) |
| 3.14.10 | [JUnit](memory-py314.xml) | [JUnit](sqlite-py314.xml) | [JUnit](postgres-py314.xml) | [JUnit](postgres16-py314.xml) |

P0304 runs the complete memory `validate()` suite. P0783 and P0434 run the original SQL wrappers, each selecting all ten `delta_channel_history` cases. The PostgreSQL wrappers ran against fresh disposable PostgreSQL 15.20 and 16.16 containers on port 5441.

These wrapper results accompany the [343-callback product conformance matrix](../README.md). Together, the full product profiles verify the 59 required base cases on each complete adapter and the selected optional product cases. The separate extended Rust-backed fixture remains open.
