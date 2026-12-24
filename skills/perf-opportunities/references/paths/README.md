# Upgrade paths (401)

One page for each problem that several techniques solve. A page lists the versions the code may have now, from the plain original to the best, and names the version to go to directly for each case. A gain is the time of a version divided by the time of the target, measured on one machine (Ryzen 9 7900X, one build for plain x86-64 and one with AVX-512 allowed; in both some versions are functions written for AVX2 or AVX-512, which a program can choose at run time); below 1 means that version was faster in some case. Targets are calculated from the timings: the smallest mean time, and among versions within 10% the simplest.

The problems stand in one list for each lens; a page is in the list of the lens that most of its techniques have. The lines of `../index/` name the pages of each technique.

| List | Pages |
|---|---|
| [algorithms](by-lens/algorithms.md) | 169 |
| [allocation](by-lens/allocation.md) | 26 |
| [amortization](by-lens/amortization.md) | 5 |
| [batch-processing](by-lens/batch-processing.md) | 3 |
| [branching-fast-paths](by-lens/branching-fast-paths.md) | 19 |
| [caching](by-lens/caching.md) | 16 |
| [compiler-build](by-lens/compiler-build.md) | 1 |
| [compression](by-lens/compression.md) | 17 |
| [concurrency](by-lens/concurrency.md) | 30 |
| [cpu-microopt](by-lens/cpu-microopt.md) | 49 |
| [gpu-rendering](by-lens/gpu-rendering.md) | 2 |
| [io](by-lens/io.md) | 4 |
| [jit-interpreters](by-lens/jit-interpreters.md) | 1 |
| [laziness](by-lens/laziness.md) | 7 |
| [lookup-tables](by-lens/lookup-tables.md) | 3 |
| [memory-layout](by-lens/memory-layout.md) | 19 |
| [networking](by-lens/networking.md) | 3 |
| [observability](by-lens/observability.md) | 1 |
| [other](by-lens/other.md) | 1 |
| [platform](by-lens/platform.md) | 1 |
| [query-planning](by-lens/query-planning.md) | 0 |
| [scheduling](by-lens/scheduling.md) | 7 |
| [signal-processing](by-lens/signal-processing.md) | 2 |
| [simd](by-lens/simd.md) | 15 |
| [storage-engine](by-lens/storage-engine.md) | 0 |
