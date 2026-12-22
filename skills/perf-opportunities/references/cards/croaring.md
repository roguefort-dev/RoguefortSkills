# CRoaring — technique cards (53)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### croaring-NNN " croaring.md

### croaring-001 — Split a big set into chunks and give each chunk the cheapest representation
Lens: algorithms · Source: CRoaring · Also: Tantivy
Principle: Partition the key space into fixed-size chunks and store each chunk as a sorted list, a bitmap or a list of runs, whichever is smallest for the values it holds. The switch points come from arithmetic on the storage cost, not from guesses. It works when density varies between regions and every operation can be written per pair of representations.
Why it is faster: A sparse chunk costs a few cache lines instead of a full bitmap, and a dense chunk is processed 64 values per word instead of one by one. The smallest form is also usually the fastest, because the work is proportional to the bytes touched. The price is a kernel for every pair of forms and conversion code.
Applies elsewhere: Web / backend: Store per-tenant or per-day id sets as lists when small and bitmaps when dense, so filter intersections stay cheap at both ends. • Native / systems: Allocation maps, dirty-page sets and posting lists all have regions that are empty, solid or scattered; tag each block with its form. • Audio / DSP / graphics: Sparse voxel or tile masks can mix run, list and bitmap blocks per tile, so empty and solid tiles cost almost nothing. • Embedded: Keep free-sector maps as runs while the flash is mostly contiguous and fall back to a bitmap when it fragments.
Watch out: Without hysteresis, a chunk that sits on the boundary converts back and forth on every insert and delete. Check how often conversions happen in the real workload. Keep the number of elements before each chunk in its header, so that rank across mixed layouts stays a constant-time step.
Seen in CRoaring: 23f315d2b7 2016-03-16 Writes a plain dump of 32-bit integers when the chunked serialization would be longer. • 13eaa217bc 2016-04-23 Adds a gain factor: a run container had to be 8 times smaller to be chosen, because huge run containers were handled less efficiently. • 7854637ba9 2016-04-28 Unions convert run containers "when and only when it is worth it", with that factor. • 5125f71968 2026-12-01 Single-value adds and removes had let a chunk grow past 2047 runs, where the run form is larger than the 8192-byte bitmap; such chunks are now converted to a better form. • Also seen in Tantivy (tantivy-065): 2ac1cc2fc0 2022-12-20 Combined a sparse codec of sorted 16-bit offsets with the dense bitmap codec, selected for each block of 65,536 rows. • a2cf6a79b4 2022-12-13 Provided the dense half, a bitmap with stored ranks. • 17ddaa08c5 2026-10-09 Tuned the sparse half with a branchless binary search and a batched search. The changelog reports about 20% faster aggregations on sparse columns.

### croaring-002 — Compute the result size first, then build the output once in its final form
Lens: algorithms · Source: CRoaring · Also: Dragonfly
Principle: If the best output format depends on the size of the result, run a count-only pass first and then write straight into the right container with the exact capacity. This pays when counting is much cheaper than materialising, and when a wrong guess means building twice.
Why it is faster: A combined-and-counted pass over a small bitmap stays in L1 and writes nothing, so it costs little. It replaces an allocation of the large form, a store pass, a decode pass and a free. If the result nearly always has one form, the extra pass is a loss.
Applies elsewhere: Web / backend: Ask for a count or an estimate before choosing between streaming a response and buffering it into one array. • Native / systems: Two-pass joins and string builders: size the output, allocate once, then fill without capacity checks. • Audio / DSP / graphics: Count the visible items per tile first, then allocate one packed buffer and compute offsets by prefix sum. • Embedded: Compute the encoded message length first, then claim exactly that much of a static transmit buffer.
Watch out: The inputs must not change between the two passes. If the second pass writes past the first count, memory is corrupted. If the upper bound of the size is small, allocate this bound at once and walk only one time.
Seen in CRoaring: 4bfdf5f78d 2016-03-08 Introduced the count-only ("justcard") functions. • 1240b2b028 2016-03-08 The bitmap intersection counts first and then chooses between a list and a bitmap result. • 3b9167bce9 2016-03-08 The same for the in-place intersection. • 7f17612482 2026-10-14 Because the count is known, the bit extraction can write without branches and still know when to stop. • Also seen in Dragonfly (dragonfly-077): d13cd53e17 2024-08-19 Computes the size of all parts of a reply once and reserves the space once, instead of a reservation for each part. • 4e35fa8677 2026-03-22 A range read of a sorted set reserves the limit if it is at most 100. For a larger limit it counts the members first and then fills an array of the exact size.

### croaring-003 — Gallop through the longer sorted list when the lengths are very different
Lens: algorithms · Source: CRoaring · Also: Tantivy, Polars, Dragonfly
Principle: To combine a short sorted list with a long one, search for each short element in the long list, starting where the last search ended. Double the step until you pass the target, then binary search inside the last span. Both lists must be sorted.
Why it is faster: The cost becomes proportional to the short list times the log of the gaps, instead of the sum of both lengths. Starting from the previous position keeps the probes near data that is already cached. On lists of similar length the search costs more than a plain merge, so gate it by the length ratio.
Applies elsewhere: Web / backend: Intersect a short filter result with a long posting list or a sorted cache key list. • Native / systems: Merge a small change set into a large sorted index without visiting the untouched entries. • Audio / DSP / graphics: Find the events that fall in one audio block inside a long sorted automation track. • Embedded: Match a handful of active ids against a long sorted table in flash.
Watch out: Random gaps make the doubling branches unpredictable. Measure the ratio where it starts to win instead of copying one from another project. Measured for this catalogue on a Ryzen 9 7900X: at length ratios up to 16 on uniform lists it ran at only 0.77x to 1.22x of a linear merge; comparing whole vector blocks gained 2x to 9x. With distinct integers, the difference between the target and the current value also limits how far the search has to go. If the search keys may be unsorted, test the order of each block of keys and use independent binary searches for unsorted blocks.
Seen in CRoaring: ee9b56ed41 2016-01-12 The first list code already had the doubling search that moves a position forward to the next value at or above a target. • 6d27052684 2026-12-02 In-place unions and symmetric differences stepped through the large side one key at a time; they now gallop, so adding parts in ascending key order no longer scans the whole left side on each call. • e36293ae9b 2026-10-20 Galloping is used again when one list is more than 8 times smaller; the merge for equal sizes had made a union or difference of a tiny and a large set 3 to 5 times slower than an older release. • Also seen in Tantivy (tantivy-003): f64ff77424 2017-05-15 Put an exponential search from the current position in front of the binary search inside a block of document ids. • 95e8760050 2026-07-22 Added a batched rank that groups sorted ids by block and advances one cursor through each sparse block. • 17ddaa08c5 2026-10-09 The batched search now checks the next value first, then gallops, bounded by the id gap because distinct sorted values satisfy v[c + k] >= v[c] + k. The changelog reports about 20% faster aggregations on sparse columns. • Also seen in Polars (polars-007): ff1b37dbc0 2026-11-10 `search_sorted` checks blocks of 4096 needles; a sorted block uses exponential search from the previous position, others a branch-free partition point per needle. NaN needles take a separate total-order path, and 65536 needles or more run in parallel. • Also seen in Dragonfly (dragonfly-012): 4e2de0ee59 2025-07-22 Added iterators that can seek, so that the merge of numeric results skips blocks. • eaad96862d 2025-08-02 Speeds up the merge of search results with a search in steps of powers of two. • 151c5bbc76 2026-11-13 Uses such jumps in the union of tag lists, but only after one list was smaller four times in a row.

### croaring-004 — Set the switch-over ratio separately for each kernel, and gate on both sizes
Lens: algorithms · Source: CRoaring
Principle: When several algorithms compete by input shape, the crossover point belongs to a pair of implementations, not to the problem. Measure it for every kernel and operation, and test both the ratio and the absolute size of the small side.
Why it is faster: A vector merge moves through the long input many values per cycle, so a search only beats it at a far larger skew than it beats a scalar merge. One shared constant leaves some kernels running in their worst region. The cost is more constants to maintain and to measure again when a kernel changes.
Applies elsewhere: Web / backend: Pick nested-loop versus hash join, or `IN` list versus join, with cutoffs measured on your engine. • Native / systems: Sorting libraries should tune the insertion-sort cutoff per element type, not once. • Audio / DSP / graphics: Direct versus FFT convolution has a different crossover for scalar, SIMD and GPU paths. • Embedded: The size at which DMA beats a CPU copy differs per bus and memory region.
Watch out: Constants measured on one CPU can be wrong on another. Keep the benchmark that produced them next to the code.
Seen in CRoaring: e36293ae9b 2026-10-20 The scalar merge gives way to galloping at 8 times, the vector union at 32 times, and the vector difference at 128 times or when the small side has fewer than 8 values. • a999279fd4 2026-08-01 The gate also looks at how much data is on the other side, because one rule fixed skewed inputs but cost small balanced ones.

