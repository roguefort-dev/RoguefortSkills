# dav1d — technique cards (50)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### dav1d-NNN " dav1d.md

### dav1d-001 — Thread a linked list of the interesting elements through the output array itself
Lens: algorithms · Source: dav1d
Principle: If a first pass finds the nonzero elements of a sparse array and a second pass must visit them, store in each such slot the value together with the index of the previously found one. Use spare bits of the slot; the second pass follows the chain.
Why it is faster: The second pass costs time proportional to the number of nonzeros, not to the scanned range, and has no "is it zero" branch to mispredict. No separate index list needs memory.
Applies elsewhere: Web / backend: Collect dirty rows as an intrusive list while scanning instead of filtering the array again. • Native / systems: Free lists inside unused slots, sparse set iteration and dirty page chains. • Audio / DSP / graphics: Link active voices or non-silent bins during analysis for the synthesis pass. • Embedded: Works without extra RAM when the element type has unused bits.
Watch out: The slot must have enough free bits for value and index, and slot 0 must be safe as the terminator. The list visits elements in reverse order of discovery. Measured at 0.76 to 0.91x of the plain loop when 95% of the elements are non-zero.
Seen in dav1d: a92e307f17 2021-01-29 Stores token and previous nonzero index together in the coefficient array, so the sign and dequantisation pass visits only nonzero coefficients. The packing is done without a branch by one multiplication and masks.

### dav1d-003 — Collapse runs of identical inputs into one weighted step
Lens: algorithms · Source: dav1d
Principle: If a scan calls a pure function on neighbouring cells and coarse objects make many cells identical, compare each cell with the previous one. Process a run once, with its length as a weight.
Why it is faster: Comparison of a small record is far cheaper than projection and search. The saving equals the redundancy in the data, which grid storage of large objects makes high.
Applies elsewhere: Web / backend: Group identical consecutive log lines, events or cache keys before processing. • Native / systems: Run-length execution in column stores and coalescing of adjacent IO requests. • Audio / DSP / graphics: Merge equal adjacent spans in rasterisation or repeated automation values. • Embedded: Coalesce identical sensor readings before transmitting.
Watch out: The function must be pure and adding a weight n must equal n separate additions, including saturation and list-full behaviour.
Seen in dav1d: 028ea64cab 2026-08-11 Emits one weighted candidate per run. Across an 8-stream corpus, 77.5% of all scanned cells were bit-identical to the previously scanned one; the message proves that the result is exact. • 5f6776542c 2026-11-27 Skips the computation of global motion vectors when the transformation is the identity.

### dav1d-004 — Use a stable insertion sort for lists of a handful of elements
Lens: algorithms · Source: dav1d · Also: CRoaring, Stockfish, V8
Principle: For candidate lists bounded by about eight entries, a plain insertion sort is hard to beat. It needs no calls and ends quickly when the input is nearly sorted.
Why it is faster: Its cost is proportional to the number of inversions, and it touches one or two cache lines. Bubble-style passes compare the same pairs again and move each element by swaps.
Applies elsewhere: Web / backend: Useful in hot paths where a comparator callback would dominate a library sort. • Native / systems: Base case in larger sorts; also for small priority lists. • Audio / DSP / graphics: Sorting lights, voices or draw calls that hardly change per frame. • Embedded: Small, no recursion and predictable stack use.
Watch out: Quadratic in the worst case. Keep a hard bound on the size, and preserve stability if the format depends on it. Measured at 0.72 to 0.90x of a bubble sort that stops early, on nearly sorted lists of 3 to 8 items. Against a library sort, the inline version also saves the call and the comparison callback.
Seen in dav1d: df3e7b9422 2026-11-27 Sorts the motion vector candidates, at most eight entries, with a stable insertion sort. • Also seen in CRoaring (croaring-021): f5a708c500 2026-07-31 The library sort in the tail of the vector union took 53% of its cycles at 64 elements, 80 to 130 ns per call. Unions became 2.75 times faster at 8 values per container, 1.78 times at 64 and 1.40 times at 256. • Also seen in Stockfish (stockfish-015): 4dd7fccfd1 2009-10-15 Replaces the library sort by an own insertion sort, a bit faster on the typical small move lists and with the same order as a stable library sort. • Also seen in V8 (v8-023): 66a3f1e94d 2026-04-27 The optimising compilers replace the sort of arrays with up to 16 elements and a given compare function by such a loop. The project needed two attempts to land it. • cf6b459a11 2026-05-11 Two weeks later it corrected cases in which the compare function changes the array, and arrays with undefined values.

### dav1d-005 — Compute related statistics together and slide the window
Lens: algorithms · Source: dav1d · Also: libvips
Principle: If several window sums run over the same data, keep them in one loop. Carry the previous samples and their squares in local variables rather than loading and recomputing them for every position.
Why it is faster: Data is streamed through the cache once instead of once per statistic. Each square is computed once instead of once for every window position that contains it.
Applies elsewhere: Web / backend: Compute count, sum and maximum in a single reduce over large arrays. • Native / systems: Fuse loops over the same column; rolling hashes and moving averages. • Audio / DSP / graphics: RMS and peak in one meter loop; mean and variance for local contrast. • Embedded: One pass over a sample buffer is often all the time there is.
Watch out: For wide windows use add-new, subtract-old running sums, but beware of drift in floating point. With integer input both sums stay exact, so they never need a restart; clamp the variance at zero before the root.
Seen in dav1d: e413c8ed87 2020-10-21 Merged the box sum and the box sum of squares into one function with sliding locals for both. • bcebc7bd89 2020-10-21 Reduced the memory used by the same filter code. • Also seen in libvips (libvips-007): 5494f610e2 2007-08-29 In the first import, im_stdif.c keeps both sums while it moves along a line, and updates them by the columns that leave and enter.

### dav1d-008 — Point at constant defaults instead of copying them for each job
Lens: laziness · Source: dav1d · Also: Wasmtime
Principle: If a job starts from a constant table and usually writes its own copy later, keep a pointer that can refer to the read-only original. Copy only at the point where private data is created.
Why it is faster: A copy per job of tens of kilobytes disappears, and the shared constant stays in cache for all threads. It costs one level of indirection.
Applies elsewhere: Web / backend: Share frozen default configuration and merge only when a request overrides something. • Native / systems: Copy-on-write environment, locale or option tables. • Audio / DSP / graphics: Voices can point at a factory wavetable until the user edits it. • Embedded: Keep defaults in flash and copy to RAM only when changed.
Watch out: Code that writes through the pointer now faults or changes the shared defaults. Make the pointer type read-only.
Seen in dav1d: 0f7a97ba90 2018-12-09 Default probability tables are read straight from constant data, without a copy per frame. • Also seen in Wasmtime (wasmtime-066): a25f7bdba5 2022-01-28 The array of runtime functions is no longer copied into each instance; starting a module with one function went from 1.9 to 1.7 microseconds. • b438617e12 2022-02-11 The list of signature numbers is shared between all instances of a module. The message gives 5 to 10% less start time for rustpython and SpiderMonkey, and expects one more load for checks of indirect calls.

### dav1d-009 — Decide once per frame whether a stage has any work
Lens: laziness · Source: dav1d
Principle: If the settings can switch off a stage or a colour plane entirely, compute a small mask of active parts at frame start. Skip the task, its line backups and its synchronisation when the mask is empty.
Why it is faster: Checks deep in the loops still pay for tasks, copies and progress updates around them. A test at the top removes all of it.
Applies elsewhere: Web / backend: Leave out whole middleware for routes that do not use it. • Native / systems: Resolve feature flags at the start of a batch. • Audio / DSP / graphics: Remove inactive nodes from an effect graph and avoid empty render passes. • Embedded: Power down unused peripherals or sensor pipelines per mode.
Watch out: Consumers that expect copies or progress from the stage must know that it was skipped, or they wait forever.
Seen in dav1d: f84c24c90c 2026-11-27 Computes the active planes once at frame start; disabled frames skip the tasks, the line copies and the progress synchronisation. • e570088de1 2019-10-03 Checks once per frame whether restoration is off, instead of once per superblock row. • 581ba402f9 2026-12-06 Skips building chroma masks if chroma filtering is off, with the check hoisted to one place. • b7d7c8ce18 2019-10-10 Checks the filter levels before calling the mask code. • 6385cde2d0 2020-01-24 Skips the direction search when the primary strengths are zero, and the filter if it would be a no-op.

### dav1d-010 — Back up shared pixels only if the neighbour will be modified
Lens: laziness · Source: dav1d
Principle: An in-place filter keeps original border samples for the next cell. This is needed only if the current cell really changes them and the next cell will read them. Look one cell ahead and track what has already been saved.
Why it is faster: Backups run for every cell even in frames where most cells are skipped. A flag test costs far less than two small copies per plane.
Applies elsewhere: Web / backend: Snapshot state for undo only when the next operation is destructive. • Native / systems: Copy-on-write and before-images in databases. • Audio / DSP / graphics: Save the backbuffer region under a sprite only if something will be drawn. • Embedded: Save registers or context only for tasks that change them.
Watch out: The state logic is easy to get wrong at the first and last cell and after gaps. Compare against the version that always copies.
Seen in dav1d: 5595102721 2019-10-22 Does not back up pixels if the next block is not filtered. • d2c94ee1d8 2019-10-07 The same for restoration units. • 5f7f8ff5b6 2025-12-28 Tracks the saved state per plane as flags; (previous ^ flag) & flag gives the planes that still need saving. • 8cad67744f 2026-11-27 Looks ahead in the mask of the next block and skips the unused right-edge backups.

