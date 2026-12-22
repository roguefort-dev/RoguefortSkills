# Abseil — technique cards (80)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### abseil-NNN " abseil.md

### abseil-001 — Avoid tombstones by proving that no probe ever passed over the slot
Lens: algorithms · Source: Abseil
Principle: In open addressing, an erased slot must stay marked only if some search may have continued past it. If the run of occupied slots around it was never as long as one probe group, every search that saw this slot also saw an empty one and stopped, so the slot can go straight back to empty.
Why it is faster: Tombstones lengthen probes and force rehashes. Two group loads and two bit counts at erase time remove most of them. Small tables that fit in one group never need tombstones at all.
Applies elsewhere: Web / backend: Session or rate-limit tables with constant insert and delete at a stable size. • Native / systems: Kernel or driver handle tables, connection tracking, address-resolution caches. • Audio / DSP / graphics: Voice or particle id maps where ids come and go every block. • Embedded: Small static tables that must never need a full rebuild.
Watch out: The argument depends on the probe scheme: searches must stop at the first group with an empty slot, and empties must never be created inside a group that was full. Measured for this catalogue on a Ryzen 9 7900X: at 50% load, constant insert and delete ran at 0.65x to 0.99x of plain tombstones with periodic rebuilds; at 80% load it gained 1.2x to 1.6x.
Seen in Abseil: 48cd2c3f35 2018-09-27 The erase path computes the empty masks before and after the slot and restores the slot to empty when no probe window could have been full. • 46223c8620 2023-12-19 Returns early for tables that fit in one group: they were by definition never probed past, so the slot becomes empty without loading any group.

### abseil-002 — Grow a one-group table by copying it shifted, not by rehashing
Lens: algorithms · Source: Abseil
Principle: While the whole table fits in one probe group, the position of an element inside it carries no meaning: a lookup scans the entire group anyway. Growth can then copy the tags and slots with a fixed shift and skip every hash computation.
Why it is faster: Hashing and probing per element is replaced by two or four fixed-size stores plus one block copy. Compile-time sizes let the compiler emit plain moves. The shift by one leaves room at both ends, so a random choice for the next insert still randomizes the iteration order.
Applies elsewhere: Web / backend: Most per-request maps hold a handful of keys; their growth cost dominates their lookup cost. • Native / systems: Small routing or attribute tables in network code. • Audio / DSP / graphics: Per-node child maps in a scene graph. • Embedded: Small registries that start with one entry and rarely exceed eight.
Watch out: Requires that the stored tag does not depend on the table size and that the lookup examines the complete group. As soon as the table spans two groups the elements must be placed by hash.
Seen in Abseil: 0ef87fa0c1 2023-12-07 Introduces deterministic rotation of control bytes and slots for growth up to one group, and avoids a second search for a free slot right after the resize. • a04ef10cd2 2024-12-02 Replaces the half-swap by a shift of one, so slots move with one copy instead of two and the control bytes need two stores on Arm. • 40b2776ef9 2024-05-28 Builds the shifted tags from one 8-byte load written to both places, to avoid a store followed by an overlapping reload.

### abseil-003 — When doubling, place unprobed elements directly in one of two known positions
Lens: algorithms · Source: Abseil
Principle: Doubling a power-of-two table adds one hash bit to the position. An element that still sits in its first probe group can only go to its old index or to the old index plus the old size, so it needs no search. Set aside only the few elements that had been displaced and insert them normally at the end.
Why it is faster: Two unprobed elements can never collide in the new table because their old indices differ, so the hot loop has no search and no unpredictable branch, and it writes the new arrays in two forward streams. This only works when the per-table seed does not change at growth.
Applies elsewhere: Web / backend: Resharding a consistent-modulo cache from N to 2N shards moves each key to one of two shards. • Native / systems: Linear or extendible hashing on disk: splitting a bucket reads one extra bit. • Audio / DSP / graphics: Growing a spatial hash grid between frames. • Embedded: Doubling a table kept in external memory, where sequential writes matter most.
Watch out: Applies only to growth by exactly two with an unchanged hash seed. Abseil later gave it up for finer growth steps that save memory, so weigh rebuild speed against slack.
Seen in Abseil: 1c0abb0476 2025-03-10 Stores the seed in the table itself so it stays constant through growth, which is what allows algorithms that rely on hash consistency. • 1abce160de 2025-04-04 Implements the growth, with a stack buffer for displaced elements that spills into control bytes already consumed; the idea is credited to the Carbon hash table. • 8b81b77c5e 2025-04-14 Reorders the index computation so more of it runs in parallel: 0.69% to 5.52% fewer cycles in the insert-many benchmark. • 09cf829350 2026-12-17 Removes the path again when large tables stopped doubling: with 1.25x growth the two-target property no longer holds.

### abseil-004 — Make triangular probing complete for sizes that are not powers of two
Lens: algorithms · Source: Abseil
Principle: Adding steps of 1, 2, 3... groups visits every group only when the group count is a power of two. Stop growing the step at n minus one group: that step is equal to going back one group modulo n, so from there the sequence walks linearly and reaches every group.
Why it is faster: Wrapping stays a single conditional subtract because the offset never exceeds 2n, so no division is needed, and the clamp costs one compare that matters only in very long probes. Short probes behave like ordinary triangular probing and spread clusters.
Applies elsewhere: Web / backend: Retry over a ring of N servers so that every server is tried once. • Native / systems: Open-addressing tables in shared memory with an exact configured size. • Audio / DSP / graphics: Permuted visiting order for tiles when the tile count is arbitrary. • Embedded: Scans over flash sectors with an odd sector count.
Watch out: The bound on visits is about 2n / GROUP rather than n / GROUP, so loop-count assertions must allow for it.
Seen in Abseil: 81770e1890 2026-12-14 Introduces the clamped step together with wrap-once arithmetic for the new capacities. • 4f9d795db3 2026-09-28 Keeps the next step rather than the current index in the probe state, which removes one addition on the loop back edge (find shrinks from 227 to 223 bytes). • c1a7cf5ee6 2026-12-16 Aligns capacities to a multiple of the group width so the step stays free of branches.

### abseil-006 — Visit occupied slots by group mask and stop when the count is used up
Lens: algorithms · Source: Abseil
Principle: To process all elements of a sparse array, fetch the "occupied" mask of a whole group and loop over its set bits, counting down from the known number of elements. Stop when the count reaches zero, without looking at the rest.
Why it is faster: The per-slot test and its hard-to-predict branch disappear, and an almost empty table ends early. Internal loops such as destroy, copy, erase-if and rehash can use it because they do not need an iterator that can stop and resume.
Applies elsewhere: Web / backend: Sparse result sets with a validity bitmap: iterate over set bits. • Native / systems: Sweeping free bitmaps, descriptor tables, dirty-page maps. • Audio / DSP / graphics: Active-voice or live-particle masks: 64 flags per step. • Embedded: Pending-interrupt words: take the lowest set bit until zero.
Watch out: The callback must not insert into the structure. Mirrored tags at the end can show an element twice, so mask or bound the last group. Measured for this catalogue on a Ryzen 9 7900X: at 88% occupancy in a baseline build it ran at 0.80x to 0.89x of the plain scan.
Seen in Abseil: 7339447a7f 2024-02-01 Rewrites the destructor this way, with an early exit once all elements are destroyed. • 0be9f99723 2024-02-07 Uses it to copy tables and skips hashing for small copies. • 1d401d9c5a 2024-06-10 Uses it for `erase_if`: 60% faster when 1000 elements are visited and none erased. • 3e8ae7e8ca 2026-12-11 Reuses the same loop to scan the old table during a rehash, replacing a scan of one control byte at a time.

### abseil-007 — Start with the simplest search and switch algorithm when it wastes too much work
Lens: algorithms · Source: Abseil
Principle: Substring search is fastest with "find the first byte, check the last byte, compare the middle", but this is quadratic on repetitive input. Count the wasted comparison work, and when it exceeds the forward progress plus a constant, move on to a skip-table search, and from there to a linear-time algorithm.
Why it is faster: Ordinary inputs never pay for tables or pattern analysis, because set-up happens only after evidence that the input is hard. The total stays linear since the wasted work is bounded by progress.
Applies elsewhere: Web / backend: User-supplied search strings, where an attacker can choose the worst case. • Native / systems: Introsort uses the same idea: quicksort until the recursion gets too deep. • Audio / DSP / graphics: Adaptive solvers that change method when convergence stalls. • Embedded: Fixed worst-case time with constant memory, suitable for protocol scanners.
Watch out: The switch must hand over the current position, and every algorithm in the chain has to agree on match semantics. Check the shortest inputs for added overhead, as happened here. Measured for this catalogue on a Ryzen 9 7900X: on random four-letter text of 1 MB or more the switch triggered needlessly, and matching ran at 0.3x to 0.6x of the plain first-byte search.
Seen in Abseil: dccc93f49e 2026-12-07 Adds a shared substring search: byte search under a work budget, one probe for the last byte, then a skip-table search and a two-way search, in O(N + M) time and constant stack. • c1198552f6 2026-12-04 Uses the same engine for case-insensitive search and shrinks the shift table from 2 KiB to 256 bytes. • 53caa5d583 2026-12-11 Brings the bound to fragmented strings: an earlier Boyer-Moore-Horspool version still degraded on periodic needles and on small chunks. • c12c990340 2026-12-09 Applies it to multi-pattern replacement and skips periodic overlaps. • dd8c25e1d6 2026-12-16 Restores a short inline path for inputs up to 64 bytes, after the general entry point slowed tight loops on short strings.

### abseil-008 — Let the shift table itself signal a candidate and unroll the skip loop
Lens: algorithms · Source: Abseil
Principle: In a skip-table search store shift zero for the last pattern byte. A zero means "candidate here", so one table load answers both how far to move and whether to look closer. Because adding zero does nothing, several steps can run without a check in between.
Why it is faster: The inner loop loses its byte comparison and two of every three branches. A byte-sized table is 256 bytes, four cache lines instead of 32, and capping the shift at 255 never skips a match.
Applies elsewhere: Web / backend: Log search and highlighters over long texts. • Native / systems: Signature scanners and boundary search in multipart parsers. • Audio / DSP / graphics: Looking for a sync word in a captured stream with long gaps between hits. • Embedded: A 256-byte table is affordable where 1 or 2 KiB of stack is not.
Watch out: The unrolled part needs three maximal shifts of room before the end. Short needles give short shifts, so a byte search is often better for them. Measured for this catalogue on a Ryzen 9 7900X: it gained at most 1.15x over a plain skip-table loop on random text, and ran at 0.47x to 0.84x of it on repetitive text.
Seen in Abseil: 3a62a63367 2026-07-24 Introduces the skip-table search for case-insensitive matching, with a 256-entry table of full-width words. • c1198552f6 2026-12-04 Changes the table to bytes and adds the zero sentinel with the three-step skip loop. • dccc93f49e 2026-12-07 Shares the loop with case-sensitive search; both letter cases simply get the same table entry.

### abseil-009 — Do the rounding with one wide multiply and recognize the rare unsafe cases
Lens: algorithms · Source: Abseil · Also: yyjson
Principle: To convert decimal text to binary floating point, multiply the digits by a 64-bit approximation of the power of ten. The upper bits of the product are the answer unless the discarded bits lie so close to a rounding boundary that the approximation error could change it. Detect exactly this and only then run the exact big-number routine.
Why it is faster: Nearly all inputs finish after one 64x64 to 128-bit multiply and a few shifts. The check costs a mask and a compare. The slow path stays correct and is hardly ever used.
Applies elsewhere: Web / backend: Parsing numeric columns in JSON and CSV. • Native / systems: Geometric predicates: evaluate in floating point, fall back to exact arithmetic near zero. • Audio / DSP / graphics: Fast approximate inverse square roots with a check before a visible threshold. • Embedded: Fixed-point division by reciprocal with a correction when the remainder is out of range.
Watch out: The unsafe test must be proven conservative; a wrong bound gives wrong answers on rare inputs that ordinary tests never hit. The same test serves any rounding decision, such as printing floats, not only decimal parsing.
Seen in Abseil: dc6109e0c8 2022-09-13 Implements the Eisel-Lemire method for doubles: a test corpus takes 0.746 s instead of 1.477 s (1.98x), string benchmarks improve by 13 to 27%; the power table doubles to 10,416 bytes. • 7f9c536c0a 2022-09-26 Does the same for floats, where the corpus gains only 1.04x because 76% of it is out of range, and the string benchmarks improve by 16 to 27%. • Also seen in yyjson (yyjson-002): e6a8caae2b 2020-10-08 The reader compares the bits below the target precision with the accumulated error of a 64-bit approximation, and compares big integers only when they are too close to one half. • d3ed8e7c1b 2020-12-08 Adds a 128-bit fast path. The table grows from 5.1 KB to 10.2 KB, and a second 64-bit multiplication is needed only when nine low bits are all zero or all one. It replaces the inexact fast mode with an accurate one. • e6d49912d4 2024-08-10 "Rewrite the double-to-string algorithm for better performance": one product tests four candidate outputs, and ties or irregular values go to the earlier method.

### abseil-010 — Match wildcards with one remembered backtrack point
Lens: algorithms · Source: Abseil
Principle: For patterns with `*` and `?` it is enough to remember the latest star. On a mismatch let this star take one more character and continue after it; earlier stars never have to be reconsidered.
Why it is faster: Recursion tries exponentially many splits with several stars. The two-pointer version uses constant memory, needs at most text length times pattern length steps, and normally runs in one pass.
Applies elsewhere: Web / backend: Route, topic and allow-list patterns evaluated per request. • Native / systems: File globbing, log-level module filters. • Audio / DSP / graphics: Matching parameter addresses such as `/synth/*/gain`. • Embedded: No recursion means a known stack depth.
Watch out: The first greedy version was fast and wrong for patterns like `a*b` against `abb`. Test such a rewrite against the simple recursive one on random short strings.
Seen in Abseil: 32f414f4f7 2023-08-14 Replaces recursion by a greedy loop: 53.8 ns instead of 233 ns. • 5b34e35ceb 2026-08-27 Corrects that version, which accepted the first occurrence after a star without coming back; the remembered backtrack position is the fixed form.

