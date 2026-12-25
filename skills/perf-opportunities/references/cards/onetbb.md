# oneTBB — technique cards (42)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### onetbb-NNN " onetbb.md

### onetbb-001 — Do the extra prefix-sum pass only for parts that ran early
Lens: algorithms · Source: oneTBB
Principle: A parallel prefix sum normally reads all data twice: once for block sums, once for final values. If a block starts when the total before it is already known, write its final values at once. Only blocks that started early need a sum first and a second pass later.
Why it is faster: Total work ranges from n when no parallel help arrives to about 2n when every block is taken early. The algorithm therefore costs little more than the serial loop on a busy machine. It needs an operation that can also run in "sum only" mode.
Applies elsewhere: Web / backend: Offsets for a batched export where later pages can start early. • Native / systems: Stream compaction, radix sort offsets, parallel parsing. • Audio / DSP / graphics: Summed-area tables and envelope followers over blocks. • Embedded: Running totals across two cores.
Watch out: When a block ends with a final result but the next one had already started as "sum only", the next still needs its second pass. The snippet covers this because done[] decides, not known[].
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/parallel_scan.h: a right part that was not stolen runs directly with final_scan_tag after its left neighbour; stolen parts run with pre_scan_tag and get a final_sum task later.

### onetbb-002 — Serve heap pops from freshly pushed items before sorting them in
Lens: algorithms · Source: oneTBB
Principle: When a heap receives operations in batches, append new items behind the heap without ordering them. A pop first compares the last appended item with the top: if the new item wins, it is returned in constant time. What is left is sifted in once, at the end of the batch.
Why it is faster: An item that is pushed and popped in the same batch never pays the logarithmic insertion. Appending is a plain store. The heap is touched only for items that stay, so batches with mixed traffic do far less comparing and moving.
Applies elsewhere: Web / backend: Timer queues where many timers are set and fire or are cancelled in one tick. • Native / systems: Event simulation, best-first search, schedulers. • Audio / DSP / graphics: Voice stealing by priority within one audio block. • Embedded: Batching interrupt-time inserts and ordering them in the main loop.
Watch out: The popped item is at least as large as the heap top, but another unordered item may be larger. That is allowed for concurrent operations, which have no fixed order. For a strict sequential queue it is wrong. Measured for this catalogue on a Ryzen 9 7900X: with 1,000,000 items in the heap and batches of 64 pushes and 64 pops it ran at 0.91x to 0.98x.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/concurrent_priority_queue.h, handle_operations: the first pass appends pushes and serves easy pops, the second handles postponed pops, and heapify runs once at the end.

### onetbb-003 — Keep all hash nodes in one list sorted by reversed hash bits
Lens: algorithms · Source: oneTBB
Principle: Put every element in a single sorted linked list, ordered by the bit-reversed hash. Buckets are only pointers to marker nodes in that list. When the table doubles, each bucket's part of the list is already divided correctly, so nothing moves.
Why it is faster: Reversing the bits makes the low bits, which choose the bucket, the most significant sort key. Growth is just a larger bucket count plus markers inserted on first use. Inserting needs one compare-and-swap on a list link and no bucket lock.
Applies elsewhere: Web / backend: A resizable index where writers never stop. • Native / systems: Lock-free hash sets in databases and runtimes. • Audio / DSP / graphics: Shared resource registries that grow during streaming. • Embedded: Rarely: linked lists are slow on cores without a cache, but growth without a copy may be worth it.
Watch out: The highest hash bit is lost to the marker flag, so compare full keys. Following list links misses the cache more than open addressing. Removal while others read needs a separate memory reclamation scheme. Measured for this catalogue on a Ryzen 9 7900X: on one thread it ran at 0.36x to 0.68x of a chained table that moves all nodes when it grows. Inserting from several threads at once, its real purpose, was not measured.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/detail/_concurrent_unordered_base.h is the base of the concurrent unordered containers: split_order_key_regular sets the low bit, buckets hold dummy nodes, the load factor starts at 4 with 8 buckets.

### onetbb-004 — Partition an array in parallel by pairing mirrored chunks
Lens: algorithms · Source: oneTBB
Principle: Cut the front half into chunks and pair each with the chunk at the mirrored position in the back half. Every worker partitions its pair in place by swapping misplaced elements. Afterwards each pair has misplaced elements on at most one side, and pairs are merged by swapping those leftovers toward the middle.
Why it is faster: The first partition of a parallel quicksort touches all elements; done by one thread it limits the total speed-up. Pairing lets all cores share that pass without a second buffer. For random data the leftovers are small, so the merge moves little.
Applies elsewhere: Web / backend: Splitting large in-memory column batches by a filter. • Native / systems: Parallel quicksort and nth-element selection. • Audio / DSP / graphics: Separating visible from hidden objects in place. • Embedded: Two cores partitioning a shared buffer without a second one.
Watch out: The result is not stable. If one side holds nearly all wrong items, the merge has to move many elements. The pseudocode shortens the merge: leftovers of the same kind must be slid next to the middle, not only counted. Measured for this catalogue on a Ryzen 9 7900X: from 1,000,000 items, 8 threads ran at 0.74x to 1.35x of a branchless partition on one thread.
Seen in oneTBB: a8d9731c 2026-08-27 Added the "mirror-reduce" parallel partition in include/oneapi/tbb/detail/_parallel_partition.h and used it for quicksort range splitting. Below 500 items per thread it stays serial; leftover swaps run in parallel from 8,192 items. The release notes say it "significantly improved parallel_sort performance".

### onetbb-006 — Test for already sorted input, and stop at the first proof against it
Lens: algorithms · Source: oneTBB · Also: ClickHouse
Principle: Before a parallel sort, check whether the input is already sorted. Compare the first few neighbours serially, which rejects most unsorted inputs at once. Only if they pass, scan the rest in parallel, with a shared cancel flag that workers poll now and then.
Why it is faster: Sorted input is common in practice, and proving it takes n - 1 comparisons and no writes. Random input fails within the first pairs, before any task is created. Polling every 64 items keeps the loop tight while bounding wasted work after a failure.
Applies elsewhere: Web / backend: Skip re-sorting a list that arrives sorted from the database. • Native / systems: Sort and merge libraries, index builds from presorted dumps. • Audio / DSP / graphics: Depth sorting of objects whose order rarely changes between frames. • Embedded: Checking a table in flash before sorting its copy.
Watch out: Almost sorted input pays for most of the scan and then for the sort. If the comparison is expensive or the input is never sorted, drop the scan and keep the short probe. The same scan can prove a strictly descending input, whose sorted order is simply the reverse; give NaN a fixed place first.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/parallel_sort.h: nine serial comparisons, then a parallel pretest that polls for cancellation every 64 items. • 9052aaab 2021-11-16 Added a missing return after the early sort. Before that, unsorted input was sorted and then scanned once more for nothing. • Also seen in ClickHouse (clickhouse-012): edc9253ff4 2023-09-26 `ColumnVector` and `ColumnDecimal` try the fast cases for sorted, almost sorted and reversed data before radix sort, which gets `Decimal` support too.