### dav1d-012 — Compute the base value inside the final step, not as a separate fill
Lens: laziness · Source: dav1d
Principle: If a second step overwrites everything the first has written and uses only a scalar from it, let the second step compute that scalar. Choose between the plain and the combined version before starting.
Why it is faster: The redundant fill writes the whole block to memory and the next step reads it back or overwrites it. Removing it also removes a call and the temporary buffer that carried the value.
Applies elsewhere: Web / backend: Do not write a default record and then update it; build the final one and write once. • Native / systems: Avoid zero-initialising a buffer that is about to be filled. • Audio / DSP / graphics: Skip clears of render targets that get fully covered. • Embedded: Saves flash writes when combining erase, default and update.
Watch out: The fill may have side effects for partially covered blocks. Check that the second step truly writes all elements.
Seen in dav1d: 9c4d778250 2018-10-11 Computes the DC value inside the chroma-from-luma prediction, which "removes the splat of pixels that are then overwritten". • f4ad2720ec 2018-10-13 Sends the case of a zero alpha to the ordinary DC predictor. • 74c9802f42 2018-09-29 Removed the row buffer that passed the DC value.

### dav1d-013 — Compress a lookup table by storing small offsets from a predictable base
Lens: lookup-tables · Source: dav1d
Principle: If a table value is always close to something you can compute, store only the difference, in as few bits as its range needs. Strip index bits whose effect can be handled with arithmetic.
Why it is faster: A large two-dimensional table misses the cache when it is used rarely between other work. A table of a couple of lines stays resident, and the reconstruction is a shift, a mask and an add.
Applies elsewhere: Web / backend: Ship delta-encoded lookup data for time zones or character classes. • Native / systems: Rank/select structures, Unicode tables and jump offsets. • Audio / DSP / graphics: Store window or curve tables as differences from a linear ramp. • Embedded: Table size often decides whether it can live in fast RAM.
Watch out: Verify the packed table exhaustively against the simple loop, and assert the limits (here at most three set bits).
Seen in dav1d: 4c844317b7 2026-10-19 Replaced the bit scan by such a table: 1792 bytes for the plain rank-by-mask table became 114 bytes. Whole-decoder gains of 4.6% and 1.0% on the two test sets; all 504 reachable pairs were checked against the loop.

### dav1d-015 — Shift, negate or halve table values so they fit the narrowest type
Lens: lookup-tables · Source: dav1d
Principle: Look at the range of a constant table. Subtracting from a constant, changing the sign convention or indexing by i/2 often makes the values fit in 8 bits. Undo the mapping in the arithmetic, where it is often free.
Why it is faster: The table takes half or a quarter of the cache lines and loads directly as packed bytes in vector code. The binary shrinks too.
Applies elsewhere: Web / backend: Ship numeric tables as Uint8Array data with a scale and an offset. • Native / systems: Opcode, state machine and property tables. • Audio / DSP / graphics: Curve and window tables with implied offset or sign. • Embedded: Direct saving of flash and data cache.
Watch out: Check extremes: -128 has no positive counterpart in int8, and sign extension must happen before the correction.
Seen in dav1d: 8fd5dc3a5c 2020-03-27 Negates the filter coefficients so that 128 becomes -128 and fits a signed byte. • 205b723e56 2019-01-18 Stores 256 - x so the self-guided table fits in unsigned bytes. • f813285c1d 2019-01-13 Halves a derivative table from 90 to 44 entries by indexing with half the angle. • ba3caee62b 2023-05-11 Stores enum values as bytes in tables, saving about 16 kB. • ffc4e01c25 2021-02-06 Changed initialisation tables for wedge masks to bytes.

### dav1d-018 — Precompute the answers for a fixed recursive structure
Lens: lookup-tables · Source: dav1d
Principle: If a recursive traversal always follows the same shape and each node needs facts derived from its position, build a static tree of answers once. The traversal then carries a pointer to its node.
Why it is faster: Availability tests on coordinates need several comparisons and masks at each node. Loading a precomputed byte from the current node replaces them and removes unpredictable branches.
Applies elsewhere: Web / backend: Compile a route or permission tree once, then walk it per request. • Native / systems: Decision tables for recursive block layouts, tries and state machines. • Audio / DSP / graphics: Quadtree and BVH traversals with precomputed neighbour or child order flags. • Embedded: A constant tree in flash replaces repeated coordinate logic.
Watch out: Works only for a fixed shape. If the tree is large, a compact formula or a bitmask per level may use less cache.
Seen in dav1d: e2892ffa2d 2018-09-04 The initial import already builds such a tree in src/intra_edge.c, with neighbour availability flags for each partition shape and chroma layout; the block traversal follows it. • af0375ca35 2019-05-17 Small clean-up of the function that builds the tree.

### dav1d-019 — Tabulate a small-domain function when its parameters change
Lens: lookup-tables · Source: dav1d · Also: Tantivy, libvips, Lucene
Principle: If a function of a value with few possible levels also depends on settings that change rarely, compute it for all levels when the settings change. The inner loop does one lookup.
Why it is faster: It moves shifts, minimum and maximum operations from per-edge to per-setting frequency. A table with 64 entries takes one cache line of bytes.
Applies elsewhere: Web / backend: Cache formatted labels or prices per currency when the locale changes. • Native / systems: Precompute the shift and mask of each size class when the configuration loads. • Audio / DSP / graphics: Gamma, dither or velocity curves rebuilt when a control moves. • Embedded: A 64-byte table in RAM saves arithmetic on every sample.
Watch out: Every path that changes the setting must trigger the rebuild. For cheap functions, vectorised arithmetic can beat a lookup. Measured: 1.2 to 1.3x in serial code, but only 0.06 to 0.18x of vectorised arithmetic in bulk loops of 4,096 elements or more. An attribute with a wide range can first be stored as a one-byte code on a logarithmic scale, which makes a 256-entry table possible. A table for 16-bit values pays only if far more values than 65,536 are looked up after each build.
Seen in dav1d: e2892ffa2d 2018-09-04 The initial import computes the inner and outer limits for all 64 filter levels per sharpness value (src/lf_mask.c). • Also seen in Tantivy (tantivy-046): cde4c391cd 2018-03-21 Moved the one-byte length codes with their 256-entry table into a module; the table is exact up to 40 and grows geometrically after that. • b7f8884246 2018-03-22 Introduced BM25 scoring with the length-dependent part computed for all 256 codes when the query weight is created. • f88b7200b2 2025-11-26 Shares that table between scorers through a reference count and avoids a copy for each boost. • Also seen in libvips (libvips-037): 5494f610e2 2007-08-29 In the first import, im_sharpen.c puts the whole sharpening curve into a table over the range of differences. • 955a5a97cc 2017-11-26 Read the sRGB tables directly in the loop, about 2x faster than through a function that clips. • 05d80c09c9 2025-05-23 Linearised rendered SVG with a 16-bit table instead of a gamma step. • ed1b938bf4 2026-06-11 Used 256-entry tables for flattening 8-bit images: 82 ms to 79 ms on black and to 80 ms on other colours. • Also seen in Lucene (lucene-076): c413656b62 2019-12-09 The table holds the inverse of the length factor, and the formula is rewritten so that it needs no doubles. The comment explains that the new form stays monotonic with floats, which skipping by maximum scores needs.

### dav1d-021 — Unroll a loop into straight decisions when the bound is always the same
Lens: branching-fast-paths · Source: dav1d
Principle: If all callers satisfy a fixed relation between the parameters, a variable-length loop runs a small known number of steps. Assert the relation and write those steps out.
Why it is faster: The loop condition, the counters and one exit test per step vanish. The remaining branches depend only on data.
Applies elsewhere: Web / backend: Validation loops over fixed-arity tuples can become direct checks. • Native / systems: Fixed-size matrix, hash and key comparison loops. • Audio / DSP / graphics: Filters with a constant number of taps or stages. • Embedded: Straight code gives constant and shorter interrupt times.
Watch out: The assertion is part of the optimisation. A future caller with another ratio would decode garbage without it.
Seen in dav1d: 6f7e5cb38e 2020-12-02 Simplified the sub-exponential decoder this way, using the fact that n >> k is always 8.

