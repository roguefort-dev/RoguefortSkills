# FFTW — technique cards (33)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### fftw-NNN " fftw.md

### fftw-001 — Choose the algorithm by timing candidates on the real machine
Lens: algorithms · Source: FFTW · Also: Faust, SLEEF
Principle: When many equivalent ways to compute a result exist and the best depends on size, layout and CPU, build candidates, time them on the actual problem shape and keep the winner as a reusable plan. It pays when the same shape runs many times.
Why it is faster: Cache sizes, associativity and pipeline details make paper estimates unreliable. Measuring includes all of them at once. The search cost is paid once and shared by every later execution.
Applies elsewhere: Web / backend: Time alternative query shapes or serializers at deploy and store the choice per workload. • Native / systems: Auto-tuned matrix, sort and hash kernels. • Audio / DSP / graphics: Choose block size and convolution method per session at load. • Embedded: Tune at the factory or first boot and keep the result in flash.
Watch out: Timing noise can select a poor plan. The search may overwrite its input buffers, so plan before loading data. The number of threads and writes past the cache are candidates too, timed separately for each pass.
Seen in FFTW: 53e8499d 2002-06-03 Started the planner: solvers offer plans for a problem and the planner compares them. • 97ebd8fa 2006-12-18 Handed a choice to the planner after a fixed new behaviour had slowed one case down. • 9771718d 2008-12-06 Let the planner try different buffer counts, since the best one differed on some Core 2 models. • Also seen in Faust (faust-091): 2ccbecd8fb 2016-09-08 Moved a class into the public headers that compiles a program with many combinations of options and measures each one. • 5b66ed2f2b 2016-11-14 Its measuring time is estimated automatically. • 2b41adedc2 2018-10-09 Build scripts for two targets got an option that searches the best compilation parameters and uses them. The class is still in the current source. • Also seen in SLEEF (sleef-044): 01032015f7 2017-02-07 Present in the first version of the transform library: each kernel exists with and without streaming writes and threads, all are timed for each step, and the plan notes the fastest. The estimate without measurement halves the cost of threads from 2¹⁴ points on. • 0aac2e875e 2018-05-01 Makes the streaming versions optional at build time, off by default at that commit; in the present code they are on by default for x86 only. From here on a plan no longer mixes: all its steps are either threaded or not.

### fftw-003 — Cut a search with cheap rules, then relax them only on failure
Lens: algorithms · Source: FFTW
Principle: Mark options as "almost never best" and leave them out of the first attempt. If that attempt finds nothing, repeat with fewer restrictions.
Why it is faster: Search cost grows exponentially with the number of options at each level. Removing hopeless ones early shrinks each level. The fallback keeps the search complete, so rules can be aggressive.
Applies elsewhere: Web / backend: Try indexed plans first, and full scans only when none qualifies. • Native / systems: Compiler pass search, path finding and constraint solving. • Audio / DSP / graphics: Try preset-like filter topologies before a general optimiser. • Embedded: Limit search depth and widen it only when the budget allows.
Watch out: A failed restricted search can itself be exponential. Make sure that infeasible cases fail quickly.
Seen in FFTW: 849fd22c 2002-09-15 Reworked the restriction flags into a partial order of impatience levels. • 1fcf2412 2005-03-05 Reduced the search space for pure copies and transposes. • 3c4889a0 2006-01-03 Added a pruning rule for estimate mode. • 54f4ad01 2009-07-11 Restored that rule for real transforms after it had been lost between releases. • f3edf46e 2011-09-03 Applied the same rules to threaded plans. • f004d764 2011-09-03 Restricted the "slow" mark to small sizes, because some lengths searched exponentially before the fallback was allowed.

### fftw-005 — Halve the longer side recursively until a tile is reached
Lens: algorithms · Source: FFTW
Principle: To visit a two-dimensional range with good locality at every cache level, split the longer dimension in half and recurse, stopping at a tile size. Turn the second recursive call into a loop.
Why it is faster: Each recursion level fits some cache, so L2 and TLB benefit without being named. Stopping at a sensible tile keeps call overhead small, and the loop form halves the number of calls.
Applies elsewhere: Web / backend: Process large pairwise comparisons in recursive blocks. • Native / systems: Matrix multiplication, N-body and dynamic-programming tables. • Audio / DSP / graphics: Large blurs and transposes across several cache levels. • Embedded: Divide work between scratchpad levels without tuning each.
Watch out: Recursion down to single elements is slow. The base tile needs a tight kernel.
Seen in FFTW: 924714d1 2003-05-11 Lowered the recursion cutoff and unrolled the base case by element size. • 20af4f67 2005-02-20 Turned the tail call of the recursive transpose into a loop by hand. • add19c2d 2005-02-24 Replaced the double loop over tiles by the recursive walk, which seemed better.

### fftw-006 — Transpose non-square data in place using blocks from the common divisor
Lens: algorithms · Source: FFTW
Principle: For an in-place transpose of n by m, use the greatest common divisor d to reduce it to small buffered transposes and one square block swap. If n and m are close, cut off the excess strip first. For large elements, follow the permutation cycles.
Why it is faster: Square swaps are simple and cache friendly, and the buffer is only a fraction of the matrix. Cycle following needs almost no memory but jumps around, which is harmless only when each element fills whole cache lines.
Applies elsewhere: Web / backend: Rearrange large typed arrays without doubling memory. • Native / systems: Out-of-core matrix files and array-of-structs conversion. • Audio / DSP / graphics: Rotate or de-interleave long recordings and big images. • Embedded: Rearrange buffers when no second copy fits in RAM.
Watch out: Coprime sizes give no divisor to exploit. If memory is available, an out-of-place transpose is simpler and usually faster.
Seen in FFTW: 9b5e15aa 2004-03-30 Added a version for matrices whose sides differ little. • 3cd770ca 2006-01-08 Generalised the cutting method so that it can call the divisor method. • 0cc1f20a 2006-09-23 Re-enabled cycle following as the best method for large elements, where cache lines are no issue and bookkeeping is negligible.

