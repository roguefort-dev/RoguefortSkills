# Highway — technique cards (89)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### highway-NNN " highway.md

### highway-001 — Sample whole cache lines at random positions instead of single elements
Lens: algorithms · Source: Highway
Principle: When a decision depends on a random sample, draw a few aligned, cache-line-sized chunks and use every element in them. Combine them lane-wise with a median of three and take the middle of the result.
Why it is faster: The cost of a sample is the cache miss, not the arithmetic. One miss brings in 64 bytes, so using all of them gives eight or sixteen samples for the price of one. The lane-wise median is two min and two max operations for a full vector. A better estimate gives more balanced splits and fewer levels of recursion.
Applies elsewhere: Web / backend: Estimating quantiles or selectivity from pages: read all the rows on a sampled page. • Native / systems: Choosing splitters in sample sort, or estimating the cardinality of a column. • Audio / DSP / graphics: Estimating exposure or loudness from a few contiguous tiles. • Embedded: Estimating flash wear or sensor statistics from whole pages instead of single words.
Watch out: Neighbouring elements can be correlated, so chunks hold less information than the same number of independent samples. Use several chunks from different places. The two versions pick different pivots by design.
Seen in Highway: f1391b5747 2022-02-01 Introduces chunked sampling with a vector median of three. • 50331e0523 2023-04-26 The relocated comment in its diff gives the reason: the chunk matches the 64-byte cache line to get maximum benefit per L2 miss, independent of vector size. • 5e9faa3f78 2023-05-11 Reduces the number of chunks used for the pivot to two groups.

### highway-002 — Switch to a cheaper estimator when the subproblem is small
Lens: algorithms · Source: Highway
Principle: In a divide-and-conquer algorithm, the setup for a good split is worth its price only if the subproblem is large. Below a threshold use a fixed-cost estimate, such as the median of three medians of evenly spaced elements. Keep the thorough path for large inputs and for cases the cheap one cannot decide.
Why it is faster: Most calls in a recursion are near the leaves, so per-call overhead there is multiplied by the number of leaves. Nine loads and a few compares replace random-number generation, a sorted-input check and sorting of a sample. A slightly worse split only costs a little because few levels remain.
Applies elsewhere: Web / backend: Query planners: skip histogram lookups for tiny tables. • Native / systems: k-d tree or BVH builders that use a sampled split near the leaves and a full cost search at the top. • Audio / DSP / graphics: Coarse motion search for small blocks, full search for large ones. • Embedded: Low-order filters for short windows where a full design step costs more than it saves.
Watch out: A fixed sampling pattern can be defeated by adversarial input, so keep a randomised or depth-limited fallback. The cheap path must still guarantee progress; here it demands lo < hi.
Seen in Highway: c499cb02d2 2026-12-14 Uses a ninther for subarrays up to eight times the leaf size, falling back to random sampling when all three medians are equal. Measured on Zen 3 in 12 paired rounds: sort 1.031x, argsort 1.055x, cold sort 0.998x.

### highway-003 — Reuse the sample you already drew to detect easy inputs, then verify in one linear pass
Lens: algorithms · Source: Highway
Principle: An algorithm that samples its input can test the sample for structure at almost no extra cost: all equal, two values, or already sorted. Only if the sample suggests the easy case, run a linear check on the full input. If it holds, finish with the cheap special case.
Why it is faster: A sort costs O(n log n); confirming that data is sorted or constant costs one sequential, vectorised pass that prefetches well. Gating it on the sample means random inputs almost never pay for the pass. When the check fails early it exits after a few cache lines.
Applies elsewhere: Web / backend: Skip re-sorting or re-encoding a result set that a sampled check shows to be ordered. • Native / systems: Choose run-length or dictionary encoding from a page sample, then confirm. • Audio / DSP / graphics: Detect silent or constant-colour blocks from a few samples before a transform. • Embedded: Skip a flash rewrite when sampled words match, then verify the full page.
Watch out: The sample alone proves nothing: always confirm on the full input. Guard against inputs that pass the probe but fail the check late in every recursive call.
Seen in Highway: 7e175e89a4 2022-08-19 Avoids repeating the equality scan in recursive calls: 1.3x to 1.5x on low-entropy columns. • 581c55d6bf 2022-09-16 Adds a special case for inputs with only two distinct values. • 7f0cd91616 2022-09-20 Checks whether all samples are equal without sorting them. • 199eaec541 2026-10-06 Adds a sortedness probe based on the drawn samples, followed by a check of the whole array. • 949f3cad8f 2026-10-06 Tolerates one inversion in the samples and counts inversions without branching.

### highway-004 — Partition two-valued data by counting and overwriting, and undo if a third value appears
Lens: algorithms · Source: Highway
Principle: If the data seem to hold only two distinct values, sorting them is just counting. Overwrite the array with the smaller value while scanning and count how many there were; then fill the rest with the larger value. If a third value shows up, restore the prefix from the counts and fall back.
Why it is faster: The pass needs an equality compare and a count per vector, with no shuffles and no recursion. It writes what the final result most likely needs, so there is no second pass over the left part. The undo is cheap because the prefix is known to hold only the two values.
Applies elsewhere: Web / backend: Sorting boolean, flag or status columns. • Native / systems: Garbage collectors and allocators that sweep mark bits and compact. • Audio / DSP / graphics: Binary masks: count and fill instead of a general sort or histogram. • Embedded: Sorting GPIO traces or bitmaps that hold two levels.
Watch out: Overwriting is only allowed if equal keys are fully interchangeable. Key-value pairs with equal keys, +0.0 and -0.0, or case-insensitive strings are not.
Seen in Highway: af2fc1e247 2022-09-28 Introduces the speculative two-value partition; the message gives a geometric mean of 1.02x across the benchmark. • f3f08cff25 2022-10-12 Reduces the amount of scanning before the partition: 1.04x geometric mean, up to 1.2x. • 50c52964bd 2026-11-11 Correction: the overwrite must preserve signed zeros, which compare equal but have different bits.

### highway-006 — Sort indices by packing key and index into one wide integer
Lens: algorithms · Source: Highway
Principle: To obtain the permutation that sorts an array, convert each key to unsigned bits that keep its order, place it in the upper half of a wider integer and put the index in the lower half. Sort these integers with the fastest plain sort, then keep the lower halves.
Why it is faster: Sorting indices with an indirect comparator loads keys from random places, causing cache misses, and calls a comparator that cannot be vectorised. Packed pairs are compared with one integer compare and move together. Because the index is part of the value, ties resolve by position, which makes the result stable for free.
Applies elsewhere: Web / backend: ORDER BY on one 32-bit column with late materialisation of the rest. • Native / systems: Building sorted indexes or suffix orderings by key prefix. • Audio / DSP / graphics: Depth-sorting draw calls or particles by float distance. • Embedded: Ordering events by timestamp with a sequence number as tiebreaker.
Watch out: It needs scratch space of twice the key size, and indices must fit in the lower half. The bit trick sorts -0.0 before +0.0 and NaN to the ends; normalise them first if equality matters. Measured for this catalogue on a Ryzen 9 7900X: from 5000 items, radix sorting the packed pairs by their key digits was 1.6x to 3.4x faster than the comparison sort used here.
Seen in Highway: 193270ed1b 2026-09-28 Adds argsort, partial argsort and select built on the existing 64-bit sort. • ab806c7ab0 2026-10-07 Restructures it to a single dispatch per call and sorts the packed values with the precompiled sort. • d94bbcc59c 2026-10-08 Finishes packing and unpacking with a vector that overlaps the previous one instead of partial loads and stores.

### highway-007 — Give each bucket of keys a one-byte seed so that lookups need a single small table read
Lens: algorithms · Source: Highway
Principle: For a fixed key set, spend effort at build time: divide the keys into small buckets and search, per bucket, for a seed that sends all its keys to free slots. A lookup reads one seed and computes the slot arithmetically, with no probing and no comparison chain.
Why it is faster: The seed array holds about half a byte per key, so it stays in L2 while the main table is touched exactly once per query. There are no branches, so the query vectorises. Placing the fullest buckets first, while there is still room, keeps the search short.
Applies elsewhere: Web / backend: Static dictionaries, routing tables and keyword sets built at deploy time. • Native / systems: Compiler or linker symbol tables that are written once. • Audio / DSP / graphics: Asset ID to index maps baked with a game build. • Embedded: Command or CAN identifier lookup from ROM.
Watch out: The key set must be static. Unknown keys also map to some slot, so keep a verification value. The hash must not give two keys the same value; a bijective hash rules that out.
Seen in Highway: b5a820cc63 2026-06-02 Adds the near-minimal perfect hash for about a million 32-bit keys: query throughput of 9 GB/s on AMD Turin and 5 on Milan. • e3e1b29c66 2026-06-04 On failure, moves earlier buckets as in cuckoo hashing, which cuts the spare slots from 4% to 2%. • 8994a0b42b 2026-06-08 All-core comparison with a widely used flat hash set: 3x on Milan and 2.5x on Turin. • c9e92f9318 2026-06-09 Speeds up the query by 1.7x on Milan and 1.03x on Turin, partly by selecting the seed byte with a shuffle instead of a variable shift. • eb3479ebfc 2026-06-17 Stores 16-bit verification values, for 21 bits per key in total.

### highway-008 — Compute once which pairs could ever conflict, and test only those for each candidate
Lens: algorithms · Source: Highway
Principle: When a search tries many candidates and checks all pairs each time, look for a part of the result that does not depend on the candidate. If it bounds where an item can land, pairs with disjoint bounds can never collide and drop out before the search starts.
Why it is faster: The quadratic pair test moves out of the innermost loop. What remains is proportional to the few pairs that really overlap, which is often none. The rejection is exact, so results do not change.
Applies elsewhere: Web / backend: Scheduling or seat-assignment searches with fixed time windows. • Native / systems: Register allocation and layout search: precompute interference. • Audio / DSP / graphics: Collision detection: a broad phase over swept bounds before the per-step test. • Embedded: Pin or timer assignment with fixed port constraints.
Watch out: It only pays off if the bound is tight compared with the full range. Prove that the bound holds for every candidate, otherwise conflicts are missed silently.
Seen in Highway: a82e3fc4f9 2026-08-02 Collects overlapping pairs once per bucket. For one million keys, pair comparisons fall from 894,081,141 to 13,643,737 with the same result; the build is 1.65x to 1.98x faster. Only 0.57% of pairs overlap.

### highway-009 — Decouple a two-parameter search and stop at the first proof of failure
Lens: algorithms · Source: Highway
Principle: If a solution needs two parameters found by trial, look for the one that governs a cheap global property first. Then fix it, precompute everything that depends only on it, and search for the second parameter independently per group.
Why it is faster: A joint search repeats the expensive shared work for each combination. After splitting, shared terms are computed once, groups can be solved in parallel, and the test for each candidate is a sort plus a duplicate check that exits at the first duplicate.
Applies elsewhere: Web / backend: Tuning cache or index parameters where one setting determines the partitioning. • Native / systems: Hash seed or magic-number searches in code generators. • Audio / DSP / graphics: Codec rate control: choose the global quantiser, then refine per block. • Embedded: Calibration: solve for the shared offset before the per-channel gains.
Watch out: Greedy separation may miss joint optima. If a group fails, there must be a path back to the next seed.
Seen in Highway: 4ecb74a64b 2026-07-02 Adds the sharded multiplier hash and its first builder. • 5ee36f82c1 2026-07-06 Searches the seed first for the best balance, precomputes the seed-dependent halves, then only multiplies, sorts and checks for duplicates: 7x faster builder on AVX2. Several tasks can work on the same bucket, so more than 16 cores are used.

### highway-010 — Offer a reduced finalisation when the caller needs less than the full guarantee
Lens: algorithms · Source: Highway
Principle: Separate the guarantees of a primitive and let the caller name the one they need. Work that only serves a stronger goal, such as hiding a secret key, can be left out for accidental-corruption checks.
Why it is faster: For short inputs the fixed final step dominates. Fewer rounds and a smaller key schedule reduce latency and cache use. The bulk loop stays the same, so long inputs keep their speed.
Applies elsewhere: Web / backend: Use a fast checksum for ETags and a cryptographic hash only for signatures. • Native / systems: Relaxed instead of sequentially consistent atomics for statistics. • Audio / DSP / graphics: Preview-quality filters while scrubbing, full quality on export. • Embedded: A CRC instead of a MAC on a trusted internal bus.
Watch out: Make the weaker choice visible in the type or name, and document when it is unsafe. The outputs of the two variants must never be compared.
Seen in Highway: ed1ea1bdda 2026-10-13 Adds the reduced variant: 4 instead of 10 AES rounds in the final sum, and 752 instead of 1216 bytes of key material for two stripes. The comment warns that anyone who knows the key can construct collisions.

### highway-011 — Split a full node unevenly when inserts arrive in order
Lens: algorithms · Source: Highway · Also: Abseil
Principle: If the node that overflows is the last one and the new key is the largest, leave the old node full and move only the new key to the new node. Do the mirror image for descending inserts. Split in the middle for all other cases.
Why it is faster: With sorted input, a middle split leaves every node half empty forever, because later keys never go back. The biased split gives nearly full nodes, half the memory, fewer splits and a shallower tree.
Applies elsewhere: Web / backend: Auto-increment and time-ordered index keys. • Native / systems: Chunked arrays, ropes, gap buffers. • Audio / DSP / graphics: Time-sorted event or automation lists. • Embedded: Wear-friendly append-only log pages.
Watch out: Interleaved ascending streams do not hit the last node and still split in the middle. A completely full node splits at once if a random insert follows.
Seen in Highway: ef876f4f42 2026-08-25 Adds the position-dependent split point. • 1a2ca8c7e4 2026-10-08 For bulk creation, sorts and removes duplicates first and builds full nodes directly. The author reports up to 30x faster builds than a library tree filled from unsorted input. • a51433fbe8 2026-10-13 Before splitting, shifts keys to a neighbour with free space, which raises the fill factor and saves memory. • Also seen in Abseil (abseil-013): 4ef574064e 2019-08-09 The first released B-tree already biases both splitting and moving elements to siblings by the insert position; the comments give the reasoning. • 00a070f9ef 2026-11-25 Makes the split cheaper as well by transferring the separator key instead of constructing a copy and destroying the original. • 9336be04a2 2021-12-03 On the delete side, removes all matching elements of a leaf at once and rebalances once per leaf rather than after every erase.

### highway-013 — Visit items in a different pseudo-random order per worker with one addition and a modulo
Lens: algorithms · Source: Highway
Principle: If a step size is coprime to n, then repeatedly adding it modulo n visits each index exactly once. Give each worker a different coprime step. This needs no shuffled array.
Why it is faster: If all idle workers scan in the same order, they hit the same victim at the same time. Different strides spread them out. State is one integer per worker, and the modulo can use a precomputed reciprocal.
Applies elsewhere: Web / backend: Randomised load balancing or retry order across replicas. • Native / systems: Sampling rows without replacement. • Audio / DSP / graphics: Dithered update order of tiles or probes. • Embedded: Sweeping flash pages or LEDs in scattered order.
Watch out: It is a permutation but not a random one; do not use it where statistical quality matters. For small n only a few different strides exist.
Seen in Highway: 1f3e0f1bdf 2024-01-22 Adds the generator for the order of victims, including a binary greatest-common-divisor test. • 0a09f85402 2024-01-26 Increases the distance between the steps of neighbouring workers to reduce collisions. • e665691933 2025-02-27 Provides the fast remainder by an invariant divisor used here.