### dav1d-022 — Hoist an optional feature test out of the loop and simplify the common path
Lens: branching-fast-paths · Source: dav1d · Also: Embree
Principle: If a per-element table or weight is usually absent, test this once and run a loop without it. Then check which clamps and checks are unnecessary in the reduced case and drop them too.
Why it is faster: It removes a load and a multiply per element, and it narrows the value range, so the clip can go. Two simple loops also give the compiler better scheduling than one loop with conditions.
Applies elsewhere: Web / backend: Skip localisation, masking or permissions per row if the request needs none. • Native / systems: Hoist optional predicates and null-bitmap checks out of scan loops. • Audio / DSP / graphics: Separate loops for unity gain, no mask or opaque alpha. • Embedded: Decide configuration once per frame and not per byte.
Watch out: Two loops must be kept in step. Assert the range claim that justifies the missing clamp. A counter kept while items are added tells whether any of them uses the feature, so the choice needs no scan.
Seen in dav1d: 989057fb39 2021-01-29 Represents "no quantisation matrix" as a null table and gives this common case its own loop without the multiply and the clip. • Also seen in Embree (embree-043): 0d5bac1fd4 2014-06-04 Built kernels with and without the filter callback, and 9e363a4080 added the template switch to more triangle tests. • 3dae79bacb 2019-11-22 Counts geometries with filter functions in the same reduction as the other counts, so that asking is one comparison. • 756ff3510f 2025-06-27 Added specialization constants for motion-blurred instances in the SYCL code: about 50% in embree_forest_sycl. 40466c7858 did the same for curves. • a33e6ee64d 2026-12-04 Made both instance checks depend on the feature mask so that the compiler can remove them. The message reports one Cycles kernel about 79% slower on a B580 when that failed.

### dav1d-024 — Split a filter by which parameters are zero and simplify each version
Lens: branching-fast-paths · Source: dav1d · Also: astc-encoder, SVT-AV1
Principle: A kernel with several optional terms has common cases where one term is zero. Write one loop per case and drop the steps that only the full case requires. Choose the version once before the loop.
Why it is faster: Fewer taps are loaded and multiplied, and steps such as final clamping disappear if the simpler sum cannot overshoot. The decision costs one branch per block.
Applies elsewhere: Web / backend: Compile query or template variants without unused clauses. • Native / systems: Specialise comparison, copy and hash loops by nullability or stride. • Audio / DSP / graphics: Separate shader variants for no shadow, no fog, or mono. • Embedded: Build only the variants your product uses.
Watch out: The number of variants doubles with every parameter. Specialise what measurements show to be common. Measured: 1.6 to 3.0x with one active term, no gain when both are active. Properties of the data, such as opaque, grey or equal weights, can choose the version too if one test per block finds them.
Seen in dav1d: eaaf221868 2020-01-27 Three paths by strength values; clipping is only needed when both are non-zero, an uncommon case. The message calls the result significantly faster. • 361a3c8ee2 2020-01-28 The same split on ARM: Cortex-A53 8x8 from 1847.5 to 1459.3 cycles. • 1bd078c2e5 2020-02-12 AVX2 path for blocks with all edges available: 8x8 from 214.1 to 195.9, 4x4 from 91.0 to 75.7. • b33f46e8d9 2020-02-13 ARM 8-bit path for the same most common case: Cortex-A53 1454.6 to 1160.0, for about 3 KB more code. • c290c02e80 2021-02-10 Separate functions for the 5x5, 3x3 and mixed restoration filters, chosen up front. • Also seen in astc-encoder (astcenc-015): d3af6d0c55 2026-11-21 Adds an opaque version of the error loop, chosen when both the block and the endpoints have full alpha. • 7a70218db0 2026-11-07 Adds a version for grey blocks that leaves out two channels and copies the result at the end, which keeps the output bit-exact. • 8993092df9 2026-11-29 Adds versions for the case that all channel weights are one, chosen through a function pointer. • f3f514da5c 2022-03-06 Adds a version for blocks with a single partition. • Also seen in astc-encoder (astcenc-022): f4a6c62778 2021-06-01 Skips the interpolation of weights for grids that have one weight per texel. • 9bf7bc8dbd 2022-03-14 Adds a version with two taps for grids that are reduced along one axis only. • Also seen in SVT-AV1 (svtav1-127): d648bcd6cf 2024-07-24 Adds a four-tap path to the horizontal Neon filter, ported from libaom. • 7bcd02cb2a 2024-07-24 Adds the same to the two-dimensional filter. • 24f834542f 2024-09-12 Adds a path for two taps in both directions; the taps are multiples of 8 and are divided first, so no intermediate rounding is needed.

### dav1d-025 — Split a loop into start, middle and end so the middle has no conditions
Lens: branching-fast-paths · Source: dav1d · Also: Skia, libjxl
Principle: If border handling is needed only for the first and last few iterations, run those with the general code and the rest with a loop that has no edge tests. Use the general code for everything if the row is shorter than both borders.
Why it is faster: A condition within the tap loop blocks auto-vectorisation. The middle loop becomes a plain fixed-tap filter that the compiler can vectorise.
Applies elsewhere: Web / backend: Handle the first and last page of a list apart from the bulk. • Native / systems: Stencils, string search and alignment prologues. • Audio / DSP / graphics: Convolution and resampling over block borders. • Embedded: Avoids a compare per tap on cores without branch prediction.
Watch out: Short inputs take the slow path; if they are frequent, padding the row is better. Test widths around both borders. Measured: no gain on rows of 4 elements. For a linear walk, the borders follow from one division, and the outer parts become plain fills. Phases of a window that slides in and out may be empty or change their order when the input is shorter than the window.
Seen in dav1d: a149f5c3c0 2024-12-14 Restructured the C horizontal Wiener filter in this way: 1.3x to 2.0x faster with Clang than the preceding rewrite, for 9 KB more code; widths under 6 use the fully conditional loop. • Also seen in Skia (skia-061): 5eb158d84d 2011-04-15 Splits the clamped span of a linear gradient into the parts before, inside and after the range; linear gradients became 4x faster by the message. • Also seen in Skia (skia-062): d71732a5ba 2013-07-30 GPU blur split into left and right margins with clamping and a centre without it. • ed73e9e3f6 2024-06-07 Fills a blur with strict and fast regions for mirror and repeat too. One animated scene went from 2.33 to 1.38 ms at sigma 5 and from 2.93 to 1.33 ms at sigma 0.4. • Also seen in Skia (skia-063): d3f6e893df 2014-08-26 Moved a calculation that does not change out of the inner loop of the high-quality image filter: about 15% on one bicubic benchmark. • d5fa77ff6a 2015-10-28 Broke the conditions of the box blur into separate loops: about 15% on one blur benchmark, and the message says it allows cropping without a performance loss. • Also seen in libjxl (libjxl-041): dbbe2e2663 2022-03-28 Added a no-edge-cases version of the predictor, used where a row is far enough from the top and a pixel is far enough from both ends. The commit also speeds up the inverse squeeze transform with vectors. • 779328a308 2023-07-13 Did the same split for rows decoded with the weighted predictor: two pixels at each end use the general code when there is more than one row over them and the row is wider than 8. • 1140310d50 2023-07-12 Used the split in the encoder as well, when samples for tree learning are collected.

### dav1d-027 — Base a branch on the earliest value that decides it
Lens: branching-fast-paths · Source: dav1d
Principle: If a condition can be computed from the input as well as from a derived result, use the input. Likewise prefer condition forms that the CPU evaluates in one micro-operation.
Why it is faster: A misprediction is discovered only when the condition is ready. Each cycle of latency before the branch is added to the penalty, although the derived result is still computed in parallel.
Applies elsewhere: Web / backend: Check a length or type tag before parsing the content. • Native / systems: Test the raw header bits before computing a hash or division. • Audio / DSP / graphics: Reject by bounding test before evaluating the exact distance. • Embedded: Test a status register before scaling the measurement.
Watch out: Compilers sometimes merge the two forms. It matters only for branches that mispredict often.
Seen in dav1d: bf7adb7567 2020-06-18 Branches on the input instead of waiting for the population count, which has 3 cycles of latency; it also avoids a flag bug on some Haswell CPUs. • b839931993 2020-02-03 Uses conditional moves that depend on a single flag, since multi-flag forms need an additional micro-operation on many AMD CPUs. • b252334a3a 2020-12-09 Tests a level for zero before spreading it over a vector.

### dav1d-028 — Stop a minimum or maximum search when the limit is reached
Lens: branching-fast-paths · Source: dav1d · Also: libvips
Principle: If the smallest possible value is known, end the search as soon as it appears. Check it once per row, so that the inner loop stays simple.
Why it is faster: If the extreme is also the most common value, most searches end after the first row and leave the rest of the memory untouched.
Applies elsewhere: Web / backend: Stop scanning log levels or permissions when the strongest is found. • Native / systems: Minimum over unsigned keys, any/all reductions and alpha-beta search. • Audio / DSP / graphics: Peak detection ends at full scale; depth tests at the near plane. • Embedded: Stop polling channels once the maximum priority is pending.
Watch out: If the extreme is rare, the additional test is pure cost and may prevent vectorisation over rows. Measured: 0.70x on an 8x8 block with the extreme at a random place in a plain x86-64 build, and 0.90x if it never occurs. Tell parallel workers to stop as well; an early exit changes which of several equal extremes is reported.
Seen in dav1d: 5a4ae34270 2019-08-08 "Quick out if seg_id == 0" in the search for the smallest previous segment number in a block. • Also seen in libvips (libvips-009): 4ce3346a4f 2011-09-05 Let the minimum stop early when it sees the smallest value of the type. • af76be3657 2026-12-19 Moved the test to the end of the row, so that every path reaches it, and stopped only when all requested values equal the limit.

