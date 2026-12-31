# Python SDK tests on the c5b18ec pair, CPython 3.12

## Exact input

- Candidate pair: `c5b18ecd875edbf79bda0ce05adbaea63f6718e9`
- Candidate tree: `8e0a907e30cc429761b5c9248ee17f3230f52b69`
- Native source/tree: `2f5fe717251aca10a15c6820cde2c799f2735359` / `3cfd6bb7c9c5aca80de701f925f01d4f85a641e7`
- CPython: 3.12.16
- The SDK test process loaded `libs/sdk-py` and `libs/langgraph` from the exact candidate tree. `JUNCTURE_NATIVE_LIBRARY` pointed to the CPython 3.12 c5 artifact whose [build receipt](pair-build-c5b18ec-cp312.json) verifies against the pair.

## SDK unit lane

The unchanged upstream `libs/sdk-py/tests` selection excluding its integration marker collected 766 items, selected all **711 unit IDs**, and deselected the **55 integration IDs**. All **711 passed**, with zero failures and one expected beta-API warning. The [JUnit report](sdk-unit-native-c5b18ec-cp312.xml) records the exact candidate path and per-test outcomes.

## SDK local API integration lane

The full unchanged integration selection ran against the candidate SDK source and candidate core source with the paired native artifact loaded. A local `langgraph-api==0.20.1` development service used the pinned SDK fixture and its four graphs: `agent`, `tools_agent`, `deep_agent` and `factory_agent`. All **55 integration IDs passed**, with zero failures or skips. The [JUnit report](sdk-integration-native-c5b18ec-cp312.xml) records the result.

Together, the two selected lanes pass all **766 SDK test IDs** on this exact pair and interpreter. The official licensed deployment workflow and supplemental reconnect programs remain separate open gates.
