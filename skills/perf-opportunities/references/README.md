# Technique library

5809 distinct optimization techniques mined from the commit histories of 49 performance-critical open-source projects. When several projects shipped the same technique, it has one card whose "Seen in" line credits every project (1707 cross-project duplicates folded).

## Lenses (index/<lens>.md)

| Lens | Techniques | Covers |
|---|---|---|
| algorithms | 550 | Complexity fixes, container choice, hidden quadratics, indexing, hashing, search and sort. |
| laziness | 397 | Not doing work: deferral, dirty flags, early exit, skip-when-unchanged, compute on demand. |
| amortization | 131 | Batching, bulk operations, incremental work spread over time, growth policies. |
| caching | 230 | Memoization, result and object caches, invalidation, eviction, cache keys. |
| lookup-tables | 105 | Precomputed tables, decode tables, dispatch tables, table-driven logic. |
| branching-fast-paths | 158 | Fast paths for the common case, branch removal, specialisation, predictable control flow. |
| cpu-microopt | 474 | Instruction-level savings, inlining, code size, memory-level parallelism, prefetch, arithmetic tricks. |
| compiler-build | 244 | Compiler flags, LTO/PGO, attributes, templates, constant folding, helping the optimiser. |
| simd | 231 | Vectorisation, intrinsics, data-parallel kernels, runtime CPU dispatch. |
| memory-layout | 458 | Struct packing, cache locality, hot/cold splitting, compact encodings, indirection removal. |
| allocation | 401 | Avoiding heap traffic: pools, arenas, reuse, stack and inline storage, sizing. |
| concurrency | 473 | Threads, locks, lock-free and per-thread structures, contention, false sharing, NUMA/topology. |
| scheduling | 144 | Event scheduling, task queues, timers, pacing, latency and fairness. |
| io | 330 | File and device I/O: syscalls, buffering, async and vectored I/O, mmap, read-ahead. |
| networking | 215 | Sockets, protocol handling, connection reuse, buffering, TLS, kernel network features. |
| storage-engine | 189 | Persistence, logs, compaction, LSM trees, on-disk formats, filters, replication and recovery. |
| jit-interpreters | 290 | Interpreter dispatch, bytecode design, JIT/recompiler code generation, block caches. |
| gpu-rendering | 289 | Draw-call and state batching, texture and shader caches, pipelines, presentation, UI redraw. |
| query-planning | 61 | Cost-based choice of execution strategy, predicate handling, plan rewrites. |
| compression | 57 | Lightweight encodings, per-block codec choice, operating on encoded data, bit readers and writers, entropy coding. |
| signal-processing | 24 | Transforms, filters, resampling and other numeric kernels over samples and pixels. |
| batch-processing | 9 | Vectorised execution: batch-at-a-time loops, per-batch checks, typed arrays over boxed values. |
| platform | 119 | OS- and hardware-specific features, per-platform paths, power and mobile constraints. |
| observability | 171 | Cheap instrumentation, counters, profiling hooks, benchmarks that guard performance. |
| other | 59 | Techniques that fit no other lens. |

## Sources (cards/<prefix>.md)

| Project | Id prefix | Techniques |
|---|---|---|
| Aeron | aeron | 104 |
| ares | ares | 93 |
| CMSIS-DSP | cmsisdsp | 42 |
| curl | curl | 101 |
| Dolphin | dolphin | 308 |
| DuckDB | duckdb | 151 |
| DuckStation | duckstation | 313 |
| Envoy | envoy | 120 |
| FastNoiseLite | fnl | 9 |
| FFmpeg | ffmpeg | 214 |
| FFTW | fftw | 33 |
| FidelityFX | ffx | 41 |
| Filament | filament | 97 |
| Flycast | flycast | 142 |
| H2O | h2o | 91 |
| HAProxy | haproxy | 173 |
| jemalloc | jemalloc | 105 |
| Kafka | kafka | 127 |
| KFR | kfr | 40 |
| libuv | libuv | 70 |
| liquid-dsp | liquiddsp | 53 |
| LZ4 | lz4 | 38 |
| melonDS | melonds | 155 |
| memcached | memcached | 93 |
| Mesen2 | mesen2 | 143 |
| mGBA | mgba | 195 |
| mimalloc | mimalloc | 39 |
| NATS | nats | 130 |
| Netty | netty | 121 |
| nginx | nginx | 146 |
| Opus | opus | 75 |
| PCSX2 | pcsx2 | 275 |
| Pebble | pebble | 113 |
| PFFFT | pffft | 20 |
| PostgreSQL | postgresql | 137 |
| PPSSPP | ppsspp | 267 |
| Redis | redis | 187 |
| RocksDB | rocksdb | 182 |
| Seastar | seastar | 115 |
| simdjson | simdjson | 79 |
| Snes9x | snes9x | 143 |
| SQLite | sqlite | 182 |
| TigerBeetle | tigerbeetle | 130 |
| Tokio | tokio | 88 |
| Varnish | varnish | 122 |
| VOLK | volk | 44 |
| webgl-noise | wgn | 13 |
| xxHash | xxhash | 25 |
| zstd | zstd | 125 |
