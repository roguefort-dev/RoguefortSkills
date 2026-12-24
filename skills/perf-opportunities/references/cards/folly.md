# Folly — technique cards (70)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### folly-NNN " folly.md

### folly-001 — Count displaced keys per bucket instead of leaving tombstones
Lens: algorithms · Source: Folly
Principle: In an open-addressed table, keep in each bucket group a small saturating count of the keys that wanted it but were placed further along. A miss stops at the first group whose count is zero, and an erase lowers the counts on its own probe path.
Why it is faster: Tombstones build up under insert/erase churn, lengthen every probe and force periodic rehashes. A counter behaves as a reference-counted tombstone that disappears when the last displaced key goes. The cost is one counter update per group passed while inserting or erasing.
Applies elsewhere: Web / backend: Caches with constant insert and evict traffic keep steady lookup time without scheduled rebuilds. • Native / systems: Flow tables and allocator maps under churn avoid stop-the-world rehashes. • Audio / DSP / graphics: Resource caches that load and drop assets for hours do not degrade. • Embedded: Avoids a rebuild that may not fit in RAM.
Watch out: The counter must saturate and then stay put. Wrapping or decrementing a saturated counter makes lookups miss keys that exist. Measured for this catalogue on a Ryzen 9 7900X: at 80% load under constant insert and delete, lookups of missing keys ran at 0.29x to 0.38x of tombstones with periodic rebuilds.
Seen in Folly: 93d49bcf9a 2018-03-13 F14 keeps one overflow count per 14-way chunk; `F14.md` describes it as a reference-counted tombstone that is cleaned up by erase, and says fewer than 1% of keys are missing from the first three chunks. • ede4525abe 2026-11-23 Rehash now writes the overflow byte only when a chunk really overflows. With chunk address and mask kept in locals, growth became 5% faster on average and up to 17%.

### folly-002 — Skip the duplicate check when the caller already knows the key is new
Lens: algorithms · Source: Folly · Also: hashbrown, HarfBuzz, Git
Principle: Offer an insert variant for callers that have proved the key absent, such as when copying a table or right after a failed lookup. Keep the check in debug builds.
Why it is faster: A generic insert first probes for the key. In a rebuild every such probe misses and walks to an empty slot, repeating work done by the placement itself. The variant performs only the placement.
Applies elsewhere: Web / backend: Loading a unique-key snapshot into a map does not need upsert. • Native / systems: Use it for rehash, clone and bulk load in every container. • Audio / DSP / graphics: Rebuild lookup tables from a deduplicated asset list this way. • Embedded: Avoids scanning flash twice when appending known-new records.
Watch out: A wrong caller silently creates duplicates that later erases will not remove fully. Restrict the variant to internal callers. Measured for this catalogue on a Ryzen 9 7900X: when doubling a table, putting unprobed items straight into one of their two possible groups was 1.2x to 3.7x faster than this variant. When a store is known to be empty, also write one bulk file in place of a file for each entry.
Seen in Folly: 4d5ff163a6 2026-07-28 Added a known-absent mode to the single-writer fixed hash map, used for rebuilding and for inserts into request-context tables after a check. • Also seen in hashbrown (hashbrown-008): 8d6c278366 2021-09-12 Adds insert_unique_unchecked; the message says a simple benchmark shows it about 30% faster than insert. • fb57217749 2024-09-12 Marks the function unsafe, because breaking the contract can upset other code that relies on the map. • Also seen in HarfBuzz (harfbuzz-033): 313b3057c3 2019-03-30 Introduced the sharing of equal objects in the serialiser. • bab8ec58b0 2022-11-21 Switched it off for the glyph program and subroutine arrays, about 8% according to the message. • Also seen in Git (git-065): 00bd6c3e46 2024-11-20 Uses the path for first transactions when names are moved to the format with single files; 100,000 names took 0.45 instead of 3.25 s, because they go directly into the packed file. • e4929cdf79 2024-11-20 Leaves out the checks against existing names in such a transaction: 472 to 86 ms and 453 to 95 ms for 100,000 names, in the two directions.

### folly-003 — Remember the lowest and highest non-empty shard
Lens: algorithms · Source: Folly · Also: ClickHouse
Principle: A sharded container spends most of its iteration and teardown time on shards that were never used. Track the range that holds data, and do not create a shard just to find it empty.
Why it is faster: The cost of `begin()`, `clear()` and destruction becomes proportional to used shards rather than to the shard count. Maintaining the bounds costs a compare on insert. Bounds may stay wider than necessary after erases without harm.
Applies elsewhere: Web / backend: Partitioned caches created per tenant are often empty. • Native / systems: Apply to page-table levels, segment directories and slot arrays. • Audio / DSP / graphics: Track the first and last active track or tile. • Embedded: Keep the high-water mark of a static table to shorten scans.
Watch out: With concurrent inserts, publish the shard before widening the bounds, and let readers tolerate a missing shard. The same bounds help any array indexed by a small key: merging or printing a 65,536-slot table walks only the used range.
Seen in Folly: 13e9943ee2 2021-12-09 ConcurrentHashMap tracked these bounds: `begin()` on an empty map went from 689 to 6 ns, and constructing plus destroying an empty map from 200 to 96 ns. • Also seen in ClickHouse (clickhouse-001): a7543cd361 2024-05-28 `FixedHashTable`, used to aggregate 8-bit and 16-bit keys, updates `min` and `max` in `emplace` and limits its iterators to that range. The commit says most cycles of a single-level merge went into testing empty cells when keys filled a small part of the 65,536.

### folly-004 — Move a hole through the heap instead of swapping
Lens: algorithms · Source: Folly · Also: Faiss
Principle: When replacing a heap's root, hold the new element aside, move the better child up into the hole at each level, and write the element once at the end.
Why it is faster: A swap is three moves per level, while a hole costs one. The held element also stays in a register, so each level compares with a register instead of reloading memory. Exceptions during the walk need care, because one slot is logically empty.
Applies elsewhere: Web / backend: Top-k and scheduling heaps in services. • Native / systems: Timer heaps and k-way merges replace the root all the time. • Audio / DSP / graphics: Event queues in sequencers gain the same way. • Embedded: Fewer writes also help when the heap lives in slow RAM.
Watch out: If comparison or move can throw, restore the held element before leaving. Library `pop` followed by `push` does twice the work of replace-root. Measured for this catalogue on a Ryzen 9 7900X: with 8-byte elements it only tied with swapping, 0.97x to 1.16x; 32-byte elements gained 1.1x to 2.1x. Without the id as second key, ties can keep another item than pop and push did.
Seen in Folly: 5c8a61928d 2025-08-12 Marked the heap comparison as unpredictable, so the compiler prefers conditional moves. • beb34fd14d 2026-06-11 Rewrote the heap sift in the digest merge this way. • Also seen in Faiss (faiss-002): 908812266c 2021-01-20 Added a replace-top operation to the heap utilities and used it in place of the pop and push pairs across the search code.

### folly-006 — Merge sorted runs into the consumer instead of a temporary array
Lens: algorithms · Source: Folly · Also: Tantivy, Lucene
Principle: When a merged sequence is consumed once in order, feed each element straight from the merge to the consumer. Use a two-way special case for two runs and a heap for more.
Why it is faster: Concatenating and sorting costs more compares and a buffer that is written and read again. A k-way merge costs log k compares per element and works from the inputs directly. The two-way case needs a single compare and no heap.
Applies elsewhere: Web / backend: Combine sorted pages from shards while streaming the response. • Native / systems: Compaction can write output while merging. • Audio / DSP / graphics: Mix sorted event lists straight into the render loop. • Embedded: Avoids a buffer as large as all inputs together.
Watch out: With floating-point accumulation, a different order of equal keys can change the last bits. Measured for this catalogue on a Ryzen 9 7900X: with 100 runs the heap merge ran at 0.48x to 1.02x of concatenating and sorting; a loser tree gained 1.6x to 2.9x. If ids are remapped on the way, verify that each input stays ascending, or the output is unsorted without an error.
Seen in Folly: 9f646cf00f 2018-04-23 Used pairwise in-place merges of sorted digests rather than a sort, going from O(km log km) to O(km log k). • 607bcab248 2025-05-29 Replaced those with a heap merge that feeds compression directly, without an intermediate buffer. • d429e73bc1 2025-05-29 Added a two-way special case. • Also seen in Tantivy (tantivy-020): d5e2842575 2026-09-29 Sorted segment merges had copied the positions of every document of a term into a vector before sorting. Memory grew with documents times positions, outside the configured budget. They now stream through a min-heap with one cursor per segment and one reusable buffer. • Also seen in Lucene (lucene-012): 50a1a78be5 2015-11-24 Merging fields with one dimension reads the sorted points of each segment in order through a priority queue. Before, all points were indexed again from scratch.

### folly-007 — Repair nearly sorted output while writing it
Lens: algorithms · Source: Folly
Principle: If a process emits values that are sorted except for rare small inversions, insert each value into place as it is written. A final full sort is then unnecessary.
Why it is faster: The usual case costs one comparison with the previous element, which is well predicted. A sort of already sorted data still does n log n work, or at least another pass. Worst-case cost is quadratic when the input is not nearly sorted.
Applies elsewhere: Web / backend: Log lines or metrics arriving slightly out of order. • Native / systems: Sequence numbers in reorder buffers. • Audio / DSP / graphics: Event timestamps with small jitter. • Embedded: Works in place without extra memory.
Watch out: Use it only when a rule bounds the disorder. Add a debug check that counts shifts. Measured for this catalogue on a Ryzen 9 7900X: on fully sorted output it only tied with a library sort that detects order; shuffled blocks of 100 ran at 0.38x to 0.81x.
Seen in Folly: f3fd539473 2025-05-29 T-digest compression dropped its final sort for such an insertion fix-up, which usually costs one comparison per element.

### folly-008 — Use a digest that is precise in the tails and coarse in the middle
Lens: algorithms · Source: Folly · Also: Apache Arrow
Principle: Represent a distribution by weighted centroids whose allowed weight shrinks near quantiles 0 and 1. A few hundred bytes to kilobytes then give good tail percentiles without knowing the value range.
Why it is faster: Fixed histograms need many buckets, or prior knowledge, to resolve P99.9. The biased sketch spends its memory where error matters. Replacing an arcsine scale function by a square root removes a costly call from the inner loop.
Applies elsewhere: Web / backend: Latency percentiles that must merge over many hosts. • Native / systems: Query planners estimating column distributions. • Audio / DSP / graphics: Track loudness or frame-time percentiles. • Embedded: Tail statistics in a small fixed memory budget.
Watch out: Results depend on merge order in the last digits. Do not compare digests for exact equality. Keep the exact smallest and largest value beside the digest, and drop NaN before adding.
Seen in Folly: 5e1a06aee1 2018-04-13 Added the T-digest with a square-root scale function instead of the arcsine of the paper. • 33e5e6c463 2022-04-21 Added a much smaller structure for the case where only a few fixed quantiles are ever asked for. • Also seen in Apache Arrow (arrow-014): 78b6620066 2021-01-28 Added this structure, called t-digest, for approximate quantiles. Two arrays of bins are used in turn, so a merge needs no allocation.

### folly-010 — Choose the set test by the size of set and text
Lens: algorithms · Source: Folly
Principle: To find the first character from a set, pick a method by input size: direct compares for tiny cases, vector set matching for small sets, and a table for large ones. Initialise the table lazily.
Why it is faster: Clearing a 256-byte table costs more than scanning a short string. A sparse set with two arrays needs no clearing, because a member is valid only if both arrays agree. Vector set matching handles 16 characters per step.
Applies elsewhere: Web / backend: Scan for stop characters in URLs and templates. • Native / systems: Lexers, path parsing and protocol scanners. • Audio / DSP / graphics: Membership of small id sets per event. • Embedded: Avoids clearing a table on each call.
Watch out: Reading uninitialised memory is undefined in some languages and reported by checkers. Runtime dispatch prevents inlining, which hurts very short strings. Measured for this catalogue on a Ryzen 9 7900X: clearing the 256-byte table beat the sparse set in every case, by 1.3x to 7.5x; two nibble tables were fastest at 1000 bytes.
Seen in Folly: 0671976313 2012-11-23 Used text instructions for small sets (over 10x faster in some cases) and the sparse, lazily initialised set elsewhere; notes a break-even point at 3–4 characters. • 8e49a65462 2025-03-18 Collected several scalar and vector versions as separate algorithms.