### highway-014 — Leave the unaffected prefix alone and start compacting at the first removal
Lens: laziness · Source: Highway
Principle: An in-place filter does not have to rewrite elements that stay where they are. Scan read-only until the first group that contains an element to remove, then switch to the compacting loop. Reuse the masks already computed for that group.
Why it is faster: A read-only test is cheaper than a left-pack plus store, and it does not dirty cache lines. If nothing is removed, no memory is written at all, which also avoids copy-on-write faults and write-back traffic.
Applies elsewhere: Web / backend: Expiring entries from a list where usually none are due. • Native / systems: Erase-if on vectors, tombstone compaction in log segments. • Audio / DSP / graphics: Dropping dead particles or finished voices from a mostly live pool. • Embedded: Rewriting a flash page only from the first changed word.
Watch out: The final loop start needs care at n: if nothing is removed the function returns n without entering the second loop. Do not evaluate a predicate with side effects twice for the first affected group.
Seen in Highway: ec2deca046 2026-11-24 Adds an in-place conditional removal to the algorithm library. • c36a964587 2026-11-25 Keeps the untouched prefix, compacts the first affected group with the vectors and masks already in registers, and bounds the tail stores.

### highway-015 — Pass on a position you already know instead of searching for it again
Lens: laziness · Source: Highway
Principle: When a caller has just located where an element belongs, hand that index to the functions that need it. Accept a hint from the user as well: check in constant time whether it is right, and do the full search only if it is not.
Why it is faster: A repeated scan inside the helper costs time proportional to the node size on every slow path. For sorted or clustered inserts a valid hint saves the entire tree descent, which is several cache misses.
Applies elsewhere: Web / backend: Upserts: reuse the position from the lookup for the insert. • Native / systems: Hash maps with an entry API: hash and probe once. • Audio / DSP / graphics: Sequencers that insert events near the last edit point. • Embedded: Ordered timer lists that insert near the previous timer.
Watch out: Positions become stale after any split, rehash or rebalance. Recompute or validate them after a structural change.
Seen in Highway: 1b2eb456bc 2026-11-07 Adds hinted inserts to the tree. • b62552a3ba 2026-11-08 Passes the slot index through the insert helpers and removes a redundant scalar scan.

### highway-017 — Seed a random generator from the operating system once per thread, and give small calls a fast exit
Lens: caching · Source: Highway
Principle: A function that needs randomness, scratch memory or other setup should not acquire it anew for each call. Keep the seeded generator in thread-local storage, take scratch space from the stack, and return at once for trivial sizes.
Why it is faster: A request for system entropy or a heap allocation can cost more than sorting a hundred elements. Per-thread state amortises the seed over all calls with no locking. A bounded scratch area on the stack is already in the cache.
Applies elsewhere: Web / backend: Request IDs, jitter and load-balancer choices: use a per-thread generator, not the OS source. • Native / systems: Hash tables that pick a random seed per instance. • Audio / DSP / graphics: Dither and noise generators per audio or render thread. • Embedded: Seed a PRNG once from the hardware RNG, which is often slow.
Watch out: Do not use this shortcut for keys or tokens. Randomness still matters here: a fixed seed would let an attacker construct worst-case inputs. Take care that forked processes do not share the state.
Seen in Highway: 50331e0523 2023-04-26 Early exit for up to one element, stack scratch, a generator cached in thread-local storage and a non-branching log2: 7x faster for 100 elements.

### highway-018 — Store spare hash bits with each candidate and reject mismatches without touching the data
Lens: caching · Source: Highway
Principle: A hash uses only some of its bits for the bucket index. Put further bits as a tag into the unused high bits of the stored position. Compare tags first, and read the candidate data only if they agree.
Why it is faster: Candidates point to random places in a large window, so each comparison risks a cache miss. The tag is in the bucket line, which is loaded anyway. An 8-bit tag filters out all but about one in 256 false candidates.
Applies elsewhere: Web / backend: Hash indexes that point into a heap or log file. • Native / systems: Dedup and rsync-like block matching. • Audio / DSP / graphics: Asset caches with large keys stored elsewhere. • Embedded: Flash-resident key stores with an index in RAM.
Watch out: Bits used in the index are identical for the whole bucket and useless as a tag. The packed position limits the window, here to 16 MiB.
Seen in Highway: 680627387f 2026-09-23 Packs an 8-bit tag and a 24-bit position into each entry of the match finder and compares the tag before reading the window.

### highway-020 — Replace a large precombined table by a compact index table plus arithmetic
Lens: lookup-tables · Source: Highway
Principle: A table with one full record per slot repeats the same symbol data many times. Store only a one-byte symbol per slot, keep the record once per symbol, and derive the slot-dependent part with a subtraction.
Why it is faster: The hot table shrinks to a quarter, so it leaves most of L1 to other data. The per-symbol table is tiny, and for small alphabets fits in registers, where a shuffle replaces memory access. Building it takes one step per symbol run rather than per slot.
Applies elsewhere: Web / backend: Dictionary-encoded columns: codes in the hot path, values once. • Native / systems: Tokeniser and state-machine tables split into class and transition. • Audio / DSP / graphics: Palettised textures; wave tables with a shared envelope. • Embedded: Fitting decode tables in tightly coupled memory.
Watch out: An additional dependent load adds latency. If the large table fits in L1 together with everything else, one lookup may still be faster.
Seen in Highway: 680627387f 2026-09-23 Splits the 16 KiB decode table into a 4 KiB symbol table and a 1 KiB symbol record table, and uses register lookups for small alphabets.

### highway-021 — Compute the interval index with a small polynomial and place the interval borders accordingly
Lens: lookup-tables · Source: Highway
Principle: If you design the intervals yourself, choose borders that a cheap monotonic function can hit. Evaluate the function and truncate to get the index directly, and refit the coefficients for the resulting borders.
Why it is faster: Counting thresholds takes one comparison and one addition per border and occupies a register for each. A cubic takes three multiply-adds and a conversion, regardless of the number of intervals.
Applies elsewhere: Web / backend: Histogram buckets with logarithmic borders. • Native / systems: Level-of-detail selection from distance. • Audio / DSP / graphics: Nonuniform wavetable or gain lookup. • Embedded: Sensor linearisation tables.
Watch out: Check that the polynomial is monotonic over the entire input range and clamp both ends; NaN and huge inputs may convert to arbitrary integers.
Seen in Highway: 015d9bf00a 2026-03-03 Replaces seven comparisons with a cubic for the index. The average error rises only from 0.0007% to 0.0008%. • 6bd7760af3 2026-03-30 Replaces a compare-and-select clamp by a minimum, since the function is monotonic there. • 66ab000eaf 2026-09-18 Later removes the table altogether for this function.

### highway-024 — Replace a 256-entry table by two 16-entry tables if the function splits over nibbles
Lens: lookup-tables · Source: Highway
Principle: If f(x) equals g(low nibble) combined with h(high nibble) by XOR, OR or addition, two 16-entry tables are enough. That holds for every linear bit function, for bit reversal and for bit counting. Harder functions can be composed of several such steps.
Why it is faster: A 16-entry table fits in one register, so a shuffle looks up all bytes at once with no memory access. It causes no cache misses, and since no address depends on the data, there is no timing side channel.
Applies elsewhere: Web / backend: Hex encoding, bit counting, character classification. • Native / systems: Reed-Solomon erasure coding: multiplication by a constant. • Audio / DSP / graphics: Bit-reversal in audio or image format conversion. • Embedded: Saving flash: 32 bytes instead of 256.
Watch out: Check that f really splits: for XOR, f(a xor b) must equal f(a) xor f(b) and f(0) must be 0. A constant offset can be applied afterwards. Measured for this catalogue on a Ryzen 9 7900X: for bit reversal of 4096 bytes in a native build, the compiler's vectorised shift-and-mask loop was 1.4x to 1.6x faster.
Seen in Highway: 7d080f1dcd 2021-07-01 Builds the AES substitution step from in-register lookups: linear basis changes by nibble tables, inversion in a 16-element field. It is constant-time and chosen because it performs well on all targets, including wide vectors.

### highway-025 — Pick a specialised small-size kernel through a table indexed by the rounded-up log2 of the size
Lens: branching-fast-paths · Source: Highway
Principle: When small inputs have several fixed-size kernels, compute the size class as ceil(log2(n)) and call through a table. Each kernel handles its whole size class with overlapping or padded loads, so no further tests on n are needed.
Why it is faster: A chain of size comparisons mispredicts when sizes vary from call to call, and each kernel then needs its own remainder logic. A leading-zero count plus one indirect call makes a single, better predictable transfer. The trade-off is that kernels must tolerate every size in their class.
Applies elsewhere: Web / backend: Dispatch in serializers or hash functions that see many short, variable lengths. • Native / systems: memcpy, memcmp and small-allocation paths. • Audio / DSP / graphics: FFT plans or block kernels chosen by block size. • Embedded: Table-driven command handlers instead of long comparison chains.
Watch out: Kernels read the class maximum, so they need padding or masked loads near the end of a page. If one size dominates, a single well-predicted if beats an indirect call.
Seen in Highway: 99fb01e6d8 2023-05-09 Reorganises sorts of up to 256 elements into power-of-two ranges with masked loads. • e6423abd2f 2023-05-15 Replaces the chain of ifs with a function table indexed by the rounded-up log2: 1 to 10% for small sizes. • 1504bf42d5 2023-05-16 Tried sharing one kernel among several size classes to save code; it cost 5% and 9% at 16 and 8 elements. • ff1ba650cd 2023-05-17 Returned to one kernel per power of two because the sharing was too costly.

### highway-026 — Swap exceptional values for an ordinary sentinel, count them, and restore them at the end
Lens: branching-fast-paths · Source: Highway
Principle: If a few special values, such as NaN, would need extra checks in the hot loop, replace them in a pre-pass with a normal value that ends up in a known place, and remember only how many there were. After the main work, write that many special values back.
Why it is faster: The main algorithm can then use plain comparisons. The pre-pass is a cheap linear compare and blend. For sorting, the sentinel collects at one end, so a count is enough to restore the originals without storing positions.
Applies elsewhere: Web / backend: Sorting columns with NULLs: strip and count them first. • Native / systems: Merging or searching with an infinite sentinel at the end of each run. • Audio / DSP / graphics: Clean NaN and denormals from a buffer before a filter bank, not inside it. • Embedded: Map sensor error codes to a neutral value before averaging and keep an error count.
Watch out: Any real infinities are mixed with the sentinels, which is fine only because they are identical. NaN payload bits are lost. A partial sort or selection must move the special values instead, since the end of the array is not sorted.
Seen in Highway: 44886ad426 2023-06-19 Replaces NaN by infinity of the proper sign, counts them, sorts, and moves NaN to the back of the array. • 50c52964bd 2026-11-11 Related correction: other values that compare equal but are not identical, the signed zeros, also need explicit handling.

### highway-027 — Issue two independent lookups unconditionally when skipping the second would create a dependency
Lens: branching-fast-paths · Source: Highway
Principle: If the second of two lookups can be computed without the result of the first, do both and OR the results. Skip the second only when it costs a real cache miss and is seldom needed.
Why it is faster: An early exit makes the second load wait for the compare of the first and adds a branch that is hard to predict. Independent loads overlap, so two cached lookups take about the time of one. For tables larger than the cache, the additional miss traffic outweighs this.
Applies elsewhere: Web / backend: Two-choice hash tables, Bloom filters with two or three probes. • Native / systems: Checking a small and a large size class or two cache levels at once. • Audio / DSP / graphics: Sampling two mip levels or wavetable entries and selecting later. • Embedded: Dual-issue cores where loads can be paired.
Watch out: Measure at the real table size. Once lookups miss the last-level cache, doubled bandwidth costs more than the branch.
Seen in Highway: a603fa21ae 2026-06-19 The two-bucket set always issues both gathers. The header says this beats the variant with an early exit for up to 16 million keys and has about half its speed above that. • 3e98d6580c 2026-07-09 Notes for the scalar lookup that an early-out does not help latency, and computes the second bucket from the first hash.

### highway-028 — Always perform the read or write and make only the cursor movement conditional
Lens: branching-fast-paths · Source: Highway · Also: libjpeg-turbo, simdutf, yyjson, fmt
Principle: If an optional input or output step depends on data that is hard to predict, do it speculatively every time. Load the next word and select whether to use it, or store the word and let the next store overwrite it. Then advance the cursor by 0 or by the size.
Why it is faster: A coin-flip branch costs about half a misprediction, seven to ten cycles, per element. A spare load or store to an L1 line costs less than one cycle of throughput. The compare result feeds an add and a shift or select instead.
Applies elsewhere: Web / backend: Filters that append matching rows to a selection vector. • Native / systems: Merging sorted runs, run-length and varint encoders. • Audio / DSP / graphics: Stream compaction of visible items on the CPU. • Embedded: Useful on cores with a branch penalty and conditional moves.
Watch out: There must be slack behind both cursors. Check that the compiler really emits a conditional move. If the outcome is predictable, the branch is faster. To drop a leading zero, load the digit pair one byte later and advance by one less.
Seen in Highway: 84eb071647 2026-06-22 Collects hash misses with the same pattern. • 680627387f 2026-09-23 Applies this to encoder and decoder renormalisation and to the choice between a new and a repeated match offset; the comments call the original check one of the worst mispredictors in the decoder. • Also seen in libjpeg-turbo (jpegturbo-024): 087c29e07f 2018-10-22 Removed the branches from the flush code this way. The message is candid: it was not faster than branching in itself, but execution was very sensitive to the alignment of branch targets, and the branchless form needs no padding and is therefore smaller. • Also seen in simdutf (simdutf-029): 8aadb175 2024-12-17 Tail decoding with garbage allowed reads four characters at a time, storing each and advancing by the test result. • Also seen in yyjson (yyjson-026): e6a8caae2b 2020-10-08 The number writer stores '-' and advances by the sign bit. The integer writer computes lz = value < 10, loads from table + value * 2 + lz and subtracts lz from the buffer pointer. • be676e01c7 2020-12-13 The floating-point writer drops its leading zero the same way. • Also seen in fmt (fmt-028): 028a422eef 2026-11-16 Took over zmij, which stores the sign, the leading zeros and the extra digit always and then moves the pointer by a flag. • 98dcc251eb 2020-06-13 Went back to a branch for the sign of plain integers, a day after `23b976a615` had removed it.

### highway-029 — Run an unchecked interior loop while far from every limit, then a fully checked loop
Lens: branching-fast-paths · Source: Highway · Also: zlib-ng, libdeflate
Principle: Collect all bounds checks into one loop condition that guarantees enough slack for the largest possible step. Inside, copy fixed-size blocks and skip per-item checks. When the condition fails for the first time, continue with the simple, checked version, which also handles bad input.
Why it is faster: Fixed-size overshooting copies compile to one load and one store, while exact-length copies need a length dispatch. Cursors only move forward, so once the guard fails it stays false, and one switch between the loops is enough. Safety checks stay complete, just coarser.
Applies elsewhere: Web / backend: Parsers for JSON, varints and protocol frames. • Native / systems: Decompression, UTF-8 transcoding, memcpy variants. • Audio / DSP / graphics: Image and audio kernels: interior without edge clamping, borders separate. • Embedded: DMA descriptors: full bursts in the middle, odd bytes at the end.
Watch out: The slack must cover the worst case of one full iteration, including overshoot. Fuzz the boundary between the loops, since ordinary tests rarely reach it.
Seen in Highway: 680627387f 2026-09-23 Adds interior loops to the match decoder and the scalar entropy decoder. The comments point out that all guard conditions are monotone. • 4ef52f4165 2026-10-09 A related correction in the interleaved range decoder: a truncated or corrupt stream could be read past its end, so symbol decoding is now bounded by the real input end. • Also seen in zlib-ng (zlibng-016): 913afb91 2011-09-09 zlib 0.79 added inflate_fast, called only when at least 258 output bytes and 10 input bytes are available, so it checks nothing inside a length/distance pair. • 67f514ab 2017-03-22 Used the same guarantee to switch to wide unaligned loads and stores. • 874857d6 2026-03-10 Lowered the entry threshold of the fast path from 260 to 3 output bytes with a bounds-checked variant, which removed a performance cliff for callers that decode row by row. • 7e9370b2 2026-07-21 Compiled the checked and unchecked forms from one template, so the unchecked loop carries no trace of the check. • Also seen in libdeflate (libdeflate-027): 4f7d134b39 2016-05-23 Applied the same idea to a cache array in the compressor: overflow is tested once per position, and spare slots absorb the worst case of one position. • 72b2ce0d28 2022-08-21 Added the fast loop, with separate end limits for input and output. The commit reports 924 against 832 MB/s on Zen 1 and 717 against 553 MB/s for 32-bit code on Comet Lake; one in-order 32-bit Arm core went from 160 to 156. • 72fca33230 2022-09-10 Derived the output margin from the longest match plus the largest possible copy overrun, instead of rounding up.

