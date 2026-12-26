# M04 delta benchmark

Candidate `24ac63ef053792a1d5f285f1384807ae4992d7e9`; native input `5fe9b1a6c926e382b899cd93a12bd3683d647a50`. The direct benchmark ran with the CPython 3.12 candidate wheel, `JUNCTURE_NATIVE_LIBRARY` unset, and local pgvector/PostgreSQL 15 at the benchmark URI. It completed all ten in-memory and ten PostgreSQL scenarios.

| Storage | Scenario | Turns | Write per invoke (ms) | Read avg (ms) | Storage | Peak heap |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| InMemory | K=1, freq=50 | 100 | 1.8 | 3.29 | 59.6 KB | 217.9 KB |
| InMemory | K=1, freq=50 | 500 | 3.2 | 15.51 | 1.1 MB | 1.0 MB |
| InMemory | K=3, freq=50 uniform | 100 | 2.7 | 9.45 | 178.7 KB | 548.3 KB |
| InMemory | K=3, freq=50 uniform | 500 | 7.8 | 46.86 | 3.3 MB | 2.6 MB |
| InMemory | K=3, freq=mixed | 100 | 3.2 | 16.90 | 59.6 KB | 578.2 KB |
| InMemory | K=3, freq=mixed | 500 | 10.1 | 80.70 | 1.3 MB | 2.7 MB |
| InMemory | K=8, freq=50 uniform | 100 | 5.4 | 24.40 | 476.3 KB | 1.4 MB |
| InMemory | K=8, freq=50 uniform | 500 | 18.8 | 135.43 | 8.7 MB | 6.7 MB |
| InMemory | K=8, freq=mixed | 100 | 5.8 | 37.24 | 198.5 KB | 1.5 MB |
| InMemory | K=8, freq=mixed | 500 | 24.1 | 187.86 | 4.2 MB | 7.0 MB |
| PostgreSQL | K=1, freq=50 | 100 | 7.4 | 4.22 | 367.6 KB | 282.3 KB |
| PostgreSQL | K=1, freq=50 | 500 | 32.6 | 17.21 | 1.9 MB | 1.2 MB |
| PostgreSQL | K=3, freq=50 uniform | 100 | 12.6 | 10.97 | 556.6 KB | 689.5 KB |
| PostgreSQL | K=3, freq=50 uniform | 500 | 45.2 | 48.45 | 2.9 MB | 3.3 MB |
| PostgreSQL | K=3, freq=mixed | 100 | 12.1 | 25.93 | 546.6 KB | 1.0 MB |
| PostgreSQL | K=3, freq=mixed | 500 | 33.7 | 108.54 | 2.8 MB | 4.5 MB |
| PostgreSQL | K=8, freq=50 uniform | 100 | 20.6 | 26.81 | 1.0 MB | 1.7 MB |
| PostgreSQL | K=8, freq=50 uniform | 500 | 64.4 | 137.35 | 5.3 MB | 8.3 MB |
| PostgreSQL | K=8, freq=mixed | 100 | 23.4 | 61.53 | 992.3 KB | 2.5 MB |
| PostgreSQL | K=8, freq=mixed | 500 | 83.6 | 255.18 | 5.1 MB | 10.6 MB |

These are local measurements, not comparable performance baselines from a controlled host. The benchmark pytest item remains marked for manual execution and was skipped in the regular core run.