### onetbb-007 — Match returns with requests inside one batch
Lens: algorithms · Source: oneTBB
Principle: When a combined batch of cache operations holds both returned blocks and requests, hand the returned blocks directly to the requests. Only the surplus of one side touches the cache. A return does not need an answer, so its record can live inside the freed block and the caller leaves at once.
Why it is faster: A matched pair skips the list update, the time stamp and any clean-up. The caller of a return waits for nobody. The benefit grows with contention, since larger batches contain more pairs.
Applies elsewhere: Web / backend: Net credits and debits of an account before writing the row. • Native / systems: Allocator bins, elimination in stacks, order matching. • Audio / DSP / graphics: Voice free and voice allocate in the same audio block. • Embedded: Cancel an enable and a disable request before the bus write.
Watch out: The caller of a put must not touch the block afterwards, not even to read its own record. A strict order between operations of different threads is not kept.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbbmalloc/large_objects.cpp: the bin's operation preprocessor pairs get and put requests of a batch. Puts use the CBST_NOWAIT status and store the operation record in the freed block.

### onetbb-008 — Create a second accumulator only if the halves really overlap
Lens: laziness · Source: oneTBB
Principle: In a divide-and-conquer reduction the right half needs its own accumulator only while the left half is still running. When the right half starts, check whether the left one has finished; if so, continue in the same accumulator. The combine step then disappears as well.
Why it is faster: Most splits are run by the thread that made them, one after the other. Those cases skip creating an identity value and merging it, which can be large for containers or histograms. Space for the second accumulator is part of the join node, so no extra allocation is needed.
Applies elsewhere: Web / backend: Merging partial aggregates or JSON fragments from sub-queries. • Native / systems: Parallel histogram, set union and string builders. • Audio / DSP / graphics: Bounding box or loudness reduction over blocks. • Embedded: Two-core sums where the second core often starts late.
Watch out: Whether a combine happens now depends on timing, so floating-point results can differ between runs. Use a fixed tree when results must repeat.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/parallel_reduce.h: a right child splits the body only if the parent's reference count is still 2, and builds it in zombie_space inside the tree node. • ae0696c6 2024-02-14 Passed accumulator values through the functional form as rvalues, so large results are moved instead of copied at each step.

### onetbb-009 — Grow a lock-free lookup table by chaining a larger one in front
Lens: laziness · Source: oneTBB
Principle: For a table that only gains entries, do not rehash. When it is half full, put an empty table of double size in front of it and keep the old one linked behind. A lookup that hits in an older table copies the entry to the newest one, so the next lookup is short.
Why it is faster: Growth is one allocation and one compare-and-swap, and readers are never blocked. Entries that are still used migrate by themselves; stale ones cost nothing. The older arrays together are smaller than the newest one, so memory at most doubles.
Applies elsewhere: Web / backend: Per-tenant or per-connection context lookup that must not block. • Native / systems: Thread-local storage emulation, per-thread caches in libraries. • Audio / DSP / graphics: Per-thread scratch buffers for plug-ins called from unknown threads. • Embedded: Per-task data on a system without native thread-local storage.
Watch out: It works because keys are never removed and each key belongs to one thread. With shared keys two threads could add the same key to different arrays.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/enumerable_thread_specific.h, ets_base::table_lookup: arrays linked through next, density at most one half, and a hit in an older array is inserted into the root.

### onetbb-010 — Keep granted resources until somebody else asks for them
Lens: laziness · Source: oneTBB · Also: CPython
Principle: When a client stops using its share of a limited resource, only mark the grant as inactive if nobody else is waiting. If the client returns, it gets the same grant back with a state change. Take the resources away when another client requests them.
Why it is faster: Clients often alternate between active and inactive phases. Each full release and new request runs the search for a fair distribution, under a lock. With no competition that work leads to the same answer each time, so it can be skipped.
Applies elsewhere: Web / backend: Leases and licence seats that are revoked only under pressure. • Native / systems: Core allocation between runtimes, page caches, biased locks. • Audio / DSP / graphics: Keeping GPU memory of a hidden view until another needs it. • Embedded: Leaving a shared DMA channel configured for its last user.
Watch out: Statistics must show which grants are only parked, or the system looks full. Every request path has to be able to reclaim them. Raise the request only after a set waiting time, and make sure that the waiting thread really gets the resource.
Seen in oneTBB: 44cf9326 2023-12-13 Keep granted resources for an inactive permit when there is no demand. The message says this "allows to quickly activate this permit later". • d1a63412 2024-04-11 Re-activate a permit without a resource search when its minimum is already satisfied. • 51d30cbe 2024-07-29 Renegotiate on idle only when there is demand. • Also seen in CPython (cpython-151): 074e5ed974 2009-11-10 Rebuilt the global interpreter lock in this way: a waiting thread asks for it after 5 ms, and the holder waits until another thread has taken it over. Before that, the lock was released after a fixed number of instructions.

### onetbb-011 — Reclaim holes in place before deciding to grow
Lens: amortization · Source: oneTBB
Principle: A queue whose middle entries can be taken early fills up with holes. When it reaches its end, count the live entries first. Slide them down if that frees enough room, and allocate a larger buffer only if it does not.
Why it is faster: Compaction reuses a buffer that is already in cache and skips the allocator. Growing on every overflow lets a queue with few live items expand without limit. The slack requirement keeps the next compaction from happening right away.
Applies elsewhere: Web / backend: Timer or subscription arrays with cancelled entries. • Native / systems: Event queues, undo logs, work deques with skipped items. • Audio / DSP / graphics: Active voice or particle lists where members die out of order. • Embedded: Fixed-capacity queues where compaction may avoid ever needing a second buffer.
Watch out: Order is preserved, but indices change, so nobody may hold one across the call. Without the slack term a nearly full queue compacts on every push. Make the slack a share of the size. Measured for this catalogue on a Ryzen 9 7900X: with 1,000 entries waiting and the first always taken, a fixed slack of 16 places was 9-10x slower than a quarter of the array. If entries leave from the middle, a ring that closes the hole at once by moving the shorter side was 1.7-3.8x faster than compaction; if the first is always taken it ran at 0.46-0.90x with up to 1,000 waiting.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/arena_slot.h, prepare_task_pool: counts non-null tasks, reallocates only if the result exceeds the size minus a quarter of the 64-entry minimum, and doubles at least.

### onetbb-012 — Split hash buckets on first access after the table has grown
Lens: amortization · Source: oneTBB
Principle: When a power-of-two hash table doubles, only publish the new mask and mark the new buckets as "not split yet". The first operation that reaches such a bucket moves its entries over from the one parent bucket they can be in.
Why it is faster: No operation pays for a full rehash, so the worst-case latency stays small. The work is spread over the threads that use the table, and buckets nobody visits are never split. The cost is one extra check per access.
Applies elsewhere: Web / backend: Session stores and caches that must not pause while they grow. • Native / systems: Concurrent hash maps, symbol tables, connection tables. • Audio / DSP / graphics: Growing glyph or voice lookup tables without a frame spike. • Embedded: Real-time systems with a hard limit per operation.
Watch out: Iteration over the whole table must split pending buckets first or handle them. With threads, take the locks in the order child then parent, everywhere. Measured for this catalogue on a Ryzen 9 7900X: total insertion time was worse, 0.47x to 0.66x of rehashing at once; only the slowest single insert became 1.0x to 2.3x shorter.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/concurrent_hash_map.h: buckets start with an empty_rehashed marker and rehash_bucket pulls nodes from the parent, whose index is the bucket's own without its highest bit.