### folly-012 — Generate random numbers by hashing a counter
Lens: algorithms · Source: Folly
Principle: Keep only a counter and a key, and hash the counter for each draw. Any position in the sequence can be computed directly.
Why it is faster: The state is a few bytes instead of kilobytes, so there is nothing to seed, copy or miss in the cache. Independent streams need only different keys. Quality rests entirely on the mixing function.
Applies elsewhere: Web / backend: Per-request sampling that is repeatable from the id. • Native / systems: Parallel simulation without shared generators. • Audio / DSP / graphics: Noise per pixel or voice that can be evaluated in any order. • Embedded: Small state for devices with little RAM.
Watch out: Not suitable for keys or tokens unless the mixer is a proven cipher or hash. Measured for this catalogue on a Ryzen 9 7900X: in one long stream a small shift-and-rotate generator with 32 bytes of state was 1.2x to 1.4x faster.
Seen in Folly: 65d5cf78b1 2025-07-25 Added an engine that hashes an incrementing counter and holds only that and the hash function.

### folly-014 — Do not maintain state that is about to be destroyed
Lens: laziness · Source: Folly
Principle: In destructors and overwriting paths, leave out flushes, resets and bookkeeping whose result nobody will read. Construct directly into the storage when it is known to be empty.
Why it is faster: Generic operations such as clear or move-assign first bring the old state into order. When the object is dying or known empty, those loads, branches and stores have no effect. Compilers can remove them only if they see the whole lifetime.
Applies elsewhere: Web / backend: Drop caches wholesale at shutdown rather than evicting entry by entry. • Native / systems: Arena resets and process exit paths. • Audio / DSP / graphics: Replace a preset's state rather than resetting and then filling it. • Embedded: Skip clearing buffers that will be overwritten completely.
Watch out: Check for outside observers of the state, such as an external cache pointing back at the object.
Seen in Folly: 38f07639c9 2018-05-01 Future references avoid a swap in their move constructor, which also releases memory earlier. • ce1d954852 2026-07-15 The IOBuf queue destructor no longer flushes its write cache in the usual case. • 232a66c36d 2026-10-08 A coroutine task writes its executor into the empty slot by construction instead of move-assignment. • 00e55b3142 2026-11-02 Cloning a buffer into a destination no longer builds and moves a temporary.

### folly-015 — Do not read data in the constructor
Lens: laziness · Source: Folly
Principle: Constructing a reader should set pointers only. Load the first word when the first operation needs it, because that operation may jump elsewhere.
Why it is faster: Each eager load may be a cache miss on data that is never used. Many readers are opened and then moved to a distant position at once. The operations must accept the state "nothing loaded yet".
Applies elsewhere: Web / backend: Open cursors without running the query. • Native / systems: Iterators over compressed blocks and files. • Audio / DSP / graphics: Open a clip without decoding until it is positioned. • Embedded: Do not power up a peripheral until it is used.
Watch out: Errors move from open to first use. Keep the not-loaded test out of the inner loop.
Seen in Folly: 6f97a09f24 2019-10-25 Elias–Fano and bit-vector readers stopped reading the first word when they are constructed. • c9c5564232 2020-06-30 They also no longer need the last value of the list, which had cost an access to its end.

### folly-017 — Return an input unchanged when a merge has nothing to add
Lens: laziness · Source: Folly · Also: esbuild, Apache Arrow
Principle: When combining several handles, drop empty and repeated ones first. If one is left, return it instead of creating a combined object.
Why it is faster: A merged object costs an allocation, registrations with each source and an extra hop on every check. In layered code most layers pass the same handle or none. Comparing pointers is nearly free.
Applies elsewhere: Web / backend: Combine abort signals, filters or header sets. • Native / systems: Union of bitmaps, ranges and dependency sets. • Audio / DSP / graphics: Skip a mixer node with a single input. • Embedded: Combine event masks only if they differ.
Watch out: The result may be the same object as an input, so callers must not modify it or rely on a new identity. For a value rebuilt from prefix and rest this gives a view, valid only while page and previous value live.
Seen in Folly: f87a4fa54b 2024-11-05 Merging cancellation tokens no longer allocates if tokens are empty or repeated; a merged state takes more than 350 bytes. • Also seen in esbuild (esbuild-043): 356ea17db8 2021-03-18 The joiner returns its byte slice directly when only one was added. • 28c72c0789 2021-05-15 A chunk with no references to other chunks keeps its first joiner; before, it was joined, split into pieces and joined again. • 8a602b8ca3 2021-05-15 When no path in the output can change length, the source map stays one allocation for the whole pipeline. Otherwise it is held as prefix, mappings and suffix slices of one buffer. • Also seen in Apache Arrow (arrow-121): 14a433aa65 2023-10-03 Prefix-compressed strings point into the page when the prefix is empty, and at the previous value when the suffix is empty. The message speaks of up to twice the speed. • 28ca876dc4 2023-04-09 Values of length-prefixed binary pages point into the input page; before, the bytes were copied to another buffer.

### folly-018 — Do per-item system set-up at first use
Lens: laziness · Source: Folly
Principle: When a pool reserves many items at once, delay costly set-up for each one until it is first handed out.
Why it is faster: A block for 100 stacks may serve a program that uses one. System calls for the other 99 cost time and kernel structures. Reserving address space together is still cheap.
Applies elsewhere: Web / backend: Open pooled connections on demand. • Native / systems: Thread stacks, arenas and file preallocation. • Audio / DSP / graphics: Create voice buffers when polyphony first reaches them. • Embedded: Enable peripheral clocks at first use.
Watch out: The first use becomes slower. Prepare items in advance if latency there matters.
Seen in Folly: 2aa61de13b 2015-06-04 Limited the number of guarded stacks, since each costs extra memory mappings. • a6692f12f1 2016-04-13 Fibre stacks get their guard page when first requested, not all 100 at creation.

### folly-019 — Honour exact reserve requests only when they are far from the current size
Lens: amortization · Source: Folly · Also: Cap'n Proto, libjxl
Principle: Give a one-time reserve the exact capacity it asked for, but keep geometric growth when the request is just above the present capacity. Repeated small reserves then stay linear overall.
Why it is faster: Exact sizing saves memory for one-shot builds. A loop that reserves `size + k` before each append would otherwise reallocate every time and copy quadratically. The guard band separates the two uses.
Applies elsewhere: Web / backend: Response builders that reserve per chunk are the classic victim. • Native / systems: Library containers should state whether reserve is exact. • Audio / DSP / graphics: Vertex or sample buffers grown per frame need the same guard. • Embedded: With fixed pools, reserve once at start and never in the loop.
Watch out: Exact sizing remains right for a final, known size. Offer it as a separate call rather than guessing.
Seen in Folly: b6a8eb2e3e 2014-07-15 Made `toAppend` reserve for its arguments, gaining about 10% on floats and up to 25% on strings and ints. • 853d5b59ba 2014-10-08 Withdrew that reservation three months later, because callers append in loops; the choice became a separate function. • e33794f7c6 2016-09-13 Removed a `reserve()` in JSON serialisation that caused O(n²) copying. • 3d169f4365 2019-01-02 F14 rounds to an exact bucket count only when the request differs by at least 1/8 from the current one, which avoids quadratic behaviour. • Also seen in Cap'n Proto (capnp-012): 85fe13721a 2022-10-03 `Vector::reserve()` now at least doubles the capacity when it has to grow. • Also seen in libjxl (libjxl-083): 688f915ae9 2021-08-23 A fuzzer found slow decoding of patches. The message explains that the reserve call in the loop does not double and made the loop quadratic. The reserved size now doubles up to the limit, and the rest is given back at the end.

### folly-021 — Sweep dead entries only when a fixed fraction may be dead
Lens: amortization · Source: Folly
Principle: When members of a list expire independently, do not scan the list at each expiry. Count possible expiries, and sweep when the count reaches a fraction of the list.
Why it is faster: One full scan for each departure makes teardown of n members quadratic. Waiting for n/4 departures spreads each scan over many events, so the amortised cost is constant. The list may be up to a third larger than the live set.
Applies elsewhere: Web / backend: Clean up subscriber lists of a publish/subscribe hub. • Native / systems: Weak-reference tables, tombstoned logs and handle lists. • Audio / DSP / graphics: Remove finished voices or particles in groups. • Embedded: Postpone list compaction to a low-load moment.
Watch out: Dead entries keep some memory alive. Readers must tolerate them, and a list that stops changing keeps its last few. Measured for this catalogue on a Ryzen 9 7900X: from 1000 members, removing the expired entry at once through a stored list position was 2.2x to 8.5x faster.
Seen in Folly: 331b671331 2024-09-26 Observer cores sweep stale dependents only after a quarter may have expired, which made destruction amortised O(1).

### folly-022 — Buffer samples per thread or core and digest them in batches
Lens: amortization · Source: Folly
Principle: When folding one sample into a summary is expensive, append raw samples to a small local buffer. Sort and merge the buffer into the summary only when it is full or when someone reads.
Why it is faster: Appending is a store and an increment under a mostly private lock. The merge cost is divided over the whole batch, and sorting a batch is cheaper than placing each value on its own. Readers pay to collect the buffers.
Applies elsewhere: Web / backend: Latency metrics on each request. • Native / systems: Profilers and allocators that record sizes. • Audio / DSP / graphics: Collect per-block load figures and merge them off the audio thread. • Embedded: Buffer sensor samples, then update the filter once per batch.
Watch out: Memory grows with cores times metrics. Idle buffers hold samples that a reader must fetch.
Seen in Folly: 9e63a7555d 2018-04-18 Added `DigestBuilder`, a thread-safe buffer in front of the T-digest. • aeaa6cf952 2018-05-14 Cached which core-local buffer a thread uses. • c99ac9a9c9 2022-08-30 Sharded a histogram by CPU in the same manner. • 0a5271d088 2026-12-07 Reused scratch memory per stripe and allocated it lazily; it is about 26 KiB.

### folly-023 — Hold samples for the common divisor of all bucket widths
Lens: amortization · Source: Folly
Principle: A multi-resolution time series only has to place a sample in the right bucket. Accumulate samples while time stays in one cell of the greatest common divisor of all bucket widths, and then flush once.
Why it is faster: With a fine clock nearly every write used to have a new timestamp and defeated the write cache. Rounding time down to the common cell makes most writes an addition to two locals. Stored results are identical if readers flush first.
Applies elsewhere: Web / backend: Rate counters with 1-minute and 1-hour windows. • Native / systems: Any rollup store with several granularities. • Audio / DSP / graphics: Meter windows of several lengths updated once per common block. • Embedded: Reduces flash or display updates to once per cell.
Watch out: Buckets must have whole-tick widths. Folly falls back to one tick otherwise, and readers must call the flush before reading.
Seen in Folly: 9d2acc3766 2025-10-15 `MultiLevelTimeSeries` computes that divisor at construction, so for example one second of samples is cached although the clock runs in milliseconds.

### folly-025 — Return queue capacity in batches
Lens: amortization · Source: Folly
Principle: In a bounded queue, let producers count what they add and consumers count what they remove. Consumers return the freed capacity only after a threshold, such as a tenth of the capacity.
Why it is faster: Producers and consumers then write separate lines most of the time and meet once per batch. Producers add first and undo on overshoot, which scales better than a compare-and-swap loop. The limit becomes approximate by the size of the threshold.
Applies elsewhere: Web / backend: Flow-control windows and quota systems use the same batching. • Native / systems: Admission limits on memory or outstanding I/O. • Audio / DSP / graphics: Report ring-buffer consumption once per block. • Embedded: Return USB or DMA credits in groups.
Watch out: Small capacities make every step a transfer. Do not use it where the limit has to be exact.
Seen in Folly: 17c08956e0 2017-12-14 Added `DynamicBoundedQueue`; its header describes debit, credit and transfer counters with a transfer at one tenth of the capacity.

