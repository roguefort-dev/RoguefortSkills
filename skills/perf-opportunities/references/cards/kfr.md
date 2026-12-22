# KFR — technique cards (40)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### kfr-NNN " kfr.md

### kfr-001 — Split a transform around its permutation so both halves run on whole strides
Lens: algorithms · Source: KFR
Principle: A divide-and-conquer transform that ends in a scrambling permutation can be cut into two halves: decompose top-down before the permutation and bottom-up after it. It requires a transform that factors as N = A x B, with a per-element correction between the halves.
Why it is faster: Doing everything on one side of the permutation leaves some passes with neighbours packed inside one vector, which needs shuffles. Placing the permutation in the middle means each half works on elements a full stride apart, so whole vectors are independent sub-problems and no explicit transpose is needed. The cost is an extra correction factor per element at the seam.
Applies elsewhere: Web / backend: Batch jobs that regroup data can do the per-key work on both sides of a single shuffle instead of shuffling at each level. • Native / systems: Matrix and tensor kernels: order the loops so the vector axis is always the independent axis, with one permutation in between. • Audio / DSP / graphics: FFT, Walsh-Hadamard and number-theoretic transforms on CPU or in compute shaders. • Embedded: Cores with vector units but slow lane shuffles gain most, since only plain loads and stores remain.
Watch out: The seam factors take memory and one multiplication per element. For very small sizes a hard-coded kernel is simpler; check that both halves are at least one vector wide.
Seen in KFR: 7c84907 2026-06-05 Added the "sandwich" transform: a top-down half, a bit-reversal, matrix factors and a bottom-up half, each half operating on whole strides. • c93e344 2026-07-02 Refined how the size is divided between the two halves. The 7.1.0 changelog, the release holding this series, reports power-of-two FFT up to 40% faster.

### kfr-002 — Fuse an element-wise multiplication into the pass that consumes it
Lens: algorithms · Source: KFR · Also: FFTW
Principle: A stage that only multiplies each element by its own factor can be absorbed by the next stage that loads the same elements. The factors must be laid out in the order that next stage reads.
Why it is faster: The multiplication itself is cheap; the load and store around it are not. Performing it on the freshly loaded registers saves a complete memory round trip and gives the core arithmetic to overlap with the following operations.
Applies elsewhere: Web / backend: Apply currency or unit scaling inside the aggregation loop instead of in a prior map step. • Native / systems: Fold normalisation into the first layer or first filter tap. • Audio / DSP / graphics: Apply a window function inside the first FFT pass. • Embedded: Merge calibration gain into the filter kernel that reads the ADC buffer.
Watch out: More live values can exceed the register file and cause spills. It also ties the factor table layout to one particular kernel width.
Seen in KFR: 7c84907 2026-06-05 Introduced a matrix-twiddle mode in which the first pass of the second half multiplies by the seam factors as it loads. • 70f4888 2026-07-10 Corrected the indexing so the merged factor stream works with sliced lanes, advancing by exactly the elements consumed. • Also seen in FFTW (fftw-031): 31f23769 2007-01-09 Interleaved the coefficient multiplications with the row transforms in the distributed solver. • 44d62282 2007-01-22 Merged the multiplication by a coefficient with the one by the imaginary unit for faster real-to-complex transforms.

### kfr-003 — Reduce an awkward size to a convenient one through convolution
Lens: algorithms · Source: KFR · Also: FFTW
Principle: When a fast algorithm exists only for nice sizes, rewrite the awkward case in terms of a nice one. A DFT of any length becomes a convolution with a chirp, computed by power-of-two transforms.
Why it is faster: A length with a large prime factor p costs work proportional to p squared per group. The chirp form is N log N for every N, at the price of two larger transforms and precomputed tables. It therefore pays only beyond a threshold.
Applies elsewhere: Web / backend: Pad odd-sized work to a size with a fast path when the padding cost is bounded. • Native / systems: Polynomial multiplication and modular transforms of arbitrary length. • Audio / DSP / graphics: Spectra locked to a frame length such as 1,001 samples, and zoom FFT. • Embedded: Precompute the chirp spectrum offline and keep it in flash.
Watch out: Accuracy suffers if squared indices are fed to sine directly. Keep the threshold measured, as mid-size primes are faster with the direct method.
Seen in KFR: 1940114 2018-11-27 Added non-power-of-two DFT: factors 2 to 10 use dedicated butterflies, and a remaining factor of 101 or more switches to the chirp method with a precomputed spectrum. • 27b5c41 2025-08-16 Chose the padded size from 2n-1, which can halve it, and reduced the chirp index modulo the period before calling sine and cosine. • ee1c6b5 2026-06-16 Extended the generic-factor stage so that it can also run as a non-final stage, with precomputed stage factors. • Also seen in FFTW (fftw-040): 51f015c4 2002-06-16 Added the method that maps a prime size to a convolution of size p-1. • 6663b7b1 2003-05-16 Added the chirp-based solver. • 4f45958b 2004-01-06 Allowed zero-padding in the real-data version, which helps when p-1 has large prime factors.

### kfr-004 — Update a sliding sum incrementally and resynchronise it regularly
Lens: algorithms · Source: KFR · Also: SoundTouch
Principle: A moving window sum changes by the entering value minus the leaving value. In floating point, recompute the full sum at regular points so rounding errors cannot build up.
Why it is faster: The per-output cost falls from window length to two operations. Recomputing once per block bounds the drift, and that sum can use vector instructions.
Applies elsewhere: Web / backend: Rolling averages and rate limiters over fixed windows. • Native / systems: Box blur, integral histograms, rolling hash. • Audio / DSP / graphics: Level meters and moving-average filters. • Embedded: With integers no resynchronisation is needed, as arithmetic is exact.
Watch out: If the restart interval is short compared with the window, the restarts dominate the cost. Large outliers leave visible residue until the next restart.
Seen in KFR: bd01dfa 2020-02-20 Added a moving-sum expression that performs a complete summation for the first element of each vector and adds and subtracts for the others. • Also seen in SoundTouch (soundtouch-002): 1f6391a9ca 2014-01-07 Added a second correlation routine that keeps the normaliser running and only swaps the edge samples, used for every position after the first. • a911a1e986 2020-10-03 Fixed the integer version: the change in energy starts by subtracting, so it goes negative and had to be a signed type.

### kfr-005 — Build overlapping windows from shared subtotals
Lens: algorithms · Source: KFR
Principle: If several window lengths are evaluated at a fixed hop, reduce each hop to one subtotal and keep the subtotals in small rings. Every window is then a sum over a few values.
Why it is faster: Each sample is read once, whatever the number and length of the windows. Memory falls from the longest window in samples to a few dozen numbers.
Applies elsewhere: Web / backend: Dashboards: store per-minute totals and combine them to 5-minute and 1-hour windows. • Native / systems: Monitoring counters with several averaging horizons. • Audio / DSP / graphics: Loudness meters, spectrogram averaging. • Embedded: A few floats per sensor replace a sample history in RAM.
Watch out: Window edges are quantised to the hop. The statistic must be combinable: sums and maxima are, medians are not.
Seen in KFR: 2790156 2018-10-21 The loudness meter stores one energy value per packet per channel and derives the 400 ms and 3 s values from rings of those energies.

