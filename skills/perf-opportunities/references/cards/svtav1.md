# SVT-AV1 — technique cards (30)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### svtav1-NNN " svtav1.md

### svtav1-002 — Search only the part no earlier window covered
Lens: algorithms · Source: SVT-AV1
Principle: When several search windows overlap and only the overall best counts, a position judged once does not have to be judged again. Cut the covered part out of each later window.
Why it is faster: The covered positions belong to a window whose best is at least as good, so leaving them out cannot change the overall minimum. Subtracting intervals or rectangles costs a few comparisons per window; every position saved is a full block comparison.
Applies elsewhere: Web / backend: Merge overlapping date or id ranges before querying each of them. • Native / systems: Deduplicate overlapping memory or file ranges before scanning. • Audio / DSP / graphics: Overlapping search areas around several motion or pitch predictors. • Embedded: Radio or sensor scans whose frequency windows overlap.
Watch out: Only valid if nobody uses the best of a single window. Ties must still resolve in the same order, so the earlier window has to be the preferred one. The interval form in the snippet needs windows sorted by their start. Measured for this catalogue on a Ryzen 9 7900X: far-apart windows gave 0.88-1.01x; one rectangle around all windows, if not larger than their sum, was as fast or faster nearly everywhere (up to 6.46x over searching each window)
Seen in SVT-AV1: 6536e6e19d 2026-10-30 Level-1 regions of the hierarchical motion search subtract the rectangles of earlier regions for the same block and reference. Bit-exact; the message gives 0.997 times the instructions on an Apple M1. When level 2 runs, every region keeps its full window, because level 2 refines each region’s own result.

### svtav1-006 — Let two coarse results decide which fine splits to try
Lens: algorithms · Source: SVT-AV1
Principle: Fine variants usually behave like the coarse variant they refine. If splitting into rows was clearly worse than the alternatives, skip all finer row splits.
Why it is faster: Two results that exist anyway exclude several expensive evaluations. The percentage controls how much quality is given up for speed.
Applies elsewhere: Web / backend: Try one index per column group before testing all composite indexes. • Native / systems: Hyper-parameter search that drops a whole branch after its first point. • Audio / DSP / graphics: Block shapes in video coding, texture partition modes. • Embedded: Tuning control parameters direction by direction.
Watch out: A heuristic: some blocks need the fine split although the coarse one is poor. Use a larger margin where quality matters most. Measured for this catalogue on a Ryzen 9 7900X: on noisy or detailed input only 1.28-1.70x with up to 4.55% more cost, while reusing repeated parts gave 1.56-1.58x without loss
Seen in SVT-AV1: f73b0f7c43 2019-11-05 Skips the three-part shapes of a direction if the two-part shape costs more than a weighted cost of the square block. • a4860711be 2020-03-10 Also compares both directions with each other: if horizontal costs more than vertical plus a percentage, the finer horizontal shapes are skipped, and the other way round. Off in the slowest mode and in early passes.

### svtav1-008 — Visit positions coarse to fine when a table has a cap
Lens: algorithms · Source: SVT-AV1
Principle: If only a limited number of entries can be kept, the visiting order decides which ones. Go over a coarse grid first and halve the spacing, visiting each position once, so that the kept entries spread over the whole range.
Why it is faster: A cap bounds the time spent on common values, but in plain order it keeps only the first area of the picture. The coarse-to-fine order costs the same number of visits and gives an even sample at any point where it stops.
Applies elsewhere: Web / backend: Sample log entries evenly when a request may only read a limited number. • Native / systems: Progressive indexing or thumbnails that are useful after any prefix. • Audio / DSP / graphics: Progressive rendering, hash-based block matching. • Embedded: Progressive transfer over a slow link.
Watch out: Later users may depend on the order in a bucket (nearest first, for example). The snippet’s two sides choose different entries by design. The step has to be a power of two for the halving to reach every position. Measured for this catalogue on a Ryzen 9 7900X: random replacement spread slightly better but took 1.5-4 times as long; the time itself is no better than reading order (0.83-1.16x)
Seen in SVT-AV1: d004b6f431 2025-08-25 Limits each hash bucket to 256 candidates. • dd7c32c929 2025-08-25 Inserts block positions in steps of the block size, then half of it, down to 2, each position once, so that the capped buckets cover the picture.