### onetbb-013 — Fetch more after the second miss in a row
Lens: amortization · Source: oneTBB
Principle: A first miss may be a single event, so fetch one unit. If the next request misses as well, the consumer is probably growing: fetch several units with one trip to the shared source and keep the rest locally.
Why it is faster: It cuts the number of trips to a locked or remote source while demand grows, without filling caches of threads that need only one unit. The detector is one flag that is cleared by any hit.
Applies elsewhere: Web / backend: Read ahead the next page only after two sequential requests. • Native / systems: Slab and page allocators, ID block leasing. • Audio / DSP / graphics: Streaming more tiles once the camera keeps moving. • Embedded: DMA burst length raised after repeated underruns.
Watch out: With EXTRA = 2 the leftover produces a hit that clears the flag, so misses alternate between one and two units. For steep growth use a counter that doubles instead. Counted in a model for this catalogue: it saved 22-33% of the trips of one unit each, and doubling up to 16 units saved 48-94%.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbbmalloc/frontend.cpp: lastAccessMiss in the per-thread slab pool switches to numOfSlabAllocOnMiss = 2. src/tbbmalloc/backend.cpp follows the same thought and adds three extra regions when it maps memory for small blocks.

### onetbb-014 — Let each cache bin learn how long it should keep freed blocks
Lens: caching · Source: oneTBB
Principle: Do not cache the first freed block of a size; just note the time. If a request for that size comes later and misses, the time since the last clean-up shows how long the block should have been kept. Use twice that as the bin's keep time, and forget it after a long silence.
Why it is faster: Retaining large blocks avoids mapping, page faults and zeroing, but it holds memory. A learned time per size keeps what is really reused and lets one-time buffers go at once. The clock can be a counter of cache operations, which is cheaper than a timer.
Applies elsewhere: Web / backend: Time-to-live per key class, learned from misses shortly after expiry. • Native / systems: Allocator caches, file-handle and connection caches. • Audio / DSP / graphics: Keeping render targets of a given size between frames. • Embedded: Deciding how long a peripheral stays powered after use.
Watch out: Memory use can grow with the learned time, so add an upper bound on total cached size relative to live size. The factors 2 and 16 are tuned values, not laws.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbbmalloc/large_objects.cpp: ageThreshold is set to OnMissFactor times the time since the last clean-up, LongWaitFactor resets it, and huge objects use smaller factors than large ones. • 451e76ef 2022-05-26 Fixed a size comparison at the upper limit of cached huge objects.

### onetbb-016 — Prove that a pointer is yours with a back-reference table
Lens: lookup-tables · Source: oneTBB
Principle: Store in each block header a small index into a table whose entry points back to that header. To test a foreign pointer, read the supposed header, check that the index is in range, and compare the table entry with the header's address. Random bytes cannot pass, because the table is under your control.
Why it is faster: The test takes a few loads and no lock, and does not depend on the number of blocks. It replaces a search tree over address ranges. The table entries are packed, so they cost one word per block.
Applies elsewhere: Web / backend: Handles with slot and generation, checked against a table. • Native / systems: Allocator replacement in processes with several allocators, conservative garbage collection. • Audio / DSP / graphics: Validating resource handles from plug-ins. • Embedded: Checking message pointers from another core.
Watch out: A block must clear its table entry before its memory is unmapped. Reading the supposed header of a foreign pointer can fault if it lies in an unmapped page; rounding within the same page is safe, larger blocks need a check. Measured for this catalogue on a Ryzen 9 7900X: if all blocks lie in one reserved region, a bitmap indexed by block number was 3.1x to 10.6x faster.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbbmalloc/backref.cpp: a two-level table of back references; the allocator uses it to tell slab objects, large objects and foreign pointers apart.

### onetbb-021 — Pick a random other index in one draw, and peek before locking
Lens: cpu-microopt · Source: oneTBB
Principle: To choose uniformly among everyone but yourself, draw from n - 1 values and shift the ones at or above your own index by one. Bound n by the highest slot ever used, and look at the candidate with a plain load before trying its lock.
Why it is faster: There is no retry loop with an unpredictable branch, and no draw is wasted on yourself. The high-water bound keeps thieves from probing slots that never had a thread. The peek avoids taking a remote line in exclusive state for an empty victim.
Applies elsewhere: Web / backend: Choosing a random peer for gossip or hedged requests. • Native / systems: Work stealing, randomised load balancing with power of two choices. • Audio / DSP / graphics: Shuffled playlists or dithering patterns that must not repeat the last value. • Embedded: Channel hopping that never picks the current channel.
Watch out: The modulo has a small bias for large n. The high-water mark never shrinks, so one burst of threads leaves a wider scan behind. Measured for this catalogue on a Ryzen 9 7900X: a single draw gained only 0.95-1.05x over drawing again; against locking each queue before the look it gave 1.03-2.22x with 64 queues.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/arena.cpp: the victim index skips the thief's own slot this way, my_limit records the high-water mark of occupied slots, and the victim's pool is tested before locking.

### onetbb-022 — Draw a geometric random level with one random number and a bit scan
Lens: cpu-microopt · Source: oneTBB · Also: Valkey
Principle: A skip list needs levels where each next level is half as likely. Rather than tossing a coin per level, take one uniform random integer and use the position of its highest set bit. This works wherever a geometric distribution with ratio one half is needed.
Why it is faster: The loop needs on average two random numbers and ends with an unpredictable branch. The bit scan is one instruction with fixed latency and one draw. The random state can be kept per thread, so inserts share nothing here.
Applies elsewhere: Web / backend: Exponential retry jitter or sampling traces at 1, 1/2, 1/4 rates. • Native / systems: Skip lists, treaps, probabilistic counters. • Audio / DSP / graphics: Voss-style pink noise, where the row to update has a geometric distribution. • Embedded: Sampling log levels without floating point.
Watch out: Use the high-quality bits of the generator. The +1 keeps the bit scan away from zero, which has no highest bit. If each further level has a chance of 1 in 4, halve the count of leading zeros and round down.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/detail/_concurrent_skip_list.h, concurrent_geometric_level_generator: max_level - log2(random + 1) - 1 with a per-thread engine. • f71cccc7 2026-02-24 Moved the engine into the same per-thread record as the size counter. • Also seen in Valkey (valkey-057): d21d529851 2025-09-22 Skip list inserts take the level from one 64-bit random number with a count-leading-zeros instruction. The skip list was replaced by a tree in 2026.