### fftw-007 — Do not measure until there is something to compare
Lens: laziness · Source: FFTW
Principle: When looping over candidates to find the fastest, hold back the first measurement. Time the first candidate only when a second one appears.
Why it is faster: Many problems have exactly one viable option, and timing it changes nothing. Measurements are the costly part of a search, so skipping them there removes most of the total.
Applies elsewhere: Web / backend: Score or rank results only if there is more than one. • Native / systems: Skip cost estimation when a single join order exists. • Audio / DSP / graphics: Skip quality analysis when just one encoder mode is allowed. • Embedded: Skip the sensor vote when one sensor is healthy.
Watch out: If the time is also needed by a parent decision, compute it on demand there.
Seen in FFTW: 2b54747f 2002-07-25 The first plan is timed only when a competing plan shows up.

### fftw-008 — Give plans a sleeping state and build tables only on activation
Lens: laziness · Source: FFTW · Also: Lucene
Principle: Separate choosing an object from preparing it for use. Candidates carry only sizes and references; tables and constants are computed when the winner is activated. If timing needs a table, use a cheap stand-in.
Why it is faster: A search creates many objects and discards nearly all. Building tables for each would cost more than the search. The two-state design makes discarded candidates almost free.
Applies elsewhere: Web / backend: Construct service clients only for the strategy that is selected. • Native / systems: Lazy index building and lazy JIT compilation. • Audio / DSP / graphics: Allocate voices or render targets when an effect is enabled. • Embedded: Power up and calibrate a peripheral only when it is selected.
Watch out: The first real use now takes longer. Provide an explicit activation call for latency-sensitive callers.
Seen in FFTW: 3c4889a0 2006-01-03 Stopped generating coefficient tables while measuring; placeholder values are used instead. • 76f7c555 2011-08-26 Moved the search for a modular generator to activation, because the planner spent much time on plans it then discarded. • Also seen in Lucene (lucene-061): e7202076b9 2026-06-10 Pattern queries collect their terms only when the scorer is built. The message names a sibling clause without matches as the case that gains; queries with a known number of terms still collect them early.

### fftw-009 — Memoise the search over subproblems by a hash of the problem
Lens: caching · Source: FFTW · Also: SLEEF
Principle: A recursive search meets the same subproblem along many paths. Compute a strong fixed-size signature of the problem once, and store the best solution under it.
Why it is faster: Memoisation turns an exponential tree into one evaluation per distinct subproblem. A fixed-size signature makes comparison cheap and avoids storing the whole problem as the key.
Applies elsewhere: Web / backend: Memoise query-plan fragments or permission checks by a digest of the inputs. • Native / systems: Build systems, instruction selection and game-tree search. • Audio / DSP / graphics: Cache designed filters by a hash of their parameters. • Embedded: Cache computed schedules keyed by a configuration checksum.
Watch out: Every input that affects the answer must go into the signature, including flags such as thread count. Time each promising beginning as a whole, so that the cache state one step leaves to the next is included.
Seen in FFTW: 9b91cf27 2002-06-06 Added memoisation to the planner. • dfaf4071 2002-08-30 Stored only which solver won, not the plan itself, and rebuilt plans on demand. • 4cae827e 2002-09-12 Hashed each problem once instead of at every table access. • 7fd8f4a4 2005-10-02 Made the planner survive signature collisions by retrying without the inconsistent entry. • Also seen in SLEEF (sleef-042): 01032015f7 2017-02-07 First version: every step size is timed alone at each level, and a recursive search takes the path with the smallest sum. • 0aac2e875e 2018-05-01 Changes the search so that several good paths are found and then timed as complete transforms. • e48e8a5826 2025-03-18 Rebuilds the planner: the cheapest beginning is extended, its cost is the time of the whole beginning together, and 32 complete candidates are timed again for longer. Without measuring, the costs still come from the simple rule of the first version, which prefers steps of size 3.

### fftw-010 — Save tuning results and tag them with the configuration
Lens: caching · Source: FFTW · Also: V8, SLEEF
Principle: Expensive search or calibration results can be exported and loaded by later runs. Store with them a hash of everything that makes them valid, and reject data that does not match.
Why it is faster: Start-up avoids the whole measuring phase. The configuration tag prevents a result found with other features or precision from silently giving a slow or invalid choice.
Applies elsewhere: Web / backend: Ship warmed caches or profile data with a build hash. • Native / systems: Persist compiled kernels and autotuner output. • Audio / DSP / graphics: Store shader pipeline caches keyed by driver version. • Embedded: Keep calibration in flash with a firmware version field.
Watch out: Results also depend on the CPU model. Include it if files can move between machines. Lock the file, read it again and add only the new entry, so programs that tune at the same time keep each other's results.
Seen in FFTW: e3063ad9 2003-01-15 Added a tool that turns saved results into a configuration with only the needed solvers. • a91a5295 2011-06-23 Stored a hash of the solver configuration in the file, because results from other builds caused confusion. • Also seen in V8 (v8-074): 37b2339813 2023-12-18 Functions that were optimised early and did not need a step back are remembered in data shared between contexts, and get a smaller budget next time: about 2% on Speedometer 2. The commit left this off; it became the default in May 2024 (89b98d343cc). • fd72b13ddb 2022-08-01 The fact that a function got simple machine code is stored with the cached code on disk, so the next start can compile it early in batches: about 2%. • Also seen in SLEEF (sleef-007): 01032015f7 2017-02-07 First version: measured plans can be saved to a file under the name of the processor and are loaded before a new measurement. • e48e8a5826 2025-03-18 The key now contains precision, kind, direction, threads and size. • 5933b7dfae 2025-03-21 In the automatic mode, which the caller must switch on, a new plan is added by reading the file, inserting the entry and writing it back under one exclusive file lock; otherwise plans stay in memory until the program saves them.