### highway-031 — Let callers declare what they know about the input and drop the special cases
Lens: branching-fast-paths · Source: Highway
Principle: Offer compile-time flags for facts such as "no subnormals", "non-negative", "at least one vector" or "padded to a full vector". Each flag removes the code that handles the excluded case. The default stays safe.
Why it is faster: In vector code special cases cannot be skipped by a branch: every compare, scale and select runs for each element. Callers often know the domain, for example after a clamp or because of how the buffer was allocated.
Applies elsewhere: Web / backend: Parsers with a "validated" or "padded input" mode. • Native / systems: Kernels that know buffers are aligned and a multiple of the block size. • Audio / DSP / graphics: Image loops for opaque images. • Embedded: Driver calls that skip parameter checks after init.
Watch out: A wrong promise gives silently wrong results. Assert the condition in debug builds, and limit the number of flags, since each doubles the variants to test.
Seen in Highway: 2f617f9241 2024-01-16 The dot product takes flags for minimum length, multiple of the vector size, and padding; this version extends them to mixed precision. • 3d04f0f18d 2026-03-13 Adds such a flag to the fast logarithm family for callers whose inputs are strictly positive normal numbers.

### highway-032 — Get an all-ones mask for negative values by an arithmetic shift, without constants
Lens: branching-fast-paths · Source: Highway
Principle: Shifting a signed integer right by its width minus one copies the sign bit into all positions. This gives the mask that a comparison with zero would produce.
Why it is faster: A comparison needs a zero register, and for some widths it does not exist. The shift needs neither. For 64-bit lanes on older sets, shift the 32-bit halves and copy the upper half.
Applies elsewhere: Web / backend: Branchless absolute value and clamping. • Native / systems: Conditional negation: (x xor m) - m. • Audio / DSP / graphics: Sign-dependent rounding in fixed-point DSP. • Embedded: Cores where a compare sets flags and needs a branch.
Watch out: For floats it tests the sign bit, so it is also true for negative zero and negative NaN. In some languages the right shift of negative numbers is not arithmetic. Measured for this catalogue on a Ryzen 9 7900X: tied at 1.00x in arrays, because the compiler already turned the plain comparison into the shift.
Seen in Highway: 0b664374ed 2021-01-25 Avoids the slow 64-bit comparison by a select on the sign bit. • c1b353b961 2021-01-31 Then replaces it by a 32-bit comparison plus shuffle, saving a constant and a domain crossing. • 11c4d363e5 2021-04-26 Finally uses the shift, which also saves the zero.

### highway-034 — Probe a hash table in batches: hash all, prefetch all, then collect misses without branching
Lens: cpu-microopt · Source: Highway
Principle: Process lookups in groups. Compute every bucket address first and prefetch it, then test all first choices. Append the index of each miss to a list by always writing and only advancing on a miss. Visit second choices only for that list.
Why it is faster: The prefetches overlap the cache misses, so a group waits for memory about once rather than once per key. Collecting misses by arithmetic avoids an unpredictable branch per key. Placing most keys in their first bucket at build time makes the second pass short.
Applies elsewhere: Web / backend: Hash joins and semi-joins over column batches. • Native / systems: Packet classification or route lookups in bursts. • Audio / DSP / graphics: Resolving many asset or glyph IDs per frame. • Embedded: Batching lookups in slow external memory behind a small cache.
Watch out: A group must be large enough to cover the memory latency and small enough for the available miss buffers. For tables that fit in L1 or L2 the prefetch is overhead. Measured for this catalogue on a Ryzen 9 7900X: with tables of 8 and 512 KiB, probing both buckets unconditionally was 1.5x to 1.9x faster than batching with a miss list.
Seen in Highway: 84eb071647 2026-06-22 Adds the static cuckoo table with a batch query that prefetches all primary buckets and compacts misses without branches; the builder minimises the number of keys in secondary buckets. • 9c291a8bb4 2026-06-24 Uses the same two-pass query for the 16-bit variant. • 476ef01ba0 2026-07-24 Adds a faster local-search placement for cases where an optimal placement is not needed.

### highway-035 — Run independent streams in separate passes if together they do not fit in the registers
Lens: cpu-microopt · Source: Highway
Principle: If an algorithm keeps several independent states, choose between one pass holding all of them and one pass per state according to the register count. Limit each pass to a chunk that fits in L1, so that later passes find the data there.
Why it is faster: When live values exceed the registers, every loop iteration spills and reloads. Two passes over data in L1 cost only additional loads, which are cheap compared with the main work. With 32 registers a single pass is better, since it exposes more independent work to a pipelined unit.
Applies elsewhere: Web / backend: Multi-lane checksums or hashes over request bodies. • Native / systems: Loop fission for kernels with many accumulators. • Audio / DSP / graphics: Processing stereo or RGB planes separately per block. • Embedded: Cores with 8 or 16 registers: split a wide loop in two.
Watch out: Check the generated code for stack traffic rather than guessing. Inlining several passes into one function can bring the spills back, as one comment in the code warns.
Seen in Highway: 16361f5d36 2026-10-12 Adds the two-stripe AES hash. Its comments say that separate passes of 128-bit vectors, 13 registers each, are twice as fast on Zen 3 as emulated 256-bit rounds. • 76696e4203 2026-12-04 Holds both stripes in one pass on targets with 32 registers and native AES: about 10% faster on Arm.

### highway-036 — Pad unused slots with a sentinel so the hot path never reads the element count
Lens: cpu-microopt · Source: Highway
Principle: If empty slots can never match, the search result needs no clamping to the number of valid entries. Then the count field, which often sits in another cache line, is not needed. Treat the one query value that equals the sentinel as a special case up front.
Why it is faster: A load from a second cache line may miss and stall the final step, even though the key comparison is complete. Removing the dependency lets the next node address be computed as soon as the keys arrive.
Applies elsewhere: Web / backend: Fixed-width posting blocks, index nodes and routing nodes. • Native / systems: Open-addressing groups with an "empty" tag that no hash can have. • Audio / DSP / graphics: Padding light or voice lists to a full vector with neutral entries. • Embedded: Fixed-size tables terminated by an impossible key.
Watch out: Every path that removes or moves elements must restore the padding. A stale value there produces wrong results that only show with certain queries.
Seen in Highway: 1dad49a03a 2026-10-26 Removes the final minimum from the child search because the count is in a different cache line and can stall. • e149908dde 2026-10-26 Turns lower-bound queries into upper-bound ones by decrementing the target, which uses the cheaper comparison: about 1.4x for range queries on Milan.

### highway-039 — Evaluate polynomials as a tree rather than as one chain
Lens: cpu-microopt · Source: Highway
Principle: Horner evaluation makes each multiply-add depend on the previous one. Pair neighbouring coefficients, then combine pairs with x^2, then with x^4. Pick the shape that needs no power of x that is used only once.
Why it is faster: With a latency of four cycles, a degree-7 Horner chain takes 28 cycles even though the core could start two operations per cycle. A tree of depth three takes about 12, plus the squarings, which run in parallel with the first level.
Applies elsewhere: Web / backend: Math kernels in analytics and simulation. • Native / systems: Waveshapers and envelope curves. • Audio / DSP / graphics: Colour transfer functions in shaders and on the CPU. • Embedded: On single-issue cores Horner is better because it has fewer multiplies.
Watch out: In long loops over independent data, out-of-order execution already overlaps iterations, and then the extra multiplies and registers cost throughput. Measure both latency and throughput.
Seen in Highway: 015d9bf00a 2026-03-03 Uses the tree form for the interval-index polynomial. • 314f4b0c52 2026-03-19 Regroups a degree-4 polynomial so that x^4 is no longer needed, which removes one multiply without lengthening the critical path. • 9df94b32db 2026-12-13 Restructures the error function so that two factors no longer depend on each other: 1 - exp(-x^2) * Q(x) in place of 1 - exp(-x^2 + P(x)).

### highway-041 — Zero the destination of instructions that merge into their old output
Lens: cpu-microopt · Source: Highway · Also: LuaJIT
Principle: Some instructions write only part of their destination or merge under a mask. The CPU then waits for the previous value even if it is never used. Clear the register first, and check that the compiler does not remove the clearing.
Why it is faster: Without it, loop iterations that are logically independent form a chain, so long-latency operations such as gathers execute one after another. A zeroing idiom costs no execution unit.
Applies elsewhere: Web / backend: Hot loops with gather, population count or int-to-float conversion on older x86. • Native / systems: Partial-register updates in hand-written code. • Audio / DSP / graphics: Interpolated table lookups with gathers. • Embedded: Rarely an issue for in-order cores.
Watch out: Depends on compiler and CPU generation. Look at the machine code or a pipeline simulator. An opaque barrier can also block useful optimisation.
Seen in Highway: a4628e51f5 2021-07-16 For predicated vector code, chooses the "inactive lanes do not matter" form, which avoids an additional move that preserves the old value. • 278be1b674 2026-10-27 GCC recognised the all-ones mask and dropped the zeroed source, which brought back the dependency on the previous result. Hiding the mask from the optimiser keeps the zeroing. • Also seen in LuaJIT (luajit-057): 55b1695971 2009-12-08 The x86 code generator emits an exclusive-or of the register with itself before partial writes, with the comment "Avoid partial register stall."

### highway-042 — Move a value between register files directly instead of through a store and reload
Lens: cpu-microopt · Source: Highway
Principle: To read one element of a vector, shift it to the lowest position and use a register move. Go through memory only if you need several elements or the index is not known and no variable shift exists.
Why it is faster: A reload that is narrower than the preceding store has to wait for store forwarding, about five cycles or more, and uses stack space and store-buffer entries. A shuffle plus move takes two to four.
Applies elsewhere: Web / backend: Finishing reductions, extracting a match position. • Native / systems: Returning a few values from a vector kernel. • Audio / DSP / graphics: Passing single samples from a vector filter to scalar code. • Embedded: VMOV rather than stack transfers on Cortex-M FPUs.
Watch out: Reading all elements this way is slower than one store. If a loop needs lanes individually, reconsider the data flow.
Seen in Highway: ff3070cdf3 2023-07-19 Uses shuffles for constant indices and reduces wide vectors to their lowest block where possible. • 7efc47ea9f 2026-07-27 Extends this to variable indices.

### highway-044 — Get the middle of three values by XORing them all with the minimum and maximum
Lens: cpu-microopt · Source: Highway
Principle: If the smallest and largest of three values are known, the middle one is whatever is left: x XOR y XOR z XOR min XOR max. It works for any bit pattern, because XOR cancels equal terms.
Why it is faster: With wide keys, each compare-and-select is several instructions. Two selections give the minimum and two the maximum; three-input logic instructions can then do the four XORs in two operations, with no further compare.
Applies elsewhere: Web / backend: Median-of-three voting on replicated 128-bit identifiers. • Native / systems: Pivot choice for composite keys. • Audio / DSP / graphics: 3-tap median filters on packed integer pixels. • Embedded: Voting among three redundant sensor words.
Watch out: For small native types, a direct min/max formula (max(min(x,y), min(max(x,y), z))) is just as short. For floats, min and max must return one of the operands bit for bit, so NaN and signed zeros need care. Measured for this catalogue on a Ryzen 9 7900X: on 128-bit scalar integers, max(min(x,y), min(max(x,y), z)) was 1.1x to 1.7x faster when only the middle value was needed.
Seen in Highway: f1391b5747 2022-02-01 The 128-bit key traits in traits128-inl.h of this import derive the median of three this way.

### highway-046 — Choose hash steps by what the vector unit does cheaply: xor-shift and one-width multiplies
Lens: cpu-microopt · Source: Highway
Principle: Build a hash from reversible steps: xor with a shifted copy, and multiply by an odd constant. Use only multiplies of the native lane width. Take as few rounds as the use needs, because placing keys in buckets demands less than passing a statistical test suite.
Why it is faster: Hashes built on 64x64 to 128-bit products or CRC instructions have no vector equivalent and must be emulated. Same-width multiplies run in every lane, and interleaving two vectors hides their latency. Reversible steps cannot introduce collisions for keys of the same width.
Applies elsewhere: Web / backend: Partitioning column batches for a hash join. • Native / systems: Hash tables with integer keys. • Audio / DSP / graphics: Procedural noise and per-pixel random numbers. • Embedded: Hashing on cores that have only a 32-bit multiplier.
Watch out: Weak mixers fail strict avalanche tests, so use a stronger one for untrusted keys or when all output bits matter. A seed XORed in at the start does not stop deliberate flooding.
Seen in Highway: 492a339a10 2026-05-26 Adds vectorised 32-bit hashes together with an evaluation tool. • 9bf828a471 2026-06-03 Adds a vectorised, parallel search for good 16-bit mixers. • 3e98d6580c 2026-07-09 Moves cuckoo hashing to the weaker two-multiply mixer. • 451144ba64 2026-07-17 Adds 64-bit and masked versions and deprecates the earlier Feistel designs; the header reports that multiplications win in mixing per throughput, even on Intel. • 2bdc35997d 2026-07-28 Adds a 64-bit mixer with a single multiply for cuckoo tables.

### highway-048 — Use a float division for integer quotients that fit in the mantissa
Lens: cpu-microopt · Source: Highway
Principle: If numerator and denominator are exactly representable as floats and the range is small enough, the truncated float quotient equals the integer quotient. For 24-bit numerators, single precision is sufficient.
Why it is faster: Vector units have float division but no integer division. One vector divide produces four to sixteen quotients at the latency of one. The conversions are cheap, single instructions.
Applies elsewhere: Web / backend: Bucket or page computations on small counters in columnar code. • Native / systems: 16-bit integer division in vector code. • Audio / DSP / graphics: Fixed-point normalisation of audio or colour values. • Embedded: Cores with an FPU but a slow integer divider.
Watch out: It relies on correctly rounded division: estimates and fast-math flags break it. For numerators above 24 bits use double precision or correct the result by one.
Seen in Highway: 9e43d97e42 2026-09-01 Uses this in the interleaved range decoder, where the value has at most 24 bits and the range at most 12. The scalar version is kept for 32-bit Arm, where vector float division is an approximation.