### onetbb-025 — Keep wait queues in one global table, hashed by address
Lens: memory-layout · Source: oneTBB · Also: CPython
Principle: A lock needs a wait queue only while somebody waits. Put the queues in a fixed global table and choose one by hashing the lock's address. The lock itself shrinks to a byte or a word. Each waiter records the address and a reason, so unrelated waiters in the same queue are left asleep.
Why it is faster: Small locks can be embedded in every object without a memory penalty, and creating one is just writing zero. The table is touched only after spinning has failed. Collisions cost a little extra list walking, and the table size makes them rare.
Applies elsewhere: Web / backend: A fixed pool of wait lists for per-key locks in a server. • Native / systems: Kernel futexes, parking lots, per-object monitors in language runtimes. • Audio / DSP / graphics: One lock per texture or sample page without per-lock overhead. • Embedded: Share a few event groups between many small resources.
Watch out: Hash the address with its low bits shifted, since aligned objects share them. A long-running predicate under a queue lock delays unrelated locks in the same entry.
Seen in oneTBB: 4523a761 2021-03-01 Added src/tbb/address_waiter.cpp with 2,048 monitors. Its comment derives the size from at most about 1,000 threads and critical sections far shorter than a time slice. rw_mutex uses the reason field to wake only readers or only writers. • Also seen in CPython (cpython-137): 69cf913ba1 2012-06-22 The older lock type first tries to take the lock without waiting; only if that fails does it release the global lock and block. • 0c89056fe5 2023-09-19 Added a mutex of one byte with a table of waiting threads. The message gives lock plus unlock without contention as 11 ns instead of 44 ns on Linux, 13 instead of 18 on macOS and 13 instead of 38 on Windows.

### onetbb-026 — Grow an array by adding segments that double in size
Lens: memory-layout · Source: oneTBB · Also: Cap'n Proto, Bevy
Principle: Store a growing array as a short table of segments, each as large as all earlier ones together. The segment number is the position of the highest set bit of the index. Store each segment pointer already shifted back by the segment's first index, so an element is table[segment][index].
Why it is faster: Growing never copies or moves elements, so references stay valid and other threads can keep reading. The table needs only one entry per bit of the index. Access costs a bit scan and one extra load, and the pre-shifted pointer removes a subtraction.
Applies elsewhere: Web / backend: Append-only in-memory logs with stable record addresses. • Native / systems: Symbol tables, arenas, thread registries read without locks. • Audio / DSP / graphics: Growing sample or vertex pools while other threads read them. • Embedded: Avoiding a copy that needs old and new buffer at once.
Watch out: Elements are not contiguous, so they cannot be passed as one block. In languages where out-of-range pointers are undefined, keep the bias as an integer. In a concurrent version readers must know when an element is constructed. Measured for this catalogue on a Ryzen 9 7900X: random reads ran at 0.35x to 0.62x of a contiguous array, and appending 30,000 items at 0.22x to 0.25x. Filled from empty, 0.51-1.75x of an array that doubles in memory that was used before, and 1.26-2.88x with a million elements in new memory. If the consumer accepts several pieces, write the segments out with one gathered call and never join them.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/detail/_segment_table.h and concurrent_vector.h; the first few segments are merged into one allocation when the initial size is known. • 63a2a4da 2024-11-04 Fixed a race in concurrent grow_by in this structure. • Also seen in Cap'n Proto (capnp-043): fe29fa0802 2013-03-16 The message arena keeps the first segment and a list of further ones, allocates from the last and opens a new one when it is full; its comment explains that searching all earlier segments would make allocation O(n). • 5579ec343b 2013-04-11 References to another segment use a distinct "far pointer" form, revised here so a reader can tell the double-hop case before following it. • Also seen in Bevy (bevy-085): 1bd6400e51 2026-01-22 The free list of the shared entity allocator is a buffer of power-of-two chunks, so that threads can read it while it grows.

### onetbb-031 — Use separate high and low marks so a cache does not oscillate
Lens: allocation · Source: oneTBB · Also: Faiss
Principle: When a cache exceeds its high mark, empty it down to a low mark, not just below the limit. The same goes for state changes: a full block becomes usable again only when a quarter of it is free, not after a single release.
Why it is faster: With one threshold, a workload that moves around it triggers the expensive transfer on each operation. A gap between the marks guarantees a minimum number of cheap operations per transfer, so its cost is spread over them. The price is a little more memory held.
Applies elsewhere: Web / backend: Connection pools and autoscalers with separate up and down limits. • Native / systems: Page caches, write-back throttling, per-CPU page lists. • Audio / DSP / graphics: Streaming buffers: refill below one mark, stop at another. • Embedded: Heater, fan and battery control; flow control with XON and XOFF.
Watch out: A batch that is too large causes a latency spike. The marks times the number of threads give the memory that can sit idle. If the trimmed list holds ranked entries, headroom leaves fewer of them on average, so check result quality as well as speed.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbbmalloc/frontend.cpp: the per-thread slab pool uses POOL_HIGH_MARK 32 and POOL_LOW_MARK 8, the local cache of large objects has its own pair, and emptyEnoughToUse asks for a quarter of a slab. • Also seen in Faiss (faiss-030): 748c0311e4 2026-03-18 Added headroom when neighbour lists of an HNSW graph overflow. The message describes throughput falling as lists fill up, and a build of 10 million vectors on 192 threads that took 177.9 s before the change.

### onetbb-032 — Cache costly objects in a small ring, reuse the newest, destroy the oldest outside the lock
Lens: allocation · Source: oneTBB
Principle: Keep a fixed ring of released objects such as stacks or coroutines. A release writes to the head and may push out the oldest entry. A request takes the entry just before the head. Destroy the pushed-out object after unlocking.
Why it is faster: Creating a stack needs system calls and page faults, so reuse saves much. The newest object is the most likely to be in cache. The ring bounds the memory without any counting, and the slow destruction does not extend the critical section.
Applies elsewhere: Web / backend: Worker processes, compiled templates or database cursors kept for reuse. • Native / systems: Thread and coroutine stacks, large scratch buffers. • Audio / DSP / graphics: Temporary render targets, convolution engines. • Embedded: Task control blocks with their stacks.
Watch out: Cached objects must be reset, and secrets in old stacks may need clearing. Size the ring from the number of threads, not from a guess.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/arena.h, arena_co_cache: a ring of suspended dispatchers with their coroutine stacks, protected by a spin mutex; the replaced one is cleaned up after the lock is released.

### onetbb-034 — Fold the lock and the empty state into the pointer they protect
Lens: concurrency · Source: oneTBB
Principle: When a lock guards access to one buffer, reserve two impossible pointer values: one for "nothing here" and one for "locked". A single word then answers three questions: is there work, is it busy, and where is it.
Why it is faster: A visitor that finds nothing reads one shared word and writes none, so the owner keeps its cache line. Taking the lock also yields the pointer, so there is no second load of the guarded field. The cost is that every reader must know the two reserved values.
Applies elsewhere: Web / backend: A connection slot whose handle field is null, "busy" or the handle itself. • Native / systems: Object headers, hash buckets and free lists guarded by a tagged pointer. • Audio / DSP / graphics: Buffer swap chains where the buffer index doubles as "being written". • Embedded: A DMA descriptor pointer with reserved values for idle and in use.
Watch out: The emptiness answer is only a hint: it may be stale by the time the caller acts. If the owner replaces the buffer it must do so while holding the lock value.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/arena_slot.h: task_pool is EmptyTaskPool, LockedTaskPool or the array address; lock_task_pool swaps in LockedTaskPool and returns the address. • 358d8e04 2026-08-27 Kept the encoding and used the two sentinels as the two failure results of a bounded lock attempt.