### fftw-011 — Keep durable and temporary cache entries in separate tables
Lens: caching · Source: FFTW
Principle: If a cache holds entries that must stay and entries that are dropped after each job, use two tables. Look in the durable one first and discard the temporary one as a whole.
Why it is faster: With one table, clearing temporary entries means scanning every slot. With two, dropping one is a single free, so its cost no longer grows with the durable part. Temporary entries also cannot overwrite durable ones.
Applies elsewhere: Web / backend: Separate request-scoped cache entries from process-wide ones. • Native / systems: Per-frame arenas next to persistent pools. • Audio / DSP / graphics: Keep per-block scratch apart from preset data. • Embedded: Use one RAM region per mission phase and reset the pointer.
Watch out: A miss now probes two tables. If misses dominate, merge the two filters or check the smaller table first.
Seen in FFTW: 446a3894 2005-01-09 Split the planner table in two; forgetting became a constant-time step, which speeds up the estimator when much saved data is loaded.

### fftw-012 — Share constant tables through a reference-counted registry
Lens: caching · Source: FFTW · Also: r8brain-free-src, SuperCollider
Principle: Tables that depend only on a few integers should exist once. Look them up by key, count users and free on the last release. Accept a larger existing table if a smaller one is its prefix.
Why it is faster: Sharing saves the computation and, more importantly, cache space: two stages using one table fetch its lines once. Prefix matching raises the hit rate further.
Applies elsewhere: Web / backend: Share compiled regexes, templates and time-zone data across requests. • Native / systems: Intern lookup tables and font metrics. • Audio / DSP / graphics: One sine or window table for all plugin instances. • Embedded: Place common tables once in flash.
Watch out: The registry needs a lock if objects are activated from several threads. Never modify a shared table. Keep whatever a call writes in work buffers from a free list; their number then follows the users at one time.
Seen in FFTW: 4d3d49e4 2002-07-13 Shared the tables of the prime-size algorithm between plans by integer key. • c1c28b63 2002-07-21 Allowed a table to be shared by plans that need fewer rows of it. • bc377e92 2004-03-22 Ignored a field that some table kinds do not use when comparing keys. • Also seen in r8brain-free-src (r8brain-027): 2a330295b3 2013-08-15 The first import has a pool of transform objects for each length, guarded by a lock. • 26f847bf05 2026-08-17 Split the read-only set-up from the objects, with one shared set-up for each length. The message reports memory savings and faster initialisation. The default transform no longer needs a work buffer after this change. • Also seen in SuperCollider (supercollider-028): f0d4f47a33 2002-09-06 Present since the import: window and cosine tables are held in static arrays indexed by the logarithm of the transform size. • 51ea10ac1f 2007-10-01 The rewrite of the FFT units extends the window array by the kind of window; as before, all sizes are created when the plugin is loaded.

### fftw-013 — Replace a big table by two square-root-sized ones
Lens: lookup-tables · Source: FFTW · Also: fmt
Principle: If f(a + b) can be derived from f(a) and f(b), split the index into high and low bits and store one table for each. Combine the two entries with one operation.
Why it is faster: Storage and set-up drop from n entries to about two times the square root of n, so both tables fit in L1. Each lookup costs one extra combine step, here a complex multiplication, and one rounding.
Applies elsewhere: Web / backend: Split a large id-to-offset map into page and slot tables. • Native / systems: Modular exponentiation with fixed bases, CRC combine tables. • Audio / DSP / graphics: Phasor generation for long transforms and chirps. • Embedded: Fine sine from a coarse and a fine table in little flash.
Watch out: The combine step adds rounding error. Hold the tables in higher precision than the result. For rounded table values, compare every recovered entry with the true value at build time.
Seen in FFTW: 9bc90955 2003-05-15 Used two smaller coefficient tables in the general twiddle step. • de2f6ff5 2005-12-21 Added a faster coefficient generator. • 3c4889a0 2006-01-03 Used the square-root-sized table when internal precision exceeds that of the data, so that no accuracy is lost, and direct sine and cosine otherwise. • Also seen in fmt (fmt-019): 2768af2388 2018-04-29 Kept only every eighth cached power of ten for the shortest-float algorithm. • 0c8ffe9b0f 2020-09-18 Offered a compressed cache in which entries are recovered with a ratio of 27, next to the full table. • 1882a7a2c1 2022-01-12 Chose a rounding for the cache under which the separate table of recovery errors became unnecessary. • a731c73fd5 2025-11-23 Made the full table the default unless size is optimised; the changelog gives roughly 10 to 25% faster float formatting and 22.07 ns against 29.55 ns per value in its benchmark.

### fftw-014 — Store a few coefficients and compute the rest by multiplication
Lens: lookup-tables · Source: FFTW
Principle: When a kernel needs many powers of one base, load a logarithmic subset and form the others by products inside the kernel. Choose this version for large tables only.
Why it is faster: Out of cache, loading coefficients competes with the data for bandwidth. A few multiplies are cheaper than cache misses. In cache the full table wins, because loads are nearly free.
Applies elsewhere: Web / backend: Recompute cheap derived columns instead of reading them from storage. • Native / systems: Compute powers or offsets rather than loading them in out-of-cache loops. • Audio / DSP / graphics: Long FFTs and polynomial evaluation in shaders. • Embedded: Useful when tables sit in slow flash.
Watch out: Each derivation multiplies the error a little. Keep chains short and check accuracy at large sizes.
Seen in FFTW: e7434c44 2002-08-16 Added a policy that stores about log base 3 of the coefficients. • c5ef4a2d 2002-08-17 Tried finding the cheapest derivation with dynamic programming over addition chains. • 155f07c4 2005-03-15 Scheduled the derivation before the main kernel: smaller code everywhere and slightly faster on PowerPC. • b187b797 2006-02-12 Brought this style to SIMD kernels with separate real and imaginary vectors.