### abseil-011 — Represent large strings as a shallow tree of shared blocks
Lens: algorithms · Source: Abseil
Principle: Store big text as blocks of up to about 4 KB in a B-tree with several children per node. Appending, slicing and concatenating create a few new nodes and share the blocks by reference count rather than copying bytes.
Why it is faster: Concatenation and substring cost the tree height instead of the length. A wide tree is shallow, so iteration touches few inner nodes. Bytes are copied only when a piece is so small that sharing would cost more.
Applies elsewhere: Web / backend: Response bodies assembled from cached fragments, editors with large documents. • Native / systems: Network and storage buffers with scatter-gather output. • Audio / DSP / graphics: Non-destructive audio edits: clips refer to ranges of shared recordings. • Embedded: Chains of fixed packet buffers follow the same idea.
Watch out: A small slice can keep a big block alive. Set thresholds for copying small pieces, and count shared blocks fairly when you report memory use.
Seen in Abseil: b6b62c72b4 2021-11-01 Adds a rebuild with completely filled nodes for hostile split and merge sequences that would exceed the maximum height. • 8a4e6b8cc9 2021-11-18 Destroys two levels at a time with special cases for leaves: up to 8% faster destruction. • c2ef703338 2022-02-14 Removes the older binary concatenation nodes; later commits simplify the iterator and reader that no longer need them. • efb035a597 2023-09-08 Removes an experimental ring-buffer representation that never replaced the tree.

### abseil-012 — Answer a read-only question by walking the structure instead of building a trimmed copy
Lens: algorithms · Source: Abseil
Principle: A test such as "ends with" can be answered by comparing from the end of the structure. Creating a temporary slice first touches reference counts and allocates nodes for a yes or no.
Why it is faster: Shared reference counts are written by every reader, so threads that only read still fight for the cache line. Comparing from the back also finds a mismatch near the end at once.
Applies elsewhere: Web / backend: Check a file extension or header value without substring objects. • Native / systems: Predicates on persistent or copy-on-write trees. • Audio / DSP / graphics: Peek at the tail of a sample chain without splitting it. • Embedded: Compare in a ring buffer with two spans rather than linearizing it.
Watch out: A suffix that differs only near its beginning now compares all later blocks first; the message states this trade.
Seen in Abseil: da428eb489 2026-11-20 Replaces the copy; previously a one-byte test on a 1 KB value took and released a shared reference and allocated a 32-byte node. • c3a9a8405a 2026-12-15 Skips subtrees that were already visited in memory accounting, which avoids exponential traversal when parts are shared many times. • 2890217b72 2023-08-14 Merges two map lookups of that accounting into one, about 25% faster.

### abseil-014 — Count across blocks by adding block sizes instead of stepping
Lens: algorithms · Source: Abseil · Also: CRoaring
Principle: To find the distance between two positions or to move by k in a chunked sequence, use the element count of each block and skip whole blocks. Only the first and the last block need position arithmetic.
Why it is faster: The number of steps falls from elements to blocks, dozens of times fewer. The general iterator interface hides the block sizes, so the container has to offer the operation itself.
Applies elsewhere: Web / backend: Offsets in paged lists or text ropes. • Native / systems: Skip lists and extent lists with counts per node. • Audio / DSP / graphics: Seek in a chunked recording by block lengths. • Embedded: Walk a linked list of flash records using record lengths.
Watch out: Counts per block must be maintained on every change. If random access is frequent, keep subtree totals too.
Seen in Abseil: bbf2ed7890 2022-10-17 Implements iterator subtraction in the B-tree; still linear, but in nodes instead of elements. • 24c32c7de2 2022-10-18 Uses it for range erase and count. • 4800ee2712 2025-03-11 Adds moving by k in the same way. • 21d7873fb7 2026-10-26 Shrinks a chunked queue by walking back from its end, so the cost follows the number of removed elements rather than the number kept. • Also seen in CRoaring (croaring-006): e0e57040ee 2026-11-03 Select by rank now passes over containers by their cardinality. On a Xeon it went from 146-170 ns to 123 ns, and on Apple the time stopped moving between 310 and 490 ns with code alignment. • bcb744030a 2025-10-01 Iterators gained skip forward and backward by container, which also removed a temporary allocation from paged range reads.

### abseil-017 — Link runs of equivalent waiters so a scan can jump over them
Lens: algorithms · Source: Abseil
Principle: In a queue whose entries have a condition and a priority, neighbours are often equal. Give each a skip pointer to the last entry of its run, and shorten the chains while walking as in union-find. A condition that is false for one is false for all.
Why it is faster: Scanning and ordered insertion cost the number of different groups rather than the number of threads. This happens while an internal lock is held, so shorter scans help everyone.
Applies elsewhere: Web / backend: Group subscribers by filter and evaluate each filter once. • Native / systems: Lock managers, timer lists with equal deadlines, run queues. • Audio / DSP / graphics: Skip runs of voices with the same silent state. • Embedded: Priority lists with a pointer to the last entry per level.
Watch out: Removing an entry must repair skip pointers that lead to it. The equivalence must cover everything the scan decides on; the priority was missing at first.
Seen in Abseil: c2e7548296 2017-09-19 Skip chains by condition and lock mode exist from the start. • 62ce712ecc 2021-01-08 Adds the priority to the equivalence, so that insertion past many waiters is no longer linear: 15.2 to 9.1 us with 64 threads and 61.5 to 10.1 us with 512. • 9a592abd7c 2023-09-15 Removes older shortcuts that the skip chains had made redundant; they cost more than they saved (3 to 14% in a benchmark).

### abseil-018 — Sample from a weighted list in constant time
Lens: algorithms · Source: Abseil
Principle: Split total probability into n equal buckets, so that each holds at most two outcomes: its own and one alias. To draw, choose a bucket uniformly and then one of the two by its stored threshold.
Why it is faster: Building takes linear time once. A draw is one index, one compare and one load, whatever the number of outcomes, instead of a binary search in cumulative sums with unpredictable branches.
Applies elsewhere: Web / backend: Weighted choice of back ends or experiment arms. • Native / systems: Workload generators, Monte Carlo, language-model sampling with fixed weights. • Audio / DSP / graphics: Weighted choice of samples or particles. • Embedded: Precompute the two arrays at build time and keep them in flash.
Watch out: Changing one weight means rebuilding. For weights that change often, a tree of sums is better. Handle rounding left-overs as shown, or a bucket stays undefined.
Seen in Abseil: e9324d926a 2019-06-21 The discrete distribution uses this method from the start.

### abseil-019 — Accept most samples with one compare by covering the shape with boxes
Lens: algorithms · Source: Abseil
Principle: Slice the area under a density into strips of equal area. A point that falls into the rectangular core of its strip is accepted at once; only the thin edge needs the exact function.
Why it is faster: More than 97% of draws need one random word, one table index, one multiply and one compare, and the exponential is evaluated only at the edges. One 64-bit word supplies both strip and position.
Applies elsewhere: Web / backend: Test a bounding box before exact geometry. • Native / systems: Simulation noise, stochastic rounding, exact predicates with a cheap filter. • Audio / DSP / graphics: Gaussian noise per sample or pixel. • Embedded: Two small tables in flash replace logarithm and square root.
Watch out: Reusing bits for strip and value introduces a small correlation that the source discusses. Check whether your statistics can tolerate it.
Seen in Abseil: e9324d926a 2019-06-21 The Gaussian distribution is built this way with precomputed strip tables; the source gives the 97% figure.

### abseil-020 — Leave extra bits in a match mask until someone asks for the second match
Lens: laziness · Source: Abseil
Principle: A byte-wise compare yields 0xFF per matching lane, while iterating needs one bit per lane. Do not clean the mask when it is created. The first match can be found with the dirty mask, so do the cleaning in the step that moves on to the next one.
Why it is faster: Most groups have no match or exactly one that is correct, so the cleaning instruction almost never needs to run. It is moved from every probe to a rare event.
Applies elsewhere: Web / backend: Validate or normalize a result list only when the consumer reads past the first row. • Native / systems: Carry-save counters, unnormalized big integers, dirty flags in general. • Audio / DSP / graphics: Keep a running phase unwrapped until its value is needed for a table lookup. • Embedded: Leave a filter accumulator unscaled until the output is written.
Watch out: The deferred step has to be idempotent, and every consumer of the raw value must tolerate the dirt.
Seen in Abseil: 039d70f69b 2023-08-04 Moves the masking into the iterator step on Arm: 4 to 8% faster find and insert. The message works out that it is neutral with two matches and up to one cycle slower per additional match.

### abseil-021 — Keep a borrowed view and create the owning copy only for temporaries
Lens: laziness · Source: Abseil
Principle: An argument wrapper that accepts both references and temporaries needs an owned string only for the temporary. Store a view always and fill the owned buffer only when there is something to own; whether the view points into its own buffer can be derived by comparing addresses.
Why it is faster: Most calls pass something that outlives the call, so construction becomes two register writes. Deriving the state saves a flag and the code that keeps it consistent when moving.
Applies elsewhere: Web / backend: Middleware that parses headers into views and copies only what it caches. • Native / systems: Path, key and message wrappers in storage engines. • Audio / DSP / graphics: Processing blocks in place when the caller gives up the buffer. • Embedded: Pass (pointer, length) pairs into the receive buffer.
Watch out: A view that outlives its source is the usual bug. Moves of a self-referencing object must rebase the view, which is easy to forget with small inline strings.
Seen in Abseil: e96d49687d 2020-11-05 Stops initializing members that are overwritten immediately afterwards: splitting becomes 0 to 30% faster depending on the use. • e9b9e38f67 2020-10-28 The same change in another export. • 5ea745c2ae 2024-07-23 Avoids a copy of the input when a string view is changed to upper or lower case. • 6b8ebb35c0 2024-07-30 Lets case conversion reuse the storage of a temporary argument.

### abseil-022 — Do expensive bookkeeping only when it can matter
Lens: laziness · Source: Abseil
Principle: Lock-order checking needs graph nodes only for locks that are ever held together. Look up or create the node when a second lock is taken, not at each acquisition.
Why it is faster: Most acquisitions happen with no other lock held. They no longer need the global graph lock, so debug builds stop being serialized by their own checker, and the graph stays small.
Applies elsewhere: Web / backend: Dependency tracking that starts only when a second signal is read. • Native / systems: Sanitizers, tracers, race detectors with a cheap common case. • Audio / DSP / graphics: Undo records created only for nodes that are really edited. • Embedded: Stack or heap checks only in tasks that use the feature.
Watch out: The rank gaps run out eventually, so the full renumbering must stay as a fallback.
Seen in Abseil: 8c4d532bce 2026-10-20 Skips the global lock when nothing else is held. • 0c6ee24d3a 2026-10-13 Leaves gaps of 2^32 between the ranks of the ordered graph, so inserting an edge usually moves a single node to the middle of a gap instead of renumbering many. • 59daf188bc 2024-03-04 Enlarges the pointer map of the graph.

### abseil-023 — Record "unchanged" instead of copying unmodified state
Lens: laziness · Source: Abseil
Principle: A save and restore of a large set of settings can skip each entry that still has its default. Note just that fact; on restoration, act only on entries that were modified in the meantime.
Why it is faster: Test frameworks and scoped overrides save everything but touch almost nothing. The cost becomes a flag check per entry instead of initialization, locking and a deep copy.
Applies elsewhere: Web / backend: Structural sharing for undo history; dirty flags in forms. • Native / systems: Copy-on-write checkpoints, incremental backup, scoped configuration. • Audio / DSP / graphics: Preset recall that touches only changed parameters. • Embedded: Save only altered settings to non-volatile memory.
Watch out: The default must be reproducible later. If it is computed from the environment, store it.
Seen in Abseil: 02b9d89743 2026-10-23 Applies this to the object that a test framework creates around each test.

### abseil-024 — Purge tombstones in place by relabelling states instead of allocating a new table
Lens: amortization · Source: Abseil
Principle: When a table is full of deleted markers rather than elements, rebuild it inside its own memory: turn every special byte to empty and every full byte to "pending", then walk the pending elements and put each at the first free place on its probe path, swapping with another pending element when needed.
Why it is faster: The rebuild needs no allocation and touches memory that is already cached. The relabelling runs a group at a time, and most elements turn out to be in their first group already and only need their tag written back. It pays while enough space is reclaimed to cover the walk.
Applies elsewhere: Web / backend: Long-lived caches with heavy churn: compaction in place keeps the resident size flat. • Native / systems: Slab free lists, file-system journals and log-structured buffers that mostly hold dead entries. • Audio / DSP / graphics: Per-frame object maps where a mid-frame allocation is not allowed. • Embedded: The only option when RAM cannot hold two tables at once.
Watch out: The whole purge happens inside one insert, so that insert is slow. Do not purge when little can be reclaimed, or the table will rehash again soon.
Seen in Abseil: 48cd2c3f35 2018-09-27 The original release already contains the group-wise relabelling and the swap loop. • 0ce3ca95fd 2021-07-21 Raises the in-place limit to 25/32 of capacity because the old limit resized too eagerly and left low load factors. The code comment tabulates a steady-state insert/erase benchmark: up to 190 rehashes instead of 13, with about the same operations per second and load factor up from 0.37 to 0.74.

