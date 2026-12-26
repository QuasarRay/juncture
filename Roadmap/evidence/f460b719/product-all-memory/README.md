# Product all-memory comparison

The new `--all` alias was run on the exact candidate and pinned LangGraph source trees with CPython 3.12.16 and the memory saver. The candidate and oracle each emitted all 120 expected callbacks across the ten capability families. The comparator verified the pinned oracle revision, current source identities, module ownership, capability report, callback events and exact C inventory.

| Side | Report |
| --- | --- |
| Candidate | [candidate.json](candidate.json) |
| Pinned LangGraph | [oracle.json](oracle.json) |
| Comparison | [comparison.json](comparison.json) |

This verifies the memory product profile only. SQLite and PostgreSQL all-profile runs remain separately tracked.