### folly-028 — Skip the restore step between tasks with the same context
Lens: amortization · Source: Folly · Also: oneTBB, OpenBLAS
Principle: When consecutive tasks need the same ambient state, change it only when the next task differs. Restore the original state once at the end.
Why it is faster: Setting and resetting the state for each task runs hooks and reference counting twice per task. Work for the same request is usually adjacent, so a pointer compare avoids most of it.
Applies elsewhere: Web / backend: Reuse tenant or locale settings between adjacent jobs. • Native / systems: Privilege, file-system or profiler context in pools. • Audio / DSP / graphics: Sort draws by state, and change state only on a difference. • Embedded: Keep bus settings between transfers to the same device.
Watch out: Code that runs between tasks sees the last task's context. A task that throws must not skip the final restore. This also fits the floating-point control register; compare only the bits you set, since status bits change by themselves. Special matrix units and vector modes are such a state too: switch them on once around the job, and use plain code for tiny jobs.
Seen in Folly: 9b6edfac49 2024-05-01 The serial executor stopped resetting the request context between related tasks. • 08a2651bbf 2024-06-14 Did the same in `EventBase`. • Also seen in oneTBB (onetbb-019): 51c0b2f7 2020-09-25 Source import. src/tbb/scheduler_common.h, context_guard_helper: used in the bypass loop, whose comment warns that it is on the hot path; it compares the settings directly and calls set_env only on a difference. • Also seen in OpenBLAS (openblas-033): 88154ed02d 2021-10-17 The tile configuration of a product for 16-bit floats is loaded before the loop over columns and not in each pass; steps that need another configuration are handled apart. • d3182e870e 2026-10-22 All panel copies run in one call in streaming mode; before, the matrix unit had to read back lines that lay in the L1 cache of the core. • 88e6201cc3 2026-10-21 Products of fewer than 10,000 multiply-adds stay away from the matrix unit; for size 8 the message gives about 150 ns against about 20 ns.

### folly-034 — Refresh the CPU number only once in a while
Lens: caching · Source: Folly
Principle: If a slightly old CPU number costs only performance, cache it in thread-local storage and refresh it after a fixed number of uses.
Why it is faster: Asking for the CPU took about 12 to 20 ns in these measurements, more than the update it was meant to speed up. A countdown in thread-local memory costs about one nanosecond. Threads rarely migrate within a few dozen calls.
Applies elsewhere: Web / backend: Cache tenant limits or a coarse time in the same way. • Native / systems: Any hint that is costly to read and safe when stale. • Audio / DSP / graphics: Cache the system load or device latency per block. • Embedded: Poll slow sensors at a lower rate than their use.
Watch out: Never use the cached number where correctness depends on running on that CPU.
Seen in Folly: 5569e6fa60 2015-02-06 First cache: detects context switches through a coarse clock, from about 20 to 6 ns. • 03fe7209f9 2018-10-04 Second cache: reuse for 32 calls, from 12 to about 2 ns on average. • c158e7e907 2026-12-03 Reads the CPU number from the restartable-sequence area that the kernel keeps in thread memory, where that is available.

### folly-037 — Cache a yes/no fact in one three-valued byte
Lens: caching · Source: Folly · Also: HarfBuzz
Principle: Store unknown, yes and no in a single static byte. A sign test answers the common case, and an outlined function computes the unknown one.
Why it is faster: A guarded lazy static needs a load of the guard and another of the value, possibly from two cache lines, and it places a large slow path in every caller. One byte needs one load and one compare. Computing the fact twice in a race is harmless.
Applies elsewhere: Web / backend: Feature flags that are fixed for the process. • Native / systems: CPU feature tests, environment settings and optional libraries. • Audio / DSP / graphics: Denormal or vector support tests. • Embedded: Hardware revision tests.
Watch out: Only for facts that do not change and whose detection may run twice. Tables of results need proper publication. Inside a loop, keep the answer in three states: not asked, yes, no.
Seen in Folly: 13de7740c5 2016-02-17 Put an atomic flag in front of the library's call-once routine. • 73f67d4200 2023-01-27 Used for the test "is this allocator active", which is called on nearly every allocation path. The first landing had been reverted. • 7ba53539b5 2023-07-28 Later fix: the byte must be a signed type, because plain characters are unsigned on ARM. • Also seen in HarfBuzz (harfbuzz-046): 621c49cb86 2017-10-04 Remembered whether the base of a ligature may be skipped while components are matched. The message says that this turns a quadratic search into a linear one.

### folly-038 — Remember the result of an expensive but stable comparison
Lens: caching · Source: Folly
Principle: If a comparison's outcome cannot change for a pair of objects, cache it under their identities. Include a generation number so that reused addresses do not give false hits.
Why it is faster: Comparing type descriptions across libraries may compare strings. A cached entry needs two integer compares. The generation costs one counter increment per object creation.
Applies elsewhere: Web / backend: Cache schema compatibility between two versions. • Native / systems: Dynamic casts, interface queries and plug-in checks. • Audio / DSP / graphics: Cache format compatibility between connected nodes. • Embedded: Cache the result of a device identification.
Watch out: Without the generation number, a new object at an old address gets a wrong answer.
Seen in Folly: 4432c46e4b 2026-09-10 The fibre manager caches whether its local type matches, in place of a string compare on every access.

### folly-039 — Keep expensive lookups in a cache that outlives the call
Lens: caching · Source: Folly
Principle: If a function builds a cache, uses it once and drops it, move that cache to process scope. Bound its size and define when entries become invalid.
Why it is faster: Every call otherwise starts cold and repeats the costly set-up, such as opening and mapping files. Repeated calls ask for largely the same items. The shared cache needs synchronisation.
Applies elsewhere: Web / backend: Compiled templates, schemas and regular expressions. • Native / systems: Debug information, font and locale data. • Audio / DSP / graphics: Shader and filter design caches. • Embedded: Keep decoded configuration in RAM between calls.
Watch out: Unloaded libraries make cached addresses wrong. Avoid locks in it that a crash handler could need.
Seen in Folly: 72cf4378c3 2018-01-26 Added a stack-trace printer that caches symbol lookups. • 87916f9526 2026-08-26 The string version had built a new file cache per call and so remapped every object; it now uses shared caches.

### folly-040 — Convert several decimal digits per step with small tables
Lens: lookup-tables · Source: Folly · Also: yyjson, Velox, Go
Principle: Produce two digits per division from a 200-byte table of "00" to "99". For parsing, look up each digit already multiplied by its place value and add four at a time.
Why it is faster: Division or multiplication by ten is a dependent chain with one step per digit. Handling pairs halves the chain. Preshifted tables replace the multiplications by independent loads, and an invalid character shows up as a large value in the sum.
Applies elsewhere: Web / backend: Parse numeric columns, timestamps and content lengths. • Native / systems: Number formatting in databases and loggers. • Audio / DSP / graphics: Parse text-based meshes or automation data. • Embedded: Pair tables fit in flash and avoid slow division.
Watch out: Tables compete for the first-level cache in real programs. Prefer small ones, and measure inside the whole application. Measured for this catalogue on a Ryzen 9 7900X: with mixed lengths of 1 to 10 digits, table parsing ran at 0.82x of the plain loop, and pair formatting only tied. Below 10000, (value * 5243) >> 19 is exactly value / 100 in 32-bit arithmetic. A table of all four-digit groups needs fewer divisions still, and numbers below 10,000 are slices of it, but it fills 40 KB of cache.
Seen in Folly: b384b6bc5c 2012-06-12 Parsed four digits per step with 2 KB of preshifted tables, removing about 75% of the multiplications; 27% more throughput on average over 1 to 19 digits. • 43bdc5d7d0 2012-07-10 Noted that large tables lost to simple code on long numbers, which it attributed to cache misses. • Also seen in yyjson (yyjson-036): e6a8caae2b 2020-10-08 digit_table holds "00" to "99"; helpers for 4, 8 and 1 to 8 digits use 5243 >> 19 for a division by 100 and 109951163 >> 40 for a division by 10000. Larger values are first divided by 100000000. • be676e01c7 2020-12-13 Adds multiply-shift forms for the leading part of a 17-digit significand. • Also seen in Velox (velox-071): c0bcd46019 2026-11-30 Decoding of integers stored as strings: between 1.57 and 2.59 times faster in the five cases of the message; numbers under 10,000 point into a static table, larger ones are written backwards four digits per division. • Also seen in Go (golang-066): bc8b9b23ca 2017-03-09 Returns constant strings for 0 to 99; formatting a small number goes from 29.6 to 3.3 ns and needs no allocation. One of the rows for larger numbers gets 1.58% slower. • 8378276d66 2025-10-17 Replaces several copies of decimal conversion with different partial optimizations by one function that works on pairs of digits. Numbers with 7 to 9 digits improve by 4.30% to 38.90% on the nine systems listed; some float formats get slower, by up to 14.34%.

### folly-042 — Compare directly when a container holds at most one element
Lens: branching-fast-paths · Source: Folly
Principle: If a hash table has zero or one entries, answer a lookup by comparing with that entry and never compute the hash. Arrange the test so that ordinary tables pay one extra branch only.
Why it is faster: Hashing a string and loading a chunk costs far more than one comparison. Many tables in real programs are empty or hold one item. The size test is well predicted per call site, and nesting the empty test inside it keeps the common path short.
Applies elsewhere: Web / backend: Header or parameter maps are often empty; skip hashing the name. • Native / systems: Attribute maps on syntax nodes often have a single entry. • Audio / DSP / graphics: Per-voice modulation maps commonly hold zero or one routing. • Embedded: Avoids a slow software hash on parts without a multiplier.
Watch out: It hides a broken hash function in tests with one element, and callers that rely on the hash being called will be surprised.
Seen in Folly: 6380398bdb 2025-11-26 F14 stopped hashing the needle when the table holds at most one item. • 7e50d1042c 2026-01-06 Nested the empty test so a table with more items runs a single extra branch and no size shift.

### folly-043 — Let the find-first-set result double as the emptiness test
Lens: branching-fast-paths · Source: Folly
Principle: Counting trailing zeros of an empty mask can be defined to give the word width. One comparison of the result with the number of real slots then tests both "no match" and "match in the unused bits".
Why it is faster: Two operations, a mask and a zero test, become one compare, and the index needed next is already in a register. Modern count instructions define the zero case, so no extra branch is needed.
Applies elsewhere: Web / backend: Scan bitmap free lists or feature bitmaps with one test. • Native / systems: Use it for parsers that turn a vector compare into a match position. • Audio / DSP / graphics: Find the first active voice in an activity mask. • Embedded: Pending-interrupt scans get the index and the test in one step.
Watch out: Older bit-scan instructions leave the result undefined for zero. The raw mask may only have junk above the real slots, never below. Measured for this catalogue on a Ryzen 9 7900X: it mostly tied with the mask and zero test, 0.94x to 1.11x in arrays of masks.
Seen in Folly: ed5aad38cf 2026-03-06 F14 folded the slot mask into the branch as `firstSet < 14`: 1.49% faster finds on average, with inserts 0.51% slower. • 018c4904ee 2026-06-30 Cached the count in the mask iterator, so the following step does not compute it again.

### folly-044 — Choose branching or branch-free search by predictability and cache state
Lens: branching-fast-paths · Source: Folly · Also: QuestDB
Principle: A branch-free binary search avoids mispredictions but makes each load wait for the previous comparison. A branching search speculates ahead. Offer both and pick by data: branch-free for hot, random lookups, and branching for cold or predictable ones.
Why it is faster: A conditional move turns control dependence into data dependence. In cache, that saves about half a misprediction per level. Out of cache, speculation acts as a prefetcher and the branching form overlaps misses.
Applies elsewhere: Web / backend: Skewed key popularity makes branches predictable and favours the plain form. • Native / systems: Provide a tag or parameter at the call site rather than a global switch. • Audio / DSP / graphics: Table lookups with slowly moving inputs are predictable. • Embedded: Cores without speculation always gain from fewer branches.
Watch out: Benchmarks with uniformly random keys in a small hot array favour one side only. Test cold arrays and real key sequences too. Halve a length and move only the base, so the number of steps depends on the length alone.
Seen in Folly: 6426634a77 2026-11-30 Made branch-free search the default in the sorted vector types; a random lookup among 256 entries had cost about 5 mispredictions. • 68eba3ec57 2026-12-14 Restored the branching default two weeks later, because probe loads serialise for cold or predictable lookups; the branch-free form stayed as an option. • Also seen in QuestDB (questdb-046): f88b088598 2021-07-09 Added branch-free lower and upper bounds with prefetch of both next middles for searches in index blocks and row lists.

### folly-045 — Merge several validity checks into one compare
Lens: branching-fast-paths · Source: Folly
Principle: If a fast path has to verify initialisation, presence and bounds, keep one cached value whose default fails every check. A single compare then proves all of them.
Why it is faster: With a thread-local capacity that starts at zero, "not initialised" and "index too large" become the same test. The inline code shrinks to a load, a compare and an indexed load. The slow path sorts out which case it was.
Applies elsewhere: Web / backend: Cache "ready and authorised until" as one timestamp compare. • Native / systems: Handle tables, arenas and lazily created subsystems. • Audio / DSP / graphics: One counter that says how many samples may run before any event. • Embedded: One pointer compare for both "queue open" and "space left".
Watch out: Every action that invalidates one of the conditions must reset the cached value to its failing default.
Seen in Folly: b25183f673 2016-04-14 Restored earlier speed that refactorings had lost. • dc4be288a0 2017-11-22 `ThreadLocal` cached the capacity in a real thread-local and combined three checks into one. • 2d7a636e83 2018-01-24 Looked at the thread's cache before the static-initialisation guard, not after it.

