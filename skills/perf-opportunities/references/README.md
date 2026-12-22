# Technique library

6736 distinct optimization techniques mined from the commit histories of 83 performance-critical open-source projects. When several projects shipped the same technique, it has one card whose "Seen in" line credits every project (3606 cross-project duplicates folded).

## Lenses (index/<lens>.md)

| Lens | Techniques | Covers |
|---|---|---|
| algorithms | 841 | Complexity fixes, container choice, hidden quadratics, indexing, hashing, search and sort. |
| laziness | 433 | Not doing work: deferral, dirty flags, early exit, skip-when-unchanged, compute on demand. |
| amortization | 175 | Batching, bulk operations, incremental work spread over time, growth policies. |
| caching | 267 | Memoization, result and object caches, invalidation, eviction, cache keys. |
| lookup-tables | 146 | Precomputed tables, decode tables, dispatch tables, table-driven logic. |
| branching-fast-paths | 239 | Fast paths for the common case, branch removal, specialisation, predictable control flow. |
| cpu-microopt | 660 | Instruction-level savings, inlining, code size, memory-level parallelism, prefetch, arithmetic tricks. |
| compiler-build | 270 | Compiler flags, LTO/PGO, attributes, templates, constant folding, helping the optimiser. |
| simd | 308 | Vectorisation, intrinsics, data-parallel kernels, runtime CPU dispatch. |
| memory-layout | 550 | Struct packing, cache locality, hot/cold splitting, compact encodings, indirection removal. |
| allocation | 414 | Avoiding heap traffic: pools, arenas, reuse, stack and inline storage, sizing. |
| concurrency | 507 | Threads, locks, lock-free and per-thread structures, contention, false sharing, NUMA/topology. |
| scheduling | 192 | Event scheduling, task queues, timers, pacing, latency and fairness. |
| io | 333 | File and device I/O: syscalls, buffering, async and vectored I/O, mmap, read-ahead. |
| networking | 208 | Sockets, protocol handling, connection reuse, buffering, TLS, kernel network features. |
| storage-engine | 172 | Persistence, logs, compaction, LSM trees, on-disk formats, filters, replication and recovery. |
| jit-interpreters | 206 | Interpreter dispatch, bytecode design, JIT/recompiler code generation, block caches. |
| gpu-rendering | 250 | Draw-call and state batching, texture and shader caches, pipelines, presentation, UI redraw. |
| query-planning | 58 | Cost-based choice of execution strategy, predicate handling, plan rewrites. |
| compression | 103 | Lightweight encodings, per-block codec choice, operating on encoded data, bit readers and writers, entropy coding. |
| signal-processing | 32 | Transforms, filters, resampling and other numeric kernels over samples and pixels. |
| batch-processing | 9 | Vectorised execution: batch-at-a-time loops, per-batch checks, typed arrays over boxed values. |
| platform | 131 | OS- and hardware-specific features, per-platform paths, power and mobile constraints. |
| observability | 179 | Cheap instrumentation, counters, profiling hooks, benchmarks that guard performance. |
| other | 53 | Techniques that fit no other lens. |

## Sources (cards/<prefix>.md)

| Project | Id prefix | Techniques |
|---|---|---|
| Abseil | abseil | 80 |
| Aeron | aeron | 97 |
| ares | ares | 86 |
| BLAKE3 | blake3 | 28 |
| Box2D | box2d | 39 |
| Brotli | brotli | 30 |
| Cap'n Proto | capnp | 24 |
| CMSIS-DSP | cmsisdsp | 41 |
| CRoaring | croaring | 53 |
| crossbeam | crossbeam | 31 |
| curl | curl | 91 |
| dav1d | dav1d | 50 |
| Dolphin | dolphin | 238 |
| DuckDB | duckdb | 144 |
| DuckStation | duckstation | 248 |
| EnTT | entt | 32 |
| Envoy | envoy | 116 |
| esbuild | esbuild | 31 |
| Faiss | faiss | 72 |
| FastNoiseLite | fnl | 9 |
| FFmpeg | ffmpeg | 214 |
| FFTW | fftw | 33 |
| FidelityFX | ffx | 41 |
| Filament | filament | 97 |
| Flycast | flycast | 125 |
| fmt | fmt | 57 |
| Folly | folly | 70 |
| H2O | h2o | 86 |
| HAProxy | haproxy | 162 |
| hashbrown | hashbrown | 30 |
| Highway | highway | 88 |
| jemalloc | jemalloc | 99 |
| Jolt Physics | jolt | 37 |
| Kafka | kafka | 123 |
| KFR | kfr | 40 |
| libdeflate | libdeflate | 42 |
| libjpeg-turbo | jpegturbo | 53 |
| libuv | libuv | 61 |
| liquid-dsp | liquiddsp | 53 |
| LMDB | lmdb | 31 |
| LuaJIT | luajit | 70 |
| LZ4 | lz4 | 38 |
| melonDS | melonds | 115 |
| memcached | memcached | 89 |
| memchr | memchr | 24 |
| Mesen2 | mesen2 | 117 |
| meshoptimizer | meshopt | 76 |
| mGBA | mgba | 167 |
| mimalloc | mimalloc | 39 |
| mold | mold | 45 |
| NATS | nats | 121 |
| Netty | netty | 105 |
| nginx | nginx | 134 |
| oneTBB | onetbb | 42 |
| Opus | opus | 70 |
| PCSX2 | pcsx2 | 213 |
| Pebble | pebble | 102 |
| PFFFT | pffft | 19 |
| PostgreSQL | postgresql | 128 |
| PPSSPP | ppsspp | 213 |
| Rayon | rayon | 46 |
| RE2 | re2 | 58 |
| Redis | redis | 173 |
| ripgrep | ripgrep | 52 |
| RocksDB | rocksdb | 158 |
| Seastar | seastar | 106 |
| simdjson | simdjson | 74 |
| simdutf | simdutf | 42 |
| Snes9x | snes9x | 114 |
| SoundTouch | soundtouch | 10 |
| speexdsp | speexdsp | 39 |
| SQLite | sqlite | 170 |
| Tantivy | tantivy | 40 |
| TigerBeetle | tigerbeetle | 126 |
| Tokio | tokio | 85 |
| Varnish | varnish | 113 |
| VOLK | volk | 44 |
| webgl-noise | wgn | 13 |
| x264 | x264 | 56 |
| xxHash | xxhash | 25 |
| yyjson | yyjson | 32 |
| zlib-ng | zlibng | 29 |
| zstd | zstd | 122 |
