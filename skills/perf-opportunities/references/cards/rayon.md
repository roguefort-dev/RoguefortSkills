# Rayon — technique cards (46)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### rayon-NNN " rayon.md

### rayon-001 — Let a source report its exact length and take the direct path when it does
Lens: algorithms · Source: Rayon
Principle: Give a generic pipeline an optional "my exact length is n" query that passes through length-preserving stages. When it answers, use the indexed path that writes to final positions. Otherwise fall back to segments.
Why it is faster: The indexed path needs one allocation and no joining, but it must know every item position. Callers seldom know which of their pipelines qualify, so asking at run time gives the fast path to all of them. The query costs one call per pipeline, not per item. A range with a wide integer type can qualify as well, by driving it as an index from zero plus an offset.
Applies elsewhere: Web / backend: Serialisers that set Content-Length and allocate once when the body size is known. • Native / systems: Generic collect, extend and copy routines with a size hint. • Audio / DSP / graphics: Effect chains that keep the block length can process in place; resamplers cannot. • Embedded: Known-length transfers go straight to DMA, others through a chunk buffer.
Watch out: The length must be exact and not an estimate, because uninitialised slots may otherwise be exposed. Verify the written count before publishing the buffer.
Seen in Rayon: 870bf5b 2016-11-21 Added the optional length query, which lets collecting into a vector use the indexed consumer when the iterator is exact. • 383af35 2018-06-18 Answered the query for ranges of 64-bit and 128-bit integers that fit the machine word, driving them as 0..len and mapping to the larger type. • a4070a7 2024-02-09 Moved the check down one layer, so that every collection built through segments also gets a single vector in the indexed case.

### rayon-002 — Stop only the pieces that can no longer beat the best position found
Lens: algorithms · Source: Rayon
Principle: For "first match in order", share the lowest matching position so far. A piece gives up when that position is below its own range. Pieces further left must go on, since they may still hold an earlier match.
Why it is faster: A plain stop flag would give the wrong answer, and searching everything wastes the work to the right of the match. One shared integer prunes all pieces to the right at once and keeps the exact sequential result. Pieces need only the lower bound of their range, which splitting supplies for free.
Applies elsewhere: Web / backend: First matching rule or route in a long ordered list, evaluated in parallel. • Native / systems: Parallel regex or substring search, first failing test, first differing byte. • Audio / DSP / graphics: Locating the first clipped sample or the first onset in a long file. • Embedded: First bad block in flash, scanned by two cores.
Watch out: If the match is near the start, most of the work in other pieces is wasted anyway. For that case search in growing blocks. Measured for this catalogue on a Ryzen 9 7900X: for matches at or after the middle of the input it only tied with unpruned pieces, 0.79x to 1.30x; a match in the first 0.1% mostly gained, up to 16x.
Seen in Rayon: 2d017b2 2016-12-20 Added find_first and find_last: each consumer keeps the bounds of its part and is full once the shared best position is strictly better than anything it could find. • 48157c4 2016-12-22 Unified that test for both directions in one "better position" function.

### rayon-003 — Compare sequences by searching for the first difference
Lens: algorithms · Source: Rayon
Principle: A lexicographic comparison is decided by the first pair of unequal elements. Express it as an early-exit search for that pair and compare only it, instead of reducing the comparison results of all pairs.
Why it is faster: A reduction has to visit every element even when the first pair already decides. The search stops early and reuses the pruning of an ordered parallel search. Only for equal inputs do both versions read everything.
Applies elsewhere: Web / backend: Comparing cached and fresh documents, or version vectors. • Native / systems: Key comparison in sorted runs, memcmp-like helpers and tree diffs. • Audio / DSP / graphics: Golden-file tests: find the first differing sample or pixel. • Embedded: Verifying a flashed image against its source.
Watch out: For short sequences a simple serial loop wins. Partial orders need care: an unordered pair, such as one with NaN, also counts as a decision.
Seen in Rayon: 3bbce41 2017-01-25 Replaced the reduction in cmp and partial_cmp by find_first, since such comparisons "are entirely decided by the first unequal elements".

### rayon-004 — Search in parallel blocks of doubling size
Lens: algorithms · Source: Rayon
Principle: When a parallel search will probably stop early, process the input as a sequence of blocks. Work in parallel inside a block and check for a result between blocks. Double the block size each time.
Why it is faster: Splitting the whole input in halves sends most workers to regions that a sequential search would never have reached. Small first blocks keep the wasted work proportional to the position of the match. Doubling keeps the number of synchronisation points logarithmic when the match is late or missing.
Applies elsewhere: Web / backend: Scanning log segments newest first, a few at a time, until enough hits exist. • Native / systems: Parallel search, speculative execution and test runners that stop at the first failure. • Audio / DSP / graphics: Looking for the first transient or scene cut in a long recording. • Embedded: Scanning a journal for its end marker.
Watch out: Each block boundary is a barrier where fast workers wait for slow ones. If the match is usually far away, start with a larger block. Measured for this catalogue on a Ryzen 9 7900X: with cheap tests on 50,000 to 1,000,000 items it ran at 0.15x to 1.0x of one full parallel search with pruning, even for early matches.
Seen in Rayon: 1a49db3 2021-02-04 Added iteration by blocks of given sizes, recommended for find_first. The documentation describes a search for which two threads give no speed-up at all without blocks, because everything right of the middle is useless work.

### rayon-005 — Walk trees with an explicit stack and give away its oldest half
Lens: algorithms · Source: Rayon
Principle: Keep the nodes still to visit in one array used as a stack, instead of recursing with a list of children per node. When another worker needs work, hand over the bottom half of the array. Those are the oldest entries and usually the largest subtrees.
Why it is faster: One growing array replaces an allocation per node and a call frame per level. Splitting is a copy of a contiguous range. The unexplored work is visible as data, so it can be divided at any moment, which a call stack does not allow.
Applies elsewhere: Web / backend: Crawlers, dependency graphs and nested JSON visitors. • Native / systems: File-system walks, garbage-collector mark stacks, compiler passes over syntax trees. • Audio / DSP / graphics: Scene-graph and bounding-volume traversal. • Embedded: Walking directory or menu trees without risking stack overflow.
Watch out: If visit order matters for the result, the given-away half must be joined after the kept half. A single long chain cannot be split this way.
Seen in Rayon: b56ae42 2021-03-31 Made the prefix tree walk faster by removing the vector allocations and the recursion. • 5f97d07 2021-04-15 Pushed children in reverse using double-ended iteration, and removed the allocation made in task splitting.

### rayon-006 — Split delimited text near the middle and remember what was already searched
Lens: algorithms · Source: Rayon
Principle: To divide text at a separator without a first pass, look forward from the midpoint and, if nothing is found, backward. Store with each half how far it may still contain separators, so that later splits skip the regions known to have none.
Why it is faster: A preliminary scan for all separators is serial and touches all memory before the parallel work starts. Local searches cost only the distance to the nearest separator. The watermark stops long separator-free stretches from being read again at every level of splitting.
Applies elsewhere: Web / backend: Parallel parsing of large newline-delimited JSON or CSV uploads. • Native / systems: Log search, source-file indexing and word counting on mapped files. • Audio / DSP / graphics: Cutting long recordings at silences near the wanted split point. • Embedded: Splitting a command buffer at message delimiters between two cores.
Watch out: It works only if a separator can be recognised locally. Formats with quoting or escapes, such as CSV with embedded newlines, need extra state. In UTF-8 the midpoint must be moved to a character boundary.
Seen in Rayon: d57fe13 2016-12-20 Dropped the scan before splitting and introduced the tail marker, keeping the property that "the same chunk of memory will not be read more than once". • 05616f6 2017-05-01 Shared the same producer between strings and slices.