### svtav1-009 — Use a value that fits the key as its own hash
Lens: algorithms · Source: SVT-AV1
Principle: If the data to be hashed is no longer than the key, pack it into the key directly. That is cheaper than any hash function and has no collisions.
Why it is faster: A checksum of four bytes takes several steps and a table or a special instruction. Packing is a load, and equal keys then mean equal data, so no verification is needed at that level.
Applies elsewhere: Web / backend: Use short codes or 64-bit ids directly as map keys. • Native / systems: Small string optimisation: strings of up to eight bytes compared as integers. • Audio / DSP / graphics: Block matching for screen content, palette lookups. • Embedded: Match short command codes as one integer.
Watch out: Plain values are unevenly spread. If the table index comes from a few low bits, mix the bits before indexing. Values that are combined by exclusive or are no longer unique. Measured for this catalogue on a Ryzen 9 7900X: with many different squares, table search included, only 0.90-1.11x against a checksum instruction; unmixed low bits as index were 113-129 times slower. For the keys alone, weaving the bytes of 16 squares together with vector instructions was 2.6-4.0x faster than the loop over single squares, which the compiler did not turn into this form
Seen in SVT-AV1: 6b14a97807 2025-08-25 Uses the four samples of a 2×2 block as a 32-bit value instead of a CRC; larger sample types are combined by exclusive or. Larger blocks still hash the values of their parts.

### svtav1-010 — Check once that half the rows represent the whole
Lens: algorithms · Source: SVT-AV1
Principle: Compute costs from every second row and double them, but only for blocks where a first test shows that even and odd rows give almost the same error.
Why it is faster: Half the rows is half the work in every comparison and in the transform that follows. The guard costs one full comparison per block and avoids the case where the skipped rows are the difficult ones, for example interlaced lines or thin horizontal text.
Applies elsewhere: Web / backend: Estimate aggregates from a sample if two halves of the sample agree. • Native / systems: Subsampled training or clustering steps with a consistency check. • Audio / DSP / graphics: Block matching, loudness estimates from every second frame. • Embedded: Lower the sampling rate while consecutive samples agree.
Watch out: The result is an estimate. The guard is only as good as the candidate it was tested with. Do the final decision or coding with all rows. Measured for this catalogue on a Ryzen 9 7900X: on usual pictures plain half rows were faster (1.86-1.92x against 1.49-1.74x) at under 1% loss; where rows differ only 1.00-1.13x
Seen in SVT-AV1: 7e7d4c17b6 2021-06-01 Adds the row-subsampled cost to the first partition pass together with a guard: if the error of the even rows deviates from that of the odd rows by more than a percentage, all rows are used.

### svtav1-011 — Size the search window by what the first look found
Lens: algorithms · Source: SVT-AV1
Principle: Use the result of a coarse step to choose the size of the next one: a small window if the match is already good and near, the full one if it is not.
Why it is faster: Search time grows with the window area, so half the width and height is a quarter of the work. Easy blocks are frequent, and the numbers needed for the decision exist already.
Applies elsewhere: Web / backend: Page size or fan-out chosen from the selectivity of the first page. • Native / systems: Adaptive step or interval in numerical solvers. • Audio / DSP / graphics: Motion search range, pitch search range in voiced speech. • Embedded: Shorten a scan if the first reading is already stable.
Watch out: Use a lower limit for the window so that the refinement can still correct small errors. The snippet’s limits and divisors are examples. Measured for this catalogue on a Ryzen 9 7900X: up to 58.5% more cost; a small picture first with three places kept gave 6.15-6.85x, usually faster at lower loss
Seen in SVT-AV1: 0abb167fee 2020-07-09 Divides the search area of a reference by a stationary divisor if the coarse vector is short and its error low, and by another divisor if only the error is low. • ba47a3d87f 2023-06-07 Divides the area by 2 or 4 when the errors of the 64 small blocks at the first point vary little.

### svtav1-015 — Search independent settings separately and combine the best
Lens: algorithms · Source: SVT-AV1
Principle: If the total cost is a sum of a term for each setting plus a small joint term, find the best value of each setting for every case of the joint term, then combine.
Why it is faster: The number of expensive evaluations falls from a product to a sum: for two settings of 16 values and two signs each, 64 instead of 1024. Combining the stored results costs a few additions.
Applies elsewhere: Web / backend: Tune independent service parameters one by one for each deployment type. • Native / systems: Separable optimisation problems, Viterbi-like dynamic programming. • Audio / DSP / graphics: Colour plane parameters, stereo channel gains with a shared mode. • Embedded: Calibrate axes independently per temperature range.
Watch out: Only exact if the terms are really independent given the joint case. Equal costs may be resolved differently from the nested loop, so fix the tie order. The project also ends the magnitude loop early at a set iteration limit. Measured for this catalogue on a Ryzen 9 7900X: stopping after three worse values was faster still (22.9-519x), but only with a single valley
Seen in SVT-AV1: 47e6f527c4 2019-01-31 The first version already searches the scale factors of the two colour planes this way: one cost per plane, sign and magnitude, combined through the joint sign.

