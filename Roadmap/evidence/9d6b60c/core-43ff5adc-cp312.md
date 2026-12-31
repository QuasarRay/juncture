# Core suite run: pair `43ff5ad`, CPython 3.12.16

## Exact input

- Pair commit: `43ff5adc97059e1cc21f85452c5505ce2ae7d5e5`
- Candidate source/tree: `e7249231affb1ac5c4eed5accc170b0b24855309` / `28a99093add52e5c4a3138e6b1974af042ed1c59`
- Native source/tree: `8976b406edceb6cceacdb80e1162057d94623bc2` / `b48ca39a86ebaf76d7789ae79d818dc054d04071`
- Native extension SHA-256: `72731a732a63311eb943c901708397f4922abdd5d7f252d9c15f50c3751499d8`
- The build receipt verifies against the pair objects: [receipt](pair-build-43ff5adc-cp312.json).
- Static candidate API and layout comparison: **0 differences**. Native projection: **155 required paths missing, no extra paths, and one workspace membership mismatch**.

## Checks

The focused `test_interruption.py -k invalid_resume` selection passed **15 tests** with 30 deselected. The native runtime smoke check confirmed that the paired extension method is loaded through the existing import path and preserves the exact Python `True` identity check. See [focused JUnit report](test-interruption-native-43ff5-cp312.xml).

The complete no-service `libs/langgraph/tests` run used the clean locked CPython 3.12.16 environment, candidate worktree at the recorded commit, exact paired extension, four pytest workers, `NO_DOCKER=true` and `LANGGRAPH_TEST_FAST=0`:

- **3,524 passed**
- **43 skipped**
- **0 failed**
- **58 snapshots passed**

See [full JUnit report](test-langgraph-core-nodocker-native-cp312-43ff5.xml). The skipped cases are the no-service selection’s upstream service/manual/type-check exclusions; this run does not cover service-backed tests, downstream package suites or other interpreters.