### rayon-007 — Sort pairs of precomputed key and narrow index
Lens: algorithms · Source: Rayon
Principle: If a sort key is costly to compute, compute it once per element in parallel. Sort small pairs of key and original index, and reorder the elements at the end. Use the smallest index type that can hold the length and that really makes the pair smaller.
Why it is faster: A comparison sort by key evaluates the key function on the order of n log n times, while this evaluates it n times. Only small pairs are moved during the sort, not the elements. Because every index is unique, a fast unstable in-place sort gives the stable order.
Applies elsewhere: Web / backend: Sorting records by a normalised or locale-aware string. • Native / systems: Sorting files by metadata, or objects by hash or distance. • Audio / DSP / graphics: Depth sorting: compute view depth once, sort key and index, then reorder draw calls. • Embedded: Sorting an index table of flash records without moving the records.
Watch out: If the key is a plain field, the extra memory and final reordering can cost more than they save. Check that the narrow index survives struct padding, since a 64-bit key with an 8-bit index still takes 16 bytes. Measured for this catalogue on a Ryzen 9 7900X: with a cheap key it ran at 0.12x to 0.85x of sorting in place on sorted input; packing key and index into one integer was usually faster.
Seen in Rayon: e47edc8 2022-04-21 Ported the cached-key sort in parallel: keys are collected in parallel, pairs use an 8, 16, 32 or full-width index, and the pairs are sorted with the unstable parallel sort because it needs less memory. • 137be38 2022-05-13 Measured integers sorted by their string form: 3,464,639 ns/iter with cached keys, 6,865,096 for par_sort_by_key and 13,346,235 for par_sort_unstable_by_key.

### rayon-008 — Apply a sort permutation in place by following already moved slots
Lens: algorithms · Source: Rayon
Principle: Given, for each final position, the index its element came from, reorder the array with swaps only. If the wanted index lies before the current position, that element has been swapped away already. Follow the recorded indices until one is not smaller than the current position.
Why it is faster: No second array of elements is needed, which matters when elements are large or cannot be copied. Each element takes part in few moves, and the index array doubles as the record of where things went. The pass is serial, but it does far less work than the sort.
Applies elsewhere: Web / backend: Reordering several parallel columns by one sorted index. • Native / systems: Structure-of-arrays sorts and defragmenting object pools. • Audio / DSP / graphics: Reordering particle attributes or vertex streams by a sorted key. • Embedded: Rearranging large records in RAM without space for a copy.
Watch out: The permutation is destroyed, so copy it if several arrays need the same order. The access pattern is random, so for small elements the version with a copy can be faster. Measured for this catalogue on a Ryzen 9 7900X: with 8-byte elements in random order it ran at 0.36x to 0.62x of copying out and back; 512-byte elements on 30,000 items gained 2.3x to 5.1x.
Seen in Rayon: e47edc8 2022-04-21 Used this loop to reorder the slice after sorting the cached keys, overwriting the stored indices as it goes.

### rayon-009 — Merge two sorted runs in parallel by cutting the longer one in half
Lens: algorithms · Source: Rayon
Principle: Take the middle element of the longer run and find its place in the shorter run by binary search. This yields two independent merges, whose output positions are known. Use a lower bound or an upper bound depending on which side was cut, so that equal elements stay in order.
Why it is faster: In a parallel merge sort, the last merge touches all elements, and if it is serial it limits the total speed-up to a small number. Splitting by median costs one logarithmic search per cut and removes that limit. Cutting the longer run guarantees that each part keeps at most three quarters of the elements.
Applies elsewhere: Web / backend: Merging large sorted result sets on a worker pool. • Native / systems: External sort, table compaction and set union on sorted arrays. • Audio / DSP / graphics: Merging long time-sorted event or sample-marker lists. • Embedded: Two cores can merge from both ends towards the median.
Watch out: The wrong search variant breaks stability only for equal keys, which tests with distinct keys do not catch. Too low a serial limit drowns the gain in forks. Measured for this catalogue on a Ryzen 9 7900X: for 10,000 items, cutting once into 12 equal parts along the merge diagonal was 1.2x to 2.2x faster, because it needs fewer forks.
Seen in Rayon: a7c6f49 2017-06-22 Added par_merge with this split. Runs that together have fewer than 5,000 elements are merged serially. • b172eee 2017-06-27 Compared the stable parallel sort with the older demo merge sort: 710,419 against 1,145,700 ns/iter for random integers.

### rayon-010 — Detect runs that are already in order and leave them alone
Lens: algorithms · Source: Rayon · Also: Tantivy
Principle: Before merging two neighbouring sorted runs, compare the last element of the left with the first of the right. If they are in order, the two are already one run. The same idea applied to whole chunks detects ascending and strictly descending input, and a descending stretch is reversed only once.
Why it is faster: Real data is often partly sorted, for example appended logs. One comparison can save a merge of any length, so sorted input costs only the linear scan. The test is negligible next to a merge that is really needed.
Applies elsewhere: Web / backend: Re-sorting lists after small edits, or merging pages that are already ordered. • Native / systems: Log merging, and compaction of files whose key ranges do not overlap. • Audio / DSP / graphics: Event lists that are usually already in time order. • Embedded: Checking whether a journal is already ordered before sorting it.
Watch out: Reversing a descending run is stable only if it is strictly descending. Equal neighbours must end the run. Measured for this catalogue on a Ryzen 9 7900X: on random, reversed and few-valued input the test hardly ever fired and the whole merge sort tied, at 0.98x to 1.01x. For many runs, sort them by minimum first; if no neighbours overlap, concatenate them and copy whole encoded blocks unchanged.
Seen in Rayon: a7c6f49 2017-06-22 Sorted chunks of 2,000 elements in parallel, kept chunks found ascending or descending as they were, and joined neighbours that already follow each other before any merging. • b172eee 2017-06-27 Measured 32,101 ns/iter for ascending input against 251,556 for the demo merge sort, and 52,579 against 178,367 for descending input. • Also seen in Tantivy (tantivy-019): 4f8481a1e4 2021-05-21 Detects segments whose ranges of the sort key are disjoint, orders the segments by their minimum, and then uses the regular stacking merge.

### rayon-011 — Split off all keys equal to the pivot when the pivot repeats
Lens: algorithms · Source: Rayon
Principle: In a quicksort recursion, remember the pivot just left of the current range. If the newly chosen pivot is not greater than it, the pivot is the smallest possible value here. Move all elements equal to it to the front and continue only with the greater ones.
Why it is faster: With few distinct keys, ordinary partitioning keeps producing lopsided splits and degrades towards quadratic time. Peeling off each distinct value once bounds the work by n times the logarithm of the number of distinct keys. The check is a single comparison per partition step.
Applies elsewhere: Web / backend: Sorting rows by status, country or another column with few values. • Native / systems: General-purpose sort routines and group-by through sorting. • Audio / DSP / graphics: Sorting draw calls by material or shader id. • Embedded: Sorting log entries by severity.
Watch out: The previous pivot must be a true lower bound of the current range, so pass it on correctly to both sides. With only distinct keys, the check never helps. Measured for this catalogue on a Ryzen 9 7900X: with distinct keys it only tied, at 0.94x to 1.07x; with just two values, counting and overwriting was 3.4x to 4.5x faster.
Seen in Rayon: a7c6f49 2017-06-22 Included the equal-element partition in the parallel quicksort, triggered by comparison with the preceding pivot.