### folly-047 — Check and copy short strings in one pass into stack space
Lens: branching-fast-paths · Source: Folly
Principle: For short inputs that nearly always need no change, copy while collecting a "found something special" flag. Append the result if the flag is clear, and otherwise run the general routine from the start.
Why it is faster: General routines are tuned for long input and have set-up costs that dominate at 10 bytes. A single pass without early exit is easy to predict. A failed attempt costs at most one short copy.
Applies elsewhere: Web / backend: Escape attribute names and log keys. • Native / systems: Path normalisation and identifier quoting. • Audio / DSP / graphics: Pass through blocks that need no clipping. • Embedded: Small stack buffer, no heap.
Watch out: Do not use it if special characters are common in short inputs. Keep both routines equivalent through a randomised test. Measured for this catalogue on a Ryzen 9 7900X: against a run-copying escaper with little set-up it gave 0.87x to 1.21x, and 0.76x to 0.81x if half the strings needed escapes.
Seen in Folly: ca2c342dd3 2026-05-04 Added this path to JSON escaping, after profiles showed about 54% of JSON CPU in escaping short identifiers.

### folly-048 — Try a simple strict parser first and fall back to the general one
Lens: branching-fast-paths · Source: Folly · Also: Skia, uv, fasthttp
Principle: Handle the usual syntax with a small, direct parser. If it rejects the input, pass it to the full routine, which decides about rare forms and errors.
Why it is faster: General routines support options, locales or name lookup that most inputs never use. The strict parser succeeds nearly always, so its failed attempts hardly count. Behaviour stays the same because the old routine still decides on everything else.
Applies elsewhere: Web / backend: Dates, numbers and URLs in one dominant format. • Native / systems: Configuration values and numeric columns. • Audio / DSP / graphics: File headers with a common layout. • Embedded: Short command forms before the full parser.
Watch out: The strict parser must never accept an input with a different meaning. Rejected inputs now pay for both.
Seen in Folly: 99bacb374a 2026-10-01 Parsed ordinary IPv6 literals directly and kept the general path for scoped addresses: 1.17 µs to 320 ns. • Also seen in Skia (skia-064): 9a43169d5c 2025-10-21 Added a test for the plain five-command rectangle in front of the general one. The median for that case went from 13 to 3.33 ns; a complex path that is a rectangle stayed at about 20 ns and an empty path went from 2.01 to 2.25 ns. • Also seen in uv (uv-020): b50262baf4 2026-07-30 Lock files in the layout that the program itself writes are read by a direct streaming parser with vectorised text search; other files go to the general parser. Reading went from 1.31 to 0.49 ms for the median file, 3.50 to 1.15 ms for a large one and 450 to 222 ms for the largest. A comparison over 13,515 projects found no difference, and files that need the fallback stayed within about 1%. • Also seen in fasthttp (fasthttp-007): c4569c5fbb 2026-04-01 Parses the usual date form of exactly 29 bytes directly and falls back to the general parser.

### folly-051 — Encode states as single bits to test for groups of states
Lens: branching-fast-paths · Source: Folly
Principle: Give each state its own bit instead of a running number. "Is the state one of these" becomes one AND with a constant mask.
Why it is faster: A switch over a group of states compiles into several compares and jumps. The mask test is one instruction and a flag, and has no branch inside. It works for as many states as there are bits.
Applies elsewhere: Web / backend: Order or job status filters in memory. • Native / systems: Protocol state machines, token classes and page states. • Audio / DSP / graphics: Envelope stages: "is sounding" as one mask test. • Embedded: Task and peripheral states in one byte.
Watch out: Exactly one bit must be set at all times. Persisted numbers need a mapping from old values. Measured for this catalogue on a Ryzen 9 7900X: renumbering states so that the group is one contiguous range was as fast; before an unpredictable branch the gain over a switch was 1.05x.
Seen in Folly: d9df4bf9f6 2018-06-01 Future state checks went from 7 instructions with 3 jumps to 3 instructions without a jump. • acf001d042 2018-06-13 Constructed state-dependent fields only in the states that use them, for a smaller object and less code.

### folly-054 — Walk the old table in address order when growing
Lens: cpu-microopt · Source: Folly
Principle: When a table doubles, an item in old bucket i goes to i or i plus the old size. Reading old buckets in ascending order therefore makes both reads and writes follow a few ascending streams.
Why it is faster: Hardware prefetchers recognise ascending streams and hide the misses for free. Reverse walks and hand-written prefetch pipelines defeat or duplicate that work. Skipping a read-back of a destination known to be empty also makes the write a pure store.
Applies elsewhere: Web / backend: Rebuild shard maps by scanning shards in order. • Native / systems: Resize block maps, inode caches and interning tables this way. • Audio / DSP / graphics: Rebuild spatial hash grids by ascending cell. • Embedded: Sequential reads suit external RAM or flash with burst access.
Watch out: The pattern holds for power-of-two growth and items near their home bucket. Shrinking or same-size rebuilds scatter writes again. Measured for this catalogue on a Ryzen 9 7900X: in cache, ascending and descending order tied; with two million slots ascending was 1.1x to 1.2x faster than descending without prefetch.
Seen in Folly: b5ed90de6c 2026-09-30 Added a software prefetch pipeline to rehash, after a first version (a30520b6a) had been backed out on suspicion of an incident. • a9f5316877 2026-12-02 Removed that pipeline in favour of an ascending walk: growth cost per moved 8-byte item fell 27–45% on one AMD part, 25–32% on Intel and 4–17% on ARM.

### folly-055 — Prefetch the line that most hits will use, not the middle one
Lens: cpu-microopt · Source: Folly
Principle: When a bucket spans several cache lines, choose the prefetch by where items usually sit. If slots fill from the front, the line right after the header serves most hits.
Why it is faster: The key compare depends on the tag compare, so the prefetch overlaps two misses. A prefetch of a rarely used line spends bandwidth and hides nothing. The best line depends on item size and fill order.
Applies elsewhere: Web / backend: Prefetch the first payload line of a cached record while validating its header. • Native / systems: B-tree nodes: prefetch the line that holds the median key. • Audio / DSP / graphics: Prefetch the first samples of the next voice while mixing the current one. • Embedded: On cores with a preload instruction, choose the line by table layout.
Watch out: Tune on real key sizes and on each CPU family. Prefetches also occupy miss buffers that useful loads need.
Seen in Folly: e5722ec421 2021-10-22 Split a speculative `prefetch()` out of `prehash()` because the deeper lines may only pollute the cache. • bbd3273b58 2023-05-22 Later removed an unused deeper prefetch. • 9711d5a7fa 2026-11-25 Moved F14's prefetch to the line right after the header: about 10% on AMD for 16-byte items and up to 21%, 9.5% on Intel, 2–4% on ARM.

### folly-058 — Walk several linked lists at the same time
Lens: cpu-microopt · Source: Folly · Also: Dragonfly, Velox
Principle: If data is already split over several lists, advance all of them in one loop rather than one after the other. Keep separate accumulators for each list.
Why it is faster: A pointer chain is limited by latency: the next node is unknown until the current one arrives. Eight chains give eight outstanding misses at once, and the out-of-order window is used fully. Separate counters avoid a new shared dependency.
Applies elsewhere: Web / backend: Follow several hash chains for a batch of keys. • Native / systems: Garbage collectors and list-based free pools. • Audio / DSP / graphics: Traverse several event lists in lockstep. • Embedded: No gain on cores that allow only one outstanding load.
Watch out: Processing must be independent between lists. Many finished lists make the round-robin loop waste checks. Measured for this catalogue on a Ryzen 9 7900X: with everything in the first-level cache it ran at 0.36x to 1.06x, and with 80% of nodes in one list it gained at most 1.2x. Prefetch the next node of each chain when you leave it, so that it has arrived when its turn comes again. To keep the order of the chains, buffer the results of each; give a finished place the next chain at once if lengths are uneven.
Seen in Folly: fea76d690e 2025-12-18 Hazard-pointer reclamation interleaves the walks of its already sharded retired lists. • e76fae10b1 2026-09-01 Added prefetching of the successors in the same walk. • Also seen in Dragonfly (dragonfly-046): abf3acec4a 2024-09-19 Added a clone operation for the set that walks 32 lists together with a small state machine and prefetches. The message reports about 45 % less CPU time. • 2e1d81ac80 2024-10-04 Clears the set in the same way. The message gives 418,763 ns before and 323,252 ns after for 32,000 elements. • Also seen in Velox (velox-088): f72fb2f247 2026-08-20 Listing join results: when the build side has duplicate keys, several chains are walked side by side, each with its own small buffer that is emptied in probe order; keys without duplicates take a separate simple loop. In the source at HEAD the first node of each chain is prefetched when it is opened.

### folly-060 — Compare short keys with two overlapping loads
Lens: cpu-microopt · Source: Folly · Also: Tantivy, .NET
Principle: For a length between n and 2n bytes, load the first n and the last n bytes of both keys and combine the differences. Do this inline for short keys, and call the library routine only for long ones.
Why it is faster: A library compare costs a call and several length branches, which dominates for keys of a few bytes. Overlapping loads need no byte loop and no tail. Reads stay inside the buffers because the length is at least n.
Applies elsewhere: Web / backend: Header names, method names and JSON keys are nearly all short. • Native / systems: Use it in tokenisers, symbol lookups and tries. • Audio / DSP / graphics: Compare small packed state blocks before rebinding. • Embedded: Needs cheap unaligned loads; otherwise compare aligned words.
Watch out: Lengths must be equal before the call. Do not use the early-out version for secrets, because timing then leaks.
Seen in Folly: 3b346104dc 2026-11-25 Inlined such a compare for keys of up to 32 bytes in F14 string lookups: 18–35% faster across four CPU types for keys of 1 to 16 bytes. • Also seen in Tantivy (tantivy-057): 27f202083c 2023-06-08 Added short comparison and copy functions for hash map keys that replace library calls: 4 and 8 byte pairs, and 16-byte steps with an overlapping tail for longer keys. They are part of the changes with 15% to 53% higher throughput. • Also seen in .NET (dotnet-089): 7957edc259 2024-01-03 Specialised the verification of a single prepared search string by length: lengths 4 to 7 use two overlapping reads and an OR of the differences; lengths 2 to 3 do so when ASCII letter case is ignored and need only one read of the last two characters otherwise; longer ones use a general routine. • e9303d3a0f 2025-03-06 Stored the first and last words of the string and, for searches that ignore case, a mask per character, and covered lengths 2–3, 4–8 and 9–16 with two reads each.

### folly-061 — Derive bucket and tag from different, uncorrelated bits of one hash
Lens: cpu-microopt · Source: Folly · Also: hashbrown, Caffeine
Principle: One hash must yield a bucket number and a tag. Take them from bits that do not determine each other, and account for inputs, such as pointers, whose low bits are always zero.
Why it is faster: If the tag repeats the bucket bits, all items in a bucket share a tag and the filter is useless. A cheap combine of the hash with the original key costs one or two instructions. Weak mixing is paid back in extra key compares, so it has to be measured on structured keys.
Applies elsewhere: Web / backend: Shard id, bucket and Bloom bits should not reuse the same bits. • Native / systems: Pointer-keyed maps should discard alignment zeros first. • Audio / DSP / graphics: Hash grid coordinates so neighbouring cells differ in tag. • Embedded: A single multiply-shift gives enough independent bits for small tables.
Watch out: Test with sequential integers, aligned pointers and multiples of the table size. Random keys hide the problem. Compute the tag shift from the width the hash really fills, or on 32-bit targets every tag may be zero. Low bits of a product depend only on low bits of its input, so take block and places inside from different ends.
Seen in Folly: 81a3baec21 2026-03-06 First version: chunk from a CRC of the key, tag from CRC plus key; 2.41% faster finds on average on one AMD part. • 582ad216b1 2026-03-25 Second version, three weeks later: also shifts for the zero low bits of pointers and shifts the CRC to avoid correlation. • Also seen in hashbrown (hashbrown-001): 2e2e827538 2018-10-29 First import: the position uses the low bits and the tag the top 7. It allows for hash functions that return a pointer-sized value, whose upper 32 bits are zero on 32-bit machines. • f3fa26650b 2022-10-11 Turns the width used for the tag shift into a compile-time constant. • Also seen in Caffeine (caffeine-001): a16e09f986 2026-10-18 Takes the block from the high bits. The message says that above 131,072 entries 11 to 24% of keys never seen were estimated at 3 or more, against 5%. On 14 trace runs the hit rate moved by -0.66 to +0.82 points, with a mean of +0.23. • 1319201a40 2019-12-14 Adds a different seed per row before the multiplication, so that a hash of zero no longer lands on index zero in all rows. The message calls the change in hit rate noise (0.01 to 0.5%, often better). • 55f4dc5bda 2015-09-25 Adds a second mixing step for the hash code of the key before it selects counters.

