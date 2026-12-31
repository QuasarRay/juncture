# Disposable service runner

Roadmap 00.9 adds `parity/resources.py` to the control checkout. It starts named, labeled Docker containers for the core/prebuilt, checkpoint Redis, checkpoint PostgreSQL and SDK service groups. It checks all requested loopback ports before contacting Docker, launches only the requested services, checks readiness, passes group-specific settings to one child command, and tears down its own containers after success, startup failure or a signal. `--cwd` selects the staged test directory.

The core, prebuilt, PostgreSQL checkpoint and SDK integration services place PostgreSQL's disposable data directory on tmpfs. This keeps test databases off the host filesystem and avoids retaining test state between runs.

The host has Docker Engine 29.10.2, but `docker compose` is unavailable. The runner uses Docker CLI `run --rm` with the images, environment, startup commands, ports and tmpfs settings from the pinned Compose files. It does not prune images, networks or containers outside its session.

## Verification

- `parity/tests/test_resources.py`: **3 passed**. The occupied-port case keeps a listening socket alive and proves the fake Docker executable was never called. The startup-failure case starts PostgreSQL, fails the second service, and verifies only the first session-owned container is stopped. The SIGTERM case verifies the wrapper terminates its child and stops its owned service.
- The earlier `parity/tests` run passed **148 tests** on CPython 3.11.18. On the exact pair `5a76179`, the expanded control harness now passes **157 tests** on CPython 3.12.16 with the pinned candidate root and native payload; this includes the strict full-suite JUnit comparator and an explicit native error-message contract. See the [current-pair control report](../parity-tests-5a76179-cp312.xml).
- Actual Redis group: `redis:7-alpine`, host port 16379. The child received `+PONG` for RESP `PING`; the wrapper exited 0.
- Actual PostgreSQL group: `pgvector/pgvector:pg16`, host port 15441. The child received PostgreSQL's startup authentication response; the wrapper exited 0. The test environment does not include psycopg, so this smoke check proves protocol readiness and does not claim a SQL query.
- A post-run `docker ps -a --filter name=juncture-parity-` check showed no remaining runner containers.

During the real service checks the host `/tmp` tmpfs was full, so Docker's `exec` health command could not create its runc process file. The runner's Redis RESP and PostgreSQL startup-protocol fallbacks over the published loopback ports reported readiness and allowed the tests to complete. The full service-backed core per-file matrix now passes on CPython 3.11–3.14 on both pinned sides; see [matrix evidence](../matrix/README.md#core-service-backed-unit-lane-on-cpython-311) and the [later interpreter sections](../matrix/README.md#core-service-backed-unit-lane-on-cpython-312). Other package and integration cells remain acceptance work.

Commands used for the real-service probes:

```bash
python parity/resources.py --group redis --port redis=16379 -- \
  python -c 'import socket; s=socket.create_connection(("127.0.0.1", 16379), timeout=2); s.sendall(b"*1\r\n$4\r\nPING\r\n"); assert s.recv(64) == b"+PONG\r\n"; s.close()'

python parity/resources.py --group checkpoint-postgres --postgres-version 16 \
  --port postgres=15441 -- python -c 'import os,socket,struct; from urllib.parse import urlsplit; u=urlsplit(os.environ["TEST_POSTGRES_URL"]); s=socket.create_connection((u.hostname,u.port),timeout=4); p=struct.pack("!I",196608)+b"user\0postgres\0database\0postgres\0client_encoding\0UTF8\0\0"; s.sendall(struct.pack("!I",len(p)+4)+p); assert s.recv(1)==b"R"; s.close()'
```