### abseil-028 — Interpolate an expensive clock from a cheap counter
Lens: caching · Source: Abseil
Principle: Sample the system clock every couple of seconds together with the cycle counter. In between compute time as base plus elapsed cycles times a scaled rate. At each new sample choose the slope so that the error disappears gradually and time never jumps.
Why it is faster: A counter read and a multiply replace a system call. The rate is stored as fixed point, and the resampling limit in cycles is precomputed, so the fast path contains no division.
Applies elsewhere: Web / backend: Cache the date string and the time for a request batch. • Native / systems: Trace time stamps on systems with slow clock calls. • Audio / DSP / graphics: Derive sample-accurate time from a block's start time and the sample index. • Embedded: Extend a slow real-time clock with a fast free-running timer.
Watch out: Sleep, frequency changes and virtual machines break the linear model. Abseil itself now relies on the system clock by default, which is fast on most platforms.
Seen in Abseil: c2e7548296 2017-09-19 The initial version contains this piecewise linear clock with its sequence lock. • 6446142122 2021-01-13 Puts the clock state into one cache-aligned structure: the fields are written about every 10 microseconds and shared lines with unrelated data. • 502efe6d78 2019-09-25 Improves precision by correcting the cycle time earlier. • 8e45685002 2023-05-26 Turns the method off by default, since a cycle counter may be unsafe in some situations such as system sleep.

### abseil-029 — Cache a configuration decision at each call site and push updates
Lens: caching · Source: Abseil
Principle: For checks such as "is verbose logging on for this file", keep an atomic integer next to the check. It starts at the maximum, which forces the slow path once to register the site. When the configuration changes, a registry walks all sites and stores the new value.
Why it is faster: The disabled case is a relaxed load and a compare, although the rule behind it involves pattern matching on file names. The cost moves to the rare change.
Applies elsewhere: Web / backend: Feature flags pushed into module variables rather than looked up per request. • Native / systems: Trace points, probes, runtime-tunable options. • Audio / DSP / graphics: Debug overlays and meters that are off by default. • Embedded: Log level per module in a RAM byte.
Watch out: Registered sites must never be freed, and updates become visible only eventually.
Seen in Abseil: 7b6c17e378 2023-12-05 Introduces verbose logging in this form. A source comment states that inlining the check makes it about 3x faster at 1.5x the code size. • e306045215 2026-11-11 Shares one site per source file instead of one per call, and puts the level at offset zero for a shorter instruction. • 026e9fe024 2023-12-07 Removes work for messages that the compile-time minimum level rules out.

### abseil-030 — Do not invalidate a cache for a key that cannot exist
Lens: caching · Source: Abseil
Principle: A lookup that misses often refreshes its source in case it is stale. First reject keys that can never be valid, and after a refresh keep the new data even if this lookup still misses.
Why it is faster: A refresh is orders of magnitude dearer than a lookup. Without a filter, a few invalid keys such as null cause it again and again and also empty the cache for valid ones.
Applies elsewhere: Web / backend: Validate an ID's format before asking the database, and cache negative results briefly. • Native / systems: Symbolizers, page tables, DNS and file caches. • Audio / DSP / graphics: Check a note or sample index against its range before disk access. • Embedded: Check the address range before a slow external bus read.
Watch out: Unknown but plausible keys still trigger a reload each time. Limit the rate if they can come from outside.
Seen in Abseil: 3a49eb6837 2026-12-10 For symbol lookup by address: more than 10,000x lower latency for rejected addresses and about 2x for other unmapped ones, because the map is read once instead of twice.

### abseil-032 — Permute the tables, not the data
Lens: lookup-tables · Source: Abseil
Principle: If data must be byte-swapped before and after a table-driven transform, change which byte selects which table and rotate the table entries accordingly. The transform then works directly in native order.
Why it is faster: The swaps disappear from every round, while the changed tables cost nothing at run time.
Applies elsewhere: Web / backend: Prepare lookup tables for the byte order of typed arrays. • Native / systems: Table-driven ciphers, checksums, colour conversion. • Audio / DSP / graphics: Bake channel order into the conversion table. • Embedded: Saves swap instructions on small cores where each one counts.
Watch out: The tables are now tied to one byte order; the other one needs a second set or explicit swaps.
Seen in Abseil: b06e719ee9 2021-07-08 Rewrites the table-based cipher round of the random generator for little-endian layout: about 8% faster.

### abseil-033 — Pack a condition bit above a counter so one compare tests both
Lens: branching-fast-paths · Source: Abseil
Principle: When a hot path is allowed only if "counter > 0 and flag set", keep the flag as the bit just above the counter in the same field. The combined value is above the flag bit exactly when both conditions hold, so one unsigned comparison selects the fast path.
Why it is faster: Two loads and two branches become one load and one branch, and the remaining cases can be told apart in the slow path. Updates stay cheap because decrementing the counter does not disturb the flag while the counter is positive.
Applies elsewhere: Web / backend: Token bucket plus "circuit closed" bit in one integer. • Native / systems: Buffer space left plus "error seen" for a writer's fast path. • Audio / DSP / graphics: Voices left plus "graph unchanged" before the quick note-on path. • Embedded: Bytes left in a DMA buffer plus an enable bit in one register.
Watch out: The counter must not borrow from the flag. Test before decrementing, and write down the bit layout beside the comparisons that rely on it.
Seen in Abseil: b70ad84138 2024-03-26 Adds the combined `GrowthInfo` value so inserts can know whether deleted slots may exist. • 52715dbd30 2024-03-27 Puts it to use in the table. • 41136ed173 2024-03-27 Builds the fast insert path on it. • e1b5f812b8 2025-02-19 Keeps the value in a local and uses the narrowest test for each case: 1.78% to 6.19% fewer cycles for ordered bulk insertion.

### abseil-034 — Give the first round of a match loop its own branch hint
Lens: branching-fast-paths · Source: Abseil
Principle: A loop over candidates often has a very likely first round and a very unlikely second. Split it into a test for "any candidate" and a do-while whose repeat is marked unlikely, instead of one loop condition that carries an average.
Why it is faster: The compiler lays out the hit path as straight code and does not optimize for many rounds. Profile data attached to a single condition cannot express "95% enter, 1% repeat"; two conditions can.
Applies elsewhere: Web / backend: Retry loops: first attempt inline, further attempts in a cold function. • Native / systems: Hash chains, compare-and-swap loops, short reads. • Audio / DSP / graphics: Newton iterations that almost always converge in one step. • Embedded: On cores with static prediction, layout decides the cost directly.
Watch out: Wrong hints hurt. Use them where one outcome dominates in production, not where a benchmark happens to be uniform.
Seen in Abseil: d522178b54 2026-10-13 Applies the split to the find and insert loops. By default the compiler expected several rounds; the message says the split helps even with profile-guided builds.

### abseil-035 — Drop leading zero digits with a bit count and one shift
Lens: branching-fast-paths · Source: Abseil
Principle: When a number is prepared as a fixed-width word of digit values, the number of trailing zero bits in the word tells how many leading digits are zero. Shift them out and store the full word; only the returned length depends on the number of digits.
Why it is faster: A chain of comparisons by magnitude is hard to predict when lengths vary. A bit count and a shift take the same time for every length, and the store always writes eight bytes.
Applies elsewhere: Web / backend: Formatting ids and prices of mixed length. • Native / systems: Varint encoders: compute the length from the leading-zero count and write a full word. • Audio / DSP / graphics: Printing meter values without a branch per digit. • Embedded: Constant-time formatting helps to bound interrupt latency.
Watch out: The buffer needs room for the full-width store even when the number is short. Zero has to be handled separately because the bit count is undefined or maximal there.
Seen in Abseil: 197bac8574 2023-08-25 The 32-bit encoder treats 1 to 8 digits in one path with this shift and keeps a branch only for one-digit and nine-or-more-digit numbers. • d5a2cec006 2024-01-04 A different design computed the digit count first in order to write from the back and to size strings exactly. • e7858c7327 2024-03-26 Reverted that design pending a more thorough analysis, so the shift version is what remains.

### abseil-036 — Compare raw bytes first and normalize only when they differ
Lens: branching-fast-paths · Source: Abseil
Principle: In a comparison under some normalization, equal raw values are equal after normalization too. Test the raw values and run the normalization only for those that differ.
Why it is faster: In real text most compared bytes are already identical, so the common case is one compare. It also avoids loading the conversion table, which could be a cache miss.
Applies elsewhere: Web / backend: Unicode-normalized or locale-aware comparisons: try byte equality first. • Native / systems: Path comparison with separators or case folding, version strings. • Audio / DSP / graphics: Compare quantized parameters before running a tolerance test. • Embedded: Compare raw sensor codes before applying calibration.
Watch out: Only valid if the normalization is a pure function of the raw value. Floating point is the classic exception, since a NaN is not equal to itself. Measured for this catalogue on a Ryzen 9 7900X: when half of the letters differed in case it ran at 0.12x to 0.22x of normalizing every byte through a table.
Seen in Abseil: 6c8338c252 2023-10-30 Applies this to the case-insensitive compare and computes the case by arithmetic: `BM_MemcasematchMedium` improves by 13.77%, a search benchmark by 3.69%.

### abseil-037 — Copy a constant four bytes, advance by the real length
Lens: branching-fast-paths · Source: Abseil · Also: yyjson
Principle: When each input symbol expands to between one and four bytes, keep the expansions in a table of four-byte entries, always store four bytes, and move the output pointer by the true length.
Why it is faster: The branches on length and on character class disappear, and the copy is one store with a constant size. A few spare bytes at the end of the buffer let the last store run without a check.
Applies elsewhere: Web / backend: HTML, URL and JSON escaping of mostly plain text. • Native / systems: UTF-16 to UTF-8, base-85, and Huffman decoders that emit up to four symbols. • Audio / DSP / graphics: Run-length sprites: store a fixed block, advance by the run. • Embedded: SLIP or HDLC byte stuffing, one or two bytes per input byte.
Watch out: The spare bytes must exist in the allocation and must not remain in the final length. On long inputs check that the total length cannot overflow. For two literals such as true and false, select the padded word and compute the length arithmetically.
Seen in Abseil: ba5fd0979b 2024-09-23 Computes the sequences at compile time and uses a four-byte store for every character, with three slop bytes at the end: escaping gets up to 40% faster. • e3fb3acb86 2026-07-22 Simplifies the table into byte arrays so the code works for either byte order. • Also seen in yyjson (yyjson-033): e6a8caae2b 2020-10-08 write_bool and write_null store 8 bytes and advance by 5 - val and by 4; runs of zeros and indentation are written in 4-byte units. • 0a73d0add5 2022-04-25 Replaces struct literals with fixed-size copies from string constants, such as an 8-byte copy of "Infinity" and a 4-byte copy of "0.0". • 585678e11e 2026-10-07 Keeps 4-byte space copies as the likely indentation path when tab support is added.

### abseil-041 — Match the width of a field read to the last write and to the target CPU
Lens: cpu-microopt · Source: Abseil
Principle: A field packed into a 64-bit word can be read with a narrow load or by loading the word and masking. The narrow load saves an instruction, but if the word was just written in full it may wait for the store, and it prevents the compiler from sharing one wide load. Decide from the surrounding writes, for each architecture.
Why it is faster: Most CPUs forward a store to a load only when the load fits the store in supported ways, and a failed forward costs around a dozen cycles. Wide loads can be paired or reused for several fields. A masking step costs one cycle, which counts only when it sits on the critical path.
Applies elsewhere: Web / backend: Rarely visible in managed code, but typed-array views of different widths over one buffer show the same stall. • Native / systems: Packed headers, tagged pointers, page-table entries, device descriptors. • Audio / DSP / graphics: Writing a pixel as four bytes and reading it back as one 32-bit word. • Embedded: Peripheral registers often demand one access width anyway; keep one shadow word in RAM.
Watch out: This is a trade-off, as three commits in one month show. Measure the pure lookup and the insert-then-lookup pattern separately.
Seen in Abseil: d2d245bc1b 2026-10-05 Moves the seed to its own byte and reads it with a byte load, shortening the chain from header to hash by one cycle. • 98545a414e 2026-10-20 Restores shift extraction on non-x86 targets, because on AArch64 the byte loads blocked load-pair instructions and caused forwarding stalls. • 60f1731603 2026-10-22 Goes back to masking everywhere: it accepts one more cycle in find on some CPUs to remove the read-after-write hazard and shrink the code.

### abseil-045 — Do short byte tests in general registers when crossing to vectors is slow
Lens: cpu-microopt · Source: Abseil
Principle: Vector instructions are not free to enter: moving a value between general and vector registers costs several cycles on some cores. If the task is one test on 8 bytes and the result is needed as an integer, integer arithmetic can be faster.
Why it is faster: Latency decides for a lookup that usually ends in its first group; throughput does not. On Arm the transfer costs more than the few integer operations it would save, while on x86 it is cheap and the vector covers 16 bytes.
Applies elsewhere: Web / backend: In WebAssembly, extracting lanes per item can undo the gain of a vector compare. • Native / systems: Short string compares, varint decoding, tag tests. • Audio / DSP / graphics: Extracting one scalar per frame from a vector pipeline; keep the data in one domain. • Embedded: Same question with coprocessors: is the transfer longer than the work?
Watch out: The answer differs by architecture, and Abseil keeps two group types on Arm for that reason. Do not copy a choice from another CPU without a benchmark. Measured for this catalogue on a Ryzen 9 7900X: on this CPU the gain was 1.11x in a native build, and a baseline build ran at 0.85x to 0.91x of the vector test.
Seen in Abseil: 6481443560 2022-06-06 Switches Arm from 16-byte to 8-byte vectors for tag matching, because low latency matters more than throughput when probing ends in the first group: 3 to 8% faster. • 37770938fc 2023-08-30 Uses the integer version for the operations that do not follow a match on Arm: iteration about 8% and resize about 12.6% faster. • 883c9860ca 2025-04-10 Applies the same choice in the growth function: about 2 to 3.75% fewer cycles for tables above 8 elements. • 95505fbfba 2022-12-19 Reworks the leading-empty count on Arm, from 0.98 to 0.78 ns.

