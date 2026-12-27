# Roadmap 05.1–06.3 evidence

Pinned upstream: LangGraph 1.3.6 at `2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26`.

## Exact source pair

- Candidate pair: `76ba94590d56512edd65440aae468078aa216118`
- Candidate source: `3159ed41a4495ed47724b0f92386c9fbe18c57f3`
- Native source: `f06c0c94afb644cf5da4b6874551b206a643ba3d`
- Candidate tree: `a42b10182cd865680b602954dfabea5c56dd2798`
- Native tree: `024cce8dbf9797e0d09bc27a516a3b38f3a2bbd5`
- CPython: 3.12.16
- Artifact SHA-256: `952cf40de71b54650d9f726a0bcef9d62f23b70965c57b954356315e03ee2deb`

## Results

- The unchanged upstream `tests/test_memory.py` module passes **27 tests** on pinned upstream and **27 tests** on the candidate native build. Reports: [upstream](test-memory-upstream-cp312.xml), [candidate](test-memory-cp312.xml).
- The [checkpoint record contract](checkpoint-record-contract.py) passes on pinned upstream, candidate Python fallback, and candidate native. It verifies the `Checkpoint` annotations and `CheckpointTuple` fields, empty and populated typed-serde round-trips, absent versus empty `pending_sends` and `updated_channels`, nested copy behavior, and metadata/namespace/parent/pending-write fields.
- The Rust projection preserves the upstream shallow-copy contract: it copies channel maps, each `versions_seen` map, and `pending_sends`; it carries `updated_channels` through unchanged; and absent optional values become an empty pending-send list and `None` only during `copy_checkpoint`.
- The [saver signature contract](checkpoint-saver-signature-contract.py) verifies the exact `put`, `put_writes`, `aput`, and `aput_writes` parameters on both `BaseCheckpointSaver` and `InMemorySaver`. It checks required `new_versions`, the `task_path=""` default, the existing legacy call, and explicit task-path persistence through sync and async methods on upstream, fallback, and native runs. The copied upstream implementation already has these exact methods, so no public signature change was needed.
- The [memory checkpoint tuple contract](memory-checkpoint-tuple-contract.py) passes on pinned upstream, candidate Python fallback, and candidate native. It verifies derived configs, explicit and latest reads, same-ID retry replacement, parent links, namespace isolation, and async reads. The test also confirms that `copy_checkpoint` loaded the native projection on the native run.
- The [incremental memory put contract](memory-incremental-put-contract.py) passes on pinned upstream, candidate Python fallback, and candidate native. It checks reuse of an unchanged channel blob, adding and removing channels, versions-seen persistence, saved older-record isolation after later writes and caller mutation, and metadata merge, precedence, filtering and NUL removal.
- The [pending writes contract](memory-pending-writes-contract.py) passes on pinned upstream, candidate Python fallback, and candidate native. It checks path/task/index ordering, first-write retention for ordinary retry indices, replacement at reserved indices, consistency between `get_tuple` and `list`, and synchronous/asynchronous base fallback history reconstruction with target writes excluded.
- The [memory list contract](memory-list-contract.py) passes on pinned upstream, candidate Python fallback, and candidate native. With checkpoint timestamps intentionally reversed from ID order, it verifies descending ID order, global listing across threads/namespaces, `before` exclusion, metadata filtering before pagination, limit handling, and async listing.
- The [thread deletion contract](memory-delete-thread-contract.py) passes on pinned upstream, candidate Python fallback, and candidate native. It removes populated and lazily created namespaces plus writes, blobs and transcript records for one thread; preserves another thread's checkpoint values and writes; checks tuple-key layout; and repeats deletion safely.
- The [async lifecycle contract](memory-async-lifecycle-contract.py) passes on pinned upstream, candidate Python fallback, and candidate native. It verifies `MemorySaver` alias identity, sync/async iteration and subclass dispatch, persistent sync/async context managers, exact async save exception propagation, and iterator cleanup after cancellation.
- The [SQLite setup contract](sqlite-setup-contract.py) passes on CPython 3.12 against pinned upstream, candidate Python fallback, and candidate native. It checks the fresh checkpoint/write table columns and primary keys, the non-null empty-default `task_path`, repeated setup as a schema no-op, and preservation of existing checkpoint and write rows. The unchanged `test_writes_task_path_migration.py` also passes **8 tests** on pinned upstream and native candidate; reports: [upstream](test-writes-task-path-migration-upstream-cp312.xml), [candidate](test-writes-task-path-migration-cp312.xml).
- The [SQLite migration contract](sqlite-task-path-migration-contract.py) passes on CPython 3.12 against pinned upstream, candidate Python fallback, and candidate native. It holds a competing writer lock to force setup to fail, confirms no partial schema or row change, retries the migration after releasing the lock, checks the legacy row's empty default, verifies a second setup does not change the schema, and round-trips quote-heavy bound SQL values and task paths.
- The [SQLite checkpoint round-trip contract](sqlite-checkpoint-roundtrip-contract.py) passes on CPython 3.12 against pinned upstream, candidate Python fallback, and candidate native. It uses a caller-owned connection, checks explicit-ID and head reads across namespaces, and verifies byte payloads, metadata, pending writes and parent links after closing and reopening a file database. The unchanged `test_sqlite.py` passes **9 tests** on pinned upstream and native candidate; reports: [upstream](test-sqlite-upstream-cp312.xml), [candidate](test-sqlite-cp312.xml).
- Rust workspace tests pass (**11 tests**); Rust formatting, Clippy with warnings denied, and Ruff pass. Pair inspection and the CPython 3.12 build receipt verify the exact pair.
- The paired artifact and receipt are [native binary](native-cp312.so) and [build receipt](native-cp312.json).
