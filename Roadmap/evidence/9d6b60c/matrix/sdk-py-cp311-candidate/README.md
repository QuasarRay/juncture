# Superseded SDK matrix setup attempt

This matrix attempt used the core test environment at `/home/astral/.cache/juncture-test-envs/roadmap-00_3-candidate-langgraph-cp311`. The pinned SDK tests require the SDK dev group's `pytest-asyncio` plugin, but the core environment does not install it. With strict configuration, every file stopped before test execution on `Unknown config option: asyncio_mode`.

The [matrix summary](MATRIX-sdk-py-candidate-py311-unit-86fc1b2bc35d4799b60818677c370da2.json) records 711 expected IDs, 500 collection events and zero passing files. These are setup diagnostics, not acceptance results. The completed run uses the isolated SDK environment and is indexed in [matrix evidence](../README.md).