### fftw-015 — Keep a small table of index multiples
Lens: lookup-tables · Source: FFTW
Principle: When a kernel reads elements at many multiples of a run-time stride, precompute the products once per plan and index through the table. Use it where multiplication or address arithmetic is slow.
Why it is faster: Address calculation takes integer units and registers. A load from a tiny, always-cached table may be cheaper, and it fits into an addressing mode. On CPUs with fast multiplication there is no gain.
Applies elsewhere: Web / backend: Precompute column offsets of a row format when the schema loads. • Native / systems: Interpreters: store resolved offsets rather than recomputing. • Audio / DSP / graphics: Tap offsets of a multi-tap delay. • Embedded: Cores without a fast multiplier gain most.
Watch out: Many current CPUs do not need this. Measure, since extra loads can also slow things down.
Seen in FFTW: 81a965e9 2006-02-10 Enabled the table on x86-64: faster on Pentium 4 and no visible difference on AMD. • f31fffd3 2006-09-23 Kept a compiler from copying the table to the stack before each loop.

### fftw-016 — Remove index wrapping from the inner loop
Lens: branching-fast-paths · Source: FFTW
Principle: If a loop steps through a table with a stride and wraps around, first make the wrap branch-free. Better, store the values in the order in which they are read.
Why it is faster: A wrap test driven by a stride is hard to predict, and each miss costs more than the arithmetic. A table in access order needs neither test nor modulo and is read sequentially, at the price of more memory.
Applies elsewhere: Web / backend: Precompute the visiting order for a round-robin schedule. • Native / systems: Hash probing and ring buffers: use masks or split loops. • Audio / DSP / graphics: Wavetable and polyphase filter reads. • Embedded: Split ring-buffer loops at the wrap point.
Watch out: The ordered table can grow to n squared entries. Use it for small n and the masked form beyond.
Seen in FFTW: 0bd6af88 2002-07-15 Replaced the unpredictable branch by a masked subtraction. • 105268f3 2003-05-16 Then removed the wrap altogether by storing coefficients in the order of use.

### fftw-018 — Multiply modulo p by doubling and conditional subtraction
Lens: cpu-microopt · Source: FFTW
Principle: When the product would overflow and no wider type exists, build it bit by bit. Double and add, and keep each value below p with one compare and subtract.
Why it is faster: Division is one of the slowest integer operations. The loop needs only shifts, adds and compares, one round per bit of the smaller factor. When the product fits, a direct multiply and remainder is still better.
Applies elsewhere: Web / backend: Consistent hashing or ids modulo a large prime without big integers. • Native / systems: Number theory helpers on 64-bit values without a 128-bit type. • Audio / DSP / graphics: Index permutations for prime-length transforms. • Embedded: Cores without a divide instruction.
Watch out: x + x may overflow. Compare with p - x before adding. With a double-width type, that is faster. Twice the modulus must fit in the integer type, or the doubling step overflows. Measured for this catalogue on a Ryzen 9 7900X: it ran at 0.04-0.79x of a product and remainder in 128 bits. Without a 128-bit product it was 1.4-2.0x as fast as cutting one factor into pieces that fit into 64 bits when the modulus had 62 bits; with a modulus of 40 bits or fewer the pieces were 1.2-15x faster.
Seen in FFTW: e1959cad 2005-12-24 Replaced the recursive version, which used division, by this loop. It works for any modulus up to the largest integer.

### fftw-019 — Get the last partial block by clamping, not dividing
Lens: cpu-microopt · Source: FFTW
Principle: To find how many items block i holds, subtract its start from the total and clamp to the block size. No division or remainder is needed.
Why it is faster: The clamp takes a multiply, a subtract and two compares, a few cycles in all. Divisions cost tens of cycles, which matters in helpers called for every partner of every process.
Applies elsewhere: Web / backend: Page and shard sizes, upload part lengths. • Native / systems: Work splitting among threads. • Audio / DSP / graphics: Last partial tile or audio block. • Embedded: Transfer chunk length in DMA drivers.
Watch out: i * block may overflow for large i. Use a wide or signed type.
Seen in FFTW: 7079b521 2011-08-19 Made the block-size helper of the distributed code 10x faster; it was being called an enormous number of times.

### fftw-020 — Generate straight-line kernels and simplify them symbolically
Lens: compiler-build · Source: FFTW
Principle: Write a small program that evaluates the algorithm on symbols, builds an expression graph, simplifies it and prints code. Fixed-size kernels then come from one description rather than from hand tuning.
Why it is faster: With the size known, all loops, indices and trivial multiplications vanish. A domain-aware simplifier finds shared terms and sign changes that a general compiler may not touch in floating point. The price is code size and compile time.
Applies elsewhere: Web / backend: Generate serializers and validators from a schema. • Native / systems: Small fixed matrix, hash and parser kernels. • Audio / DSP / graphics: Generate DCT, filter and resampler kernels per size. • Embedded: Unrolled codec kernels tailored to one chip.
Watch out: Large kernels overflow the instruction cache and registers. Generate only sizes that measurements justify.
Seen in FFTW: 9a85d188 2002-06-02 The first import contains the generator: genfft/fft.ml builds the expression and genfft/algsimp.ml folds constants, collects factors and shares equal subterms. • 6dbfe38e 2005-04-06 Added an optional split-radix algorithm to the generator. • 1a4a3dcb 2007-04-24 Added kernels for sizes such as 20 and 25: 10-20% faster for round decimal sizes, at 10-30% more library size.

### fftw-021 — Order straight-line code by cutting its dependency graph in halves
Lens: compiler-build · Source: FFTW
Principle: For long blocks without branches, split the dependency graph into an input half and an output half, order each half recursively and emit one after the other. Where registers are plentiful, adjust the order for latency.
Why it is faster: Bisection keeps values close to their uses at every scale, so few must be spilled for any register count. It needs no machine model. Latency scheduling lengthens lifetimes and helps only with many registers.
Applies elsewhere: Web / backend: Order a task graph depth-first so intermediate results are freed early. • Native / systems: Code generators for crypto, matrix and codec kernels. • Audio / DSP / graphics: Order nodes of an audio or render graph to reuse buffers. • Embedded: Reduce spills on cores with few registers.
Watch out: The compiler may reorder the code again. Compare spill counts at different optimisation levels.
Seen in FFTW: 9a85d188 2002-06-02 The first import (genfft/schedule.ml) already orders kernels by recursive partitioning. • ca5556ba 2003-07-09 Kept each sum next to the difference of the same operands; the SSE2 library shrank by 1%. • e823de6c 2003-07-09 Turned that ordering on for fused multiply-add code, where it seemed to help. • d0b93533 2005-02-24 Kept loads and stores of real and imaginary parts together to help with conflicts out of cache. • 6d85298a 2006-01-08 Added a latency-aware pass for processors with many registers, using a latency of 4 for scalar and 8 for SIMD code.

