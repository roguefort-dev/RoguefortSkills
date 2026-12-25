# Upgrade paths (2507)

One page for each problem that several techniques solve. A page lists the versions the code may have now, from the plain original to the best, and names the version to go to directly for each case. A gain is the time of a version divided by the time of the target, measured on one machine (Ryzen 9 7900X, one build for plain x86-64 and one with AVX-512 allowed; in both some versions are functions written for AVX2 or AVX-512, which a program can choose at run time); below 1 means that version was faster in some case. Targets are calculated from the timings: the smallest mean time, and among versions within 10% the simplest.

The problems stand in one list for each lens; a page is in the list of the lens that most of its techniques have. A line ends with a few usual names of the subject, so that a text search over all lists (`grep -i` in `by-lens/`) finds the page. The lines of `../index/` name the pages of each technique.

| List | Pages |
|---|---|
| [algorithms](by-lens/algorithms.md) | 837 |
| [allocation](by-lens/allocation.md) | 159 |
| [amortization](by-lens/amortization.md) | 54 |
| [batch-processing](by-lens/batch-processing.md) | 13 |
| [branching-fast-paths](by-lens/branching-fast-paths.md) | 91 |
| [caching](by-lens/caching.md) | 131 |
| [compiler-build](by-lens/compiler-build.md) | 53 |
| [compression](by-lens/compression.md) | 87 |
| [concurrency](by-lens/concurrency.md) | 147 |
| [cpu-microopt](by-lens/cpu-microopt.md) | 330 |
| [gpu-rendering](by-lens/gpu-rendering.md) | 20 |
| [io](by-lens/io.md) | 60 |
| [jit-interpreters](by-lens/jit-interpreters.md) | 50 |
| [laziness](by-lens/laziness.md) | 53 |
| [lookup-tables](by-lens/lookup-tables.md) | 47 |
| [memory-layout](by-lens/memory-layout.md) | 131 |
| [networking](by-lens/networking.md) | 22 |
| [observability](by-lens/observability.md) | 20 |
| [other](by-lens/other.md) | 12 |
| [platform](by-lens/platform.md) | 19 |
| [query-planning](by-lens/query-planning.md) | 17 |
| [scheduling](by-lens/scheduling.md) | 35 |
| [signal-processing](by-lens/signal-processing.md) | 12 |
| [simd](by-lens/simd.md) | 97 |
| [storage-engine](by-lens/storage-engine.md) | 10 |