### rayon-013 — Try a few cheap repairs before redoing the whole job
Lens: algorithms · Source: Rayon
Principle: If signs suggest that the data is almost in the wanted state, scan for violations and fix up to a small fixed number of them locally. If the scan reaches the end, the job is done in linear time. If not, go on with the full algorithm, which benefits from the repairs.
Why it is faster: Nearly sorted input is common, and a linear scan with highly predictable branches is much cheaper than a full sort. The fixed limit caps the wasted effort at a few element shifts and at most one pass. The attempt is made only when the previous step looked well ordered, so random data hardly ever pays for it.
Applies elsewhere: Web / backend: Keeping a sorted view current after a few row updates. • Native / systems: Rebalancing, defragmentation and incremental layout before a full rebuild. • Audio / DSP / graphics: Re-sorting particles or draw calls that barely changed since the last frame. • Embedded: Correcting a mostly valid table without rewriting it.
Watch out: Without a trigger condition and a hard limit, the attempt becomes a cost on every random input. Each repair must keep the data valid. Measured for this catalogue on a Ryzen 9 7900X: with 1% of 1,000 items swapped, the failed attempt cost up to 1.6x; reversed input ran at 0.02x to 0.06x of a library sort that detects order.
Seen in Rayon: a7c6f49 2017-06-22 Added a partial insertion sort limited to 5 repairs, tried when the last partition was balanced and moved nothing. Slices shorter than 50 elements are only checked, because shifting there "has a performance cost". • b172eee 2017-06-27 Measured 130,483 ns/iter for mostly ascending input and 336,660 for random input with the unstable sort.

### rayon-014 — Share the best result so far and prune every branch against it
Lens: algorithms · Source: Rayon
Principle: In a parallel exhaustive search, keep the cost of the best complete solution in one shared variable. Drop a branch when a lower bound on its cost already reaches that value. Explore promising branches first, and switch to plain serial recursion when few choices remain.
Why it is faster: A good solution found by any worker immediately shrinks the search for all others, so the total work can fall far below that of the full tree. The variable changes rarely and is read with a cheap relaxed load. The serial cut-off stops tiny subtrees from becoming tasks.
Applies elsewhere: Web / backend: Constraint solvers for scheduling or pricing with a time limit. • Native / systems: Query-plan search, register allocation, packing and routing. • Audio / DSP / graphics: Motion search and codec mode decision with early termination. • Embedded: Small path planners with a fixed time budget.
Watch out: The bound must never overestimate, or the best solution is cut off. Work and run time depend on timing, so compare results and not node counts between runs.
Seen in Rayon: fa5bb59 2016-11-12 Added a parallel travelling-salesman solver on scopes: a priority queue of partial tours ordered by a lower bound, a relaxed atomic minimum weight for pruning, and a configurable size below which it searches serially.

### rayon-016 — Move the field every variant updates out of the variant
Lens: branching-fast-paths · Source: Rayon
Principle: If all variants of an object do the same work most of the time and differ only in a rare final step, lift the shared part into a common field. Match on the variant only when the rare step is reached.
Why it is faster: The frequent operation becomes one instruction at a fixed offset, small enough to inline, instead of a tag load, a branch and two copies of the same code. The variant is examined once in the life of the object. Nothing is lost except the freedom to lay out each variant independently.
Applies elsewhere: Web / backend: Response bodies or stream types that share a length counter and differ only at the end. • Native / systems: Reference counts in tagged unions, I/O buffers with several backing stores. • Audio / DSP / graphics: Voice types that share position and gain and differ only at the end of the sample. • Embedded: Drivers with a common transfer counter and a device-specific completion step.
Watch out: The common field must mean the same in every variant. If one variant needs a wider or differently ordered counter, the merge changes behaviour.
Seen in Rayon: f98eb57 2023-06-20 Added inlining hints to the scope counters and placed the counter first in both variants, so that they were likely to share one offset. • 32d3774 2023-06-21 Replaced the enum by one latch type with a direct counter field, after the branch in "set" still "showed up in perf profiles".

### rayon-017 — Start reductions from an identity value instead of "nothing yet"
Lens: branching-fast-paths · Source: Rayon
Principle: If an operation has a neutral element, such as 0 for sums or minus infinity for maxima, start each piece with it. That removes the test for "do I have a value already" from the loop and from every join.
Why it is faster: An optional accumulator needs a tag that is tested and carried for each item, which gets in the way of register allocation and vectorisation. With a neutral start, the loop body is just the operation. Empty pieces need no special case, because joining with the identity changes nothing.
Applies elsewhere: Web / backend: Aggregations over possibly empty groups. • Native / systems: Parallel sums, bounding boxes, bit sets and matrix accumulations. • Audio / DSP / graphics: Peak meters that start at zero, bounding volumes that start inverted. • Embedded: Min and max trackers that start at the type limits.
Watch out: The caller can no longer tell an empty input from one that reduces to the identity. The value must be a true identity, since it is inserted once per piece. Measured for this catalogue on a Ryzen 9 7900X: the compiler often removed the optional accumulator itself: integer sums tied at 0.90x to 1.01x, and float maxima over 1,000 or more items at 0.99x to 1.03x.
Seen in Rayon: 589b630 2016-02-07 Added a reduction with an identity that "avoids the overhead of tracking whether a particular value is first or not".

### rayon-018 — Partition in small blocks by recording offsets without branching
Lens: branching-fast-paths · Source: Rayon
Principle: Split partitioning into two steps for blocks of about a hundred elements. First compare every element with the pivot and record the offsets of the misplaced ones, always writing and advancing the write position by the comparison result. Then move the recorded elements in one go.
Why it is faster: With random data, the branch on "less than pivot" is mispredicted about half the time, and each miss costs more than ten cycles. Turning the comparison into an addition removes that branch. Small blocks keep the offsets in one byte each and in the first-level cache.
Applies elsewhere: Web / backend: Filtering typed arrays by a condition with mixed outcomes. • Native / systems: Quicksort, selection vectors in databases, garbage-collector sweeps. • Audio / DSP / graphics: Collecting indices of active voices, visible instances or clipped samples. • Embedded: On cores without branch prediction the gain comes from conditional instructions, so measure it.
Watch out: If the condition is predictable, as in nearly sorted data, the branching version is faster. It also does not help when the comparison itself is a costly call. Measured for this catalogue on a Ryzen 9 7900X: on reversed input it ran at 0.52x to 0.79x of a branching partition; on 1,000 random 8-byte keys a single scan with unconditional swaps was 1.9x faster.
Seen in Rayon: a7c6f49 2017-06-22 Added the unstable parallel sort with block partitioning: blocks of 128 elements, byte-sized offsets and a cyclic permutation to swap misplaced pairs. • b172eee 2017-06-27 Benchmarked the new sorts: 50,000 random integers took 336,660 ns/iter with the unstable sort, against 834,356 for the older demo quicksort.

### rayon-020 — Test the common bound once, then pick the child without a branch
Lens: branching-fast-paths · Source: Rayon
Principle: When descending a binary heap, first check whether the left child exists. Only then look at the right one, and add the result of the comparison to the child index. The bound tests are predictable, so keep them as branches and make only the comparison branch-free.
Why it is faster: The shape of the code matches what the processor predicts well and what it does not. The bound test fails only at the bottom of the heap, whereas the choice between children is random. Checking existence first also lets the compiler drop repeated bounds checks.
Applies elsewhere: Web / backend: Top-k selection and timer heaps in typed arrays. • Native / systems: Heapsort, priority queues and schedulers. • Audio / DSP / graphics: Voice-stealing priority queues and event timelines. • Embedded: Timer queues on cores with short pipelines, where the simpler bound test is the main gain.
Watch out: If comparison means following pointers or calling a function, that cost dominates and the select gains little. Measured for this catalogue on a Ryzen 9 7900X: on 1,000 sorted or reversed 8-byte keys it ran at 0.61x to 0.71x; with 32-byte elements, moving a hole gained more on presorted heaps.
Seen in Rayon: 859ce3c 2022-06-24 Restructured the heap descent like the standard library, whose change is cited there with a 10% speed-up. • 59db658 2024-04-04 Made the choice of the greater child branch-free. A comment notes that the bounds branch is highly predictable while the comparison "is better done branchless, especially for primitives".