### croaring-005 — Use what the value itself says about its position to shrink the search
Lens: algorithms · Source: CRoaring
Principle: In a sorted array of distinct non-negative integers, element i is at least i, so a value x can only sit at index x or lower. Clamp the upper end of the search with that bound before starting. Any known relation between value and rank works the same way.
Why it is faster: The clamp costs one comparison and removes whole halving steps for small values, each of which was a probable cache miss and mispredict. For large values nothing is lost.
Applies elsewhere: Web / backend: Auto-increment ids in a sorted page: the row for id x cannot be past offset x minus the first id. • Native / systems: Search sorted file offsets or line starts with a bound derived from the minimum record size. • Audio / DSP / graphics: Event lists with at most one event per tick give the same bound from the tick number. • Embedded: Register or parameter tables with distinct ids can start the search near `x` instead of the middle.
Watch out: The bound needs distinct values. With duplicates `data[i] >= i` is false and the search misses elements. Measured for this catalogue on a Ryzen 9 7900X: on keys spread 100 or more apart the clamp ran at 0.92x to 0.99x; on dense keys, 2 apart, it gained 1.3x to 1.5x.
Seen in CRoaring: 4234f13f8d 2026-04-24 Limits the first search bound by the value looked for, one of three changes that together gave about 33% on the membership benchmark.

### croaring-007 — Count the complement when it is the shorter part of the range
Lens: algorithms · Source: CRoaring · Also: Polars
Principle: If the total is stored, the count inside a range equals the total minus the count outside it. Scan whichever side covers fewer words. The stored total must be exact.
Why it is faster: The scan is bounded by half the block, whatever the range. It also touches fewer cache lines. The only cost is one comparison and a subtraction.
Applies elsewhere: Web / backend: Counting nearly all rows of a partition: subtract the few excluded ones from the known total. • Native / systems: Free-space queries over a bitmap with a maintained total. • Audio / DSP / graphics: Sum over most of a window equals the running total minus the excluded edge. • Embedded: Checksums or counts over almost all of a buffer can be derived from a maintained total.
Watch out: The trick needs exact, reversible arithmetic. Floating-point sums lose precision when large parts cancel.
Seen in CRoaring: fc1c75a227 2026-11-04 Range counts read only the words inside the range, or those outside when they are fewer. Subtracting two ranks had counted every value below the range twice. • 7120737f09 2026-10-15 The range export to words also became proportional to the window asked for, not to the containers it falls in. • Also seen in Polars (polars-002): c987fa857f 2023-12-30 Slicing a bitmap with a known null count returns at once for a no-op slice or an all-set or all-unset bitmap; if more than half is kept it counts only the dropped head and tail and subtracts.

### croaring-008 — Derive union, difference and similarity counts from one intersection count
Lens: algorithms · Source: CRoaring
Principle: When only the size of a combined set is needed, compute the intersection size and derive the rest from the two stored totals. Union is a + b - i, difference is a - i, symmetric difference is a + b - 2i, and similarity is a ratio of these.
Why it is faster: Intersection is the cheapest of the operations, because parts present on only one side are skipped without being read. No result is allocated or written. It needs exact totals for both inputs.
Applies elsewhere: Web / backend: Audience overlap and "users in A but not B" dashboards need counts, not the user lists. • Native / systems: Query planners can size joins and set operations from one overlap count. • Audio / DSP / graphics: Mask overlap scores for segmentation or occlusion come from one AND-and-count pass. • Embedded: Compare two capability masks by counts without a scratch buffer.
Watch out: Totals must be exact at the time of the call. A lazily updated count silently gives a wrong answer.
Seen in CRoaring: a5e91208d0 2017-03-23 Added count-only AND, OR, XOR and ANDNOT plus the Jaccard index. All are computed from the intersection count and the two cardinalities.

### croaring-009 — Insert a few keys into a large array with one backward block move
Lens: algorithms · Source: CRoaring
Principle: When a small sorted set goes into a big sorted array, first count how many keys are new, grow once by that amount, then walk the new keys from the last to the first and shift each block between two insertion points straight to its final place.
Why it is faster: Every element moves at most once, in blocks long enough for the memory copy to run at full bandwidth, and elements before the first new key do not move at all. Searching replaces scanning, so untouched entries are not even read.
Applies elsewhere: Web / backend: Apply a small patch of new ids to a large sorted array held in memory. • Native / systems: Insert several entries into a page or a gap-free index with one tail move per block. • Audio / DSP / graphics: Add a few markers to a long sorted cue list without rebuilding it. • Embedded: Insert into a sorted RAM table with a minimum of moved bytes.
Watch out: The search must be limited to the part that has not moved yet. Searching the whole array sees elements that were already shifted. Measured for this catalogue on a Ryzen 9 7900X: for 3 or 4 keys in 1000 it ran at 0.72x to 1.04x; with half as many new keys as old ones, one merge pass was 5.6x to 8.7x faster.
Seen in CRoaring: ed8a8f2aef 2026-10-15 Used when the right side has fewer than 1/32 as many containers. Adding a few keys to a bitmap of 51,000 containers went from 84 to 4.5 µs.

### croaring-012 — Group many sorted inputs by key with one heap of cursors
Lens: algorithms · Source: CRoaring
Principle: To combine many sorted key-to-value maps, keep a cursor per map in a min-heap ordered by next key. Pop all cursors that share the smallest key, combine their values in one many-way call, append, and push the advanced cursors back.
Why it is faster: Folding map by map looks up every key once per input and combines values two at a time. Grouping hands each set of equal keys to the many-way kernel, which can delay work until all inputs are in. The output is built in order, so each insert goes at the end.
Applies elsewhere: Web / backend: Merge sorted per-shard aggregates: gather all partial values of a key, then reduce once. • Native / systems: K-way merge of sorted runs with a combiner, as in compaction or map-reduce. • Audio / DSP / graphics: Mix many sparse event tracks by gathering all events of one time stamp. • Embedded: Combine sorted sensor queues by time stamp with a small fixed heap.
Watch out: With only two or three inputs a heap is slower than direct comparison. Measured for this catalogue on a Ryzen 9 7900X: on plain values, 4 lists ran at 0.35x to 0.50x of pairwise unions; concatenating and sorting was 1.1x to 3.6x faster at 4 to 512 lists.
Seen in CRoaring: 827801e2ed 2022-11-16 The many-way union of maps of bitmaps groups the inputs by outer key with a priority queue and runs the 32-bit many-way union on each group.

### croaring-013 — Move an accumulator to its dense form before it strictly needs it
Lens: algorithms · Source: CRoaring
Principle: In a long aggregation, switch the running result to the representation that makes the next steps cheap, even when it is not yet the smallest. Convert back at the end if the result turned out small. This pays when many more inputs are expected.
Why it is faster: Adding a list to a bitmap costs one store per value and no comparison. Merging two sorted lists costs an unpredictable branch or a vector merge, plus an output copy every time. One conversion at each end is spread over all steps.
Applies elsewhere: Web / backend: Collect ids in a `Set` or typed array during a loop, then sort once for the response. • Native / systems: Accumulate sparse vectors in a dense scratch array, then compress the row. • Audio / DSP / graphics: Accumulate sparse spectral edits in a dense frame instead of a list of bins. • Embedded: Use a dense counter array for a histogram and emit only the non-zero entries.
Watch out: For one or two small inputs, the conversions cost more than they save. Keep a lower limit. Measured for this catalogue on a Ryzen 9 7900X: with 4096 values in 512 lists it never left the list form, 1.0x, where concatenating and sorting gained 65x to 91x.
Seen in CRoaring: 97809e4189 2016-04-23 Introduced the lower limit above which a lazy union of two lists goes directly to a bitmap. • 822b16d291 2016-08-02 Lazy aggregation may convert its running containers to bitmaps. • 7bd53cee9c 2023-03-27 Documents the choice: it favours bitmaps during the computation, accepts a one-time conversion at the end, and is based on extensive benchmarking.

### croaring-015 — Build regular data straight in its final form instead of adding elements
Lens: algorithms · Source: CRoaring
Principle: When the input is described by a formula, such as a range with a step, work out the count and the best representation up front and write the result directly. Do not send each element through the general insert.
Why it is faster: The general insert searches, checks for growth, checks for a format change and updates counts for each element. The direct build is a plain fill of known size. A step of one becomes a single interval with no loop at all.
Applies elsewhere: Web / backend: Seed calendars, id pools or option lists from a description instead of repeated inserts. • Native / systems: Bulk constructors for vectors, bitsets and interval maps. • Audio / DSP / graphics: Generate grids, index buffers and strip patterns by formula into a buffer of exact size. • Embedded: Initialise a free list or DMA ring as one contiguous range.
Watch out: Watch overflow in the count formula when the range reaches the end of the integer type.
Seen in CRoaring: a8a47d07dc 2016-05-19 Range creation writes sorted lists directly for sparse steps. • cbf047ddbb 2016-05-26 A step of one becomes a run container.

### croaring-016 — Check a run against a sorted list by its two ends only
Lens: algorithms · Source: CRoaring
Principle: If a list is sorted with distinct integers and the total counts match, a run of length n equals the matching slice exactly when the first and last elements agree. Everything between is then forced.
Why it is faster: Two comparisons replace n. The proof is counting: n + 1 distinct integers between two ends that are n apart must be all of them. The equal totals make bounds checks inside the loop unnecessary.
Applies elsewhere: Web / backend: Verify that a sorted page of consecutive ids has no gap by checking the first id, last id and length. • Native / systems: Validate that a scatter list is contiguous from its ends and count. • Audio / DSP / graphics: Check that a block of sample indices is contiguous before choosing a bulk copy. • Embedded: Check sequence numbers in a received burst by first, last and count.
Watch out: The argument fails with duplicates or unsorted data. Validate untrusted input before relying on it.
Seen in CRoaring: ced505305c 2017-05-09 Replaced the element loop in run-to-list equality by two endpoint checks. • 748b58c098 2017-05-13 Dropped the final position test, which the equal cardinality already guarantees. • da2a049a47 2018-11-11 Compares containers of the same type by raw memory after checking the counts, and checks runs against bitmaps as ranges.