### kfr-007 — Touch only the range where the operation is not trivial
Lens: laziness · Source: KFR
Principle: A gain curve or mask is often exactly 1 in one region and 0 in another. Find the borders during set-up, multiply only between them, leave the first region alone and clear the last.
Why it is faster: Elements with factor 1 need neither load, multiplication nor store, and zeroing is a write-only fill. For steep filters the transition band is a small share of all bins.
Applies elsewhere: Web / backend: Apply discount or permission rules only to the affected key range. • Native / systems: Sparse or banded matrices, dirty rectangles. • Audio / DSP / graphics: Fades and automation: skip segments at unity gain, silence segments at zero. • Embedded: Skips work and bus traffic, lowering energy use.
Watch out: The tolerance alters results slightly. If ripple in the passband has to be exact, compare with the full multiplication.
Seen in KFR: e4f1704 2026-03-10 Stores the transition start and stop bins at construction; frames multiply only that band and zero the stopband.

### kfr-009 — Build the whole expression first, then evaluate it in one pass
Lens: laziness · Source: KFR · Also: Eigen
Principle: Represent element-wise operations as lightweight descriptions and run them only on assignment. One loop evaluates the full expression for a vector of indices at a time.
Why it is faster: Evaluating each operator eagerly allocates a temporary and sweeps memory for each step. Fusion keeps intermediates in registers and reads each input once. Static composition lets the compiler inline everything.
Applies elsewhere: Web / backend: Chain lazy iterators or query operators rather than building a list per step. • Native / systems: Array libraries, stream pipelines, operator fusion in ML graphs. • Audio / DSP / graphics: Merge several per-pixel passes into one shader. • Embedded: Avoids temporary buffers that would not fit in RAM.
Watch out: An operand used twice is evaluated twice, so materialise expensive shared parts. Lazy objects may outlive the data they reference, and compile times grow. A very long formula can need more registers than there are; split it into two passes there.
Seen in KFR: 7866df0 2016-06-29 First import (include/kfr/base/expression.hpp) composes lazy expressions and evaluates them in a wide loop followed by a narrow tail. • a84d826 2016-11-08 Sized the wide loop from the register file so fused expressions use the available registers. • Also seen in Eigen (eigen-029): d1a29d6319 2008-04-03 Added a cost to every kind of expression, so that the library can decide by itself when to store an operand and when to unroll. • 11f55b2979 2016-12-20 Removed empty members from these descriptions. The message gives an example whose object shrank from 48 to 16 bytes.

### kfr-011 — Maintain sorted order on insert instead of sorting for each query
Lens: amortization · Source: KFR
Principle: If queries need order statistics after nearly every insertion, insert each value in its place by binary search. The query then indexes directly.
Why it is faster: A sort per query costs n log n plus a temporary copy. An ordered insert costs a binary search and one contiguous move, which is a fast block operation for moderate sizes.
Applies elsewhere: Web / backend: Leaderboards or top lists with few updates and many reads. • Native / systems: Small sorted arrays often beat trees thanks to contiguous memory. • Audio / DSP / graphics: Median filters over a sliding window. • Embedded: Works in a static array when the maximum count is known.
Watch out: Insertion is linear in the number of elements, so long-running streams degrade. Bulk loads should append and sort once.
Seen in KFR: 743228e 2018-11-12 The loudness-range buffer stays sorted, so a query uses a binary search for the gate and two indexed reads instead of filter, copy and sort. • 8e9ca5b 2026-11-20 Later replaced the sorted list by a fixed histogram to remove its growth.

### kfr-012 — Run every pass over one cache-sized slice before starting the next slice
Lens: caching · Source: KFR · Also: Polars, ClickHouse, Eigen
Principle: When several passes sweep the same wide array and the columns are independent, swap the loops: take a slice of columns that fits the first-level cache and push it through all passes. The precondition is that no pass mixes data between columns.
Why it is faster: With passes outermost each pass evicts what the previous one loaded, so an array larger than the cache is fetched once per pass. With slices outermost it is fetched once in total. The trade-off is restarting the coefficient stream for each slice.
Applies elsewhere: Web / backend: Apply a chain of column transforms to one chunk of rows at a time rather than materialising each step over the full table. • Native / systems: Image filters and stencil stages without cross-tile dependencies. • Audio / DSP / graphics: Process a channel strip block by block through all effects, not effect by effect over the full recording. • Embedded: Slice to the size of tightly coupled memory, then move slices by DMA.
Watch out: It fails if a pass reads neighbours outside the slice. Slices that are too thin spend their time in loop set-up and lose vector width. Converting columns to rows gains the same way: write a block of rows for all columns before the next block. Use each block of row keys before building the next in the same buffer, and copy keys that must live longer.
Seen in KFR: 8eb919c 2026-06-06 Cut the wide passes of large transforms into 16 KiB slices, restoring the saved twiddle pointer at the start of each slice. • 291c14f 2026-07-10 Turned the slice width into a named constant derived from element size and radix. • Also seen in Polars (polars-080): 4a3aa4c6f8 2026-09-06 Row encoding runs in tiles of 1024 rows across all columns so that the output rows stay in the cache. • Also seen in ClickHouse (clickhouse-067): d964d882d1 2025-08-04 Computes the serialized `GROUP BY` key columnarly instead of row by row. • 42be83a1b6 2025-10-17 Repairs a slowdown of that change for large keys: batch serialization is used only if the total fits in four times L2 and rows are small (always on ARM64). • 3462415a38 2026-10-15 Serializes in chunks that fit the CPU cache instead, assembled in a single pass per chunk. • Also seen in Eigen (eigen-090): 1c9cc8bb60 2026-09-12 Short reflectors are applied column by column; the comment says this replaces four strided row passes. The row swaps of LU are also done per column, even when the distance maps all columns to one set.

### kfr-013 — Pick the algorithm split by whether the job fits in cache
Lens: caching · Source: KFR
Principle: A tunable recursive split has one best value while the data fits in cache and another once it does not. Compute the working-set size first, use a measured table for the small regime and a simple rule for the large one.
Why it is faster: Inside the cache, the instruction count and register use decide the time, so the best split is irregular and only measurement finds it. Beyond the cache, the number of trips to memory dominates, and a fixed small second stage keeps the final passes local.
Applies elsewhere: Web / backend: Choose nested-loop, in-memory hash or partitioned join from the estimated input size against memory. • Native / systems: Matrix multiply, sort and transpose with a cut-over between in-cache kernel and blocked version. • Audio / DSP / graphics: Select FFT plans and convolution block sizes from measured tables per platform. • Embedded: Tables indexed by problem size cost a few bytes of flash and no run-time search.
Watch out: Tables go stale when the kernels change or a new CPU appears. Keep the benchmark that produced them and allow an override for testing.
Seen in KFR: 8414751 2026-06-13 Replaced a balanced split with fixed small second halves for larger sizes. • 090fd42 2026-07-01 Gave ARM its own thresholds. • c93e344 2026-07-02 Separated memory-bound from compute-bound sizes: above 32 KiB on AVX and above 128 KiB on Apple ARM a rule applies, below that a per-size table for each element type.