### svtav1-016 — Refine only the part of the list that carries the value
Lens: algorithms · Source: SVT-AV1
Principle: If items are ordered by importance, apply the expensive refinement to the first share and leave the tail as it is.
Why it is faster: The gain per item falls along the list while the cost stays the same. A cut-off relative to the block size gives a fixed upper limit for the time per block.
Applies elsewhere: Web / backend: Re-rank only the first results of a search. • Native / systems: Polish only hot functions with the expensive optimiser. • Audio / DSP / graphics: Low-frequency coefficients, the loudest partials of a sound. • Embedded: Refine only the strongest detections.
Watch out: The untouched tail must still be valid. If the refinement can also remove items at the end of the list, cutting it off changes the length and may cost compression. Measured for this catalogue on a Ryzen 9 7900X: with few non-zero numbers 0.78-1.93x (base), 0.85-1.19x (native); on dense blocks an eighth of the list left 66.5-83.3% of the wanted changes undone
Seen in SVT-AV1: 23260bd584 2025-12-15 Adds a divisor to the rate-distortion optimised quantisation so that only low-frequency coefficients are refined; with 0 the whole block is processed, higher levels use 4.

### svtav1-017 — Estimate from the input to break a feedback loop
Lens: algorithms · Source: SVT-AV1
Principle: Where each step needs the finished output of the last one, a rough first pass can use the original input instead. It is close to the output and available at once.
Why it is faster: The estimate no longer needs the inverse steps that rebuild each block, and blocks lose their serial dependency. The numbers are slightly off, since the original differs from the coded result, more so at low quality.
Applies elsewhere: Web / backend: Estimate the size of a transaction chain from the inputs before running it. • Native / systems: Approximate branch or cache models that ignore feedback. • Audio / DSP / graphics: First-pass mode decision, open-loop predictor choice in audio codecs. • Embedded: Plan a control sequence from the set points before closing the loop.
Watch out: Use it for decisions only. The final coding has to use the real output, or encoder and decoder drift apart. Measured for this catalogue on a Ryzen 9 7900X: no gain on one core when coding follows (0.89-1.05x); up to 31.9% more cost with coarse steps on flat pictures, against 5.67% with rebuilt neighbours
Seen in SVT-AV1: 10afac3ce6 2025-12-15 Uses source samples in place of rebuilt ones for the intra prediction in the light first partition pass of all-intra encoding.

### svtav1-019 — Estimate a long cost from its length alone
Lens: algorithms · Source: SVT-AV1
Principle: If an exact cost needs a pass over all entries and the length of the list already explains most of it, use a linear formula for long lists.
Why it is faster: The length is known from the previous step. The estimate takes constant time, precisely where the exact count is most expensive. It is good enough for ranking, not for the final size.
Applies elsewhere: Web / backend: Estimate the transfer time from the row count. • Native / systems: Instruction count as a proxy in compiler heuristics. • Audio / DSP / graphics: Bit cost of coefficient blocks during mode search. • Embedded: Battery cost of a transmission from its length.
Watch out: Fit the constants on real data and check them for each quality level. Compare options only with costs from the same method. Measured for this catalogue on a Ryzen 9 7900X: it is only an estimate, with a mean error of 9.46-14.2%
Seen in SVT-AV1: efa8935315 2026-06-02 Extends a cheap coefficient cost based on the position of the last non-zero coefficient from luma to chroma, and skips cost estimates whose result is not needed.

### svtav1-028 — Compare with a constant without filling a block
Lens: laziness · Source: SVT-AV1
Principle: If a prediction is one value for the whole block, keep that value in a register and compare the source directly with it.
Why it is faster: Filling a block writes every sample and the comparison loads them again. The fused form has half the memory traffic and no scratch buffer.
Applies elsewhere: Web / backend: Compare a column with a literal without materialising it. • Native / systems: Broadcast scalars in array libraries. • Audio / DSP / graphics: Flat prediction, distance from silence. • Embedded: Compare a buffer with an erased-flash pattern.
Watch out: Each fused pair of steps is another kernel to maintain. Do it for the pairs that dominate the profile. Measured for this catalogue on a Ryzen 9 7900X: for one guess in a transformed difference 1.26-1.36x (base), 0.88-1.07x (native); with 3 or more guesses transforming the source once was usually faster
Seen in SVT-AV1: 7752a5f118 2026-11-20 Uses a kernel for the error against the average of the borders in the look-ahead model, in place of prediction and comparison. • 853096a36b 2026-11-20 Adds the AVX2 version of that kernel. • 14de678bbe 2026-11-20 Adds the Neon version. • 7f05bdc90f 2026-12-01 Moves the tests for available borders out of the loops.