### croaring-017 — Track free slots with a min-heap and a high-water mark
Lens: algorithms · Source: CRoaring
Principle: To always hand out the lowest free slot of an array, keep the end of the used part and a min-heap with the free slots below it. Taking a slot pops the heap or extends the end. Freeing the last slot lowers the end, and any other goes into the heap.
Why it is faster: Scanning for the next hole costs time proportional to the array, and in a full array every remove-then-add pair pays it. The heap costs a logarithm of the number of holes and nothing when there are none. The high-water mark also bounds every later scan.
Applies elsewhere: Web / backend: Hand out the lowest free seat, port or shard number without scanning a table. • Native / systems: File descriptor tables need the lowest free index by specification. • Audio / DSP / graphics: Voice or texture slot allocators that prefer low indices keep the active range dense for uploads. • Embedded: Pick the lowest free message buffer; with 32 slots or fewer a bit mask does the same job.
Watch out: Lowering the end does not remove holes that become the new last slots. That is correct, but the end may then stay higher than strictly needed. Measured for this catalogue on a Ryzen 9 7900X: with 256 live slots it ran at 0.13x to 0.86x of the scan; up to 8192 slots, a bitmap with summary words was 1.5x to 4.5x faster.
Seen in CRoaring: d9e5948335 2026-11-04 Replaced the scan. Removing a value and adding it back had cost 88 µs with 512k containers. The slot choice stays the same, so compaction still works. • 85c5df2865 2026-12-03 Scans over the slots stop at the end mark instead of the capacity, so a bitmap that grew and then shrank no longer pays for unused slots.

### croaring-018 — Compact an array in linear time with a map from old to new index
Lens: algorithms · Source: CRoaring
Principle: To remove holes from an array whose elements refer to each other by index, first give each live element its rank among the live ones, then rewrite all references through this map, and finally move the elements in ascending order.
Why it is faster: Moving elements one at a time and looking for whoever points at each is quadratic. The map makes every reference update a single load. In ascending order an element only moves down into a slot that is free or already vacated, so no second array of elements is needed.
Applies elsewhere: Web / backend: Compact an entity table in shared memory and remap ids held by other columns in one pass. • Native / systems: Compacting garbage collectors and mesh or ECS defragmentation use the same three passes. • Audio / DSP / graphics: Remove unused vertices and rewrite the index buffer with a remap table. • Embedded: Defragment a small record store in place using a table of 8- or 16-bit new indices.
Watch out: The map costs one index per slot. Allocate it before changing anything, so that a failed allocation leaves the data untouched.
Seen in CRoaring: 7f17612482 2026-10-14 Shrinking the tree's node arrays became linear in their capacity and keeps the relative order of nodes.

### croaring-022 — Stop counting as soon as the decision is settled
Lens: laziness · Source: CRoaring
Principle: When a count is only compared with a threshold, pass the threshold in and return once it is exceeded. The exact value matters only on the side of the comparison that uses it. Check the limit once per block so the full count does not become slower.
Why it is faster: Data that fails the test usually fails it early, so most of the scan disappears. Checking per block keeps the added branch rare and well predicted. The function no longer returns the true count above the limit, so callers must know that.
Applies elsewhere: Web / backend: Fetch `limit + 1` rows to answer "are there more than N", rather than running a full count. • Native / systems: Compression level or index choice heuristics can abandon a candidate once its cost passes the best one so far. • Audio / DSP / graphics: Motion search and codebook search can stop summing a candidate's error once it exceeds the current minimum. • Embedded: Debounce and fault counters only need to reach their trip value; stop sampling the window after that.
Watch out: Someone may later reuse the function and trust the returned value as exact. Put the limit in the name and document what is returned above it.
Seen in CRoaring: 1d466abb51 2026-12-01 Counts runs only up to the point where the run form cannot be smaller. A random half-full bitmap has about 16K runs while about 2048 are enough to decide. • 1eccf090e4 2026-12-12 The vector versions keep the limit and stop at half the element count for lists, since a longer run list cannot win.

### croaring-025 — Recognise the absorbing value and stop working on that part
Lens: laziness · Source: CRoaring
Principle: Many operations have a value that ends the calculation: a full set in a union, an empty set in an intersection, zero in a product. Detect it cheaply, store it in a tiny canonical form and skip later work on that part.
Why it is faster: The check is one comparison of a stored count or a run header. After that, each further input costs nothing for that part, and the canonical form replaces a full-size block. When the value never occurs, the test is a well-predicted branch.
Applies elsewhere: Web / backend: Stop evaluating OR filters for a user as soon as a grant-all rule matched. • Native / systems: Range locks and coverage maps can drop blocks that are already complete. • Audio / DSP / graphics: Front-to-back compositing stops for pixels whose alpha has reached one. • Embedded: Stop polling inputs of an OR gate once the output is latched.
Watch out: Lazy counts hide a full block. Decide whether counting during the union is worth the chance to stop early. Measured: looking only at the inputs gains 5x when one is full and costs 6-7% otherwise. Counting the union after each list costs more: 0.3-0.8x when it never gets full.
Seen in CRoaring: 9e29a896a5 2016-11-09 Unions that fill a bitmap container turn it into a single full run, in the normal and the lazy version. • 1358757457 2026-09-17 Later found that a macro ordering error had compiled both shortcuts out of the single-file build, and added a test that a full union collapses.

### croaring-026 — Ask "is it empty" with a cheaper test than counting
Lens: laziness · Source: CRoaring
Principle: After an operation that may leave nothing behind, test for emptiness directly. A structure that stores runs or words can answer this from its first element, while the exact size needs a full sum.
Why it is faster: A full count reads the whole structure. The emptiness test usually ends at the first word or is one field read, so hot paths such as single removals stop scaling with the block size.
Applies elsewhere: Web / backend: Use `LIMIT 1` or `size > 0` on a cached field instead of loading a list to test its length. • Native / systems: Older linked lists compute size by walking; call `empty()` instead. • Audio / DSP / graphics: Test whether an event queue has a head element instead of counting events. • Embedded: Compare the head and tail indices of a ring buffer rather than computing its fill level under a lock.
Watch out: This relies on the invariant that empty runs or tombstones are never stored. If they can be, the shortcut lies.
Seen in CRoaring: fd520e1d60 2025-03-14 Removing a value now asks for a non-zero cardinality, which is less work for bitmaps and runs than the full count. • 328d264eb7 2025-06-09 The same replacement in other places.

### croaring-028 — Drop shared blocks directly instead of making them private first
Lens: laziness · Source: CRoaring
Principle: Before an operation takes a private copy of shared data, check whether the data survives the operation. If the block is about to be replaced or freed, or if the result goes to a new block anyway, only release the reference.
Why it is faster: Unsharing means one allocation and one full copy. When the block is freed next, that work and its cache traffic is wasted. In-place operations on shared input have the same problem: copying and then updating does two passes where an out-of-place operation does one.
Applies elsewhere: Web / backend: When replacing a whole record in an immutable store, do not clone the old one first. • Native / systems: Truncating a shared mapping needs no private pages; skip the copy fault. • Audio / DSP / graphics: If an effect overwrites the whole buffer, request a fresh one rather than duplicating the shared input. • Embedded: Skip read-modify-write of a flash page that is going to be written completely.
Watch out: Setting a "not shared" flag through its public setter may trigger the copy. Look for side effects in setters.
Seen in CRoaring: 888f8b0263 2020-10-19 In-place operations on shared containers compute into a new container and release the old one, which avoids unnecessary allocations. • 472e34d524 2026-10-31 Overwriting a bitmap had first copied each shared container and then freed the copies. It now changes only the flag.

### croaring-029 — Switch from in-place inserts to one merge pass when the structure must change
Lens: amortization · Source: CRoaring · Also: Eigen
Principle: Inserting many keys into a sorted array one by one moves the tail each time. Work in place as long as keys match, and at the first key that has to be inserted, merge the rest of both sides into a new array in one pass.
Why it is faster: Each insert moves up to n elements, so m interleaved inserts cost m times n. A merge moves every element once. The in-place path is kept for the common case where nothing needs to move, so no allocation happens there.
Applies elsewhere: Web / backend: Collect array changes and rebuild once instead of calling `splice` in a loop. • Native / systems: Bulk loading sorted vectors, flat maps and index pages. • Audio / DSP / graphics: Merge a batch of new events into a sorted timeline in one pass before playback. • Embedded: Rewrite a sorted table sector once per batch rather than shifting records for each update.
Watch out: Peak memory rises because both arrays exist for a moment. Reserve the exact size, or an upper bound, before merging. Measured for this catalogue on a Ryzen 9 7900X: for 4 new keys in 30,000 or more it ran at 0.06x to 0.13x of plain inserts, while a backward block move gained 1.3x to 1.9x. For sparse rows, write the slot of each place into a scratch table once per row and add through it.
Seen in CRoaring: 025564d006 2026-07-22 Added the bulk merge for in-place union and symmetric difference to avoid a quadratic worst case. • 6d27052684 2026-12-02 Extended it to the lazy variants, and through them to the many-way unions, which had kept the one-by-one insertions. • Also seen in Eigen (eigen-100): ea0e26a8d9 2026-12-12 Adds a sparse product to a sparse matrix without a temporary. The comments describe the case where the target takes the product into its own values.

