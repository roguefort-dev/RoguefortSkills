# Technique library

5518 distinct optimization techniques mined from the commit histories of 39 performance-critical open-source projects. When several projects shipped the same technique, it has one card whose "Seen in" line credits every project (1458 cross-project duplicates folded).

## Lenses (index/<lens>.md)

| Lens | Techniques | Covers |
|---|---|---|
| algorithms | 507 | Complexity fixes, container choice, hidden quadratics, indexing, hashing, search and sort. |
| laziness | 382 | Not doing work: deferral, dirty flags, early exit, skip-when-unchanged, compute on demand. |
| amortization | 122 | Batching, bulk operations, incremental work spread over time, growth policies. |
| caching | 213 | Memoization, result and object caches, invalidation, eviction, cache keys. |
| lookup-tables | 97 | Precomputed tables, decode tables, dispatch tables, table-driven logic. |
| branching-fast-paths | 134 | Fast paths for the common case, branch removal, specialisation, predictable control flow. |
| cpu-microopt | 425 | Instruction-level savings, inlining, code size, memory-level parallelism, prefetch, arithmetic tricks. |
| compiler-build | 228 | Compiler flags, LTO/PGO, attributes, templates, constant folding, helping the optimiser. |
| simd | 212 | Vectorisation, intrinsics, data-parallel kernels, runtime CPU dispatch. |
| memory-layout | 427 | Struct packing, cache locality, hot/cold splitting, compact encodings, indirection removal. |
| allocation | 393 | Avoiding heap traffic: pools, arenas, reuse, stack and inline storage, sizing. |
| concurrency | 476 | Threads, locks, lock-free and per-thread structures, contention, false sharing, NUMA/topology. |
| scheduling | 134 | Event scheduling, task queues, timers, pacing, latency and fairness. |
| io | 357 | File and device I/O: syscalls, buffering, async and vectored I/O, mmap, read-ahead. |
| networking | 220 | Sockets, protocol handling, connection reuse, buffering, TLS, kernel network features. |
| storage-engine | 192 | Persistence, logs, compaction, LSM trees, on-disk formats, filters, replication and recovery. |
| jit-interpreters | 290 | Interpreter dispatch, bytecode design, JIT/recompiler code generation, block caches. |
| gpu-rendering | 232 | Draw-call and state batching, texture and shader caches, pipelines, presentation, UI redraw. |
| query-planning | 61 | Cost-based choice of execution strategy, predicate handling, plan rewrites. |
| compression | 53 | Lightweight encodings, per-block codec choice, operating on encoded data, bit readers and writers, entropy coding. |
| signal-processing | 16 | Transforms, filters, resampling and other numeric kernels over samples and pixels. |
| batch-processing | 9 | Vectorised execution: batch-at-a-time loops, per-batch checks, typed arrays over boxed values. |
| platform | 114 | OS- and hardware-specific features, per-platform paths, power and mobile constraints. |
| observability | 165 | Cheap instrumentation, counters, profiling hooks, benchmarks that guard performance. |
| other | 59 | Techniques that fit no other lens. |

## Sources (cards/<prefix>.md)

| Project | Id prefix | Techniques |
|---|---|---|
| Aeron | aeron | 105 |
| ares | ares | 95 |
| CMSIS-DSP | cmsisdsp | 42 |
| curl | curl | 101 |
| Dolphin | dolphin | 313 |
| DuckDB | duckdb | 152 |
| DuckStation | duckstation | 320 |
| Envoy | envoy | 121 |
| FFmpeg | ffmpeg | 214 |
| Flycast | flycast | 142 |
| H2O | h2o | 91 |
| HAProxy | haproxy | 176 |
| jemalloc | jemalloc | 105 |
| Kafka | kafka | 129 |
| libuv | libuv | 70 |
| liquid-dsp | liquiddsp | 53 |
| melonDS | melonds | 158 |
| memcached | memcached | 93 |
| Mesen2 | mesen2 | 145 |
| mGBA | mgba | 208 |
| NATS | nats | 130 |
| Netty | netty | 121 |
| nginx | nginx | 148 |
| Opus | opus | 75 |
| PCSX2 | pcsx2 | 284 |
| Pebble | pebble | 113 |
| PostgreSQL | postgresql | 137 |
| PPSSPP | ppsspp | 272 |
| Redis | redis | 191 |
| RocksDB | rocksdb | 182 |
| Seastar | seastar | 117 |
| simdjson | simdjson | 79 |
| Snes9x | snes9x | 145 |
| SQLite | sqlite | 182 |
| TigerBeetle | tigerbeetle | 130 |
| Tokio | tokio | 88 |
| Varnish | varnish | 122 |
| VOLK | volk | 44 |
| zstd | zstd | 125 |