### fftw-022 — Stop a compiler rewrite that makes generated code slower
Lens: compiler-build · Source: FFTW · Also: meshoptimizer, ScyllaDB, Stockfish
Principle: If the compiler turns a kernel into something slower, block that one rewrite. Lower the optimisation level for those files, or make the value opaque, for example by combining it with a zero the compiler cannot prove.
Why it is faster: Heuristics for ordinary loops misfire on huge straight-line blocks: they create dozens of induction variables, spill them all or break up fused operations. A targeted barrier leaves everything else optimised.
Applies elsewhere: Web / backend: In managed languages, split huge functions that the JIT gives up on. • Native / systems: Per-file flags for generated parsers, crypto and codecs. • Audio / DSP / graphics: Per-kernel compiler attributes or shader hints. • Embedded: Tune optimisation level per file for flash and speed.
Watch out: Such fixes age with compiler versions. Note the reason and re-test at each upgrade. A pass that joins narrow stores or loads can defeat store forwarding, so test such a pass by itself. Copies of large hot functions for constant arguments are such a rewrite; watch code size and instruction cache misses after compiler upgrades.
Seen in FFTW: 8ce45c13 2003-04-12 Rewrote the fused multiply-add helper because the obvious form let one compiler split shared products. • 321304bb 2005-01-09 Turned off a compiler option that destroyed fused operations. • 584fa85e 2005-01-09 Went back to plain -O for kernels on IA-32, faster than -O2. • 9ad39d1c 2005-02-05 Reduced another compiler from -O3 to -O because the code was faster. • 2707963b 2005-02-06 Changed the stride by an unknown zero each iteration: slightly faster with one PowerPC compiler, much faster with another, and separate copies of kernels could go. • f31fffd3 2006-09-23 Used the same idea against copying a stride table to the stack. • Also seen in meshoptimizer (meshopt-067): cd53d2c173 2017-06-05 Rewrote clamps so they map to min/max instructions or at least to branches that are fully predictable. • 2e06eba95f 2025-03-13 Used strict comparison so that the pattern matches the hardware maximum instruction. • d0dda2a089 2025-07-18 Hid a mask from known-bits analysis after a compiler release switched to unsigned conversions; the regression was 20-25% on color filters. • 06e31ffabe 2025-10-09 Reordered a doubling so that the compiler would not replace a float multiply by a costly integer one. • e27b32c743 2025-11-06 Forced a stack store to stop Clang from vectorising scalar rotates; about 40% faster on Graviton 3. • 476953be37 2026-02-04 Requested full inlining of the decoder because MSVC inlining heuristics failed on it. • 1801e3ea13 2026-02-05 Masked with a 32-bit constant to avoid a 10-byte immediate load. • Also seen in ScyllaDB (scylladb-055): 04ad07b072 2021-12-07 Switched off the pass that joins scalar operations to vector ones for clang. On a Zen 3 processor the benchmark rose from about 226,000 to 228,000 operations per second, although the number of instructions rose too. • c519857beb 2021-12-07 Moved -O3 in front of the special options, because it had switched the pass on again when it came later. • Also seen in Stockfish (stockfish-082): c41c9bb973 2026-04-02 Adds the option for one compiler. Its new version had been 4.46% slower than the previous one, and is 0.97% faster with the option. The message reports about 50% more instruction cache misses without it. • 8ddea72917 2026-07-16 Does the same for the compiler on another system; the author sees about 1% and calls the machine unreliable for benchmarks.

### fftw-024 — Transpose two vectors in registers and store them whole
Lens: simd · Source: FFTW
Principle: When results leave the kernel in the wrong lane order, combine two result vectors with a 2 x 2 transpose and write full aligned vectors. That replaces several partial stores.
Why it is faster: Partial stores use one store slot for each half or quarter vector, and stores are scarcer than arithmetic. Two shuffles in registers halve the store count. The kernel must produce outputs in pairs.
Applies elsewhere: Web / backend: Encode records in groups so full words are written. • Native / systems: Column-to-row conversion and matrix kernels. • Audio / DSP / graphics: Interleaving stereo or RGBA output. • Embedded: Use store-pair or store-multiple instructions.
Watch out: On cores with a single shuffle port and two store ports, partial stores can win. Decide per target.
Seen in FFTW: 9c79c521 2003-03-27 Specialised kernels for contiguous vector access. • bf8b613b 2005-02-09 Stored vectors in pairs with an implicit 2 x 2 transpose, after a huge speedup in a kernel changed by hand. • fa8ee16c 2005-02-10 Made pairing a choice per SIMD target. • e98f888b 2012-11-21 Used the 2 x 2 transpose for AVX, which seemed to help single precision on Sandy Bridge.

### fftw-025 — Finish an odd count with a vector step whose lanes alias
Lens: simd · Source: FFTW
Principle: If the loop handles two items per vector and one is left, run the same kernel with a lane stride of zero. Both lanes read the same item and write the same result to the same place.
Why it is faster: No scalar copy of the kernel is needed, which saves code and instruction cache. The last step costs one vector iteration, the same as two items. It is valid because both writes carry equal values.
Applies elsewhere: Web / backend: Pad a batch API call by repeating the last item. • Native / systems: Overlapping final vector in copy and compare routines. • Audio / DSP / graphics: Handle an odd channel by processing it twice. • Embedded: Avoid a scalar tail to save flash.
Watch out: It works only for overwriting results. Accumulating updates would be lost or counted twice, and in-place kernels must load before storing.
Seen in FFTW: 4c0bf026 2006-12-23 Used this to run four-way SIMD, two complex numbers at a time, on odd iteration counts.