### dav1d-029 — Fuse a chain of calls that always follow each other into one routine
Lens: cpu-microopt · Source: dav1d
Principle: If one logical value is read with up to n calls of the same primitive on the same state, write one routine that performs the chain. State stays in registers and only the final result is stored.
Why it is faster: Every call loads and stores the shared state, spills registers and pays call overhead. Fusing also gives each step its own branch, which the predictor can learn separately.
Applies elsewhere: Web / backend: Combine several round trips or parser calls on one cursor into one call. • Native / systems: Varint, UTF-8 and escape sequence readers. • Audio / DSP / graphics: Process a chain of biquads in one loop with all states in registers. • Embedded: Reduces stack traffic, which is costly from slow RAM.
Watch out: Only useful when the chain is common. Keep the plain routine as the reference and test both against each other.
Seen in dav1d: 61dcd11ba7 2019-08-10 Added a fused routine for high coefficient tokens, which chains up to four symbols from the same table. • ad0c04126e 2019-07-26 Had unrolled the loop over these symbols before. • 6a6c352892 2020-05-10 Reordered initialisation around the refill to allow constant propagation and a tail call.

### dav1d-032 — Return to the instruction after the call; report outcomes by value
Lens: cpu-microopt · Source: dav1d
Principle: Hand-written or generated code sometimes returns to a different address to skip work in the caller. Return normally instead, with a status, and let the caller branch.
Why it is faster: The CPU predicts returns with a stack of call addresses. One unpaired return mispredicts itself and can shift the stack so that later returns are wrong too.
Applies elsewhere: Web / backend: JIT and WebAssembly compilers must preserve this pairing. • Native / systems: Coroutines, trampolines and hand-written context switches. • Audio / DSP / graphics: Threaded shaders and generated DSP graphs in native code. • Embedded: Larger Cortex-M and Cortex-A cores also have a return stack.
Watch out: Tail jumps are fine, because they leave exactly one return per call.
Seen in dav1d: d503bb0cca 2022-06-07 The NEON loop filter could return to an address other than its caller's, which "messes up the return stack predictor"; it now returns a code that tells the caller how many pixels to store.

### dav1d-033 — Derive a small step function from shifts instead of comparisons
Lens: cpu-microopt · Source: dav1d
Principle: When a parameter changes at evenly spaced or power-of-two thresholds, compute it with a shift of the counter and add boolean results directly. Bound the counter so the formula stays in range.
Why it is faster: Two compares and their flag conversions become one shift. This matters in code executed for every symbol, and it has no branches to mispredict.
Applies elsewhere: Web / backend: Retry delays and page size classes are often shifts of a counter. • Native / systems: Size classes, histogram buckets and priority levels. • Audio / DSP / graphics: Mip or octave selection from the leading bit of a frequency or scale. • Embedded: Cheap on cores without branch prediction, where taken branches cost pipeline refills.
Watch out: Document the bound on the counter. If somebody raises the cap, the formula silently yields new values.
Seen in dav1d: c6fe27cd13 2018-11-05 Computes the adaptation rate from the counter with a shift instead of two comparisons. • ed24201356 2024-04-03 Uses the sum of three comparison results to classify the quantiser, (q > 20) + (q > 60) + (q > 120).

### dav1d-039 — Merge two successive rounding shifts into one
Lens: cpu-microopt · Source: dav1d
Principle: If an intermediate result is rounded and then immediately shifted again, combine the offsets: ((x + r1) >> s1 + r2) >> s2 equals (x + r1 + (r2 << s1)) >> (s1 + s2) for arithmetic shifts.
Why it is faster: It saves a shift and an addition per element and shortens the dependency chain, with bit-exact output.
Applies elsewhere: Web / backend: Combine unit conversions into one scale and one rounding. • Native / systems: Fixed-point pipelines with several scale factors. • Audio / DSP / graphics: Gain stages and colour matrices followed by quantisation. • Embedded: Typical in Q15 code, where each stage used to round.
Watch out: Not valid if a clamp or a store of lower precision lies between the steps. The sum must fit before the shift.
Seen in dav1d: b12229ccce 2020-12-02 Rounds and clips the 16-bit horizontal 8-tap filter in one step: 276.6 to 219.9 for width 2, 897.7 to 686.8 for width 8, 77678.4 to 73570.0 for width 128. • e36088e405 2020-01-01 Folds the downshift into the identity transform and takes care not to clip to 16 bits before the downshift is done.

### dav1d-040 — Delete fast paths that real data never takes
Lens: compiler-build · Source: dav1d
Principle: Specialised branches cost code size, instruction cache and test effort even when they are not taken. Count how often each path runs on real input and remove those with negligible use.
Why it is faster: Smaller dispatch code has fewer branches before the path that matters. Less code also means fewer instruction cache and iTLB misses elsewhere.
Applies elsewhere: Web / backend: Use coverage or trace data from production to find dead special cases in handlers. • Native / systems: Check profile counts before keeping a hand-written variant. • Audio / DSP / graphics: Drop shader permutations that no material uses. • Embedded: Saves flash directly.
Watch out: Measure on varied input. A path that is rare in your samples may dominate for one customer.
Seen in dav1d: e0b88bd2b2 2020-04-20 Removed the identity and sine DC-only paths because they are "essentially never executed": 1215 lines deleted, 155 added.

### dav1d-041 — Let the compiler discard fallbacks the build target can never use
Lens: compiler-build · Source: dav1d · Also: zlib-ng, libdeflate
Principle: With run-time dispatch, the portable version of each function is normally kept alive by its first assignment. If the target already guarantees a CPU feature, return that flag as a compile-time constant and skip the fallback assignment, so the linker drops it.
Why it is faster: Code size, page faults and relocations fall, and calls to the feature test disappear. With the baseline known, some indirect calls become direct and can be inlined.
Applies elsewhere: Web / backend: Ship modern bundles without polyfills to browsers that have the features. • Native / systems: Combine a sensible -march baseline with dispatch only above it. • Audio / DSP / graphics: Build plug-ins with an SSE2 or NEON baseline and dispatch AVX2. • Embedded: Compile for the exact core and remove dispatch altogether.
Watch out: Tests that compare against the portable version need a build that keeps it. If the option can disable the baseline code, a null function pointer remains.
Seen in dav1d: bd0466350d 2022-07-06 Eliminates C fallbacks as dead code when the baseline instruction set is guaranteed, behind a build option. • 820bf51563 2022-07-06 Makes the flag getter inline so the compiler can fold it. • 4104018949 2024-08-29 Allows compile-time CPU detection to be used even when the trimming option is off. • b9f5333021 2024-02-25 Trims the C entropy decoder functions on arm64, 1392 bytes. • Also seen in zlib-ng (zlibng-039): 17b7471d 2019-03-06 Treats SSE2 as given on x86-64 and lets 32-bit builds force it. • db3feb4c 2022-03-13 Build option that assumes the fast trailing-zero instruction, removing a conditional branch. • c694bcda 2024-02-28 Option to disable run-time detection; native builds call the best routines directly. • db3f23f7 2025-10-10 Leaves out plain fallback functions that can never run on x86-64. • Also seen in libdeflate (libdeflate-054): 5638e4aa09 2026-11-22 Built the generic decoder only when no better one is guaranteed. • cacca29b77 2026-11-28 Skipped Arm detection when every feature is known at build time. The first checksum call on an Apple M1 takes 0.17 instead of 8.58 microseconds. • f3e8fd135c 2026-11-28 Dropped a fallback that macOS never selects: 3840 to 1388 bytes with Apple clang. • 02ca18e5d1 2026-11-28 Dropped another variant on iOS and Windows, saving 2672 bytes on each. • 2ae0e4d0fc 2026-11-28 Stopped looking for a value that nothing used any more, and ended the scan at the last one needed.

### dav1d-043 — Let variants jump into one shared ending
Lens: compiler-build · Source: dav1d · Also: V8
Principle: If several variants of a routine differ only at the start, have them branch to a common epilogue instead of each carrying a copy. A call in the last position becomes a jump.
Why it is faster: Less duplicated code means better instruction cache use at the cost of one direct, well predicted jump. A tail jump also saves a return.
Applies elsewhere: Web / backend: Move the common end of many handlers into one shared function. • Native / systems: Template code: put the part that does not depend on the type in a non-template function. • Audio / DSP / graphics: Shared resampler or blend output stages. • Embedded: Reduces flash; linkers can merge identical functions as well.
Watch out: Not in tiny hot loops where the jump is a noticeable share, and it makes stack traces harder to read. Copies of what follows nested choices grow exponentially, so allow a few small copies, then write the part once and jump to it.
Seen in dav1d: 7080c09057 2024-02-18 Shares the epilogue between inverse transform functions, 306 bytes saved. • e8fbfd999b 2024-02-18 Reuses the 8x8 epilogue in the identity variant on arm32, 220 bytes saved. • 8c5d34c856 2018-12-22 Uses tail calls in assembly. • Also seen in V8 (v8-121): 10842cad3c 2020-04-29 Parts of a pattern with many choices, such as character classes for all letters of all languages, are no longer copied into place. The message names exponential growth of code as the reason and calls the way it is done a rather crude one. Second landing after a revert. • 9c608b2c5a 2009-02-19 The number of places where the same pending actions are written out was limited. One pattern from PHP needed 13% less code, without a visible loss of speed.