### onetbb-037 — Detect "all empty" with a token that any producer can break
Lens: concurrency · Source: oneTBB
Principle: To clear a shared "work available" flag safely, first replace it with a token unique to this scan, then scan all queues, then try to swap the token for "empty". A producer that arrives meanwhile sets the flag again, which makes the final swap fail.
Why it is faster: The scan needs no lock and never stops producers. A producer that finds the flag already set only reads it, so the common case generates no coherence traffic. The unique value prevents a second scan from being mistaken for the first.
Applies elsewhere: Web / backend: Idle detection for a worker fleet sharing one status key with compare-and-set. • Native / systems: Termination detection, epoch reclamation, dirty flags cleared by a background flusher. • Audio / DSP / graphics: A "scene changed" flag cleared by the renderer while the UI thread may set it. • Embedded: Deciding to enter deep sleep while interrupts can still post events.
Watch out: A constant busy value is wrong: scan A can then finish on scan B's marker. The producer must make its item visible before it reads the flag.
Seen in oneTBB: b15aabb3 2021-01-26 Extracted the protocol into the atomic_flag class in src/tbb/arena.h with test_and_set and try_clear_if; the busy value is the address of a local variable. • 51c0b2f7 2020-09-25 Source import, with the same idea as SNAPSHOT_EMPTY, SNAPSHOT_FULL and a busy value in my_pool_state.

### onetbb-038 — Append to a many-producer list with a single exchange
Lens: concurrency · Source: oneTBB
Principle: Keep a pointer to the last node. A producer swaps itself in as the last node and then links the previous one to itself. Producers never retry. The single consumer handles the short moment when a node is swapped in but not yet linked.
Why it is faster: An exchange always succeeds, so the cost per push stays constant under contention, where a compare-and-swap loop would retry. No lock means a descheduled producer delays only the consumer, and only for the items after its own.
Applies elsewhere: Web / backend: Log or event collectors with many writers and one flusher. • Native / systems: Actor mailboxes, remote-free lists, asynchronous I/O submission. • Audio / DSP / graphics: Control messages from several threads to one audio callback. • Embedded: Interrupt handlers posting to one main loop.
Watch out: A producer paused between its two steps hides later items from the consumer. The consumer's wait is short but not bounded, so avoid it in hard real-time code. Measured for this catalogue on a Ryzen 9 7900X: on one thread it only tied with a compare-and-swap loop, 1.06x to 1.07x; as a queue to one reader it ran at 0.88-0.96x of a stack with compare-and-swap for 1 sender and at 1.08-1.20x for 4 and 11 senders.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/mailbox.h: push swaps my_last with the address of the new proxy's link field and then writes the link; internal_pop handles the single-element case with one compare-and-swap.

### onetbb-039 — Count outstanding work per thread, and touch the root only at zero crossings
Lens: concurrency · Source: oneTBB
Principle: A single counter of unfinished tasks is written twice per task by every thread. Give each creating thread a leaf counter under the root. A leaf adds one to the root when it leaves zero and removes it when it returns to zero.
Why it is faster: Atomic operations on one line are serialised across all cores, so the root counter becomes the limit as cores are added. Leaf counters are touched mostly by one thread, and the root sees a small fraction of the updates.
Applies elsewhere: Web / backend: In-flight request counts kept per worker and summed only at drain time. • Native / systems: Task groups, latches, shared pointers copied by many threads. • Audio / DSP / graphics: Outstanding tile counts per producer thread. • Embedded: Per-core counts of active jobs with one global "all idle" word.
Watch out: A leaf that swings between 0 and 1 gains nothing. Leaf counters must outlive the last task that refers to them, which needs its own ownership rule. Measured for this catalogue on a Ryzen 9 7900X: if each thread has only one task outstanding at a time, every task crosses zero, and it ran at 0.49x to 0.68x.
Seen in oneTBB: 1f52f509 2024-07-09 "scalability improvement in task_group": added wait_tree_vertex_interface, reference_vertex and a per-thread get_thread_reference_vertex. • fa237b90 2024-07-31 Used the per-thread vertices for items added by a parallel_for_each body. • 306c75f5 2024-08-01 Used them for tasks created by flow graph nodes.

### onetbb-042 — Attach sleeping to any lock-free condition with an event count
Lens: concurrency · Source: oneTBB · Also: Eigen, LMAX Disruptor
Principle: A waiter registers, then checks its condition again, and only then sleeps. A notifier first makes the condition true and then looks for registered waiters. If there are none it returns after one load. The condition itself needs no lock.
Why it is faster: The usual case, a signal with nobody asleep, costs a fence and a load instead of a mutex and a system call. Waiters are unlinked under a short lock and woken after it is released, so they do not immediately block on that lock.
Applies elsewhere: Web / backend: Long-poll endpoints: register, re-check, then suspend. • Native / systems: Blocking wrappers around lock-free queues. • Audio / DSP / graphics: A streaming thread that sleeps until the ring buffer drops below a mark. • Embedded: Post to a semaphore only if the task control block shows a waiter.
Watch out: Both fences are required. The missing one is invisible on x86 and shows up as a rare hang on ARM. In a stream, a fence and a look at the flag before the exchange was 1.99-3.54x faster than an exchange for each message.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/concurrent_monitor.h: prepare_wait, commit_wait and cancel_wait, with an epoch check and a "skipped wakeup" flag that absorbs a late token. • 8dcbd5b1 2020-11-18 Rewrote the monitor as a template with typed contexts, so that a notifier can wake only the waiters whose context matches. • 583ff863 2026-09-09 Fixed lost wake-ups on AArch64: a read-modify-write is a full fence on x86, but elsewhere the notifier needs an explicit one. • Also seen in Eigen (eigen-111): 78a51abc12 2016-04-14 Added an event count of this kind. The comment outlines the argument that both sides cannot miss each other. • 6560692c67 2019-02-22 Lets threads finish or cancel the wait in any order by counting pending signals. The message says that the old order caused spinning that used much CPU time. • dc7dbc2df7 2016-05-09 Takes a task directly from the queue found in the second check, instead of searching again. • Also seen in LMAX Disruptor (disruptor-036): 1a598e992d 2011-09-10 First form: a counter of waiting threads lets the publisher skip the lock. Removed in November 2012 by 5c485a4c9a, whose subject speaks of possible failure conditions. • 3280f8f406 2013-11-15 New strategy with a flag that the publisher swaps for false. • 9d906bac4b 2013-11-16 Tried a count of waiters in place of the flag. • fdab02d268 2013-11-16 Back to the flag, now raised before the position is checked again. • 4bc202deca 2014-03-10 Raises the flag with an atomic swap instead of a plain volatile store. • cd4e40409b 2014-03-10 Put the strategy back after 5a996488c3 had removed it earlier the same day. It is still offered as an option; the default remains the strategy that always signals. • 5c5a33850e 2016-03-23 While a producer waits because the ring is full, it also signals the waiting side, through whichever waiting strategy the ring uses. Reverted in 2018 by 85905a0f48.