### highway-049 — Round floats and build powers of two by adding a magic constant
Lens: cpu-microopt · Source: Highway
Principle: Adding 1.5 * 2^23 to a small float pushes all fraction bits out of the mantissa, so the sum is rounded to an integer. Subtracting the constant gives the rounded float. If the constant also includes the exponent bias, the low bits of the sum are the exponent field, and one shift creates 2^q.
Why it is faster: This replaces a sign test, a select, and two conversions between integer and float with one or two additions. The addition fuses with the preceding scaling into one multiply-add. Conversions have several cycles of latency and may use a limited port.
Applies elsewhere: Web / backend: Exponentials and softmax in numeric services. • Native / systems: Phase wrapping in oscillators, decibel-to-gain conversion. • Audio / DSP / graphics: Range reduction for sin, cos and tan. • Embedded: FPUs without a rounding instruction, such as Cortex-M4F.
Watch out: Options that allow reassociation cancel the add and subtract; the project switches to a real rounding instruction there. The input must be small relative to 2^22, and the current rounding mode applies. Measured for this catalogue on a Ryzen 9 7900X: in a native build it tied with the compiler's vectorised rounding loop, 1.01x to 1.06x; the baseline build gained 1.4x.
Seen in Highway: 67e106d6ce 2026-09-08 Uses this in the exponential. Reported on x86-64: 16-lane single precision from 27 to 41 ticks down to about 20, and the scalar version from about 30 to 16 to 19. • 7c50eb3671 2026-10-28 Where a native scale-by-power-of-two instruction exists, uses it and drops the split into two factors. • 10a118afd5 2026-10-29 Correction: the macro that announced this instruction was really an include guard that flipped on every target pass, so it selected the wrong path on every second target.

### highway-050 — Replace a piecewise coefficient table with one global rational fit after removing the pole
Lens: cpu-microopt · Source: Highway
Principle: Use symmetry to express the function in x^2, multiply out its known singularities, and fit a small rational function to the smooth remainder over the entire range. Reinsert the pole at the end.
Why it is faster: Piecewise fits need an interval index and one table lookup per coefficient, which are the slow parts in vector code. A slightly higher global degree costs a few multiply-adds and one division. The code gets shorter and needs no fallback for targets without fast lookups.
Applies elsewhere: Web / backend: Activation functions, logistic curves in scoring services. • Native / systems: Prewarping filters with tan, soft clipping with tanh. • Audio / DSP / graphics: Tone-mapping curves. • Embedded: Functions on FPUs where table access costs flash wait states.
Watch out: The distance to the pole must be computed with extended precision, or the result loses accuracy near it. Clamp large inputs, or numerator and denominator overflow to infinity divided by infinity.
Seen in Highway: 4d7aa670d2 2026-09-18 Tangent: replaces an eight-interval table by one fit with the pole at pi/2 factored out. The result is about 4x faster than the accurate version for 16 lanes on Turin. • 66ab000eaf 2026-09-18 Hyperbolic tangent: one global fit raises the gain over the accurate version from 1.6x to about 3x on Turin. The message lists the alternatives tried, among them equal intervals at 2.24x.

### highway-051 — Order the operands first so that one division covers all cases
Lens: cpu-microopt · Source: Highway
Principle: If a reduction would invert a quotient that is above one, divide the smaller by the larger from the start. Remember which was larger and correct the result by an identity at the end.
Why it is faster: Division is the slowest arithmetic operation and often not fully pipelined. Min and max cost one cycle each. The quotient is always in [0, 1], which also rules out most special cases such as division by zero or overflow.
Applies elsewhere: Web / backend: Vector length without overflow: scale by the larger component. • Native / systems: Phase from I/Q samples, angle of gradients. • Audio / DSP / graphics: Aspect-ratio and slope computations. • Embedded: Software-division targets.
Watch out: Two infinite inputs give NaN and need a separate rule. Take the sign bit rather than comparing with zero, so negative zero falls in the correct quadrant.
Seen in Highway: 944138bea2 2026-03-18 Applies this to the two-argument arctangent; the message notes that most selects disappear as well. • fc8ee4462a 2026-12-11 Goes further for the error function: refits in terms of x - 2 rather than 1 / x^2 and needs no division at all, with an error of at most 1 ULP.

### highway-053 — Shift the range-reduction boundaries so that the critical point lies inside an interval
Lens: cpu-microopt · Source: Highway
Principle: For a logarithm, reduce the mantissa to [0.75, 1.5) instead of [1, 2), and expand around z = y - 1. Adding half a mantissa step to the bit pattern before extracting the exponent does this in one integer addition.
Why it is faster: With the natural boundary, inputs just below 1 get exponent -1 and a mantissa near 2; two large terms cancel and the relative error explodes. With 1 inside the interval, a low-degree polynomial is accurate, so fewer terms are necessary. No comparison or select is needed.
Applies elsewhere: Web / backend: Log-scale histograms and entropy estimates. • Native / systems: Decibel meters: many values are near full scale, that is, near 1. • Audio / DSP / graphics: Log-luminance for exposure. • Embedded: Fixed-point logarithms using count-leading-zeros.
Watch out: Subnormal, zero and negative inputs need separate handling. The snippet assumes positive normal single-precision values. Measured for this catalogue on a Ryzen 9 7900X: in a native build it gained little over the vectorised compare and select, 0.98x to 1.11x; the baseline build gained 1.8x.
Seen in Highway: c971dbe61b 2026-03-02 Better coefficients alone reduce the maximum relative error from 0.063% to 0.008% at the same cost. • 153284824f 2026-09-21 Uses hardware mantissa and exponent extraction with these bounds; the fast logarithm improves from 1.4x to 1.7x the speed of the accurate one on Turin. The comments derive the interval choice.

### highway-054 — Evaluate narrow-format functions in the next wider format and round once
Lens: cpu-microopt · Source: Highway
Principle: For half-precision inputs, convert to single precision, call the existing single-precision function, and convert back. A fast low-accuracy version is sufficient, since the narrow result has only 11 significant bits.
Why it is faster: Native narrow arithmetic needs its own coefficients and correction steps for rounding. The wider format makes range reduction trivial and its error disappears in the final rounding. One tested kernel serves both formats, and it works on targets without narrow arithmetic.
Applies elsewhere: Web / backend: bfloat16 or half data in inference services. • Native / systems: 8-bit and 16-bit pixel functions computed in float. • Audio / DSP / graphics: 16-bit audio samples processed in 32 bits. • Embedded: Q15 functions evaluated in Q31.
Watch out: Half as many lanes per vector: for simple operations native narrow arithmetic is twice as fast. Small formats permit exhaustive tests, so run them.
Seen in Highway: a3f22f9494 2026-07-22 Adds exponentials and logarithms for half precision this way. An exhaustive test over all bit patterns shows results within 1 ULP.

### highway-056 — Convert integers to floating point by inserting them into the mantissa of a large constant
Lens: cpu-microopt · Source: Highway
Principle: If you put a 32-bit integer into the low mantissa bits of 2^52, the resulting double has the value 2^52 plus the integer. Do the same for the upper half with exponent 2^84, include the sign offset in the constant, and subtract the combined constant.
Why it is faster: Uses only logic operations and two additions, so it vectorises where there is no 64-bit conversion. There is one rounding, in the last addition, so the result is correctly rounded.
Applies elsewhere: Web / backend: Column casts from integer to double. • Native / systems: Prefix sums of sample counts converted to time. • Audio / DSP / graphics: Random bits to uniform floats. • Embedded: Soft-float targets: build the value by shifting into the mantissa.
Watch out: Reassociating compilers may destroy the result. Round-to-nearest mode is assumed. Measured for this catalogue on a Ryzen 9 7900X: tied in a native build, 0.95x to 1.02x, where the CPU has a direct 64-bit integer conversion instruction.
Seen in Highway: a5e38d7765 2021-04-27 First vector version, using absolute value and sign copy. • c1f7765c2a 2021-04-28 Reduces it to five operations by building the sign offset into the constant. • 774696b4e1 2023-04-08 Applies related bit tricks to the opposite direction, from double to 64-bit integer.

### highway-057 — Split off the sign bit to use an unsigned-by-signed multiply without overflow
Lens: cpu-microopt · Source: Highway
Principle: If only an unsigned-times-signed byte multiply with pairwise add is available, write a signed byte as a = low7 - high, where both parts are valid unsigned bytes. Multiply both and combine. Compute the negated sum, because its range fits into 16 bits while the positive one can exceed it by one.
Why it is faster: Keeps full byte density: twice as many products per instruction as widening to 16 bits first. The negation is free, since it can be included in the constant of the next widening step.
Applies elsewhere: Web / backend: Quantised embedding similarity on older servers. • Native / systems: 8-bit image convolution with signed kernels. • Audio / DSP / graphics: Fixed-point filters: compute the negated accumulator to avoid the -1 * -1 corner case. • Embedded: Q7 kernels on Cortex-M with dual multiply-accumulate.
Watch out: The instruction saturates, so prove the range for every part, including -128 times -128. Test exactly these corners.
Seen in Highway: 0baf53c7b7 2026-11-19 Uses this for signed 8-bit dot products on x86 without dedicated instructions. The comment works out that the pair sum can reach 32768, which overflows, while its negative cannot.

### highway-058 — Emulate a carry-less multiply by spreading bits so that carries fall into gaps
Lens: cpu-microopt · Source: Highway
Principle: Divide each operand into four parts that contain every fourth bit. In the integer product of two parts, up to 15 terms can add up within a 4-bit field without disturbing the next one. Only the lowest bit of each field, the parity, is kept.
Why it is faster: A bit-by-bit loop needs 32 or 64 shift-and-XOR steps. This takes 16 multiplications, 12 XORs and some masks, has no table and runs in constant time.
Applies elsewhere: Web / backend: CRC folding and GHASH on machines without the instruction. • Native / systems: Prefix XOR for quote detection in parsers. • Audio / DSP / graphics: Portable shaders or Wasm with 32-bit multiplies. • Embedded: Small microcontrollers with a single-cycle multiplier.
Watch out: On cores with slow or variable-time multiplication this is neither fast nor constant-time. With more than 15 overlapping terms fields overflow, so split longer operands.
Seen in Highway: da7f7c9036 2021-06-14 Adds the software fallback for the carry-less multiply. • 3b7fca8686 2021-07-02 Builds the fallback on widening 64-bit multiplies, so that it works on all vector targets.

### highway-060 — Share one compiled implementation among key types by mapping them to one unsigned form
Lens: compiler-build · Source: Highway
Principle: Signed integers, enums and pointers can be mapped to unsigned integers in an order-preserving way: flip the sign bit, or do nothing. Implement the container only for unsigned 32 and 64 bits and convert at the interface.
Why it is faster: Fewer template instantiations mean a smaller binary and less pressure on the instruction cache and instruction TLB when a program uses several key types. The conversion is a single XOR with a constant.
Applies elsewhere: Web / backend: Generic containers and comparators in services with many value types. • Native / systems: Sort libraries: one kernel per width rather than per type. • Audio / DSP / graphics: Shader permutations: normalise input formats before the main pass. • Embedded: Flash-limited firmware with several integer types.
Watch out: Iterators must decode on access, so they cannot hand out references to the stored key. Floats need a mapping that also flips negative values.
Seen in Highway: 62868412cf 2026-10-29 Reduces the key types from four to two; the message says this halves the binary size and lowers instruction-cache and iTLB pressure.

### highway-061 — Choose between a tree and a chain according to the number of registers
Lens: compiler-build · Source: Highway
Principle: Tree-shaped reductions have low latency but keep many intermediate values alive. Chains are slow but frugal. Select the shape at compile time from the register count of the target; two parallel chains are a good middle way.
Why it is faster: If the live values exceed the register file, the compiler spills to the stack. The extra stores and loads cost more than the shorter dependency path saves. With 32 registers the tree fits, with 16 it often does not.
Applies elsewhere: Web / backend: Unrolled kernels shipped for several CPU generations. • Native / systems: Matrix micro-kernels: tile size follows the register file. • Audio / DSP / graphics: Filter banks with many coefficients. • Embedded: Cores with 16 or fewer registers.
Watch out: Look at the generated code: compilers may reorder the operations again. The threshold also depends on how many constants the surrounding loop keeps in registers.
Seen in Highway: 94abf1cba4 2026-03-18 Selects tree or two chains for the interval index by register count. • 8a552f9cd7 2026-03-18 Does the same for the chain of selects that picks coefficients. • 2eb9814c50 2026-12-17 Moves calls and copies so that values are not spilled in a hot loop.

### highway-063 — Compile an additional version in which a run-time size is a constant
Lens: compiler-build · Source: Highway
Principle: If hardware or data has a size that varies in theory but takes one or two values in practice, build a separate version for them with the size as a compile-time constant. Select it once at start or per call. Keep the general version as fallback.
Why it is faster: Constants remove instructions that query sizes and build masks, allow immediate forms, and let short loops unroll. Algorithms that work only at that size become possible.
Applies elsewhere: Web / backend: Page or record sizes in storage engines: 4 KiB and 16 KiB versions. • Native / systems: memcpy for constant small sizes. • Audio / DSP / graphics: Filters specialised for mono and stereo, or for block size 64. • Embedded: Fixed matrix sizes in control loops.
Watch out: Every version adds code and tests. The selection must match the hardware exactly, or the program computes nonsense.
Seen in Highway: 6b53317445 2022-06-09 Hardcodes the lane count for 256-bit SVE. • f4aaeae1f9 2022-06-15 Uses fixed-size mask patterns and block instructions there: sort is 1.04x faster. • 929bfb7fe5 2022-06-22 Adds a target for 128-bit SVE2 and selects a different partition method for it. • f5889927db 2023-03-15 Lets shifts by a variable amount turn into the immediate form if the compiler can prove the amount constant.

### highway-064 — Phrase the cold path differently so that the compiler does not move its work into the hot loop
Lens: compiler-build · Source: Highway · Also: yyjson
Principle: If the rare branch recomputes an expression that the loop condition also uses, the compiler may compute it once, up front, and block a better combined instruction. Write an equivalent but different expression for the cold path, or hide a value behind an empty barrier.
Why it is faster: The merged form costs one instruction per iteration to save one in a branch that is taken at most once. Common-subexpression elimination does not weigh how often a path runs.
Applies elsewhere: Web / backend: Early-exit scans, validation loops. • Native / systems: Hot loops that log details in a rare error branch. • Audio / DSP / graphics: Interpreter loops and mixers with rare special cases. • Embedded: Checking the generated assembly after compiler upgrades.
Watch out: This is fragile. Add a comment with the reason and recheck with new compilers. First try marking the branch unlikely or moving the cold path to a separate function. This also applies to a loaded byte that the compiler carries through every exit of an unrolled loop.
Seen in Highway: bbbbe1fbe1 2022-10-13 Applies this in the scan for equal keys of the sort; the comment explains that the compiler would otherwise hoist the operation into the loop. • 02c7e3d0e0 2026-09-03 Avoids taking the address of vector variables, which forced them to memory. • fca7c5ec36 2026-10-14 Uses an empty barrier to stop the compiler from turning a cheap horizontal sum into a different, vectorised bit count across unrolled calls. • Also seen in yyjson (yyjson-043): e08c141f05 2020-10-25 "optimize string reading speed for gcc": an empty asm statement that names the byte as output tells GCC not to preload it into a register. • d3ed8e7c1b 2020-12-08 Adds such barriers to the digit chain of the number reader as an optimisation for GCC. • c03f2dfbb0 2025-08-04 Names the variants for load, store and both, and defines them as empty for other compilers.

### highway-065 — Let rarely called slow paths save registers themselves so that the fast path does not have to
Lens: compiler-build · Source: Highway · Also: Abseil
Principle: Mark cold functions with a calling convention in which the callee saves nearly all registers. The hot function that contains the call can then keep its values in registers and may need no stack frame.
Why it is faster: With the usual convention each potential call forces the hot function to spill or use callee-saved registers, which it must push and pop even if the call never takes place. The new convention moves this cost to the rare case.
Applies elsewhere: Web / backend: Allocator fast paths, reference counting, logging checks. • Native / systems: Buffer refill in parsers and bit readers. • Audio / DSP / graphics: Voice allocation in an otherwise lean audio loop. • Embedded: Assertions and error handlers in firmware.
Watch out: Declaration and definition must agree, otherwise registers are silently corrupted. Vector registers may not be preserved. Support depends on compiler and architecture. Declaring that the helper writes no memory also lets callers keep loaded fields in registers.
Seen in Highway: 6f925d36ec 2026-10-12 Adds a portable attribute for this. • 8b5b922328 2026-12-21 Adds guidance: use it only for internal functions. Lazy symbol binding on Linux saves only the ordinary registers and destroys others on the first call, and the attribute therefore also hides the symbol. • Also seen in Abseil (abseil-074): 2bed512b5a 2026-10-27 Marks the large-input hash functions as free of side effects, so a table's fields stay in registers across the call. • 7006fdf850 2026-11-23 Applies a calling convention that preserves most registers and disables extra unrolling in the helper so that it needs few itself. • 8253001941 2026-11-20 Forbids inlining of that helper into profile-guided callers and links its internal steps by tail calls.