### folly-066 — Stay in the internal form between steps
Lens: cpu-microopt · Source: Folly · Also: BLAKE3
Principle: If several stages work in the same transformed representation, convert once at the entry and once at the exit. Offer internal versions that take and return the transformed state.
Why it is faster: A pair of inverse conversions between two stages does nothing but cost time. For short inputs it can be a large part of the total. The public functions hide the form from users.
Applies elsewhere: Web / backend: Keep decoded objects between middleware layers. • Native / systems: Montgomery form, column vectors and byte order. • Audio / DSP / graphics: Stay in the frequency domain between spectral effects. • Embedded: Keep fixed-point scaling through a filter chain.
Watch out: Name or type the internal form differently, so that mixing them is a compile error.
Seen in Folly: 4f2bfb9b74 2026-05-18 CRC-32 on x86 passed its bit-reversed state directly to the software fallback for the edge bytes, avoiding two bit reversals for each call. • Also seen in BLAKE3 (blake3-032): 52ea648 2019-12-10 Changed the compression function to take and return chaining values as words; "the portable implementation was getting slowed down by converting back and forth between words and bytes".

### folly-068 — Turn random bits into a double by scaling
Lens: cpu-microopt · Source: Folly
Principle: Take 53 random bits, convert them to floating point and multiply by 2^-53. Avoid the general library adaptor.
Why it is faster: Generic code calculates how many draws it needs through logarithms, and compilers may fail to reduce that to a constant. The direct form is a shift, a conversion and a multiplication. The result is uniform on a fixed grid in [0, 1).
Applies elsewhere: Web / backend: Sampling decisions, jitter and load tests. • Native / systems: Simulation, randomised algorithms and skip lists. • Audio / DSP / graphics: White noise and dither generation. • Embedded: Use 24 bits and single precision.
Watch out: Scaling to [a, b) can round up to b. Clamp or redraw if the upper end must be excluded. Measured for this catalogue on a Ryzen 9 7900X: dividing the 64-bit integer by 2^64 and clamping was as fast or faster, so this ran at 0.84x to 1.02x of it.
Seen in Folly: 701f160ca8 2022-08-01 Drew doubles by scaling a 64-bit integer, about 15x faster in micro-benchmarks. • 749133fd3e 2026-11-12 Fixed the ranged version later: one compiler kept logarithm calls and a division, which made it 11x slower and could even trap.

### folly-077 — Split text by turning each vector compare into a bitmask
Lens: simd · Source: Folly · Also: V8
Principle: Compare a whole register of characters with the delimiter, convert the result to a bitmask and emit one field for each set bit.
Why it is faster: Work per byte is a fraction of an instruction, and cost follows the number of delimiters. Clearing the lowest set bit moves to the next match in one instruction. Reserving output for the counted bits removes capacity checks.
Applies elsewhere: Web / backend: Split CSV rows, headers and cookies. • Native / systems: Line indexing, log parsing and tokenisers. • Audio / DSP / graphics: Find threshold crossings in sample blocks. • Embedded: Use the word-at-a-time form without vector units.
Watch out: Growth per register must stay geometric, or appends become quadratic. Very short inputs should skip the vector set-up.
Seen in Folly: 304ee74d43 2023-03-17 Enabled a vector implementation for `folly::split`. • b210d96269 2025-10-01 Added optional exact preallocation by counting first, and warned that it is slower for long inputs without delimiters. • 1618792276 2026-06-17 Cleared the lowest set bit instead of shifting: about 8% faster on average. A first attempt (8db08cabb) had been reverted. • e6750a169c 2026-09-24 Grew the output by the match count of each register. • Also seen in V8 (v8-127): e61354511b 2026-12-04 The search for a fixed word with all its matches called the search routine once per match. A new routine fills a buffer with matches in one vector pass and falls back to a method with skip tables if there are too many false hits. On an arm64 build, the regexp-octane item of JetStream 3 scored 8.6% higher.

### folly-080 — Keep values in a dense array and hash only small indices to them
Lens: memory-layout · Source: Folly · Also: Cap'n Proto, HarfBuzz, CPython
Principle: Put entries in a contiguous array and let the hash slots hold 32-bit positions in it. Use this layout when entries are large, and store small entries directly in the slots.
Why it is faster: Empty slots cost four bytes rather than a whole value, so spare capacity is cheap and rehashing moves indices only. Iteration is a linear scan of the array. A lookup pays one extra indirection, which is why small entries are better stored inline.
Applies elsewhere: Web / backend: Response caches that are often listed in full get fast scans and compact memory. • Native / systems: Suits interned strings or type tables with stable small ids. • Audio / DSP / graphics: Store particles or draw items densely and look them up by handle. • Embedded: Sixteen-bit indices reduce empty-slot cost further on small devices.
Watch out: Erase moves the last item, so pointers and iteration order change. Do not use it where callers hold addresses into the table. Store the hash beside the position, so that growing the index reuses it and never touches the rows. One byte for each slot is enough while a table is small, so choose the width of the positions by the table size.
Seen in Folly: 93d49bcf9a 2018-03-13 F14Vector keeps items in a dense array addressed by 32-bit indices, while F14Value stores them in the chunks. F14Fast picks Value for entries under 24 bytes and Vector above. • 3d169f4365 2019-01-02 Sized the dense array exactly on `reserve()`, saving about 40% of size times value size in multi-chunk Vector tables. • Also seen in Cap'n Proto (capnp-039): 8707e73193 2018-04-29 Adds `kj::Table`, a contiguous row array with separate hash or tree indexes. The message reports about 60% faster than libc++'s `unordered_set` in an ad hoc benchmark on a large table, with less memory and fewer allocations. • Also seen in HarfBuzz (harfbuzz-125): 87f1b80d27 2023-06-25 Wrote the incremental two-way map as a map and a vector, 10% in a subsetting benchmark with 10 glyphs and kept glyph ids according to the message. • 9f54ab922f 2023-06-01 Kept a vector with the old glyph id for each new one in the subset plan, to speed up iteration. • Also seen in HarfBuzz (harfbuzz-130): 3a1ab8f173 2026-08-20 Replaced hash buckets of 36 bytes by 8-byte references to the stored edges. The message gives about 229 to 209 ms and 46 to 28 MB peak memory. • Also seen in CPython (cpython-116): 742da040db 2016-09-07 Changed the dictionary to this layout. The message says that it is more compact and keeps the order of insertion.

### folly-082 — Copy the whole fixed block instead of each live element
Lens: memory-layout · Source: Folly · Also: Eigen
Principle: If elements can be copied as raw bytes and the storage is small or has the same capacity, copy the complete block. This includes unused bytes and avoids a loop over live elements.
Why it is faster: A constant-size copy becomes a few wide moves with no branches. A loop over the live count mispredicts at its end and pays per element. For hash tables, copying keeps the layout and avoids all rehashing.
Applies elsewhere: Web / backend: Clone small immutable configuration tables as a block. • Native / systems: Copy flat hash tables and small fixed arrays this way. • Audio / DSP / graphics: Snapshot a whole voice or uniform block each frame. • Embedded: A DMA channel can copy the block with no CPU work.
Watch out: Do not copy uninitialised bytes to a file or network peer, since that leaks memory contents. Large inline areas make the constant copy slower than the loop.
Seen in Folly: a2c4f8cf58 2020-04-06 The single-writer fixed hash map is copied with one memory copy when the capacities match. • cb36f3c849 2021-07-08 `small_vector` copies its whole inline storage for trivially copyable types, which avoids a branchy loop. • 459cd15ab0 2026-12-18 Made that map's element trivial, so new storage is no longer initialised slot by slot. • Also seen in Eigen (eigen-057): 41d7b3cdb1 2026-12-15 Copies, moves and swaps small buffers of plain data whole. The comment sets the limit at four 16-byte vectors, or 128 bytes with wider vectors.

### folly-085 — Use blocks of slots with a free list for stable addresses
Lens: memory-layout · Source: Folly · Also: EnTT
Principle: If elements need fixed addresses under insertion and erasure, allocate them in blocks, reuse erased slots through a free list, and skip holes when scanning.
Why it is faster: A linked list or an array of owning pointers needs one allocation and one miss per element. Blocks keep neighbours together, and reuse costs a pop. Skipping runs of erased slots keeps scans proportional to live elements.
Applies elsewhere: Web / backend: Track live connections with stable handles. • Native / systems: Object pools, intrusive node owners and entity stores. • Audio / DSP / graphics: Particles, voices or scene nodes that come and go. • Embedded: Fixed-size blocks give a bounded, fragmentation-free pool.
Watch out: Reused addresses can alias old handles. Add a generation number if stale handles are possible. Measured for this catalogue on a Ryzen 9 7900X: with 90% of slots erased, or in about 2 MB or less, scanning a pointer list was as fast or up to 2.4x faster. Compact at a quiet moment when the share of holes grows, because a walk still visits every hole.
Seen in Folly: 4499027182 2026-11-06 Introduced the `hive` container for code that needs both stable references and fast full scans. • efc4854996 2026-11-09 Insertion into an erased slot no longer reads the previous link of the free list's head, since it is always empty; erase-and-insert churn became a few percent faster. • Also seen in EnTT (entt-015): d49e7ba4b2 2021-06-21 Added in-place deletion as a per-type policy, with a free list inside the packed array and tombstones for dead positions. • 24a7cc0deb 2026-03-02 The function that performs it was reduced to one exchange in the sparse entry and one combined write in the packed entry.

### folly-088 — Embed a lock in two spare bits of an existing word
Lens: memory-layout · Source: Folly
Principle: When millions of objects each need rare locking, use two bits, one for held and one for waiters, inside a byte that also stores data. Sleep through a shared wait table instead of a per-object queue.
Why it is faster: A full mutex of tens of bytes can exceed the object it protects and spoils cache density. Two bits express all states, and the wait queue exists only while someone waits. The neighbouring data has to be changed with atomic operations too.
Applies elsewhere: Web / backend: Per-key locks in a very large in-memory map. • Native / systems: Tree nodes, page descriptors and object headers. • Audio / DSP / graphics: Per-voice or per-tile state guards. • Embedded: Bits in a status byte work with exclusive load/store.
Watch out: False sharing returns if neighbours are locked by different cores. The wait table must handle hash collisions.
Seen in Folly: ed14d607d7 2016-03-03 Added `MicroLock`, a lock that needs two bits. • 6808ac5ab0 2021-01-25 Let callers keep data in the other six bits of the byte. • 73242d198e 2022-01-07 Replaced 40-byte standard mutexes by 4-byte `SharedMutex` objects in observers, of which a process may hold many. • 13ed0c956f 2022-03-24 Used wider bit-test-and-set instructions for 8-bit atomics, where a compare-and-swap loop was needed before.

### folly-091 — Store short strings inside the string object
Lens: memory-layout · Source: Folly · Also: Dragonfly
Principle: Reuse the bytes of pointer, length and capacity as character storage for short strings. Encode the length as remaining space in the last byte, so that a full string's length byte is also its terminator.
Why it is faster: Most strings are short, so most need no allocation and no pointer chase. Storing "maximum minus length" gives 23 usable characters in 24 bytes. Each access has to test the category first.
Applies elsewhere: Web / backend: Keep short ids and tags inline in records. • Native / systems: Identifiers in compilers, keys in trees. • Audio / DSP / graphics: Parameter names without heap use. • Embedded: Fixed-size names with a length byte.
Watch out: The object may contain its own data, so raw moves are safe only if no internal pointer is stored. Code that keeps a pointer to the characters breaks when the object moves. Measured for this catalogue on a Ryzen 9 7900X: with lengths unpredictably around the inline limit, reading a million strings ran at 0.61x to 0.68x of always-heap strings.
Seen in Folly: 27494a2039 2012-06-02 The initial import contains `FBString.h`: up to 23 characters in place, copied blocks for medium strings and shared blocks for long ones. • f63b080574 2015-10-04 Improved copying and moving of small strings. • be4c6d6b3e 2016-10-03 Made the category constants fit in one byte, so that the frequently inlined reset shrank from 20 to 10 bytes of code. • Also seen in Dragonfly (dragonfly-058): aa2136a406 2022-02-24 Added the compact object: 18 bytes in total, with 16 bytes that hold a short string or the pointer of a longer form, and a tag byte. • cb5fcfa062 2026-11-26 Stores short values of the hash map inside the entry instead of behind a pointer.

