# Technique library

6602 distinct optimization techniques mined from the commit histories of 76 performance-critical open-source projects. When several projects shipped the same technique, it has one card whose "Seen in" line credits every project (3189 cross-project duplicates folded).

## Lenses (index/<lens>.md)

| Lens | Techniques | Covers |
|---|---|---|
| algorithms | 784 | Complexity fixes, container choice, hidden quadratics, indexing, hashing, search and sort. |
| laziness | 435 | Not doing work: deferral, dirty flags, early exit, skip-when-unchanged, compute on demand. |
| amortization | 159 | Batching, bulk operations, incremental work spread over time, growth policies. |
| caching | 256 | Memoization, result and object caches, invalidation, eviction, cache keys. |
| lookup-tables | 141 | Precomputed tables, decode tables, dispatch tables, table-driven logic. |
| branching-fast-paths | 238 | Fast paths for the common case, branch removal, specialisation, predictable control flow. |
| cpu-microopt | 635 | Instruction-level savings, inlining, code size, memory-level parallelism, prefetch, arithmetic tricks. |
| compiler-build | 266 | Compiler flags, LTO/PGO, attributes, templates, constant folding, helping the optimiser. |
| simd | 301 | Vectorisation, intrinsics, data-parallel kernels, runtime CPU dispatch. |
| memory-layout | 537 | Struct packing, cache locality, hot/cold splitting, compact encodings, indirection removal. |
| allocation | 418 | Avoiding heap traffic: pools, arenas, reuse, stack and inline storage, sizing. |
| concurrency | 495 | Threads, locks, lock-free and per-thread structures, contention, false sharing, NUMA/topology. |
| scheduling | 176 | Event scheduling, task queues, timers, pacing, latency and fairness. |
| io | 345 | File and device I/O: syscalls, buffering, async and vectored I/O, mmap, read-ahead. |
| networking | 212 | Sockets, protocol handling, connection reuse, buffering, TLS, kernel network features. |
| storage-engine | 180 | Persistence, logs, compaction, LSM trees, on-disk formats, filters, replication and recovery. |
| jit-interpreters | 207 | Interpreter dispatch, bytecode design, JIT/recompiler code generation, block caches. |
| gpu-rendering | 264 | Draw-call and state batching, texture and shader caches, pipelines, presentation, UI redraw. |
| query-planning | 58 | Cost-based choice of execution strategy, predicate handling, plan rewrites. |
| compression | 95 | Lightweight encodings, per-block codec choice, operating on encoded data, bit readers and writers, entropy coding. |
| signal-processing | 31 | Transforms, filters, resampling and other numeric kernels over samples and pixels. |
| batch-processing | 9 | Vectorised execution: batch-at-a-time loops, per-batch checks, typed arrays over boxed values. |
| platform | 128 | OS- and hardware-specific features, per-platform paths, power and mobile constraints. |
| observability | 178 | Cheap instrumentation, counters, profiling hooks, benchmarks that guard performance. |
| other | 54 | Techniques that fit no other lens. |

## Sources (cards/<prefix>.md)

| Project | Id prefix | Techniques |
|---|---|---|
| Abseil | abseil | 80 |
| Aeron | aeron | 102 |
| ares | ares | 90 |
| BLAKE3 | blake3 | 28 |
| CMSIS-DSP | cmsisdsp | 41 |
| CRoaring | croaring | 53 |
| crossbeam | crossbeam | 31 |
| curl | curl | 95 |
| dav1d | dav1d | 50 |
| Dolphin | dolphin | 244 |
| DuckDB | duckdb | 145 |
| DuckStation | duckstation | 259 |
| Envoy | envoy | 118 |
| esbuild | esbuild | 31 |
| FastNoiseLite | fnl | 9 |
| FFmpeg | ffmpeg | 214 |
| FFTW | fftw | 33 |
| FidelityFX | ffx | 41 |
| Filament | filament | 97 |
| Flycast | flycast | 129 |
| fmt | fmt | 57 |
| Folly | folly | 70 |
| H2O | h2o | 87 |
| HAProxy | haproxy | 167 |
| hashbrown | hashbrown | 30 |
| Highway | highway | 89 |
| jemalloc | jemalloc | 102 |
| Jolt Physics | jolt | 37 |
| Kafka | kafka | 125 |
| KFR | kfr | 40 |
| libdeflate | libdeflate | 42 |
| libjpeg-turbo | jpegturbo | 53 |
| libuv | libuv | 67 |
| liquid-dsp | liquiddsp | 53 |
| LuaJIT | luajit | 70 |
| LZ4 | lz4 | 38 |
| melonDS | melonds | 118 |
| memcached | memcached | 90 |
| memchr | memchr | 24 |
| Mesen2 | mesen2 | 120 |
| meshoptimizer | meshopt | 76 |
| mGBA | mgba | 171 |
| mimalloc | mimalloc | 39 |
| mold | mold | 45 |
| NATS | nats | 122 |
| Netty | netty | 112 |
| nginx | nginx | 138 |
| Opus | opus | 71 |
| PCSX2 | pcsx2 | 226 |
| Pebble | pebble | 105 |
| PFFFT | pffft | 19 |
| PostgreSQL | postgresql | 133 |
| PPSSPP | ppsspp | 225 |
| Rayon | rayon | 46 |
| RE2 | re2 | 58 |
| Redis | redis | 174 |
| ripgrep | ripgrep | 52 |
| RocksDB | rocksdb | 163 |
| Seastar | seastar | 110 |
| simdjson | simdjson | 77 |
| simdutf | simdutf | 42 |
| Snes9x | snes9x | 119 |
| SoundTouch | soundtouch | 10 |
| speexdsp | speexdsp | 39 |
| SQLite | sqlite | 171 |
| Tantivy | tantivy | 40 |
| TigerBeetle | tigerbeetle | 127 |
| Tokio | tokio | 85 |
| Varnish | varnish | 116 |
| VOLK | volk | 44 |
| webgl-noise | wgn | 13 |
| x264 | x264 | 56 |
| xxHash | xxhash | 25 |
| yyjson | yyjson | 32 |
| zlib-ng | zlibng | 29 |
| zstd | zstd | 123 |