### highway-067 — State known ranges so that the compiler can drop code for impossible cases
Lens: compiler-build · Source: Highway · Also: Abseil, fmt
Principle: If the caller guarantees something the compiler cannot see, such as "n is between 9 and 16" or "the pointer is aligned", express it as an assumption. Verify the same condition by an assertion in debug builds. Put each condition in a statement of its own.
Why it is faster: Loop pre- and postambles, overflow checks and unreachable switch cases disappear. That makes small fixed-range kernels shorter and avoids calls to general memory functions.
Applies elsewhere: Web / backend: Kernels called from a size-class dispatcher. • Native / systems: Decoder loops after validating a header. • Audio / DSP / graphics: Block sizes in audio callbacks. • Embedded: Register values limited by hardware.
Watch out: A false assumption silently produces wrong code, as shown above. Check boundary values, and use it only where the generated code improves.
Seen in Highway: 7b7dd5c0f4 2022-12-30 Adds the portable macro and recommends separate statements, since older compilers fail to use combined conditions. • 80ef9836c5 2026-12-17 Correction: an assumption in the small sorting code excluded a length of 16, which did occur. That is undefined behaviour, and the fix adds tests for the boundary sizes. • Also seen in Abseil (abseil-076): b140c95eef 2026-09-25 States the invariant in duration addition so that unreachable carry logic is not generated. • 957149a29f 2026-11-16 States that a slot pointer is not null after an insert. • 884282e28f 2026-04-07 Lets error factories promise that their result is an error, so later conversion does not test it again. • Also seen in fmt (fmt-063): a7fb321ac6 2020-05-22 Stated that the buffer size is below the maximum string length before constructing the result string, removing a redundant branch.

### highway-068 — Partition in place with vectors by parking the ends in registers and always reading the fuller side
Lens: simd · Source: Highway
Principle: To partition an array in place with whole-vector stores, first hold a few blocks from both ends in registers. That opens a gap on each side; each step reads from the side whose gap is smaller, so an overrunning store can never land on unread data. No second array is needed.
Why it is faster: A scalar partition takes one unpredictable branch per element. The vector version replaces it with a compare plus a left-pack per vector. The remaining branch (which side to read) is evaluated once per block of vectors. Total gap size is constant, so one comparison decides, and the right write position can be derived from the left one plus the remaining count, which removes a data dependency.
Applies elsewhere: Web / backend: Splitting columnar batches by a filter threshold without a second buffer. • Native / systems: Quicksort, quickselect, and radix or bucket passes over large arrays. • Audio / DSP / graphics: Separating visible from culled items, or active from silent voices, in place. • Embedded: Reordering sample buffers when RAM cannot hold a copy.
Watch out: The two stores write full blocks, so their ends hold garbage until later writes cover them. The invariant that the gaps can absorb one block must hold at every step, including the last blocks. Test sizes around every multiple of the block size. Measured for this catalogue on a Ryzen 9 7900X: on a million items split in half, packing with a side buffer of equal size was 1.3x to 1.5x faster.
Seen in Highway: f1391b5747 2022-02-01 Introduced the vectorised quicksort whose in-place partition keeps vectors from both ends in registers and reads from the side with less free space. • 5be2a40ca2 2022-07-08 Tracks the left write position and the remaining count instead of two write positions; the remaining count falls by a fixed amount per step. • 01361d52cd 2023-12-13 Partitions the rightmost remainder into a buffer first, which doubles as padding for overrunning stores, and removes a possible pointer underflow in the earlier version.

### highway-069 — Split a vector into both output sides with one permute and two overlapping full-width stores
Lens: simd · Source: Highway
Principle: A partition usually packs the accepted lanes for one output and the rejected lanes for the other. If the shuffle puts accepted lanes first and rejected lanes last, one shuffled vector serves both outputs. Store it whole at the left cursor and whole so that it ends at the right cursor.
Why it is faster: Two pack operations and two masked or blended stores become one table lookup, one shuffle and two plain stores. The unwanted lanes fall into space that a later store overwrites. The cost is a guarantee that both cursors stay far enough apart.
Applies elsewhere: Web / backend: Routing rows to a match and a non-match batch in one pass. • Native / systems: Any two-way stream split: radix sort by one bit, hash join partitioning. • Audio / DSP / graphics: Splitting particles or triangles into front and back lists. • Embedded: Separating valid from rejected sensor samples on a small SIMD core.
Watch out: It is only valid while the outputs are at least two blocks apart or have slack behind them. The rejected lanes may come out in a different order, so do not use it where stability matters.
Seen in Highway: 3ddbe5cbd1 2022-03-23 Guarantees that the table-based left-pack keeps the rejected lanes in the upper part of the result. • 5a77105c6b 2022-03-23 Uses the single permute with two unmasked stores: the message reports 2.0x for 64-bit, 1.9x for 128-bit and 2.4x for 32-bit integer sorts on AVX2. • 57ee09cfa3 2022-03-23 Drops the blended store for the left side as well: 1.04x on AVX2 for 64- and 128-bit keys. • fb17cdca40 2022-03-28 Uses the table method even where a native pack instruction exists, for 64-bit lanes: 1.07x on AVX3. • 6b8722841e 2022-06-21 Extends it to 128-bit keys: 1.39x for 64+64-bit key-value pairs, 1.47x for 128-bit keys on x86.

### highway-070 — Sort small arrays as a matrix: sort the columns with a network, then merge the rows
Lens: simd · Source: Highway
Principle: Treat a short array as rows of vector width. A sorting network made of min and max on whole rows sorts all columns at once. A few shuffles and more min/max steps then merge the sorted columns. Pad an incomplete last row with the largest possible value.
Why it is faster: Insertion sort on 16 to 256 elements is dominated by mispredicted branches. A network has a fixed sequence of compare-exchange steps, each a min and a max on a full vector, so there is nothing to predict. Merging the columns inside the registers avoids a transpose and a scalar merge. The trade-off is code size and a full set of registers.
Applies elsewhere: Web / backend: Top-k buffers, percentile windows, small ORDER BY groups. • Native / systems: The base case of any divide-and-conquer sort. • Audio / DSP / graphics: Median and rank filters over many pixels at once; each column is an independent sort. • Embedded: Fixed-time sorting of a handful of ADC samples, with predictable worst-case latency.
Watch out: Verify a network with the 0-1 principle: if it sorts every binary input, it sorts everything. Min and max can lose the sign of zero or mishandle NaN; Highway had to fix signed zeros in its networks later (9681c9a3). Measured for this catalogue on a Ryzen 9 7900X: on 4 items it ran at 0.27x to 0.56x of insertion sort; on already sorted groups of 8 at 0.37x to 0.79x.
Seen in Highway: 9a2e02a1bb 2021-09-13 Finishes a small sort with quartet transposition plus a bitonic merge: 1.4x. • f1391b5747 2022-02-01 Replaces the earlier network with a 16-row base case used at the leaves of the quicksort. • 172af07ffa 2023-05-11 Adds an 8-row network with masking for 16- and 32-element inputs: 1.25x and 1.33x. • 8a5b2f8074 2023-05-15 Adds dedicated paths for two and for three to four elements: 1.7x. • 2eb9814c50 2026-12-17 Adds dedicated networks for four-lane vectors with 37 to 50% fewer compute operations and no register spills, proven correct over all binary inputs; 1.04x to 1.49x for up to 64 elements, and 1.03x to 1.13x for 128 to 1M on an Apple M2 Max.

### highway-072 — Let sloppy vector stores overrun into a small staging buffer, then bulk-copy to the exact destination
Lens: simd · Source: Highway
Principle: Fast variable-length output writes a full vector and advances by the number of valid lanes. That overruns the end of an exactly sized destination. Write into a small buffer that fits in L1 instead, and copy finished blocks to the destination.
Why it is faster: The alternative, a masked or blended store per vector, is slow on many CPUs, notably when a pack instruction writes to memory directly. The buffer stays in L1, so the additional copy runs at full load and store bandwidth, and only valid data reach the destination.
Applies elsewhere: Web / backend: Filter operators that append to exactly sized result columns. • Native / systems: Decoders that emit variable-length runs with wide copies. • Audio / DSP / graphics: Compacting visible indices into a mapped GPU buffer that is slow to read or partially rewrite. • Embedded: Building packets in fast local RAM before a DMA or bus transfer.
Watch out: If the destination has slack for one vector, write to it directly and skip the copy. The tail of the input still needs a masked or padded load.
Seen in Highway: d92c8f0032 2026-09-16 Adds a 2 KiB staging block for conditional copy, so there is no overflow even if the destination has exactly the needed size, and unrolls the loop four times. • 06de9268c1 2026-09-17 Works on the unrolled variant of the conditional copy.

### highway-073 — Count matches in narrow lanes and widen only just before they can overflow
Lens: simd · Source: Highway · Also: simdutf, CRoaring
Principle: A vector comparison produces all-ones, which is -1 as an integer. Subtract it from a counter vector of the same lane width. Run as many iterations as the narrow counter can hold, then widen into a large total and start again.
Why it is faster: Converting each mask to a scalar and counting its bits needs a transfer and a popcount per vector. Subtracting is one cheap operation on any vector port and keeps the full number of lanes. The widening step runs once per one or two hundred iterations.
Applies elsewhere: Web / backend: Counting delimiters or matching rows in a column scan. • Native / systems: Byte histograms with few categories, newline counting. • Audio / DSP / graphics: Counting pixels above a threshold or clipped samples. • Embedded: Bit-sliced or 8-bit event counters flushed periodically to 32-bit totals.
Watch out: The block limit must match the signedness of the widening step, not only the lane width. Test an input where every element matches and that is longer than one block. Two comparisons per step halve the number of iterations before a flush.
Seen in Highway: b025d7b558 2026-04-04 Adds the counting function. • 35b719cf23 2026-04-08 Accumulates comparison masks in vector lanes instead of counting each mask. • c5ef9339db 2026-07-01 Correction: with 16-bit lanes a run of 32768 matches overflowed the signed accumulator, so the block limit became 32767. • 533e3ea2a4 2026-12-17 Splits very long inputs into chunks so the wider sum cannot overflow either. • Also seen in simdutf (simdutf-051): fee931e9 2025-03-04 Counts UTF-8 code points with byte-mask accumulators. • 930f7a7b 2025-02-20 The same shape for the UTF-8 length of UTF-32 text. • 68bd092f 2025-03-15 A generic UTF-8 length of UTF-16 text; it flushes 16-bit lanes every 65535/2 iterations because a lane can grow by 2. • 02f07597 2025-04-09 UTF-16 length of UTF-8 text: two comparisons per vector, flushed every 255/2 iterations. • 6e4c0307 2026-11-23 ARM64 without mask moves: ASCII 36.8 to 15.4 microseconds per MB, French 27.6 to 15.5. • 14250ed2 2026-12-19 ARM64, 64 units per iteration into four byte accumulators, summed every 127 iterations. • 31847e99 2026-12-19 Counters filled in chunks with a bound of 251 per lane, plus a one-vector loop for the rest. • 037ae0e0 2026-12-19 One of a group of ARM64 length functions moved to vertical accumulators. • Also seen in CRoaring (croaring-065): 1eccf090e4 2026-12-12 Counts consecutive values in 16-bit lanes and sums them every 256 values, where the limit is checked as well. • 7f17612482 2026-10-14 The earlier version was a loop written so that compilers vectorise it. • 6154187fa1 2018-12-18 Counts with several accumulators in parallel on ARM.

### highway-074 — Find the position of an extreme value by tracking a block number per lane
Lens: simd · Source: Highway
Principle: To find the index of the minimum, keep the best value and the number of the block that supplied it in each lane. Store the block number in the same lane width as the data. Count blocks down, so that the earliest block has the largest number and a maximum resolves ties.
Why it is faster: Two passes (find the minimum, then search for it) read the data twice. Carrying full 64-bit indices needs several wide registers per data vector. A counter of the same width as the data costs one select per vector. Two independent accumulators hide the select latency.
Applies elsewhere: Web / backend: Arg-min and arg-max aggregates, nearest-neighbour candidate search. • Native / systems: Finding the least loaded queue or the oldest cache entry. • Audio / DSP / graphics: Peak picking in spectra or autocorrelation. • Embedded: Best matching code vector in 8- or 16-bit SIMD.
Watch out: Split inputs longer than K blocks into segments and combine them with a strict comparison so the earliest index wins. NaN values need a defined policy. Measured for this catalogue on a Ryzen 9 7900X: on 64 items, 32-bit index vectors were 1.2x to 1.6x faster; from 4096 items this was 1.2x to 1.6x faster.
Seen in Highway: 0529e0bdd1 2026-08-06 Adds index-of-minimum and index-of-maximum with a per-lane block number in segments bounded by the lane range. • c254e66463 2026-08-12 Counts blocks down so that a single maximum yields the earliest one, and uses two accumulators to break the latency chain.

### highway-075 — Build the offset-by-one vector from two registers instead of loading it again
Lens: simd · Source: Highway · Also: simdutf
Principle: Comparing each element with its neighbour needs the vector at i and the one at i+1. The second can be formed from the current and next aligned vectors with a concatenate-and-shift, because both are in registers anyway.
Why it is faster: Offset loads double the load count. With 64-byte vectors, almost every one of them crosses a cache line and takes two accesses. A lane-wise concatenate-shift is one cheap shuffle for 32- and 64-bit lanes.
Applies elsewhere: Web / backend: Delta encoding, change detection and run boundaries in columns. • Native / systems: Checks for sorted or duplicate keys during a bulk load. • Audio / DSP / graphics: FIR filters and stencils: slide a window across registers. • Embedded: Unaligned access emulation on cores with slow or no unaligned loads.
Watch out: For byte lanes on some instruction sets the shift works per 128-bit block and needs an additional permute. On narrow vectors the offset load is often just as good, so measure per width. Measured for this catalogue on a Ryzen 9 7900X: with 256-bit vectors it never beat the second unaligned load, 0.60x to 1.01x.
Seen in Highway: 9e3a201edc 2026-06-11 Adds the sortedness check using overlapping loads. • 4ecb74a64b 2026-07-02 Uses the related form for removing duplicates: shift the vector up by one lane and insert the last lane of the previous vector. • 780cadefaf 2026-12-08 On 64-byte vectors with 32- or 64-bit lanes, replaces the offset loads by a single concatenate-shift; the comment cites halved load-port traffic and no cache-line-splitting loads. • Also seen in simdutf (simdutf-057): 289ee733 2026-11-23 ARM64 length with replacement: the "next unit is a low surrogate" vector comes from an extract operation and a scalar already read, not from a second de-interleaving load, and per-block sums become accumulators flushed every 8192 blocks. On an M4, 1 MB of emoji went from 44.7 to 36.9 microseconds and lone surrogates from 42.8 to 35.0. • 6a8c5684 2026-12-19 Carries the lead mask rather than loading the block at one unit earlier. • c0831466 2021-02-02 The UTF-8 validator forms the vectors of previous bytes 1, 2 and 3 from the previous and the current register.

