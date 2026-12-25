# Technique library

7702 distinct optimization techniques mined from the commit histories of 139 performance-critical open-source projects. When several projects shipped the same technique, it has one card whose "Seen in" line credits every project (8871 cross-project duplicates folded).

## Lenses (index/<lens>.md)

| Lens | Techniques | Covers |
|---|---|---|
| algorithms | 1248 | Complexity fixes, container choice, hidden quadratics, indexing, hashing, search and sort. |
| laziness | 488 | Not doing work: deferral, dirty flags, early exit, skip-when-unchanged, compute on demand. |
| amortization | 198 | Batching, bulk operations, incremental work spread over time, growth policies. |
| caching | 340 | Memoization, result and object caches, invalidation, eviction, cache keys. |
| lookup-tables | 183 | Precomputed tables, decode tables, dispatch tables, table-driven logic. |
| branching-fast-paths | 287 | Fast paths for the common case, branch removal, specialisation, predictable control flow. |
| cpu-microopt | 772 | Instruction-level savings, inlining, code size, memory-level parallelism, prefetch, arithmetic tricks. |
| compiler-build | 250 | Compiler flags, LTO/PGO, attributes, templates, constant folding, helping the optimiser. |
| simd | 381 | Vectorisation, intrinsics, data-parallel kernels, runtime CPU dispatch. |
| memory-layout | 655 | Struct packing, cache locality, hot/cold splitting, compact encodings, indirection removal. |
| allocation | 442 | Avoiding heap traffic: pools, arenas, reuse, stack and inline storage, sizing. |
| concurrency | 511 | Threads, locks, lock-free and per-thread structures, contention, false sharing, NUMA/topology. |
| scheduling | 243 | Event scheduling, task queues, timers, pacing, latency and fairness. |
| io | 311 | File and device I/O: syscalls, buffering, async and vectored I/O, mmap, read-ahead. |
| networking | 207 | Sockets, protocol handling, connection reuse, buffering, TLS, kernel network features. |
| storage-engine | 164 | Persistence, logs, compaction, LSM trees, on-disk formats, filters, replication and recovery. |
| jit-interpreters | 167 | Interpreter dispatch, bytecode design, JIT/recompiler code generation, block caches. |
| gpu-rendering | 266 | Draw-call and state batching, texture and shader caches, pipelines, presentation, UI redraw. |
| query-planning | 56 | Cost-based choice of execution strategy, predicate handling, plan rewrites. |
| compression | 139 | Lightweight encodings, per-block codec choice, operating on encoded data, bit readers and writers, entropy coding. |
| signal-processing | 47 | Transforms, filters, resampling and other numeric kernels over samples and pixels. |
| batch-processing | 9 | Vectorised execution: batch-at-a-time loops, per-batch checks, typed arrays over boxed values. |
| platform | 128 | OS- and hardware-specific features, per-platform paths, power and mobile constraints. |
| observability | 170 | Cheap instrumentation, counters, profiling hooks, benchmarks that guard performance. |
| other | 40 | Techniques that fit no other lens. |

## Sources (cards/<prefix>.md)