### dav1d-046 — Test several small neighbours with one wide integer load
Lens: simd · Source: dav1d
Principle: If a decision needs "are all n adjacent bytes equal to X" or "is any bit set", load them as one 16, 32 or 64-bit integer and compare with a repeated constant. The same works for a pair of structs that fits in a register.
Why it is faster: One load and one compare replace n loads, compares and branches. The cost no longer depends on the count, up to the register width.
Applies elsewhere: Web / backend: Compare fixed tags with a DataView integer read instead of byte by byte. • Native / systems: Magic numbers, HTTP methods, MAC addresses and small keys. • Audio / DSP / graphics: Compare packed RGBA values or detect silent blocks with a wide OR. • Embedded: Works on 32-bit cores for four flags at a time.
Watch out: Use memcpy-style loads to respect aliasing and alignment. Structs with padding or floats do not compare this way.
Seen in dav1d: 70b66ff13f 2019-08-20 Loads 1, 2, 4 or 8 context bytes as one integer when it derives the coefficient skip context. • a495179a8a 2020-02-01 Overlays a pair of motion vectors with a 64-bit integer so both can be compared at once.

### dav1d-048 — Fill small runs with one store chosen by size class
Lens: simd · Source: dav1d · Also: x264
Principle: When a value must be written over 1, 2, 4, 8, 16 or 32 adjacent bytes in many parallel arrays, multiply it into a repeated word and store that. Choose the size once and do all arrays inside that case.
Why it is faster: A generic fill call has a size dispatch, a loop and call overhead that exceed the work for short runs. One dispatch shared by a dozen arrays leaves a dozen plain stores.
Applies elsewhere: Web / backend: In WebAssembly or with typed arrays, write through a 32-bit view for aligned runs. • Native / systems: Interval painting in allocators, tile maps and page tables. • Audio / DSP / graphics: Solid spans in rasterisers, or note and mute state per voice group. • Embedded: Word stores on 32-bit cores; check the alignment rules.
Watch out: The inlined version grows code quickly with the number of arrays; the function table is the compact alternative. Benchmark both on your targets. A wide load right after several narrow stores to the same bytes stalls.
Seen in dav1d: e3b5d4d044 2018-11-05 Groups the context updates by block size and writes each with a wide store: the first 1000 frames of Chimera went from 12.227 s in steps to 11.842 s. • 4385e7e161 2024-08-18 Replaced the large switch macros by a table of fill functions indexed by the log2 size: 16112 bytes smaller on x86-64, up to 1.6% faster on an Odroid C4 and 0.1 to 0.2% slower on the tested Intel server. • 9433da2daa 2026-10-08 Removed the indirect call where the size is already known: 93.412 to 93.560 fps on Zen 5. • Also seen in x264 (x264-069): 4c03ec69fc 2010-03-14 Unified the rectangle functions and used function pointers for sizes only known at run time, which greatly cuts code size. • bee57e6df3 2011-05-04 Filled plane borders by words with aligned stores and small head and tail parts; about 4x faster. • 78ec787957 2008-03-01 Tested blocks for non-zero values in 64-bit steps.

### dav1d-049 — Build one element template and copy it, rather than writing fields per element
Lens: simd · Source: dav1d · Also: Velox
Principle: When a rectangle of an array of structs gets the same value, assemble the struct once in a local variable or a vector register. Then store it with full-width copies, row by row.
Why it is faster: Field-by-field writes issue several narrow stores per element. A prepared vector of repeated elements writes 16 to 64 bytes per store and has no dependence on the source.
Applies elsewhere: Web / backend: Fill typed arrays by copying a prepared slice with copyWithin or set. • Native / systems: Default-initialising object arrays, page tables and cell grids. • Audio / DSP / graphics: Clearing G-buffers or filling vertex attributes with constant data. • Embedded: Prepare one DMA pattern and let the controller repeat it.
Watch out: Writing past the width destroys right-hand neighbours unless they are written afterwards. Handle small widths separately. Measured at 0.83 to 0.97x on 4x4 rectangles.
Seen in dav1d: e3dbc3de97 2021-06-17 Moved the motion vector splat to a DSP function that takes one prepared block element and replicates it, so it can be vectorised. • 99444f13cb 2026-09-28 Writes pairs of levels as one 16-bit value. • Also seen in Velox (velox-126): 58f29f847b 2026-12-02 Join build allocates the rows of an input batch together and copies one initialised row into each; before, a row took about 165 instructions. Aggregation keeps the single form, since a new group must be visible in the table at once.

### dav1d-050 — Pass a whole row and its masks to the kernel rather than one cell per call
Lens: simd · Source: dav1d
Principle: If a kernel is called per small cell through a function pointer, move the loop inside. Hand over the masks and parameter arrays for the row, laid out so that neighbouring cells of a vector lie next to each other.
Why it is faster: One indirect call covers the row, and the kernel can process several cells in one vector, choosing results with masks. Per-cell calls limit the vector width to the size of a cell.
Applies elsewhere: Web / backend: Send arrays across the JavaScript/WebAssembly or database driver boundary, not single items. • Native / systems: Virtual calls per element should become virtual calls per batch. • Audio / DSP / graphics: Block-based audio processing and instanced drawing are the same idea. • Embedded: One DSP library call per frame instead of per sample.
Watch out: Select evaluates all variants. If activity is sparse, combine this with a test for empty masks. Measured at 0.65 to 0.98x in plain x86-64 builds when the data is in cache and the per-cell call is inlined.
Seen in dav1d: bf7a4786bf 2018-10-05 Loops inside the SIMD function so it can handle several 4-pixel blocks per iteration, and transposes the masks to suit. • 36647aaa1a 2018-10-05 Handles a superblock of 4-pixel blocks per DSP call and packs the subsampled level array. • 23a0d67797 2026-11-24 Vectorises the mask construction as well, with contexts aligned to 16 bytes.

### dav1d-051 — Pad missing samples with a value that all later operations ignore
Lens: simd · Source: dav1d
Principle: Where neighbours are missing, write a sentinel into the padding and let the kernel run without edge tests. Choose the value so that the difference is limited to zero and both minimum and maximum skip it.
Why it is faster: Edge tests per tap prevent vectorisation. A bit pattern such as 0x8000 is the largest value in one signedness and the smallest in the other, so minimum and maximum can each use the comparison that ignores it.
Applies elsewhere: Web / backend: Use Infinity or an end marker so a merge loop needs no end test. • Native / systems: Sentinels in linked lists, search arrays and merge steps. • Audio / DSP / graphics: Border colours outside the depth range, or silence padding around a convolution. • Embedded: Avoids predication on simple SIMD units.
Watch out: The limiter must really return zero for the largest difference at every strength and shift, and no valid input may equal the sentinel.
Seen in dav1d: eaaf221868 2020-01-27 Uses INT16_MIN as padding, which is large as unsigned and very negative as signed. • 22c3594d86 2019-03-12 A better constant for the SSE4.1 version of the filter: 8x8 from 429.6 (ssse3) to 379.9 cycles.

### dav1d-052 — Subtract a bias so intermediates fit 16-bit lanes
Lens: simd · Source: dav1d · Also: x264
Principle: If the unsigned range of an intermediate just exceeds a narrow signed type, subtract a constant before storing it. Add the constant times the total filter weight in the final rounding term.
Why it is faster: Sixteen-bit lanes double the elements per vector over 32-bit lanes and halve the size of the intermediate buffer. The correction merges into an existing constant, so it is free.
Applies elsewhere: Web / backend: Delta encode against a minimum to fit a smaller typed array. • Native / systems: Frame-of-reference encoding in column stores. • Audio / DSP / graphics: Centre unsigned samples around zero before filtering. • Embedded: Lets Cortex-M4 dual 16-bit instructions handle unsigned 16-bit input.
Watch out: Prove the bounds for the worst input including filter overshoot, and add a test that reaches them. It fails for filters whose taps have no constant sum.
Seen in dav1d: caca572516 2019-02-05 Subtracts a bias in high bit depth motion compensation, because an extreme combination of filter and pixels could overflow the 16-bit intermediates; a test now triggers this case. • 2e6c8a92d2 2018-11-30 Had changed the intermediates to 16 bits after showing that 12-bit input needs only two extra bits of precision. • Also seen in x264 (x264-059): 0016a8049a 2010-11-13 Kept a 16-bit buffer for the half-pixel filter at 10-bit depth by padding the intermediate with a constant; the commit notes that it works up to and including 10 bits. • 7a1bfdd1f1 2009-01-19 Replaced a widening multiply, pack and add by one 16-bit multiply-add where the result is known to fit.