### rayon-022 — Bring random bits into range with a mask and one subtraction
Lens: cpu-microopt · Source: Rayon
Principle: To turn random bits into an index below n without a division, mask them with the next power of two minus one. If the result is not below n, subtract n once. This fits when a slightly uneven distribution does not matter.
Why it is faster: An integer division takes many times as long as an AND, a compare and a subtract, especially with 64-bit operands. One subtraction is always enough, because the masked value is below twice n. The result favours low indexes somewhat, which is irrelevant for breaking up patterns.
Applies elsewhere: Web / backend: Picking a shard or a sample index in a hot path. • Native / systems: Randomised pivots, cache eviction candidates and skip lists. • Audio / DSP / graphics: Grain start positions and noise-table offsets. • Embedded: Cores without a hardware divider, where the gain is largest.
Watch out: Compute the mask outside the loop when n is constant. For uniform results, use the multiply-and-shift method or reject values out of range. Measured for this catalogue on a Ryzen 9 7900X: for independent draws it ran at 0.66x to 1.63x of the modulo on this CPU with its fast divider; draws that depend on each other gained 1.7x to 2.1x.
Seen in Rayon: a7c6f49 2017-06-22 Used it to pick three random swap positions that scatter patterns when a quicksort partition was badly unbalanced. The comment gives avoiding "costly operations" as the reason.

### rayon-024 — Pass whole runs between pipeline stages, not single items
Lens: compiler-build · Source: Rayon
Principle: Give each stage of a push pipeline a "consume this whole run" operation next to "consume one item", and implement it in every stage. A stage left with the default item-by-item version breaks the chain for all stages behind it.
Why it is faster: Pushing one item at a time moves the state of all stages in and out and checks for early exit on each item, which hides the loop from the optimiser. When the run goes down in one call, the innermost stage has a plain counted loop with its state in registers. The compiler can then unroll and vectorise it.
Applies elsewhere: Web / backend: Stream libraries: forward arrays of rows between operators instead of single rows. • Native / systems: Iterator and generator libraries, database operators, parsers with callbacks. • Audio / DSP / graphics: Process blocks per node, never one sample through the whole graph. • Embedded: Drivers that accept a buffer and a length rather than one byte per call.
Watch out: A bulk loop that forgets the early-exit check can process a huge input for nothing. Decide for each stage whether it needs the check.
Seen in Rayon: 7fa8b8d 2016-12-19 Let producers supply their own inner loop, for example for multidimensional arrays. • 07dff63 2017-01-15 Added the whole-iterator consume operation to folders. • 299a0f2 2017-03-15 Let reductions such as sum and product consume entire iterators at once. • c3a68df 2018-01-13 Specialised the producer side for several adaptors. • 68fba4f 2018-01-23 Specialised the consumer side of the for-each and no-op stages. • 6879a4c 2019-02-02 Specialised simple adaptors: counting a mapped range went from 1.6 s to 0.2 s, and a filtered vector collect from 24,671,619 to 6,026,401 ns/iter. • dd70530 2019-02-03 Did the same for while_some: 1.2 s to 0.4 s. • cabe301 2019-02-04 Did the same for intersperse: 5.7 s to 0.55 s.

### rayon-027 — Combine many parts as a balanced tree rather than a chain
Lens: compiler-build · Source: Rayon
Principle: When a macro, template or builder joins n components with a two-way operation, group them so that the nesting depth is log n and not n. The operation must be associative, or the result must be flattened afterwards.
Why it is faster: With a chain, the first component sits n - 1 wrappers deep, so every access or split passes through all of them and types grow long. In a balanced tree the depth is about four for twelve parts. That means fewer nested calls to inline, shorter type names and less work for the compiler.
Applies elsewhere: Web / backend: Composing many middleware functions or observable streams. • Native / systems: Expression templates, variant types, parser combinators and string concatenation. • Audio / DSP / graphics: Mixing n sources in a tree also reduces rounding error in floating-point sums. • Embedded: Adder trees in FPGA logic, or template-based register maps.
Watch out: Floating-point results change with the grouping. If the operation has side effects, their order must not depend on the nesting.
Seen in Rayon: 963a4d3 2019-12-05 Rewrote the macros that zip up to 12 iterators, so that they take 4 or 2 items at a time and reach log2 nesting depth.

### rayon-028 — Offer a byte-level scan for the ASCII-only case
Lens: simd · Source: Rayon
Principle: Splitting text on Unicode whitespace has to decode characters and consult a property table. If the caller knows that only ASCII delimiters matter, compare raw bytes. In UTF-8 this is safe, because bytes below 128 never occur inside a multi-byte character.
Why it is faster: The byte loop has no variable-length decoding and no table lookups, and can be vectorised. Every byte can also be tested on its own, so parallel splitting may start at any offset. The price is a separate function with a slightly different meaning.
Applies elsewhere: Web / backend: Tokenising HTTP headers, log lines and most machine-written text. • Native / systems: Lexers and command-line tools with an ASCII fast path. • Audio / DSP / graphics: Text headers of image and mesh formats. • Embedded: Command parsers on a serial port.
Watch out: Results differ for text with no-break or ideographic spaces, and vertical tab is not in this set either. Make the choice explicit in the function name.
Seen in Rayon: 108f4e8 2024-01-02 Added par_split_ascii_whitespace next to the Unicode version. The 1.9.0 release notes call it faster than including Unicode multi-byte whitespace.

### rayon-030 — Write parallel results straight into disjoint slices of the final buffer
Lens: memory-layout · Source: Rayon
Principle: If the result length is known, reserve the final buffer once and hand each worker the slice that matches its input range. Workers write each result in place, without clearing the memory first. No lock is needed, because no two workers own the same slot.
Why it is faster: Each value is written once, where per-worker lists followed by a join would write it twice and allocate many temporary buffers. Skipping the clear saves another pass over memory. Order is preserved for free, since position in the input decides position in the output.
Applies elsewhere: Web / backend: Parallel transforms over a page of rows into a preallocated result array. • Native / systems: Parallel map, image filters and column decoding. • Audio / DSP / graphics: Workers render tiles or channel ranges directly into the frame or mix buffer. • Embedded: Two cores fill the halves of one DMA buffer.
Watch out: If a worker fails midway, only part of the buffer is valid. Record what was written before exposing or freeing the elements. Slices that meet inside a cache line cause some false sharing.
Seen in Rayon: 28c6cf4 2015-12-13 First collect into a target vector: items are written directly to its raw storage at their final index. • afc70b4 2016-01-26 Rewrote collect as a consumer that is split together with the input. • 35cfbcb 2016-11-28 Used split mutable slices for the target memory, replacing hand-written pointer arithmetic. • cd838ed 2017-04-26 Added unzip_into, which fills two preallocated vectors in one traversal.

### rayon-031 — Iterate over a view of the storage instead of a temporary list of references
Lens: memory-layout · Source: Rayon
Principle: If a container keeps its elements in one contiguous array, expose that array read-only and split it directly. Avoid gathering references to all elements in a temporary list just to make them splittable.
Why it is faster: The temporary list costs an allocation, a serial pass over all elements before any parallel work starts, and one more pointer dereference per item. A view costs nothing to create, and workers read the elements themselves in cache order.
Applies elsewhere: Web / backend: Hand out typed-array views instead of mapping to object lists. • Native / systems: Heaps, ring buffers with their two slices, dense hash tables with an entry array. • Audio / DSP / graphics: Process interleaved buffers through strided views, without de-interleaving first. • Embedded: Pass a pointer and a length into the driver buffer.
Watch out: The view ties the caller to the storage order and lifetime. The container must not be modified while the view is in use.
Seen in Rayon: d914951 2016-09-09 Added parallel iteration for the standard collections by first gathering their items in a vector, with a note that some could be written directly without a temporary. • 383cc42 2024-07-27 Noted that the binary heap could use its underlying slice once the minimum compiler version allowed it. • 720d542 2025-07-23 Did so: iterating a binary heap by reference now splits its slice and needs no vector of references.