### kfr-014 — Swap symmetric tiles through registers for large index permutations
Lens: caching · Source: KFR · Also: Eigen
Principle: Bit reversal and transposition pair element (i, j) with (j, i). Group elements into small square tiles, load a tile and its partner completely, permute them inside registers and store each in the other’s place.
Why it is faster: Element-by-element swapping touches a new cache line for nearly every access and uses only one element of it. A tile consumes whole lines on both sides. A second level of blocking keeps the set of touched pages within cache and TLB reach for large arrays.
Applies elsewhere: Web / backend: Pivot large in-memory tables in small square chunks. • Native / systems: Matrix transposition, image rotation and out-of-core reordering by page. • Audio / DSP / graphics: FFT bit reversal and texture swizzling. • Embedded: Tile size should match the data-cache line; with no cache, match the burst length.
Watch out: Power-of-two strides can still map a tile onto one cache set. Verify on the target, since tile sizes that suit wide-register machines spill elsewhere.
Seen in KFR: 7866df0 2016-06-29 First import (include/kfr/dft/bitrev.hpp) reordered data in 4 x 4 groups held in one wide vector. • 9282c64 2026-06-05 Reworked the tile swap for single precision to 8 x 8 groups, recursing on quarter tiles when the registers are too small. • cd942ff 2026-06-30 Added an outer block of 32 (single) or 16 (double) tiles per side; the comment states a working set of about 1 MiB that fits the L2 cache and second-level TLB. • Also seen in KFR (kfr-037): f10ea53 2023-12-08 Extended the tiled square transpose to elements that are themselves short vectors, such as complex numbers. • 139e471 2025-07-18 Chose 8-wide tiles where registers permit instead of a fixed 4. The 6.3.0 changelog of the same day reports 10-30% faster transposes. • Also seen in Eigen (eigen-088): b47c777993 2020-04-27 Transposes square matrices in blocks held in registers. The message shows 152 µs falling to 17 µs at size 256 and explains the repeated writes to the same line. • 8434785b81 2026-12-21 Uses tiles for tensor shuffles as well, with small tiles staged on the stack to avoid conflicts in the first cache.

### kfr-015 — Traverse subproblems depth-first so they shrink into cache
Lens: caching · Source: KFR · Also: PFFFT
Principle: A divide-and-conquer algorithm can finish one subproblem completely before touching the next instead of sweeping level by level. It works whenever sibling subproblems are independent.
Why it is faster: Once a subproblem fits a cache level, all deeper levels run without leaving it, for every cache size at once and without knowing the sizes. An explicit stack and merged leaves keep the recursion overhead small.
Applies elsewhere: Web / backend: Process hierarchical aggregates tenant by tenant instead of level by level. • Native / systems: Quicksort, matrix multiply and tree builds with a tuned leaf. • Audio / DSP / graphics: Large FFTs and mip-chain or wavelet decompositions. • Embedded: Helps with small caches and with external RAM; use an explicit stack to bound stack use.
Watch out: Per-level parallelism is harder to extract, and leaves that are too small let call overhead dominate.
Seen in KFR: 7866df0 2016-06-29 First import (include/kfr/dft/fft.hpp) executes stages of 2048 points and above depth-first with a small explicit stack of repeat counters. • 7c84907 2026-06-05 The new FFT walks large halves depth-first, runs all sibling leaves in one call and bypasses recursion entirely for shallow sizes. • Also seen in PFFFT (pffft-024): e1e4a88 2026-11-25 Split out-of-cache transforms so a complex transform crosses memory 3 to 4 times instead of about 12. A strided-column alternative was tried and lost: strided access reached 13-33 GB/s against 50-87 GB/s for copying on an M2. • 2304d85 2026-11-25 Set a lower threshold on Android: 1 MiB was 15-17% faster on average than not splitting on cores with small shared caches. • e53b979 2026-12-06 Swept the threshold per CPU: arrays of 8-10 MiB ran up to 15% faster unsplit on some large-cache cores, so their limits were raised.

### kfr-018 — Use index symmetry to give every iteration the same work
Lens: branching-fast-paths · Source: KFR
Principle: An involutive permutation usually needs a three-way test: swap, already swapped, or fixed point. If complementing all index bits maps valid pairs to valid pairs, visit half of the indices and derive the second tile from the complement.
Why it is faster: The usual loop skips about half its iterations in an unpredictable pattern. With the mirrored pair substituted for the skipped case, each iteration processes exactly two tiles, so the only choice left is an address selection that compiles to conditional moves.
Applies elsewhere: Web / backend: Compare each unordered pair of records once by generating pairs from a formula instead of filtering. • Native / systems: Symmetric matrix updates and pairwise force loops. • Audio / DSP / graphics: Mirror symmetric filter taps or spectrum bins and handle both ends per iteration. • Embedded: Regular iterations give fixed timing, useful for real-time budgets.
Watch out: The symmetry must be proved, including which half to visit and what happens at fixed points. Test all small sizes exhaustively.
Seen in KFR: 9282c64 2026-06-05 Merged the separate "less" and "greater" branches into one swap whose two addresses are selected from the pair or its mirror. • f10ea53 2023-12-08 Used the same mirror in transposition cycles: position p and size-1-p move together, so only half the start positions are tracked.

### kfr-019 — Select coefficients per lane and run one polynomial for all cases
Lens: branching-fast-paths · Source: KFR
Principle: When a function uses a different formula per input region but all formulas have the same shape, choose the coefficients by mask and evaluate once.
Why it is faster: Vector code cannot branch per lane, so the usual answer evaluates every variant and blends the results. Selecting coefficients costs one blend per term, but keeps a single chain of multiply-adds, and there is no unpredictable branch.
Applies elsewhere: Web / backend: Table-driven tariffs: pick slope and offset by bracket, then use one formula. • Native / systems: Piecewise curve evaluation, quantiser steps. • Audio / DSP / graphics: Trigonometry in shaders and vector code, piecewise waveshapers, colour transfer curves. • Embedded: Constant-time evaluation without data-dependent branches.
Watch out: If one region is very common and cheap, a test that all lanes fall there may be faster. The formulas must share the same polynomial degree.
Seen in KFR: 7866df0 2016-06-29 First import (include/kfr/base/sin_cos.hpp) evaluates sine and cosine with a masked Horner scheme, which also yields both functions in alternating lanes of a single vector.