### abseil-047 — Seed each table from a thread-local counter and feed the seed to the hash itself
Lens: cpu-microopt · Source: Abseil
Principle: Randomizing each container protects against bad key patterns and against code that relies on order. A thread-local counter stepped by an odd constant, mixed with an address, is random enough, and it can be the hash function's initial state instead of a separate XOR afterwards.
Why it is faster: No atomic, lock, system call or multiply is needed. Using the seed as the initial state removes one operation from the critical path between the hash and the first probe. A constant initial value for the thread-local variable avoids an initialization check on each access.
Applies elsewhere: Web / backend: Per-process hash seeds against collision attacks need a real random source; this scheme is for spreading only. • Native / systems: Allocator bin or shard selection per thread. • Audio / DSP / graphics: Decorrelating noise between instances of the same effect. • Embedded: A counter plus a chip identifier is enough to stagger start-up timers.
Watch out: This is not a defence against an attacker who can observe order or timing. The seed's bits must also survive the first mixing step; the commit message warns about seeds whose high bits are all zero.
Seen in Abseil: 1c0abb0476 2025-03-10 Stores a seed in each table, next to the size, instead of deriving a salt from the array's address. • 52227846bb 2025-06-16 Passes the seed into the hash as its starting state and saves the XOR. • 0300f0d679 2026-06-25 Drops the multiplication from the seed generator. • f1bb983903 2026-06-25 Avoids the dynamic-initialization guard on the thread-local seed. • 4c8e3a528f 2026-12-11 Shifts the address by 12 so its page-level randomness lands in the low bits.

### abseil-048 — Return the small thing and let the caller rebuild the big one
Lens: cpu-microopt · Source: Abseil
Principle: A result struct with three or more words is returned through memory on common calling conventions. Return only what the caller cannot derive, at most two words, and construct the rich object at the call site when it is really needed.
Why it is faster: The callee does not write to memory, the caller does not reload, and unused parts are never computed. In a function called from many places, the smaller call sequence also saves code.
Applies elsewhere: Web / backend: Return an index or id rather than an allocated result object in hot managed code. • Native / systems: Error plus value in two registers instead of an out-parameter. • Audio / DSP / graphics: Return packed left and right samples in one vector register. • Embedded: Two return registers are free, a returned struct is a RAM copy.
Watch out: Public interfaces may promise more than the small value can give. Here the returned iterator is no longer steppable: `++` goes straight to the end.
Seen in Abseil: 5dfacb6c81 2026-07-06 Changes the internal find-or-insert to return a slot pointer and a flag; no control pointer has to be computed in inlined code and the result fits in registers. • 409bfabcc5 2026-09-25 Passes only the target offset to insert preparation instead of a two-field struct, for less register pressure.

### abseil-049 — Construct directly in the final state
Lens: cpu-microopt · Source: Abseil
Principle: A copy constructor that first zeroes the object and then assigns to it writes every byte twice. Initialize from the source in one step, and leave memory untouched if it will be overwritten completely.
Why it is faster: Compilers often cannot remove the first store because there is a branch or an opaque call between the two. Handles are copied so often that a pair of redundant stores is visible.
Applies elsewhere: Web / backend: Create objects with all fields in the literal, not by later assignment. • Native / systems: Copy constructors of handles, iterators and views. • Audio / DSP / graphics: Do not clear a buffer that the next step fills completely. • Embedded: Skip zeroing of receive buffers that the DMA overwrites.
Watch out: If sampling or debug state lives in the same words it must not be copied along; handle it explicitly.
Seen in Abseil: 9c6a50fdd8 2021-02-03 Removes the double store from the rope's copy constructor. • 513a6f9399 2024-02-01 Rewrites swap by hand because the compiler missed the simple form. • 25bc82d7ef 2021-04-13 Optimizes the move constructor in the same spirit.

### abseil-055 — Replace the division in "size for this load" by shifts that round up
Lens: cpu-microopt · Source: Abseil
Principle: To find the capacity that keeps n elements below a 7/8 load you would divide by 7. Any factor slightly above 8/7 is also valid, and 1 + 1/8 + 1/16 is one made of shifts. Take it, then round to the allocation unit.
Why it is faster: Shifts and adds take a cycle each. The small excess, 19/16 against 8/7, is mostly hidden by rounding to a block, and it guarantees that the result is large enough without a correction step.
Applies elsewhere: Web / backend: Sizing buffers for base64 or compression bounds with shifts plus slack. • Native / systems: Capacity planning in allocators and ring buffers. • Audio / DSP / graphics: Over-allocating a resampler output by a cheap upper bound. • Embedded: No divide unit needed.
Watch out: Prove "never too small" over the whole input range, including the smallest sizes where the truncated shifts are zero.
Seen in Abseil: c8d5854f0b 2025-04-07 Computes the reserve size without a division: a reserve of one element drops from 3.41 to 1.32 cycles, others change by about -3% to +2%, a no-op reserve gets one cycle slower. • 81770e1890 2026-12-14 Uses the 19/16 scaling for the new non-power-of-two capacities.

### abseil-056 — Split a number into decimal digits inside one register
Lens: cpu-microopt · Source: Abseil · Also: fmt
Principle: Divide an eight-digit value into two halves, then into four pairs, then into eight digits, keeping all parts in lanes of one 64-bit word. A multiply and a shift act as the division for every lane at once. Adding a constant turns the digits into text, and one 8-byte store writes them.
Why it is faster: Three rounds replace a chain of eight dependent divisions. There is no lookup table, so nothing can miss in the cache, and leading zeros disappear with one shift instead of a branch per length.
Applies elsewhere: Web / backend: JSON, CSV and log writers that print many integers. • Native / systems: Database text protocols, trace writers, metrics exporters. • Audio / DSP / graphics: On-screen counters or time codes generated per frame. • Embedded: The 4-digit version fits a 32-bit register and needs one multiply per lane set.
Watch out: The multiply constants are exact only in the stated ranges. A table can still win in a tight micro-benchmark where it always sits in L1, so measure inside a real program.
Seen in Abseil: 15d26cdd01 2023-05-19 Replaces the 200-byte pair table with a scalar version that builds 2, 4 or 8 digits together; the message says the table takes 3 to 4 cache lines and can stall when it is not in L1. • 8a1b239cce 2023-06-13 Removes the last user of the two-digit table in the same way. • 197bac8574 2023-08-25 Tunes the integer-to-text routines built on this step. • 24a5eb08e7 2025-12-28 Extends the scheme to 128-bit integers in chunks of 16 digits. • Also seen in fmt (fmt-078): 028a422eef 2026-11-16 Took over zmij, whose portable conversion uses these three steps, with SSE and NEON variants of the same arithmetic. • 67cb2dad37 2021-09-10 Wrote a date as three two-digit fields with one multiplication over a packed word. • 92614ecbf9 2021-09-13 Did the same for hours, minutes and seconds.

### abseil-057 — Detect overflow against a stored limit rather than by dividing
Lens: cpu-microopt · Source: Abseil
Principle: While parsing digits, `value * base` overflows exactly when the value is above `MAX / base`. Look that quotient up per base in a constant table, compare before multiplying, and compare again before adding.
Why it is faster: Two predictable compares per digit replace a division, or a wider type. The table is computed at compile time.
Applies elsewhere: Web / backend: Parsing ids and sizes in request handlers without big integers. • Native / systems: Checked multiplication in allocators: compare the count with `MAX / size` for constant sizes. • Audio / DSP / graphics: Clamping gain or length products before the multiply. • Embedded: No divide per digit on cores without a divider.
Watch out: For negative numbers accumulate downwards against the minimum, because the magnitude of the minimum does not fit the positive range. Measured for this catalogue on a Ryzen 9 7900X: on numbers of 1 to 5 digits it only tied with the division, 0.95x to 1.09x; longer numbers gained 1.1x to 1.25x.
Seen in Abseil: 48cd2c3f35 2018-09-27 The release already parses integers this way for bases 2 to 36, with separate tables for the maximum and the minimum of each type.

### abseil-058 — Replace a nearly linear integer table by a multiply and shift
Lens: cpu-microopt · Source: Abseil · Also: yyjson, fmt
Principle: Tables of `floor(n * constant)` can be computed as `(n * M) >> K` when the range is bounded. Search for M and K, and verify every entry with a small program.
Why it is faster: A multiply and a shift take a few cycles and no memory. A table costs cache space and may miss, and its index needs range checks.
Applies elsewhere: Web / backend: Calendar arithmetic such as days before a month. • Native / systems: Decimal digit counts from bit lengths, size-class indices in allocators. • Audio / DSP / graphics: MIDI note to octave, decibel steps to shift counts. • Embedded: Saves flash and works from registers.
Watch out: The shift must be arithmetic for negative inputs, rounding toward minus infinity. Record the valid range next to the formula. Measured for this catalogue on a Ryzen 9 7900X: with the table already in cache it gained nothing: 1.05x in a native build and 0.80x in a baseline build. It also replaces floating-point logarithms: (e * 315653) >> 20 is floor(e * log10(2)) for -1100..=1100.
Seen in Abseil: 535f22b4a0 2022-10-03 Drops a 1,302-byte table of binary exponents for powers of ten; the message contains the exhaustive check and notes that changing the constant makes tests fail. • Also seen in yyjson (yyjson-039): d3ed8e7c1b 2020-12-08 The reader finds the binary exponent of a cached power of ten with (exp10 * 217706 - 4128768) >> 16 and no longer needs an exponent table. • e6d49912d4 2024-08-10 The float writer derives the decimal exponent with a multiplication by 315653 and a shift by 20, with an added constant for irregular intervals. • Also seen in fmt (fmt-053): 791294d17b 2019-10-30 Replaced a double multiplication and `ceil` with a 32-bit fixed-point constant, which also made the code usable in constant expressions. • 5d8eb6a1a0 2022-02-08 Took smaller constants, `315653 >> 20` and `1741647 >> 19`, with documented exponent ranges.

### abseil-059 — Emit long decimal numbers nine digits at a time from a word array
Lens: cpu-microopt · Source: Abseil · Also: Folly, fmt
Principle: A big binary value can be printed by dividing an array of 32-bit words by one billion again and again, or for fractions by multiplying by ten and taking the integer overflow. Working with the largest power of ten that fits a word gives nine digits per pass.
Why it is faster: One pass over the array per nine digits instead of per digit is nine times less long division. The array lives on the stack and loses words as the value shrinks.
Applies elsewhere: Web / backend: Printing big integers and high-precision decimals. • Native / systems: Radix conversion in database numeric types. • Audio / DSP / graphics: Exact sample positions as text for very long sessions. • Embedded: On 8- or 16-bit cores use base 100 or 10000.
Watch out: Inner chunks need zero padding, the first one must not have it, and the value zero needs its own case. For 128-bit values, one or two divisions by 10^19 leave parts that 64-bit arithmetic can format.
Seen in Abseil: 044da8a29c 2019-04-08 The large-value path of `%f` stores the binary value in 32-bit words and produces decimal blocks of nine digits. • Also seen in Folly (folly-064): 89d0bba052 2022-10-27 Used base 10^19 chunks with at most two wide divisions. A first version (a2c9b6bd8) had been reverted. • Also seen in fmt (fmt-049): 7b4ef1c814 2026-07-19 Reduced 128-bit values by 10^19 at most twice; the message counts about 27 library division calls before and reports about 5x faster output on full-range values. • 028a422eef 2026-11-16 Took over zmij, whose exact fallback divides a big integer by 10^9 in place to get nine digits per pass.

### abseil-061 — Mix with one wide multiply and fold the halves together
Lens: cpu-microopt · Source: Abseil
Principle: To hash a word, XOR it into the state, multiply by a large odd constant to double width, and XOR the high half with the low half. All input bits influence both ends of the product, and the fold brings them together.
Why it is faster: One multiply and one XOR take four or five cycles. A chain of shifts and XORs with the same quality takes several times longer. The input can be combined before the multiply, so two words need one multiply.
Applies elsewhere: Web / backend: In-process hash maps with `BigInt`-free halves in WebAssembly. • Native / systems: Hash tables, Bloom filters, sharding. • Audio / DSP / graphics: Procedural noise from integer coordinates. • Embedded: A 32 x 32 to 64-bit multiply gives the same construction on small cores.
Watch out: Not collision-resistant against attackers, and a zero factor wipes out the other operand. Test aligned and sequential keys, which exposed weak constants here. Measured for this catalogue on a Ryzen 9 7900X: hashing an array of independent integers in a native build ran at 0.35x of shift-and-multiply mixers, which the compiler vectorised.
Seen in Abseil: 5d8fc91922 2020-11-23 Adopts a multiply-fold hash for inputs above 16 bytes on platforms with a native wide multiply. • 6cd1763d9f 2025-07-10 Mixes pointers once instead of twice after the constant had been improved. • bca1ec088c 2025-06-27 Changes the constant because aligned integers and pointers collided heavily. • 58e042da92 2021-07-02 Avoids the wide multiply on 64-bit Arm for its cost. • 0c6302fe42 2022-03-29 Goes back to the wide multiply there. • c353e2597f 2022-12-08 Also removes the separate Arm mixer for long inputs: it was slower on some Arm CPUs and lowered hash quality.

### abseil-062 — Add the length cheaply when the data itself is mixed well
Lens: cpu-microopt · Source: Abseil
Principle: The length must influence a hash so that concatenated fields cannot be confused. It is only supplementary information, so an addition into the state before or after the data is enough; it does not need its own multiply.
Why it is faster: One mixing step less on a serial chain is a direct latency gain for every string.
Applies elsewhere: Web / backend: Composite cache keys: length-prefix the fields rather than hashing separators. • Native / systems: Tuple and record hashing. • Audio / DSP / graphics: Hashing variable-size parameter blocks. • Embedded: Prefer one add over one more software multiply.
Watch out: Weak mixing relies on a strong step afterwards. The follow-up shows that keys whose entropy sits in few bytes can still collide; check probe lengths, not only cycles.
Seen in Abseil: 7bf6d7918f 2025-04-22 Replaces the full mix by an addition: 8.88 to 21.08% fewer cycles across string lengths from 3 to 257 bytes. • 6958cd79eb 2025-04-23 Uses a small constant in place of a global seed: slightly worse in micro-benchmarks, better in load tests, because the seed is seldom in a register. • fbb1d06795 2025-05-30 Moves the length into the initial state: a further 4.5 to 11.4%. • 4e5beaf3b8 2025-06-23 Fixes weak seeds by picking the length contribution from a table of random data, after long probe sequences showed up with 29-byte strings.