### dav1d-053 — Stay in 8-bit lanes by proving bounds and splitting the accumulator
Lens: simd · Source: dav1d
Principle: Do differences, limits and even accumulation in bytes if the bounds allow it. If the total needs nine bits, keep two partial sums and combine them with a halving add that has an internal carry bit.
Why it is faster: Byte lanes process twice as many elements per instruction as 16-bit lanes, and the widening instructions disappear.
Applies elsewhere: Web / backend: Applies to WebAssembly SIMD kernels. • Native / systems: Byte-wise counters that are widened every 255 iterations, as in vector popcount or memchr count. • Audio / DSP / graphics: Image filters with small weights and 8-bit pixels. • Embedded: Quantised neural network kernels use the same bounds analysis.
Watch out: The bound depends on the weights. If a weight or strength range changes, the code overflows silently; assert the constants.
Seen in dav1d: 38d4d0bd72 2021-01-26 Accumulates in bytes with two accumulators since the maximum absolute sum is 228, then combines them with halving adds: Cortex-A53 8x8 from 1152.9 to 1134.4. • c204da0ff3 2019-03-06 8-bit arithmetic in the AVX2 filter: 8x8 from 252.3 to 235.5. • 75e88fab36 2019-03-19 The same port for SSE: 4x4 from 141.7 to 131.6 with SSSE3 and 128.3 to 119.0 with SSE4.1.

### dav1d-055 — Use a rounding high multiply instead of widening to 32 bits
Lens: simd · Source: dav1d · Also: SVT-AV1
Principle: For (a * b + half) >> s with 16-bit inputs, pre-shift one factor so that the wanted bits land in the upper half of the product. An instruction that returns the rounded high half then does it all.
Why it is faster: The widening version needs two multiplies for a vector, two shifts and a narrowing step. The high multiply does it with one instruction per full vector.
Applies elsewhere: Web / backend: Available in WebAssembly SIMD as the Q15 rounding multiply. • Native / systems: Fixed-point scaling and division by constants. • Audio / DSP / graphics: Q15 gains, window functions and noise. • Embedded: SMULBB/SMMULR style instructions on Cortex-M4.
Watch out: The case -32768 * -32768 saturates, and the instruction's rounding must match the format. Check the pre-shifted range. Measured: 2.1 to 4.4x in a plain x86-64 build; no gain over the code a compiler generates for AVX2. It works one size up as well: a doubling 32-bit high multiply replaces 64-bit products and keeps four lanes per vector.
Seen in dav1d: 3e044a7dc5 2021-06-04 16-bit film grain on arm64: Cortex-A53 10396.8 to 9665.1, Cortex-A73 8718.3 to 7652.8, unchanged on Apple M1. • a8b13fc110 2021-06-03 Did the same multiplication in 16 instead of 32 bits for AVX2 high bit depth. • Also seen in SVT-AV1 (svtav1-084): 89fc38cb07 2026-06-09 Replaces two 64-bit steps of the matrix-weighted quantiser by doubling multiply-high instructions for 8-bit content. The message gives about 21% on a dense block of 256 coefficients (M1 Pro). For 10 and 12 bits the 64-bit form stays, because the range check fails there.

### dav1d-058 — Pad row strides that are multiples of a large power of two
Lens: memory-layout · Source: dav1d · Also: x264, Eigen, libjxl
Principle: When rows are a multiple of 1024 or 4096 bytes apart, the same column of successive rows maps to the same few cache sets. Add one cache line to such strides.
Why it is faster: A set-associative cache holds only 4 to 16 lines per set. Vertical access at an aliasing stride evicts its own rows although the cache is mostly empty. The extra line costs a tiny amount of memory per row.
Applies elsewhere: Web / backend: Column scans over a large typed-array matrix with 1024 or 2048 columns show the same effect. • Native / systems: Matrix and grid code with power-of-two dimensions; also arrays of structs accessed by field. • Audio / DSP / graphics: Render or filter 1024, 2048 and 4096 wide images with padded rows. • Embedded: Small direct-mapped or 2-way caches suffer earlier; check table spacing too.
Watch out: Interfaces that expect tightly packed rows need a copy or an explicit stride parameter. Multiples of 2 KiB are also worth avoiding because loads can wait for unrelated stores with the same low address bits.
Seen in dav1d: 82eda83acd 2019-11-22 Adds 64 bytes to the picture stride when it is a multiple of 1024, to avoid L1 and L2 set collisions. • Also seen in x264 (x264-077): b9dd9cfb16 2010-07-15 Avoided strides that are large powers of two; on Core 2, +3% speed at widths 898 to 960 and +6% at 1922 to 1984, with most other sizes unaffected. • Also seen in Eigen (eigen-091): 15f2271786 2026-09-16 Uses a padded workspace for eigenvalues from 128 rows on if the stride in bytes is divisible by 1024. The comment says that such strides concentrate the accesses in very few cache sets. • Also seen in libjxl (libjxl-077): ff09371267 2019-12-27 `BytesPerRow` in `jxl/image.h` of the import does this, and a comment explains the check of the lower 11 address bits. The rows also get room for two extra vectors. For separate planes the allocator in `jxl/base/cache_aligned.cc` shifts the start of each block by a changing offset.

### dav1d-059 — Pass data between passes as a compact stream in consumption order
Lens: memory-layout · Source: dav1d · Also: esbuild
Principle: When one pass produces records and a later pass reads them exactly once in the same order, do not index a sparse array of wide structs. Append variable-size bit-packed records and read them back sequentially.
Why it is faster: Sequential small records fill whole cache lines with useful data and prefetch well. Memory traffic between passes falls with record size, which matters because the buffer usually exceeds the cache by the time it is read.
Applies elsewhere: Web / backend: Encode intermediate job output as compact append-only records rather than an array of objects. • Native / systems: Compiler passes, query operators and game command buffers. • Audio / DSP / graphics: Command lists, sparse automation events and run-length spectra. • Embedded: Log sensor events as delta-coded records in a ring buffer.
Watch out: Random access is lost, and producer and consumer must agree exactly on order and size. Assert that both end at the same position. If the producing pass can backtrack, roll the side list back together with the discarded nodes.
Seen in dav1d: 582b593b44 2026-12-11 Passes blocks between the two passes as bit-packed 8, 16 or 24 byte records in decode order; the buffer shrinks to a quarter. • 7d192686d3 2026-12-11 Stores palettes directly after the block record they belong to. • f854189e73 2023-06-01 Packs end-of-block position and transform type in one 16-bit value, saving 4 kB per 128x128 superblock. • 72e9c7c095 2023-07-06 Stores two palette indices per byte, saving up to 16 kB per superblock. • 9d932f31ac 2023-06-01 Merges a parameter index into the type byte, saving 12 bytes per superblock. • Also seen in esbuild (esbuild-012): 66a9eb814b 2020-04-06 Moved scope creation from the binder into the parser. The comment says it is less clean but faster because it means fewer passes over the data, and scopes are handed over in order. The architecture notes give three full tree passes, kept few for cache locality. • b52096b84b 2021-12-21 Added cross-module constant inlining without another pass, by splitting the work between the existing parse and print passes.

### dav1d-061 — Interleave separable passes over a ring of a few rows
Lens: memory-layout · Source: dav1d · Also: libjxl
Principle: A two-pass filter does not need the complete intermediate image. The vertical step needs only as many intermediate rows as it has taps, so produce one row, emit one output row, and rotate row pointers.
Why it is faster: The intermediate data shrinks from the block size to a few rows and stays in the L1 cache, where two full passes read it back from L2 or memory. Rotating pointers costs less than moving rows. Stack use falls by the same factor.
Applies elsewhere: Web / backend: Stream transforms over rows or records with a small window instead of materialising each stage. • Native / systems: Stencils, image resizers and multi-stage pipelines (loop fusion). • Audio / DSP / graphics: Separable blur, scaling and 2D wavelets; delay lines in audio are the 1D form. • Embedded: Makes image filters possible on parts with a few tens of kilobytes of RAM.
Watch out: Start-up and the last rows need separate care. Splitting the image vertically for threads needs the ring to be primed for each slice.
Seen in dav1d: 78d27b7d1c 2020-12-02 x86 Wiener rewrite: the separate passes "caused bad cache thrashing"; interleaving with a ring buffer improves performance by a significant amount. • fe2bb77424 2021-02-10 The same rewrite for the self-guided filter in AVX2, interleaving all its passes. • 2e73051c57 2021-01-28 arm64 Wiener: stack from 51 KB to 4 KB; Cortex-A53 7-tap 136861.6 to 110831.7 cycles, 5-tap 136855.6 to 87102.1. • c121b831e2 2023-06-07 arm64 self-guided: stack from 207 KB to 14 KB (3x3) and 255 KB to 33 KB (mix); 27 to 41% faster on Cortex-A53. • 8291a66e50 2024-12-12 The C version uses a six-row buffer with pointer rotation. • b129d9f2cb 2024-12-24 Scaled motion compensation uses an 8-row ring: stack from about 65 KB to under 1 KB (bilinear) and about 2 KB (8-tap). • aca57bf3db 2020-03-19 The motion vector predictor keeps pointers to a sliding window of rows instead of a whole-frame array; the rewrite reports about 12.1% faster decoding and 27.7% less memory. • Also seen in libjxl (libjxl-074): ffa47f2911 2022-03-18 Brought in the low memory render pipeline, in which each stage writes rows to a ring that is indexed by a masked row number. The aim was memory: the message gives 54.481 before and 53.598 MP/s after on x86, and 9.14383 and 9.25677 MP/s on ARM. • 627bad401c 2023-03-06 The jpegli encoder replaced its full input buffer with a ring of 3 rows of coding units. jpegli left the repository in 852c44e806. • ddfd9a18fa 2026-10-26 Shows the risk: after a change to the padding some stages ran further ahead than the size formula assumed, and rows were overwritten before they were read. The size is now taken from the schedule that is really executed.

