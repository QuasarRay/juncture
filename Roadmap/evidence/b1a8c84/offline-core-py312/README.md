# Offline LangGraph core matrix · CPython 3.12 · `b1a8c84`

The exact candidate pair and pinned LangGraph reference each observed all **6,028 IDs across 68 files**. Both had **6,024 passed tests and four upstream skips**. Candidate/reference comparison found no file, inventory ID, node, terminal outcome, provenance, or offline-network differences. Both matrix receipts have status `pass`; neither side attempted a blocked external request.

Runs used the local API example, PostgreSQL 16 and Redis 7 on an internal-only Docker network, with the offline guard enabled. The native CPython 3.12 extension was built from the pair and verified as active in the candidate environment.

The first candidate attempt selected port 2041, while two unchanged remote graph tests target `localhost:2024`. Those two tests failed to connect. The matrix retained that failed attempt, then resumed at port 2024 and reran the failed file; the final candidate receipt passes with 67 earlier file receipts reused. The full reference matrix then passed on port 2024.

- [Candidate full matrix](candidate/artifacts/MATRIX-langgraph-candidate-py312-unit-420b88a6d8064b92a774dac1ec393e66.json)
- [Reference full matrix](reference/artifacts/MATRIX-langgraph-reference-py312-unit-fffea7f7570b40228dd126003f86439d.json)
- [Exact candidate/reference comparison](comparison.json)
- [Candidate API and layout projection](../identity-python.txt)
- [Native projection and remaining paths](../identity-native.txt)