### kfr-021 — Sort small fixed sets with min/max networks
Lens: branching-fast-paths · Source: KFR · Also: Embree
Principle: For a small constant number of elements, use a fixed sequence of compare-exchange steps made of min and max. The sequence is independent of the data.
Why it is faster: Comparison sorts mispredict often on small random inputs. A network has no branches, performs several exchanges per instruction and stays in registers. It uses more comparisons than a good sort, which is fine at small sizes.
Applies elsewhere: Web / backend: Median of a few replicas or measurements. • Native / systems: Base case of quicksort or merge sort. • Audio / DSP / graphics: Median filters for pixels, sorting a few lights or voices. • Embedded: Constant run time helps worst-case analysis.
Watch out: The number of steps grows quickly with size, so use it only as a leaf. Payloads that move with the key need extra selects, and equal keys lose their order. If key and payload share one register-sized item, each exchange moves both at once and needs no extra select.
Seen in KFR: 7866df0 2016-06-29 First import (include/kfr/misc/sort.hpp) sorts a vector with alternating min/max steps and lane rotations, without branches. • Also seen in Embree (embree-029): dbcc322748 2018-02-02 Sorted the {pointer, distance} pairs of three or more hits in vector registers; the message gives about 2% and names store-forwarding trouble as the reason. • 1d95130e59 2015-09-11 Used a sorting network for four and more hits in 8-wide single-ray traversal: "slightly faster". • bd3ebca50b 2015-10-20 Went back to insertion sort for the 8-wide case, moving each item as one 16-byte register so that it also works on AVX1.

### kfr-022 — Keep recurrence state in locals and samples in plain arrays
Lens: cpu-microopt · Source: KFR
Principle: A strictly serial recurrence gains nothing from inserting and extracting individual lanes of a wide vector. Load coefficients and state into scalars, read and write samples as array elements, and store the state once at the end.
Why it is faster: Lane inserts and extracts go through shuffle units and add latency to the dependency chain, which already limits speed. Local variables let the compiler keep state in registers instead of storing to the object per sample.
Applies elsewhere: Web / backend: Accumulate counters in locals and publish them once per batch. • Native / systems: Parsers, hash loops and random generators with member state. • Audio / DSP / graphics: One-pole smoothers, envelope followers and single biquads. • Embedded: Avoids repeated loads and stores where volatile or aliased memory blocks the compiler.
Watch out: State written late is invisible to an exception or callback inside the loop. For several stages, one lane per stage is better.
Seen in KFR: a4a875d 2026-10-03 Added a dedicated path for a single IIR section that indexes block samples in memory and holds state and coefficients locally, avoiding vector lane updates.

### kfr-023 — Flush denormal numbers to zero around decaying feedback code
Lens: cpu-microopt · Source: KFR · Also: Embree
Principle: Recursive filters and decays drift toward extremely small numbers. Switch the CPU to treat them as zero for the duration of the computation and restore the previous mode afterwards.
Why it is faster: Many CPUs handle denormal operands through slow microcode, so near-silent input can cost far more than normal input. Flushing keeps the time per operation constant and loses only values far below audibility or relevance.
Applies elsewhere: Web / backend: Exponentially decaying scores in long-running services. • Native / systems: Physics solvers and iterative numerical methods. • Audio / DSP / graphics: Reverbs, IIR filters and envelopes in audio callbacks. • Embedded: Often the default mode in small floating-point units; check the startup code.
Watch out: The mode is per thread, so worker threads need it too. Code relying on gradual underflow, for example comparing differences to zero, may misbehave.
Seen in KFR: ec3a264 2025-10-10 Added a scope guard that sets the flush modes on x86 and 64-bit ARM and restores the prior register value at the end. • Also seen in Embree (embree-088): e963425863 2015-04-15 Set both modes at library start; the message warns of a severe slowdown otherwise. The commit notes in the code that this affects the host application. The changelog for 2.5.1 mentions the matching change to scene commits.

### kfr-024 — Advance a derived index from its previous value instead of recomputing it
Lens: cpu-microopt · Source: KFR · Also: libdeflate
Principle: When a loop needs a function of the counter, such as its bit-reversed value, look for an update rule from one value to the next. Bit reversal is an increment whose carry travels from the top bit downward.
Why it is faster: The carry position can be read from the count of trailing zeros or leading zeros, so an update costs a few integer operations. It avoids a lookup table that competes for cache and has a size limit, and avoids a multi-step bit swap on CPUs with no reversal instruction.
Applies elsewhere: Web / backend: Maintain a rolling hash or page offset rather than deriving it from the row number. • Native / systems: Gray codes, Morton order and multi-dimensional strides. • Audio / DSP / graphics: Bit-reversed buffers and low-discrepancy sample sequences. • Embedded: Saves a table in flash; many DSPs offer the same step as an addressing mode.
Watch out: The update creates a loop-carried dependency and prevents random entry into the loop. If the CPU has a native bit-reverse instruction, that is simpler; measure both.
Seen in KFR: cd942ff 2026-06-30 Steps the reversed tile index with a leading-zero count and two masks. • 291c14f 2026-07-10 Wraps the same idea in a small generator that flips the affected top bits with one XOR. • Also seen in libdeflate (libdeflate-046): 1a3f34eab9 2018-12-25 Replaced the bit-by-bit loop that advances to the next bit-reversed codeword. • a64bd1e830 2018-12-27 Kept the bit scan when the table builder was restructured around doubling.

### kfr-026 — Transform the threshold once instead of every element
Lens: cpu-microopt · Source: KFR · Also: Tantivy, ClickHouse
Principle: A comparison f(x) >= t with a monotonic f equals x >= inverse_f(t). Convert the constant and compare raw values.
Why it is faster: An expensive function per element, such as a logarithm, becomes one evaluation per query. The remaining comparison vectorises, and on sorted data it even permits a binary search.
Applies elsewhere: Web / backend: Rewrite a predicate on a function of a column as a range on the column, so an index applies. • Native / systems: Compare squared distances with a squared radius. • Audio / DSP / graphics: Gates and compressors: compare in linear or squared domain rather than in decibels. • Embedded: Compare raw ADC counts with a limit converted at configuration time.
Watch out: Requires monotonicity over the data range; a decreasing function flips the comparison. Rounding can shift values that sit exactly on the limit. For integer codes, round the lower bound up and the upper one down; an empty or complete code range needs no scan at all. Equality on a bucket function, such as year(t) = 2023, becomes a half-open range that also lets an index on t skip blocks.
Seen in KFR: 743228e 2018-11-12 Added the inverse conversion from loudness to energy and located the gate in the raw energy values rather than converting each stored value to a logarithm. • Also seen in Tantivy (tantivy-001): 694a056255 2023-03-27 Pushed range filtering below the offset and common-divisor transform: the bounds are mapped into the packed domain once, and packed values are compared with vector instructions. IP address columns were switched to 32-bit compact codes for the same reason. • e0b62e00ac 2025-12-29 A range that does not overlap the minimum and maximum of the column yields an iterator that is already finished. • 3bd8a6b4d1 2026-07-29 Precomputes histogram bucket boundaries for small ranges, so that a stored value is compared with boundaries and not converted to a time first. • Also seen in ClickHouse (clickhouse-018): b25847e998 2023-08-01 Replaces date conversions in filters with their preimage in the query analyzer. The changelog reports 8.5% more geomean throughput in the star schema benchmark on 160 hardware threads. • 8a68d51261 2023-12-02 Applies the same view to a generated source: the number table computes the wanted ranges from the filter and creates only those rows.