### croaring-030 — Answer sorted queries in one pass that carries the running prefix
Lens: amortization · Source: CRoaring · Also: Tantivy
Principle: When many rank or prefix-sum queries arrive in ascending order, keep the running total and the position from the previous query and only process the stretch between the two. The queries must be sorted.
Why it is faster: Independent queries each recount from the start, which costs queries times length. The incremental version reads the data once in total.
Applies elsewhere: Web / backend: Resolve many offsets to line numbers in one pass over the file by sorting the offsets. • Native / systems: Symbolise sorted addresses against a sorted symbol table with one cursor. • Audio / DSP / graphics: Evaluate an envelope at increasing sample times with a cursor instead of a search each time. • Embedded: Convert a batch of time stamps to calendar dates by carrying the last result forward.
Watch out: Unsorted input gives wrong answers without an error. Assert the order in debug builds. Measured for this catalogue on a Ryzen 9 7900X: with 1024 queries on an unchanging bitmap, a prebuilt rank index answered 1.5x to 12.5x faster. On block-structured data, let the cursor hold the current block and its header, and move it only when a key passes the block's end.
Seen in CRoaring: 370199fb36 2023-12-01 Added a bulk rank call for sorted inputs. In lists, each search also starts after the previous hit. • Also seen in Tantivy (tantivy-035): 93280f56fb 2026-09-29 Converted matched value positions back to document ids with one select cursor. Before, each match located its block from scratch, although the positions were already sorted. The changelog lists up to 10x faster range queries on multi-valued columns. • ea61a68db4 2026-05-15 When decoding sorted term ordinals, remembers the first ordinal of the next block and skips the index search while ordinals stay below it.

### croaring-031 — Keep the unread rest of the current word in the iterator
Lens: caching · Source: CRoaring
Principle: When iterating the set bits of a bitmap one call at a time, keep the remaining bits of the current word in the iterator. Each step takes the lowest bit and clears it. Store the position the cache was built from, so any other movement makes it stale by itself.
Why it is faster: Without it, every call recomputes the word index, reloads the word and masks off the bits already visited. With it, a step is a count of trailing zeros and one clear. The validity test costs a compare, which other container kinds pay for nothing.
Applies elsewhere: Web / backend: A generator over a bitmap index can hold the current word instead of an absolute position. • Native / systems: Bit readers for compressed streams keep a refill register for the same reason. • Audio / DSP / graphics: Iterate active voices or visible objects from a mask by clearing the lowest bit. • Embedded: Interrupt dispatchers copy the pending register once and clear bits in the copy.
Watch out: If the bitmap is modified during the iteration, the cached bits are stale.
Seen in CRoaring: 2ac0a6149b 2026-08-21 Went from 4.831 to 2.681 ns per value on one dense data set and from 4.885 to 2.886 on another. Lists and runs are not cached, because that measured 6-20% slower.

### croaring-034 — Decode bitmaps a byte at a time with a table of positions
Lens: lookup-tables · Source: CRoaring
Principle: Precompute for each byte value the list of its set bit positions, padded to eight, and its count. For each byte of input, add the base to the table row, store all eight lanes and advance by the count. Use it above a measured density.
Why it is faster: Up to eight values come from one load, one add and one store, without a branch. The table takes a few kilobytes of L1. On sparse data most of the lanes are wasted, so a bit loop is better there.
Applies elsewhere: Web / backend: Works in WebAssembly SIMD, with the table in linear memory. • Native / systems: Variable-byte integer decoding and UTF-8 validation use tables indexed by a mask in the same way. • Audio / DSP / graphics: Expand 1-bit glyphs or masks to pixels with a table per byte or nibble. • Embedded: A nibble table with 16 rows fits small caches or tightly coupled memory.
Watch out: Junk lanes are written past the valid values. Reserve slack or stop in time. A cold table costs misses in rarely used code. Measured for this catalogue on a Ryzen 9 7900X: with one bit in 64 or fewer it ran at 0.23x to 1.29x of the bit loop; a hardware compress was faster except at half density in native builds.
Seen in CRoaring: a923b4ad40 2016-02-03 Prototype of the table decoder. • 8444c99d92 2016-02-03 Uses it for dense bitmaps, from 8192 values, "multiplying the decoding speed". • 51954635f7 2016-02-03 Keeps the bit loop beside it for bitmaps below that heuristic limit.

### croaring-035 — Narrow a search to one small block, then compare the whole block at once
Lens: branching-fast-paths · Source: CRoaring · Also: QuestDB
Principle: Binary search over the last element of each fixed block, using conditional moves and three probes per round, until one block is left. Then find the position inside the block with a vector compare or a short counted loop. The array must be sorted.
Why it is faster: The final halving steps of a binary search are coin flips for the branch predictor yet cover data in one cache line. A block compare replaces them with a fixed amount of work. Splitting in four halves the number of dependent rounds, since the three probes can load in parallel.
Applies elsewhere: Web / backend: Sorted typed arrays used as compact maps benefit from ending the search with a short linear scan. • Native / systems: B-tree nodes: choose node size so the in-node search is one or two vector compares. • Audio / DSP / graphics: Breakpoint lookup in envelopes and lookup tables with 8 to 32 entries needs only the block compare. • Embedded: Even without SIMD, a counted loop over the last few entries avoids the unpredictable tail of the search.
Watch out: The partial block at the end needs its own handling. Reading a full vector there runs past the array. Measured for this catalogue on a Ryzen 9 7900X: from 4096 to 65,536 keys, a plain branch-free search was 1.1x to 1.5x faster; this won clearly, 1.6x to 2.1x, only at 4 million keys in native builds.
Seen in CRoaring: 4234f13f8d 2026-04-24 Reworked the membership search to end with 16 elements read in groups of four: about 33% faster on the membership benchmark and about 8% on real bitmaps. • 4ecb1ed5b6 2026-04-27 Halves over the last elements of blocks of 16, then compares the whole block at once, with vector or plain 64-bit code. • 77e42806fd 2026-04-29 Further rework of the membership test, titled "SIMD Quad". • e1a876949c 2026-05-01 The general binary search uses blocks of 16 and probes the quarter points. • Also seen in QuestDB (questdb-011): 6141f92657 2021-04-26 The search over 64-bit time stamps halves the range while it is longer than 65 elements and then scans up or down. • c8c0c8ccd7 2021-12-08 Fixed the treatment of equal values and of the ends of the range in this search.

### croaring-037 — Advance both merge cursors with comparison results
Lens: branching-fast-paths · Source: CRoaring · Also: Rayon
Principle: In a merge of two sorted lists, write the smaller value and add the results of `x <= y` and `y <= x` to the two cursors. No branch depends on the data. Duplicates in both lists advance both cursors.
Why it is faster: With random data the usual three-way branch is mispredicted often, at 15 or more cycles each. The arithmetic form takes a constant few cycles per output. On clustered data the predictor does well and the branchy form can win.
Applies elsewhere: Web / backend: Merging sorted typed arrays in JavaScript benefits too, if the engine emits conditional moves. • Native / systems: Merge sort inner loops and sorted posting list unions. • Audio / DSP / graphics: Merging event streams with irregular times. • Embedded: On cores without branch prediction, conditional execution gives constant time as well.
Watch out: The cursors now form a dependency chain through the loads. Compilers may also turn the code back into branches, so check the output. Measured for this catalogue on a Ryzen 9 7900X: with a 16:1 length ratio or long runs it ran at 0.40x to 0.60x of the branching merge; evenly mixed lists gained 1.6x to 1.7x. To keep duplicates, as a stable merge sort must, compare once and add the result to one cursor and its complement to the other.
Seen in CRoaring: 7f17612482 2026-10-14 Replaced the scalar intersect, union, symmetric difference and difference by such merges, combined with block shortcuts. • e36293ae9b 2026-10-20 The branch-free chain made a union or difference of a tiny and a large set 3 to 5 times slower, so skewed sizes gallop again. • Also seen in Rayon (rayon-019): 59db658 2024-04-04 Synchronised the sorts with the standard library, whose merge loops advance both pointers by the comparison result.

### croaring-038 — Compare whole blocks before merging element by element
Lens: branching-fast-paths · Source: CRoaring
Principle: Before single steps, test whether four values of one list all lie below the other list's next value, or whether the next four are equal on both sides. If so, copy or skip the block at once. Otherwise do four branch-free steps.
Why it is faster: Clustered data has long stretches that belong to one side only, and these are handled with one compare per four values. On mixed data the tests cost a little, but they are amortised over four steps and are predictable.
Applies elsewhere: Web / backend: Merge mostly disjoint sorted pages by comparing page ends first. • Native / systems: Timsort's galloping mode and run detection serve the same kind of input. • Audio / DSP / graphics: Compositing: test a block of alpha values for all-zero or all-one before blending. • Embedded: Compare a word of four bytes at once before comparing bytes.
Watch out: Equal-block tests only help if both sides are aligned to the same position. Check that mixed data does not get slower. Measured for this catalogue on a Ryzen 9 7900X: on equal lists sharing 90% of their values it ran at 0.79x to 1.20x; on evenly mixed lists, branch-free steps alone were slightly faster.
Seen in CRoaring: 7f17612482 2026-10-14 Added these shortcuts to the scalar merges for clustered data.