### highway-076 — Pack two results into one horizontal sum by giving each lane a combined weight
Lens: simd · Source: Highway
Principle: A horizontal sum is linear, so one sum can return several facts if they occupy separate bit ranges. Give lane i the weight 2^i + 2^B. The low B bits of the sum are the mask bits and the bits above are the count of set lanes.
Why it is faster: Moving data from vector to scalar registers is slow on many cores, and a horizontal sum has a latency of several cycles. One reduction plus a shift and an AND replaces two reductions, or a reduction plus a scalar popcount that would itself go through the vector unit.
Applies elsewhere: Web / backend: Filter kernels that need a table index and an output advance. • Native / systems: SWAR code: multiply-and-shift tricks that gather flags and their count. • Audio / DSP / graphics: Occupancy tests that need which bins and how many. • Embedded: Cores with a slow vector-to-core transfer: move one register, not two.
Watch out: The lane type must hold B + log2(B) + 1 bits without overflow, which limits this to 16-bit or wider lanes for eight elements.
Seen in Highway: 9a31bb5160 2026-08-12 Uses combined weights so that one horizontal add returns both the mask bits (to index the shuffle table) and the number of selected lanes for a left-pack and store.

### highway-077 — Find a slot in a sorted node by counting smaller keys instead of binary searching
Lens: simd · Source: Highway · Also: Abseil
Principle: In a sorted block of bounded size, the lower bound of x equals the number of keys below x. Compare the whole block with x and add up the matches. Fill unused slots with the largest value, so the full fixed capacity can always be scanned.
Why it is faster: A binary search over a node mispredicts about every second step and its loads depend on each other. Counting has a fixed instruction sequence with independent loads, so the time does not depend on the data. The fixed trip count lets the compiler unroll completely. This wins up to a few hundred bytes of keys.
Applies elsewhere: Web / backend: In-memory index nodes, routing tables with sorted boundaries. • Native / systems: Histogram binning and quantile lookup with a few dozen edges. • Audio / DSP / graphics: Finding the keyframe or gain segment for a time value. • Embedded: Interpolation-table segment lookup with constant execution time.
Watch out: If x can equal the padding value and the query counts keys less than or equal to x, padding slots are counted too. Handle that value separately. In large sorted arrays use this only for the last block after a search. Measured for this catalogue on a Ryzen 9 7900X: from 256 32-bit keys, a branchless binary search was faster: 1.3x to 2.4x at 256 keys and 3.0x to 6.9x at 1024. Where one comparison is expensive, as with string keys, binary search wins.
Seen in Highway: 0bc3eb6858 2026-08-10 Adds the ordered set with vector search in cache-line nodes. • 7d493cd4fd 2026-08-10 Moves to 256-byte leaves with a four times unrolled scan. • 7fff3c667f 2026-08-20 Moves to 512-byte leaves, eight cache lines. • 79f207ed9f 2026-08-23 Without native mask registers, accumulates comparison masks in a vector and reduces once per node instead of once per vector. • 6db5bf113b 2026-09-23 With mask registers, packs several partly filled masks into one 64-bit mask before counting bits: queries 10 to 14% faster on Turin. • Also seen in Abseil (abseil-038): 1e3d25b265 2020-10-23 Makes the choice an opt-in for key types that wrap an integer; built-in arithmetic keys with the standard order already used linear search.

### highway-078 — Rewrite a comparison into the form your instruction set has natively
Lens: simd · Source: Highway
Principle: Comparisons can be restated: a <= b is max(a, b) == b, count(a <= b) is n - count(a > b), and for integers a < x is a <= x - 1 if x > 0. Choose the form that avoids emulation in the inner loop, and move inversions out to the final result.
Why it is faster: Many vector instruction sets lack unsigned or less-or-equal compares, so these cost a sign flip of both inputs plus an inversion per vector. Max and equality are native and need no constants. Inverting a count once costs nothing compared with inverting every mask.
Applies elsewhere: Web / backend: Range predicates on unsigned columns. • Native / systems: Sorted-node search, bounds checks in vector code. • Audio / DSP / graphics: Thresholding 8-bit pixels with saturating subtraction or max. • Embedded: Cores that only offer signed compares.
Watch out: x - 1 wraps for x = 0, so that case needs a guard. For floats the max form gives a different answer when NaN is involved.
Seen in Highway: a1613086ac 2026-10-26 Uses max plus equality for 32-bit keys and a complemented count for 64-bit keys: a further 10% on range queries on Milan. • e149908dde 2026-10-26 Replaces "less than t" with "less than or equal to t - 1", since the latter is cheaper on several targets.

### highway-080 — Give each lane and thread its own non-overlapping random stream through jump-ahead
Lens: simd · Source: Highway
Principle: A generator with a linear state update can be advanced by a huge number of steps at once. Start lane i at i short jumps and thread t at t long jumps from one seed. Then step all lanes together.
Why it is faster: One generator is a serial dependency chain. Lanes are independent, so each step gives a full vector of values. No locks and no re-seeding are needed, and streams cannot overlap, which random seeds do not guarantee.
Applies elsewhere: Web / backend: Parallel simulations, load generators, sampling operators. • Native / systems: Reproducible multi-threaded tests. • Audio / DSP / graphics: Noise and dither for many channels. • Embedded: Two or four interleaved generators for faster noise on a small DSP.
Watch out: Results depend on the number of lanes, so output differs between machines. Use a fixed lane count if you need reproducibility. This is not a cryptographic generator.
Seen in Highway: ad40598c00 2024-02-07 Adds the vector generator with one jump per lane and one long jump per thread. • dde1367bd3 2024-02-07 Adds a cached version that produces blocks and hands them out one by one. • 846e02283d 2026-06-29 Correction: whole-vector stores had written past the end if the count was not a multiple of the lane count.

### highway-081 — Turn a comparison result into a 64-bit integer with four bits per byte
Lens: simd · Source: Highway · Also: Folly
Principle: If there is no instruction to collect one bit per lane, view the 16 mask bytes as eight 16-bit units, shift each right by four and keep the low byte. That gives 64 bits with one nibble per original byte. Count trailing zeros and divide by four to get the index.
Why it is faster: Building an exact one-bit mask takes a constant load, an AND and several horizontal adds. The nibble form is a single narrowing shift and one move to a general register. For "any", "all", "first" and "count" the redundancy does not matter.
Applies elsewhere: Web / backend: memchr, delimiter and quote search on Arm servers. • Native / systems: Group probing in hash tables. • Audio / DSP / graphics: Early-out tests in alpha or silence detection. • Embedded: Word-at-a-time byte scans on 32-bit cores: divide the bit index by 8.
Watch out: To visit all matches, clear the entire nibble and not just one bit. For less than a full vector, mask off the unused upper nibbles. To visit all matches, reverse the mask once and count leading zeros for each match.
Seen in Highway: 3866d57b61 2021-03-18 Earlier step for the "none set" test: one horizontal maximum. • b61761af89 2022-06-03 Uses nibbles for find-first and for the all-false and all-true tests on NEON; the comment calls it more efficient than exact bits. • 5186a8d3ff 2023-07-24 Uses an instruction that counts leading zero bytes directly where available. • Also seen in Folly (folly-158): 505140c14e 2026-02-22 Used the scalable-vector match instruction with an early "none" branch, for about 10% faster finds. • 87e9753a97 2026-02-24 Reversed the mask once and counted leading zeros per match on ARM, instead of reversing for each match. • b26baa25d5 2026-02-24 Told the compiler that indices are multiples of four, which removed an AND and saved one cycle. • cfa4798717 2026-09-29 Kept the first-empty search in predicate registers instead of moving to a general register.

### highway-082 — Reduce with cheap lane-wise operations until one special horizontal instruction finishes the job
Lens: simd · Source: Highway
Principle: For a minimum, maximum or sum over a vector, first combine the upper with the lower half lane by lane. Combine neighbouring bytes by shifting within 16-bit units. When the data fits the one horizontal instruction the CPU has, apply it once.
Why it is faster: Horizontal instructions are slow or exist for only one width and type. Lane-wise minimum costs one cycle. One pass over prepared data beats two passes plus widening.
Applies elsewhere: Web / backend: Final step of vectorised MIN, MAX and SUM aggregates. • Native / systems: Peak detection in 8-bit image blocks. • Audio / DSP / graphics: Peak and energy metering per block. • Embedded: Packed 8-bit minimum on DSP cores with 32-bit registers.
Watch out: For 8-byte vectors the simple path was faster in this project, so measure each size. If you reduce every few elements, restructure the loop to reduce once at the end.
Seen in Highway: baee1df6a9 2021-12-21 Adds sums of eight bytes in one instruction as a building block for byte sums. • f5ce2cd0ca 2026-08-01 Uses it for byte sums on 256-bit vectors. • eef53952df 2026-10-20 Replaces two horizontal minimum operations and widening by one shift, one minimum and one horizontal operation. • 0647c36052 2026-11-20 Extends this to 256 and 512 bits by folding the halves first.

### highway-083 — Serve signed, reversed and other variants with one kernel by flipping bits before and after
Lens: simd · Source: Highway
Principle: XOR with the sign bit maps signed order to unsigned order. XOR with all ones reverses it. XOR with all bits except the sign bit maps signed order to reversed unsigned order. So one unsigned-minimum kernel provides all four minimum and maximum functions. Wrapping sums do not even need a mapping.
Why it is faster: Specialised instructions often exist for just one type. Two XORs with a constant cost less than a general fallback with several shuffles. Only one kernel needs to be written and tested.
Applies elsewhere: Web / backend: Radix-sorting signed integers and floats with an unsigned kernel. • Native / systems: Descending order in memcmp-able index keys: invert bytes. • Audio / DSP / graphics: Using a depth test with the opposite comparison by negating depth. • Embedded: Cores with only unsigned or only signed compares.
Watch out: The sum trick holds only for the wrapped width. Sums that widen need an offset correction.
Seen in Highway: 7ee95293f1 2026-10-08 Sums signed bytes with the unsigned sum, as wrapped results have the same bits. • eef53952df 2026-10-20 Forwards signed 8- and 16-bit reductions to the unsigned minimum instruction in this way.

### highway-084 — Emulate a missing narrow operation with a wider one and a mask
Lens: simd · Source: Highway
Principle: If shifts exist only for 16-bit lanes, shift those and clear the bits that crossed from the neighbouring byte. If the CPU has a bit-matrix multiply per byte, one such instruction does any fixed shift, rotation, reversal or sign spread.
Why it is faster: No widening and narrowing, so all bytes stay in one register. The cost is one extra AND. The matrix form needs only one instruction and no wide shift.
Applies elsewhere: Web / backend: Hex and nibble decoding, bitmaps in 64-bit integers. • Native / systems: Packed-pixel arithmetic such as RGB565. • Audio / DSP / graphics: Processing four 8-bit samples in one 32-bit register. • Embedded: JavaScript or Wasm code on byte lanes.
Watch out: For left shifts, mask with (0xFF << k) & 0xFF. Signed right shifts need an additional sign extension: (x xor m) - m with m = 0x80 >> k.
Seen in Highway: d9dbcf9019 2023-08-18 Switches 8-bit shifts from shift-and-mask to the matrix instruction where available. • c9295a6822 2023-09-27 Spreads the sign bit of bytes with the same instruction. • 5911e2a0a2 2024-04-19 Rotates 16-bit lanes with a double-width shift.

### highway-085 — Compare multi-word keys by combining per-word results and moving the result, not the inputs
Lens: simd · Source: Highway
Principle: For two-word keys: less = lt_high or (eq_high and lt_low). Compute less-than and equal for all words at once, then shift the low-word result into the position of the high word. Combine, and spread the result over both words.
Why it is faster: Moving inputs so that high and low words line up needs several shuffles per operand. The comparison result is one vector. The or-and pattern fits a three-input logic instruction. No branch on the high word is necessary.
Applies elsewhere: Web / backend: Sorting by UUID or composite key, IPv6 range checks. • Native / systems: Timestamp plus sequence number ordering. • Audio / DSP / graphics: Depth plus ID sort keys. • Embedded: 64-bit compares on 32-bit cores with subtract-with-borrow.
Watch out: Words must be compared as unsigned except for a signed top word. If only the high word is compared, equal keys end up in arbitrary order of payload.
Seen in Highway: 0e39d8eb8f 2021-11-15 Adds the comparison. The comment counts 9 operations for rearranging the inputs and 4 for shifting the result. • 598d737c54 2021-11-30 Fuses the or-and step. • df339d5de5 2021-12-01 Keeps masks as vectors and selects by them directly, which speeds up 128-bit minimum and maximum. • 6ed8c6f7ac 2022-06-16 Uses a select in place of the logic on targets where that is cheaper. • 01ad7ab96f 2022-06-17 If the low word is only a payload, compares the high word alone, which is faster.

### highway-087 — Hash with a bijection so that the bucket number already verifies part of the key
Lens: memory-layout · Source: Highway
Principle: If the hash is a bijection, equal hashes mean equal keys. The bucket index already fixes some bits of the hash, so a slot must store only the remaining bits. The membership test stays exact with a much smaller entry.
Why it is faster: Smaller entries mean more slots per cache line and per vector compare, and more of the table in cache. A reversible mixer (xor-shift and multiply by an odd constant) costs no more than an irreversible one. A small tag tells apart entries placed by the first or second choice, as well as empty slots.
Applies elsewhere: Web / backend: In-memory ID sets and allow-lists of 32-bit keys. • Native / systems: Cache tags: hardware stores only the address bits not implied by the set. • Audio / DSP / graphics: Compact voxel or tile maps keyed by packed coordinates. • Embedded: Small lookup tables in SRAM where entry size decides whether they fit.
Watch out: Exactness depends on bucket bits plus stored bits covering the whole hash. With fewer buckets than the design requires, false positives appear. Two buckets with the same fingerprint need distinct tags.
Seen in Highway: a603fa21ae 2026-06-19 Adds a set with two 16-bit entries per bucket and at least 2^18 buckets. For single queries the message gives a 2x speedup over a widely used hash set, and for batches of one million 3x with 40% of the memory. • 9c291a8bb4 2026-06-24 Applies the 14-bit fingerprint and 2-bit tag to the larger cuckoo buckets. • 3e98d6580c 2026-07-09 Derives both buckets from one hash instead of two: 1.25x for a single query. • 451144ba64 2026-07-17 Adds masked bijections on k-bit domains, so that the same trick can cover wider keys.

### highway-089 — Store sorted keys as offsets from a per-node base in the narrowest width that fits
Lens: memory-layout · Source: Highway
Principle: Keys that are neighbours in sorted order are usually close in value. Keep one base per node and store unsigned offsets in 8, 16 or 32 bits, with the width selected per node from the difference between its largest and smallest key. Search by subtracting the base from the query once.
Why it is faster: More keys fit in each cache line, so the tree is shallower and uses less memory. The vector compare handles more keys per instruction, since the search works directly on the offsets with no decompression.
Applies elsewhere: Web / backend: Posting lists, timestamp or ID columns, frame-of-reference blocks. • Native / systems: Pointer sets where addresses cluster within an arena. • Audio / DSP / graphics: Vertex or time positions stored relative to a chunk origin. • Embedded: Log records with a base timestamp and short deltas.
Watch out: One outlier widens the whole node, and an insert can force a conversion. Decide what happens when the reserved maximum offset is itself a legal value.
Seen in Highway: 39fbdc52ef 2026-08-20 Adds the compact variant with four offset widths per leaf. • 7fff3c667f 2026-08-20 With 512-byte leaves a node holds up to 488 or 492 keys with 8-bit offsets, compared with 61 raw 64-bit keys. • c15e6bd7f0 2026-08-26 Vectorises the update of all offsets when a new smallest key changes the base. • a51433fbe8 2026-10-13 Chooses the separator between two leaves as the midpoint of the gap, so that a new key goes to the leaf where it widens the range least.