### kfr-027 — Generate sines, exponentials and ramps by vector recurrence
Lens: cpu-microopt · Source: KFR · Also: Filament, Eigen
Principle: Uniformly sampled exponentials and sinusoids satisfy a simple recurrence. Compute the first vector exactly, then step all lanes by the vector width with a constant multiplier or rotation.
Why it is faster: The library function is replaced by a few multiply-adds per vector. Stepping by the full width keeps lanes independent, and the rotation constants 2 sin²(d/2) and sin(d) preserve precision for small steps better than cos(d) does.
Applies elsewhere: Web / backend: Exponential back-off tables or decay weights over uniform time buckets. • Native / systems: Rotation matrices for evenly spaced angles, polynomial forward differences. • Audio / DSP / graphics: Oscillators, test tones, windows, frequency shifters. • Embedded: Avoids sine calls on cores without fast floating-point functions.
Watch out: Errors accumulate with length. Resynchronise with exact values at block starts, and note that random access needs a fresh start.
Seen in KFR: c9edbe9 2016-07-27 Reworked the generators for linear, exponential, sine and cosine-sine sequences, each with an exact sync and a cheap next step. • dfb5ea9 2020-02-20 Added a complex exponential generator with the same rotation. • Also seen in Filament (filament-095): 7ca508cb7 2020-06-29 Ambient occlusion computes one sine/cosine pair per fragment, then rotates it for each tap. • b57510cb3 2020-09-03 Refines the tap-location helper and the starting position. • d3f5164fc 2020-06-25 The depth-of-field ring gather steps around each ring with a 2x2 rotation. • 7ca508cb7 2020-06-29 Moved the ambient-occlusion spiral from sin/cos per sample to sin/cos per fragment, with the cosine and sine of the angle increment passed as a uniform. The author notes it is not necessarily faster everywhere, but sin/cos may cost more power or have longer latency. • b57510cb3 2020-09-03 When noise was added to the sample radius as well as the angle, the rotating direction was kept and only the radius term changed, so the per-fragment trigonometry stayed at one call pair. • Also seen in Eigen (eigen-126): 4562feccde 2026-11-05 Keeps the cosine minus one separate in the FFT twiddle recurrence. The comment says that rounding the sum before a long recurrence causes radial drift.

### kfr-033 — Search for the shortest instruction sequence at build time
Lens: compiler-build · Source: KFR
Principle: When a fixed transformation must be composed of a small set of cheap primitives, let a build-time search find the minimum chain. Increase the allowed length step by step until a solution is found.
Why it is faster: The search space is tiny and explored once by the compiler, while every run benefits from fewer shuffles. Describing power-of-two data permutations as permutations of index bits shrinks the problem to a few symbols.
Applies elsewhere: Web / backend: Precompute optimal migration or conversion paths among formats. • Native / systems: Peephole super-optimisation, addition chains for constant multiplication. • Audio / DSP / graphics: Lane shuffles for FFTs, transposes and pixel swizzles. • Embedded: Generate constant multiply-shift sequences offline.
Watch out: Compile time can explode with more primitives or depth, so set a limit and a fallback. Fewest instructions is not always fastest if all share one execution port.
Seen in KFR: e788b4e 2026-06-03 Added a compile-time planner that models shuffles as bit-index permutations and uses depth-limited search with a growing limit to obtain the shortest sequence of register operations.

### kfr-034 — Derive block width from register width times register count
Lens: simd · Source: KFR
Principle: The best unroll factor depends on how many values the machine can hold in registers, not only on vector length. Compute it from both properties and reserve room for temporaries.
Why it is faster: Too narrow a block leaves registers and execution units idle while latency is exposed; too wide a block spills to the stack. A formula adapts one source to 8, 16 and 32 register machines.
Applies elsewhere: Web / backend: The same thought applies to batching: size batches from measured capacity, not from a constant. • Native / systems: Portable vector libraries and matrix micro-kernels. • Audio / DSP / graphics: Pick filter unroll factors per target at compile time. • Embedded: Small register files need narrow blocks; a desktop constant would spill.
Watch out: The usable share depends on the expression. Inspect the generated code for stack spills in the heaviest kernels.
Seen in KFR: a84d826 2016-11-08 Replaced a multiplier chosen by 32-bit or 64-bit mode with a quarter of the total register capacity. • 68a33bc 2023-01-24 Corrected the register count for the NEON configuration, which automatically widens such blocks. • 139e471 2025-07-18 Chose 8-wide or 4-wide transpose tiles from the register capacity. The 6.3.0 changelog of the same day reports matrix transpose 10-30% faster. • 7c84907 2026-06-05 Computes FFT lane width as register bits plus register count bits, minus element, radix and one bit of headroom.

### kfr-035 — Run a serial cascade as a pipeline with one stage per vector lane
Lens: simd · Source: KFR
Principle: Filters in series cannot be vectorised over time because each output feeds back. Put each stage in its own lane: on every step the new sample enters lane 0 and each lane takes the previous output of the lane before it.
Why it is faster: All stages advance with one set of vector multiply-adds per sample, so K stages cost about the same as one until K exceeds the lanes. The price is a delay of K-1 samples, which can be hidden by priming before the block and saving the state at its true end.
Applies elsewhere: Web / backend: Software pipelining of dependent steps across independent requests follows the same pattern. • Native / systems: Cascaded checksums or state machines with equal per-stage code. • Audio / DSP / graphics: Equalisers and crossover filters built from second-order sections. • Embedded: Good fit for DSPs with small vectors; use K equal to the lane count.
Watch out: Needs identical stage structure. Short blocks spend much time on priming, and saved state must match the last real sample.
Seen in KFR: 7866df0 2016-06-29 First import (include/kfr/dsp/biquad.hpp) runs cascaded sections as vector lanes, padding missing sections with pass-through coefficients. • 54d9b5b 2016-08-25 Removed the K-1 sample delay by priming the lanes at the start of a block, flushing zeros at its end and restoring the state saved at the last real sample. • d307d15 2016-09-12 Accepts a run-time number of sections, rounding up to the next power of two up to 64.

### kfr-039 — Decompose a wide shuffle into two in-register permutes and a blend
Lens: simd · Source: KFR
Principle: If a shuffle of a multi-register value takes its results from only two registers, permute each of them separately and merge with a mask. Detect the case from the constant index list.
Why it is faster: The generic route writes the vector to memory and collects single elements, incurring many operations and store-forwarding delays. Two permutes and one blend stay in registers.
Applies elsewhere: Web / backend: Gather fields from two sources with two bulk projections and one merge. • Native / systems: Byte reordering in parsers and codecs. • Audio / DSP / graphics: Channel swizzles and add/subtract patterns in complex arithmetic. • Embedded: Table-lookup instructions with two source registers do it directly.
Watch out: If only one block is referenced, skip the blend. Crossing 128-bit halves can need a costlier permute on some x86 CPUs.
Seen in KFR: da09e68 2026-09-24 Added this decomposition to the generic shuffle back end, together with single-instruction blends where available, as part of a commit to improve performance on one compiler.