### croaring-042 — Duplicate a loop body so the branch history tells the cases apart
Lens: branching-fast-paths · Source: CRoaring
Principle: If a hard-to-predict branch depends on what happened in the last round, write one copy of the body for each previous outcome and jump between the copies. The current state is then encoded in the code address.
Why it is faster: The predictor indexes by address and history. In a single loop, how well it separates the cases can depend on the alignment of the branch. Two copies give two branches with different statistics, whatever the placement. Code size grows.
Applies elsewhere: Web / backend: Generated parsers with one block per state beat a single dispatch loop. • Native / systems: Threaded interpreters replicate the dispatch jump at the end of each handler. • Audio / DSP / graphics: Separate loops for "inside" and "outside" a span in rasterisers. • Embedded: On cores without predictors the copies only cost flash; do not use it there.
Watch out: Compilers may merge identical copies again. Check the machine code, and measure with several alignments. Measured for this catalogue on a Ryzen 9 7900X: on a Ryzen 9 7900X it tied at 0.89x to 1.18x of one loop with branches, across all sizes, length ratios and data shapes.
Seen in CRoaring: 4589299347 2026-12-19 Used in the vector list intersection. A code comment says that moving the code by 16 bytes could make the function 1.7 times slower on some Intel processors.

### croaring-044 — Run several binary searches in lockstep so their cache misses overlap
Lens: cpu-microopt · Source: CRoaring · Also: Valkey
Principle: When many targets are searched in the same array, advance several searches together, one halving step at a time, with branch-free updates. All searches share the same step sequence because the array length is the same. The targets must not depend on each other's results.
Why it is faster: One search waits for each load before it knows the next address. Four independent searches keep four loads in flight, so the wait is shared. Conditional moves avoid the mispredicted branch per step. For a single search, a branchy loop can be faster because it speculates ahead.
Applies elsewhere: Web / backend: Look up a batch of ids in a sorted in-memory index instead of one call per id. • Native / systems: Hash-join probes and B-tree descents can be interleaved the same way when keys arrive in batches. • Audio / DSP / graphics: Resolve several time stamps against a tempo map or keyframe table in one pass. • Embedded: Little gain on in-order cores without a cache miss queue; use it where flash reads can be queued.
Watch out: The gain is from parallel misses. If the array fits in L1, measure first, since the extra bookkeeping may eat the benefit. Measured for this catalogue on a Ryzen 9 7900X: in a native build the compiler turned four lanes into gather loads, which ran at 0.43x to 1.02x of a single branch-free search. The first and the last position of one range are two such independent searches.
Seen in CRoaring: edc6fe04a2 2017-09-07 The skewed list intersection processes the small list four values at a time with interleaved searches over the same range of the large list. • 5ab87fbd64 2016-01-22 For one search at a time, the branch-free form had been switched off again after tests. • Also seen in Valkey (valkey-053): a34bb4c8b9 2026-08-11 Range deletes on the tree find the first index in the start leaf and the last index in the end leaf in one loop that prefetches both probes per step.

### croaring-045 — Collect a batch of pointers first, then load the targets
Lens: cpu-microopt · Source: CRoaring
Principle: When a walk over an index alternates with reads of the blocks it points to, gather a small batch of references first and then visit the blocks in a second loop. The walk must not depend on the contents of the blocks.
Why it is faster: In the mixed loop, a miss on a block delays the next tree step, because the CPU window fills with dependent work. In the second loop the addresses are all known, so the out-of-order core has many misses in flight at once.
Applies elsewhere: Web / backend: Collect keys first and fetch the rows with one multi-get. • Native / systems: Hash join probes and graph traversals: gather addresses, prefetch, then process. • Audio / DSP / graphics: Cull to a list of visible ids first, then read their transforms. • Embedded: Queue several external-memory reads by DMA before using the results.
Watch out: The batch must be small enough for the misses to stay within the hardware's limit, and the scratch array should not be cleared per batch. Measured for this catalogue on a Ryzen 9 7900X: with a light index scan it ran at 0.34x to 0.83x; with a heavy cursor it gained 2x only beyond the caches, where prefetching 8 ahead gained 3x.
Seen in CRoaring: 9b672088c9 2026-10-29 The 64-bit size computation reads containers in batches of 64 leaves. The code comment says this lets their cache misses overlap instead of each one waiting behind the tree walk.

### croaring-049 — Find the k-th set bit by halving the word with population counts
Lens: cpu-microopt · Source: CRoaring
Principle: To find the set bit with a given rank, first skip words in blocks using their bit counts, then inside the final word compare the rank with the count of the lower half and keep the matching half. Six halvings settle a 64-bit word.
Why it is faster: Clearing one bit at a time takes as many dependent steps as the rank. Halving takes a fixed number of steps, whatever the rank. Skipping in blocks of eight words uses independent counts that the CPU runs in parallel, with one branch per block.
Applies elsewhere: Web / backend: Pick the n-th free slot or n-th matching row from a bitmap index for pagination. • Native / systems: Rank/select structures, free-block allocators and random sampling of set bits. • Audio / DSP / graphics: Pick the n-th active voice or light from an occupancy mask. • Embedded: Choose the n-th ready task from a priority bitmap in constant time.
Watch out: CPUs with a deposit instruction can do the last step in two instructions. Keep the halving version for the rest. Measured for this catalogue on a Ryzen 9 7900X: a bit deposit with a trailing-zero count was 7x to 9x faster; without a popcount instruction it ran at 0.78x on sparse words.
Seen in CRoaring: 1178573e16 2026-11-03 Skips words in blocks of eight and narrows inside the last word. Selecting from 1M values went from 230 to 191 ns at random low ranks, and from 148 to 123 ns at rank 900000.

### croaring-050 — Count or find runs of set bits with one shift and a mask
Lens: cpu-microopt · Source: CRoaring
Principle: A set bit starts a run when the bit before it is clear. So `word & ~((word << 1) | carry)` keeps exactly the run starts, where carry is the top bit of the previous word. The population count of the result is the number of runs.
Why it is faster: The work per word is a handful of single-cycle operations, however many runs it holds. A bit-by-bit scan costs up to 64 steps and a mispredict at each run edge. The same formula works per lane in vectors.
Applies elsewhere: Web / backend: Count contiguous selected ranges in a selection bitmap before sending them as intervals. • Native / systems: Count free extents in an allocation bitmap to report fragmentation. • Audio / DSP / graphics: Count voiced segments or gate openings from a per-frame activity mask. • Embedded: Find rising edges in a sampled digital input word with one expression.
Watch out: The carry between words is easy to lose when blocks are skipped. An all-zero block must reset it to zero.
Seen in CRoaring: 1eccf090e4 2026-12-12 Uses the formula in vector form to count runs, for the decision between the bitmap and the run form. • 1d466abb51 2026-12-01 The scalar version with the same formula, checking a limit once per eight words.

### croaring-051 — Extract runs of ones by filling and clearing with add and subtract
Lens: cpu-microopt · Source: CRoaring · Also: QuestDB
Principle: To read intervals from a bitmap, find the first set bit, fill the zeros below it with `w | (w - 1)`, and find the first clear bit of that. Then `w & (w + 1)` removes the finished run. Full words are skipped while the run continues.
Why it is faster: Each run costs two trailing-zero counts and a few arithmetic operations, regardless of its length. Carry propagation does the job of a loop over the bits.
Applies elsewhere: Web / backend: Turn a selection bitmap into ranges for a virtual list or a range query. • Native / systems: Turn dirty-page or free-block bitmaps into extents for one I/O per run. • Audio / DSP / graphics: Convert coverage bits of a scanline into spans to fill. • Embedded: Convert a sector-changed bitmap into the fewest erase or write commands.
Watch out: After skipping full words, the fill step does not need repeating, because the next word's low ones already belong to the run. Measured for this catalogue on a Ryzen 9 7900X: with runs of about 2 bits in a native build, visiting the set bits of the word XOR its shifted copy was 1.4x faster.
Seen in CRoaring: a6d3ecfe06 2016-01-28 Introduced this extraction in the conversion from a bitmap to a run list. • Also seen in QuestDB (questdb-064): b0f976f0d1 2026-01-28 Skips whole packs and whole bytes of bit-packed levels in place of decoding them one by one. • 5c98ed51fc 2026-03-04 The Parquet decoder walks the bitmap of definition levels by runs from trailing ones and zeros, copies or fills each run, and uses a bit count for skipped rows.

### croaring-052 — Precompute one word of a periodic pattern and stamp it
Lens: cpu-microopt · Source: CRoaring
Principle: If a pattern repeats with a period that divides the word size, compute one word of it and store that word everywhere, with masks for the first and last word. The element count follows from arithmetic.
Why it is faster: One store sets up to 64 elements. Setting them singly takes a read-modify-write each, with a dependency through the same word. Filling also vectorises.
Applies elsewhere: Web / backend: Generate recurring schedule masks per week and copy them across the calendar. • Native / systems: Poison patterns, stripe maps and interleave masks can be tiled from one word. • Audio / DSP / graphics: Dither, checkerboard and step-sequencer patterns repeat with small power-of-two periods. • Embedded: Preload one period of a waveform and let DMA repeat it.
Watch out: The period must divide the word size. Otherwise keep a table of one full period of words or use the plain loop.
Seen in CRoaring: c44ab3abce 2016-05-19 Building a stepped range in a bitmap uses a mask when the step divides 64, and computes the count from the range.