### svtav1-033 — Do not retry kinds the same place just rejected
Lens: caching · Source: SVT-AV1
Principle: When the same item is evaluated again under slightly different conditions, its earlier choice is a strong hint. Try only options of the same kind as the one that won before.
Why it is faster: The hint is one lookup and removes whole groups of options. It pays when repeated evaluations of the same place are common, for example in a search over overlapping partitions.
Applies elsewhere: Web / backend: Reuse the plan family of the last run of a parameterised query. • Native / systems: Adaptive algorithms that remember the last good strategy per call site. • Audio / DSP / graphics: Repeated coding of the same area in partition search. • Embedded: Start a radio scan with the band that worked last.
Watch out: Errors persist: a wrong first choice restricts all later ones. Refresh the memory now and then, or allow a full search if the result is poor.
Seen in SVT-AV1: c6577425b1 2020-02-20 If the earlier similar block at the same place and size did not choose a compound prediction, none is offered; if it chose intra prediction, no inter candidates are.

### svtav1-049 — Test a whole group of running sums halfway
Lens: branching-fast-paths · Source: SVT-AV1
Principle: Sums of non-negative terms only grow. If all sums of a vector are already at or above the best result after half the terms, skip the other half for the whole group.
Why it is faster: One vector minimum and one compare replace a test per position, and the branch is predictable when most candidates are poor. A single check in the middle keeps the overhead small, while checks after every row would cost more than they save.
Applies elsewhere: Web / backend: Stop scoring a batch of documents when no partial score can still reach the top list (with upper bounds). • Native / systems: Distance computations in clustering, eight centroids at a time. • Audio / DSP / graphics: Block matching, codebook search in speech coding. • Embedded: Matching against stored gestures or wake words.
Watch out: Works for sums that only grow. With a tie rule such as “earlier wins”, an equal partial sum may be skipped too; with “later wins” it may not. Measured for this catalogue on a Ryzen 9 7900X: on noisy input without a good limit it only tied the group without a test (0.97-1.03x)
Seen in SVT-AV1: 2a0e80bb0b 2026-10-30 The 16- and 32-wide search loops with dot-product instructions compute the top half for eight positions and skip the bottom half if none is below the best. Bit-exact; 0.9969 times the instructions on an Apple M1.

### svtav1-051 — Stop refining once a coarser result is empty
Lens: branching-fast-paths · Source: SVT-AV1
Principle: If the best coarse version leaves nothing to encode, finer versions can only add overhead. End the refinement loop there.
Why it is faster: Flat and well-predicted blocks are frequent, and for them one test avoids all deeper levels. The assumption fails only in rare cases where a finer split helps although nothing is left.
Applies elsewhere: Web / backend: Stop drilling into sub-queries when the parent aggregate is zero. • Native / systems: Stop splitting a tree node whose samples all have the same label. • Audio / DSP / graphics: Transform size search, adaptive tessellation of flat surfaces. • Embedded: Stop zooming into a scan range that holds no signal.
Watch out: Check that an empty result really is final in your format. If finer levels can still lower the error, this is a speed/quality choice. Measured for this catalogue on a Ryzen 9 7900X: no gain on detailed or noisy input (0.96-1.09x), and up to 11.1% more cost on smooth input
Seen in SVT-AV1: b74ca18157 2019-12-13 Leaves the search over transform sizes when the best size so far has only zero coefficients, and skips depth 2 unless depth 1 is the best. The flag is set to 1 for all pictures in that commit.

### svtav1-067 — Serve the other axis through a transpose
Lens: compiler-build · Source: SVT-AV1
Principle: If two families of kernels differ only by exchanging rows and columns, keep one and transpose its output for the other.
Why it is faster: Less code means a smaller download and fewer instruction cache misses. It costs a transpose, so it suits the rarely used direction.
Applies elsewhere: Web / backend: One generic report with pivoted output. • Native / systems: Column operations through row kernels. • Audio / DSP / graphics: Separable filters, directional prediction. • Embedded: Portrait and landscape drawing with one routine.
Watch out: Slower in the replaced direction, so look at its share of the time first. Compare the results with the special kernels for all sizes. Measured for this catalogue on a Ryzen 9 7900X: speed alone is about equal to a kernel of its own (0.78-1.21x, slowest at 8 x 8); the gain is 4-10 times less code
Seen in SVT-AV1: b9d220f8a8 2026-10-30 In compact builds, predicts from the left edge with the kernel for the upper edge and a transpose, in place of 19 kernels: −15 KB code, about +0.1% instructions at the video-on-demand presets. Other builds keep the special kernels.

