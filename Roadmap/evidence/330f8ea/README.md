# Complete configuration merge parity

Latest candidate `330f8ea7e9cafe7abd553101d93cbf091adf180a` is paired with native source `76a32cfdce552440b83b077135383600f0490ee0`. Their trees are `f95cc54480401e2888a6b26fafb1bec2b68d5438` and `735125a7244070eace868ce77cf84a7eab384130`. Pair inspection and the CPython 3.12 build receipt pass. Native artifact SHA-256: `0e674c40575f4c86d6cd2676ad233db585e4595e7f32af71c5807a867880276b`.

This pair completes Roadmap 03.5. Rust now handles the direct `merge_configs` tag and configurable merge paths and copies an initial callback list or manager. The earlier coordinate, tag, configurable, callback-combination, metadata and recursion-sentinel behaviors remain covered by the same native contract suite. The Python signatures and public exports remain unchanged.

## Results

- Native contract suite plus unchanged upstream `tests/test_utils.py`: **105 passed, 1 warning**. JUnit: [native and utilities](native-utils-cp312.xml).
- Full core suite without services on CPython 3.12.16: **3,524 passed, 43 skipped, 358 warnings**; all 58 snapshots passed. JUnit: [core no-service](core-no-service-cp312.xml).
- A separate process with `LANGGRAPH_DEFAULT_RECURSION_LIMIT=73` verified the injected sentinel is skipped and an explicit integer `73` still wins.
- Rust format, workspace tests (**3 passed**) and Clippy with warnings denied pass. Ruff check and Ruff format pass for both changed Python files.
- The paired native artifact and receipt are [native binary](native-cp312.so) and [build receipt](pair-build-cp312.json).

The implementation was advanced as one small native behavior per pair, then validated together on this final exact build. Other interpreters, service lanes, downstream packages, conformance, cross-platform and API identity gates still need current-pair evidence; full LangGraph parity remains incomplete.
