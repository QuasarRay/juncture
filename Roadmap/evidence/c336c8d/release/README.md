# Candidate release-wheel checks

Pinned pair: `c336c8dbd3008e124ef0ccc0fe93d92fce177b7e`.

The [artifact receipt](../release-artifacts-cp311.json) records eight candidate
wheels and eight source distributions built on Linux CPython 3.11. The builder
checks wheel metadata, every `RECORD` digest and source archive manifests. The
release setup runner installs the candidate wheels in fresh per-package test
environments and records import origins before and after the test dependency
sync. See [`build_release_artifacts.py`](../build_release_artifacts.py) and
[`parity/release.py`](../../../../parity/release.py).

## R001–R008 results

| ID | Distribution | Test result | Setup receipt |
| --- | --- | --- | --- |
| R001 | `langgraph` | Candidate service suite: 6,024 passed, 4 skipped, 6,028 IDs. The paired release comparison is open because candidate and reference resolved different dependency sets, including `langsmith==0.18.4` and `0.18.3`; the reference run has 21 assertion failures. | [setup](release-langgraph-candidate-cp11-9ff07870.json), [candidate JUnit](core-candidate-cp311.xml), [reference JUnit](core-reference-cp311.xml) |
| R002 | `langgraph-checkpoint` | 303/303 IDs pass. The setup uses the pinned `dev` group, which includes `pycryptodome` required by the encrypted serializer tests. | [setup](release-checkpoint-candidate-cp11-8d77f3c2.json), [matrix](matrix-release/MATRIX-checkpoint-candidate-py311-unit-f85f87d8948a436ba5d971e626448828.json) |
| R003 | `langgraph-checkpoint-conformance` | 1/1 ID passes. | [setup](release-checkpoint-conformance-candidate-cp11-221189cc.json), [matrix](matrix-release/MATRIX-checkpoint-conformance-candidate-py311-unit-7cfab2a67f8f40fe93e6ea1d8eac3e2e.json) |
| R004 | `langgraph-checkpoint-sqlite` | 197/197 IDs pass. | [setup](release-checkpoint-sqlite-candidate-cp11-4ecde105.json), [matrix](matrix-release/MATRIX-checkpoint-sqlite-candidate-py311-unit-97ae5c3c2a2f434fa97392124ba66daa.json) |
| R005 | `langgraph-checkpoint-postgres` | 436/436 IDs pass against PostgreSQL 15 and 436/436 against PostgreSQL 16. The pre-test base import is blocked because this host has no system `libpq` and the base install does not include psycopg's binary extra. The test-group import and wheel-origin check pass with a matching psycopg pair. | [setup](release-checkpoint-postgres-candidate-cp11-d6424776.json), [PostgreSQL 15 matrix](matrix-release/MATRIX-checkpoint-postgres-candidate-py311-unit-1910e9430f2c4070909dd6723a189527.json), [PostgreSQL 16 matrix](matrix-release/MATRIX-checkpoint-postgres-candidate-py311-unit-ec397f412f9547cda14479a8e59e690c.json) |
| R006 | `langgraph-prebuilt` | 461/461 IDs pass with Redis and PostgreSQL services. | [setup](release-prebuilt-candidate-cp11-d430591f.json), [matrix](matrix-release/MATRIX-prebuilt-candidate-py311-unit-835cc643f42e4653a4180c390f32ef40.json) |
| R007 | `langgraph-sdk` | 711/711 unit IDs pass across 44 files. The 55 remote API integration IDs are collected but skip under their upstream credential guards in this environment. The separate local API integration matrix passes 55/55 IDs on each supported interpreter; see the [main evidence index](../README.md#candidate-release-artifacts-and-wheel-suites). | [setup](release-sdk-py-candidate-cp11-f78ff665.json), [unit matrix](matrix-release/MATRIX-sdk-py-candidate-py311-unit-6e73eea92ff6437889bdb924d436cfb9.json), [remote integration inventory](matrix-release/MATRIX-sdk-py-candidate-py311-integration-02f378fc810c4f8c90c640f3841ab5c1.json) |
| R008 | `langgraph-cli` | 784/784 IDs pass across 17 files with the version-only Compose shim. This does not start a Compose deployment. | [setup](release-cli-candidate-cp11-325320cc.json), [matrix](matrix-release/MATRIX-cli-candidate-py311-unit-7e3b2ce0c3b54862b641da8fe40f4bd3.json) |

Post-suite origin checks pass for all eight environments: [core](release-post-test-origin-langgraph-candidate-cp11-0db2e9a8.json), [checkpoint](release-post-test-origin-checkpoint-candidate-cp11-dfcf0c1e.json), [conformance](release-post-test-origin-checkpoint-conformance-candidate-cp11-f80e32c2.json), [SQLite](release-post-test-origin-checkpoint-sqlite-candidate-cp11-66fd5eb8.json), [PostgreSQL](release-post-test-origin-checkpoint-postgres-candidate-cp11-ca7ac02a.json), [prebuilt](release-post-test-origin-prebuilt-candidate-cp11-90babf58.json), [SDK](release-post-test-origin-sdk-py-candidate-cp11-229614bf.json) and [CLI](release-post-test-origin-cli-candidate-cp11-0a502a9e.json).

The first candidate checkpoint release environment omitted `pycryptodome`,
because it selected only the `test` group. The failed run is retained in the
artifact directory. The corrected `dev`-group run above passes all 303 IDs.
The first prebuilt environment split psycopg and psycopg-binary versions during
test dependency installation; it also remains as a failed diagnostic receipt.
The release installer now keeps lock-selected compatible transitive versions,
and the fresh prebuilt environment passes all 461 IDs. The post-suite origin
checks confirm that running the matrix did not replace any candidate wheel.

## Remaining release limits

- R001 needs a reference wheel run with the candidate's resolved dependency
  set before this extra release-wheel comparison can close.
- R005's base import was not runnable without system `libpq`; its test-extra
  import and both database-version suites pass.
- R007's remote integration lane needs the configured licensed API endpoint
  and credentials. The local API lane is covered separately.
- These artifacts and tests cover Linux CPython 3.11. Other OS and Python wheel
  tags, source-install behavior, licensed deployment and actual Compose startup
  remain separate gates.
- The native repository projection remains incomplete: 149 required paths and
  one workspace-membership change remain in the full 199-path audit.