### svtav1-090 — Scan back over the zeros and clear on the way
Lens: simd · Source: SVT-AV1
Principle: If the end of a block mostly rounds to zero, test it from the back in vectors against the zero threshold, write zeros for each such group, and process only the rest.
Why it is faster: The test needs one compare per group instead of the full arithmetic. The store of zeros in the same loop avoids a later call to clear the tail, and costs nothing when nothing is skipped.
Applies elsewhere: Web / backend: Trim empty cells at the end of rows before serialising. • Native / systems: Strip trailing zeros or spaces in vectors. • Audio / DSP / graphics: Quantisers, noise gates at the end of a sound. • Embedded: Find the last programmed byte in flash.
Watch out: Skip a group only if all its values are below the threshold of the exact code. In dense blocks the scan ends at once, at the cost of one test. Measured for this catalogue on a Ryzen 9 7900X: a full pass with a masked maximum was faster if half or more of the diagonals of a block of 16 x 16 were filled, or all of 32 x 32 (scan back 0.74-0.93x of its speed)
Seen in SVT-AV1: 4ad26c1727 2026-06-10 Adds the scan to the quantiser for high bit depth. The message gives about 1.6 times (a quarter non-zero) to 1.9 times (sparse) on a 32×32 block (M1 Pro), and no change for dense blocks. • 3e06312297 2026-06-12 Writes the zeros in the scan loop instead of clearing the tail afterwards.

### svtav1-092 — Use −1 for “none” in a masked maximum
Lens: simd · Source: SVT-AV1
Principle: To find the largest index among marked lanes, replace unmarked lanes by −1. The count is the maximum plus one, also when nothing is marked.
Why it is faster: A mask of ones is −1 already, so no constant or addition per vector is needed. The single addition happens after the reduction.
Applies elsewhere: Web / backend: Last matching row per batch in columnar engines. • Native / systems: Last set element in compaction kernels. • Audio / DSP / graphics: End of block, last sample above a threshold. • Embedded: Highest pending interrupt number.
Watch out: The lanes have to be signed. An unsigned maximum would take −1 for the largest value. Measured for this catalogue on a Ryzen 9 7900X: storing position + 1 with zero for none was equally fast (0.99-1.05x); the gain comes from the masked maximum
Seen in SVT-AV1: f86adc26b6 2025-07-17 Removes the addition of 1 for every vector from the end-of-block search of the Neon quantisers and adds it once after the final maximum.

### svtav1-093 — Flip the top bit to fit a mixed-sign product
Lens: simd · Source: SVT-AV1
Principle: Dot-product instructions often want one signed and one unsigned byte. Flip the top bit of one operand to turn 0..255 into −128..127, and add 128 times the sum of the other one at the end.
Why it is faster: Four products per lane are added in one instruction without widening. The correction needs only a plain sum, which is often needed anyway.
Applies elsewhere: Web / backend: Quantised embedding similarity. • Native / systems: Integer neural network layers with a zero point. • Audio / DSP / graphics: Variance and correlation of 8-bit samples. • Embedded: Mixed-sign multiply-accumulate units.
Watch out: The variants of these instructions that saturate intermediate sums would give wrong results for large values; use the exact one. The flip pays when the flipped side is reused. Measured for this catalogue on a Ryzen 9 7900X: with one candidate slower than a plain 16-lane sum (0.73-1.08x); with 64 only 0.97-1.22x against four candidates per source load
Seen in SVT-AV1: 94d361fd28 2026-10-31 Computes the product sums of block variances with the AVX-512 instruction for unsigned by signed bytes on source ^ 0x80, and proves the correction in a comment.

