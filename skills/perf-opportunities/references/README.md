# Technique library

5463 distinct optimization techniques mined from the commit histories of 38 performance-critical open-source projects. When several projects shipped the same technique, it has one card whose "Seen in" line credits every project (1212 cross-project duplicates folded).

## Lenses (index/<lens>.md)

| Lens | Techniques | Covers |
|---|---|---|
| algorithms | 537 | Complexity fixes, container choice, hidden quadratics, indexing, hashing, search and sort. |
| laziness | 425 | Not doing work: deferral, dirty flags, early exit, skip-when-unchanged, compute on demand. |
| amortization | 123 | Batching, bulk operations, incremental work spread over time, growth policies. |
| caching | 212 | Memoization, result and object caches, invalidation, eviction, cache keys. |
| lookup-tables | 92 | Precomputed tables, decode tables, dispatch tables, table-driven logic. |
| branching-fast-paths | 127 | Fast paths for the common case, branch removal, specialisation, predictable control flow. |
| cpu-microopt | 392 | Instruction-level savings, inlining, code size, memory-level parallelism, prefetch, arithmetic tricks. |
| compiler-build | 218 | Compiler flags, LTO/PGO, attributes, templates, constant folding, helping the optimiser. |
| simd | 185 | Vectorisation, intrinsics, data-parallel kernels, runtime CPU dispatch. |
| memory-layout | 444 | Struct packing, cache locality, hot/cold splitting, compact encodings, indirection removal. |
| allocation | 407 | Avoiding heap traffic: pools, arenas, reuse, stack and inline storage, sizing. |
| concurrency | 466 | Threads, locks, lock-free and per-thread structures, contention, false sharing, NUMA/topology. |
| scheduling | 125 | Event scheduling, task queues, timers, pacing, latency and fairness. |
| io | 353 | File and device I/O: syscalls, buffering, async and vectored I/O, mmap, read-ahead. |
| networking | 217 | Sockets, protocol handling, connection reuse, buffering, TLS, kernel network features. |
| storage-engine | 192 | Persistence, logs, compaction, LSM trees, on-disk formats, filters, replication and recovery. |
| jit-interpreters | 290 | Interpreter dispatch, bytecode design, JIT/recompiler code generation, block caches. |
| gpu-rendering | 220 | Draw-call and state batching, texture and shader caches, pipelines, presentation, UI redraw. |
| query-planning | 61 | Cost-based choice of execution strategy, predicate handling, plan rewrites. |
| compression | 38 | Lightweight encodings, per-block codec choice, operating on encoded data, bit readers and writers, entropy coding. |
| batch-processing | 9 | Vectorised execution: batch-at-a-time loops, per-batch checks, typed arrays over boxed values. |
| platform | 109 | OS- and hardware-specific features, per-platform paths, power and mobile constraints. |
| observability | 162 | Cheap instrumentation, counters, profiling hooks, benchmarks that guard performance. |
| other | 59 | Techniques that fit no other lens. |

## Sources (cards/<prefix>.md)

| Project | Id prefix | Techniques |
|---|---|---|
| Aeron | aeron | 106 |
| ares | ares | 96 |
| CMSIS-DSP | cmsisdsp | 42 |
| curl | curl | 103 |
| Dolphin | dolphin | 334 |
| DuckDB | duckdb | 155 |
| DuckStation | duckstation | 341 |
| Envoy | envoy | 121 |
| Flycast | flycast | 142 |
| H2O | h2o | 92 |
| HAProxy | haproxy | 178 |
| jemalloc | jemalloc | 105 |
| Kafka | kafka | 130 |
| libuv | libuv | 70 |
| liquid-dsp | liquiddsp | 53 |
| melonDS | melonds | 168 |
| memcached | memcached | 95 |
| Mesen2 | mesen2 | 159 |
| mGBA | mgba | 230 |
| NATS | nats | 131 |
| Netty | netty | 121 |
| nginx | nginx | 149 |
| Opus | opus | 75 |
| PCSX2 | pcsx2 | 297 |
| Pebble | pebble | 113 |
| PostgreSQL | postgresql | 137 |
| PPSSPP | ppsspp | 288 |
| Redis | redis | 194 |
| RocksDB | rocksdb | 185 |
| Seastar | seastar | 118 |
| simdjson | simdjson | 80 |
| Snes9x | snes9x | 159 |
| SQLite | sqlite | 184 |
| TigerBeetle | tigerbeetle | 132 |
| Tokio | tokio | 88 |
| Varnish | varnish | 123 |
| VOLK | volk | 44 |
| zstd | zstd | 125 |