### kfr-040 — Fold a reordering pass into the pass that already loads and stores the data
Lens: memory-layout · Source: KFR · Also: PFFFT
Principle: If a computation pass is followed by a pure permutation, let the computation write its results straight to their final positions. It needs separate input and output buffers, because the destination slots may still hold unread input.
Why it is faster: A stand-alone permutation is one more full read and write of the array in a cache-hostile order, with no arithmetic. Merging it removes that trip; the addresses are the only thing that changes.
Applies elsewhere: Web / backend: Write rows in their final partition order while projecting them, instead of projecting and then repartitioning. • Native / systems: Combine pixel conversion with rotation or planar-to-packed reordering. • Audio / DSP / graphics: Deinterleave and apply gain in the same loop. • Embedded: Use the DMA address pattern of the output transfer to do the reordering.
Watch out: In-place callers still need the separate permutation, so both paths must be kept and tested. Scattered writes with a power-of-two stride can collide in cache sets.
Seen in KFR: 291c14f 2026-07-10 When input and output differ and the first half is a single pass, the butterfly writes directly to the bit-reversed row and the separate bit-reversal is skipped. Iterations come in pairs whose targets differ by only the top bit. • Also seen in PFFFT (pffft-025): 7adc48c 2026-11-25 Fused the output reorder with the finalising step: on M2 real float gained 3.5-13.3%, complex float 5.8-16.8%, real double 6.3-16.8%. • 2c03a16 2026-11-25 Fused the sweep in front of the first pass: +5.8-8.5% float and +6.9-12.5% double on a MediaTek phone core. • 1af0eb5 2026-11-25 Kept the separate sweep for small sizes, where the fused loop had been slower in cache on x86. • b0568e7 2026-11-26 After the shuffle sequence was fixed, fusing on x86 raised the gain from 15.6% to 26.7% on a Xeon 6975P-C and from 6.0% to 12.2% on an EPYC 7763. • 1089bf1 2026-12-07 Fused the interleave and deinterleave sweeps with the first and last pass, one sweep fewer in each direction.

### kfr-042 — Decide at plan time which buffer each stage reads so no final copy is needed
Lens: memory-layout · Source: KFR
Principle: A chain of stages alternating between output and scratch can end in the wrong one. Since some stages can also work in place, choose the in-place stages in advance so that the last one always lands in the caller’s buffer.
Why it is faster: A copy costs a full read and write of the data without progress. The choice depends only on the stage list and whether input equals output, so it can be computed once and stored as a bit mask. Execution then only tests a bit.
Applies elsewhere: Web / backend: Middleware chains that transform a body can alternate two pooled buffers and finish in the response buffer. • Native / systems: Multi-pass sorts and image pipelines. • Audio / DSP / graphics: Post-processing passes with ping-pong render targets ending in the swap chain image. • Embedded: Chains of filters where one buffer is the DMA output buffer.
Watch out: A stage marked as in-place-capable must really be so. Test odd and even stage counts, both with aliased and with separate buffers.
Seen in KFR: a525182 2023-11-10 Replaced a per-stage "to scratch" flag by precomputed masks, one for in-place and one for out-of-place calls, with an option that adjusts parity to eliminate the initial copy. • a29c799 2026-06-27 Gave the new FFT a true out-of-place path: the first pass reads the input and writes the output, with no copy before in-place processing.

### kfr-043 — Handle a circular buffer as at most two linear runs
Lens: memory-layout · Source: KFR
Principle: Any span in a ring buffer consists of one run up to the end and one from the start. Compute the two lengths once and use ordinary linear loops or block copies for each.
Why it is faster: Wrapping the index on every element adds a remainder or a branch and prevents vector loads. Two contiguous runs vectorise normally, and the buffer never needs shifting.
Applies elsewhere: Web / backend: Read log ring buffers or stream windows as two slices, for example with scatter-gather writes. • Native / systems: Queues, telemetry buffers, text gap buffers. • Audio / DSP / graphics: Delay lines, long FIR filters, granular synthesis. • Embedded: Set up two DMA descriptors instead of an interrupt per element.
Watch out: Very short runs near the wrap reduce vector efficiency. For small histories, mirroring the buffer or register shifting may be quicker.
Seen in KFR: 2046a9e 2016-11-08 The FIR filter with external state writes one sample into a ring and evaluates two contiguous dot products over reversed taps. • da1d09a 2017-04-04 The lock-free ring buffer transfers any amount with two block copies.

### kfr-044 — Follow permutation cycles with a small bitmap to transpose in place
Lens: memory-layout · Source: KFR
Principle: A rectangular matrix can be permuted in place by walking each cycle and moving elements along it. Mark visited positions in a bitmap, and use mirror symmetry so only half need marking.
Why it is faster: Extra memory drops from a complete copy to one bit per two elements, which often fits on the stack. Moving blocks rather than single elements along each cycle uses vector loads and makes better use of cache lines.
Applies elsewhere: Web / backend: Reorder huge arrays in a memory-limited worker without doubling its footprint. • Native / systems: In-place columnar conversion, disk block rearrangement. • Audio / DSP / graphics: Swap interleaved and planar layouts of large buffers in place. • Embedded: Rearrange frame buffers when no second buffer fits.
Watch out: Access along cycles is random and cycle lengths vary, which limits parallelism. If memory is available, an out-of-place tiled copy is normally faster.
Seen in KFR: f10ea53 2023-12-08 Transposes square sub-blocks first, then permutes blocks along cycles with a half-size bitmap, on the stack for small shapes, moving two mirrored positions together.

### kfr-045 — Store two-dimensional data in one flat block
Lens: memory-layout · Source: KFR
Principle: Replace an array of separately allocated rows by one contiguous array with a shape. Rows of equal length are then guaranteed by construction.
Why it is faster: One allocation replaces one per row, row pointers disappear and neighbouring rows are adjacent in memory. Validation that rows have equal length becomes unnecessary.
Applies elsewhere: Web / backend: Send matrices as a typed array and shape rather than nested lists. • Native / systems: Grids, adjacency matrices, dynamic programming tables. • Audio / DSP / graphics: Spectrograms, images, multi-channel buffers. • Embedded: Static two-dimensional arrays avoid heap fragmentation.
Watch out: Rows of very different length waste space; use offsets into one array there. Growing the row width needs a complete re-layout.
Seen in KFR: be49be6 2026-12-07 The spectrogram took nested vectors before and now takes a two-dimensional tensor, which also removed the check of each row’s length. The commit title calls it an optimisation.

### kfr-047 — Make allocation bookkeeping optional and leave it off by default
Lens: allocation · Source: KFR
Principle: Headers, reference counts and statistics attached to each allocation cost every user, though few need them. Offer them as a build option and forward to the platform allocator otherwise.
Why it is faster: Shared statistics counters are written on every call and move between cores. A header plus alignment slack enlarges each block. The plain path has neither.
Applies elsewhere: Web / backend: Enable request tracing or object tracking by sampling or flag, not for all traffic. • Native / systems: Debug allocators and leak checkers in test builds only. • Audio / DSP / graphics: Aligned sample buffers straight from the system allocator. • Embedded: Removing headers matters most when many blocks are small.
Watch out: Memory from one mode must never be released by the other; all linked modules need the same setting. Features that rely on size or reference count disappear with it.
Seen in KFR: 1cbd692 2025-10-07 Moved per-block size, reference count and global statistics behind a build option that is off by default, using the platform’s aligned allocation instead.