### svtav1-094 — Build an edge mask by comparing lane numbers
Lens: simd · Source: SVT-AV1
Principle: A mask such as “lane is inside the row” is a range test on the lane number. Compare a constant vector of lane numbers with the two limits.
Why it is faster: Building the mask in a byte array takes a loop, eight stores and a wider load that has to wait for them. Two vector compares and an “and” stay in registers.
Applies elsewhere: Web / backend: Validity masks for the last partial batch. • Native / systems: Tail masks for vector loops of any length. • Audio / DSP / graphics: Picture borders, partial audio blocks. • Embedded: Range checks for a group of channels.
Watch out: Limits must fit the lane type. Where an edge is absent, use the smallest or largest value so that the compare always passes. Measured for this catalogue on a Ryzen 9 7900X: with edges at one block in 32, a plain loop as compiled was faster in the base build: the comparison ran at 0.63-0.66x base, 1.00-1.02x native of its speed
Seen in SVT-AV1: c06d2ef442 2026-10-30 Builds the border masks of the 8-bit directional filter with vector compares. The message for the change gives 0.9959 times the instructions on an Apple M1.

### svtav1-095 — Run the inside in narrow lanes, without the marker value
Lens: simd · Source: SVT-AV1
Principle: If a special value for “outside” forces a wider type, use it only at the border. The inner area has no such value and can use the narrow type.
Why it is faster: Eight-bit lanes hold twice as many samples, and neither the widening copy nor the test for the marker is needed. The border is a small share of the area.
Applies elsewhere: Web / backend: Split nullable columns into batches without nulls and the rest. • Native / systems: Loop peeling at the borders of stencils. • Audio / DSP / graphics: Directional filters, blur, resampling. • Embedded: Handle wrap-around of a ring buffer apart from the straight part.
Watch out: Two paths must give equal results where they meet; test all combinations of edges. The snippet’s filter is a simple example.
Seen in SVT-AV1: 7bc48941ea 2026-06-09 Adds a Neon filter and direction search that work on 8-bit samples for inner blocks; blocks at the frame edge keep the 16-bit path with a marker. Bit-exact. • 47f1296ae2 2026-08-13 Adds AVX2 and SSE4.1 versions, including a border version that uses masks.

### svtav1-098 — Vectorise leftover columns across the positions
Lens: simd · Source: SVT-AV1
Principle: When the last columns of a block do not fill a vector, turn the loop: compare one source value with many positions at once.
Why it is faster: The leftover has only 1 to 3 values per row but the search has many neighbouring positions. One broadcast value against a full vector of neighbours uses all lanes. The scalar version also stored small values and loaded them as one wide vector, which stalls.
Applies elsewhere: Web / backend: Vectorise over rows when columns are few. • Native / systems: Batched small matrix operations. • Audio / DSP / graphics: Odd widths in filters, short correlation lengths. • Embedded: Loop interchange for short inner loops.
Watch out: Reads extend beyond the block by the number of positions; the buffer needs that margin. Test the odd sizes, since standard sizes never reach this code. Measured for this catalogue on a Ryzen 9 7900X: at 5 or 7 leftover columns a masked load past the end comes close or wins: this technique ran at 0.91-1.62x of its speed
Seen in SVT-AV1: 8130eb4f5d 2026-10-21 Vectorises the 1 to 3 leftover columns over 8 or 16 positions. For 360×640 video the message gives a fall of the kernel from 3.97% to 0.71% of the cycles and −2.5% for the encoder. Sizes without such a rest are not affected.

### svtav1-102 — Split ten-bit samples into an eight-bit and a two-bit plane
Lens: memory-layout · Source: SVT-AV1
Principle: Store the upper 8 bits as normal bytes and the lower 2 bits packed four to a byte. Coarse stages then read only the byte plane.
Why it is faster: The data takes 10 bits instead of 16 per sample, and every 8-bit kernel can be used on the upper plane with twice the lanes. The full value is rebuilt only where needed.
Applies elsewhere: Web / backend: Keep a coarse column for filtering and a fine one for the result. • Native / systems: Split floats into byte planes for better compression. • Audio / DSP / graphics: Preview from the upper bits, motion search on 8 bits. • Embedded: 12-bit sensor data in packed form.
Watch out: Rebuilding costs time in every full-precision stage. Decisions on the upper bits round down and can differ slightly. The snippet needs a multiple of four samples per row.
Seen in SVT-AV1: 0a04241d0e 2021-08-25 Adds routines that split samples into a byte plane and a packed two-bit plane, among optimisations of 10-bit handling. • 796bc3132d 2021-08-25 Adds an AVX2 version of the split. • 1999df13cd 2022-02-06 Adds an AVX2 version of the unpacking into two planes.