| Project | Id prefix | Techniques |
|---|---|---|
| .NET | dotnet | 28 |
| Abseil | abseil | 80 |
| Aeron | aeron | 90 |
| Apache Arrow | arrow | 26 |
| ares | ares | 72 |
| astc-encoder | astcenc | 41 |
| Bevy | bevy | 70 |
| BLAKE3 | blake3 | 28 |
| BoringSSL | boringssl | 36 |
| Box2D | box2d | 39 |
| Brotli | brotli | 30 |
| Bun | bun | 8 |
| Caffeine | caffeine | 23 |
| Cap'n Proto | capnp | 24 |
| ClickHouse | clickhouse | 56 |
| CMSIS-DSP | cmsisdsp | 41 |
| CPython | cpython | 27 |
| CRoaring | croaring | 53 |
| crossbeam | crossbeam | 31 |
| Csound | csound | 11 |
| curl | curl | 80 |
| Cycles | cycles | 19 |
| DataFusion | datafusion | 38 |
| dav1d | dav1d | 50 |
| Dolphin | dolphin | 209 |
| DPDK | dpdk | 42 |
| Dragonfly | dragonfly | 38 |
| DuckDB | duckdb | 135 |
| DuckStation | duckstation | 215 |
| Eigen | eigen | 49 |
| Embree | embree | 40 |
| EnTT | entt | 32 |
| Envoy | envoy | 108 |
| esbuild | esbuild | 31 |
| Faiss | faiss | 72 |
| fasthttp | fasthttp | 4 |
| FastNoiseLite | fnl | 9 |
| Faust | faust | 11 |
| FFmpeg | ffmpeg | 214 |
| FFTW | fftw | 33 |
| FidelityFX | ffx | 41 |
| Filament | filament | 97 |
| FLAC | flac | 8 |
| Flycast | flycast | 104 |
| fmt | fmt | 57 |
| Folly | folly | 70 |
| ggml Vulkan | ggmlvk | 24 |
| Git | git | 18 |
| Go | golang | 28 |
| H2O | h2o | 78 |
| HAProxy | haproxy | 149 |
| HarfBuzz | harfbuzz | 34 |
| hashbrown | hashbrown | 30 |
| Highway | highway | 88 |
| ispc | ispc | 22 |
| jemalloc | jemalloc | 94 |
| Jolt Physics | jolt | 37 |
| Kafka | kafka | 117 |
| KFR | kfr | 40 |
| libdeflate | libdeflate | 42 |
| libjpeg-turbo | jpegturbo | 53 |
| libjxl | libjxl | 30 |
| libsodium | libsodium | 8 |
| libuv | libuv | 49 |
| libvips | libvips | 36 |
| liquid-dsp | liquiddsp | 52 |
| LMAX Disruptor | disruptor | 6 |
| LMDB | lmdb | 31 |
| LuaJIT | luajit | 70 |
| Lucene | lucene | 50 |
| LZ4 | lz4 | 38 |
| melonDS | melonds | 102 |
| memcached | memcached | 82 |
| memchr | memchr | 24 |
| Mesa | mesa | 33 |
| Mesen2 | mesen2 | 105 |
| meshoptimizer | meshopt | 76 |
| mGBA | mgba | 144 |
| mimalloc | mimalloc | 39 |
| mold | mold | 45 |
| NATS | nats | 113 |
| ncnn Vulkan | ncnnvk | 17 |
| Netty | netty | 91 |
| nginx | nginx | 124 |
| NumPy | numpy | 7 |
| oneTBB | onetbb | 42 |
| OpenBLAS | openblas | 19 |
| OpenCV | opencv | 21 |
| Opus | opus | 66 |
| Oxc | oxc | 18 |
| PCSX2 | pcsx2 | 181 |
| Pebble | pebble | 96 |
| PFFFT | pffft | 19 |
| Polars | polars | 38 |
| PostgreSQL | postgresql | 124 |
| PPSSPP | ppsspp | 192 |
| QuestDB | questdb | 23 |
| r8brain-free-src | r8brain | 7 |
| Rayon | rayon | 46 |
| RE2 | re2 | 58 |
| Redis | redis | 164 |
| ripgrep | ripgrep | 52 |
| RocksDB | rocksdb | 152 |
| ScyllaDB | scylladb | 26 |
| Seastar | seastar | 95 |
| simdjson | simdjson | 68 |
| simdutf | simdutf | 42 |
| Skia | skia | 33 |
| SLEEF | sleef | 16 |
| Snappy | snappy | 22 |
| Snes9x | snes9x | 103 |
| SoundTouch | soundtouch | 10 |
| speexdsp | speexdsp | 39 |
| SPIRV-Tools | spirv | 9 |
| SQLite | sqlite | 163 |
| Stockfish | stockfish | 20 |
| SuperCollider | supercollider | 15 |
| SVT-AV1 | svtav1 | 30 |
| Tantivy | tantivy | 40 |
| TigerBeetle | tigerbeetle | 120 |
| Tokio | tokio | 78 |
| TrueAudio Next | tan | 6 |
| uv | uv | 10 |
| uWebSockets | uws | 10 |
| V8 | v8 | 33 |
| Valkey | valkey | 20 |
| Varnish | varnish | 101 |
| Vectorscan | vectorscan | 41 |
| Velox | velox | 16 |
| VictoriaMetrics | victoriametrics | 18 |
| VkFFT | vkfft | 15 |
| VOLK | volk | 44 |
| Wasmtime | wasmtime | 25 |
| webgl-noise | wgn | 13 |
| x264 | x264 | 56 |
| xxHash | xxhash | 25 |
| yyjson | yyjson | 32 |
| zlib-ng | zlibng | 29 |
| zstd | zstd | 115 |