### abseil-063 — Finish with the instruction that already performs the reduction
Lens: cpu-microopt · Source: Abseil
Principle: After folding data to a 128-bit remainder, the classic final step uses more multiplications to reduce it. If the CPU has a checksum instruction for the same polynomial, two of its steps give the answer directly.
Why it is faster: The special instruction contains the reduction that would otherwise be emulated. Shorter final steps count for medium sizes, where they run once per call.
Applies elsewhere: Web / backend: Use the platform's digest function instead of a scripted final step. • Native / systems: Check whether a specialized instruction covers the end of a generic algorithm. • Audio / DSP / graphics: Horizontal-add or dot-product instructions at the end of a filter. • Embedded: Let the CRC peripheral finish what software folding began.
Watch out: It works only when polynomial and bit order match exactly.
Seen in Abseil: c4ff4d561c 2025-03-20 First shortens the reduction and uses constants in their natural order: about 2% on 2048-byte messages. • 99275763ac 2025-03-24 Then drops the reduction in favour of two checksum instructions: about another 2%. • d6fb29b653 2026-08-07 Uses the three-way XOR instruction on newer Arm cores: 2 to 6%.

### abseil-064 — Recognize the few divisors that occur in practice
Lens: cpu-microopt · Source: Abseil
Principle: A general wide division is slow, but callers mostly divide by one nanosecond, microsecond, millisecond or a whole number of seconds. Test for these and use plain 64-bit arithmetic; when the divisor is a constant at the call site, inlining makes the tests vanish.
Why it is faster: Division of 128-bit values takes tens of cycles or a loop, while a multiply and an add take a few. After inlining, the compiler removes the wrong branches and results that nobody uses.
Applies elsewhere: Web / backend: Format durations and money with constant scales. • Native / systems: Time arithmetic in schedulers, rate limiters, tracing. • Audio / DSP / graphics: Sample to time conversion for the usual rates. • Embedded: Avoid 64-bit software division in timer code.
Watch out: Check for overflow before the multiply and treat negative values with the exact rounding of the slow path. Measured for this catalogue on a Ryzen 9 7900X: with half of the divisors special and half arbitrary it ran at 0.50x to 0.55x of the wide division, and with none special at 0.83x.
Seen in Abseil: bde089f91c 2024-02-27 Makes this fast path inlinable. • 9bbbbd3b05 2024-02-27 Removes repeated comparisons from it. • 10cb35e459 2020-06-22 Selects the unit of a duration at compile time rather than at run time. • 2125e6444a 2018-08-01 Builds a duration from a floating-point number of seconds by splitting integer and fraction, about 4.5x faster. • 01f5f81f93 2020-06-15 Optimizes the 128-bit division for compilers without native support.

### abseil-065 — Place flag bits so that a combined test becomes one compare
Lens: cpu-microopt · Source: Abseil
Principle: To test "writer set, event clear, and not (waiters without a designated waker)", XOR the bits that should be set and then compare the masked value with a threshold. It works if the bits that must match are above the ones that form the exception.
Why it is faster: Two masks, two compares and an AND collapse to XOR, AND, compare. This is worthwhile in the few functions that run on every unlock.
Applies elsewhere: Web / backend: Permission or feature flags tested together. • Native / systems: Page flags, descriptor status words, packet header checks. • Audio / DSP / graphics: Voice state masks: "active and not releasing and not muted". • Embedded: Peripheral status words with several conditions.
Watch out: Write down the derivation and verify all bit combinations, in a static check or a debug assertion.
Seen in Abseil: 482ca0b9d6 2024-09-26 Shortens the test on the mutex release path by another AND and describes which bit order would remove more. • c2e7548296 2017-09-19 The initial version already has the combined comparison, with a proof in a comment and a debug check against the plain form.

### abseil-066 — Draw a bounded integer without a division on the common path
Lens: cpu-microopt · Source: Abseil
Principle: Multiply a random word by the range size and take the high half. The result is slightly uneven, and only values whose low half is below the range size can be affected, so compute the exact rejection limit by division only then. For a power of two take the low bits.
Why it is faster: One multiplication replaces one or two divisions. The probability of needing the division is range / 2^N, which is almost zero for usual ranges.
Applies elsewhere: Web / backend: Random choice and shuffles with `Math.imul`-style multiply on 32-bit words. • Native / systems: Sampling, load balancing, randomized algorithms. • Audio / DSP / graphics: Pick a grain or a variation index per event. • Embedded: Avoids software division on cores without a divider.
Watch out: Skipping the rejection gives a small bias. That is fine for jitter but not for statistics or games of chance. Measured for this catalogue on a Ryzen 9 7900X: for ranges near 0.7 times 2^64 it ran at 0.81x to 0.84x of the modulo version with rejection.
Seen in Abseil: e9324d926a 2019-06-21 Used for uniform integers since the first release, with a detailed derivation in the comments. • d5269a8b6d 2020-07-09 Fixes a rejection limit in the bit adapter that was far too strict for generators with an odd range: from about half of the values rejected to about one in a thousand.

### abseil-067 — Compile the slow paths once and describe each type with a small table of facts
Lens: compiler-build · Source: Abseil
Principle: Generic containers get a full copy of every function for each element type. Keep only the lookup in the per-type code and move growth, copying, clearing and destruction to shared functions that receive a table with slot size, alignment and a few callbacks.
Why it is faster: One shared function stays in the instruction cache where dozens of copies would each be cold, and binaries and build times shrink. The indirect calls add a few cycles to operations that already allocate or copy. Small tables can pay slightly more.
Applies elsewhere: Web / backend: Generic repositories or serializers: one interpreter over a type descriptor instead of generated code per type. • Native / systems: Runtime type tables for vectors, sorting and channels, as `qsort` does with an element size. • Audio / DSP / graphics: One mixer loop for the uncommon formats, driven by stride and a convert callback. • Embedded: Flash is the scarce resource: share everything outside the inner loop.
Watch out: Keep the hit path of lookups specialized. Benchmark the smallest sizes too, where the indirect call is a large share of the work.
Seen in Abseil: e5a7979d36 2022-11-28 Extracts type-independent code into common functions: large binaries shrink by about 0.5% with no significant change on critical ones, and 351 micro-benchmarks improve by 0.38% on average. • 6ab5b0aad8 2024-05-20 Makes insert preparation a single shared function, "a single hot function instead of many cold". • 3b23f75ec2 2025-02-18 Splits resizing into specialized routines and keeps only the necessary parts per type. • f3972e7cea 2025-04-26 Shares the copy constructor: about 20% fewer cycles for tables of 512 and 4096 integers, slower for single-element tables. • 980bfe77e1 2026-10-21 Merges two resize implementations; the shared source file's code shrinks by 1,047 bytes (5.0%).

### abseil-068 — Convert arguments to one canonical type before entering generic code
Lens: compiler-build · Source: Abseil · Also: fmt
Principle: Generic functions called with a string object, a C string and a view are compiled three times although they do the same thing. Convert at the thin inlined entry to the simplest equivalent type and call one instantiation.
Why it is faster: The heavy function exists once, so it is smaller in total and warmer in cache. The conversion also does shared work, such as finding the length and data pointer, a single time instead of in both hash and compare. A view or a word passes in registers.
Applies elsewhere: Web / backend: Normalize route or cache keys once at the edge instead of in every layer. • Native / systems: Lower `T*` containers to `void*` and enums to their integer type. • Audio / DSP / graphics: Convert any sample format to one internal format at the graph's input. • Embedded: One `(pointer, length)` function instead of overloads for each buffer type.
Watch out: The canonical type must hash and compare exactly as the original does. A custom equality on the original type makes the conversion wrong. Integer types of equal width and sign can share one instantiation in the same way.
Seen in Abseil: 5051209224 2026-10-12 Turns all string-like keys into views before the large lookup: no repeated small-string branches or `strlen`, one instantiation, and arguments in registers. • a1c1dc342c 2026-11-05 Does the same for pointer keys, so mutable, const and derived pointers share code. • d18a2dc066 2026-11-05 Shares the type-erased key hash between key types whose hash implementation is identical. • ec30956de5 2026-11-05 Lets tables with bytewise-movable slots of equal size share one policy table, for example int64 to int64 and enum to pointer. • Also seen in fmt (fmt-061): 5be9a8de3f 2014-06-21 Mapped `long` to `int` or `long long` according to its size, to reduce the number of argument types. • d11849bc0b 2020-07-19 Added an option to format all integers through the widest type and so reduce instantiations. • 8e3da9da2c 2024-08-30 Passed the bits per digit as a run-time parameter instead of a template argument.

### abseil-071 — Pick the mask type whose width has the instruction you want
Lens: compiler-build · Source: Abseil
Principle: A 16-lane compare yields 16 bits, but storing it in a 16-bit integer can cost extra conversions, and useful instructions such as "clear lowest set bit" exist only for 32 and 64 bits. Use the register-sized type and keep the high bits zero by construction.
Why it is faster: Narrow types make the compiler insert zero extensions and prevent single-instruction idioms. The loop is only a few instructions long, so one of them is a visible share.
Applies elsewhere: Web / backend: In JavaScript keep masks as 32-bit integers with `>>> 0` only at the end. • Native / systems: Loop counters and indices: a 32-bit unsigned index may force wrap handling on 64-bit targets. • Audio / DSP / graphics: Accumulate 8- or 16-bit samples in 32-bit registers. • Embedded: On a 32-bit core, 8-bit locals cost extra extension instructions.
Watch out: The best type changed twice as compilers changed. Keep a benchmark next to such choices and expect to revisit them.
Seen in Abseil: 9fb8a3886d 2023-10-12 First moved from 32 to 16 bits to remove a sign extension: hit checking up to 6% faster on Milan and 15% on Cascade Lake. • 83b229ada5 2026-01-09 Later moved to an unsigned 32-bit type to get the single-instruction form, with a small barrier against a needless zero extension. • e2809cfa39 2026-10-26 Restricts that barrier to the match loop, since elsewhere it added register copies and made functions look more expensive to the inliner.

### abseil-073 — Check that outlining a slow path does not cost the fast path
Lens: compiler-build · Source: Abseil
Principle: Moving rare code out of an inlined function helps when the call can be the last action. If the caller has work left afterwards, every use pays for a frame and saved registers. Decide from generated code, and reverse the decision when measurement disagrees.
Why it is faster: Inlined copies cost instruction-cache space at every use, while outlined code costs a call and spills. Which is worse depends on how often the path runs and whether the tail-call form is possible.
Applies elsewhere: Web / backend: Keep hot functions below the engine's inlining budget by moving error handling out. • Native / systems: Containers, loggers, buffered writers. • Audio / DSP / graphics: Per-sample code with rare re-initialization. • Embedded: Flash size often decides in favour of outlining.
Watch out: Profile-guided builds make these choices themselves; hand-made attributes matter mostly in builds without a profile.
Seen in Abseil: 4fd9a1ec50 2020-11-19 Simplifies the push fast path of the inline vector and moves growth out of line: a two-push benchmark goes from 4.3 to 2.8 ns and from 1129 to 175 bytes of code. • 5dd2407243 2021-04-30 Undoes an inlining change in the small-copy code of the rope type, because in the absence of profile data it was not inlined and could not be tail-called. • 800fc45dd3 2026-11-05 Moves copy construction and assignment out of line to stop duplicating reference-count code in callers. • b1dff2231c 2026-10-23 Moves number formatting helpers out of a header to shrink code and unwind tables.

### abseil-077 — Let inline assembly accept memory operands
Lens: compiler-build · Source: Abseil
Principle: When an instruction is wrapped in inline assembly, describe its operand as memory instead of a register holding an address. The compiler can then use its full addressing modes.
Why it is faster: A register constraint forces a separate add for each base plus offset, and a register to hold it. In code dense with prefetches this adds up in size and register pressure.
Applies elsewhere: Web / backend: Prefer engine or compiler intrinsics to hand-written snippets. • Native / systems: Wrappers for flush, prefetch, non-temporal load. • Audio / DSP / graphics: Vector load wrappers should take addresses, not precomputed pointers. • Embedded: Register access macros with offset addressing.
Watch out: Builtins are the better default: the compiler picks an instruction that the target supports.
Seen in Abseil: 0378614336 2023-10-18 Changes the constraint and shows both forms in disassembly. • a9c2ffe882 2026-11-05 Later replaces the assembly by the compiler's builtin, since the fixed instruction crashed old 64-bit CPUs that do not know it.

### abseil-078 — Do not emit clean-up for states that cannot occur
Lens: compiler-build · Source: Abseil
Principle: After an early return on error, the remaining code knows the result is good. Hold it in a wrapper whose clean-up handles only the value, and skip even this for trivial types.
Why it is faster: The compiler often cannot prove that the error part is empty once the object's address has escaped. It then emits the full destructor on every later exit path, in thousands of places.
Applies elsewhere: Web / backend: Avoid `try/finally` around code that owns nothing. • Native / systems: Move-only wrappers, scope guards, generated error propagation. • Audio / DSP / graphics: Trivial destructors for per-block temporaries. • Embedded: Statics without destructors save the exit table altogether.
Watch out: Suppressed destructors leak if an assumption is wrong. Run leak detection on all exit paths.
Seen in Abseil: 70e05adf34 2026-11-05 Introduces this for the assign-or-return macro to reduce code size. • f17e637540 2026-11-05 Rolled back on the same day. • 49b24d1ce7 2026-11-09 Landed again four days later. • 8c488c44d8 2023-11-08 Provides a wrapper for static objects that are never destroyed, which removes registration and exit-time work. • f3760b4d3b 2023-10-31 Drops the mutex destructor call in release builds.