### highway-091 — Offset parallel streams within a page so they do not fight for the same cache sets
Lens: memory-layout · Source: Highway
Principle: Buffers whose start addresses are equal modulo the page size map to the same L1 sets. If several are written or read in step, give each a different offset: round up to a page, then add i times a small multiple of the line size.
Why it is faster: An L1 set holds only eight to twelve lines. Six write streams plus other data that advance at similar offsets evict each other although most of the cache is free. Fixed relative offsets also make timing independent of where the allocator puts the buffer.
Applies elsewhere: Web / backend: Column writers with many open output buffers. • Native / systems: Matrix kernels with several equally sized arrays. • Audio / DSP / graphics: Structure-of-arrays particle data, multi-channel audio blocks. • Embedded: Data caches with two or four ways, where conflicts appear with only three streams.
Watch out: Also consider 4 KiB aliasing between loads and stores. The skew must be kept if buffers are resized. The two percentages quoted in the source comment do not match each other exactly, so treat the size of the effect as indicative.
Seen in Highway: 680627387f 2026-09-23 Skews the six output streams of the compressor. The comment reports that sweeping the base address over a page had changed the time from 124 to 148 ms, 9%, purely by placement.

### highway-092 — Collect a full cache line of results locally and write it past the cache
Lens: memory-layout · Source: Highway
Principle: If outputs are produced slowly, one scalar at a time, gather one line in a small aligned buffer. Then write it with non-temporal stores. Give each thread whole lines of the output.
Why it is faster: An ordinary store first reads the target line into the cache and later writes it back. Streaming a complete line avoids that read and does not evict the input data. Whole lines per task also exclude false sharing.
Applies elsewhere: Web / backend: Column writers and aggregations with large outputs. • Native / systems: Filling staging or upload buffers for a GPU. • Audio / DSP / graphics: Video frame output, large audio mix-downs. • Embedded: Burst-friendly writes to external SDRAM.
Watch out: Streaming stores to partially written lines are very slow. They need a fence before other threads read the data. If the output is read again immediately and fits in the cache, ordinary stores are better.
Seen in Highway: aff5a5fc7c 2023-10-11 Matrix-vector product with this scheme; the source comment calls it a consistent 5% overall win, even if the output is used later. It also records that 128-byte chunks were better than 256, and that prefetching the next rows gave no clear win.

### highway-093 — Place all synchronisation state in one aligned block with a fixed maximum size
Lens: memory-layout · Source: Highway
Principle: Set an upper bound for the number of workers and embed their state as an array in the pool object. Check at compile time that each entry is exactly one alignment unit. Allocate the pool once with the correct alignment.
Why it is faster: Addresses become base plus index times constant, so no pointers have to be loaded. The layout is known at compile time, which lets you reason about which core writes which line. No allocator can place unrelated hot data next to it.
Applies elsewhere: Web / backend: Per-core statistics and shard tables. • Native / systems: Fixed connection or session slots. • Audio / DSP / graphics: Voice or particle state arrays. • Embedded: Statically allocated RTOS task control blocks.
Watch out: The bound costs memory for small pools and must be raised for new hardware: here the limit had to grow for a CPU with more cores per cluster. The containing object must be allocated with its alignment.
Seen in Highway: 195cff95d4 2025-03-03 Holds all worker state in the pool object, with size checks. • a0b07d08a6 2025-08-13 Same idea in the profiler: a fixed array instead of allocations removes an indirection, and interleaving groups of zones by thread prevents false sharing. Overhead drops from 1.05-1.06x to 1.04x. • dfe4049549 2025-09-23 Relies on the size check alone and removes packing directives.

### highway-094 — Pad every row of a multi-dimensional array to a multiple of the vector size
Lens: memory-layout · Source: Highway · Also: libjpeg-turbo
Principle: Store shape and stride separately. Round up the length of the innermost dimension so that each row begins at an aligned address and may be read to the end of the last vector.
Why it is faster: An unaligned load that crosses a cache line occupies both load ports, which matters in loops that mainly load, such as dot products. Padding also removes the special tail handling for reads, and rows processed by different threads share no line if the padding is a full line.
Applies elsewhere: Web / backend: Embedding matrices, feature tables. • Native / systems: Image planes, tiles, depth buffers. • Audio / DSP / graphics: Multi-channel sample blocks. • Embedded: Frame buffers with a DMA burst-aligned stride.
Watch out: Strides that are a large power of two cause cache-set conflicts between rows; add one extra line in that case. Code that assumes contiguous data must honour the stride. Buffers supplied by the user still need an exact tail.
Seen in Highway: 06945680dc 2022-09-07 The FAQ explains why aligned loads still matter on CPUs with fast unaligned loads: a split load uses two ports. • b17c0e474c 2023-10-17 Adds the aligned array type. • 6a89077abe 2023-11-01 Pads the innermost dimension automatically. • Also seen in libjpeg-turbo (jpegturbo-069): 5557fd2217 2009-03-09 Reworked the memory manager so that it can guarantee any alignment, not only that of C types. • 7311830680 2009-03-09 Raised the alignment to 16 bytes, as required by most SIMD implementations. • 35c4719638 2009-03-09 Took the transform workspace from the same allocators, so that the alignment logic exists only once. • 57423076e6 2011-01-05 In the TurboJPEG wrapper, dropped the platform-specific aligned allocation functions and aligned the memory itself.

### highway-097 — Pass a callback as a plain function pointer plus the address of the caller's closure
Lens: allocation · Source: Highway · Also: Abseil
Principle: If the call returns only after all work is done, the closure lives on the caller's stack for the entire time. Store its address and a small generated function that casts it back and calls it.
Why it is faster: Owning function wrappers may allocate, copy captures and add an indirection. Here two words are stored per region, with no allocation. The body of the closure is inlined in the generated function.
Applies elsewhere: Web / backend: Synchronous visitors, parallel loops, sort comparators. • Native / systems: Non-owning callback parameters in hot interfaces. • Audio / DSP / graphics: Job systems with a barrier at the end of the frame. • Embedded: Firmware callbacks without a heap.
Watch out: Valid only for blocking calls. If work may continue after the function returns, the closure has to be copied.
Seen in Highway: 08369c61eb 2023-09-28 Uses this from the first version of the pool. • 0a09f85402 2024-01-26 Keeps it in the rewrite, with function and context pointers in one cache line next to the range. • Also seen in Abseil (abseil-111): e4c8d0eb8e 2019-10-18 First release of the non-owning reference to a callable. • a2f52e1177 2021-10-18 Switches an internal parameter to the non-owning type: cheaper to construct and also open to callables that cannot be moved. • b7ceff06d2 2022-06-16 Adds the owning, move-only counterpart, which has no need for copyable targets. • 22f1a4db4f 2026-11-13 Tries to skip the indirect manager call for empty and trivial targets on move and destruction. • 418315d742 2026-11-16 Rolls that attempt back three days later, so it counts as an experiment and not as a gain.

### highway-099 — Compress independent chunks in private, huge-page-aligned workspaces and concatenate afterwards
Lens: concurrency · Source: Highway
Principle: Divide the input into fixed-size chunks that do not refer to each other. Each worker has its own preallocated workspace and writes its result to the slot of its chunk. A serial pass then joins the variable-sized results.
Why it is faster: Workers never synchronise or allocate during the work and share no lines. If the randomly accessed hash table lies in one huge page, it needs one TLB entry rather than up to 513. Workspace size depends on the chunk size, not on the input size. The price is a slightly lower compression ratio.
Applies elsewhere: Web / backend: Parallel gzip or zstd frames, log shipping, backup tools. • Native / systems: Any scan with large per-thread hash tables. • Audio / DSP / graphics: Tile-based image or video encoding. • Embedded: Double-buffered block processing with fixed scratch RAM per core.
Watch out: Slots must hold the worst-case expanded size. Initialise each region on the thread that uses it, to get local memory on NUMA systems.
Seen in Highway: 680627387f 2026-09-23 Parallelises the codec by chunks. On a 64-core Zen 4 encoding went from 27 MB/s to about 2.6 GB/s and decoding from 353 MB/s to 28.3 GB/s; the message summarises this as 96x and 80x, including single-thread improvements.

### highway-100 — Give each worker its own task range and let idle workers claim from the others
Lens: concurrency · Source: Highway
Principle: If all tasks are known in advance, no queues are needed. Divide the range evenly and store begin and end per worker in its own cache lines. Everyone, owner or thief, takes a task by an atomic increment of that worker's counter. Idle workers go through the others in a random order.
Why it is faster: A shared counter makes every core fight for one line. With counters per worker, most increments touch a line that the core already owns. Imbalance is corrected when it appears, rather than predicted through ever smaller chunk sizes. There is no lock and no allocation.
Applies elsewhere: Web / backend: Parallel loops in request processing or batch jobs. • Native / systems: Parallel test runners and build steps. • Audio / DSP / graphics: Per-frame job lists: culling, animation, mixing voices. • Embedded: Dual-core microcontrollers with a split work list.
Watch out: With a cap on victims, some work may only be finished by its owner. Counters are incremented past the end, so leave headroom against overflow. Very short tasks need to be grouped first.
Seen in Highway: 08369c61eb 2023-09-28 First version, for comparison: one shared counter with decreasing chunk sizes. • 1f3e0f1bdf 2024-01-22 Replaces decreasing chunk sizes on a central counter by per-worker ranges with stealing. The comment reports a mean of 5.1 tasks per thread with a standard deviation of 0.67 over 10,000 runs. A later comment notes that the central counter did not scale beyond 30 threads. • 39bd4bc5b5 2024-01-30 Limits the number of victims a worker visits, since each visit causes coherence traffic even if nothing is left to take.

### highway-101 — Signal with an increasing epoch number so that no flag needs to be reset
Lens: concurrency · Source: Highway
Principle: Main thread and workers each count rounds. To start a round, the main thread stores the new round number; to report completion, each worker stores the same number in its own slot. Waiting means waiting until the slot equals the expected number.
Why it is faster: A boolean must be cleared before reuse, which needs additional synchronisation. Plain release stores and acquire loads suffice for the counter, so no locked read-modify-write is required. On x86 these are ordinary moves.
Applies elsewhere: Web / backend: Fork-join regions in services and numerical code. • Native / systems: Double-buffer handoff between producer and consumer. • Audio / DSP / graphics: Audio engines synchronising helper threads per block. • Embedded: Inter-core signalling through shared RAM without atomics.
Watch out: Both sides must count exactly the same rounds, including shutdown and configuration rounds. Compare for equality or handle wrap-around.
Seen in Highway: 0a09f85402 2024-01-26 Earlier step: removes all mutexes and condition variables. • 195cff95d4 2025-03-03 Rewrites the pool with per-worker barriers and epochs. • 723e9fc293 2025-09-17 Removes tree-shaped barriers in groups of two and four; they were not competitive on three systems tested, while the simple loop over all workers was. • 8e9b7c9c3d 2025-09-18 One barrier per round then suffices also for configuration changes, which previously needed two phases.

### highway-102 — Let each thread poll its own cache line and update all of them from one side
Lens: concurrency · Source: Highway
Principle: If N threads spin on the same variable, a store invalidates N copies and all threads request the line at once. Give each waiter its own flag in its own line. The signalling side writes N times, but each line moves between just two cores.
Why it is faster: Coherence traffic is the dominating cost of a short synchronisation. Independent line transfers overlap, whereas requests for one line are served in turn. Align to 128 bytes, since some processors prefetch lines in pairs.
Applies elsewhere: Web / backend: Per-connection or per-shard counters. • Native / systems: Ring buffers: head and tail in separate lines. • Audio / DSP / graphics: Per-thread results in render or audio jobs. • Embedded: Shared-memory mailboxes between cores.
Watch out: Uses more memory, and the signalling thread must do N stores. For few threads sharing a cache, one shared flag can win.
Seen in Highway: 1f3e0f1bdf 2024-01-22 Raises the alignment to 128 because Intel L2 prefetchers may access pairs of lines. • 195cff95d4 2025-03-03 Introduces wait and barrier variants with one slot per worker. • ecd08644c8 2025-03-12 Which variant is best depends on the machine, so the pool measures shared and separate flags at run time. • dfe4049549 2025-09-23 Moves configuration into the per-worker state to reduce false sharing.

### highway-103 — Make the wait mode an agreed state so that waking needs no system call when all threads spin
Lens: concurrency · Source: Highway
Principle: Waking a sleeping thread needs a kernel call; a spinning one sees a store. Switch the mode only through a full barrier. After that, the signalling side knows for certain that nobody sleeps and can leave out the call.
Why it is faster: The kernel call costs far more than the store, even if it wakes nobody. In a fork-join region of a few microseconds that is a large part of the overhead.
Applies elsewhere: Web / backend: Queues with an "is anyone waiting" flag before notify. • Native / systems: Event loops: write to the wake-up descriptor only if the loop is blocked. • Audio / DSP / graphics: Audio threads that must avoid system calls while signalling. • Embedded: RTOS: skip the task notification if the consumer is running.
Watch out: If threads can go to sleep on their own, you need a waiter count and the correct memory ordering, otherwise wake-ups are lost.
Seen in Highway: 1b8f04c366 2024-01-30 Makes blocking the default, since spinning only makes sense for pinned threads with frequent work. • 895e520d99 2025-02-13 Reduces latency by 1.2x within a cache cluster and by 1.3x across clusters. • 358bfeaf1d 2026-10-12 Defers the switch until threads are woken anyway, so changing the mode does not start them only for that.

### highway-104 — Run a single task directly, and use static assignment if there is at most one task per worker
Lens: concurrency · Source: Highway
Principle: Check the task count before involving the pool. With one task or one worker, call the function on the current thread. With no more tasks than workers, let worker i take task i, without shared counters.
Why it is faster: A fork-join costs microseconds of signalling. For one task there is nothing to gain. In the static case no atomic increments are necessary and there is nothing to steal.
Applies elsewhere: Web / backend: Batch endpoints that often receive one item. • Native / systems: Parallel queries on small tables. • Audio / DSP / graphics: Per-tile or per-voice jobs with a varying count. • Embedded: Avoiding a task switch for a single work item.
Watch out: Code that relies on running on a particular worker, or on a wake-up as a side effect, sees different behaviour. The lazily applied wait mode in this project is an example: it does not take effect after a single-task run.
Seen in Highway: 1f3e0f1bdf 2024-01-22 Adds the special case for at most one task per worker, avoiding any shared state. • 71d2370080 2025-02-10 Adds the single-task shortcut.

### highway-105 — Pass the worker index as an argument rather than reading thread-local storage
Lens: concurrency · Source: Highway
Principle: The scheduler already knows on which worker a task runs. Hand the index to the task and use it to address per-worker arrays. Keep thread-local storage only as a fallback for callers without the index.
Why it is faster: A thread-local access can need a function call or several dependent loads, particularly from shared libraries, and the compiler often cannot cache it across calls. An argument is in a register.
Applies elsewhere: Web / backend: Request context passed explicitly in place of async-local storage. • Native / systems: Per-worker arenas and random generators. • Audio / DSP / graphics: Job systems in games. • Embedded: RTOS tasks: pass the context pointer via the task parameter.
Watch out: The index must remain valid for the entire task. It breaks if a task migrates between workers at a suspension point.
Seen in Highway: 01019e979c 2025-06-19 Replaces dynamically allocated thread-local data by an array. • 92d327e841 2025-08-11 The profiler gives every worker its own data and lets callers pass the index; the comment says thread-local pointers are slow to read on x86. • 6a2d842a23 2025-10-03 Makes the index globally unique across nested thread pools, so it can be handed through directly.