### folly-095 — Round allocations so hot groups stay inside cache lines
Lens: allocation · Source: Folly
Principle: Choose allocation sizes that fall in an allocator size class with natural alignment. A cache-line-sized group then never straddles two lines.
Why it is faster: A header that crosses a line costs two misses per lookup instead of one. Many allocators give stronger alignment for sizes that are multiples of a larger power of two, so padding the request buys alignment for a few bytes. The benefit depends on item size.
Applies elsewhere: Web / backend: Applies to native cache nodes and shared-memory tables. • Native / systems: Use aligned allocation directly where the API offers it. • Audio / DSP / graphics: Align sample and vertex blocks to vector and line size. • Embedded: Align DMA buffers to the cache line for coherence as well.
Watch out: The mapping from size to alignment belongs to one allocator and version. Assert the alignment in tests, and measure the extra memory.
Seen in Folly: cb9769239a 2026-10-29 F14 rounded chunk arrays this way, from about 117 to 109 ns in the cited benchmark; tables of 8-byte values were left out because they became slower.

### folly-109 — Release caches and stack pages after a long idle wait
Lens: allocation · Source: Folly
Principle: Let a waiting thread sleep briefly at first. If it is still idle after several seconds, return its allocator cache and unused stack pages, and then wait without limit.
Why it is faster: Hundreds of idle threads can hold a lot of memory that active threads need. The clean-up costs system calls and later page faults, so it should happen only when the wait is clearly long. Random variation of the limit keeps threads from doing it all at once.
Applies elsewhere: Web / backend: Shrink idle workers and their pools. • Native / systems: Thread pools with peaks in load. • Audio / DSP / graphics: Release scratch memory of tracks silent for a long time. • Embedded: Power down memory banks after a period of silence.
Watch out: A thread that wakes just afterwards pays page faults. Never do this on latency-critical threads.
Seen in Folly: 79c25e6f4a 2014-01-15 Added this to `Baton`, with 5 to 7.5 seconds as the default limit. • 41b8cbbc95 2026-06-12 Derived the variation from a cheap 32-bit random number.

### folly-111 — Pay for protection only on slots known to be occupied
Lens: concurrency · Source: Folly
Principle: When visiting each element needs an expensive step, such as a memory fence, a lock or a reference count, use an occupancy bitmap to skip empty slots first. Protect only what may really hold something.
Why it is faster: Sparse structures consist mostly of empty slots, so per-slot protection cost dominates a scan. A bitmap read covers a whole group with one load. The bitmap may be slightly stale, and the protected read still has to check the slot.
Applies elsewhere: Web / backend: Check an in-memory presence bitmap before taking row locks. • Native / systems: Scan descriptor tables or slot maps by bitmap before pinning entries. • Audio / DSP / graphics: Walk only active voices before touching their atomics. • Embedded: Test a pending mask before disabling interrupts for a queue.
Watch out: An element inserted during the scan may be missed. That is fine for weakly consistent iteration only. Measured for this catalogue on a Ryzen 9 7900X: in full tables it tied, and with protection that needs no fence it ran at about 0.35x of visiting every slot.
Seen in Folly: a671956e8c 2023-05-30 A core-cached shared pointer returns early for null storage, because null needs no protection. • 3251cd6c55 2026-10-18 ConcurrentHashMap iteration now protects only slots whose tag is set; in sparse maps about 13 of 14 protections disappeared. • f0ff0b9bcb 2026-11-17 Skipped the hazard pointer altogether when the container is empty.

### folly-114 — Read many shared values relaxed, then fence once
Lens: concurrency · Source: Folly
Principle: When scanning a set of atomics whose order among themselves is irrelevant, use relaxed loads for all and one acquire fence after the loop.
Why it is faster: Acquire loads restrict reordering at every element and on some CPUs use slower instructions. With relaxed loads the CPU can overlap them freely, and the compiler may unroll. One fence gives the same guarantee for everything that follows.
Applies elsewhere: Web / backend: Scan per-worker progress counters. • Native / systems: Epoch or hazard scans, and ring-buffer polling. • Audio / DSP / graphics: Collect meter values that audio threads publish. • Embedded: Read several mailbox words, then issue one barrier.
Watch out: Do not use the loaded values as pointers before the fence. Check the reasoning with a memory-model tool or a careful review. Measured for this catalogue on a Ryzen 9 7900X: on x86-64 it tied in both builds, 1.00x to 1.14x, because acquire loads are ordinary loads there.
Seen in Folly: 33ab993fb3 2025-09-19 Skipped null values before inserting into the protected set. • 07c228d733 2025-12-15 Changed the hazard-pointer scan to relaxed loads with a single acquire fence. • 10cf99b59d 2025-12-16 Loaded a chunk of slots first and tested them afterwards, for more parallel loads.

### folly-115 — Link a run privately and publish it with one atomic operation
Lens: concurrency · Source: Folly · Also: Jolt Physics
Principle: Before pushing items to a shared list, collect consecutive items with the same destination into a private chain. Attach the entire chain with a single compare-and-swap.
Why it is faster: Each atomic operation costs an exclusive cache-line transfer, regardless of how much it publishes. Building the chain uses plain stores to private memory. Grouping only adjacent equal destinations needs no lookup table.
Applies elsewhere: Web / backend: Group log lines or jobs by queue before publishing. • Native / systems: Return freed blocks to their owners in chains. • Audio / DSP / graphics: Post a block's note events to the UI queue at once. • Embedded: Splice descriptors into a DMA chain with one register write.
Watch out: Empty chains must not be published. Alternating destinations give runs of one and no gain.
Seen in Folly: 3c1182171f 2017-06-02 Reclaimed retired objects in bulk rather than singly. • 9742be306a 2026-09-28 Hazard-pointer reclamation pushes one compare-and-swap per run of objects of the same cohort. • Also seen in Jolt Physics (jolt-061): 686ab6ab 2021-08-12 FixedSizeFreeList.inl in the initial import offers AddObjectToBatch and DestructObjectBatch, which push a chain of objects with one compare-exchange on a 32-bit index plus 32-bit tag. • 305fba2a 2022-05-07 Added relaxed, acquire and release orders and the weak compare-exchange to this list to help ARM. • 1b1da867 2026-11-14 Later fixed a race in the same structure: a reader could see the new object count before the page pointer on weakly ordered CPUs, so the count is now stored with release and read with acquire.

### folly-120 — Try the atomic update first and look only after failure
Lens: concurrency · Source: Folly
Principle: If a lock or flag is usually free, begin with the atomic attempt. Fall back to a read-only wait loop only when that fails.
Why it is faster: A load before the exchange first fetches the line in shared state and then has to upgrade it, so the uncontended path pays two coherence steps. An immediate attempt gets the line exclusively at once. A two-state lock needs only an exchange, which cannot fail spuriously.
Applies elsewhere: Web / backend: Optimistic writes to rarely contended rows follow the same logic. • Native / systems: Small locks, once-flags and slot claims. • Audio / DSP / graphics: Try-lock on a parameter mailbox before any other work. • Embedded: Exclusive load/store pairs already have this shape.
Watch out: For flags that are usually set, do the opposite and read first. Know the common state before choosing. Measured for this catalogue on a Ryzen 9 7900X: with the lock word already in the local cache it tied, and at 4 and 12 threads the difference stayed within 25%.
Seen in Folly: 6f9d8a145e 2018-05-01 `MicroSpinLock` tries the compare-and-swap first; mixed in micro-benchmarks but a clear win in the digest builder benchmark. • 9bae3c1c3f 2022-09-19 Timed waits test the condition once before reading the clock. • 0d361f7492 2023-07-11 Replaced compare-and-swap by exchange, which is as fast or faster for a lock with two states.

### folly-123 — Let every waiter spin on its own cache line
Lens: concurrency · Source: Folly · Also: oneTBB
Principle: Queue waiting threads and give each a private flag to watch, normally on its own stack. The releasing thread writes only the next waiter's flag.
Why it is faster: With one shared flag, each release invalidates the line in all waiting cores and starts a burst of traffic. A private flag turns that into one line transfer. Order is close to first-come, first-served.
Applies elsewhere: Web / backend: Relevant in runtimes with many threads on one hot lock. • Native / systems: Kernel and allocator locks on many-core machines. • Audio / DSP / graphics: Batch render farms with shared caches. • Embedded: On two cores a simple lock is enough.
Watch out: If the next waiter is not running, everyone behind it waits. Combine queueing with a sleep path. Measured for this catalogue on a Ryzen 9 7900X: on this single chip with 12 threads it was 1.45x to 1.75x slower than a plain spin lock, and at 4 threads it tied.
Seen in Folly: c746867a95 2018-10-11 Added `DistributedMutex`, in which waiters spin on their own stack node. • 4930436bc8 2023-12-06 Later reduced how long it spins. • Also seen in oneTBB (onetbb-046): 51c0b2f7 2020-09-25 Source import. include/tbb/queuing_mutex.h implements it. A comment there says that making the flag a full word instead of a byte "seems to help performance slightly". • ee718990 2025-09-09 Added a plain load of the tail before the swap in try_acquire.

### folly-124 — Send short critical sections to the thread that holds the lock
Lens: concurrency · Source: Folly · Also: oneTBB
Principle: Waiters publish a small function to execute, and the current lock holder runs several of them before releasing. Results come back in the waiter's own cache line.
Why it is faster: The protected data stays in one core's cache instead of moving at each handoff. One lock transfer serves many operations. The function must be short and must not depend on running in the original thread.
Applies elsewhere: Web / backend: Group many small updates to one hot counter or balance. • Native / systems: Free lists, statistics and sequence allocation. • Audio / DSP / graphics: Hand state changes to the engine thread rather than locking. • Embedded: Command queues served by one core use this idea.
Watch out: Thread-local data, thread ids and exceptions belong to the executing thread, not to the requester. Long sections starve the holder. Measured for this catalogue on a Ryzen 9 7900X: without work between sections, a spin lock with capped back-off was 2.2x to 2.5x faster at 4 and 12 threads. Seeing the whole batch also allows shortcuts, such as pairing an insertion with a removal.
Seen in Folly: 85361b0c20 2017-03-23 Added a general flat-combining building block. • 223ef4eb26 2017-05-03 Built a priority queue on it. • f11ea4c6fc 2019-03-25 Added combining to `DistributedMutex`: up to 4x the previous version on Broadwell and 5x on Skylake for short sections. • 886a70d916 2019-06-12 Passed results through the waiter's cache line, for about 8% more. • Also seen in oneTBB (onetbb-047): 51c0b2f7 2020-09-25 Source import. include/tbb/detail/_aggregator.h; used by concurrent_priority_queue, by flow graph nodes and, in src/tbbmalloc/large_objects.cpp, by each bin of the large object cache.

### folly-128 — Keep two copies so readers never wait for the writer
Lens: concurrency · Source: Folly
Principle: Protect a small payload by a sequence number and two slots. The writer fills the inactive slot and then publishes it, while readers copy the last published slot and verify the number.
Why it is faster: A plain sequence lock makes readers retry for as long as the writer is active. With two slots a complete old version is always readable. Readers write nothing, so they scale with cores.
Applies elsewhere: Web / backend: Configuration or price snapshots read on each request. • Native / systems: Clock parameters, routing entries and statistics. • Audio / DSP / graphics: Send a parameter block to the audio thread without blocking it. • Embedded: An interrupt handler can read a consistent record at any time.
Watch out: The payload has to be copied with atomic word accesses. A frequent writer can still force retries. Measured for this catalogue on a Ryzen 9 7900X: with a writer that never paused, it published 1.3x to 6.8x fewer updates than a plain sequence lock.
Seen in Folly: 087c7ab9c9 2026-12-09 Added `seq_count` with solo and twin slot policies; twin readers use the last published slot while a writer is busy.

