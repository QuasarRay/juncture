# Offline LangGraph core matrix · CPython 3.11 · `b1a8c84`

The current candidate passed the complete offline LangGraph core inventory: **6,028 IDs across 68 files**, with **6,024 passed tests and four upstream skips**, and no failures. The current-pair reference replay and exact comparison have not run yet, so this is candidate-only evidence.

The run used the local LangGraph API example, PostgreSQL 16 and Redis 7 on an internal-only Docker network. The offline guard was enabled and recorded no blocked external requests. The installed candidate package set was rebuilt from the current pair and verified before the run; the native CPython 3.11 extension was active.

- [Candidate full matrix](candidate/artifacts/MATRIX-langgraph-candidate-py311-unit-cf6c659d59324ef08258e86457e29179.json)
- [Candidate API and layout projection](../identity-python.txt)
- [Native projection and remaining paths](../identity-native.txt)

The paired CPython 3.12 candidate/reference run and exact comparison are recorded in [the CPython 3.12 evidence](../offline-core-py312/README.md).