### svtav1-106 — Pack results back to back when one thread writes
Lens: memory-layout · Source: SVT-AV1
Principle: Fixed slots of the largest size are only needed when several workers write at the same time. With a single writer, let each result start where the last one ended.
Why it is faster: Results are usually much smaller than the worst case, so the packed form touches a fraction of the pages and stays closer together in the cache.
Applies elsewhere: Web / backend: Append-only response or log buffers per thread. • Native / systems: Bump allocation of compiler records. • Audio / DSP / graphics: Coded blocks per tile, event lists. • Embedded: Variable-length records in a flash page.
Watch out: The start offsets must be stored. With several writers, each needs its own region or an atomic reservation. The total still has to be bounded. Measured for this catalogue on a Ryzen 9 7900X: with a buffer used again the gain is small in some cases (0.92-2.43x)
Seen in SVT-AV1: 2112899c17 2026-11-06 Packs the coded block records of the superblocks if only one thread codes them. The message gives 0.35 MiB less resident memory for low-delay 360p, 1.6 for 720p and 3.2 for 1080p.

### svtav1-107 — Share one entry between all inner cells
Lens: memory-layout · Source: SVT-AV1
Principle: If a property of a grid cell depends only on whether it touches the right or bottom edge, store the inner case once plus one entry per edge cell.
Why it is faster: The table grows with the sum of width and height instead of the product. It takes less time to fill and stays in the cache.
Applies elsewhere: Web / backend: Default permission plus exceptions. • Native / systems: Boundary classes in stencil codes. • Audio / DSP / graphics: Tile borders in pictures and maps. • Embedded: Sparse configuration tables.
Watch out: The selection adds a test or two per access. All inner cells must really be equal; check it once against the full table. Measured for this catalogue on a Ryzen 9 7900X: reading ran at 0.85-1.81x of a full table, and small tables gained least; the main gain is in building and memory
Seen in SVT-AV1: 6db4471b6e 2025-09-08 Allocates the table of permitted blocks for width plus height superblocks in place of width times height.

### svtav1-119 — Cut coarser when several jobs are in flight
Lens: scheduling · Source: SVT-AV1
Principle: If several pictures or requests are processed at once, parallelism comes from their number. Each one can then be cut into a few wide bands.
Why it is faster: Fewer pieces mean fewer wake-ups and less set-up, and a band keeps its rows in the cache of one core. The cores stay busy because other jobs also have pieces ready.
Applies elsewhere: Web / backend: Parallelise over requests rather than inside each. • Native / systems: Outer-loop parallelism in batch jobs. • Audio / DSP / graphics: Several frames or tracks at once. • Embedded: One task per channel instead of per sample block.
Watch out: A single job in flight, for example with low delay, still needs the fine grid. CPU time and wall time can move in opposite directions, so measure both. Measured for this catalogue on a Ryzen 9 7900X: no change below half as many jobs as cores; at as many jobs as cores one piece each was best; cheap pieces favour the fine grid by up to 5%
Seen in SVT-AV1: 942e8d0c89 2026-11-01 Uses full-width bands for motion search, temporal filtering and look-ahead at parallelism levels 2 to 4 in random access. The message gives −1.6 to −3.2% CPU time; without pinning on a machine with many cores the wall time rose by 1.8 to 2.8%.

### svtav1-121 — Run the whole pipeline in one thread on one core
Lens: scheduling · Source: SVT-AV1
Principle: If only one core may be used, call the stages in turn from a simple loop instead of starting a thread per stage.
Why it is faster: There are no locks, no sleeping and waking, and no context switches. Draining one stage before the next keeps its code and tables in the cache.
Applies elsewhere: Web / backend: Run a worker pipeline inline in tests or small containers. • Native / systems: Cooperative schedulers, single-threaded event loops. • Audio / DSP / graphics: Offline processing of many files, one process each. • Embedded: Super-loop instead of an operating system.
Watch out: A stage must not block while waiting for another one, or the loop stops for ever; it has to return instead. Bounded queues need a rule for the full case. Measured for this catalogue on a Ryzen 9 7900X: with long stages (16384 steps) only 1.07-1.17x, and draining a stage gave 0.99-1.05x against taking each item through all stages
Seen in SVT-AV1: d48008dd89 2026-05-08 Adds a mode in which one thread runs all stages. • d3c4cb3947 2026-07-02 Leaves out queue structures that this mode does not use.