### folly-130 — Assign queue slots by fetch-and-add tickets
Lens: concurrency · Source: Folly · Also: Valkey, LMAX Disruptor
Principle: For a bounded multi-producer multi-consumer queue, take a ticket with one atomic addition. The ticket selects a slot and a turn number, and the rest of the work happens in that slot alone.
Why it is faster: A fetch-and-add always succeeds, while a compare-and-swap on a shared head fails more often as threads are added. Copying elements then proceeds in parallel. A thread that takes a ticket must finish, because others may wait for its slot.
Applies elsewhere: Web / backend: Work queues shared by many request threads. • Native / systems: Job dispatch, page-writer queues and logging. • Audio / DSP / graphics: Task systems for parallel rendering. • Embedded: Works on multi-core parts that have atomic addition.
Watch out: Non-blocking variants need a compare-and-swap, because a ticket cannot be handed back. A descheduled ticket holder stalls its slot. With one consumer and items that are never null, a filled slot is its own ready flag, and the head is stored once per batch. The ticket counter can run ahead of the free room, so a fill level computed from it must allow for that. With one sender, drawn tickets were 1.6-3.0x faster than slots claimed by compare-and-swap for 3 or 7 workers, 0.21-0.25x for one.
Seen in Folly: 8b26063954 2013-06-28 Added `MPMCQueue`: fixed capacity allocated in advance, with most of the work of enqueue and dequeue done in parallel. • 0d13183a2c 2017-12-02 Allocated its wait table statically, so its operations do not allocate. • Also seen in Valkey (valkey-100): a3a839972f 2026-04-13 I/O threads report finished jobs to the main thread through such a ring, in place of a walk over all pending clients. A ticket keeps the reservation when the ring is full. • Also seen in LMAX Disruptor (disruptor-028): a5728ecdc2 2011-09-06 Early opposite choice: wait for room before the atomic increment, so that blocked producers stay out of the claim cycle. • c6d74ced69 2012-08-24 Claims became a compare-and-swap loop that checks for room first, and the claim counter and the published position were merged into one. • 62dec2092a 2021-02-28 That loop was replaced by an atomic add followed by the wait for room; the subject says it increases performance of getting the next number. The variant that may refuse a claim keeps its compare-and-swap loop. • 9b173ee69a 2024-09-13 Figures in the documents for three producers and one consumer on an AMD EPYC 9374F, OpenJDK 11.0.24: 16.0 million operations per second with version 3, 29.7 million with version 4 and 18.8 million with an array-based blocking queue. Version 4 contains this change among others, so the difference is not due to it alone. • Also seen in LMAX Disruptor (disruptor-045): 14279855c3 2011-09-19 Added a pool whose workers draw the next number from a shared counter and wait until that entry is published. • d3a4b0794b 2013-07-22 Workers remember how far entries are published instead of asking the barrier for each item. The subject speaks of crippled performance with several producers before the change. • d8b3a8f6cd 2020-11-18 Removed the worker pool from the library in 2020.

### folly-131 — Drop erase and resize to get wait-free reads
Lens: concurrency · Source: Folly · Also: mold
Principle: If a map only grows and its maximum size is known, use a fixed table whose entries are published once and never moved or removed.
Why it is faster: Without removal there is nothing to reclaim, so readers need no hazard pointer, lock or epoch. Lookups are plain acquire loads, and iteration is always safe. A wrong capacity estimate cannot be corrected later.
Applies elsewhere: Web / backend: Intern tables for metric names or feature flags. • Native / systems: Symbol and type tables in compilers. • Audio / DSP / graphics: Preset or sample registries filled at load time. • Embedded: Device registries that are built once at boot.
Watch out: Two threads may insert the same key at once, so recheck the chain when the swap fails. Plan for what happens when it is full. With open addressing, claim an empty slot by compare-and-swap, write the value, then publish the key with release.
Seen in Folly: 53e6886f69 2015-06-15 Brought `AtomicUnorderedInsertMap` into Folly, with wait-free reads, lock-free inserts and safe iteration for callers that can predict capacity. • Also seen in mold (mold-071): 41b2fa7375 2021-07-12 Replaced a general concurrent map for merging 70 million debug strings into 2 million; linking clang-13 with debug info went from about 3.6 s to about 2.5 s. • e0d44b6678 2021-07-12 An earlier step that changed to a different library map because the locking one did badly under high contention. • 0d4193f564 2022-12-10 Weakened the orderings to acquire on lookup, acquire-release on the claim and release on publication. • e74760e780 2022-01-25 Added the ARM yield hint next to the x86 pause hint in the short wait for a claimed slot. • c60d1d0877 2024-03-06 Switched to a stronger hash after a weak one produced long probe runs and hit the probe limit.

### folly-132 — Pick a shard from the current CPU and the cache layout
Lens: concurrency · Source: Folly · Also: jemalloc, .NET
Principle: Divide shared data into stripes and choose the stripe from the CPU that runs the code. Use the cache topology so that CPUs which share a cache also share a stripe.
Why it is faster: Threads on one core reuse a line that is already in their cache, and different cores do not collide. Hashing thread ids gives random collisions instead. Creating one stripe per first-level cache avoids useless copies.
Applies elsewhere: Web / backend: Sharded counters and pools in native services. • Native / systems: Allocator arenas, statistics and reader registrations. • Audio / DSP / graphics: Per-core scratch memory in a render farm. • Embedded: Core id registers give the stripe directly.
Watch out: Containers and hot-plugged CPUs change the topology. A stale CPU number must cause only a slower path, never an error. Measured for this catalogue on a Ryzen 9 7900X: with one thread, reading the CPU number per update was 1.6x slower; private slots per thread were 4x to 12x faster from 4 threads. Ask for the processor at each choice if that is cheap, instead of remembering an old answer.
Seen in Folly: 3d0c8f284d 2013-11-21 Added `CacheLocality` and `AccessSpreader`, which map the current CPU to a stripe using the cache hierarchy. • 65180b253d 2021-07-28 Reduced core-cached shared pointers to one slot per first-level cache. • b31c6f15ea 2025-07-20 Reduced the start-up cost of reading the topology from at least 5 ms to at least 4 ms on one server. • Also seen in jemalloc (jemalloc-107): ec532e2c5c 2017-02-02 `opt.percpu_arena` with percpu and phycpu modes; the thread's arena and tcache migrate on a CPU change. It was later disabled by default (36195c8f4d 2017-05-23). • c42af462cd 2026-09-18 Removes the `arena->last_thd` shortcut, which made wrong choices in 10% and 37% of selections in production while the real lookup cost at most 7 cycles. • 62b1a27903 2026-09-02 and 9967c03e4b 2026-09-30 choose per-CPU arenas through a boot-time CPU-to-arena table built from the affinity mask and grouped by physical core from sysfs. df8f7d10af 2022-05-20 adds a fast `malloc_getcpu` on macOS so per-CPU arenas work there. • Also seen in .NET (dotnet-222): ac322e247c 2017-07-09 Rewrote registrations with a cancellation token in this way. The message gives about twice the speed on a single thread, 218 instead of 272 bytes for the first registration, and 80 instead of about 56 bytes for each further simultaneous one.

### folly-134 — Count references in thread-local memory until teardown
Lens: concurrency · Source: Folly · Also: CPython
Principle: While a main owner is alive, let each thread add and subtract in its own counter without knowing the total. At teardown switch to one global counter, collect the local ones, and only then look for zero.
Why it is faster: Zero cannot occur while the main owner holds the object, so nobody needs the exact sum. Copies cost a thread-local increment. Teardown becomes expensive, because it has to visit all threads behind a process-wide barrier.
Applies elsewhere: Web / backend: Service-wide objects replaced only on reload. • Native / systems: Module use counts and shutdown handshakes. • Audio / DSP / graphics: Keep an effect graph alive while render threads use it. • Embedded: Per-core counts that are summed on driver unload.
Watch out: A single thread's count can be negative. The switch between modes is subtle and should come from a tested library. A garbage collection that stops all threads is such a moment for objects without a main owner.
Seen in Folly: 596aa8952f 2015-11-25 Rebuilt the read-mostly shared pointer on such a counter. • 3f0064f677 2016-07-18 Used the membarrier call to limit what the collecting thread can miss. • d8d3f3f6b5 2026-09-17 Replaced a mutex on every io_uring buffer return by this counter. • Also seen in CPython (cpython-140): 4ad8f090cc 2024-04-12 Prepared this: in the build without a global lock, top-level functions, modules and classes get a mark for delayed counting, and the collector finds the dead ones among them. Leaving out the counting for references from running code followed in June 2024. • 3c4a7fa617 2024-10-24 Used counts per thread for the module with the built-in functions, which each new function refers to. • d00878b06a 2024-11-13 Offered the first method to extension modules as an optional function.

### folly-135 — Reserve references in bulk inside the pointer word
Lens: concurrency · Source: Folly
Principle: An atomic shared pointer can carry a small local count next to the address. Readers bump that count with the same atomic operation that reads the pointer. The object's real count is raised in large batches.
Why it is faster: Reading a pointer and then incrementing a count in the object is unsafe without a lock, because the object may vanish in between. One combined operation closes that gap and avoids a second contended line. The spare bits limit how many references can be reserved.
Applies elsewhere: Web / backend: Hot-swap a shared immutable configuration object. • Native / systems: Publish read-copy-update structures without epochs. • Audio / DSP / graphics: Swap a wavetable while voices are reading. • Embedded: Needs an atomic at least as wide as pointer plus count.
Watch out: Later 57-bit address spaces shrink the spare bits. Replacing the pointer must settle the outstanding local count.
Seen in Folly: bd0686484d 2017-04-03 Added an almost lock-free `atomic_shared_ptr`, whose notes describe the packed control-block pointer, local count and batching.

### folly-138 — Protect the next node before letting go of the current one
Lens: concurrency · Source: Folly
Principle: Readers of a linked chain hold two protection slots and alternate them. Each step publishes the next pointer, checks that it is still linked, and then reuses the older slot.
Why it is faster: Lookups take no lock and write only to their own slots. Readers scale with cores and are not held up by a writer that has been descheduled. Writers have to delay freeing until no slot refers to the node.
Applies elsewhere: Web / backend: Read-mostly shared tables in native servers. • Native / systems: Concurrent lists, trees and stacks. • Audio / DSP / graphics: Read shared graphs from the audio thread without locks. • Embedded: Relevant only on multi-core systems.
Watch out: A removed node's next pointer must remain usable or be marked, or readers follow stale links. Use a tested library. Measured for this catalogue on a Ryzen 9 7900X: with one thread it tied with a reader-writer lock per bucket, 1.0x to 1.2x.
Seen in Folly: f0b5826b14 2017-07-26 `ConcurrentHashMap` readers take no locks and use two hazard pointers in this way. • bf4d53709b 2017-09-30 Added arrays of such slots that are acquired and released together. • 62c3a9828c 2018-05-19 Halved the size of a holder to one pointer; an array of three went from 8.5 to 7.5 ns.

### folly-140 — Wake one worker at a time during bursts of tiny tasks
Lens: scheduling · Source: Folly
Principle: Do not wake a thread for each submitted task. Let one waking worker at a time check, after a short interval, whether work remains, and only then wake another.
Why it is faster: A wake-up costs a few microseconds shared by waker and sleeper, but a small continuation runs for hundreds of nanoseconds. Threads that are already running usually finish the burst first. The price is a bounded delay before more threads join.
Applies elsewhere: Web / backend: Fan-out handlers that schedule many small callbacks. • Native / systems: Any pool that serves futures or coroutines. • Audio / DSP / graphics: Job systems with thousands of tiny culling tasks. • Embedded: Lets other cores stay asleep during short bursts.
Watch out: Long tasks submitted singly get extra latency. Keep the interval small and configurable.
Seen in Folly: 374c85c5cd 2022-08-11 Added `ThrottledLifoSem`, for tasks far cheaper than the few microseconds of a wake-up. • d6f27753b4 2022-10-10 Used it for the global CPU executor: running threads can now take a task before an idle one is woken. • 3dd77a5501 2024-01-30 Counted spinning threads as waiters, so a wake-up chain is not started needlessly. • 4fe196d4dc 2024-11-12 Made it the default semaphore of CPU executors.

### folly-141 — Start the batching timer at the first event
Lens: scheduling · Source: Folly · Also: Caffeine
Principle: Wait without limit for the first event, and then wait a short, bounded time for more. Do not run a batching timeout while nothing has happened.
Why it is faster: A timeout that starts at the beginning of the wait wakes an idle thread again and again, and it may expire just before a burst. Started at the first event, it adds a bounded delay and collects the burst. Idle loops use no CPU.
Applies elsewhere: Web / backend: Group database writes from concurrent requests. • Native / systems: Interrupt moderation and commit grouping. • Audio / DSP / graphics: Collect parameter changes for one block after the first. • Embedded: Sleep until the first sample, then gather a burst.
Watch out: The window is added to the latency of a lone event. Keep it below the latency budget. Send at once when the size limit is reached, and give each caller a future for its own key.
Seen in Folly: d7850d067d 2026-10-06 Added this mode to the io_uring backend as an option. • Also seen in Caffeine (caffeine-087): a10a8756d3 2019-09-28 Adds an example project with a loader that joins single loads into a bulk load by delay and size. • b1462ddafa 2023-08-06 Replaces the example by a shorter one built on a reactive library. The cache itself is unchanged.