### kfr-049 — Divide parallel work into aligned chunks with a minimum size
Lens: concurrency · Source: KFR · Also: Filament, hashbrown, Box2D
Principle: Element-wise work can be split by index range among workers. Round chunk size up to the vector width and enforce a lower limit, letting the number of tasks fall if the data is small.
Why it is faster: Aligned borders keep all chunks but the last free of scalar tails. A minimum size prevents scheduling overhead from exceeding the work. Since the expression is evaluated by index, no intermediate copies are needed.
Applies elsewhere: Web / backend: Batch parallel jobs by a minimum number of records. • Native / systems: Parallel-for loops, SIMD kernels across a thread pool. • Audio / DSP / graphics: Offline rendering of long buffers, tiled image filters. • Embedded: Distribute work to a second core only above a threshold.
Watch out: Clip the last chunk to the data size. Stateful filters cannot be split like this, and chunk borders inside a shared cache line cause false sharing. If the range being split has already loaded its first block, keep that block and give away half of the rest. Also cap the count at a few blocks per worker, so that claiming overhead stays constant as the input grows.
Seen in KFR: f295399 2016-09-09 Added a partition function that divides evaluation of an output and input expression into indexed tasks, with a minimum of eight vectors and vector-aligned chunk size. • Also seen in Filament (filament-057): 4a269e37c 2021-06-04 Measured job overhead at 50 to 100 microseconds, raised the command-generation grain from 16 to 512 and runs inline up to that size. Culling became single-threaded, at about 100 microseconds for 4000 primitives on Pixel 4, since it needs about 10000 to benefit. • 921c2bcd6 2019-06-26 Prefilters small environment maps without threads below a work threshold, and does not wake workers for them. • bc0147592 2019-06-24 Requires 64 lines per job and never threads mirroring or mip generation; together with a special-case downsampler this doubled performance for small cube maps. • 111b3320c 2019-07-09 Changed the splitting loop so the last piece can never be smaller than the minimum. • Also seen in hashbrown (hashbrown-054): b69131afd3 2018-11-19 Adds parallel iteration, at first with its own code for cutting and trimming ranges. • 3a16cb00aa 2018-11-25 Creates a range iterator over groups with a split at group multiples; parallel iteration builds on it. • 7fc94f7d2c 2018-12-01 Corrects the computed end of the range and adds debug assertions on both halves. • 0f8d035391 2018-12-09 Rebuilds the parallel iterators on the shared range type. • Also seen in Box2D (box2d-073): ddfd9df727 2026-04-21 The new parallel loop targets four blocks per worker with a minimum range; the comment says this bounds the block count and keeps synchronisation overhead per block low. • 8c65dcb91a 2026-04-30 Uses the same rule to size solver blocks, and a stage with one block is executed directly without signalling the workers. • 85ac053840 2026-09-15 Raised the target from four to eight blocks per worker during a round of cache optimisation.

### kfr-050 — Split a long computation into steps the caller can spread over time
Lens: scheduling · Source: KFR
Principle: If a computation consists of stages with clear intermediate states, expose start and step functions besides the complete call. A caller with a strict deadline runs a few steps per period.
Why it is faster: Total work stays the same or rises slightly, but the peak per period falls. State between steps is just a stage number and buffer pointers, so suspending is almost free, without threads or context switches.
Applies elsewhere: Web / backend: Break long tasks on an event loop into chunks so requests keep flowing. • Native / systems: Incremental garbage collection, compaction or re-hashing. • Audio / DSP / graphics: Large convolution transforms spread over audio buffers; building acceleration structures across frames. • Embedded: Cooperative main loops without an operating system.
Watch out: Input and scratch must stay unchanged until completion, and the result arrives later. Stages of unequal length still cause uneven load.
Seen in KFR: b6d4e79 2025-06-15 Added a progressive DFT interface with start, step and a step count, plus a plan option that prefers a stage structure suited to stepping.

### kfr-052 — Use a self-sorting variant when a scratch buffer is affordable
Lens: signal-processing · Source: KFR
Principle: Some in-place algorithms leave the result scrambled and need a final reordering. An out-of-place version can move elements toward their final position in every pass, ending in natural order at the price of a second buffer.
Why it is faster: The scrambled access of the last reordering disappears, and each pass reads and writes in regular strides. The doubled footprint reverses the advantage once both buffers no longer fit in the fast cache levels, so it suits small and medium sizes.
Applies elsewhere: Web / backend: Merge sort between two buffers rather than in-place sorting with random swaps. • Native / systems: Radix sort with alternating source and destination arrays. • Audio / DSP / graphics: Stockham FFT in compute shaders, where scattered in-place writes are awkward. • Embedded: Only if RAM allows two buffers; otherwise keep the in-place form.
Watch out: Find the crossover per element size and CPU. The same project disables the variant on ARM.
Seen in KFR: a525182 2023-11-10 Added autosort radix-4 and radix-8 passes and used them for selected fixed sizes. The 5.2.0 changelog, dated later that month, reports DFT up to 40% faster than KFR 5 on x86. • 6ffc5b6 2023-11-15 Enabled the variant for single precision up to 2^14 points, while double precision keeps the in-place one.

### kfr-053 — Pack real data into a half-size complex transform
Lens: signal-processing · Source: KFR · Also: speexdsp, libvips, Eigen
Principle: A real sequence of length N can be reinterpreted as N/2 complex values, transformed once and separated afterwards. The separation uses the conjugate symmetry of real-input spectra.
Why it is faster: A complex transform of real data computes a redundant mirrored half. Packing halves the transform size and memory; the separation is one linear pass that handles bins k and N/2-k together.
Applies elsewhere: Web / backend: Waveform thumbnails, similarity search and seasonality detection on real series. • Native / systems: Large integer multiplication and real-valued correlation. • Audio / DSP / graphics: Audio spectra, image FFT along the first axis. • Embedded: Halves RAM for spectra on microcontrollers.
Watch out: Needs an even length. Decide how the two purely real end bins are stored, because a compact format forces special handling in later products. If the full spectrum is needed, fill the second half afterwards: the value at n - k is the conjugate of the value at k.
Seen in KFR: d467e80 2016-09-07 Added real-to-complex and complex-to-real transforms on a half-size plan with a vectorised symmetric post-pass. • f7a37bc 2026-06-28 Brought the same scheme to the new FFT, with the factor table generated once per plan. • Also seen in speexdsp (speexdsp-059): 810c282da8 2005-12-02 Imported an FFT library (libspeex/kiss_fftr.c) whose real transform runs a complex transform of half the length and separates the two parts, reading the real input directly as complex pairs. • c4b25a9625 2005-12-03 Made that transform available to the echo canceller through its FFT wrapper. • Also seen in libvips (libvips-088): 5494f610e2 2007-08-29 In the first import, im_fwfft.c uses the real-to-complex transform of FFTW and fills the other half by mirroring. The changelog in the file gives a 2x speed-up, and the ChangeLog gives the same for the inverse. • Also seen in Eigen (eigen-127): 3047988172 2009-05-23 Optimized the forward transform for real input of even length this way. Odd lengths are converted to complex input.