### croaring-053 — Update a counter from the difference between old and new state
Lens: cpu-microopt · Source: CRoaring
Principle: When setting or clearing a bit must also maintain a count, compute the new word, XOR it with the old one and shift the result down. This gives 1 if the bit changed and 0 if not, and that is added to the count.
Why it is faster: Whether the bit was already set is often random, so a test would be mispredicted. The arithmetic takes three cheap operations. The same value also serves as the return value "was it new".
Applies elsewhere: Web / backend: Maintain "selected" counts in a bitset without an if per toggle. • Native / systems: Visited sets in graph search, page flags and allocation maps with live counts. • Audio / DSP / graphics: Track the number of occupied voxels or covered samples while writing masks. • Embedded: Constant time per update makes the worst-case interrupt time easy to state.
Watch out: The store now always happens and dirties the cache line. For shared, mostly set bitmaps, a test before the write is better.
Seen in CRoaring: 05b944cb67 2016-01-25 Introduced this form for setting and clearing bits. • 26680475da 2016-01-26 Moved these functions into the header so that they are inlined.

### croaring-054 — Compare short variable-length keys as one masked word
Lens: cpu-microopt · Source: CRoaring
Principle: Load the stored prefix and the search key as integers, XOR them and mask off the bytes past the prefix length. A zero result means a match. The loads must stay within valid memory, for example because the node is larger than the word.
Why it is faster: A byte loop has a branch per byte, and its exit depends on the length, which varies from node to node. The masked compare is a handful of operations with one branch, whatever the length.
Applies elsewhere: Web / backend: Compare fixed-size ids as two 32-bit reads from a `DataView` rather than byte by byte. • Native / systems: Short-string comparison, protocol magic numbers and trie nodes. • Audio / DSP / graphics: Match four-character chunk tags as one integer. • Embedded: Compare address prefixes in radio filters with one mask operation.
Watch out: The shift by eight times the length must stay below the word width. Byte order matters if the result is used for ordering.
Seen in CRoaring: 32edef2bd3 2026-11-03 Part of a repair of the 64-bit lookup, which had become 20-25% slower after a redesign. The node type is dispatched inline as well.

### croaring-057 — Expose only the hot fields so accessors can be inlined
Lens: compiler-build · Source: CRoaring
Principle: Keep a type opaque, but publish a small structure with its most used fields and make it the first member of the private one. Header accessors read the fields directly, and the rest of the layout stays private.
Why it is faster: A call across a library border costs several cycles and hides the value from the optimiser. For a one-field read in a loop, this is larger than the work itself. The fixed offset becomes part of the binary interface.
Applies elsewhere: Web / backend: Expose hot values of a WebAssembly module through shared memory instead of an exported getter. • Native / systems: Plugin interfaces and language bindings with per-item getters. • Audio / DSP / graphics: Let the host read parameter values from a shared struct, not by a call per sample. • Embedded: Header-only register accessors compile to a single load or store.
Watch out: Published fields cannot be moved in later versions. Keep exported functions for programs linked against the old library.
Seen in CRoaring: 3850ea0345 2026-08-21 Together with the word cache, full iteration went from 3.270 to 2.198 ns per value on a list-heavy data set and from 5.021 to 2.362 on a dense one. • 26680475da 2016-01-26 Bitmap get and set had been moved into the header much earlier. • cfbd4148a7 2025-11-26 Moved more hot helpers into headers.

### croaring-059 — Copy a small input aside so the fast out-of-place kernel can run
Lens: simd · Source: CRoaring
Principle: If a fast kernel cannot work in place because its wide stores would overwrite unread input, copy the input to a small stack buffer and let it write to the original location. This is worth it when the input is small and bounded.
Why it is faster: A block copy of a few kilobytes is much cheaper than the gap between a scalar merge and a vector merge of the same data. The buffer stays in L1.
Applies elsewhere: Web / backend: Copy a slice into scratch so a WebAssembly SIMD routine without overlap support can be used. • Native / systems: Compression and crypto kernels that forbid aliasing can be used in place through a small bounce buffer. • Audio / DSP / graphics: In-place filters or FFTs can use an out-of-place kernel through a per-thread scratch block. • Embedded: Bounce data through tightly coupled memory when the kernel runs faster there.
Watch out: Large stack buffers need a hard bound on the input, and hardened builds may fill them on every call.
Seen in CRoaring: 4fcfe45d01 2026-10-14 In-place list unions copy the first list to a stack buffer and use the vector union. A four-way union of sparse bitmaps got about twice as fast.

### croaring-060 — Intersect sorted lists by comparing whole blocks all-to-all
Lens: simd · Source: CRoaring
Principle: Load a block from each sorted list and compare every lane of one with every lane of the other. Collect the matches, then drop the block with the smaller maximum, or both if they are equal. Matches are packed with a shuffle chosen by the match mask.
Why it is faster: An 8 by 8 comparison does 64 tests in a few instructions, so one unpredictable branch covers eight values rather than one. No value can be missed, because everything in the dropped block has been compared with all values up to its maximum. The table of shuffles costs some cache.
Applies elsewhere: Web / backend: WebAssembly SIMD can do the same with eight rotations and compares. • Native / systems: Posting list intersection, triangle counting in graphs and sorted-key joins. • Audio / DSP / graphics: Match sorted event ids or visible object ids between two frames. • Embedded: On cores with only 32-bit registers, compare two packed 16-bit values at once in the same scheme.
Watch out: Lists must have distinct values. For very different lengths, galloping through the long list is faster. Measured for this catalogue on a Ryzen 9 7900X: with one list 1024 times longer, galloping was 30x to 180x faster; with only 4 values in the short list it ran at 0.35x to 0.38x.
Seen in CRoaring: 7b3f20c198 2016-02-08 Moved the vector intersection into its own file next to the scalar and the skewed version. • ea167f3c43 2026-10-22 Uses block comparisons for the yes-or-no overlap query on lists. • c48c51a2d1 2026-12-18 Uses the packed string-compare instruction for the overlap check. • 84fe3c8b0b 2023-03-14 Added a variant that writes the result over the first input.

### croaring-061 — Shift the data so that a reserved value can only occur in a harmless place
Lens: simd · Source: CRoaring
Principle: If a fast instruction treats one value as a terminator, add a constant to both inputs so that a different original value takes that role. Choose one that can appear only at the very end of the data, where ending early loses nothing.
Why it is faster: The variant without a terminator takes explicit lengths and is slower. Handling the reserved value in a separate first loop adds code and branches. One vector add per block removes both, and one comparison covers the last possible case.
Applies elsewhere: Web / backend: Shift ids by one before using them in a typed array where zero means empty. • Native / systems: String instructions, hash tables with a reserved key and tagged pointers. • Audio / DSP / graphics: Bias sample or index values so that the code reserved for "no data" is out of the normal range. • Embedded: Offset log values so that erased flash (all ones) never equals valid data.
Watch out: The add must wrap in the lane width. Check the extreme values of both inputs explicitly in tests.
Seen in CRoaring: a1cd9c6bdc 2026-12-18 Adds one to the values, so that only 65535 becomes the terminator and no leading zero has to be skipped. • ad591d19bf 2026-12-18 Equal block maxima are an immediate hit, which also covers a shared 65535.

### croaring-062 — Merge sorted vectors with a reversed input and log-depth min/max stages
Lens: simd · Source: CRoaring
Principle: Two sorted vectors, one of them reversed, form a sequence that rises and then falls. A fixed network of lane-wise min and max with shuffles sorts it. Emit the low half, keep the high half as the carry, and load the next block from the list with the smaller head.
Why it is faster: A network has no data-dependent branch inside, and its depth grows with the log of the width. The older form needed eight dependent stages for eight outputs, so wider registers alone would not have helped.
Applies elsewhere: Web / backend: Sorting libraries compiled to WebAssembly SIMD use the same small merge networks. • Native / systems: Merge sort, compaction of sorted runs and set union. • Audio / DSP / graphics: Median filters and small sorting networks in image shaders follow the same idea. • Embedded: A fixed min/max network gives constant time for sorting 3 to 8 samples without branches.
Watch out: The remaining tail is a three-way merge and easy to get wrong. A slow tail also dominates short inputs. Measured for this catalogue on a Ryzen 9 7900X: on lists of long runs with a 16:1 length ratio, comparing four values before merging was 1.7x to 2.3x faster.
Seen in CRoaring: 55761a58e6 2016-04-21 First vector union, with the remark "maybe surprisingly" this is possible. • 694629dc78 2026-07-31 A 32-lane version went from about 2.3 to 1.3 cycles per input element, and is 8.6 times faster at 32 values, 2.0 times at 512 and 1.9 times at 4096. • 33a28ce288 2026-10-15 The 8-lane version uses a perfect shuffle: 17 micro-ops instead of about 24.