### fftw-026 — Use the three-operand form when inputs are needed again
Lens: simd · Source: FFTW
Principle: Some instruction sets offer a masked form that overwrites an input and an unmasked form with a separate destination. If inactive lanes do not matter, use the unmasked form.
Why it is faster: An overwriting instruction needs a register copy first if the input is still live. Butterfly code reuses nearly every input, so those copies add up. Computing unused lanes is harmless when they are never stored.
Applies elsewhere: Web / backend: Compute defaults for all rows and mask only on write. • Native / systems: AVX-512 and SVE kernels with a partial last vector. • Audio / DSP / graphics: Compute all pixels of a quad and discard at output. • Embedded: Mask only the store in Helium tail loops.
Watch out: Unused lanes may raise floating-point exceptions or hit slow denormals. Zero them if that matters.
Seen in FFTW: 332007f2 2020-09-09 Switched add, subtract and multiply on SVE to unmasked three-address instructions as an experiment, to be reverted if it did not help.

### fftw-027 — Copy strided data into a small contiguous buffer before working on it
Lens: memory-layout · Source: FFTW · Also: x264, OpenBLAS, NumPy
Principle: For columns or other large-stride access, copy a batch into a compact buffer, run the kernel there and copy back. Size the batch so that whole cache lines are used and the buffer stays in cache.
Why it is faster: Large power-of-two strides map many elements to a few cache sets, so lines are evicted before reuse. The copy touches each line once and the kernel then sees unit stride. Two cheap copies replace repeated misses.
Applies elsewhere: Web / backend: Extract the needed columns of a batch of rows into arrays before computing. • Native / systems: Pack matrix blocks before multiplication. • Audio / DSP / graphics: Vertical image filters and column FFTs. • Embedded: Copy from external RAM into tightly coupled memory first.
Watch out: At small strides the copies are pure loss. Offer the unbuffered path too and choose by stride. A compile-time constant stride for the scratch buffer also simplifies addressing. Look first for a parameter of the routine that describes the layout, such as a transposed flag; then no copy is needed.
Seen in FFTW: e2aae81e 2002-06-09 Added buffered transforms. • b1ca7461 2002-07-12 Raised the buffer limit to 64 KiB, a big difference for large 2D transforms. • 77095257 2005-02-19 Made the batch grow with the kernel radix, arguing from line size and cache size. • 495b9d76 2005-03-01 Added a direct solver that reads through a buffer. • 562882d5 2005-03-06 Wrote straight to the output when its stride is already small, and copied back only otherwise. • 983a3c8a 2007-01-20 Increased buffer sizes to follow larger caches. • Also seen in x264 (x264-073): 8f05dffc45 2006-02-27 Copied the current macroblock to small source and reconstruction buffers with fixed strides, to improve cache coherency and reduce stride computations. • c48882dd3f 2008-03-01 Simplified the assembly predictors that could now rely on a constant stride. • 87132ed66f 2008-04-12 Copied the left neighbour column from the previous block's scratch buffer rather than from the large plane. • Also seen in OpenBLAS (openblas-060): 342bbc3871 2011-01-24 Present at the start: the triangular solve for one vector copies a strided vector to a page-aligned buffer, works there and copies the result back. • 7f910010a0 2014-09-04 The matrix-vector kernel gathers groups of 8 strided input values into a small dense array before each kernel call. • Also seen in NumPy (numpy-069): ea037770e0 2012-11-12 dot passes a column-ordered matrix to BLAS with the transposed flag; until then such an operand was copied into row order first. The message speaks of a significant speed-up. • f10429192b 2025-03-09 matmul copies operands or an output with gaps into one temporary block and calls BLAS where it had used plain loops; the message says large speed advantages at least for larger matrices.

### fftw-028 — Space buffers off the power of two
Lens: memory-layout · Source: FFTW
Principle: When several working arrays are used together, choose the distance between them so that it is not a multiple of a large power of two. Add a few elements of padding, keeping SIMD alignment.
Why it is faster: Equal offsets in arrays spaced by a power of two fall into the same cache set and evict each other. A small skew spreads them over different sets at the cost of a few unused bytes.
Applies elsewhere: Web / backend: Pad typed-array rows in native modules that work on columns. • Native / systems: Leading dimension choice for matrices, thread stacks and pools. • Audio / DSP / graphics: Delay lines, FFT work areas and image row pitch. • Embedded: Offset DMA buffers in small direct-mapped caches.
Watch out: Alignment requirements limit the possible skew. Check that vector loads stay aligned.
Seen in FFTW: e2aae81e 2002-06-09 Spaced the batch buffers with a fixed remainder modulo 8. • 9c7a7d3c 2005-02-26 Swapped the buffer dimensions so copies are contiguous, and added two to the batch size so that it is not a power of two.

### fftw-029 — Transpose in tiles, through a buffer when strides conflict
Lens: memory-layout · Source: FFTW · Also: Polars
Principle: Split a transpose or strided copy into square tiles whose source and target fit in cache together. If the stride causes set conflicts, copy each tile through a small contiguous buffer.
Why it is faster: A plain loop has one side with a miss per element. A tile reuses every line for several elements. With limited associativity even a tile can evict itself, and the buffer restores the effect.
Applies elsewhere: Web / backend: Pivot rows to columns in batches of a few hundred rather than whole tables. • Native / systems: Matrix transpose and row/column format conversion. • Audio / DSP / graphics: Image rotation by 90 degrees, planar conversion. • Embedded: Rotate a frame buffer tile by tile in internal RAM.
Watch out: Small matrices do not need it. Buffer size and tile size must agree or the buffer overflows. Measured for this catalogue on a Ryzen 9 7900X: for square matrices of 1,000 rows and more whose rows do not begin near a multiple of 4 KB apart, the buffer ran at 0.45-0.79x of tiles turned in registers (kfr-014)
Seen in FFTW: 2a7b91a4 2005-02-20 Added a buffered recursive transpose. • 24a0b716 2005-02-22 Added buffering to in-place transposes and moved the copy routines into shared files. • e94240f1 2005-02-23 Dropped the purely cache-oblivious version, since it fails under associativity conflicts. • 203fc564 2005-02-24 Offered tiling both with and without the buffer. • fdabdfc4 2005-02-24 Derived the tile size from cache size, element size and the number of tiles held at once. • 000c5f8a 2006-01-07 Let the planner choose among plain, tiled and buffered copies. • Also seen in Polars (polars-074): f4a0556851 2026-05-06 Exporting columns to a row-major array uses a cache-blocked transpose; column-major output is still a straight copy per column.

