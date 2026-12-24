# Upgrade paths (69)

One page for each problem that several techniques solve. A page lists the versions the code may have now, from the plain original to the best, and names the version to go to directly for each case. A gain is the time of a version divided by the time of the target, measured on one machine (Ryzen 9 7900X, one build for plain x86-64 and one with AVX-512 allowed; in both some versions are functions written for AVX2 or AVX-512, which a program can choose at run time); below 1 means that version was faster in some case. Targets are calculated from the timings: the smallest mean time, and among versions within 10% the simplest. The present figures are provisional: other programs ran on the machine during the measurement, and it is being repeated.

The problems stand in one list for each lens; a page is in the list of the lens that most of its techniques have. The lines of `../index/` name the pages of each technique.

| List | Pages |
|---|---|
| [algorithms](by-lens/algorithms.md) | 37 |
| [allocation](by-lens/allocation.md) | 0 |
| [amortization](by-lens/amortization.md) | 2 |
| [batch-processing](by-lens/batch-processing.md) | 1 |
| [branching-fast-paths](by-lens/branching-fast-paths.md) | 4 |
| [caching](by-lens/caching.md) | 4 |
| [compression](by-lens/compression.md) | 3 |
| [concurrency](by-lens/concurrency.md) | 3 |
| [cpu-microopt](by-lens/cpu-microopt.md) | 8 |
| [jit-interpreters](by-lens/jit-interpreters.md) | 0 |
| [laziness](by-lens/laziness.md) | 0 |
| [lookup-tables](by-lens/lookup-tables.md) | 0 |
| [memory-layout](by-lens/memory-layout.md) | 4 |
| [scheduling](by-lens/scheduling.md) | 0 |
| [simd](by-lens/simd.md) | 3 |