### highway-106 — Create one thread pool per group of cores that share a cache
Lens: scheduling · Source: Highway
Principle: Read the topology from the operating system: packages, clusters with a common last-level cache, cores, hyperthreads. Use an outer pool with one worker per cluster and an inner pool in each. Split the data the same way.
Why it is faster: Synchronisation within a cluster goes through the shared cache, whereas across clusters it takes the interconnect, at several times the latency. Tasks in one inner pool reuse data already in their cache. Barriers involve fewer participants.
Applies elsewhere: Web / backend: Sharded services: one shard group per cache domain. • Native / systems: Partitioned joins and aggregations. • Audio / DSP / graphics: Keeping game or audio worker threads on one core complex. • Embedded: Big-little systems: separate pools per core type.
Watch out: Topology information is often wrong in containers and virtual machines, so provide a fallback. Do not count hyperthreads as full cores.
Seen in Highway: 45404a44b0 2024-05-03 Adds detection of packages, clusters, cores and hyperthreads. • cba5fe49b9 2024-10-08 Adds the NUMA node of each cluster. • 3cb3a91a2a 2024-11-20 Adds cache parameters, so block sizes can follow the actual cache. • a076ade735 2024-12-12 Correction: detection failed with some CPUs offline, for example with hyperthreading disabled. • 895e520d99 2025-02-13 Reports latency separately within and across clusters. • de3841182f 2026-12-16 Correction: on Windows with several processor groups, all cores had been assigned to the first group.

### highway-107 — Split an entropy-coded stream into interleaved lanes so that decoding can run in parallel
Lens: compression · Source: Highway
Principle: An entropy decoder is serial, because the next symbol depends on the updated state. Encode with K independent states that take turns: symbol i belongs to state i mod K. All K states then decode one symbol per step, and share the input in a fixed order.
Why it is faster: One state gives a dependency chain of ten or more cycles per symbol. K states fill vector lanes and overlapping pipelines. The cost is K final states in the header. Refilling is a prefix-sum problem: the lanes that need input take consecutive words, which a vector expand operation performs directly.
Applies elsewhere: Web / backend: Column compression formats that are decoded more often than written. • Native / systems: Splitting Huffman or varint data into four streams with a small index. • Audio / DSP / graphics: Texture and mesh compression designed for GPU lanes. • Embedded: Two interleaved streams already hide multiply latency on dual-issue cores.
Watch out: This changes the format, so decide on K early; it caps the useful vector width. Header overhead matters for small blocks. Keep loads at the end of the input inside the buffer.
Seen in Highway: 069ffc5dfc 2026-09-01 Adds a decoder with 32 interleaved states that refill from both ends of the payload with a vector expand; bit-compatible with an existing format. • 9e43d97e42 2026-09-01 Adds a range coder with 16 interleaved streams, normalised through shuffle tables. • 02c7e3d0e0 2026-09-03 Keeps states in named variables: taking the address of vectors had forced a load and store for each access. • 680627387f 2026-09-23 With further changes and parallel blocks on 64 cores of a Zen 4, decoding went from 353 MB/s to 28.3 GB/s.

### highway-108 — Pack bits vertically: combine whole vectors with shifts so that no field crosses a lane
Lens: compression · Source: Highway
Principle: Instead of appending values to one bit stream, let each lane form its own stream. Combine vector j shifted by j times the width. With widths that divide the lane size nothing crosses a boundary; for other widths, only a carry between successive output vectors is needed.
Why it is faster: Horizontal packing needs variable shifts and cross-lane shuffles. The vertical layout uses the same shift for all lanes, so each vector costs one shift and one OR. Loads and stores are whole vectors.
Applies elsewhere: Web / backend: Integer columns and posting lists. • Native / systems: Compact bitmaps, occupancy grids. • Audio / DSP / graphics: Quantised texture or neural-network weights. • Embedded: Packing 10- or 12-bit ADC samples with the DSP instructions.
Watch out: The layout depends on the lane count, so fix it in the file format. Test all widths with random values that use every bit.
Seen in Highway: 2f3d74cbdb 2022-11-11 Adds packing for 8-bit lanes. • a99899aac7 2022-11-15 Unrolls the 4- and 8-bit cases. • 1e23e0633b 2022-11-22 Adds most widths for 16-bit lanes. • b76a3f4d88 2024-05-22 Subtracts a frame of reference in the same pass for 32- and 64-bit lanes. • 735d206461 2026-07-02 Correction: the 11- and 13-bit variants did not round-trip. The test had used the bit count as a mask and so never produced full-width values.

### highway-109 — Wait for a cache-line write with a monitor instruction rather than spinning
Lens: platform · Source: Highway
Principle: Recent CPUs let user code arm a monitor on an address and sleep lightly until the line is written. Load, compare, arm, then load and compare again before sleeping. Fall back to a pause loop if the CPU does not support it.
Why it is faster: The core draws less power, which leaves headroom for the clock of the working cores, and the sibling hyperthread gets the execution units. Waking up does not involve the kernel scheduler.
Applies elsewhere: Web / backend: Low-latency services with dedicated polling threads. • Native / systems: Busy-polling network or storage queues. • Audio / DSP / graphics: Render or audio helper threads between blocks. • Embedded: WFE and SEV between cores on Arm microcontrollers.
Watch out: Without the second check, a write between comparison and arming is missed and the thread may sleep forever. Virtual machines may trap or disable these instructions.
Seen in Highway: 8eaa4d4ddb 2025-02-18 Adds these waits for AMD and Intel and selects them by CPU detection. • 1ce4f0b0c7 2025-02-20 Measures wake latency and power. According to the source comments, the deeper state on Sapphire Rapids has 20x fewer spurious wake-ups and saves 4% package power compared with pausing, for 0.4 to 0.6 microseconds more latency. • b9a6e04d85 2025-03-06 Emits the instructions through inline assembly, because intrinsics needed function attributes that prevented inlining. • ecd08644c8 2025-03-12 Keeps the pause loop as a candidate, since monitor-based waiting may be slower on some systems.

### highway-111 — Do the work in a register and store it plainly when the memory form of an instruction is slow
Lens: platform · Source: Highway · Also: simdutf
Principle: An instruction that combines computation with a partial or irregular store may be implemented in microcode on some CPUs. Use the register form, write the whole vector, and correct the end with a mask or by overwriting it later. Select this per CPU family.
Why it is faster: Microcode blocks the decoder and issues dozens or hundreds of internal operations. The register form is a couple of operations and an ordinary store costs one.
Applies elsewhere: Web / backend: Filter kernels in databases on mixed server fleets. • Native / systems: Avoiding slow string, gather or bit-deposit instructions on older CPUs. • Audio / DSP / graphics: Image compaction kernels. • Embedded: Checking the cycle tables of a DSP for multi-cycle combined instructions.
Watch out: An overshooting store needs slack and may overwrite data of another thread. Read instruction tables for every CPU you ship to; the fast and the slow form often have the same name.
Seen in Highway: 1384bc87e6 2021-11-09 Uses the cheaper masked store with vector masks for the variant that must preserve following data. • 2c2cf5edee 2023-02-24 Adds a separate target for Zen 4 only because of this instruction; the comment says avoiding it is 10x as fast. • 5ef2ec0327 2024-08-08 Enables the same workaround for Sapphire Rapids. • Also seen in simdutf (simdutf-063): 413d25b8 2025-02-14 Replaces compress-to-memory in the AVX-512 code because it is very slow on Zen 4. • 637c8964 2023-08-29 Latin-1 to UTF-8 uses register compress; the stores are masked only in the last 128 bytes, where a full store could pass the end.

### highway-112 — Choose the variant with the weaker guarantee if your data does not need the stronger one
Lens: platform · Source: Highway
Principle: Library and portable instruction sets define strict results for NaN, negative zero or out-of-range input. The hardware instruction often does not match, so the compiler adds fix-ups. Pick the relaxed form when the cases cannot occur or do not matter.
Why it is faster: A strict floating-point minimum needs a sequence of instructions on x86, whereas "a < b ? a : b" is precisely one. The difference occurs in every iteration.
Applies elsewhere: Web / backend: Clamp functions in Wasm or JavaScript kernels. • Native / systems: Float-to-int conversion without saturation when the range is known. • Audio / DSP / graphics: Mixing and limiting audio samples. • Embedded: Unchecked or "fast" intrinsics on DSPs.
Watch out: Operand order now matters if NaN can occur. Document the assumption, and keep the strict version for data from outside.
Seen in Highway: a4628e51f5 2021-07-16 Lets inactive lanes take any value where a full predicate is used anyway. • 63e07ec45c 2023-01-10 Switches WebAssembly minimum and maximum to the pseudo variants, with the operands arranged so that NaN handling matches x86.

### highway-114 — Use the widest vector unit only if the work is large enough to pay for switching it on
Lens: platform · Source: Highway
Principle: Some CPUs power up wide units on demand and run at reduced throughput for a while. Measure the cold case with a fresh process and little data, and set a size limit below which the narrower code runs. For sustained work, measure total time rather than clock frequency.
Why it is faster: The transition lasts microseconds. If the whole job takes as long, most of it runs in the slow phase. For longer jobs it is negligible, as is a clock reduction of a few percent compared with twice the work per cycle.
Applies elsewhere: Web / backend: Choosing between AVX2 and AVX-512 per request size. • Native / systems: GPU offload thresholds for small batches. • Audio / DSP / graphics: Accelerators that need wake-up, such as NPUs or DSPs. • Embedded: Powering up the FPU or a crypto block only for long messages.
Watch out: The project itself does not implement a size limit; the code here is the conclusion from its measurements. Newer CPUs hardly show the effect, so do not hardcode old thresholds.
Seen in Highway: 06945680dc 2022-09-07 The FAQ reports 1.4 to 1.6x end to end for image decoding with AVX-512 rather than AVX2, even on several cores. • 39b493403d 2023-06-06 Documents a study on Skylake: the clock reduction is bounded by 1.03 to 1.13x and in a direct comparison lies below the noise. The start-up phase with 8 to 20 microseconds of reduced throughput is noticeable for a sort of 7 to 10 microseconds. • e47dc4fb60 2023-06-14 Adds to the FAQ that the start-up cost is worthwhile for inputs of at least 80 KiB.

### highway-115 — Estimate cost by clamping outliers to moving limits, not by minimum or plain mean
Lens: observability · Source: Highway
Principle: Collect a small first sample and remove extreme values through the median absolute deviation. Then update mean and variance online, but clamp every new value to mean plus or minus a few standard deviations. Update the limits as you go.
Why it is faster: The mean is distorted by context switches and page faults. The minimum rewards lucky runs and hides contention, which is a property you want to compare. Clamping keeps the information that a value was high while limiting its weight. Memory is constant.
Applies elsewhere: Web / backend: Latency estimates for adaptive timeouts or load balancing. • Native / systems: A/B comparison of code paths in production. • Audio / DSP / graphics: Frame-time estimation for dynamic resolution. • Embedded: Filtering sensor readings with spikes.
Watch out: If the true level jumps, clamping delays the adjustment. The limits must be able to widen again, hence the smoothing. If all first values are equal, the deviation is zero and must be replaced by a default.
Seen in Highway: ecd08644c8 2025-03-12 First version, with trimming. • 43d3099467 2025-03-21 Changes from discarding outliers to clamping them. The comments explain that a narrow first sample had led to rejecting too many values, so the selected configuration changed between runs. They mention lucky measurements 1.2 to 1.6 times below the typical value.

### highway-116 — Compute self time by adding each duration to the parent, without branches
Lens: observability · Source: Highway
Principle: Keep a stack of start times and a parallel array of child totals that is shifted by one position. On exit, subtract the child total from the duration and add the duration to the parent slot. Slot 0 is a dummy parent for the root.
Why it is faster: No event buffer needs to be written and analysed later. The dummy slot removes the test for "has a parent", and a mask replaces the test for "report inclusive time". Little code can be inlined at every measuring point.
Applies elsewhere: Web / backend: Always-on tracing in services with nested spans. • Native / systems: Query operator timing. • Audio / DSP / graphics: Frame profilers in game engines. • Embedded: Cycle-counter profiling of nested tasks and interrupts.
Watch out: Every enter needs exactly one exit, including on exceptions. The timer itself costs time: measure an empty zone and subtract it, clamped at zero.
Seen in Highway: 92d327e841 2025-08-11 Makes entry and exit mostly branch-free and drops the buffer. • eefe1e7ce2 2025-08-12 Separate arrays and further removed branches lower the overhead from 1.06-1.08x to 1.05-1.06x. • a0b07d08a6 2025-08-13 Better placement of the accumulators brings it to 1.04x. • 67c3734c77 2026-07-23 Removes measuring points entirely if profiling is off, because even fences and the access to the singleton cost time.

### highway-117 — Benchmark short functions with shuffled inputs, fences and subtraction of the overhead
Lens: observability · Source: Highway · Also: simdutf
Principle: Put the variation of inputs inside the timed region: time a shuffled list of inputs drawn from the real distribution. To isolate one input value, time the full list and a list from which some of its occurrences are missing, and take the difference. Subtract the cost of an empty function.
Why it is faster: If a function is repeated with the same argument, the branch predictor learns the entire path, so branch-heavy code looks better than it is. The timer resolves only about 40 cycles, so repetition is necessary. Fences keep other instructions out of the region.
Applies elsewhere: Web / backend: Benchmarks of hash functions, parsers and allocators. • Native / systems: JavaScript microbenchmarks: vary inputs to avoid unrealistic inline caching. • Audio / DSP / graphics: Kernels with data-dependent paths. • Embedded: Cycle counts on cores with a branch predictor or flash cache.
Watch out: Caches are still warm, so it does not show cold behaviour. Time stamps may tick at a different rate than the core clock. Keep large sizes as well, since some regressions show only beyond the caches.
Seen in Highway: cd61b67a9f 2020-01-08 Adds the benchmark tool built on this method; its header explains the reasons and gives a precision of about 0.2%. • f2efb75ab8 2021-04-22 Uses 64-bit time stamps throughout and exposes the timer resolution. • a921e1b780 2023-03-10 Shares the helper that stops the compiler from removing the computation. • 60421c88dc 2024-02-23 Adds the missing fence before reading the RISC-V timer. • Also seen in simdutf (simdutf-067): ced5a8ad 2026-01-31 Adds short-input benchmarks and tunes short strings with their help. • 9b6645a9 2026-02-06 Improves them: prevents optimisation of the measured call and adds steps over sizes. • 8ad43149 2026-10-20 A tail cost of about 5 ns per call, relevant to inputs of 100 to 200 bytes. • 5769e54a 2026-10-13 A state-transition cost of about 100 ns on an 80-byte input.

### highway-118 — Estimate the typical time by repeatedly taking the densest half of the sorted samples
Lens: observability · Source: Highway
Principle: Sort the samples. Among all windows that contain half of them, take the one with the smallest width. Repeat within this window until one or two values remain. This is an estimate of the mode.
Why it is faster: Timing distributions have a long tail towards high values. The mean follows the tail, and even the median shifts if many samples are disturbed. The densest region is where the undisturbed runs are. It takes no parameters.
Applies elsewhere: Web / backend: Performance regression tests in shared CI machines. • Native / systems: Network round-trip baseline estimation. • Audio / DSP / graphics: Frame-time baseline without hitches. • Embedded: Sensor calibration with sporadic outliers.
Watch out: Needs more samples than the median, otherwise it is unstable. With two clusters, such as two clock speeds, it returns only one of them without warning.
Seen in Highway: cd61b67a9f 2020-01-08 Uses this estimator in the benchmark tool, with the median for small samples. • 43d3099467 2025-03-21 Contrast: for choosing among configurations under real load, a clamped mean is used, since contention should count. • b9cf92c05f 2026-01-12 Correction in the neighbouring median function: the rounding term must be added for integers only.