### rayon-032 — Swap the roles of source and scratch buffer at each merge level
Lens: memory-layout · Source: Rayon
Principle: Instead of merging into scratch and copying back at each level, let every level merge from one buffer into the other. A flag passed down the recursion says where the result has to end up, and each level asks its children for the opposite buffer.
Why it is faster: It halves the number of element moves and the memory bandwidth of the whole sort, because each level writes each element only once. The scratch buffer is the same size in both versions. Only the leaves have to deal with the destination, by copying when the depth is uneven.
Applies elsewhere: Web / backend: Multi-pass transforms on large typed arrays. • Native / systems: Radix sort passes, iterative stencils and multi-pass filters. • Audio / DSP / graphics: Ping-pong render targets for blur passes, or two buffers for an effect chain. • Embedded: Double buffering of filter stages in tightly coupled memory.
Watch out: If a failure can interrupt the work, elements may be spread over both buffers. Decide which buffer is valid at every step. Measured for this catalogue on a Ryzen 9 7900X: with up to 30,000 8-byte elements it gained only 1.02x to 1.14x, since copying back is a fast block copy; a million 32-byte elements gained 1.1x to 1.5x.
Seen in Rayon: a7c6f49 2017-06-22 Wrote the recursive merge with an into_buf flag that is inverted for the two sub-merges.

### rayon-033 — Shift elements through a hole instead of swapping neighbours
Lens: memory-layout · Source: Rayon
Principle: To insert an element into a sorted run, hold it in a local variable, move larger elements one place along, and write it once at the end. Use this simple loop for short ranges, below about twenty elements.
Why it is faster: A swap costs three moves per position, while a shift costs one. The held element can stay in a register during the comparisons, and no location is read back just after being written. On short ranges this beats recursive algorithms, whose overhead per call exceeds the few comparisons saved.
Applies elsewhere: Web / backend: Keeping a small ranked list sorted while results stream in. • Native / systems: Base case of any sort, and small sorted vectors used as maps. • Audio / DSP / graphics: Median filters over small windows, which keep the window sorted. • Embedded: Sorting a handful of ADC samples.
Watch out: If a comparison can throw, the held element must be written back, or it is lost and a duplicate stays in the array. Measured for this catalogue on a Ryzen 9 7900X: with 8-byte keys in random order it tied with swapping, 0.93x to 1.02x; on already sorted groups of 4 to 20 it ran at 0.29x to 1.03x.
Seen in Rayon: a7c6f49 2017-06-22 Used hole-based insertion in both sorts for ranges of up to 20 elements. A comment lists the three ways to insert and states that this one showed the best results in benchmarks.

### rayon-034 — Merge in place by copying out only the shorter run
Lens: memory-layout · Source: Rayon
Principle: To merge two adjacent sorted runs, move the shorter one to scratch memory and merge into the gap. Go forwards if the left run is shorter and backwards if the right one is. Stop when the copied run is used up, because the rest is already in place.
Why it is faster: The scratch space and the copying shrink from the full length to at most half of it. When a short run meets a long one, almost nothing moves apart from the overlapping part. The untouched end of the long run is never read or written.
Applies elsewhere: Web / backend: Merging a small batch of new entries into a long sorted list. • Native / systems: TimSort-style sorts, and insertion of sorted deltas into sorted arrays. • Audio / DSP / graphics: Merging a few new events into a long timeline. • Embedded: Merging with a scratch buffer of half the size.
Watch out: The direction matters: merging forwards while the right run is the shorter one overwrites unread elements. Test both directions, and equal keys for stability. Measured for this catalogue on a Ryzen 9 7900X: on two equally long random runs of 8-byte keys it gained only 1.01x to 1.08x; most of the gain needs runs of unequal length or little overlap.
Seen in Rayon: a7c6f49 2017-06-22 The sequential merge sort copies the shorter run into the buffer and merges forwards or backwards accordingly. • 59db658 2024-04-04 Kept that structure when the merge loops became branch-free.

### rayon-035 — Divide matrices into quarters until the blocks fit in cache
Lens: memory-layout · Source: Rayon
Principle: Store square matrices in a recursive quadrant order and multiply them by recursing on quadrants, with a plain loop at the bottom. Each level halves the side length, so at some depth the working set fits every cache level. No cache size needs to be known.
Why it is faster: The textbook triple loop walks down a column of the second matrix and touches a new cache line, and often a new page, at each step. In quadrant order a block is contiguous, so all data for one leaf fits in cache. The recursion also yields independent halves for parallel execution. Fixing locality comes first, since more cores only wait for the same memory.
Applies elsewhere: Web / backend: Large typed-array matrix or grid computations in the browser. • Native / systems: Transposition, dynamic-programming tables, stencil codes and dense linear algebra. • Audio / DSP / graphics: Image processing on tiled or Z-ordered textures, and convolution matrices. • Embedded: Blocks sized for tightly coupled memory, moved by DMA.
Watch out: Converting to and from the recursive layout costs a pass over the data. A leaf that is too small lets recursion overhead dominate, so tune it. Measured for this catalogue on a Ryzen 9 7900X: up to 1,024 rows, just reordering the plain loops was 1.0x to 2.5x faster; quadrants won by 1.4x to 1.7x at 2,048 rows.
Seen in Rayon: d3cbe99 2016-11-15 Added a matrix multiplication demo in both row and Z order, whose message says it demonstrates that "cache-obliviousness is more important than parallelism". Its leaves hold 4 x 1024 elements.

### rayon-036 — Keep one resettable blocking primitive per thread
Lens: allocation · Source: Rayon · Also: crossbeam
Principle: A thread can wait on only one thing at a time, so it needs only one mutex and condition variable for all of its blocking calls. Store it in thread-local storage and reset it after each wait.
Why it is faster: On some platforms creating a mutex or a condition variable allocates memory or registers a kernel object, which shows up in every call into the pool from outside. A thread-local instance is created once and is likely still in the cache at the next call. The trade-off is a small amount of memory for each thread that ever calls.
Applies elsewhere: Web / backend: Synchronous wrappers around async calls: one parker per calling thread. • Native / systems: Blocking send and receive in channels, thread-join helpers, futex wrappers. • Audio / DSP / graphics: Offline render calls from a host thread into a worker pool. • Embedded: One binary semaphore per task rather than one per request.
Watch out: Reset only after the signaller has finished touching the latch, for example under its lock. A nested blocking call on the same thread must not reuse a latch that is in use. Take the object out of its thread-local slot while in use, so that a nested wait allocates its own.
Seen in Rayon: bfc072f 2019-07-02 Added a thread-local lock latch with a reset method, used whenever a thread outside the pool submits work and blocks. • 55f235f 2019-07-02 Let a job borrow its latch instead of owning it, so the reusable one can be passed in. • 678ffbb 2019-07-22 Merged both as "Reusing LockLatch to reduce allocation". • Also seen in crossbeam (crossbeam-037): ab1a9938 2017-08-11 "Optimize actors": operations on the current thread's wait object go straight through the thread-local instead of fetching a counted reference each time. • 16e41aec 2018-05-06 Replaced the per-thread handle by a thread-local context that is reset before each wait.

### rayon-038 — Collect unknown-length results as a list of segments, then reserve once
Lens: allocation · Source: Rayon
Principle: When a parallel filter does not know its output size, let each piece fill its own array and join pieces by linking them, not by copying. At the end, add up the lengths, reserve the target once and append the segments in order.
Why it is faster: Concatenating arrays at every join copies each element once per level of the join tree. Linking two lists takes constant time, so every element is copied only once, in the final append. Knowing the total before that append avoids all regrowth, or rehashing if the target is a hash table.
Applies elsewhere: Web / backend: Merging search results from shards, or building one response from many partial buffers. • Native / systems: Parallel filters, log collection and symbol tables built from per-thread lists. • Audio / DSP / graphics: Visible-object lists and draw commands gathered per worker. • Embedded: Chained buffers handed to a scatter-gather DMA instead of being copied together.
Watch out: The final append is serial, so for cheap items it can dominate. Many tiny segments also cost an allocation each, so keep pieces reasonably large. Measured for this catalogue on a Ryzen 9 7900X: for 10,000 cheap items it ran at 0.31x to 0.45x of concatenating at each join; it also lost where a filter kept only 2%.
Seen in Rayon: 4f9c0a2 2016-11-07 Switched general collection to a linked list of vectors and used the summed lengths to create maps with the right capacity. • 8b7c0e7 2017-11-20 Built the segments with a single fold, map and reduce, not a second collection step. • 80817f6 2017-11-21 Reported the effect of that change: collecting integers went from 12,639,762 to 9,805,660 ns/iter and the filtered case from 12,486,357 to 9,794,605. A vector of vectors was about the same at 9,904,740.