### svtav1-123 — Add workers to the slowest stage
Lens: scheduling · Source: SVT-AV1
Principle: The throughput of a pipeline is that of its slowest stage. Find it, and give the next thread to it, not to all stages alike.
Why it is faster: A stage with a little too few workers leaves all others waiting. One more thread there can matter more than many elsewhere.
Applies elsewhere: Web / backend: Scale the service with the longest queue. • Native / systems: Balance of parser, transform and writer threads. • Audio / DSP / graphics: Encoder and render pipelines. • Embedded: Task priorities by measured load.
Watch out: After the change another stage is the slowest; measure again. The balance differs with resolution and settings. The snippet’s greedy rule is an illustration, the project sets fixed counts. Measured for this catalogue on a Ryzen 9 7900X: no gain with equal stages or one thread each; twice as many threads as cores, capped at the pieces, was mostly better (1.04-1.59 against 1.10-3.03 times perfect sharing)
Seen in SVT-AV1: 6b72cf3e51 2025-06-22 Raises the threads for deblocking from 2 to 3 and for entropy coding from 3 to 4. The message gives 17% more speed for variable bit rate at 1080p, 7% and 10% of it from the two changes.

### svtav1-125 — Compute only the outputs that are kept
Lens: signal-processing · Source: SVT-AV1
Principle: If only the low part of a transform is used, leave out all operations that lead to the other outputs, in both directions.
Why it is faster: A fast transform is a graph, so unused outputs remove a good part of its later stages. In two dimensions the second pass also has only a half or a quarter of the lines.
Applies elsewhere: Web / backend: Compute only the requested aggregates. • Native / systems: Partial sorts, truncated decompositions. • Audio / DSP / graphics: Pruned FFTs, thumbnails from low coefficients. • Embedded: Single-bin detectors in place of a full spectrum.
Watch out: The missing part contains real energy: if it is ignored, costs are underestimated. The snippet uses the direct formula to show the principle, not a fast algorithm. Measured for this catalogue on a Ryzen 9 7900X: halving the block first was faster (6.59-14.0x base, 3.48-5.78x native against 1.68-3.83x) but changed the corner by 6.09-52.4%
Seen in SVT-AV1: db48b92a9a 2020-11-18 Introduces a choice of coefficient shape in the transform calls (all, lowest half, lowest quarter, only the average) as part of a faster preset. • a7c68e81f7 2026-10-31 Fuses the quarter version with the difference.

### svtav1-126 — Measure dropped data before reordering it
Lens: signal-processing · Source: SVT-AV1
Principle: If part of the data is only summed and then discarded, do the sum before a costly reordering. A region that maps onto itself needs no reordering at all for a sum.
Why it is faster: Transposing a large block touches every value with a poor access pattern. When only one quarter is kept, only that quarter has to be transposed, and the sum can run in the same pass as the rounding.
Applies elsewhere: Web / backend: Aggregate before the shuffle in distributed queries. • Native / systems: Filter before sorting or converting the layout. • Audio / DSP / graphics: Energy checks before channel interleaving. • Embedded: Checksum before byte-order conversion.
Watch out: The sum must not depend on the order; float sums do in the last digits. The dropped region has to be symmetric under the reordering. Measured for this catalogue on a Ryzen 9 7900X: only 0.97-1.19x; computing just the kept outputs and taking the energy from the total gave 1.32-3.53x with 0.42-2.58% energy error
Seen in SVT-AV1: f7ccd7ac9e 2026-10-30 Combines rounding, the energy of the three dropped quarters and the transpose of the kept 32×32 corner of the 64×64 transform. The message gives 0.9946 times the instructions on an Apple M1. • 28c942a85c 2026-11-01 Adds the AVX-512 version.

### svtav1-128 — Derive neighbouring results in one pass
Lens: signal-processing · Source: SVT-AV1
Principle: If the results for left and right neighbours use the same intermediate values one step apart, compute the values once and use each of them twice.
Why it is faster: The half sample to the right of one position is the one to the left of the next. A joint pass saves half of the interpolation and also shares the load of the source.
Applies elsewhere: Web / backend: Moving averages of adjacent windows. • Native / systems: Finite differences on both sides of a grid point. • Audio / DSP / graphics: Sub-pixel search, fractional delay search. • Embedded: Early and late gates in a receiver.
Watch out: All results are computed even if the search would have stopped after the first. The snippet shows two of the four directions and a sum of absolute errors. Measured for this catalogue on a Ryzen 9 7900X: against one source load for four separate comparisons only 0.83-1.24x
Seen in SVT-AV1: e82dea2923 2026-10-31 Computes the four half-pixel errors around a full-pixel centre in one pass over the reference, for widths 16, 32 and 64 with AVX-512. The message gives 1.2 to 1.3 times against four calls and −0.31% instructions; the change in cycles was not resolved.