### dav1d-062 — Pack array elements to the exact field widths they need
Lens: memory-layout · Source: dav1d
Principle: In arrays with one element per grid cell, check the real value range of every field and remove padding, even if the element ends at an odd size such as 12 or 5 bytes.
Why it is faster: Bandwidth and cache footprint scale with element size. A splat or scan of the array touches proportionally fewer lines. Unaligned loads are cheap on current CPUs, so odd sizes are acceptable.
Applies elsewhere: Web / backend: Use typed arrays with narrow element types for large client-side grids. • Native / systems: Particles, graph edges, tile maps and index entries. • Audio / DSP / graphics: Vertex formats and per-pixel metadata benefit directly. • Embedded: Halves the RAM of large state arrays; weigh it against unaligned access traps.
Watch out: Packed fields may be unaligned: some cores trap, and taking the address of a field is unsafe. Vector code may need shuffles.
Seen in dav1d: 3bae53c0b6 2021-06-17 Reduced the motion vector block structure from 16 to 12 bytes. • 19167a2c93 2023-02-26 Packed the temporal motion vector structure to 5 bytes "to improve memory and perf". • 68dc20035b 2025-05-26 Stores reference picture order counts as 8-bit values.

### dav1d-065 — Do not store array entries whose value is implied
Lens: memory-layout · Source: dav1d
Principle: If every table ends in the same constant, leave it out and let another field act as the terminator or supply the value. Small tables then fit power-of-two sizes and vector registers.
Why it is faster: Shorter rows mean fewer cache lines, faster bulk copies and room for the row plus its counter in one aligned vector load.
Applies elsewhere: Web / backend: Do not send default values in payloads; the client can fill them in. • Native / systems: Omit the first offset (always 0) or derive the last one from the length. • Audio / DSP / graphics: Store half of a symmetric window, or a quaternion without the component implied by unit length. • Embedded: Calibration tables in flash can leave out fixed end points.
Watch out: Generic code may rely on the sentinel. The scan must stay bounded for every key, including the smallest.
Seen in dav1d: e29fd5c001 2019-08-06 Dropped the trailing zero of the probability tables and reuses the counter in its place; the table context became about 8% smaller and the arrays aligned. • 87527f724d 2026-12-05 Removed table entries that can never be selected. • fb8e108a61 2026-12-05 Removed duplicate table entries.

### dav1d-066 — Combine two-dimensional offsets into one precomputed linear offset
Lens: memory-layout · Source: dav1d
Principle: If neighbour positions come from a table of (dy, dx) pairs and the buffer stride is fixed, store dy * stride + dx. Give each stride its own table, and use a fixed stride for temporary buffers.
Why it is faster: Each tap saves a multiply, an addition and a load. The symmetric tap is simply the negative offset.
Applies elsewhere: Web / backend: Grid games and image code on flat arrays can store neighbour deltas. • Native / systems: Stencil kernels, mailbox chess boards and flood fill. • Audio / DSP / graphics: Sampling patterns, matrix strides and delay taps. • Embedded: Saves cycles on cores without multiply-accumulate addressing.
Watch out: The table is tied to the stride. Assert it, and rebuild the table if the stride is variable.
Seen in dav1d: 3a008361a0 2018-09-23 "Speed up CDEF" by unifying the y and x offsets of the table lookup, with one table per stride of the temporary buffer. • bb178db019 2020-01-29 Replaced a pair of pointers to top edge rows by a single one, which avoids pointer chasing.

### dav1d-070 — Free and allocate instead of reallocating when the old contents are dead
Lens: allocation · Source: dav1d · Also: Oxc
Principle: A resize that preserves data is only right if the data is still needed. For a scratch or refill buffer, free the old block and allocate a new one. In the same way, ask the allocator for zeroed memory rather than clearing it yourself.
Why it is faster: Reallocation copies the old bytes and holds both blocks at its peak. A zeroing allocator can hand out pages that the OS already cleared, so no explicit pass is needed.
Applies elsewhere: Web / backend: Create a new Buffer of the needed size instead of concatenating onto a dead one. • Native / systems: Vectors: clear before reserve, so growth has nothing to move. • Audio / DSP / graphics: Resize render targets or delay lines without copying when a full redraw or reset follows. • Embedded: With small heaps, freeing first may be the only way the larger block fits.
Watch out: If the new allocation fails, the old buffer is gone. Set the pointer to null and the capacity to zero first.
Seen in dav1d: f821d9ad7b 2019-03-16 The tile data array is no longer resized with reallocation when it grows, because its previous contents need not be preserved. • 0c88560789 2020-02-20 Replaced allocation plus clearing with a zeroing allocation. • Also seen in Oxc (oxc-108): adee51d477 2026-12-19 Then stores these buffers without a capacity, since nothing reads it. • 630a533441 2026-12-19 Frees the old buffers of the separate lexer crate before it allocates larger ones, and requests zeroed memory. An earlier change had done this only for WebAssembly.

### dav1d-071 — Save the few input lines a neighbour will overwrite so rows can run in parallel
Lens: concurrency · Source: dav1d
Principle: An in-place filter makes each row depend on the row before it, because the neighbour overwrites samples the filter still reads. Copy just those border samples beforehand and pass them as separate pointers. The filter must be defined on the unfiltered input.
Why it is faster: A small copy removes a true ordering constraint, turning a serial chain of rows into independent tasks. It also avoids writing borders into the shared image and restoring them afterwards.
Applies elsewhere: Web / backend: When transforming a large document in chunks, capture the overlap characters of each chunk before workers rewrite them. • Native / systems: Stencil codes can keep halo rows per block and update blocks in parallel without a second full grid. • Audio / DSP / graphics: Blur, sharpen or deblock image tiles in place with saved border strips. • Embedded: A dual-core MCU can split an image into two halves with a one-line copy at the seam.
Watch out: The saved lines must be taken before any row starts writing. For very thin rows the copies approach the cost of a second buffer.
Seen in dav1d: 609fbaba84 2021-09-23 Lets directional enhancement and restoration filters run several superblock rows in parallel by storing pre-filter top and bottom lines and passing them as pointers. • 8007c79fee 2018-10-25 Rewrote the directional filter to receive saved left pixels instead of temporarily writing into the frame and restoring it.

### dav1d-076 — Track out-of-order completion with a bitmap and read the finished prefix with one bit scan
Lens: concurrency · Source: dav1d
Principle: When units finish in any order but consumers need to know how many leading units are complete, set one bit per unit with an atomic OR. The prefix length is the position of the first zero bit.
Why it is faster: Each completion is one atomic operation without a lock. The scan tests 32 or 64 units per word instead of one flag at a time, and can start from the last known position.
Applies elsewhere: Web / backend: Track received chunks of a multipart upload and acknowledge the contiguous prefix. • Native / systems: Out-of-order commit in logs, sequence number windows and parallel copy jobs. • Audio / DSP / graphics: Know how many leading scanlines of a parallel render can already be displayed. • Embedded: Acknowledge radio packets with a bitmap and a trailing-zero count.
Watch out: Clear and size the bitmap for the current job. Stale words from a larger job make the prefix wrong.
Seen in dav1d: 609fbaba84 2021-09-23 When filter rows became parallel, completion moved to atomic OR into per-row progress words, with the contiguous progress found by counting trailing ones. • 6680d26f30 2022-09-08 Correctness follow-up: the number of words must be the used size and not the allocated size, or the linear progress is wrong.