### rayon-039 — Fold fixed-size chunks as items arrive instead of buffering each chunk
Lens: allocation · Source: Rayon
Principle: If every chunk of k items is reduced to one value anyway, keep a running accumulator and a counter. Emit the value and start again after k items. The chunk itself never needs to exist in memory.
Why it is faster: Buffering allocates one array per chunk, writes each item to memory and reads it back. The accumulator stays in registers and items are used while they are hot. The result is the same, including a shorter last chunk.
Applies elsewhere: Web / backend: Hashing or summing upload parts while streaming them. • Native / systems: Block checksums, downsampling of time series, run statistics. • Audio / DSP / graphics: RMS or peak per window, and decimation by averaging. • Embedded: Averaging k sensor readings without a sample buffer.
Watch out: It does not fit operations that need the whole chunk at once, such as a median or an FFT. With parallel splits, cut only at multiples of k. Measured for this catalogue on a Ryzen 9 7900X: with chunks of 1,000 items it ran at 0.83x to 1.43x of a new buffer per chunk; the large gains came from chunks of 4.
Seen in Rayon: 9845910 2022-08-19 Added fold_chunks and a variant that starts from a cloned value. • 274499a 2022-11-08 Merged them for working with chunks "without incurring the overhead of allocating" a vector for each chunk. • a119f23 2022-11-15 Unified chunks and both fold variants on one splitting implementation.

### rayon-041 — Move items out of a buffer and keep the buffer
Lens: allocation · Source: Rayon
Principle: When a batch is consumed by value, take its elements out in place and reset the length, rather than giving the whole array away. Set the length to zero before handing out the elements, so that a failure cannot free them twice.
Why it is faster: The next batch reuses the same allocation at its full grown size, which removes one allocation and all regrowth per round. Items move directly from the buffer to their consumer, without an intermediate array. The memory also stays warm in the cache.
Applies elsewhere: Web / backend: Per-tick message batches, log flushers and write coalescers. • Native / systems: Event queues, command buffers and worker inboxes. • Audio / DSP / graphics: Per-frame particle or draw lists. • Embedded: Fixed-capacity queues that are emptied each cycle.
Watch out: Capacity that is never returned can pin the memory of one huge batch, so shrink it occasionally. Nothing may be appended while the elements are being moved out.
Seen in Rayon: a400e30 2016-09-12 Made the by-value vector iterator set the length to zero first and move items out through a raw slice, which removed the need for a drop flag. • 3dcc07e 2020-08-16 Added parallel drains, which move out a range or everything and leave the collection usable.

### rayon-042 — Make n minus one copies and move the original into the last slot
Lens: allocation · Source: Rayon
Principle: To fill n places with the same value, copy it n - 1 times and give the original away for the last one. When repeating work is split, pass the original on with one part and do not copy it for an empty part.
Why it is faster: Copying and then dropping the original wastes one deep copy and one free. That is small for large n, but it is the entire cost for n = 1, a common case. For values that own memory, each avoided copy also avoids an allocation.
Applies elsewhere: Web / backend: Fanning a message out to subscribers: the last one gets the original. • Native / systems: Broadcast channels, vector resize with a fill value, reference counts passed to n tasks. • Audio / DSP / graphics: Sending one buffer to several effect inputs. • Embedded: Zero-copy hand-off to the last consumer of a packet.
Watch out: The original must not be used afterwards. If consumers may modify it, the moved one must be handed over last, after all copies have been made.
Seen in Rayon: 81d38b8 2025-04-10 Reworked repeat_n under the title "Reduce clones in RepeatN", with a separate state for an empty remainder.

### rayon-046 — Look at your own queue before telling everybody you are idle
Lens: concurrency · Source: Rayon
Principle: Going idle usually updates a counter or flag that all threads read. Check private work first and touch the shared state only when there is truly nothing local to do.
Why it is faster: Each update of the shared counter pulls its cache line away from every other core. A worker that waits while its own queue is full would otherwise write it twice per job for nothing. Checking a private queue costs a couple of uncontended loads.
Applies elsewhere: Web / backend: Drain the per-connection or per-worker queue before updating a global "available workers" gauge. • Native / systems: Schedulers, thread caches and per-core run queues with a global idle mask. • Audio / DSP / graphics: A mixer worker finishes its own voices before advertising itself for others. • Embedded: Service local events before setting a shared idle flag or requesting a lower clock.
Watch out: A job run from the own queue may add more local work, so go back to the private check after every job, as in the snippet.
Seen in Rayon: 99e6fc1 2023-06-20 Made the waiting loop take local jobs before entering the idle state, since a worker with jobs in its own queue is not heading for sleep and need not modify the registry-wide state.

### rayon-048 — Bump an event counter only when somebody has looked since the last bump
Lens: concurrency · Source: Rayon
Principle: A counter that says "something was posted" does not need to count every post. Use its lowest bit as a flag: observers make it even when they start watching, and producers make it odd only if it is even. Observers compare the whole value later to see whether anything happened.
Why it is faster: Incrementing a shared counter for every job turns one cache line into a bottleneck for all producers. With the parity rule, a producer normally performs one load, finds the counter already odd, and writes nothing. Writes happen only once per watch period, and the higher bits still tell different periods apart.
Applies elsewhere: Web / backend: Cache-invalidation or config-change signals where writers are frequent and watchers are rare. • Native / systems: Event counts for condition-variable-style waiting in lock-free queues. • Audio / DSP / graphics: Parameter-changed flags: the UI thread writes once per audio block however often a knob moves. • Embedded: Interrupt handlers that note activity without rewriting a shared word every time.
Watch out: The final comparison and the registration as a sleeper must be one atomic step, for example in the same packed word, or a post can slip between them. A narrow counter can also wrap to the old value, so keep a last check for work. Measured for this catalogue on a Ryzen 9 7900X: with one thread doing about 28 ns of own work per post, it tied with a plain increment, at 0.98x to 1.05x.
Seen in Rayon: a0efb4a 2020-05-13 Switched the jobs event counter to the even and odd scheme, avoiding an increment on every new job. The sleep README changed in the same commit says that incrementing per job "turns out to be too expensive".

### rayon-049 — Let the waker, not the woken thread, take the sleeper off the books
Lens: concurrency · Source: Rayon
Principle: If a counter says how many threads sleep, the thread that issues the wake-up should decrement it at the moment it decides to wake. Leaving that to the sleeper keeps the counter wrong for as long as the operating system takes to schedule it.
Why it is faster: A notified thread may need many microseconds before it runs. During that gap other producers read the stale count and make further wake-up calls for a thread that is already on its way. Moving the decrement makes the count correct at once and costs nothing extra, since the waker already holds the sleeper lock.
Applies elsewhere: Web / backend: Pool bookkeeping: mark a parked worker as busy when you assign it, not when it starts. • Native / systems: Semaphores, futex-based queues and idle masks in schedulers. • Audio / DSP / graphics: Voice allocation: reserve the voice in the caller before the render thread reacts. • Embedded: Clear a "core is sleeping" bit before sending the inter-processor interrupt.
Watch out: Exactly one side may decrement. Guard it with the same flag that decides who does the waking, or two wakers will count the same sleeper twice.
Seen in Rayon: 2803c59 2020-01-18 Placed the decrement in the waking thread. A comment in the code explains that the sleeper doing it would leave a delay that could mislead threads with new work into trying to wake sleepers that have nothing left to do.