### kfr-054 — Precompute the part of a sum that cannot change within the block
Lens: signal-processing · Source: KFR
Principle: A partitioned convolution sums products of filter partitions with past input blocks. Only the newest block changes while it is being filled, so compute the sum over all older blocks once when the block starts.
Why it is faster: With P partitions, small calls would otherwise redo P spectral products each time. With the history cached, a call needs one forward transform, one product and one inverse, regardless of P. This allows output for each call without waiting for a full block.
Applies elsewhere: Web / backend: Cache the aggregate over closed days and add only today’s partial data on each request. • Native / systems: Incremental hashing or statistics over append-only segments. • Audio / DSP / graphics: Reverb and cabinet simulation, long equalisers. • Embedded: Smooths load only partly: the history sum still falls on the first call of each block.
Watch out: The first call of a block carries the cost of all partitions, so the worst case matters for real-time use. Invalidate the history when the filter changes.
Seen in KFR: 2277d66 2016-11-09 Added the zero-latency FFT convolution filter with the premultiplied history. • f3bc9bb 2020-02-20 Added shortcuts for the common cases of complete blocks and a single partition, plus complex signals.

### kfr-055 — Change the sample rate by using different forward and inverse transform sizes
Lens: signal-processing · Source: KFR
Principle: For ratios that are powers of two and long filters, transform a block, shape the spectrum, then invert at a different size. The spectrum is extended by mirroring for upsampling and truncated for downsampling.
Why it is faster: Direct filtering costs taps per output sample, while the block method costs a logarithmic number of operations. A zero-phase filter makes the gains real, halving the multiplications. After one conjugate mirror, further doublings of the spectrum are plain copies.
Applies elsewhere: Web / backend: Downsample long metric series for charts in blocks when high-quality anti-aliasing matters. • Native / systems: Image scaling by powers of two with large kernels. • Audio / DSP / graphics: Oversampling around a distortion stage, converting 48 kHz to 96 kHz. • Embedded: Only where an FFT is already on board and block latency is acceptable.
Watch out: It adds latency of up to a block, and block-edge samples must be discarded. Short filters are faster in polyphase form.
Seen in KFR: e4f1704 2026-03-10 Added an overlap-save resampler for power-of-two factors with forward and inverse plans of different size, real gains and copy-based spectrum mirroring.

### kfr-056 — Compute only the outputs you keep and only the inputs that are non-zero
Lens: signal-processing · Source: KFR
Principle: Rate conversion by L/M is defined as inserting zeros, filtering and discarding. Skip the fiction: for each kept output, find the matching filter phase and multiply just the real input samples.
Why it is faster: The literal form performs L times the filter length per input and throws most of it away. The polyphase form uses taps divided by L per output. Reducing the ratio by its greatest common divisor and tracking positions as integers keeps tables small and avoids drift.
Applies elsewhere: Web / backend: Compute only the visible page or requested time buckets, not the whole series. • Native / systems: Image scaling with precomputed weights per output column. • Audio / DSP / graphics: Sample-rate conversion, fractional delay, decimators. • Embedded: Decimation filters behind a sigma-delta ADC.
Watch out: Ratios with a large reduced L need big banks; interpolate between phases or use another method there.
Seen in KFR: 7866df0 2016-06-29 First import (include/kfr/dsp/resample.hpp) reduces the ratio by its divisor and takes one dot product per output from a per-phase filter bank. • 9d8fceb 2018-12-07 Refactored it around integer positions on a common grid, with helpers that map between input and output counts.

### kfr-057 — Compute only the wanted frequency bins with a two-term recurrence
Lens: signal-processing · Source: KFR
Principle: If just a few spectral bins are needed, run a second-order recurrence per bin instead of a full transform. Several bins can share vector lanes since each has its own coefficient and state.
Why it is faster: One bin costs one multiplication and two additions per sample, with two state values and no input buffer. The sine and cosine are needed only for the final correction. For one or a few bins of a long block this beats a transform; at 256 samples our test found no reliable gain.
Applies elsewhere: Web / backend: Check a time series for a daily or weekly cycle without a full spectrum. • Native / systems: Tone or vibration detection at known frequencies. • Audio / DSP / graphics: Dial-tone decoding, tuner, pilot-tone tracking. • Embedded: Processes samples as they arrive with a few bytes of state.
Watch out: Rounding errors grow for very low frequencies and long blocks. With many bins, the transform wins.
Seen in KFR: 7866df0 2016-06-29 First import (include/kfr/dsp/goertzel.hpp) contains the single-frequency form and one that evaluates a vector of frequencies in parallel lanes.

### kfr-060 — Make generic fallbacks report themselves in a diagnostic build
Lens: observability · Source: KFR
Principle: Code with specialised versions and a slow generic version silently uses the latter when nothing matches. Put a hook in each fallback that prints its signature in a special build and is empty otherwise.
Why it is faster: A profiler shows only that time is lost, not that a better version is missing. The hook lists exactly which type and size combinations need a specialised path. In normal builds it costs nothing.
Applies elsewhere: Web / backend: Count requests that miss the fast path, such as full scans or uncached renders. • Native / systems: Log type combinations that fall back to an interpreter or reflection. • Audio / DSP / graphics: Report formats converted by a slow generic route. • Embedded: Trace use of software floating point or unaligned access handlers.
Watch out: Printing from hot code floods the log; aggregate by signature. Do not ship a build with the hook active.
Seen in KFR: b6320ef 2019-02-21 Introduced the hook and placed it in the generic versions of vector operations. • 237db95 2019-03-13 Enabled it for the assembly test target. • da09e68 2026-09-24 Added a specialised path for shuffles that draw from two registers, and kept the hook in the remaining fallbacks.

### kfr-061 — Build optional per-stage timers into a staged pipeline
Lens: observability · Source: KFR · Also: libjpeg-turbo
Principle: Where a pipeline is a list of stage objects, let each accumulate its own time if a build option is set. Report the average per call next to the stage name.
Why it is faster: A total time does not show which stage to tune, and a sampling profiler blurs stages that share inlined code. Compiled-out timers leave release builds untouched.
Applies elsewhere: Web / backend: Per-middleware timing headers in development. • Native / systems: Query plans that show time per operator. • Audio / DSP / graphics: Per-effect load display, GPU timer queries per pass. • Embedded: Toggle a pin per stage or read the cycle counter.
Watch out: Timer calls disturb very short stages; average over many runs and compare the sum with an uninstrumented total. Print each stage's share of the total, because it limits the possible overall gain.
Seen in KFR: 3d44d1f 2026-03-24 Added a build option that records time per DFT stage and prints microseconds per invocation by stage and in total. • Also seen in libjpeg-turbo (jpegturbo-090): 7b844bfda6 2023-07-28 Related: the x86-64 SIMD functions received standard stack frames so that profilers can capture reliable backtraces, with fewer instructions in entry and exit code. • b0c5e0b573 2025-09-15 Introduced a build option that accumulates and prints the throughput of colour conversion, sampling, DCT, quantisation and entropy coding. • 231c68fbc6 2025-09-26 Renamed the option to describe profiling and documented it. • ac8443aa39 2026-02-05 Added total time and each algorithm's percentage, expressly to estimate the best-case speedup according to Amdahl's law. • ff920a8404 2026-03-24 Corrected the total time for decompression, which had come out near zero in a certain call sequence.