### abseil-079 — Move instructions from the call site into the callee
Lens: compiler-build · Source: Abseil · Also: fmt
Principle: When a macro or helper is used in thousands of places, count the instructions per use. Encode constants in the function's name instead of passing them, pass scalars by value, compute lengths inside the callee, and return nothing that the caller already knows.
Why it is faster: Each argument costs an instruction at each site, and taking an address forces a register to the stack. These paths are cold, but their bytes sit next to hot code and take instruction cache.
Applies elsewhere: Web / backend: Short helper calls in generated or compiled templates reduce bundle size. • Native / systems: Assertions, logging, bounds-check failures, tracing. • Audio / DSP / graphics: Parameter checks in inlined kernels should call one cold function. • Embedded: Flash size: helper functions with fewer arguments pay off quickly.
Watch out: The callee gets larger or multiplies. The trade pays off only with many call sites; look at the disassembly of a typical one. Arguments that the callee never uses then skip the computation as well.
Seen in Abseil: e9a7eea615 2023-04-28 One constructor per severity saves one instruction at most logging sites. • 61cac1fabb 2023-05-01 Separate functions for literal and non-literal strings save another. • 3c367cd8c0 2026-11-10 Passes scalars and pointers by value instead of by reference. • a7f70f88c5 2026-11-20 Computes the length of literals at run time, so that not every length creates its own function. • fce9e66e20 2026-11-09 Lets out-of-line helpers return nothing, so the caller need not treat the result as an unknown reference. • 5d5153b661 2026-12-13 Passes the data pointer by value, so the message object no longer escapes. • Also seen in fmt (fmt-011): 75a2ea03a7 2014-09-25 Stopped storing the length for C strings, since a pointer is enough. • 918bb1ce8f 2018-09-08 Delayed argument conversions to the point of use; the message mentions less memory churn.

### abseil-080 — Identify a type by the address of a static object
Lens: compiler-build · Source: Abseil
Principle: Give each type one static byte and use its address as identity. Comparing types is then a pointer comparison.
Why it is faster: Language run-time type information may compare names as strings and adds data for every type. An address is known at link time and hashes like any pointer.
Applies elsewhere: Web / backend: Compare constructors or symbols, not class names. • Native / systems: Type-erased containers, event dispatch, dependency injection. • Audio / DSP / graphics: Node type checks in processing graphs. • Embedded: Works with run-time type information disabled.
Watch out: Separately loaded libraries can each contain a copy of the byte, giving one type two identities. Do not store the value or send it elsewhere.
Seen in Abseil: 7c5528251a 2025-04-02 Makes this internal helper available as a public function, recommended as a map key.

### abseil-081 — Filter hash table candidates with a dense array of 7-bit tags, a group at a time
Lens: simd · Source: Abseil · Also: Folly
Principle: Keep one byte of metadata per slot in its own array: either a special marker (empty, deleted) or 7 bits of the element's hash. A lookup compares a whole group of tags with the wanted tag in one step and touches the real slots only where a tag matches, and it stops at the first group that contains an empty tag.
Why it is faster: Sixteen tags fit in one vector register and 64 in a cache line, so one load answers "which of these slots can hold my key" and "can I stop". A wrong element passes the filter with chance 1/128, so nearly every key comparison is the right one. The price is one extra byte per slot and one extra cache line on the way to the slot.
Applies elsewhere: Web / backend: In-memory session, route or symbol maps with string keys, where a false key comparison costs a pointer chase. • Native / systems: Set-associative page caches, interning tables and flow tables: compare tags for a whole set at once. • Audio / DSP / graphics: Glyph, shader-variant or voice caches keyed by a wide descriptor; compare the short tag before the descriptor. • Embedded: On a core without vectors, compare 4 or 8 tags inside one machine word.
Watch out: The tag and the start position must come from different hash bits, otherwise every element in a crowded group has the same tag and the filter stops filtering. A weak hash that leaves 7 bits constant has the same effect. Measured for this catalogue on a Ryzen 9 7900X: at 85% load with only missing keys and tables that fit in cache, buckets of four with two choices were 2.8x to 5.2x faster. For tiny tables a linear scan may win, so measure them apart.
Seen in Abseil: 48cd2c3f35 2018-09-27 First release of the Swiss table in `raw_hash_set.h`: control bytes apart from slots, `H1` for the position, 7-bit `H2` for the tag, groups of 16 with SSE2 and 8 with plain integers. Its header comment works out that fewer than 1/8 false comparisons happen per find. • 81770e1890 2026-12-14 Takes the tag from the low 7 hash bits and the position from the high bits through a multiply, so both parts stay independent when capacities stop being powers of two. • Also seen in Folly (folly-076): 93d49bcf9a 2018-03-13 Introduced F14: 14-way chunks filtered with SIMD, 12 of 14 slots as the maximum load. `F14.md` gives an expected probe length of 1.04 for hits and 1.275 for misses, with a P99 of 4 for misses. • 19c316ae5a 2018-05-01 Ported the same tag filter to 64-bit ARM vectors.

### abseil-082 — Choose sentinel byte values so every state test is one instruction
Lens: simd · Source: Abseil
Principle: When a byte array encodes several states, pick the bit patterns from the tests you will run on it, not from an enum counter. Give all special states a shared sign bit, order them so a group of states is a single signed comparison, and use values that vector code can build without a memory load.
Why it is faster: A test that would need several compares joined with OR becomes one compare or a sign-bit extraction. Constants such as all-ones or the minimum value can be produced inside the register file. The trade-off is a fixed encoding that is hard to extend later.
Applies elsewhere: Web / backend: Job or row status columns scanned in bulk: put "live" states on one side of a threshold. • Native / systems: Allocator bitmaps and page-state bytes, where a scan asks for "free or reclaimable" in one compare. • Audio / DSP / graphics: Per-voice or per-tile state bytes; encode "silent or finished" as negative. • Embedded: Protocol state bytes where a sign test costs one instruction on any core.
Watch out: Signedness of `char` differs by compiler and flags; the header carries a workaround because one signed byte compare misbehaved when plain chars were unsigned. Use an explicitly signed 8-bit type.
Seen in Abseil: 48cd2c3f35 2018-09-27 The release fixes the four control states and guards each choice with a static assertion that names the reason: the top bit is shared for a cheap special test, the end marker is -1 so it needs no load, empty and deleted are both below it. • 0f35765048 2023-02-23 Uses the same bit layout on Arm to turn "special to empty, full to deleted" into a shift, a mask, an add and an OR on 8 bytes; `BM_DropDeletes` went from 73.4 us to 68.9 us (-6.22%).

### abseil-083 — Search eight bytes with integer arithmetic and accept rare false hits
Lens: simd · Source: Abseil
Principle: Finding the bytes equal to a value inside a word needs only XOR, subtract and AND. The shortest formula can flag an extra byte just above a true match; if the caller verifies every hit anyway, keep the short formula.
Why it is faster: Eight compares collapse into a few single-cycle operations with no branches. The exact formula needs more steps, and exactness has no value when a full key comparison follows. The false hits occur only when there is a real match, so an unsuccessful search never pays for them.
Applies elsewhere: Web / backend: Header-name or delimiter scans in JavaScript or Java without vector support. • Native / systems: Tag filters, small-string search and set-associative caches on any 64-bit integer unit. • Audio / DSP / graphics: Finding active cells in packed 8-bit masks inside a compute shader with 32-bit integers. • Embedded: The 32-bit form works on small cores: four bytes per step.
Watch out: Byte order matters. On a big-endian machine load the word little-endian or the lowest set bit is not the first byte.
Seen in Abseil: 48cd2c3f35 2018-09-27 The portable group uses this formula with a comment listing the caveats: false positives only next to a real match, never on empty, deleted or end markers. • 2812af9184 2024-01-31 Moves the "keep one bit per byte" masking out of the iteration step for the portable group, because the formula already leaves only top bits.

### abseil-084 — Change letter case with one range check and an XOR so compilers can vectorize it
Lens: simd · Source: Abseil
Principle: Upper and lower case differ in one bit. Subtract an offset that moves the 26 letters to the bottom of the signed byte range, do a single signed compare, and XOR the case bit where it is true.
Why it is faster: One compare in place of two, no table load, no branch: the loop body maps directly to byte vectors. The signed form matters because several vector instruction sets have only signed byte compares.
Applies elsewhere: Web / backend: Case-insensitive header names and slugs. • Native / systems: Tokenizers and identifier folding in databases. • Audio / DSP / graphics: Any "add an offset if in range" kernel, such as colour keying or note transposition within limits. • Embedded: The same expression is branch-free on scalar cores and needs no 256-byte table.
Watch out: Correct for ASCII only. The short-input path is deliberately written differently, because a vectorized loop with its set-up costs more than it saves on a few bytes. Measured for this catalogue on a Ryzen 9 7900X: on strings of 8 bytes it ran at 0.54x to 0.59x of the table; on long input it tied with a plain range comparison in native builds.
Seen in Abseil: ac8afe6c78 2023-03-13 First replaces the per-byte table lookup by vectorizable arithmetic. • a6d9a9cdda 2023-10-23 Improves the arithmetic form. • cee0d5b4c3 2023-12-14 Handwritten word-at-a-time version. • a7e3dafd03 2023-12-14 Rolled that version back because of a bug report; it was landed again in the following week. • d073d80e90 2024-02-20 Removes the handwritten word code: the plain loop with the single signed compare is enough for the compiler. • e4c00cc67a 2024-03-20 Splits short (under 16 bytes) and long inputs so that vectorization is decided for each.

### abseil-085 — Use the checksum instruction as a cheap mixer and break its linearity
Lens: simd · Source: Abseil
Principle: The hardware CRC step takes a word per cycle and spreads its bits well. Run two chains with different input order, then combine them with a multiply, because CRC alone is linear and two related chains can cancel each other out.
Why it is faster: The instruction has a latency of two or three cycles and can include the memory load. It needs few registers and little code, which matters when the hash is inlined at each lookup.
Applies elsewhere: Web / backend: Native add-ons for hashing routing keys. • Native / systems: Flow hashing in packet processing. • Audio / DSP / graphics: Content hashes for caching blocks within one process. • Embedded: Many microcontrollers have a CRC unit that is idle most of the time.
Watch out: Linear hashes fail in subtle ways: XOR-combined fields, nested sharding and salted variants become correlated. Use them only where one consumer is known. Measured for this catalogue on a Ryzen 9 7900X: when each hash fed the next it ran at 0.92x of two wide multiplies; independent hashes gave 0.72x to 1.35x depending on the build.
Seen in Abseil: 60b607be5b 2025-12-31 Introduces the version for up to 32 bytes: over 100 bytes less code per inlined instance, 25 fewer instructions and two registers fewer. • 92b4141fef 2026-02-10 Combines a CRC with a rotated copy for integers and searched all 64 rotations for the best one. • 2b33d7ccab 2026-02-24 Replaces the rotation by a multiplication by 3: rotation is linear too, so the two CRCs were dependent. • 63d9ebdd31 2026-12-14 Gives the stand-alone hash a non-linear combiner, since hashes with different salts differed only by a constant; the table's internal hash stays as it was to avoid up to 14% slower lookups.

### abseil-086 — Hash long inputs with cipher rounds in independent lanes
Lens: simd · Source: Abseil
Principle: One AES round mixes 16 bytes thoroughly in a single instruction. Keep four 128-bit states, feed each its own 16 bytes per 64-byte block, and combine them at the end. Handle the tail with overlapping loads instead of a loop.
Why it is faster: The four chains have no dependency on each other, so the round's latency is hidden and throughput is limited by loads. A scalar multiply handles at most 16 bytes.
Applies elsewhere: Web / backend: ETag or cache-key computation in native modules. • Native / systems: Deduplication, block caches, string interning. • Audio / DSP / graphics: Fingerprints for textures or audio blocks. • Embedded: Chips with an AES engine can use it for checks when it is idle.
Watch out: This is not a cryptographic hash. Encrypt and decrypt rounds are mixed on purpose so that swapped or rotated blocks do not collide.
Seen in Abseil: f33b7c07d7 2025-11-24 Uses it for 33 to 64 bytes: 3.65% fewer cycles in a mix of real string sizes. • 4bd9ee20a2 2025-12-10 Extends it to longer inputs: 8.77% fewer cycles in that mix, and 8 cycles saved for 128 bytes. • 0783addf46 2026-01-30 Ports it to Arm: 19.82% fewer cycles hot, 10.88% cold. • 742e99ce1a 2026-02-05 Adapts the order of XOR and round to the Arm instruction instead of imitating x86: another 6.11%. • 3e59efa2ad 2024-02-07 Earlier scalar step in the same direction: four states instead of two shorten the loop from 9 to 8 cycles.

### abseil-087 — Hash arrays of plain values as one block of bytes
Lens: simd · Source: Abseil
Principle: If equality of a type is the same as equality of its bytes, an array of such values can be hashed as a single byte range, and a segmented sequence can be fed in fixed-size pieces that give the same result as the flat one.
Why it is faster: One bulk operation replaces a combine step per element with its serial multiply. It is allowed only for types without padding or alternative encodings of equal values.
Applies elsewhere: Web / backend: Hash typed arrays by their buffers. • Native / systems: Keys made of packed integers; structs with explicit reserved fields. • Audio / DSP / graphics: Compare or hash parameter blocks as bytes. • Embedded: One checksum call over a packed record.
Watch out: Floating point fails the condition because of signed zeros and NaN, and so does every struct with padding.
Seen in Abseil: 48cd2c3f35 2018-09-27 The release has the trait and hashes contiguous ranges of such types as bytes; segmented strings go through a combiner with fixed-size pieces. • b92128a4bd 2024-10-14 Corrects 128-bit integers, whose high bits could be ignored, and gives library and built-in types the same hash.