### rayon-050 — Pay for the full barrier only where a missed wake-up would be fatal
Lens: concurrency · Source: Rayon
Principle: Find out which producers can tolerate a missed notification. A job pushed on the own queue will be run by its owner anyway, so losing a wake-up costs only parallelism. A job from outside has no such owner, so only that path needs the full barrier, matched by a last check on the sleeper side.
Why it is faster: A store followed by a load of another variable can be reordered on every mainstream CPU, and preventing it takes an instruction costing tens of cycles. Internal pushes happen at every fork, external ones rarely. Separating the two removes the barrier from the hottest path while the rare path stays correct.
Applies elsewhere: Web / backend: Handing requests from an I/O thread to a parked worker needs the strict path; a worker queuing for itself does not. • Native / systems: Schedulers, event loops with cross-thread wake-ups, and lock-free queues with parked consumers. • Audio / DSP / graphics: Commands from the UI thread to a sleeping audio worker need the strict path; jobs a worker makes itself do not. • Embedded: Interrupt-to-task hand-off needs barrier and recheck before entering sleep; task-local queues do not.
Watch out: Every new way to inject work must join the final check, which is easy to forget. Such bugs seldom show up on x86 in light tests, so model or stress the protocol.
Seen in Rayon: 1222cbe 2020-04-13 Added one last check for injected jobs just before a thread blocks. • a0efb4a 2020-05-13 Documented the protocol: work posted to the injection queue executes a sequentially consistent fence before the counters are read. • be12615 2022-11-18 Extended the final check to jobs broadcast to one specific thread, after that new injection path turned out to race with sleeping.

### rayon-052 — Broadcast one reference-counted job through per-worker inboxes
Lens: concurrency · Source: Rayon
Principle: To run something exactly once on every worker, allocate the job once and give each worker its own small inbox for it. Workers check the inbox after their own queue and before stealing.
Why it is faster: A shared queue cannot guarantee that each worker gets exactly one copy without extra coordination, and copying the closure for every worker multiplies allocations. With inboxes, delivery is certain, nobody contends, and the only shared write is one reference count per worker. The inbox check is a single load of private memory when it is empty.
Applies elsewhere: Web / backend: Flush or reload per-worker caches after a configuration change. • Native / systems: Per-core initialisation, statistics collection, epoch or cache invalidation. • Audio / DSP / graphics: Set denormal and rounding modes or reload a wavetable on each DSP worker. • Embedded: Run a calibration or cache-maintenance step once on every core.
Watch out: A worker inside a long job delays the broadcast. The inbox must also be part of the last check before sleeping, or a broadcast can be missed.
Seen in Rayon: eb6c6ef 2022-06-10 Added broadcast, which runs a closure on every thread. It acts "somewhat like a very soft interrupt": after local work, before stealing. • 817c4cc 2022-06-10 Added the asynchronous form with a single atomically reference-counted job that is turned into one job reference per thread. • c7a3172 2022-06-10 Reused the shared job for broadcasts inside a scope.

### rayon-056 — Stop all workers through one relaxed flag that is read inside the bulk loop
Lens: concurrency · Source: Rayon
Principle: For "find any", "all" and error abort, share a single flag that says stop. Every worker reads it with relaxed ordering before each item or small block, also in the bulk path. The result itself travels back through the normal join, not through a shared slot.
Why it is faster: The flag is written at most a few times, so its cache line stays shared and each read is an ordinary cached load. Late observation costs only a little wasted work, so no stronger ordering is needed. Without the check, a worker can finish a range of billions of items after the answer is known.
Applies elsewhere: Web / backend: Cancel sibling sub-requests once one replica has answered. • Native / systems: Parallel search, validation and build steps that abort on the first error. • Audio / DSP / graphics: Abort an outdated preview render as soon as a parameter changes. • Embedded: Two cores scanning flash for a marker.
Watch out: For very cheap items the check can block vectorisation, so test once per block. If the flag also publishes data, relaxed ordering is not enough.
Seen in Rayon: f761584 2016-10-28 Added find, any and all with a shared atomic "found" flag. • 6482764 2016-10-31 Tried storing the match in a mutex-protected slot. • 5bb0ef0 2016-11-01 Went back to returning the match through the reduction, with only the flag shared. • a346bf0 2019-02-14 Put the check back into the bulk path of fold and find_any. The example took 562.3 ms with it, 481.5 ms without any check and 627.6 ms with the original item-by-item code. • ed518c7 2019-03-15 Added an adaptor that checks a shared flag before each item and sets it on a panic, so that other threads stop soon.

### rayon-057 — Enforce a global limit with one checked countdown
Lens: concurrency · Source: Rayon
Principle: To let many workers take at most n items together, share a counter that starts at n. Each taker decrements it only if it is above zero. A count of zero also serves as the signal for everyone to stop.
Why it is faster: It replaces a lock around a "taken so far" variable by one atomic operation per accepted item. After the limit is reached, workers only read, so the line stays shared and they exit quickly. Relaxed ordering suffices because the counter protects no other data.
Applies elsewhere: Web / backend: Global result limits across shards, retry budgets and concurrency permits. • Native / systems: Semaphores without waiting, sampling the first n events, bounded logging. • Audio / DSP / graphics: Limits on active voices or particles across worker threads. • Embedded: Credits for a shared bus or buffer pool.
Watch out: A plain fetch-and-subtract would wrap an unsigned counter below zero. Which items are taken depends on timing, so do not use it if the first n in order are required.
Seen in Rayon: 449df3b 2023-02-02 Added take_any, whose workers share an atomic count with a checked decrement and stop once it reads zero.

### rayon-061 — Split work a little at first and split again only when a piece gets stolen
Lens: scheduling · Source: Rayon
Principle: Give a parallel loop a small splitting budget, about one piece per worker, that halves at each split. If a piece finds itself running on a different worker than the one that made it, refill the budget. A steal is direct evidence that somebody is idle.
Why it is faster: A fixed grain size is a guess about item cost and machine load. Too fine wastes time on forks and too coarse leaves cores idle. Here a loop on a busy machine makes only a handful of forks, and uneven work keeps dividing exactly where idle workers are found. The remaining cost is one flag passed to each piece.
Applies elsewhere: Web / backend: Batch jobs over uneven records, for example thumbnailing uploads of very different sizes. • Native / systems: Parallel loops in a library that cannot know the cost of the user callback. • Audio / DSP / graphics: Ray tracing or fractal tiles, where cost varies strongly over the image. • Embedded: Two-core parts: split once, and split again only if the second core really took a piece.
Watch out: The first pieces can still be large, so a thief that arrives late waits for the current piece to finish. For very expensive items, combine it with an upper limit on piece length. Measured for this catalogue on a Ryzen 9 7900X: a loop of 2,000 cheap items ran at 0.23x to 0.79x of serial code; with 100,000 cheap items, a few large fixed pieces were 1.4x to 1.9x faster.
Seen in Rayon: feacfc2 2016-10-14 Added the adaptive "thief splitting" policy as the default, modelled on the Async++ and TBB auto partitioners. • 66f2d8a 2017-03-11 Refined the refill to the larger of the thread count and half the current budget, so repeated steals cannot reset progress. • 7970d16 2017-05-31 Passed a stolen flag straight into each half of a fork, replacing a thread-identity comparison through thread-local storage.

