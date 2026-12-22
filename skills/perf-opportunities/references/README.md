# Technique library

5784 distinct optimization techniques mined from the commit histories of 52 performance-critical open-source projects. When several projects shipped the same technique, it has one card whose "Seen in" line credits every project (1920 cross-project duplicates folded).

## Lenses (index/<lens>.md)

| Lens | Techniques | Covers |
|---|---|---|
| algorithms | 574 | Complexity fixes, container choice, hidden quadratics, indexing, hashing, search and sort. |
| laziness | 404 | Not doing work: deferral, dirty flags, early exit, skip-when-unchanged, compute on demand. |
| amortization | 134 | Batching, bulk operations, incremental work spread over time, growth policies. |
| caching | 235 | Memoization, result and object caches, invalidation, eviction, cache keys. |
| lookup-tables | 105 | Precomputed tables, decode tables, dispatch tables, table-driven logic. |
| branching-fast-paths | 168 | Fast paths for the common case, branch removal, specialisation, predictable control flow. |
| cpu-microopt | 482 | Instruction-level savings, inlining, code size, memory-level parallelism, prefetch, arithmetic tricks. |
| compiler-build | 216 | Compiler flags, LTO/PGO, attributes, templates, constant folding, helping the optimiser. |
| simd | 245 | Vectorisation, intrinsics, data-parallel kernels, runtime CPU dispatch. |
| memory-layout | 466 | Struct packing, cache locality, hot/cold splitting, compact encodings, indirection removal. |
| allocation | 406 | Avoiding heap traffic: pools, arenas, reuse, stack and inline storage, sizing. |
| concurrency | 479 | Threads, locks, lock-free and per-thread structures, contention, false sharing, NUMA/topology. |
| scheduling | 153 | Event scheduling, task queues, timers, pacing, latency and fairness. |
| io | 335 | File and device I/O: syscalls, buffering, async and vectored I/O, mmap, read-ahead. |
| networking | 215 | Sockets, protocol handling, connection reuse, buffering, TLS, kernel network features. |
| storage-engine | 189 | Persistence, logs, compaction, LSM trees, on-disk formats, filters, replication and recovery. |
| jit-interpreters | 228 | Interpreter dispatch, bytecode design, JIT/recompiler code generation, block caches. |
| gpu-rendering | 263 | Draw-call and state batching, texture and shader caches, pipelines, presentation, UI redraw. |
| query-planning | 60 | Cost-based choice of execution strategy, predicate handling, plan rewrites. |
| compression | 59 | Lightweight encodings, per-block codec choice, operating on encoded data, bit readers and writers, entropy coding. |
| signal-processing | 24 | Transforms, filters, resampling and other numeric kernels over samples and pixels. |
| batch-processing | 9 | Vectorised execution: batch-at-a-time loops, per-batch checks, typed arrays over boxed values. |
| platform | 113 | OS- and hardware-specific features, per-platform paths, power and mobile constraints. |
| observability | 168 | Cheap instrumentation, counters, profiling hooks, benchmarks that guard performance. |
| other | 54 | Techniques that fit no other lens. |

## Sources (cards/<prefix>.md)

| Project | Id prefix | Techniques |
|---|---|---|
| Aeron | aeron | 104 |
| ares | ares | 91 |
| CMSIS-DSP | cmsisdsp | 42 |
| curl | curl | 101 |
| dav1d | dav1d | 50 |
| Dolphin | dolphin | 284 |
| DuckDB | duckdb | 150 |
| DuckStation | duckstation | 287 |
| Envoy | envoy | 120 |
| FastNoiseLite | fnl | 9 |
| FFmpeg | ffmpeg | 214 |
| FFTW | fftw | 33 |
| FidelityFX | ffx | 41 |
| Filament | filament | 97 |
| Flycast | flycast | 138 |
| H2O | h2o | 91 |
| HAProxy | haproxy | 173 |
| jemalloc | jemalloc | 105 |
| Kafka | kafka | 127 |
| KFR | kfr | 40 |
| libuv | libuv | 70 |
| liquid-dsp | liquiddsp | 53 |
| LZ4 | lz4 | 38 |
| melonDS | melonds | 130 |
| memcached | memcached | 93 |
| memchr | memchr | 24 |
| Mesen2 | mesen2 | 134 |
| mGBA | mgba | 186 |
| mimalloc | mimalloc | 39 |
| NATS | nats | 130 |
| Netty | netty | 121 |
| nginx | nginx | 145 |
| Opus | opus | 75 |
| PCSX2 | pcsx2 | 254 |
| Pebble | pebble | 113 |
| PFFFT | pffft | 20 |
| PostgreSQL | postgresql | 137 |
| PPSSPP | ppsspp | 254 |
| Redis | redis | 187 |
| ripgrep | ripgrep | 52 |
| RocksDB | rocksdb | 181 |
| Seastar | seastar | 115 |
| simdjson | simdjson | 79 |
| Snes9x | snes9x | 132 |
| SQLite | sqlite | 178 |
| TigerBeetle | tigerbeetle | 130 |
| Tokio | tokio | 88 |
| Varnish | varnish | 122 |
| VOLK | volk | 44 |
| webgl-noise | wgn | 13 |
| xxHash | xxhash | 25 |
| zstd | zstd | 125 |