### abseil-088 — Clone the first bytes of a circular array after its end so block loads never wrap
Lens: memory-layout · Source: Abseil
Principle: A block load that starts near the end of a circular array would have to be split. Store a copy of the first GROUP-1 entries after the end and keep both copies in step on every write; every read is then one plain unaligned load.
Why it is faster: Reads far outnumber writes in a lookup structure, so one extra store per write removes a branch or a second load plus a merge from every probe. The cost is a few bytes per array and the duty to update the clone.
Applies elsewhere: Web / backend: Ring buffers of log or metric records that are parsed in fixed windows. • Native / systems: Circular queues read by vector code; page-table mirroring is the same idea at page scale. • Audio / DSP / graphics: Delay lines: keep a copy of the head so an interpolation or filter window reads contiguous samples. • Embedded: A UART ring buffer with a mirrored head lets the parser read whole frames with no wrap test.
Watch out: The unconditional second store must be harmless for entries without a clone, and tables smaller than one group need a different rule because every entry is mirrored. Measured for this catalogue on a Ryzen 9 7900X: with one new element per 16-element window read, two linear runs were 1.8x faster, 7.0 against 3.8 to 4.0 ns.
Seen in Abseil: 48cd2c3f35 2018-09-27 The control array ends with a sentinel and a copy of its first bytes, so a group load at any start position is valid. • dd142e7776 2026-10-16 Replaces the bitmask expression for the mirror index with a compare and conditional move, because the mask form needed a 10-byte immediate and two bit-field instructions on x86-64. • ad93c34aea 2026-10-20 Selects the base pointer instead of the index, so the mirrored address no longer depends on the index; the insert slow path loses its stack spill.

### abseil-089 — Let tiny tables fill completely and cap only large ones
Lens: memory-layout · Source: Abseil
Principle: The load-factor limit exists to keep probe sequences short. A table of a few groups has a short bound anyway, so let it fill up to all slots but one, and apply the 7/8 limit only above that.
Why it is faster: Probes in a small table are limited by its total size, and its tags sit in one or two cache lines. Filling it fully delays the next allocation and packs the elements more densely. Large tables still need the slack because full groups chain.
Applies elsewhere: Web / backend: Per-tenant or per-connection maps where thousands of small tables add up. • Native / systems: Small in-kernel or in-allocator tables where one more doubling costs a page. • Audio / DSP / graphics: Uniform and material tables with a known small count. • Embedded: Fixed-size tables: use every slot except the one that ends searches.
Watch out: Unsuccessful searches in a nearly full table visit every group. If misses dominate, keep some slack even in small tables.
Seen in Abseil: 48cd2c3f35 2018-09-27 The first version already treats tables smaller than one probing group as having a maximum load of 1. • 67ef70430f 2026-07-31 Extends the full-load range from two groups to four: more probing, but bounded to 4 groups whose tags fit in two cache lines. • 2c83d70128 2025-08-20 Tried a lower limit (27/32) for large tables. • 5bd1257b98 2025-11-05 Rolled that back to 28/32: no visible improvement and a possible regression in production.

### abseil-090 — Keep the low part of a counter inline and visit the rest once every 128 steps
Lens: memory-layout · Source: Abseil
Principle: A hot counter does not need all its bits in the hot word. Store a small part inline and the remainder in units of 128 in a colder place, and move one unit between them when the inline part runs out. Refill to the middle, not to the end, so alternating up and down does not bounce between the two.
Why it is faster: Header bits are valuable because they share the first cache line with the pointer. With 8 inline bits the cold word is touched at most once per 128 net steps, and small tables never need it. The hysteresis removes the pathological case at the boundary.
Applies elsewhere: Web / backend: Per-object quotas: keep a local allowance and settle with the shared counter in batches. • Native / systems: Reference counts split into inline and overflow parts, as in some object runtimes. • Audio / DSP / graphics: Sample counters with a small phase in the hot struct and the long position elsewhere. • Embedded: A software-extended timer: 8 or 16 bits in the fast interrupt, carry handled rarely.
Watch out: Anyone who reads the full value must combine both parts, so exact reads get slower. Without the overlap a workload that sits on the boundary touches the cold word every time.
Seen in Abseil: c321b9b7a2 2026-06-05 Keeps one byte of growth information for tables up to 127 slots and treats it as a cache of a larger counter otherwise, so the hot path always touches one byte and falls into the slow path once in 128 inserts. • 09eef80522 2026-12-10 Splits the size into an inline low part and a 32-bit high part in the backing array, with one overlapping bit as hysteresis and `empty()` decided inline. • c1a7cf5ee6 2026-12-16 Widens the inline part to 8 bits so tables up to 255 slots have no overflow word.

### abseil-092 — Move whole elements with a block copy when the type allows it
Lens: memory-layout · Source: Abseil · Also: Folly
Principle: Moving an element to new memory is usually "construct a copy, destroy the original". For most types this equals copying the bytes and forgetting the source. Detect such types at compile time, and use fixed-size copies for the common widths.
Why it is faster: A move plus a destructor per element becomes one or two register moves, or a single block copy for a range. Representing "bytewise movable" as a null callback removes the indirect call too. A copy with a compile-time size avoids the general copy routine.
Applies elsewhere: Web / backend: Structured-clone or buffer transfer instead of field-by-field copies. • Native / systems: Growing vectors of strings or smart pointers; `realloc` for types that allow it. • Audio / DSP / graphics: Compacting voice or particle arrays. • Embedded: DMA can move the elements.
Watch out: Types that store their own address or are registered elsewhere by address must not be moved this way. Rely on a compiler trait or an explicit opt-in, never on a guess.
Seen in Abseil: f8e0ff7f33 2022-10-03 Uses trivial relocation for transfers in hash tables and B-trees. • 5ae23ed130 2023-09-12 Declares node-based tables bytewise movable as well, since their slots are pointers. • 3e8ae7e8ca 2026-12-11 Marks relocatable slots by a null transfer function and instantiates the rehash loop for 4, 8, 16, 24 and 32 bytes, so each slot moves with a fixed-size copy. • 7bd9ff910d 2024-03-03 Applies relocation to erase in the inline vector. • Also seen in Folly (folly-092): 27494a2039 2012-06-02 `FBVector.h` in the initial import relocated types that carry an `IsRelocatable` mark. • 8dd82d48dd 2012-12-07 Rewrote `fbvector` to be standard-conforming while keeping its optimisations. • 8063649a1a 2016-03-29 Removed internal checks that had made `insert` slower than in the standard vector.

### abseil-095 — Size the inline buffer to fill the bytes that exist anyway
Lens: memory-layout · Source: Abseil
Principle: A small-buffer container shares its storage between inline elements and a pointer with a capacity. If the pointer form needs 16 bytes, inline room for a single byte wastes 15. Raise the inline count to what fits without making the object larger.
Why it is faster: More instances stay off the heap at no cost. In the other direction, a generous fixed default makes every object large: choose it so that the whole object fits a cache line.
Applies elsewhere: Web / backend: Per-request small lists with an inline-first layout in native add-ons. • Native / systems: Small-vector types for operands, attributes, path components. • Audio / DSP / graphics: Voice or polygon lists with a typical small count. • Embedded: Static buffers sized to the alignment gap.
Watch out: Growing the inline capacity changes when elements move, so pointer stability may differ from what callers assumed.
Seen in Abseil: 66bfca85c8 2022-11-09 Raises the inline capacity automatically whenever the class size does not change. • 688a56ef1c 2026-10-28 Goes the other way for fixed arrays: the default inline storage drops from 256 to 48 bytes so that the object fits one 64-byte line, because the old default wasted memory inside heap objects.

### abseil-096 — Build a queue from linked blocks whose size grows to a limit
Lens: memory-layout · Source: Abseil
Principle: For first-in first-out use, link blocks and let each new block be larger than the last up to a cap. Push writes at the tail, pop reads at the head and frees a block when it is empty. Elements never move.
Why it is faster: Few allocations for long queues and little waste for short ones. In contrast to a ring buffer there is no copy on growth. Leaving out random access and pop from the back allows two-pointer iterators and 40 bytes of metadata.
Applies elsewhere: Web / backend: Message and job queues with bursts. • Native / systems: Pending write lists, work queues of a scheduler. • Audio / DSP / graphics: Event queues between control and audio threads, with blocks recycled from a pool. • Embedded: Block pools with a fixed maximum, no copying in interrupt context.
Watch out: When a queue hovers at a block boundary it frees and allocates blocks repeatedly; keep one spare block if that shows up. Measured for this catalogue on a Ryzen 9 7900X: for 100 elements of 8 bytes it ran at 0.70x of the doubling ring buffer.
Seen in Abseil: 7599e36e7c 2026-01-01 Adds the container with exponentially growing blocks and lists when it is and is not a good choice. • 52d40e2388 2026-10-09 Computes a block's limit on demand rather than caching it in each iterator: 56 bytes of metadata become 40. • 6cb38b5b3d 2026-11-10 Halves the maximum block size to limit waste in the last block. • fe68d26541 2026-11-10 Grows blocks by 1.5 instead of 2.

### abseil-097 — Compute the checksum in the same pass that copies the data
Lens: memory-layout · Source: Abseil
Principle: Copying a buffer and checksumming it reads the same bytes twice. Do both in one loop so each cache line is loaded once, and choose fewer parallel streams than for the checksum alone, because loads and stores already fill the machine.
Why it is faster: For data outside the cache the second pass costs as much as the first. One pass also closes the gap in which data could change between copy and check.
Applies elsewhere: Web / backend: Hash an upload while it is written to disk. • Native / systems: Storage engines and network stacks: copy, checksum, encrypt in one pass. • Audio / DSP / graphics: Apply gain and measure peak level in one loop. • Embedded: DMA controllers with a built-in CRC do both for free.
Watch out: Store after the block has been consumed. The source notes that 16-byte stores in between can stall later loads whose address matches in the lowest 12 bits.
Seen in Abseil: 592c00ff5a 2026-09-09 Integrates copying into the checksum loop, in lockstep with the streams; rolled forward after a first version read out of bounds on CPUs without AVX. • c92db17eb8 2026-08-15 The rollback of that first version. • e8e992d6f6 2026-10-07 Limits the number of streams while copying: +7% on Skylake, about +18% on Milan and +19% on Genoa. • d92cf75cac 2026-11-10 Tunes the counts per store type and vector width. • 80264aff67 2026-11-16 Copies short heads and tails with fixed-size inline moves: 1 to 5% in most configurations, 10 to 15% where the function thereby became a leaf.

### abseil-099 — Split a wide field to get rid of tail padding
Lens: memory-layout · Source: Abseil
Principle: A struct of one 8-byte and one 4-byte field takes 16 bytes because of alignment. Store the wide field as two 4-byte halves: the struct then has 4-byte alignment and takes 12 bytes, and enclosing types can use the space.
Why it is faster: A quarter less memory in arrays means a quarter less cache traffic. Loading two halves at adjacent addresses compiles into one 8-byte load on common CPUs.
Applies elsewhere: Web / backend: Split arrays by field width rather than storing records of mixed size. • Native / systems: Large tables of small records, on-disk formats, queues of time stamps. • Audio / DSP / graphics: Event structures: fit two per cache line. • Embedded: Order fields by size, and pack only when access stays cheap.
Watch out: Fields that cross a cache line cost more on some CPUs, and atomics need natural alignment. Changing the size breaks binary interfaces.
Seen in Abseil: 7005fede1e 2023-02-02 Introduces it: vectors of durations use 25% less memory, and an optional duration takes 16 instead of 24 bytes. • bce5bec551 2023-04-14 Lands it again two months later after a withdrawal. • 6a73e7775f 2026-11-04 Replaces an 8-byte type-name pointer per flag by a 5-bit index into a shared table: 96 to 88 bytes for scalar flags. • 099475df86 2026-11-10 Stores a 16-bit file number in existing padding instead of a file-name pointer.

### abseil-101 — Store the common result inside the pointer word
Lens: memory-layout · Source: Abseil
Principle: A result type that is usually "OK" or a bare code fits into one word: set the lowest bit for an inline code and leave it clear for a pointer to a heap object with details. Choose the polarity so that the pointer form needs no adjustment.
Why it is faster: Success needs neither allocation nor memory access, and copying and destroying it check a single bit. With an untouched pointer, reads through it need no extra subtraction, while inline constants are folded by the compiler anyway.
Applies elsewhere: Web / backend: Return shared frozen constants for common outcomes. • Native / systems: Error types, optional handles, small integers in dynamic languages. • Audio / DSP / graphics: Voice handles with a generation and flags in one word. • Embedded: Use unused address bits only where the memory map guarantees them.
Watch out: Needs guaranteed alignment. Hardware or tools that use address bits themselves can conflict.
Seen in Abseil: 5c9f72faad 2023-09-05 Inverts the marker bit, so that conversion between word and pointer costs no instruction. • 243b7d386a 2023-09-17 Moves the shared logic to the heap object, as a preparation for passing the type in a register. • 9c2582eaee 2023-10-05 Marks the type as trivially passable, so parameters and results travel in registers. • 4fd9a1ec50 2020-11-19 Builds the heap object with its fields directly rather than assigning after default construction: copying a deep error is around 20% faster.