### rayon-062 — Let callers bound the piece length from below and above
Lens: scheduling · Source: Rayon
Principle: Automatic splitting cannot see how much one item costs. Offer two optional limits: a minimum piece length for very cheap items and a maximum for very expensive ones. The minimum stops splitting early and the maximum raises the initial splitting budget.
Why it is faster: A fork has a fixed cost, so with cheap items it must be spread over many of them. With expensive items, a piece of a hundred can run long after every other core has finished. The two limits fix both ends without a cost model, and the defaults leave normal loops unchanged.
Applies elsewhere: Web / backend: Fan-out over rows: large minimum for in-memory maths, small maximum for calls that take seconds. • Native / systems: Expose both limits in a parallel-for API rather than one ambiguous chunk size. • Audio / DSP / graphics: Minimum of a cache line or SIMD width for sample loops, maximum of one for offline renders. • Embedded: A minimum length keeps tiny buffers on one core and avoids waking the other.
Watch out: The maximum is reached through halving, so it is a splitting hint and not an exact bound. A minimum above half the input makes the loop serial. Measured for this catalogue on a Ryzen 9 7900X: a minimum of 512 made a loop of 1,000 very costly items serial, 1.0x instead of 12x, and gained nothing on ten million cheap items.
Seen in Rayon: 66f2d8a 2017-03-11 Introduced the splitter that enforces both limits on top of the adaptive policy. • 3ff5708 2017-03-12 Added a minimum length setting to indexed parallel iterators. • a380fc5 2017-03-12 Added the matching maximum length setting. • 76f45b3 2017-03-14 Added benchmarks at the extremes, fully serial and one item per piece, to keep the overhead of both visible.

### rayon-064 — Wake only as many sleepers as the awake idle threads cannot cover
Lens: scheduling · Source: Rayon
Principle: When new jobs arrive, compare their number with the threads that are awake and already searching. Wake sleepers only for the difference. If the queue already had a backlog, the searchers are evidently not enough, so wake one per new job.
Why it is faster: Waking a thread costs a system call for the producer and a context switch for the sleeper, who may then find nothing. Broadcasting on every post makes an application that is mostly idle burn CPU time on many cores. Counting searchers first makes a post nearly free when someone is already looking.
Applies elsewhere: Web / backend: Accept loops and worker pools: notify one waiter per request, and none if a worker is already polling. • Native / systems: Condition-variable queues: replace notify-all by a counted notify-one. • Audio / DSP / graphics: Games and real-time audio with small bursts per frame, where wake-up storms cost battery and heat. • Embedded: Signal the second core only if the first cannot absorb the queued events.
Watch out: The searching count can be stale: a searcher may be about to give up. This is safe only together with a last check for work before sleeping. Measured for this catalogue on a Ryzen 9 7900X: for bursts of 12 or more jobs it only tied with waking all 12 workers, and posting cost 20 us or more against about 1 us for chained wake-ups.
Seen in Rayon: 067a294 2018-10-11 Added a frame-limited game demo that measures the problem: at about 60 frames per second, serial code used 4.7% CPU, the parallel version 55.3% and par_bridge 1164.1% on 16 logical processors. • 2803c59 2020-01-18 Replaced the wake-everyone "tickle" with counts of idle and sleeping threads and per-thread wake-ups. • 6ec0754 2020-08-24 Released that scheduler with "targeted wakeups for new work and for notifications of completed stolen work, reducing wasteful CPU usage in idle threads".

### rayon-066 — Get first-in-first-out order out of a stack by queuing tokens
Lens: scheduling · Source: Rayon
Principle: If some jobs must run oldest first but the scheduler works newest first, put the real jobs in a side queue and push a token on the normal stack for each of them. Whoever executes a token runs the oldest job of the side queue. Which token is taken no longer matters.
Why it is faster: The scheduler keeps one data structure, one stealing path and one wake-up rule, so ordinary jobs pay nothing for the feature. Ordering is decided at execution time by a single queue pop. The cost is one extra queue operation for each ordered job.
Applies elsewhere: Web / backend: Per-tenant ordering on top of a generic pool: schedule "run next for tenant X" entries. • Native / systems: Serial executors or strands over a work-stealing pool. • Audio / DSP / graphics: Streaming decode jobs that must start in order while other jobs stay unordered. • Embedded: Ordered event queues served by a general task scheduler.
Watch out: Only the start order is fixed. Two tokens can run at the same time on different workers, so this is not mutual exclusion.
Seen in Rayon: af99fb1 2018-12-11 Added first-in-first-out scopes through an indirect job queue: the real job goes into the queue and the deque receives a reference that means "run the first job of this queue". • 8ccc028 2018-12-11 Added spawn_fifo with one such queue per worker.

### rayon-067 — Pop and run until you meet your own job instead of tracking depth
Lens: scheduling · Source: Rayon
Principle: After finishing its first half, a worker needs the second half back, but nested calls may have queued more on top of it. Pop entries and run them until the popped one is the awaited job itself, or the queue is empty because it was stolen. Nothing needs to be counted on push or pop.
Why it is faster: A depth counter must be updated on every push and pop, and it goes wrong as soon as a nested call leaves an unbalanced queue. Comparing two pointers happens only when a job is reclaimed. Running the leftover jobs here also keeps the queue and the stack from growing linearly with the number of spawned jobs.
Applies elsewhere: Web / backend: Structured-concurrency runtimes that reclaim a child task from a local run queue. • Native / systems: Fork-join pools mixed with fire-and-forget spawns. • Audio / DSP / graphics: Nested job graphs on one deque per worker. • Embedded: Cooperative schedulers that unwind to a known marker entry.
Watch out: It relies on last-in-first-out order: once your job is stolen, everything below it is gone as well. In a first-in-first-out queue this loop would run unrelated jobs.
Seen in Rayon: f40fbf0 2016-11-11 Popped and ran jobs spawned by the first half before taking the second half back, so that the stack does not grow linearly. • c69944a 2016-11-29 Removed the simulated stack depth: join now checks whether the popped entry is its right-hand side, which allows jobs with unbalanced pushes and pops.

### rayon-069 — Parallelise the outer loop and keep short inner loops serial
Lens: scheduling · Source: Rayon
Principle: If the outer loop already gives enough independent work, run inner loops as plain loops inside the current task. Nest parallelism only when single inner loops are so large that they unbalance the outer one.
Why it is faster: Each parallel loop has set-up, fork and join costs that a short inner loop cannot earn back. Splitting it also produces far smaller tasks than intended and hides the inner loop from the vectoriser. A serial inner loop keeps its accumulator local and needs no thread-safe iterator.
Applies elsewhere: Web / backend: Parallel over tenants or files, serial over the rows in each. • Native / systems: Matrix and image code: parallel rows, vectorised columns. • Audio / DSP / graphics: Parallel over voices or tiles, never over the samples of one block. • Embedded: Split channels across cores and keep the filter loop on one.
Watch out: A few huge rows among many small ones leave cores idle at the end. Then let only inner loops above a size limit fork.
Seen in Rayon: a731141 2016-01-29 Benchmarked a two-level loop: 7,629,194 ns/iter serial, 6,906,225 with both levels fully parallel and 2,760,326 with only the outer level parallel. • f0c5a47 2020-08-15 Added flat_map_iter and flatten_iter for serial inner iterators, because a new round of splitting per item "often creates smaller task granularity than people intended".

### rayon-072 — Measure CPU use at a fixed frame rate as well as peak speed
Lens: observability · Source: Rayon
Principle: For software that does a small amount of work periodically, run the benchmark at the real rate and record CPU time per wall-clock second. Compare serial and parallel versions on that figure and not only on throughput.
Why it is faster: A throughput test keeps all threads busy, so it cannot show the cost of waking, spinning and going back to sleep between bursts. In a paced program, that overhead may exceed the work itself, which costs battery, heat and time for other processes. All versions reach the same frame rate, so only CPU time tells them apart.
Applies elsewhere: Web / backend: Test services at typical request rates, not only at saturation. • Native / systems: Background daemons, polling loops and thread-pool idle policies. • Audio / DSP / graphics: Game loops and audio callbacks, where the work fills only part of each period. • Embedded: Average current at the real duty cycle, not the time of one iteration.
Watch out: Frequency scaling makes CPU percentages hard to compare between machines. Fix the clock, or compare energy or cycle counts.
Seen in Rayon: 067a294 2018-10-11 Merged a play mode for the Game of Life demo that limits the frame rate and compares CPU time. All versions ran at about 60 fps, but serial used 4.7% CPU, parallel 55.3% and par_bridge 1164.1%, on 16 logical processors.