### fftw-030 — Reorder loops and tables together so both are read sequentially
Lens: memory-layout · Source: FFTW
Principle: If one loop order makes data sequential but the coefficient table strided, swap the loops and regenerate the table in the new order. Both streams then have unit stride.
Why it is faster: Sequential streams use every byte of a cache line and are easy to prefetch. Rearranging a precomputed table costs nothing at run time, so there is no reason to accept a strided one.
Applies elsewhere: Web / backend: Order columns and index entries the way the main query scans them. • Native / systems: Matrix kernels with packed coefficients. • Audio / DSP / graphics: Filter-bank weights stored in processing order. • Embedded: Lets flash prefetch buffers work at full rate.
Watch out: If other code uses the same table, it needs its own copy or the same order.
Seen in FFTW: b83dec51 2003-05-18 Swapped the two dimensions in the table to allow sequential access to data and coefficients. • 581a8347 2004-03-25 Did the same in the real-data version.

### fftw-033 — Keep finished threads waiting for the next job
Lens: concurrency · Source: FFTW
Principle: Creating a thread per parallel section is slow. Let a worker return to an idle list after its job and sleep until it gets new work. Create one only if the list is empty.
Why it is faster: Thread creation needs system calls, a stack and scheduler work; waking a sleeping one is much cheaper. Short parallel sections therefore become worthwhile. Idle threads cost memory only.
Applies elsewhere: Web / backend: Use a pool for CPU-bound tasks instead of a worker per request. • Native / systems: Parallel loops in libraries that lack OpenMP. • Audio / DSP / graphics: Persistent render threads woken once per block. • Embedded: Static tasks waiting on a queue rather than created on demand.
Watch out: Idle workers must be stopped at library unload, and a fork leaves them behind. Real-time threads need the right priority.
Seen in FFTW: 6f653292 2006-10-22 Introduced a pthread version that recycles threads. • 303349e1 2006-11-04 Used condition variables instead of semaphores, with less overhead on the author's Linux machine. • bfaec2f1 2008-10-30 Simplified the scheme: take an idle worker from a queue or create one.

### fftw-034 — Let the host application run your parallel loops
Lens: concurrency · Source: FFTW
Principle: A library should accept a callback of the form "run these n jobs and return". Hosts with their own scheduler can then use their workers for the library too.
Why it is faster: Two thread pools in one process oversubscribe the cores, which causes context switches and cache loss. With one scheduler, nested parallel work is balanced together.
Applies elsewhere: Web / backend: Accept an executor in client libraries instead of creating one. • Native / systems: Numeric and compression libraries inside task-based programs. • Audio / DSP / graphics: Run plugin work on the host's audio thread pool. • Embedded: Run library work on existing tasks rather than new ones.
Watch out: The callback must return only when all jobs are finished. A job that blocks can deadlock a small host pool.
Seen in FFTW: f1ad19cd 2019-07-26 Added an internal hook that replaces the loop which starts the jobs. • 8a9236c4 2019-09-16 Made it a public function that works with both threading backends.

### fftw-036 — Pick a batch size that divides the total
Lens: scheduling · Source: FFTW
Principle: If a batch that divides the item count exists near the ideal size, use it. That leaves no remainder, so only one prepared kernel or plan is needed.
Why it is faster: A remainder needs its own code path, set-up and table, and runs at poor efficiency. A slightly smaller batch costs little by comparison, as performance is flat near the best size.
Applies elsewhere: Web / backend: Choose page or chunk sizes that avoid a tiny last request. • Native / systems: Loop unrolling and thread chunking. • Audio / DSP / graphics: Match the internal block to a divisor of the host buffer size. • Embedded: Pick DMA burst lengths that divide the frame.
Watch out: Do not go far below the ideal size just to avoid a remainder. Keep a lower limit.
Seen in FFTW: d49ea8d1 2007-01-20 Searched for a buffer count that divides the vector length, down to a quarter of the limit, so that a single child plan suffices. • bbfa5e2c 2008-12-08 Skipped candidates whose buffer count comes out the same as an earlier one.

### fftw-038 — Exchange small messages through intermediates in log rounds
Lens: networking · Source: FFTW
Principle: In an all-to-all exchange with tiny messages, send combined messages to partner groups and forward the rest in later rounds. Switch to direct exchange once messages exceed a tuned size.
Why it is faster: Every message has a fixed cost. Direct exchange sends about p squared messages, the relayed one about p log p. Each byte travels several times, so the method loses when bandwidth dominates.
Applies elsewhere: Web / backend: Relay or batch many small cross-shard calls through a coordinator. • Native / systems: Shuffle stages with many partitions and little data. • Audio / DSP / graphics: Combine meter and control updates of many voices into one message. • Embedded: Aggregate sensor readings at tree nodes in a mesh network.
Watch out: The switch point depends on the network. Measure it, and allow for the extra memory at relays.
Seen in FFTW: 9fa6c37e 2006-09-19 Added a transpose with O(p log p) messages by repeated halving. • 0129b315 2007-01-11 Replaced it with a more general recursive solver. • 22544bfe 2007-01-19 Added a message-size rule, so that it is used only for small messages.