### abseil-103 — Replace a pointer to common metadata by a small index
Lens: memory-layout · Source: Abseil
Principle: If most objects refer to one of a few dozen strings, store an index of some bits into a shared table. Keep the rare others reachable by a slower route, for example behind the object's name in the same string.
Why it is faster: A pointer costs eight bytes and, in position-independent programs, a relocation at load time that also dirties the page. Bits often fit into existing padding and so cost nothing.
Applies elsewhere: Web / backend: Enumerate frequent strings in large JSON-like stores. • Native / systems: Object headers, symbol tables, columnar dictionaries. • Audio / DSP / graphics: Instrument or material index instead of a reference. • Embedded: Error codes with a string table in flash.
Watch out: The slow route must really be cold. Reserve one index for "other", and check at compile time that the bits suffice.
Seen in Abseil: 6a73e7775f 2026-11-04 Encodes the 30 most common type names in five bits: a scalar flag shrinks from 96 to 88 bytes and loses a relocation. • 099475df86 2026-11-10 Stores a 16-bit file number instead of a pointer to the file name. • 79e0dc1151 2020-03-26 Places the value right after the header and computes its offset instead of storing a pointer. • 12bc53e031 2019-12-12 Allocates callback data only for the few flags that have one.

### abseil-105 — Double small arrays, grow large ones by a quarter
Lens: allocation · Source: Abseil
Principle: Doubling keeps reallocation rare, but the last doubling leaves up to half of a big array unused. Use a factor of two below a size threshold, where slack is cheap and churn is visible, and about 1.25 above it.
Why it is faster: Growth stays geometric, so inserts remain amortized constant time. The extra copies happen only at sizes where the array is long-lived and its memory matters more than the copying.
Applies elsewhere: Web / backend: Response buffers: double up to a few kilobytes, then grow gently. • Native / systems: Arena chunks, log segments, index pages. • Audio / DSP / graphics: Event and vertex buffers whose peak size is near the usual size. • Embedded: With tight RAM, a factor of 1.25 at the top can be the difference between fitting and failing.
Watch out: A smaller factor means more rebuilds. Measure insert-heavy loads, and still reserve up front when the size is known. Measured for this catalogue on a Ryzen 9 7900X: appending without reserving ran at 0.5x to 0.8x of plain doubling, so it trades time for memory.
Seen in Abseil: 09cf829350 2026-12-17 Tables below 511 slots double to avoid rehash churn on small short-lived tables; larger ones grow by about 1.25 to save backing memory. • fe68d26541 2026-11-10 Reduces the block growth factor of the chunked queue from 2 to 1.5. • 2faed9dd2a 2021-03-31 Growth of the Cord ring for owned buffers goes from 2 to 1.5, and a copy of a shared ring no longer doubles, after a test showed runaway growth.

### abseil-107 — Take worst-case scratch space from the stack in size steps
Lens: allocation · Source: Abseil
Principle: If scratch memory has a known maximum but usually needs little, round the request up to one of a few constant sizes and call a non-inlined function for that size, which holds the array in its own frame and passes it to a callback.
Why it is faster: No heap call, no failure path, and the frame is only as large as this input needs. Constant frame sizes are cheaper and safer than variable-length arrays.
Applies elsewhere: Web / backend: Request-scoped scratch in native add-ons; pooled buffers in managed code. • Native / systems: Big-number and path-handling code with a hard upper bound. • Audio / DSP / graphics: Per-block work areas in an audio callback, where heap calls are not allowed. • Embedded: Bounded stack use can be verified statically.
Watch out: Keep the per-size functions out of line. If they are inlined together, the caller reserves the sum or maximum of all sizes on every call.
Seen in Abseil: 044da8a29c 2019-04-08 Formats `%f` for every input itself; it evaluates the need at run time, takes stack space to match, and removes the fallback to the C library along with all allocations on that path. • 9391635247 2026-01-06 Extends the approach to scientific notation. • 354d4d9d13 2026-04-09 And to `%g`.

### abseil-112 — Skip the atomic decrement when you are the only owner
Lens: concurrency · Source: Abseil · Also: Folly
Principle: If a reference count reads one, no other thread can hold a reference, so nobody can change it. The owner may free the object after a plain load and does not need an atomic read-modify-write.
Why it is faster: A load with acquire ordering is an ordinary load on common CPUs, while the atomic subtract takes around twenty cycles and needs the cache line exclusively. Where shared nodes are the norm the check is a wasted branch, so offer both variants and choose at the call site.
Applies elsewhere: Web / backend: Copy-on-write containers: a count of one means write in place. • Native / systems: Smart pointers, file handles, packet buffers. • Audio / DSP / graphics: Pass a buffer on in place if the next node is the only consumer. • Embedded: On cores that emulate atomics by masking interrupts, the saved operation counts double.
Watch out: The shortcut needs acquire ordering on the load so that writes made by former owners are visible before destruction. The shortcut is invalid if weak references can revive the object while the count is one.
Seen in Abseil: 189d55a57f 2021-08-18 Turns the count into count plus flag bits: the extra mask adds no branch, and further flags are free. • 1feab4fff9 2023-06-09 Chooses the mask in the "expected shared" variant so that one test instruction replaces AND plus compare: one instruction and one cycle less. • b57fd328c4 2026-12-17 Makes the shared empty checksum record immortal, so reference updates are skipped and nothing is allocated until the first change. • Also seen in Folly (folly-127): e8751deaa8 2019-04-03 IOBuf skips the decrement from one to zero. • 7145a5e0a4 2024-06-14 Deleting an unshared IOBuf went from two compare-and-swap operations to none.

### abseil-114 — Spin for a target time, not for a fixed number of rounds
Lens: concurrency · Source: Abseil · Also: Folly
Principle: Before sleeping on a lock it pays to spin about as long as a sleep and wake-up would cost. Measure once how long the spin loop takes on this machine and convert the target time into a count.
Why it is faster: The same count takes two to three times longer on slow CPUs than on fast ones, so a fixed number is too short on one and wasteful on the other. Calibrating at the first contention keeps start-up and the uncontended path free of cost.
Applies elsewhere: Web / backend: Backoff in shared-memory workers: calibrate `Atomics.pause` rounds. • Native / systems: Locks, queues, polling before blocking I/O. • Audio / DSP / graphics: Busy-wait for a render deadline only for the last microseconds. • Embedded: Calibrate delay loops against a hardware timer at boot.
Watch out: Take the fastest of several readings so that preemption does not distort the result, and clamp it in case the clock frequency is wrong. Alternatively read the cycle counter in each round and stop when the budget is used up.
Seen in Abseil: 96ca700c74 2026-11-24 Introduces it for the spin lock with a 500 ns target. • 4e4d8fb511 2026-11-25 Applies it to the mutex with 800 ns, and keeps the lock function free of a stack frame. • d86c1829c1 2026-12-17 Raises the targets to 700 and 1300 ns, because idle test machines run at turbo clock and busy servers do not. • Also seen in Folly (folly-119): c9d712c388 2019-10-21 Switched spin loops to cycle counts on x64, because pause latency varies widely between CPUs. • c17ed20519 2021-07-26 Lowered `SharedMutex` defaults from 1000 spins and 1000 yields to 2 and 1. • 76b88db5a6 2024-01-15 Replaced those counts by about 4000 cycles, noting that pause went from about 10 to over 140 cycles on Skylake.

### abseil-116 — Retry the atomic while the only competition is harmless
Lens: concurrency · Source: Abseil
Principle: A failed compare-and-swap on a reader lock mostly means that another reader came or went. Reload and try again as long as no writer is involved, rather than entering the slow path that prepares for sleeping.
Why it is faster: The slow path costs much more than a retry and touches more shared state, which makes contention worse. The weak form of the atomic is enough because the loop repeats anyway.
Applies elsewhere: Web / backend: Optimistic updates: retry on version conflict before escalating. • Native / systems: Reference counts with flags, lock-free counters, slot allocation. • Audio / DSP / graphics: Lock-free parameter swap with a bounded number of attempts. • Embedded: Load-exclusive and store-exclusive loops around a single word.
Watch out: Unbounded retry can starve under heavy load. Per-core counters scale better if readers are extremely frequent.
Seen in Abseil: 28549d18f7 2023-09-20 Adds the loop to shared lock and unlock: 26% less CPU per operation with 72 threads. • 9028b8126d 2024-01-02 Changes to the weak form, which is allowed to fail spuriously.

### abseil-117 — Remember that a wake-up is already under way
Lens: concurrency · Source: Abseil
Principle: When an unlock wakes a thread, set a bit that says "someone has been woken and will take care of the queue". Until this thread has run, further unlocks skip the wake-up logic completely.
Why it is faster: Between waking a thread and its actual running, the lock may be taken and released many times. Without the bit each release would examine the queue and wake another thread that finds the lock taken.
Applies elsewhere: Web / backend: Coalesce "work available" notifications while one is pending. • Native / systems: Event loops, thread pools, epoll wake-ups. • Audio / DSP / graphics: Signal the worker only if it is not already awake. • Embedded: Set a software interrupt pending once for a burst of events.
Watch out: The pending bit must be cleared on every path the woken thread can take, including timeouts, or the queue is never served again.
Seen in Abseil: c2e7548296 2017-09-19 Part of the original mutex, with the invariant spelled out in comments. • 1cf6469b37 2023-09-08 Merges the many wait variants around it into one implementation and cuts 55 KB from a test binary. • 04610889a9 2021-12-28 Replaces two small lookup tables for clearing the bit by switches, to avoid data TLB misses.

### abseil-119 — Release with an exchange so that no waiter is missed
Lens: concurrency · Source: Abseil
Principle: If the unlock first looks for waiters and then stores "free", a waiter that registers in between is overwritten and sleeps until a timeout. An atomic exchange writes the free state and returns the old word in one step.
Why it is faster: Correct wake-ups make the safety timeout unnecessary, and with it periodic wake-ups and long tail latencies. The atomic costs somewhat more than a plain store, but only one operation is left.
Applies elsewhere: Web / backend: Swap a pending list with an empty one in a single step. • Native / systems: Mailboxes, once-flags, wake-on-write words. • Audio / DSP / graphics: Take the latest parameter set by exchanging pointers. • Embedded: Read-and-clear registers follow the same principle.
Watch out: Polling fallbacks hide this bug for years as rare latency. If a timeout "fixes" a hang, look for the lost wake-up.
Seen in Abseil: 44b0fafc62 2018-12-04 Changes the spin lock release, citing unexpected latency spikes. • 592924480a 2020-11-30 Makes the same correction in the one-time initializer. • a4cc270df1 2022-05-31 Then removes the sleep timeouts of the spin lock on Linux. • 070f6e47b3 2018-11-07 Related clean-up: a thread that gets the lock during the first spin no longer records contention, which had caused a needless wake call.

### abseil-121 — Count down with an atomic and take the lock only for the last one
Lens: concurrency · Source: Abseil
Principle: In a counter that others wait for, only the final decrement changes anything for the waiter. Decrement atomically, and let the thread that reaches zero take the mutex and set the flag.
Why it is faster: Usually the waiter is already waiting. With a mutex per decrement each unlock would take its slow path to check on the waiter. Now all but one call are a single atomic.
Applies elsewhere: Web / backend: Fan-in of parallel tasks with one resolve at zero. • Native / systems: Latches, reference counts with notification, batch completion. • Audio / DSP / graphics: Parallel render tasks per frame with one barrier. • Embedded: Count outstanding DMA transfers and signal once.
Watch out: The waiter must wait for the flag set under the lock and not for the count, because it may destroy the object as soon as it returns while the last thread is still inside.
Seen in Abseil: ce42de10fb 2021-05-12 Introduces this; the message explains why the mutex version nearly always ran its slow path.

### abseil-125 — Store the allocation size in the spare values of a one-byte type tag
Lens: compression · Source: Abseil
Principle: If a node header has a one-byte type and only a few types exist, let all remaining values mean "data block of size class k". Use fine steps for small sizes and coarser steps for large ones, so 240 values cover 32 bytes to 256 KB.
Why it is faster: The header needs no capacity field, and sized deallocation gets the exact size. The capacity follows from the tag through a compare and a shift. Ordering the types so that related ones are adjacent makes "is a plain block" a single comparison.
Applies elsewhere: Web / backend: Compact binary formats: opcodes that contain small lengths, as in MessagePack. • Native / systems: Allocator size classes, page-type bytes, object headers. • Audio / DSP / graphics: One-byte event codes that hold type and channel together. • Embedded: Saves four bytes per packet buffer.
Watch out: Round requested sizes up to an encodable size before you allocate, otherwise the capacity recovered from the tag is wrong.
Seen in Abseil: 60be12ed98 2021-06-17 Renumbers the kinds so that external and block are consecutive and one branch replaces two. • 72c7651111 2021-11-19 Extends the encoding for blocks up to 256 KB by adding a coarser range.

### abseil-126 — Choose the kernel at run time once, with a good default for unknown CPUs
Lens: platform · Source: Abseil
Principle: Detect the CPU model for hand-tuned settings, but base the default on feature bits rather than on a safe minimum. New processors then get a fast path without an update of the table.
Why it is faster: A list of known models ages. The unknown case is exactly the newest hardware, which would otherwise run the slowest code.
Applies elsewhere: Web / backend: Load a SIMD or a plain WebAssembly build after one feature test. • Native / systems: Function tables for crypto, codecs, hashing. • Audio / DSP / graphics: Choose shader variants from reported limits, not from vendor names. • Embedded: Check the core revision once at boot.
Watch out: A supported feature may still be slow on some models, or lower the clock. Keep the model table for such exceptions.
Seen in Abseil: 1ab48921ef 2026-11-16 Replaces the single-stream fallback for unknown x86 and Arm CPUs by a feature test. • 95e66a0682 2026-10-05 Uses the wide carry-less multiply on newer Intel servers. • 1eb0661e7f 2026-04-28 Uses the vector-encoded form on AMD Milan and later: 9 to 12% faster on inputs of 2 KB and more, re-landed after an earlier try. • 65990a8b71 2026-08-06 Caches the feature query, since asking the system is slow. • a6a88630c7 2026-11-19 Reads the feature registers directly to avoid a static initializer from the compiler runtime.