### croaring-063 — Remove duplicates by comparing a sorted vector with itself shifted by one
Lens: simd · Source: CRoaring
Principle: In sorted output, a duplicate equals its left neighbour. Build a vector of neighbours from the current block and the last lane of the previous block, compare, and pack the lanes that differ. Remember the last lane for the next block.
Why it is faster: One compare and one pack handle a whole block, whatever the number of duplicates. The scalar loop has a branch per element that depends on the data.
Applies elsewhere: Web / backend: Deduplicate sorted ids in WebAssembly before sending them. • Native / systems: `unique` on sorted columns, run-length encoding and group boundaries in aggregation. • Audio / DSP / graphics: Drop repeated vertices or keyframes in a sorted list. • Embedded: Compare a sample block with itself delayed by one to find changes.
Watch out: In a merge pipeline, the previous lane must come from the last emitted block and not from memory that may already be overwritten. A packed store writes slack lanes.
Seen in CRoaring: 55761a58e6 2016-04-21 The vector union removes duplicates from the merged blocks this way, with a table of shuffles. • 694629dc78 2026-07-31 The wide version folds this into one compressing store against the previous lane.

### croaring-064 — Count bits of long arrays through a carry-save adder tree
Lens: simd · Source: CRoaring
Principle: Add blocks of bits with bitwise full adders that produce "ones", "twos", "fours" and so on. Only the "sixteens" output is counted for each group of 16 vectors, and the partial sums are added with their weights at the end.
Why it is faster: A full adder is five logic operations on whole vectors. The costly population count, a table lookup per nibble plus a sum, runs once per 16 vectors instead of 16 times. Short inputs do not repay the final step.
Applies elsewhere: Web / backend: Hamming distances of long binary embeddings in WebAssembly. • Native / systems: Similarity search over fingerprints and bitmap index counts. • Audio / DSP / graphics: Majority votes and bit-plane sums over many one-bit images. • Embedded: Bit-sliced debouncing of 32 inputs at once uses the same adders as vertical counters.
Watch out: CPUs with a vector population count instruction do not need it. Choose the group size to fit the buffer length, or the tail dominates. Measured for this catalogue on a Ryzen 9 7900X: with a vector popcount instruction the plain loop was 1.4x to 3.2x faster; at 64 to 96 words, a byte-table count was 1.1x to 1.3x faster.
Seen in CRoaring: b8e536ddb2 2016-08-02 Changed the vector population counts to this scheme, named Harley-Seal, with groups of 16. • ed1a4c7557 2016-01-05 Earlier the count had already been joined with the vector operation in one loop.

### croaring-066 — Decode bits to indices with a compress and a store of exactly the valid lanes
Lens: simd · Source: CRoaring
Principle: Keep a vector holding 0 to 63, pack the entries whose bit is set in the word, widen, add a running base and store them. Compute only as many output blocks as there are values, and use a mask so the store writes no extra lane.
Why it is faster: The time per word no longer depends on where the bits are. With exact stores the caller needs no padding, and the last values do not drop to a scalar loop. Computing all blocks for a word with two bits had made the first version slower than scalar.
Applies elsewhere: Web / backend: Not available in WebAssembly; use the byte-table version there. • Native / systems: Selection vectors in databases and filters on columns. • Audio / DSP / graphics: Compact visible instances or live particles from a bit mask. • Embedded: Vector cores with predication, such as RISC-V V, offer a compress instruction.
Watch out: Compressing directly to memory can be much slower than compressing in a register and storing. Compare the two on each CPU. Measured for this catalogue on a Ryzen 9 7900X: with one bit in 256 it ran at 0.37x to 1.04x of the bit loop.
Seen in CRoaring: 844096ccf9 2026-08-26 At 256 values per bitmap: 2.91 ns per value scalar, 6.93 before, 2.95 after. At 4096: 0.54, 0.54 and 0.37. Converting one real data set became 2.23 times faster. • 17bb86bf71 2026-11-03 Stops once the known number of values has been written, and processes four words at a time without capacity checks while there is room.

### croaring-067 — Get neighbour values with an overlapping load instead of a carry
Lens: simd · Source: CRoaring
Principle: If each element needs the one before it, load a second vector from an address one element earlier. The previous value then comes from memory and not from the last iteration. Only the first block, with nothing before it, needs special treatment.
Why it is faster: Carrying the last lane across iterations needs a cross-lane shuffle and makes each iteration wait for the one before. Two unaligned loads are independent, so the loop unrolls freely.
Applies elsewhere: Web / backend: Delta or edge detection over typed arrays: read `x[i]` and `x[i - 1]`, do not keep a "last" variable. • Native / systems: Token boundary detection over byte classes, and delta encoding. • Audio / DSP / graphics: First-order differences and FIR filters read shifted copies of the input. • Embedded: On cores where unaligned loads trap or are slow, keep the carry.
Watch out: Loads that cross a cache line cost a little more. The trick only works if the input is not being overwritten in place. Measured for this catalogue on a Ryzen 9 7900X: in a native build it gained at most 1.2x and ran at 0.27x to 0.60x on 64 words, because the compiler vectorised the carry loop itself.
Seen in CRoaring: 1eccf090e4 2026-12-12 Loads the preceding words from one word back, which removes the carry state from the run counter.

### croaring-070 — Decode with the fast narrow kernel into scratch, then widen
Lens: simd · Source: CRoaring
Principle: If a well-tuned kernel produces 32-bit output and 64-bit output is needed, decode into a small scratch buffer with it and widen in a second loop. Do this only where the fast kernel is available.
Why it is faster: Decoding is the hard part and widening is trivially vectorised. Two fast passes in L1 beat one slow pass that handles values singly. Without the vector kernel, decoding directly to the wide type is better, as it saves the second pass.
Applies elsewhere: Web / backend: Decode to `Uint32Array` in WebAssembly and convert to the final type in JavaScript. • Native / systems: Reuse one narrow integer decoder for several output types. • Audio / DSP / graphics: Decode samples to 16-bit integers with the codec's kernel and convert blocks to float afterwards. • Embedded: Let a hardware decoder write to a line buffer and expand it on the way to the frame buffer.
Watch out: The scratch buffer must fit in L1 and should not be cleared per block.
Seen in CRoaring: 70999a371c 2026-11-03 Bulk export of 64-bit bitmaps: for 1M values in a universe of 8M, 1.9 to 0.49 ns per value with AVX-512 and 1.5 with AVX2.

### croaring-073 — Keep flat side arrays for whole-collection passes over a tree
Lens: memory-layout · Source: CRoaring
Principle: If objects are found through a tree but some operations visit all of them in any order, keep a dense array of pointers plus a parallel array of small type tags. Run these passes over the arrays and skip empty slots.
Why it is faster: Walking a tree is a chain of dependent loads. An array scan is sequential, so the prefetcher works and the misses on the objects overlap. The tag array avoids reading a header only to learn the type.
Applies elsewhere: Web / backend: Keep an array of all nodes beside a nested tree for global passes such as totals or cleanup. • Native / systems: Object pools: destroy or checkpoint by walking the pool, not the graph. • Audio / DSP / graphics: Update all scene nodes from a flat array sorted by depth instead of recursing. • Embedded: Walk a static task table rather than linked lists of tasks.
Watch out: The two structures must be updated together. Write both through one helper, and compact when slots become mostly empty.
Seen in CRoaring: 8ef21ab1fa 2026-08-21 Added the parallel type array so that the 64-bit cardinality sums over slots instead of walking the tree. • a786ea5914 2026-12-01 Freeing scans the slots: 4096 containers went from 233 to 188 µs. When most slots are empty it loses, 3.3 against 2.2 µs for 64 containers in 4096 slots.

### croaring-075 — Use indices for links so that a copy is a block copy
Lens: memory-layout · Source: CRoaring
Principle: If nodes refer to each other by index into arrays and not by pointer, a clone is one block copy per array. Rebuilding by inserting every key is not needed. When the source is mostly free space, rebuild after all, so the copy does not inherit the waste.
Why it is faster: A block copy runs at memory bandwidth with no branches, while reinsertion walks the tree and may grow the arrays for each key. Indices stay valid at any base address, and with 32 or 48 bits they can also carry a type tag.
Applies elsewhere: Web / backend: Trees in typed arrays can be cloned with `slice` and sent to workers without serialization. • Native / systems: Snapshots of indexes, ASTs and scene graphs in arenas become a single copy. • Audio / DSP / graphics: Duplicate a scene or patch graph per frame by copying its node array. • Embedded: Save a linked structure to flash directly, since indices do not depend on addresses.
Watch out: Growing the node array moves the nodes. Any raw pointer into it must be computed again after an insertion.
Seen in CRoaring: f30bfa9084 2025-02-28 Moved tree nodes into arrays addressed by index and type, which also made the tree serializable as is. • 20cf641479 2026-10-29 Copies 64-bit bitmaps without rebuilding the tree. • d54c0fc823 2026-11-06 Rebuilds a compact copy when fewer than half of the slots or leaves are in use.