### fftw-039 — Exchange data in fixed pairs with one reusable buffer
Lens: networking · Source: FFTW
Principle: For a large all-to-all, let every process meet one partner per round in a schedule without conflicts. A single block-sized buffer is enough to do it in place. For equal blocks, use the library's regular operation.
Why it is faster: One partner at a time avoids many senders flooding one receiver. Memory stays at one block instead of a full copy. Equal sizes also let the library choose tuned algorithms.
Applies elsewhere: Web / backend: Rotate which shards sync with each other during rebalancing. • Native / systems: Cluster shuffles and distributed matrix transposes. • Audio / DSP / graphics: Swap buffers between GPUs in pairs. • Embedded: Time slots for nodes on a shared bus.
Watch out: A slow partner delays the whole chain. For a number of processes that is odd, someone idles in each round.
Seen in FFTW: e1b970b7 2006-09-19 Called the equal-block exchange where possible, in case the implementation optimises it. • b5399f68 2007-01-10 Named the solver after its pairwise scheme, which also works out of place.

### fftw-042 — Reset the upper register halves before leaving wide-vector code
Lens: platform · Source: FFTW · Also: libjpeg-turbo, simdutf, libsodium
Principle: On x86, end every function that used 256- or 512-bit registers with the instruction that clears their upper parts. Do this before returning to or calling code that may use older 128-bit instructions.
Why it is faster: Some cores save or merge the upper halves when old-style instructions follow, which costs many cycles or creates false dependencies. The clearing instruction is almost free. A single missed exit can slow down unrelated code.
Applies elsewhere: Web / backend: Relevant for native extensions called from a JIT or interpreter. • Native / systems: Hand-written assembly and intrinsics with mixed flags. • Audio / DSP / graphics: Plugins that share a thread with unknown host code. • Embedded: Not needed on ARM; the general rule is to restore shared unit state.
Watch out: Compilers insert it for intrinsics but not for inline assembly. Check the disassembly at every exit. Do not place the clearing instruction inside a hot loop. A compiler may omit the clearing before local helper calls, so check those as well as returns.
Seen in FFTW: 1ed535ea 2011-06-20 Added the instruction at the end of AVX kernels, following the Intel manual. • eba07c46 2018-02-19 Added it to AVX-512 kernels, where it had been left empty, after a user pointed to the manual. • Also seen in libjpeg-turbo (jpegturbo-039): a7c2f97939 2016-07-08 Removed all transitions between AVX and SSE code that Intel's emulator tool could detect in the AVX2 routines. • Also seen in simdutf (simdutf-066): 5769e54a 2026-10-13 GCC with -fipa-ra omitted the clearing before scalar routines in the same file; each such call caused two assists on recent Intel cores. Converting 80 bytes of ASCII went from 113 to 15 ns on an i7-12700H. Clang was not affected. • Also seen in libsodium (libsodium-028): f361d1ccec 2016-05-16 Clears the upper halves at the beginning of the assembly routines for Curve25519. Message: "On Linux, with dynamic linking, upper AVX registers are not 0, which introduces a massive performance penalty due to state transitions." • 263101cfaf 2016-05-17 One day later the old instructions in these routines are replaced by their forms in the new encoding, and the clearing instruction is removed again.

### fftw-043 — Calibrate measurements with work like the work being measured
Lens: observability · Source: FFTW · Also: Skia, Go, Faust, SLEEF
Principle: Find the shortest reliable interval by timing a kernel of the real type, not an artificial loop. Repeat each candidate until it runs longer than that interval.
Why it is faster: Artificial loops can trigger CPU behaviour of their own and give a wrong resolution. Intervals that are too short are dominated by timer overhead and pipeline effects, so the ranking becomes random.
Applies elsewhere: Web / backend: Warm up and calibrate with real requests rather than an empty endpoint. • Native / systems: Micro-benchmark harnesses and autotuners. • Audio / DSP / graphics: Calibrate CPU meters with an actual DSP block. • Embedded: Check timer overhead with the shortest real routine.
Watch out: Longer intervals make tuning slower and more exposed to interrupts. Take the minimum of several runs. Measure the cost of the clock first and choose the loops so that it stays a small fixed share. Predict the next number of rounds from the last run plus 20%, multiply before dividing, and cap the growth at 100 times. Wake sleeping worker threads before the clock starts, so their start is not counted.
Seen in FFTW: 1a544576 2006-01-15 Used a transform as the unit of work instead of pointer chasing, whose interplay with cache-hit speculation on the Pentium 4 is hard to predict. • 23b1bf3e 2013-01-12 Raised the minimum interval to 5000 cycles on x86-64. • Also seen in Skia (skia-129): f372321de3 2014-06-25 Added a new benchmark program that estimates the timer overhead, loops until it is at most 0.0001 of the measurement and takes 10 samples by default. The message says it finishes 4-5x sooner than the old one on a workstation and about 2x on a Nexus 5. • Also seen in Go (golang-207): a12cc71980 2014-06-24 Lowers the reserve from 50% to 20% and adds a step at 3 to the rounding; the benchmarks of the packages shown finish in 25% to 31% less time. • 03a79e94ac 2019-03-11 Stops rounding the number, multiplies before dividing and keeps the limit of one billion; the packages shown finish in 11.64% to 25.38% less time. • 0e1b98993e 2025-08-31 Ends a newer form of the loop when the limit has been reached. Before, very short benchmarks went through the slow control code in each round, which falsified their results. • Also seen in Faust (faust-089): 5b66ed2f2b 2016-11-14 The class that searches for the best compiler options estimates its timing parameters automatically. • b9a035c073 2026-09-04 A round of 48000 frames lasted only 48 microseconds for a test of one nanosecond per frame. The first pass showed two tests at 3.8 and 2.5 times the other generator, although both were equal when measured again alone. A round now repeats until it lasts 100 ms. • Also seen in SLEEF (sleef-048): 0aac2e875e 2018-05-01 Times each complete candidate plan twice and keeps the lower time. A small parallel routine starts all threads before the measurement; the repetitions follow from the size of the transform. • e48e8a5826 2025-03-18 Introduces the doubling: repetitions grow until a minimum time is reached, 0.1 ms in the search and 1 ms for the finalists; every count is run twice and the lower time counts. • 9e9d1af51a 2025-03-19 Runs only the final count a second time, and uses the same method for 2D transforms.
