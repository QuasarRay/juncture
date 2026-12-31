# P1767 environment setup diagnostics

These earlier runner attempts occurred before the candidate core test environment had its full same-side wheel set. They correctly failed at collection as imports for the separately packaged checkpoint, SQLite, PostgreSQL or SDK modules became visible. The final environment includes all five verified distributions recorded in [`../README.md`](../README.md) and [`../../side-wheels/install-cp311.json`](../../side-wheels/install-cp311.json). Only the pass receipt in the parent directory is used for P1767 acceptance.