### croaring-076 — Move the input to the end of its own buffer and merge toward the front
Lens: memory-layout · Source: CRoaring
Principle: To merge a second list into an array with spare room, first move the array's content up by the length of the second list. Then merge forward from the moved content and write from the start. Output can never overtake the unread input.
Why it is faster: The write position is at most the number of values consumed from both lists. The unread part of the first list starts at the second list's length plus the values consumed from it, which is always at least as far. So the merge needs one block move and no second buffer.
Applies elsewhere: Web / backend: Merge new sorted items into a preallocated typed array with `copyWithin` and one pass. • Native / systems: Merge steps in external sort and gap buffers can avoid the second buffer. • Audio / DSP / graphics: Combine a short sorted event list into a long one inside a fixed track buffer. • Embedded: Merge two sorted tables when RAM has no room for a third.
Watch out: Vector merges write whole registers past the current end, so the safety argument has to be redone for the block size. Measured for this catalogue on a Ryzen 9 7900X: for 3 or 4 new keys it ran at 0.09x to 0.15x of plain inserts; with more keys it tied with merging into a new array.
Seen in CRoaring: d6f3a0fdee 2016-04-23 In-place union of a list into a run container moves the runs to the end of their buffer first. • 84fe3c8b0b 2023-03-14 In-place vector intersection writes over its first input and keeps a few values in a temporary until it is safe to store them.

### croaring-077 — Give tree nodes a layout that fits their number of children
Lens: memory-layout · Source: CRoaring · Also: ScyllaDB
Principle: Use several node formats: small sorted key arrays for few children, an index table for a medium number, and a directly indexed array for many. Convert when the count crosses a limit. Collapse chains with only one child into a stored prefix.
Why it is faster: A 256-way array for two children wastes kilobytes and cache lines, while a sorted array is slow for many. Matching the layout to the count keeps each step to one or two lines, and the wide radix keeps the tree shallow. Every operation needs code for all formats.
Applies elsewhere: Web / backend: Route or prefix tries: small nodes as arrays, large ones as maps. • Native / systems: In-memory indexes, IP routing tables and symbol tries. • Audio / DSP / graphics: Sparse voxel trees with bit-mask nodes for few children and dense bricks for many. • Embedded: Compact command tries in flash: a linear list for few options, a table for many.
Watch out: Grow and shrink limits should differ slightly, or a node at the limit is converted back and forth.
Seen in CRoaring: 0225f2107d 2024-01-08 Added an adaptive radix tree with nodes for 4, 16, 48 and 256 children for the high 48 bits of 64-bit values. • f4bb67a16d 2024-01-20 Medium nodes track their free child slots in a bit mask, so an insert takes the lowest set bit without a search, and new nodes need no cleared child array. • Also seen in ScyllaDB (scylladb-061): a5bd68ae5d 2021-02-15 Introduced a radix tree with 7-bit digits. Nodes grow through several layouts: digits plus values for sparse ones, a plain array for dense ones. A node with one child is left out and its child keeps the skipped prefix. The message says that inner nodes take about 1% of the memory and therefore always use the direct form.

### croaring-083 — Make the iterator a plain value that caches its current block
Lens: allocation · Source: CRoaring · Also: Tantivy
Principle: Let the caller hold the iterator on its own stack and initialise it in place. Store the resolved block pointer, block type and key prefix in it, so each step works without going back to the parent.
Why it is faster: No allocation is needed to start a short iteration. Each step skips three indexed loads and an unwrapping test that would give the same answer for all values of a block.
Applies elsewhere: Web / backend: Hoist `this.data[this.page]` into a cursor field that changes only at page boundaries. • Native / systems: Cursors for ropes, deques and B-trees should cache the current leaf. • Audio / DSP / graphics: Sample readers over chunked storage keep a pointer into the current chunk. • Embedded: A log reader keeps the current sector's base address and end.
Watch out: Exposing the struct fixes its size in the binary interface. Changing the parent during iteration leaves the cached pointers dangling.
Seen in CRoaring: 57b89bd151 2017-02-15 Added the container pointer, type code and high bits to the iterator. • 327d1cd40a 2017-02-15 Tuned the interface so that iterators can live on the stack. • 387166048f 2017-02-15 An earlier step: the caller provides the iterator object, and it stores the end of the current run. • Also seen in Tantivy (tantivy-017): a4002622f8 2021-05-18 Merges read the document store through an iterator. Around 8% of the merge time had gone into index lookups. Merging a sorted index went from 24 to 19 s and an unsorted one from 15 to 13.5 s.

### croaring-086 — Combine many inputs smallest first with a heap
Lens: scheduling · Source: CRoaring
Principle: When merging many sets with a pairwise operation, keep them in a min-heap by size, take the two smallest, combine them and push the result back. Reuse an intermediate result as the destination, since nobody else owns it. The operation must be associative and commutative.
Why it is faster: Each element is copied once per merge it takes part in. Folding everything into one growing result sends the early elements through every step. Pairing small with small keeps big results out of most merges, as in Huffman coding. The heap adds overhead and more live intermediates.
Applies elsewhere: Web / backend: Merge many small JSON or CSV shards pairwise by size before joining the large ones. • Native / systems: LSM compaction and external sort choose the smallest runs first for the same reason. • Audio / DSP / graphics: Merge many small dirty rectangles or mesh batches before touching the big ones. • Embedded: Combine short log fragments first when RAM limits how many can be open.
Watch out: The project's own README advises the heap version only after a benchmark shows a good margin, since it uses more memory. Measured for this catalogue on a Ryzen 9 7900X: on 4096 values in 512 lists, concatenating and sorting was 2.9x to 3.9x faster; on large dense inputs, a bitmap accumulator was 2.4x to 13.5x faster.
Seen in CRoaring: 2c4ef3ece3 2016-04-29 Added the heap-based many-way union. Two temporaries are merged by consuming both, moving their containers instead of copying them.

### croaring-091 — Re-measure size cutoffs whenever a kernel changes
Lens: observability · Source: CRoaring
Principle: A cutoff between two implementations is a measurement frozen in code. When either side is improved, run the crossover benchmark again, through the real entry point and with each kernel forced. Remove the cutoff if one side now wins everywhere.
Why it is faster: An outdated gate sends work to the slower path, and no kernel benchmark shows it. Removing it also removes a branch and the count needed for it.
Applies elsewhere: Web / backend: Review "use a worker above N items" limits after changing the algorithm or the runtime. • Native / systems: Parallel grain sizes, hash-versus-sort choices and copy thresholds all age. • Audio / DSP / graphics: Direct-versus-FFT and CPU-versus-GPU limits change with each generation. • Embedded: Repeat DMA-versus-CPU measurements after changing the clock tree or the memory layout.
Watch out: Micro-benchmarks of a kernel alone miss allocation and dispatch. Always include one end-to-end case.
Seen in CRoaring: 844096ccf9 2026-08-26 An improved decoder beat the scalar loop at every tested size, so one gate was removed. Another was added at 1024 values. • 39b2f6c6fa 2026-11-03 That second gate turned out to be wrong: a union of 200 sparse bitmaps had become 1.42 times slower. Removing the gate recovered all of it. • 8ef0eb3976 2025-10-01 Switched off a wide-vector sum that was not faster than the narrower one.

### croaring-092 — Benchmark varied inputs, skewed shapes and each path by force
Lens: observability · Source: CRoaring
Principle: Cycle through many different inputs so the branch predictor cannot learn them. Cover unequal sizes and clustered layouts, and time each implementation both forced and through the dispatcher, with the same buffers. Rebuild unchanged code to see how large the noise is.
Why it is faster: Repeating one small input lets the predictor memorise it, so branchy code looks better than it is. Testing only equal sizes hides regressions in tails and in dispatch. Code placement alone can move results by more than the effect being studied.
Applies elsewhere: Web / backend: Load tests need varied keys, or caches and predictors make them look too good. • Native / systems: Randomise link order or alignment to separate layout effects from real gains. • Audio / DSP / graphics: Test silence, noise and real material, and odd block sizes. • Embedded: Measure from flash and from RAM, with cold and warm caches.
Watch out: More dimensions mean longer runs. Keep a short set for each change and the full matrix for releases.
Seen in CRoaring: 3e044c051a 2016-01-27 "Repeats are bad. They make branch predictions easy." • a999279fd4 2026-08-01 A regression with unequal sizes had been missed, since every table in the original change used equal sizes. • 39b2f6c6fa 2026-11-03 Added a benchmark with forced decoders, three layouts and inputs cycled across many containers. • 12bfc57414 2026-11-03 Gave the forced kernels the same exact-size buffer as the library, so the comparison is fair. • 844096ccf9 2026-08-26 Unrelated benchmarks moved by up to 1.5 times, and a rebuild of unmodified source showed the same swings.

### croaring-094 — Offer cheap statistics about the internal representation
Lens: observability · Source: CRoaring
Principle: Provide a call that reports how many blocks of each kind exist, how many elements they hold and how many bytes they take. Compute it from the block headers, without decoding any data.
Why it is faster: Speed in an adaptive structure depends on the mix of representations, which users cannot see from outside. With the numbers at hand, one can tell whether a slow case comes from many tiny blocks or from a missed conversion.
Applies elsewhere: Web / backend: Expose hit rates and entry sizes per cache tier, not only the total. • Native / systems: Allocators and storage engines that report occupancy per size class or level. • Audio / DSP / graphics: Report counts per tile type or voice state next to the frame time. • Embedded: Keep high-water marks and pool usage in a small readable struct.
Watch out: Keep the call free of side effects. Statistics that trigger lazy repairs change the thing being measured.
Seen in CRoaring: 7fa04a6602 2016-06-08 Added the statistics call with counts, values and bytes per container kind. • 659b4a8f6e 2024-05-14 Made this call itself faster later on.