### folly-146 — Run I/O threads on the memory node of their device
Lens: scheduling · Source: Folly
Principle: On machines with several memory nodes, bind the threads that process packets to the node where the network card delivers them.
Why it is faster: Buffers, descriptors and kernel queues are written on the device's node. A thread on another node pays remote access for each of them and contends for kernel locks across the link. Binding takes freedom from the scheduler.
Applies elsewhere: Web / backend: Pin proxies and gateways next to the network card. • Native / systems: Storage engines beside their drive controllers. • Audio / DSP / graphics: Keep audio threads near the interface's interrupt core. • Embedded: On dual-core chips, handle the radio on the core that owns it.
Watch out: If that node is overloaded, binding hurts. Keep it optional, and measure with a real workload.
Seen in Folly: 78346610f6 2022-09-28 Added an option to bind RPC I/O threads to the network card's node, to reduce kernel lock contention between cores.

### folly-150 — Cache the writable range instead of walking to it
Lens: io · Source: Folly
Principle: A writer that appends small values should hold the current position and end of the writable tail itself. It writes the bookkeeping back only when the range is exhausted or somebody else looks at the queue.
Why it is faster: Each append otherwise follows a chain of pointers from writer to queue to buffer to tail. With the range at hand an append is a compare, a store and an add. The owner must be able to flush the cached state.
Applies elsewhere: Web / backend: Response writers and serializers. • Native / systems: Log formatters, command-buffer builders and code emitters. • Audio / DSP / graphics: Write interleaved samples through a local pointer. • Embedded: Fill a DMA buffer with a local pointer, and publish the length once.
Watch out: Anyone who reads the queue directly must flush the window first. Two writers with separate windows corrupt it. Measured for this catalogue on a Ryzen 9 7900X: with 64-byte segments and 8-byte writes it tied, 1.03x to 1.08x, because allocating segments dominated.
Seen in Folly: bae9c76c2a 2013-08-27 An earlier step added a path for sizes known at compile time. • 64072ab5f7 2017-12-04 Cached the writable tail range in the queue: `write` of one byte went from about 167 to 30 bytes of code and lost four indirections. • 02af0cbdb6 2026-11-12 Kept the destination in a local, so the stored payload no longer forces a reload of the pointer. • b0f40b1da7 2026-12-10 Added a direct path for appends that fit in the tail: 1.59x faster for 16-byte pieces and 1.10x for 1024-byte ones.

### folly-151 — Read from chained buffers through a flat current-segment window
Lens: io · Source: Folly · Also: Snappy, .NET
Principle: A cursor over chained buffers should hold only the current segment's position and end. If the value fits in that segment, load it directly; otherwise use the general routine.
Why it is faster: Most values do not cross a border, so one comparison decides nearly every read. The cursor no longer touches buffer descriptors. A fixed-size load replaces a copy loop with variable length.
Applies elsewhere: Web / backend: Parse request bodies that arrive in several chunks. • Native / systems: Protocol decoders over scatter lists. • Audio / DSP / graphics: Read from a ring buffer until its wrap point. • Embedded: Parse from a DMA ring by contiguous spans.
Watch out: Test every value position across a segment border. The rare path hides most of the bugs. The same window serves writing: keep the write pointer and the room left, and look at the list only between segments.
Seen in Folly: 923576ab38 2014-11-13 Gave `skip` the same short path to support a faster variable-length integer decoder; its big-integer test went from 67.8 to 36.8 ns. • 173356a35a 2014-12-06 Replaced a copy loop, which the compiler had not unrolled, by plain loads for small sizes: 50% better in one deserialisation benchmark. • 2c730d6fe7 2018-01-15 Reduced a one-byte cursor read from over 35 to 8 instructions. • Also seen in Snappy (snappy-067): 27ff0af12a 2018-08-07 The writer for scattered output replaces index and offset by a pointer to the segment, a write pointer and the bytes that remain. Together with a faster pattern copy and a check that is skipped, the message says decompression into such buffers improves by up to almost 50%. The rows for such buffers range from +1.22% to +49.91%. A few rows of other benchmarks fall by up to 3.97%, two of which were run again because of high variance. • Also seen in .NET (dotnet-061): b089ae0fa9 2019-02-27 Stored the current segment position in the JSON reader, whose position query had rescanned the whole segmented input. • 1b6d60cc31 2026-07-13 Reduced the work per chunk when a string builder is indexed: the search takes one comparison per chunk where the indexer had two. Its cost still grows with the number of chunks.

### folly-152 — Give decoders the size they need and stop when it is exceeded
Lens: io · Source: Folly
Principle: If the output size is known, decode in one call into a buffer of that size. If not, start with an estimate from the input size, and grow. Fail as soon as the output passes the declared size.
Why it is faster: Streaming interfaces copy through an internal window that a one-shot call can skip. A large fixed first buffer costs page faults for tiny inputs. The early failure limits work on hostile input.
Applies elsewhere: Web / backend: Request body decompression with a size limit. • Native / systems: Archive, page and log decoding. • Audio / DSP / graphics: Decode short samples whole, and long ones as streams. • Embedded: Static output buffers with a hard limit.
Watch out: Never trust a declared size without an upper bound before allocating.
Seen in Folly: 0659842527 2017-03-24 Decoded zstd frames in one call: about 10% faster than streaming at that time. • 7f2dce7009 2017-03-28 Chose the zlib output buffer by input size instead of at least 4 MiB: 10–20% faster for small inputs. • 032085ce7c 2026-11-07 LZ4 frames that exceed their declared size now fail inside the loop, not at the end.

### folly-154 — Encode variable-length integers without a loop
Lens: compression · Source: Folly
Principle: Spread the value into 7-bit groups with a bit-deposit instruction, compute the length from the bit width, set the continuation bits by mask and store eight bytes at once.
Why it is faster: The byte loop has an exit that is unpredictable for mixed sizes. The deposit form is one fixed instruction sequence for all lengths. Storing more bytes than needed is harmless if the space is reserved.
Applies elsewhere: Web / backend: Encode protocol fields and compact logs. • Native / systems: Delta-coded postings and column blocks. • Audio / DSP / graphics: Encode event delta times. • Embedded: Without the instruction, three shift-and-mask steps do the same.
Watch out: Older AMD CPUs implement this instruction very slowly in microcode. Values above 56 bits need a second step. Measured for this catalogue on a Ryzen 9 7900X: if all values fit one byte it ran at 0.50x to 0.60x of the loop, so test for one byte first.
Seen in Folly: 4baba28200 2021-07-21 Encoded varints with bit deposit: 2–5x faster than the unrolled loop, with a separate path for one-byte values.

### folly-155 — Find the k-th set bit with bit deposit
Lens: compression · Source: Folly
Principle: To locate the k-th one in a word, deposit a single bit at position k through the word as mask, and count trailing zeros. Use byte-wise counts and a small table elsewhere.
Why it is faster: Clearing the lowest bit k times is linear and unpredictable. Two instructions do the same in constant time. Compressed indexes skip over whole words by population count and use this only in the last word.
Applies elsewhere: Web / backend: Rank and select over compressed posting lists. • Native / systems: Succinct indexes, free-page bitmaps and tries. • Audio / DSP / graphics: Find the n-th active voice in a mask. • Embedded: A 256-entry table per byte works without the instruction.
Watch out: Some older CPUs run bit deposit in slow microcode. k must be smaller than the number of set bits.
Seen in Folly: 3c1306e1e2 2014-11-04 Used the clear-lowest-bit instruction for stepping through upper bits. • c2c47da2bc 2015-02-12 Used a broadword select for long skips in Elias–Fano lists; about 17% faster. • b281862471 2016-01-20 Added the bit-deposit version for newer CPUs.

### folly-156 — Put the lengths of four integers in one control byte
Lens: compression · Source: Folly · Also: Lucene
Principle: Encode four 32-bit integers with a control byte of four 2-bit lengths, followed by their bytes. Decode with a table indexed by the control byte.
Why it is faster: Classic variable-length coding tests a bit in every byte, which mispredicts. The control byte gives all offsets at once, and a byte shuffle places four values in one step. It takes slightly more space for very small values.
Applies elsewhere: Web / backend: Compact id lists in caches and messages. • Native / systems: Posting lists, column stores and delta logs. • Audio / DSP / graphics: Store event times and controller values. • Embedded: Without a shuffle, use masks and unaligned loads for each value.
Watch out: Reads go past the end of the data, so the last groups need a safe path. Counts that are not multiples of four need one too. Measured for this catalogue on a Ryzen 9 7900X: in a baseline build, values that all fit one byte decoded at 0.77x to 0.80x of the plain loop.
Seen in Folly: 27494a2039 2012-06-02 The initial import contains `GroupVarint.h` with table-driven vector decoding. • 5a1dec3a2f 2018-01-31 Generated its tables at compile time rather than in a build step. • Also seen in Lucene (lucene-146): d0f63ec530 2023-11-20 The tail of a postings list, which is shorter than a block, is stored in groups of four with a shared control byte. • ebfd863ac7 2025-08-25 The fast reader is rewritten in one place: four masked loads at absolute positions if enough bytes follow, else a read by length. Lambdas and code in subclasses go away.

### folly-157 — Store sorted integers as fixed low bits and unary high bits
Lens: compression · Source: Folly
Principle: For a sorted list, store the low bits of each value in a packed array. Store the high parts as a bit vector with one set bit per element, whose position encodes the high part.
Why it is faster: Size approaches two bits plus log2(universe / count) per element. Access to the i-th value needs a select operation and one packed read, so lists can be skipped without decoding. Sparse forward pointers limit the search.
Applies elsewhere: Web / backend: Compressed id sets for search or permissions. • Native / systems: Inverted indexes, offset tables and time stamps. • Audio / DSP / graphics: Positions of transients or key frames. • Embedded: Compact address tables in flash.
Watch out: The list has to be sorted and complete before encoding. Without a fast select, forward pointers must be dense. Measured for this catalogue on a Ryzen 9 7900X: it saves only memory: random access was 15x to 58x slower than a plain 32-bit array, and a full scan at least 9x slower.
Seen in Folly: 9a90a895f6 2013-01-13 Published the Elias–Fano coding implementation. • f85b4b76bb 2015-06-03 Reduced the memory of the reader object. • 308f7da192 2015-07-01 Added a plain bit-vector list with the same interface, which suits dense lists.

### folly-159 — Remove shortcuts whose success rate has dropped
Lens: platform · Source: Folly · Also: astc-encoder
Principle: A trick that first tries a cheap way must be measured for how often it succeeds. If it nearly always fails, it only adds the cost of trying.
Why it is faster: The average cost is the attempt plus the failure rate times the normal path. Allocators and CPUs change, so an old shortcut may lose its reason. Removing it also makes the code smaller.
Applies elsewhere: Web / backend: Check hit rates of small caches in front of other caches. • Native / systems: Retest old workarounds after each hardware generation. • Audio / DSP / graphics: Reconsider hand-written approximations when math units improve. • Embedded: Remove erratum workarounds that the current chip does not need.
Watch out: Real workloads may differ from micro-benchmarks. Folly's removal made the tiniest skips slower in micro-benchmarks but helped the real workload.
Seen in Folly: 389f2c456c 2017-08-18 Removed the in-place expansion attempt from `smartRealloc`; it had succeeded in less than 0.5% of cases with current allocator versions. • b7eba90d56 2020-06-19 Removed special cases for short skips in Elias–Fano readers. They had given 2–3x in 2015 (c2c47da2b), but hurt once bit selection had become fast. • Also seen in astc-encoder (astcenc-091): aaee2df30f 2020-09-10 The message calls the quick first pass a loss in both performance and image quality for 4x4 and 5x4 blocks, and runs it only for blocks of 25 texels or more. • 9ca55411e4 2021-09-28 Uses the fast path less often at the -fastest preset. The message gives about 0.3 dB better quality for 8% of the performance at 6x6, and about 0.5 dB for 15% at 8x8. • 2042cfc1a5 2023-07-15 Replaces the test of the block size with a value in each preset, which turns the pass off for middle bit rates at the thorough preset and higher.