### dav1d-077 — Replace nested thread pools with one pool that takes any ready task
Lens: scheduling · Source: dav1d · Also: uv
Principle: When a program parallelises at several levels (whole items, regions of an item, post-processing rows), give all levels one set of workers and one ordered task list. Each task carries a cheap readiness test, so a worker never blocks on a condition that belongs to one object. The precondition is that every dependency can be expressed as a progress counter.
Why it is faster: Separate pools are each sized for their own peak, so some threads sleep while others are oversubscribed. Merging them keeps every core on whatever is ready and removes a condition variable per object. The cost is a scheduler that must be scanned, and more careful task ordering.
Applies elsewhere: Web / backend: Use one executor for request fan-out, parsing and compression jobs, with continuations instead of blocking joins between separate pools. • Native / systems: Build tools and renderers can put file-level and chunk-level jobs in one queue keyed by dependency counters. • Audio / DSP / graphics: Run decode, effects and mixdown blocks as tasks of one graph rather than one thread per stage. • Embedded: On a small RTOS, one run-to-completion queue needs one stack instead of a stack per stage.
Watch out: A task that still blocks inside the pool can deadlock it. Turn every wait into a readiness test or requeue the task.
Seen in dav1d: 753eef833b 2021-07-26 Merged the frame, tile and post-filter threading models into a single global pool; the user now sets one thread count and a frame delay instead of three thread counts. • 402b54fcae 2022-02-01 Film grain became a preparation task followed by per-row apply tasks in the same pool, instead of work done by the thread that returns the picture. • Also seen in uv (uv-080): 85162d1111 2023-10-10 Packages are installed in parallel by a worker pool, one task per package; the message gives about 5%. • d5eb95d9c8 2026-12-22 New subfolders of one package are installed in parallel as well, while existing folders are still merged serially. For a project with one large package, a warm run went from 1.46 s to 650 ms on Linux with about 14% more CPU time, measured on an earlier revision; with a cold cache there was no clear difference.

### dav1d-078 — Run the tasks that unblock other work first
Lens: scheduling · Source: dav1d
Principle: In a queue of ready tasks, rank kinds of task by how much later work they release, not by arrival. Short tasks that publish state for the next item go before long tasks that only finish the current one.
Why it is faster: The width of the ready set decides how many cores stay busy. Running an unblocking step early widens it sooner, at the price of finishing the current item slightly later.
Applies elsewhere: Web / backend: Send the auth or metadata call that other calls need before large independent downloads. • Native / systems: In a build graph, compile widely imported modules or headers first. • Audio / DSP / graphics: Prepare lookup tables or probes for the next frame before the final passes of the current one. • Embedded: Service the DMA setup that starts the next transfer before processing the finished buffer.
Watch out: Strict priority can starve the oldest item and increase latency; keep item age as the main key after the few unblocking kinds.
Seen in dav1d: 1e3f0bea39 2022-01-10 Moved the entropy-progress task ahead of reconstruction in the type order, because it is what later frames wait for. • 1cdde64f82 2022-01-13 Runs the initialisation tasks of all frames before other work.

### dav1d-079 — Split a task at the first point where it needs someone else's result
Lens: scheduling · Source: dav1d · Also: Go
Principle: If only the tail of a setup task depends on another job, make the independent head its own task. The head can run at once and the wait covers only the part that needs it.
Why it is faster: The dependency edge moves from the start of the whole task to its last part, which shortens the critical path. The cost is one more task and the state carried between halves.
Applies elsewhere: Web / backend: Render the page shell and allocate the response before the slow query returns; stream only the dependent part later. • Native / systems: Do parsing and validation of a job before taking the resource it finally writes to. • Audio / DSP / graphics: Set up render targets and constant buffers before waiting for the previous frame's exposure value. • Embedded: Configure peripherals and buffers while waiting for the calibration reading that only the last register needs.
Watch out: If the head can fail, the tail must still run or be cancelled, or whoever waits for it hangs.
Seen in dav1d: a8f3124a6c 2022-01-10 Split frame initialisation so that most of it runs unconditionally and only the part that needs the previous probability tables waits for them. • Also seen in Go (golang-189): be1160f2a4 2026-09-01 Divides the build step for a package into one that yields the interface data and one that yields the object code, as a preparation. • ebe2feefc4 2026-09-06 Lets the compiler write the interface data before it compiles the functions, and signals this, so that dependent compilations can start earlier.

### dav1d-081 — Wait for the part of the input that is actually read
Lens: scheduling · Source: dav1d
Principle: Record during an early pass what each unit of work will really touch: the lowest line of each reference, or a bitmask of references used. The later pass waits for that amount of progress, not for complete inputs.
Why it is faster: Conservative waits serialise items that merely might depend on each other. Tracking a maximum or a bit per input costs a few instructions per block and lets items overlap far more.
Applies elsewhere: Web / backend: Start rendering a page section when its own data arrived, not when all queries finished. • Native / systems: Incremental builds can depend on the exported interface of a module instead of the whole module. • Audio / DSP / graphics: A video compositor can start tiles once the source layers have rendered past the tile's sampling footprint. • Embedded: Start processing a DMA buffer at the half-transfer interrupt if the kernel reads only that half.
Watch out: The recorded bound must include filter margins and delay from later stages, or readers see unfinished data.
Seen in dav1d: 753eef833b 2021-07-26 Each tile row records the lowest reference pixel it needs, and the reconstruction task checks only that much progress of each reference frame. • c1c97ff05a 2026-12-03 The entropy pass waits only for references it really reads, held as a bitmask derived from temporal motion vectors and the segmentation map, and not for all seven.

### dav1d-083 — Size pipeline depth with the square root of the thread count
Lens: scheduling · Source: dav1d
Principle: If two forms of parallelism multiply (items in flight times workers per item), giving each about the square root of the thread count keeps all threads busy. Item parallelism costs memory and latency per item in flight, so do not set it to the full thread count.
Why it is faster: Every extra item in flight holds a full set of buffers and adds delay. The product of the two levels grows quickly, so a small depth already supplies enough ready tasks.
Applies elsewhere: Web / backend: Balance concurrent requests against parallel subqueries per request with the same rule. • Native / systems: Parallel compressors can choose fewer blocks in flight with more threads per block. • Audio / DSP / graphics: Limit frames in flight in a renderer; use the cores inside the frame. • Embedded: With little RAM, prefer splitting one buffer over double or triple buffering.
Watch out: It is a default, not a law. If items cannot be split internally, depth is the only parallelism you have.
Seen in dav1d: b562b7f648 2022-01-07 Default frame delay became min(8, ceil(sqrt(threads))), which "reduces memory usage significantly"; the value comes from a 49-entry table.

### dav1d-084 — Enable look-ahead buffering only if the feature that needs it is active
Lens: scheduling · Source: dav1d
Principle: Holding back an item until the next one arrives is sometimes necessary to decide which to output. Determine from the stream header whether this decision can ever occur, and otherwise deliver at once.
Why it is faster: An unnecessary look-ahead adds one item of latency and keeps one more large buffer alive.
Applies elsewhere: Web / backend: Do not debounce or batch if the client sends single events. • Native / systems: Disable reordering buffers for transports that guarantee order. • Audio / DSP / graphics: Report zero look-ahead when a limiter or a linear-phase mode is off. • Embedded: Skip double buffering when producer and consumer run in lockstep.
Watch out: The mode may change in the middle of a stream. Flush the held item when switching.
Seen in dav1d: 56fc43ae2b 2022-03-06 No longer buffers an extra frame if the stream has a single spatial layer; the highest layer number is computed once from the header.

### dav1d-087 — Convert input once when it enters the window, not at every use
Lens: compression · Source: dav1d
Principle: If each decode step inverts, swaps or biases the same buffered state, store the state in the converted form. Do the conversion in the refill path, which runs far less often than the decode path.
Why it is faster: It moves operations from the per-symbol path to the per-refill path, where they apply to many bytes at once. The per-symbol dependency chain also gets shorter.
Applies elsewhere: Web / backend: Normalise case, encoding or units when data is loaded rather than in every comparison. • Native / systems: Convert endianness at the I/O boundary; store keys in directly comparable form. • Audio / DSP / graphics: Keep gains linear if they are applied per sample, and convert from decibels when the control changes. • Embedded: Convert raw sensor codes in the driver if several consumers use them repeatedly.
Watch out: The end-of-input padding must be converted too. Everyone who reads the state directly has to know the new form.
Seen in dav1d: d22de29cad 2024-02-05 Bits are inverted once in the refill instead of twice in every decoder call, and ones are shifted in only for the padding at the end of the data.

### dav1d-088 — Choose the decoder variant by alphabet size at the call site
Lens: compression · Source: dav1d
Principle: A generic symbol search must handle the largest alphabet. The caller usually knows the number of symbols, so provide variants for 2, up to 4, up to 8 and up to 16 symbols and select them statically.
Why it is faster: Two symbols need one comparison and no search loop. Up to four fit a narrow vector. The narrower the variant, the less data it loads, updates and stores.
Applies elsewhere: Web / backend: Provide a fast path for one-element and two-element inputs in generic collection helpers. • Native / systems: Fixed-size comparison and copy routines selected at compile time. • Audio / DSP / graphics: Separate mono and stereo kernels, or filters by tap count. • Embedded: A one-bit reader often dominates protocol parsing.
Watch out: The variants must update shared adaptive state identically. As 9e0d12ef96 shows, not every variant pays; measure each.
Seen in dav1d: 5698bc91b6 2018-11-18 Uses the boolean decoder for two-element tables. • 23942c0c77 2026-07-04 Uses it for two-colour palettes: whole-decoder gains of 4.0% at high and 1.9% at low quality settings on the tested content. • 9e0d12ef96 2026-07-04 Uses the four-symbol variant for palettes of 3 and 4 colours: 0.7% on the low quality set, -0.1% on the high quality set. • 366964fba2 2022-12-09 Added a function that reads a single header bit, by far the most common length: slightly faster and smaller code.