### onetbb-044 — Merge concurrent adjustments and let one thread apply the sum
Lens: concurrency · Source: oneTBB
Principle: When many threads adjust a shared total under a lock, let them first add their delta to a pending word. The thread that finds the word at rest becomes the collector: it takes the whole accumulated sum and applies it once. The others return immediately.
Why it is faster: N lock acquisitions become N atomic additions plus one lock acquisition per burst. Opposite requests cancel out before they reach the expensive step. A count in the upper bits tells "at rest" apart from "deltas that add up to zero".
Applies elsewhere: Web / backend: Coalescing scale-up and scale-down requests, or counter flushes to a database. • Native / systems: Reference count batching, demand estimation in schedulers. • Audio / DSP / graphics: Combining several parameter nudges into one filter recalculation. • Embedded: Merging power-vote changes before touching a slow regulator.
Watch out: Take the sum only once the lock is held: taken before it, hardly anything is merged. A caller that returns early does not know when its delta takes effect. If it must be applied on return, it has to wait. Check the bit widths against the maximum number of threads. Measured for this catalogue on a Ryzen 9 7900X: with contended calls and a costly apply step it was 10x to 250x faster than locking for each call; taking the sum before the lock ran at 0.2x to 1.0x.
Seen in oneTBB: c4568449 2023-06-16 The market refactoring introduced thread_request_serializer with pending_delta_base = 1 << 15. Only the caller that sees the base value enters the critical section and adjusts the number of worker threads.

### onetbb-045 — Order updates per client with tickets instead of a global sequence
Lens: concurrency · Source: oneTBB
Principle: If updates must be applied in order only within one client, give each client its own ticket and serving counters. Find out which ordering is really required, then attach the ordering state to that object.
Why it is faster: With one global sequence a slow update for client A stalls the updates of all others. Per-client counters limit the wait to threads of the same client. The change is two counters moved from the shared object to the client.
Applies elsewhere: Web / backend: Partition an ordered event stream by customer or document. • Native / systems: Per-connection send ordering, per-file journal ordering. • Audio / DSP / graphics: Per-voice or per-layer command ordering instead of one global list. • Embedded: Per-channel DMA completion ordering.
Watch out: A thread that takes a ticket and then fails must still advance the serving counter. Check that apply() touches no shared state that relied on the global order.
Seen in oneTBB: 4d3f9752 2021-09-02 "Performance: Avoid lock during working with multiple arenas". The message says the order of adjust_demand calls must hold per arena, not for the whole market; both epoch counters moved into the arena.

### onetbb-049 — After a failed lookup, restart only if growth moved this key
Lens: concurrency · Source: oneTBB
Principle: A lookup that raced with table growth may have searched the wrong bucket. Do not lock out growth, and do not restart every time the size changed. Check the added mask bits against the hash: only if the key now belongs in another bucket, and that bucket was already split, must the search run again.
Why it is faster: A hit is always valid, so only misses pay for the check, and that is one load and a few bit operations. Half of the keys stay in place at each doubling. Readers never write shared state to protect themselves against a resize.
Applies elsewhere: Web / backend: Clients of a resharded store retry only if the key's slot moved. • Native / systems: Lock-free or lazily split hash tables, extendible hashing. • Audio / DSP / graphics: Resource lookup by hash while a loader adds entries. • Embedded: Flash translation tables that double while being read.
Watch out: The test that the target bucket is still unsplit must be made while the old bucket's lock is held. Otherwise a split can happen between the search and the test.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/concurrent_hash_map.h: check_mask_race compares the masks, and check_rehashing_collision looks at the bucket the key would have moved to.

### onetbb-052 — Notify the owner only when a remote-free list stops being empty
Lens: concurrency · Source: oneTBB
Principle: Other threads return objects to a per-block list by compare-and-swap. The thread whose push found the list empty also puts the block into the owner's mailbox. Later pushes to the same block do not, because the owner has already been told.
Why it is faster: The owner learns which of its many blocks have returned objects without scanning them. The mailbox lock is taken once per block and drain, not once per object. The old value of the swap gives the answer for free.
Applies elsewhere: Web / backend: Mark a session dirty once and queue it once, however many updates follow. • Native / systems: Remote frees, ready lists in event loops, dirty-page queues. • Audio / DSP / graphics: Queue a voice for parameter update on its first change in a block. • Embedded: Set a "has data" event only on the empty to non-empty change.
Watch out: The owner must remove the block from the mailbox before it empties the block's list. The other way round, a push in between is recorded nowhere. The block must stay alive until the push to the mailbox is complete.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbbmalloc/frontend.cpp: freePublicObject links the slab into the mailbox of the owner's bin only when the public list was empty, and the owner privatizes the whole list later.

### onetbb-053 — Skip locked bins first, and ask the slow source only if few were locked
Lens: concurrency · Source: oneTBB
Principle: When searching several locked bins for a suitable block, use try-lock and pass over busy ones, counting them. If nothing was found but many bins were busy, search again, because memory may well be there. Go to the operating system only when the search was mostly complete.
Why it is faster: Threads spread over bins instead of queuing on the best one. Counting skipped bins separates "there is none" from "I could not look", which avoids growing the heap only because of contention. A system call costs far more than a second pass.
Applies elsewhere: Web / backend: Try the next shard or replica and count timeouts apart from misses. • Native / systems: Allocators, multi-queue schedulers, buffer managers. • Audio / DSP / graphics: Find a free staging buffer among several rings. • Embedded: Probe several mailboxes without waiting on a hardware lock.
Watch out: The choice may be a worse fit than the best bin offers. Add a pause or limit between rounds, so that heavy contention does not turn into a spin loop.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbbmalloc/backend.cpp, genericGetBlock: numOfLockedBins is compared with a threshold of 2, or 0 for large requests and fixed pools, before new memory is requested.

### onetbb-054 — Use the size word at a block boundary as the lock for merging neighbours
Lens: concurrency · Source: oneTBB
Principle: Each free block stores its size at both ends, next to its neighbours. Reserve small values of that word for states such as "in use" and "locked". A thread that frees memory locks a neighbour by swapping its size for the lock value. If the neighbour is busy, it queues the merge for later.
Why it is faster: Merging locks only the two or three blocks involved, not the whole heap. The swap returns the size, so locking and reading are one step. Deferring a merge means that nobody waits inside free.
Applies elsewhere: Web / backend: Merging adjacent free time slots or ranges stored as rows with a status field. • Native / systems: Coalescing allocators, extent managers in file systems. • Audio / DSP / graphics: Sub-allocating GPU heaps from several threads. • Embedded: A small heap shared by two cores.
Watch out: When a neighbour is locked, its bin entry must be removed too, and lock order between bin and block needs care. Deferred merges must be retried before the heap is declared full.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbbmalloc/backend.cpp: GuardedSize keeps either a size or a state such as LOCKED or COAL_BLOCK in one word; blocks whose neighbours are busy go to a coalescing queue.

### onetbb-055 — Copy inherited state without a lock and validate it with an epoch
Lens: concurrency · Source: oneTBB
Principle: A child object copies a flag from its parent while a rare broadcast may be changing that flag in all descendants. Let the child read an epoch, copy, make itself visible, and compare the epoch with the global one. Only if they differ does it take the broadcast lock and copy again.
Why it is faster: Creating children is frequent and broadcasts are rare, so the common path should not touch a global lock. The epoch check costs two loads. The broadcaster does all the heavy work: it walks every thread's list of objects, so children need no link from the parent.
Applies elsewhere: Web / backend: Read permissions with a version, and re-read under a lock only if the version moved. • Native / systems: Sequence locks, read-mostly configuration, cancellation trees. • Audio / DSP / graphics: Inherit transforms or mute state from a parent while the UI may change it. • Embedded: Copy a multi-word sensor record guarded by a sequence number.
Watch out: Compare the epoch of the parent's list, not two reads of the global epoch. With the global one, a child created in the middle of a walk can be missed.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/task_group_context.cpp, bind_to_impl: "Speculative propagation from the parent together with epoch counters" avoids locks when there is no contention. • 35147e00 2021-07-16 Simplified the list protocol underneath to one mutex per thread list and kept the epoch check.

### onetbb-057 — Offer a task in two queues and settle ownership with one swap
Lens: scheduling · Source: oneTBB
Principle: A task may have a preferred worker, yet must not wait for it. Put a small proxy in the preferred worker's mailbox and also in the creator's queue. Whoever reaches it first claims it with one compare-and-swap; the other finds it taken and frees the proxy.
Why it is faster: The preferred thread gets work whose data is probably in its cache, and nobody idles if that thread is busy. Neither queue needs removal from the middle. The cost is one small allocation and one atomic operation per task with a preference.
Applies elsewhere: Web / backend: Sticky sessions with a fallback: offer a job to the warm instance and to the shared queue. • Native / systems: Affinity-aware thread pools, NUMA-local queues with a global backup. • Audio / DSP / graphics: Offer a tile to the thread that drew it last frame and to the common pool. • Embedded: Give a job to the core whose tightly coupled memory holds the data, with a fallback core.
Watch out: After a successful claim do not touch the proxy again. That exact mistake needed a fix here.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/mailbox.h: task_proxy packs the task pointer with a pool bit and a mailbox bit; thieves also skip proxies whose recipient is idle and about to fetch them. • 4a193e1e 2026-12-16 Fixed a use-after-free on this path: the slot field was read after the claiming swap, when the other side could already have freed the proxy.

### onetbb-058 — Remember which worker ran each chunk and send it there again
Lens: scheduling · Source: oneTBB
Principle: When the same loop runs many times over the same data, record who executed each chunk and use that record as the placement hint for the next run. The hint is soft: a chunk may still be stolen, and the record is then updated.
Why it is faster: A chunk that returns to the same core finds its data in that core's cache. The record is one small integer per chunk. The gain disappears when the data does not fit the combined caches, or when so little fits that memory bandwidth decides the speed.
Applies elsewhere: Web / backend: Route a shard's batch job to the instance that handled it last time. • Native / systems: Iterative solvers, stencil codes, repeated passes over the same arrays. • Audio / DSP / graphics: Assign screen tiles or mixer buses to the thread that owned them last frame. • Embedded: Keep a periodic task on the core whose local cache is warm.
Watch out: The number of chunks must be the same between runs. The user has to keep the record alive and must not share it between loops that run at the same time. Measured for this catalogue on a Ryzen 9 7900X: with uniform work on 8 threads it only tied with a shared chunk counter, 0.82x to 1.12x. Uneven chunk costs that repeat from run to run, its real purpose, were not measured.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/partitioner.h: affinity_partitioner keeps an array of slot numbers (16 entries per thread) and spawns each subrange with the remembered slot; note_affinity updates the array.

### onetbb-060 — Split a range in proportion to the workers on each side
Lens: scheduling · Source: oneTBB
Principle: Halving a range gives a power-of-two number of pieces, which is uneven when the number of workers is not a power of two. Split the worker count into two whole parts and divide the range in the same ratio, until each part has one worker.
Why it is faster: With uniform work the slowest worker decides the finish time. Binary halving for 6 workers makes 8 pieces, so two workers get double the load. Proportional splitting makes exactly 6 nearly equal ones, with the same logarithmic spawn depth.
Applies elsewhere: Web / backend: Split a scan over 6 or 12 replicas without rounding to 8 or 16. • Native / systems: Static loop scheduling, parallel file copy, matrix rows by thread. • Audio / DSP / graphics: Divide scan lines among an odd number of raster threads. • Embedded: Divide a buffer between cores of different speed by using weights for the counts.
Watch out: It assumes equal cost per item. For irregular work use demand splitting. Ranges with a coarse grain need the cut rounded to a grain boundary.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/partitioner.h: proportional_mode builds a proportional_split(left, right) from the number of divisions left, and the range type applies the ratio.

### onetbb-061 — Let idle workers linger briefly before they go to sleep
Lens: scheduling · Source: oneTBB
Principle: Parallel sections often follow each other within a short time. After work runs out, let workers keep polling for a bounded time before they leave and sleep. End the wait early when another group needs threads, and let the application switch it off.
Why it is faster: Putting a thread to sleep and waking it costs two system calls and a scheduler delay, often more than a short parallel section. Lingering trades idle CPU time for that latency. On hybrid or power-limited chips the extra activity can slow the serial code in between.
Applies elsewhere: Web / backend: Keep a warm worker or connection for a moment after the last request. • Native / systems: Thread pools between solver iterations, spin-then-park locks. • Audio / DSP / graphics: Render threads between passes of the same frame. • Embedded: Stay in light sleep before entering deep sleep when a new event is likely.
Watch out: The repository records both a gain and a regression. Give users a switch, and disable it by default where core frequency depends on the number of busy cores.
Seen in oneTBB: 92c8529f 2024-04-24 Made workers of non-hybrid CPUs wait 1 ms before leaving an arena, unless work arrives or other arenas ask for workers. The release notes list improved performance on non-hybrid CPUs, and the parallel_phase RFC says it "significantly improved performance for various applications on high thread count systems". • a9fcf497 2025-01-24 Added the parallel_phase API, with which the program marks the period in which workers should stay. • 0b30ba31 2026-03-06 Added a global switch for fast leave. Its RFC cites a report of about 8% longer wall-clock time for short parallel phases mixed with single-threaded work.

### onetbb-063 — Let threads that wait for a one-time initialisation join its work
Lens: scheduling · Source: oneTBB
Principle: When one thread runs an expensive one-time computation that is itself parallel, others that need the result should not just block. Publish a handle to the running work in the state word; later arrivals enter that work, help until it is done, and then read the result.
Why it is faster: Blocked threads leave cores idle exactly when there is known work, and in a task pool they can block the workers that the initialisation needs. After completion the cost is one load. Several fields packed in one word avoid a lock around the state.
Applies elsewhere: Web / backend: Single-flight cache fills where waiting requests process part of the fill. • Native / systems: Lazy index builds, one-time table generation in thread pools. • Audio / DSP / graphics: First-use generation of wavetables or shader variants. • Embedded: Start-up calibration that a second core can share.
Watch out: A helper may pick up unrelated tasks if the work is not isolated, which can deadlock on locks it holds. Decide what happens when the function throws: the state should return to NEW.
Seen in oneTBB: bf1f2ab6 2021-06-02 Added collaborative_call_once: the state word holds the runner pointer and a reference count in its low bits, and late threads join the runner's arena to take part in its tasks.

### onetbb-064 — Park items that arrive out of order instead of blocking a thread
Lens: scheduling · Source: oneTBB
Principle: An ordered stage may only process item number k after item k - 1. If a worker arrives with a later item, it stores the item in a small ring indexed by sequence number and goes to do other work. Whoever finishes the current item takes the next one from the ring and continues.
Why it is faster: No thread ever waits for its turn, so cores stay busy with the parallel stages. The ring gives constant-time access by number. The number of items in flight is limited by tokens, which bounds the ring and keeps the working set in cache.
Applies elsewhere: Web / backend: Reassemble responses of parallel fetches into an ordered stream. • Native / systems: Parallel compression with ordered output, log merging. • Audio / DSP / graphics: Video encoding where frames finish out of order but must be written in order. • Embedded: Reordering packets from several radio slots.
Watch out: The ring must be at least as large as the token limit, or two items share an entry. Cancelled items need to pass through the stage too, or everything behind them stays parked.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/parallel_pipeline.cpp: input_buffer::try_put_token stores a task by token number in a power-of-two array, and the finishing task spawns the parked successor. Tokens limit the items in flight.

### onetbb-065 — Take several items at a time from a source only one task can read
Lens: scheduling · Source: oneTBB · Also: Apache Arrow
Principle: An input iterator or generator can be advanced by one task only. Let that task collect a small block of items, start the next reader and then run the block. The record for the block carries the storage for its items.
Why it is faster: The serial part per item shrinks to advancing the iterator. One task creation and one allocation are shared by the whole block. A small block, four items here, keeps latency low and load balance good even when each item is expensive.
Applies elsewhere: Web / backend: Reading a cursor or message queue in small batches. • Native / systems: Parallel loops over linked lists, directory walks. • Audio / DSP / graphics: Pulling tiles or voices from a generator that is not thread-safe. • Embedded: Draining a peripheral FIFO by several words per interrupt.
Watch out: Large blocks delay the first item and hurt balance. If the source blocks while waiting for input, do not hold back items already read.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. include/tbb/parallel_for_each.h: max_block_size = 4 for input and forward iterators, with item storage and child tasks embedded in the block task. • Also seen in Apache Arrow (arrow-140): 61d7cd3704 2021-03-24 Added a mapping stage of this kind to the asynchronous generators. The message says that it lets several calls of the mapping function run at once and does not pull from the source in an overlapping way.

### onetbb-067 — Run a critical section as a hardware transaction, with bounded retries
Lens: platform · Source: oneTBB
Principle: Where the processor offers transactional memory, start a transaction, check that the lock is free, and run the critical section without writing the lock. Retry only if the hardware says a retry may help, at most a fixed number of times. Then take the real lock.
Why it is faster: Critical sections that touch different data run in parallel although they share one lock, because nobody writes the lock's line. Reading the lock inside the transaction makes it abort as soon as some thread takes the lock for real. The retry limit bounds the wasted work.
Applies elsewhere: Web / backend: Optimistic transactions with a version check and a fallback to locking. • Native / systems: Large hash tables behind one lock, on hardware with transactional memory. • Audio / DSP / graphics: Scene graph updates that rarely touch the same node. • Embedded: Few microcontrollers have it; the same shape works with load-linked and store-conditional.
Watch out: Many processors have the feature removed or disabled, so the fallback path must be fast too. Put the lock word on its own cache line, or unrelated writes abort the transaction.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbb/rtm_mutex.cpp and rtm_rw_mutex.cpp: speculative acquire with retry_threshold = 10, used only if the processor reports support.

### onetbb-068 — Resize large blocks in place or by moving page tables, not bytes
Lens: platform · Source: oneTBB · Also: Velox
Principle: For a reallocation, first check whether the current block already has room. If it does not and the block consists of whole pages, ask the operating system to remap it. Copy only as a last resort. Keep a much too large block only up to a limit.
Why it is faster: Copying reads and writes every byte and pollutes the caches. Remapping changes page table entries, so its cost is per page, and the contents do not pass through the processor. Growing in place costs one comparison.
Applies elsewhere: Web / backend: Growing WebAssembly memory instead of allocating a second buffer. • Native / systems: Growing arrays, log buffers, hash table storage. • Audio / DSP / graphics: Long recordings that grow while being written. • Embedded: Without an MMU only the in-place part applies.
Watch out: Remapping flushes translation entries on all cores running the process, so small blocks are better copied. Not every operating system has the call.
Seen in oneTBB: 51c0b2f7 2020-09-25 Source import. src/tbbmalloc/frontend.cpp, reallocAligned: stays in place when the size fits, gives up space only if a huge block shrinks below half, and then tries remap, which uses mremap on Linux, before it copies. • Also seen in Velox (velox-131): 8801a43ff7 2026-05-15 Buffers grow through realloc if the allocator is backed by malloc; copying at growth had been the largest consumer of copy time in one service. A switch, on by default, can turn it off; other allocators still copy.

### onetbb-070 — Tell the system where pages belong before touching them
Lens: platform · Source: oneTBB
Principle: To spread a large array over several memory nodes, set an interleave policy on the untouched address range. The pages then appear on the right node at first use. Placing them first and moving them later does the work twice.
Why it is faster: Moving needs a page fault, a copy and a page table change for each page, and the first touch by one thread is serial. A policy is one system call for the whole range, and the faults happen later in the threads that use the data. Interleaving evens out the load on the memory controllers.
Applies elsewhere: Web / backend: Start in-memory databases with an interleave policy for shared caches. • Native / systems: Large shared hash tables, graph data, matrices read by all sockets. • Audio / DSP / graphics: Large sample libraries read by threads on all nodes. • Embedded: Linker sections that place buffers in alternating memory banks.
Watch out: Interleaving is worse than local placement if each thread uses its own part. Policy order starts at an address-dependent node, so do not rely on which node holds page 0.
Seen in oneTBB: 43b4edec 2026-06-10 When the chunk size equals the page size and all nodes are distinct, set the policy with a single system call. The release notes report improved performance for this common case. • ab3ced82 2026-05-12 The first version of interleaved allocation touched each page and then moved it. • 285bb670 2026-06-22 Fixed interleaving with other chunk sizes for objects above 2 MB, where huge pages get in the way of placing small ones.
