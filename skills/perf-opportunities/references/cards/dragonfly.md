# Dragonfly — technique cards (38)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### dragonfly-NNN " dragonfly.md

### dragonfly-001 — Give each key two buckets and a small shared overflow
Lens: algorithms · Source: Dragonfly
Principle: Split the table into buckets of a few slots. A key may live in its home bucket, in the next bucket, or in a few stash buckets that the whole segment shares. A lookup then has a fixed upper bound, also in a full table.
Why it is faster: With plain probing the length of a run grows quickly as the table fills. Here the work is limited to two neighbouring buckets and a small stash, so the table can stay very full and still answer from a few cache lines. The price is a more complex insert.
Applies elsewhere: Web / backend: An in-process cache with millions of small entries, where memory matters as much as time. • Native / systems: Symbol tables and connection tables that must have a bounded lookup time. • Audio / DSP / graphics: A spatial hash of particles or voxels with a fixed number of slots per cell and a shared overflow. • Embedded: A fixed table in static memory that must work at 90 % load.
Watch out: The insert fails when both buckets and the stash are full, even if other buckets have room. A grow or an eviction step must be ready for that case.
Seen in Dragonfly: ff9e13c1c5 2022-02-24 Added the hash table in core/dash_internal.h. A lookup checks the home bucket, then its right neighbour, then the stash buckets of the segment. The repository's docs/dashtable.md describes 56 regular and 4 stash buckets of 14 slots, and gives 1.0 GB against 1.73 GB for 20 million entries compared with Redis 6.
Where it doesn't help: when speed matters more than memory, for builds and for keys that are present: see the path `hash-table-nearly-full`; a table with tags found keys 1.52-4.17x faster and was built 1.85-8.33x faster; this one gains a fill of 94-98% before it grows

### dragonfly-002 — Choose the emptier of two buckets and push one entry aside if both are full
Lens: algorithms · Source: Dragonfly
Principle: Allow two places for each key and insert into the less full one. If both are full, move one entry of a neighbour to its own second place, and use the free slot. Only then use the overflow.
Why it is faster: Two choices make the load of the buckets much more even than one choice, so the table reaches a higher load before it must grow. The extra work is one comparison of two counters that are read anyway.
Applies elsewhere: Web / backend: Send a job to the shorter of two worker queues that are chosen by the key. • Native / systems: Assign a connection to the less loaded of two threads. • Audio / DSP / graphics: Place a sprite in the emptier of two atlas pages. • Embedded: Spread flash writes over two candidate blocks by their fill level.
Watch out: A lookup must now check both places. The move is only legal for an entry that is in its home bucket, so store that fact in a bit instead of computing the hash again.
Seen in Dragonfly: ff9e13c1c5 2022-02-24 Inserts go to the less full of the home and the neighbour bucket. If both are full, an entry is displaced to the next bucket or back to its home bucket before the stash is used.
Where it doesn't help: in a table that already has a stash behind its buckets: it raised the fill before a group must grow only from 94% to 98%; without a stash from 69% to 83%

### dragonfly-003 — Search a fixed window and do not stop at empty slots
Lens: algorithms · Source: Dragonfly
Principle: Let every key live anywhere in a window of W slots after its home slot. A lookup compares the whole window in one or two vector operations. Since it never stops at an empty slot, a delete can simply clear the slot.
Why it is faster: Classic probing needs a "deleted" marker so that later keys stay reachable. Markers make probes longer until the table is rebuilt. A fixed window has a constant cost and no branch per slot.
Applies elsewhere: Web / backend: Small fixed-size sets of ids in typed arrays, compared as a block. • Native / systems: Translation caches and flow tables with many deletes. • Audio / DSP / graphics: GPU hash tables: a fixed number of probes keeps all lanes equal. • Embedded: Constant lookup time is useful for real-time code.
Watch out: The array needs W - 1 extra slots after the last home slot, or the window must wrap. If the window is full, the insert needs an overflow or a larger table.
Seen in Dragonfly: 39362635e6 2025-12-18 Added the open addressing set: an entry lives in a small window after its home slot or in an overflow vector. • 66e888bf5b 2026-06-08 Uses vector operations for more of these scans and keeps vectors at an even size, so that a scan of two slots at a time has no rest. • c2a3f65f79 2026-07-31 Changed the window from 4 to 16 slots and set the target load to 200 %, to use less memory.
Where it doesn't help: for finding present keys among 1.5 million texts: see the path `set-of-texts-behind-pointers`; pointers with hash bits gave 1.4-1.85x over chains, this 0.97-1.74x

### dragonfly-004 — Keep the hash bits that a resize will need
Lens: algorithms · Source: Dragonfly
Principle: The new bucket of an entry depends on one or a few hash bits. If these bits are stored in the slot, a resize can move all entries without reading the keys. When a table shrinks, the bits that were the bucket number must be written into the slot.
Why it is faster: A resize that hashes each key again loads every key, which is one cache miss per entry. With the bits in the slot it is a linear pass over the array. This makes it cheap to shrink a table after many deletes.
Applies elsewhere: Web / backend: Store a 32-bit hash with each entry of a string map. • Native / systems: Hash joins that partition again after a wrong size estimate. • Audio / DSP / graphics: A spatial hash whose cells become twice as large. • Embedded: Avoid reading keys from slow external memory.
Watch out: Each time a table grows it uses up stored bits. When too few are left, the key must be hashed again, so keep a rule for that case.
Seen in Dragonfly: ff51f27555 2025-12-02 Added a shrink operation in place to the older chained set. • 164878ad0a 2026-10-02 Shrinks the table automatically when it is less than half used, with the hash bits in the slots only. docs/oah_set.md describes how the bits repeat the low bits of the bucket number for this purpose.
Where it doesn't help: when a small table of about 2,048 keys doubles: see the path `resize-without-reading-keys`; storing the whole hash in each slot gave up to 5.4x over hashing again, this 1.3-3.2x

### dragonfly-005 — Make the scan cursor a prefix of the hash
Lens: algorithms · Source: Dragonfly
Principle: Choose the bucket by the high bits of the hash and visit the buckets in order. Return the position as a fraction of the hash space, not as a bucket number. The cursor stays valid when the table grows or shrinks between two calls.
Why it is faster: A client can walk a large table in small steps, and the server keeps no state for it. After a resize, the range before the cursor still holds exactly the same hashes. The scan needs no bit reversal and visits memory in order.
Applies elsewhere: Web / backend: Page through a changing key space without a server-side session. • Native / systems: Resume a background check of a hash index after a restart. • Audio / DSP / graphics: Continue a progressive pass over a grid whose resolution changes. • Embedded: Walk a table in small steps from the main loop.
Watch out: After a shrink the cursor can point into the middle of a bucket. Then some entries are returned twice, so the caller must accept duplicates. The high bits must be well mixed.
Seen in Dragonfly: b8d791961e 2022-09-14 The scan of the string set turns the cursor into a bucket by its high bits, and gives the start of the next bucket back as the new cursor.
Where it doesn't help: for a table with chains and 8 million keys: copying all keys first ran 1.06-1.12x faster; the gain there is only the missing copy

### dragonfly-006 — Use a plain list instead of a map for a few keys
Lens: algorithms · Source: Dragonfly · Also: Skia, Go, .NET, fasthttp
Principle: For up to a few dozen keys, store keys and values in one array and compare them one after another. Compare the length first if keys are strings.
Why it is faster: A hash map must hash the key, allocate its table and jump to a bucket. A short array is one allocation, or none, and lies in one or two cache lines. The cost grows linearly, so set a limit.
Applies elsewhere: Web / backend: HTTP headers, query parameters and small option objects. • Native / systems: Local variable tables in an interpreter, attributes of a node. • Audio / DSP / graphics: Uniforms and vertex attributes of one shader. • Embedded: Command tables with a few entries.
Watch out: Input from outside can make the list long. Switch to a map after a fixed number of keys. If only one stored key has the wanted length, compare just that one; hash only when several share the length. If small immutable sets are often combined, keep the lists sorted by name, so that two of them merge in one pass.
Seen in Dragonfly: 4b3d03c87b 2025-08-01 Added a map that searches linearly, meant for fewer than 32 keys. • 5bbaa0dec6 2025-10-16 Added a serialized form of a small map for storage on disk. A field is found by walking the stored lengths and comparing. • Also seen in Skia (skia-022): b16b29a9fe 2020-10-05 Added a small map as a plain vector with linear search for the shader compiler; the message says it doubled the speed of one compile benchmark. • 0c5c3498bc 2021-01-19 Task clustering checks dependencies by a direct scan; a code comment says the time complexity is high but making a hash set is a lot worse. • Also seen in Go (golang-008): 45b54ee7fb 2013-04-02 Checks the lengths first in maps with up to 8 string keys and hashes only if more than one key has the right length; the benchmark with eight keys of 32 bytes goes from 42 to 23 ns. • Also seen in Go (golang-141): ca63101df4 2024-03-26 Stores the labels of a profile as a sorted list instead of a map and skips the sorting if the names arrive in order; the benchmarks take 27.89% to 70.94% less time. • Also seen in .NET (dotnet-017): dcda1e08cb 2023-01-09 Chose scans for small frozen collections, with a higher limit for integers (ten) than for other types (four). • 01be841fd2 2016-11-20 Stored asynchronous-local values in immutable maps written out for one, two and three entries and a plain array of pairs up to sixteen, before a hash table takes over. • 16b6369b75 2022-05-04 Added the map for four entries; the message states about 20% less allocation and 10% less processor time for four values. • Also seen in fasthttp (fasthttp-048): a049630bca 2015-10-19 The first version already kept arguments as a list of pairs. Headers other than a few fixed fields got such a list later the same day (c9dd39d for replies, 9798f80 for requests). • b00a213a93 2015-12-11 Values that handlers attach to a request moved from a map to a list; the message speaks of up to ten values.
Where it doesn't help: from 3 names on, if the hash can stand for the name: see the path `few-fields-by-name`; comparing only hashes gave 12-27x over a map, this 11-19x • for 128 names: see the path `few-fields-by-name`; the list gained only 1.8-2.5x over a map; comparing 16 words at once gave 7.9-11.4x for 24-128 names • for a fixed set of texts that is asked often: scanning a sorted list ran at 0.10-0.88x of a hash table

### dragonfly-008 — Count distinct short pieces to guess if data will compress
Lens: algorithms · Source: Dragonfly
Principle: Data compresses well when short byte sequences repeat. Hash each window of a few bytes and estimate the number of distinct windows with a small sketch. Start the expensive compressor only if this number is much smaller than the number of windows.
Why it is faster: The sketch is one pass with a small fixed array. A compressor or a dictionary training costs far more time, and on random data the result is thrown away.
Applies elsewhere: Web / backend: Skip compression for uploads that are already compressed. • Native / systems: Choose an encoding for each block of a column store. • Audio / DSP / graphics: Choose between two texture formats per tile. • Embedded: Skip compression on a sensor when the values are noise.
Watch out: The estimate has an error of some percent and does not see repeats that are shorter than the window. The two sides give different bytes when the estimate says no. The snippet uses 256 registers to stay short.
Seen in Dragonfly: 1bd346e48b 2026-03-19 Added an estimate of the number of distinct 6-byte pieces with 1024 registers, and the training of a dictionary from the pieces.

### dragonfly-013 — Merge many sorted lists in pairs, not one after another
Lens: algorithms · Source: Dragonfly · Also: Vectorscan
Principle: Merge neighbours first, then the results in pairs, until one list is left. Use two buffers and swap them after each round.
Why it is faster: If each list is added to one growing result, the early entries are copied again for every list. In rounds, each entry is copied once per round, and there are only log2 of the number of lists. Two buffers are enough for all rounds.
Applies elsewhere: Web / backend: Join sorted results from several servers. • Native / systems: External sort, compaction and the merge of index segments. • Audio / DSP / graphics: Combine sorted draw lists of several threads. • Embedded: Merge sorted runs with two buffers in RAM.
Watch out: With very different lengths, merge the shortest lists first. With hundreds of lists, a heap needs only one pass. Order matters if equal entries must stay stable. The same holds for any merge whose order does not matter, also with more than two inputs at a time. Which list gives the next entry cannot be predicted: choose it without a branch. Measured for this catalogue on a Ryzen 9 7900X: with ids of 20 bytes this was 1.10-1.48x faster than the merge with a branch. Which list gives the next entry cannot be predicted: choose it without a branch. Measured for this catalogue on a Ryzen 9 7900X: with ids of 20 bytes this was 1.10-1.48x faster than the merge with a branch.
Seen in Dragonfly: 151c5bbc76 2026-11-13 Joins the sorted tag lists of all shards in rounds of neighbour merges between two buffers. An entry takes part in at most log2 of the number of lists merges. • Also seen in Vectorscan (vectorscan-060): 340773481e 2017-07-20 "Batch dfa merge to reduce compile time": merges machines in batches with a default size of 20.
Where it doesn't help: for runs of about 100 rows from one input at a time: see the path `merge-sorted-inputs`; taking whole batches from the leading input was up to 34x faster • for well mixed rows: see the path `merge-sorted-inputs`; a loser tree was up to 1.2x faster

### dragonfly-015 — Track the most frequent keys in a small fixed table
Lens: algorithms · Source: Dragonfly
Principle: Each cell holds one key fingerprint and a count. The same key raises the count. Another key lowers it with a probability that falls quickly as the count grows. When the count reaches zero, the new key takes the cell.
Why it is faster: A full count of all keys needs memory for each key. Here a few hundred cells are enough, because rare keys cannot remove a frequent one. An update touches one cell for each row of the table.
Applies elsewhere: Web / backend: Find the clients or pages that cause most of the traffic. • Native / systems: Find hot rows, hot locks and large flows. • Audio / DSP / graphics: Find the textures that are used most often. • Embedded: Find the most frequent error with a few bytes of RAM.
Watch out: The counts are estimates and the two sides give different kinds of answers. A key that was hot long ago leaves its cell slowly. The base 1.08 is an example value.
Seen in Dragonfly: e9f5039665 2023-03-18 Added this method, called HeavyKeeper, to follow the most used keys for diagnosis. It was off by default.
Where it doesn't help: for few distinct keys, about 10,000: an exact count for each key ran 2.94-3.13x faster • when keys are used about equally often: it finds no frequent keys

### dragonfly-016 — Keep free ranges in two orders
Lens: algorithms · Source: Dragonfly · Also: Wasmtime
Principle: Store each free range in a map by start and in a map by length. The first map finds the neighbours for joining. The second finds the smallest range that is large enough.
Why it is faster: With one order, either the allocation or the joining needs a full scan. With both, each takes a logarithmic search. Joining on each free keeps the number of ranges small.
Applies elsewhere: Web / backend: Find free time slots of a given length in a calendar. • Native / systems: File systems, memory managers and address spaces. • Audio / DSP / graphics: Manage free space in one large GPU buffer. • Embedded: Allocate areas in external memory.
Watch out: Both orders must change together. The smallest fitting range can leave many tiny rests, so round the sizes up. Double release needs a check.
Seen in Dragonfly: 0daa221ff5 2022-04-29 Added a tree of free ranges with one index by start and one by length. It joins a released range with its neighbours. • Also seen in Wasmtime (wasmtime-073): c26d8c7aa6 2026-04-08 The free list of the reference-counting collector got a second map from block length to addresses. The message names the former search as linear in the worst case.
Where it doesn't help: with only about 100 living blocks: a plain first-fit list ran 3.85-4.76x faster • if up to 1.3x the memory is acceptable: see the path `allocate-from-fixed-region`; a buddy system ran 3-23x faster

### dragonfly-020 — Register a lock only when another task could see it
Lens: laziness · Source: Dragonfly
Principle: Work that starts at once and ends without a pause needs no entry in the lock table. Check that the keys are free, then run. If the work pauses and another task arrives, that task first registers the lock for the running one.
Why it is faster: Two table updates per operation disappear in the usual case. The cost moves to the rare case where the work is really interrupted. This works because only one thread uses the table.
Applies elsewhere: Web / backend: Create a lock record for a user only when a second session opens. • Native / systems: Biased locks and lazy reference counts. • Audio / DSP / graphics: Create a sync object only if another queue waits for the resource. • Embedded: Disable an interrupt only if its handler shares the data.
Watch out: Every task that can observe the state must do the registration first. One path that forgets it breaks the lock. Threads would need a real protocol here.
Seen in Dragonfly: 00538b35e8 2026-07-07 A transaction on one shard without a conflict only looks at the lock table. If another one is scheduled while its callback is suspended, that one registers the lock for it first.
Where it doesn't help: when each key already has two counters instead of a list of holders: see the path `key-locks-of-one-thread`; always entering every key is simpler and tied, about 9-17x against 10-13x over lists

### dragonfly-025 — Skip expensive storage for entries that expire soon
Lens: laziness · Source: Dragonfly
Principle: Before you move, compress or replicate an entry, look at its remaining life. If it ends within a few seconds, leave it alone. Drop this rule when memory is really short.
Why it is faster: The write would be wasted, because the entry disappears before the space pays off. The check is one comparison with data that is already loaded.
Applies elsewhere: Web / backend: Do not cache a token that is valid for only a few seconds. • Native / systems: Generational collectors, write-behind caches and tiered storage. • Audio / DSP / graphics: Do not compress a texture that is used for one frame. • Embedded: Do not save values to flash that change every second.
Watch out: The snippet stores fewer entries than the "before" side on purpose. If most data is short-lived, memory can still fill up, so test the pressure rule.
Seen in Dragonfly: 609772ab5e 2026-06-24 Does not move entries to disk if they expire within a limit, 5 seconds by default. The rule is off when memory must be recovered.

### dragonfly-026 — Grow a table by splitting one segment, not by copying the table
Lens: amortization · Source: Dragonfly
Principle: Cut the table into segments of fixed size and reach them through a small directory that is indexed by the top hash bits. When one segment is full, split only that segment in two and update its directory entries.
Why it is faster: A table that doubles needs the old and the new array at the same time, and one unlucky insert pays for all moves. Here an insert moves at most one segment, and memory grows by one segment. The price is one more load for the directory.
Applies elsewhere: Web / backend: An in-memory index that must not stop requests while it grows. • Native / systems: A file-based hash index where one page is split at a time. • Audio / DSP / graphics: A streaming voxel map that grows brick by brick. • Embedded: A table on a device that cannot hold two copies of the data.
Watch out: Many keys with the same top bits split again and again and make the directory large. Use a good hash and set a limit.
Seen in Dragonfly: ff9e13c1c5 2022-02-24 Added the segment directory indexed by the top hash bits. A split moves only the entries of one segment whose next hash bit is 1. According to docs/dashtable.md, the directory needs about 8 bytes for each 840 records.
Where it doesn't help: when the total time of inserts counts, not the slowest one: all inserts together ran at 0.52-1.15x and lookups at 0.90-1.2x of doubling chains

### dragonfly-031 — Walk over a range once and delete it in one step
Lens: amortization · Source: Dragonfly
Principle: To take the first k entries of an ordered structure, find the start once. Read k entries by going to the next one each time. Then remove the whole range.
Why it is faster: A search by rank for each entry repeats the same path k times. Each single removal also repairs the structure. One walk and one cut do both only once.
Applies elsewhere: Web / backend: Read and delete a batch of jobs with one statement. • Native / systems: Take a batch from a priority structure or a timer list. • Audio / DSP / graphics: Take all events up to the current time from a queue. • Embedded: Read a block from a ring buffer and move the index once.
Watch out: Do not change the structure during the walk. If a step can fail, decide first whether a partial result is allowed.
Seen in Dragonfly: 628985bed2 2024-07-09 Taking the smallest or largest members of a sorted set now walks the tree once, collects the members and deletes them afterwards. The message says that the rank was computed again for each member before.
Where it doesn't help: when one entry is taken at a time: it tied in a sorted array; in a standard B-tree removing the first entry ran 5-8.33x faster than walk and split • for about ten entries in a standard B-tree: walk and split ran at 0.8-1.2x of removing them one by one

### dragonfly-032 — Use the position in a bucket as the age of an entry
Lens: caching · Source: Dragonfly
Principle: Keep the slots of each bucket in order of use. A hit swaps the entry one step towards the front, a new entry goes to the first slot of the overflow and shifts the others, and the last slot is the victim. No clock, link or counter is stored.
Why it is faster: A linked list for exact age needs two pointers per entry and touches three entries for each hit. Here the order costs no memory, and a hit moves data only inside one bucket. The order is approximate, because it is only known inside a bucket.
Applies elsewhere: Web / backend: A small per-worker cache with eight ways per set. • Native / systems: A software cache of file blocks or translations with a fixed number of ways. • Audio / DSP / graphics: A cache of decoded tiles or glyphs per hash bucket. • Embedded: A cache of flash pages with no RAM for list links.
Watch out: The two sides do not choose the same victim. Check the hit rate with real traffic, since a one-step swap reacts slowly to a change of the working set.
Seen in Dragonfly: 6e2e5fcf67 2022-05-15 Added the operations to move an item up and to shift a bucket to the right, needed for eviction. • cfaf173236 2022-05-16 Added the cache mode. It takes a stash bucket of the full segment, drops the entry in its last slot and shifts the others right. • c8583c9471 2026-10-19 Entries that are already in the first slot of a regular bucket are not recorded for a move, because the move would change nothing.
Where it doesn't help: for a small cache of 256 entries whose working set drifts: exact least-recently-used order ran 4.17-4.35x faster, with 67 instead of 370 misses in 1,000 • when a miss is cheap: it ran at 0.77-1.05x of exact order • for a cache that is reused from one task to the next: see the path `results-kept-over-many-rounds`; age by round number gave fewer misses and 1.79-4.06x over clearing, this 1.61-3.90x

### dragonfly-039 — Copy to disk early but keep the memory until it is needed
Lens: caching · Source: Dragonfly
Principle: Write cold entries to disk before memory is short. Keep the copy in memory and put it into a list of "cool" entries. When memory is needed, drop copies from this list; they are already on disk. A read of a cool entry makes it hot again without disk access.
Why it is faster: Freeing memory is then immediate, because no write must finish first. A wrong guess about a cold entry costs one write and not a read from disk.
Applies elsewhere: Web / backend: Keep local copies of uploaded files until the storage quota is reached. • Native / systems: Clean pages in a page cache are dropped before dirty ones are written. • Audio / DSP / graphics: Keep textures in memory after they became optional. • Embedded: Write a log to flash early and reuse the RAM later.
Watch out: The memory still looks full, so report cool memory separately. A changed entry makes its copy on disk invalid.
Seen in Dragonfly: 6b67f44e29 2024-07-27 Supports cool entries in all operations and turns this mode on by default. The memory of cool entries is not counted when the server decides whether memory is short. • 1a8c12225b 2024-07-28 Moves a cool entry back when a lookup finds it.

### dragonfly-040 — Write a hint in the home bucket when an entry goes to the overflow
Lens: branching-fast-paths · Source: Dragonfly
Principle: Keep a few fingerprints of overflowed entries in the home bucket, plus a counter for those that did not fit. A lookup that misses at home reads the overflow only if a hint matches or the counter is not zero.
Why it is faster: Most lookups of absent keys end in the home bucket. Without the hint, each of them must also search the overflow area, which is another set of cache lines. The hint costs a few bytes in a line that is already loaded.
Applies elsewhere: Web / backend: Mark a cached page with "has more comments" so that the second query is skipped for most pages. • Native / systems: Keep a small filter in each hash bucket for its chain of overflow pages on disk. • Audio / DSP / graphics: Store in each tile whether any long-tail light or decal needs the slow list. • Embedded: A flag in the fast table that says if the external flash holds more records for this key.
Watch out: Removal must also clear the hint or lower the counter. A stale hint is only slow, but a missing hint loses an entry.
Seen in Dragonfly: ff9e13c1c5 2022-02-24 Regular buckets store up to four fingerprints of entries that went to the stash, each with a two-bit position, and an overflow count for entries without a free hint.
Where it doesn't help: for keys that are present: it tied, 0.87-1.05x • for absent keys in some large tables: leaving out the hints ran 1.20x faster; elsewhere absent keys gained up to 1.48x

### dragonfly-052 — Reduce a whole word of a CRC with shifts and XOR
Lens: cpu-microopt · Source: Dragonfly
Principle: A CRC is the rest of a division of polynomials over bits. For a fixed divisor with few terms, the quotient of a whole word is a short chain of shifts and XORs. Multiply the quotient by the divisor, again with shifts, to get the rest.
Why it is faster: A table-driven CRC handles one byte per step and each step waits for a load that depends on the last one. Here a step handles a word without tables and without cache misses. With a carry-less multiply instruction the chain becomes two multiplications.
Applies elsewhere: Web / backend: Checksums of short keys for sharding, where the table is often not in the cache. • Native / systems: Storage and network checksums. • Audio / DSP / graphics: Checks in audio and video container formats. • Embedded: A core with no room for tables and no CRC unit.
Watch out: The snippet uses 32-bit words, while the project works with 64-bit words. The number of factors depends on the word size and on the polynomial, so derive them again for another CRC. Sparse polynomials gain most.
Seen in Dragonfly: d05b8842af 2026-11-26 Computes the CRC16 for the cluster slot of a key with 64-bit steps of this kind, or with carry-less multiplication where the processor has it. The tests compare both with the table version.
Where it doesn't help: for keys of up to 8 bytes: it tied with one table, 0.98-1.1x • for keys of 8 to 64 bytes: see the path `checksum-of-fields-that-are-read`; eight tables were up to 1.2x faster • for data of 1 KB and more: see the path `checksum-of-fields-that-are-read`; folding by carry-less products gave 19-34x over one table, this 3.5-3.9x

### dragonfly-057 — Put a colliding entry into an empty neighbour bucket
Lens: memory-layout · Source: Dragonfly
Principle: If the bucket is taken but the bucket to its left or right is empty, store the entry there and mark it as displaced. Build a chain only if all three are taken. A lookup checks the three buckets.
Why it is faster: A chain needs another allocation and a jump to an unrelated address. A neighbour is usually in the same cache line. More of the array is used, so fewer nodes are needed.
Applies elsewhere: Web / backend: Assign a request to the next worker when its own worker is busy, and look in both places later. • Native / systems: Set-associative software caches that borrow a way from the next set. • Audio / DSP / graphics: A coarse grid of objects where a full cell uses an empty neighbour. • Embedded: Static tables without a heap.
Watch out: When the owner bucket needs its place back, a displaced entry has to move. The check of three buckets makes misses more expensive if they are not in one cache line.
Seen in Dragonfly: b8d791961e 2022-09-14 The set displaces an entry to an empty chain at position -1 or +1 and records this in two pointer bits: displaced, and the direction.
Where it doesn't help: for small tables: plain chains ran 1.18-1.61x faster • if 21 instead of 14 bytes of table for each text are acceptable: see the path `set-of-texts-behind-pointers`; pointers with hash bits were faster in every case • if the same 14 bytes for each text are allowed: see the path `set-of-texts-behind-pointers`; one line with tags for each bucket gave 1.3-2.4x over chains, this 0.62-1.37x

### dragonfly-059 — Replace an 8-byte pointer by a 4-byte segment and offset
Lens: memory-layout · Source: Dragonfly
Principle: Take small objects from large segments with a known size. A reference is then a segment number and an offset in units of the alignment. A small table turns the segment number into an address.
Why it is faster: Objects of about 16 to 100 bytes lose a large share of memory to 8-byte pointers. Four bytes per reference are saved, which can keep a string in a smaller record. A read pays one more load from a table that is almost always in the cache.
Applies elsewhere: Web / backend: Use a 32-bit index into an array of records instead of an object reference. • Native / systems: Trees, graphs and string tables with many small nodes. • Audio / DSP / graphics: Handles into large GPU buffers. • Embedded: 16-bit offsets into one static pool.
Watch out: The number of segments is limited, so choose the size with the largest process in mind. In the snippet, 4096 segments of 8 MiB give 32 GiB. Objects must not move without an update of the reference.
Seen in Dragonfly: 737c5fed71 2022-02-24 Added a small string with a 4-byte reference: a segment index and an offset in units of 8 bytes. A table per thread gives the addresses.
Where it doesn't help: for trees of up to 30,000 objects: it ran at 0.69-1.1x of plain pointers; trees of 1-4 million gained 1.26-1.8x • for following linked lists or for writing references: following ran at 0.46-1.06x of plain pointers, and plain pointers wrote 1.14-2.08x faster

### dragonfly-062 — Do not store an allocator pointer in every small container
Lens: memory-layout · Source: Dragonfly
Principle: If all containers of a thread use the same allocator, get it from a thread-local variable. The containers then need no field for it.
Why it is faster: A document with thousands of small strings and arrays stores the same pointer thousands of times. Without it, each node is 8 bytes smaller and more nodes fit into a cache line. The thread-local lookup happens only at allocation.
Applies elsewhere: Web / backend: Get the logger or the tenant from the request context, not from each object. • Native / systems: Trees and small vectors of a parser that use one arena. • Audio / DSP / graphics: Get the device from the module, not from each small resource object. • Embedded: One static pool per type.
Watch out: An object must be freed on a thread whose allocator can take it back. The allocator must live longer than all containers.
Seen in Dragonfly: 073fb3cb6a 2025-11-25 Uses an allocator without state for JSON values. It passes all requests to the memory resource of the thread.

### dragonfly-066 — Separate the links of a graph from its large vectors
Lens: memory-layout · Source: Dragonfly
Principle: Store the neighbour lists together with a pointer to the vector. Keep the vectors in their own block, or use the copy that the application already has.
Why it is faster: A copy of each vector in the index can double the memory. Links that lie close together are read with fewer cache misses. The price is one more pointer for each distance.
Applies elsewhere: Web / backend: Store ids in the index and the documents elsewhere. • Native / systems: Trees and graphs with large values. • Audio / DSP / graphics: Scene nodes with links to mesh data. • Embedded: Keep descriptors in RAM and payloads in external memory.
Watch out: The owner cannot move, change or free the data without telling the index. Prefetch the vector while you read the links.
Seen in Dragonfly: 9c8be7d7d4 2026-01-26 Lets the nodes of the vector index hold a pointer to the vector instead of a copy. If a copy is needed, it goes into a separate memory block. • f648d572b5 2026-01-27 Excludes values from defragmentation if the index refers to their vectors, since such a value must not move.

### dragonfly-073 — Remove from a pool only what was never used in the last period
Lens: allocation · Source: Dragonfly · Also: VictoriaMetrics
Principle: In each time window, record the smallest number of free objects in the pool. That many objects were never needed in the window. Release one or all of them at the end of the window.
Why it is faster: A pool that only grows keeps the memory of its busiest moment. A rule based on idle objects shrinks slowly while the load is high and fast when it is low. It needs one number and one comparison per use.
Applies elsewhere: Web / backend: Shrink a database connection pool by its idle minimum. • Native / systems: Return free pages of an allocator to the system. • Audio / DSP / graphics: Release render targets that no frame of the last second used. • Embedded: Reduce the number of active buffers when traffic is low.
Watch out: A short window reacts to noise and causes new allocations. Remove few objects per window if creation is expensive. For one buffer per owner, count the periodic visits that find it empty; new data resets the count.
Seen in Dragonfly: a918c527d6 2025-02-18 Tracks the minimum size of the request pool in windows of 10 ms and releases an object if the minimum was above zero. The old rule needed as many plain dispatches as there were connections. • Also seen in VictoriaMetrics (victoriametrics-073): 87a22e362d 2026-10-09 Releases the row buffer of a shard after 30 empty flushes, about a minute. The message explains that each partition kept a buffer of 8 MiB per CPU core, which adds up when many old monthly partitions are written.
Where it doesn't help: if only one unused buffer is released for each window: the pool hardly shrank, 1.07-1.14x fewer buffers held; releasing all that were idle held 10-63x fewer

### dragonfly-082 — Represent a key lock by two counters
Lens: concurrency · Source: Dragonfly
Principle: For each key hash, count the transactions that want to read and those that want to write. Add your intent at once when you are scheduled, and never wait. If the counters show no conflict, you may start; else you wait for your place in the queue.
Why it is faster: There is no list of waiters and no lock object per key, only two small numbers in a table owned by one thread. Two keys with the same hash only look like a conflict, which costs time but no correctness.
Applies elsewhere: Web / backend: Count readers and writers per document in one process. • Native / systems: Dependency tracking for tasks by address, as in task runtimes. • Audio / DSP / graphics: Track reads and writes of GPU resources in a frame graph. • Embedded: Count users of a bus or a power domain.
Watch out: Release must lower the same counters with the same mode. If the fingerprint is wider than the table, use a map and remove entries that reach zero.
Seen in Dragonfly: 7fe07f8e4f 2021-12-20 Added the intent lock with one counter for shared and one for exclusive use, and the queue of transactions ordered by number. • ebd404ff5d 2021-12-22 Uses these locks when a transaction is scheduled in a shard, and records whether all locks were free.

### dragonfly-083 — Take a global number only for work that spans several owners
Lens: concurrency · Source: Dragonfly
Principle: Work on a single owner is ordered by the queue of that owner. Only work on several owners needs a common order. So only this work touches the shared counter.
Why it is faster: A shared atomic counter is a cache line that all threads fight for. If most requests use one key, most requests never touch it. The total order still exists where it matters.
Applies elsewhere: Web / backend: Use a global sequence only for events that touch several aggregates. • Native / systems: Commit numbers in a database with partitions. • Audio / DSP / graphics: Synchronise a frame only for effects that need several devices. • Embedded: Take the global interrupt lock only for data that both cores use.
Watch out: Several items can now have equal numbers. The queue must keep their arrival order, and code must not use the number as a unique id.
Seen in Dragonfly: ebd404ff5d 2021-12-22 Transactions on several shards take a number from an atomic counter. Work on a single shard has its own fast path. docs/transaction.md explains that the number is taken only when an order is needed.

### dragonfly-084 — Send a run of commands to their owners in one step
Lens: concurrency · Source: Dragonfly
Principle: Collect consecutive commands that each touch one owner. Give every owner its list, in order, and run all lists at the same time. Save the replies and send them in the original order. A command that spans owners ends the run.
Why it is faster: A pipeline of n commands costs one round trip to each owner, not n round trips. The owners work in parallel. Commands for the same owner still run in order, so each client sees its own writes.
Applies elsewhere: Web / backend: Join consecutive writes to one database shard into one statement. • Native / systems: Batch remote calls or system calls by target. • Audio / DSP / graphics: Record several command buffers in parallel and submit them in order. • Embedded: Group flash operations by chip.
Watch out: The replies must wait in memory, so limit the batch. A client in another connection can see the commands of different owners in another order, unless the whole batch holds locks. Measured for this catalogue on a Ryzen 9 7900X: for requests of 4 to 128 keys one message for each owner ran 1.6-107x faster than a message for each key. If other threads may touch a part, a lock for each part, taken once for all its keys, was another 2.1-4.2x faster, even with 12 threads asking at once; taken again for each of 128 keys it ran at 0.25-0.47x of the messages.
Seen in Dragonfly: c29db83b7e 2023-04-08 Added the squasher for command blocks: consecutive commands with one shard go into a list for this shard, run in one hop, and their captured replies are replayed in order. • 4fbd0e38dd 2023-08-17 Uses it for pipelines of normal commands when the queue is longer than a limit. The flag was zero, which means off, in this commit. • 99655bfed7 2026-06-17 Starts the asynchronous commands of a squashed pipeline one after another without waiting for their disk reads, so that these reads overlap. It does this only when values can be on disk. • 14e90d9dc1 2026-07-08 Uses it for the command stream that a replica receives, with a limit on the size of a batch.

### dragonfly-086 — Bind a connection to the thread it talks to most
Lens: concurrency · Source: Dragonfly
Principle: Look at the owner of the keys that a connection uses. If it is always another thread, move the connection there. All later requests are then local.
Why it is faster: Each remote request pays for two thread switches. The move is paid once. Clients with a fixed set of keys, such as queue workers, gain most.
Applies elsewhere: Web / backend: Route a user session to the node that holds its data. • Native / systems: Pin a thread to the memory node of its buffers. • Audio / DSP / graphics: Move the update of an object to the device that renders it. • Embedded: Handle a peripheral on the core that uses its data.
Watch out: Many connections can gather on one thread. Move only after clear evidence, and only at a point where no request is half done.
Seen in Dragonfly: bc0064e94d 2023-10-19 Moves a connection that runs a script to the thread of its keys, at most once for each connection. The message reports almost 10 % more throughput in a benchmark with the BullMQ queue. It is on by default.

### dragonfly-090 — Allow many writers together if only readers and writers conflict
Lens: concurrency · Source: Dragonfly
Principle: Some structures allow several inserts at the same time, but no search during an insert. Use a lock with two groups: any number of readers or any number of writers. The last one to leave gives the lock to the waiting group.
Why it is faster: A normal read-write lock makes writers wait for each other, although the structure handles this itself with fine locks. With groups, a bulk load can use all cores.
Applies elsewhere: Web / backend: Allow many uploads or many exports, but not both at once. • Native / systems: Bulk load of concurrent trees, group locks in databases. • Audio / DSP / graphics: Many jobs write separate parts of a buffer, then many jobs read it. • Embedded: Several DMA channels fill parts of a frame before the display reads it.
Watch out: One group can keep the other waiting for ever if new members keep entering. Add a limit if that can happen. The structure must really be safe for parallel writers.
Seen in Dragonfly: 9c6d44d4ee 2025-12-11 Added a mutex for the vector index that allows several readers or several writers, but not both kinds together.

### dragonfly-091 — Take a consistent snapshot with a version number per bucket
Lens: concurrency · Source: Dragonfly · Also: Valkey
Principle: Give the snapshot a number that is higher than all earlier versions. A scan saves each bucket whose version is lower and sets it to this number. A writer that wants to change a bucket not yet saved must save it first.
Why it is faster: A copy of the whole table or a process fork needs up to twice the memory and copies pages. Here each bucket is written to the output once, and the only extra state is one number for each bucket. Writes to saved buckets have no extra cost except the comparison.
Applies elsewhere: Web / backend: Back up a collection while users change it. • Native / systems: Checkpoints of a store, live migration of memory. • Audio / DSP / graphics: Save a game state over several frames. • Embedded: Write settings to flash while the main loop changes them.
Watch out: An insert that moves entries between buckets must save all of them first. The writer pays for a slow output, so put a queue between them. This needs one owner thread for each part.
Seen in Dragonfly: 8d19a6211d 2022-02-24 Added versions to the buckets of the hash table. • ce46ba7cb1 2022-02-24 Added a snapshot that saves the entries whose version is lower than that of the snapshot. • 7ee6bd8471 2022-02-24 Before a write, a callback saves the affected buckets, so that the snapshot shows the state at its start. • 6e2e5fcf67 2022-05-15 Reduced this to one version for each bucket. The message says that the smaller metadata gives the table about 5 % more capacity. • 26f97c5046 2026-11-02 In the mode where a replica only has to reach the final state, a write skips this save if the snapshot has not reached the bucket yet. • Also seen in Valkey (valkey-108): acba5ddd06 2026-09-03 Adds saving without a fork. A background thread receives entries through queues; a write to an entry that is not yet saved sends it ahead of the others. • 6454bcc628 2026-11-03 Uses the same iteration for full synchronization of replicas.

### dragonfly-092 — Give each background write a number and drop outdated results
Lens: concurrency · Source: Dragonfly
Principle: Raise a number for the entry when you start a background operation, and again when the entry changes. When the operation completes, compare the numbers. If they differ, throw the result away and free its space.
Why it is faster: The writer does not have to wait for the operation or cancel it. A change costs one increment. Only the rare late result costs an unnecessary write.
Applies elsewhere: Web / backend: Ignore the answer to an old search text in the browser. • Native / systems: Optimistic background compaction or compilation. • Audio / DSP / graphics: Drop an asset that was loaded for an object which is already gone. • Embedded: Ignore a conversion result that belongs to an old channel setting.
Watch out: The number must never repeat while an old operation can still finish. Keep it, or use a global counter, if an entry is deleted and created again.
Seen in Dragonfly: 845f01c7fd 2024-04-04 Counts a version for each key with a pending write. If the version is different at completion, the disk space is marked as free and the entry is not changed.

### dragonfly-094 — Run queued work early if it shares nothing with the work before it
Lens: scheduling · Source: Dragonfly
Principle: A queue in strict order lets one slow or waiting item stop all others. Mark an item when all its locks were free at the time it was queued. Such an item can run at once, because nothing before it uses the same keys.
Why it is faster: Throughput no longer depends on the slowest item at the head. The test is cheap, because it was already made when the locks were counted. The result is the same as in strict order.
Applies elsewhere: Web / backend: Process messages of different customers in parallel but keep the order per customer. • Native / systems: Out-of-order writes to different disk blocks. • Audio / DSP / graphics: Render passes without shared resources can change places. • Embedded: Serve a transfer on a free bus while another bus is busy.
Watch out: A long stream of independent work can delay the head if it takes all the time. The project's worker is told which item is ready; the scan in the snippet only shows the rule.
Seen in Dragonfly: ebd404ff5d 2021-12-22 A transaction whose locks were all granted is marked and can run outside the queue order.

### dragonfly-095 — Return a pooled object before you start to wait
Lens: scheduling · Source: Dragonfly
Principle: End the use of a scarce object as soon as its work is done. Do not hold it while you wait for a lock, a message or a disk.
Why it is faster: The pool is limited, so each holder that waits blocks another user. The time of use is often a small part of the time of the whole operation. A small change of scope gives the same pool a much higher capacity.
Applies elsewhere: Web / backend: Return a database connection before you call another service. • Native / systems: Unlock before you write to a log or a socket. • Audio / DSP / graphics: Release a staging buffer when the copy is done, not at the end of the frame. • Embedded: Release a DMA channel before you wait for a user.
Watch out: After the return, no pointer into the object may be used. State that must not change while you wait needs its own copy.
Seen in Dragonfly: 250e23b350 2026-09-15 Releases the interpreter directly after the script was inserted, before the step that writes the command to the journal and can wait for a long time.

### dragonfly-097 — Use a fence of bytes instead of waiting for an empty queue
Lens: scheduling · Source: Dragonfly
Principle: Count all bytes that were ever queued and all bytes that were ever written. To wait for a flush, note the first number and wait until the second one reaches it. Later entries do not matter.
Why it is faster: A wait for "queue is empty" can last for ever while others keep adding. With the fence, the waiting time depends only on the work that was there at the start. It needs two counters and no marker in the queue.
Applies elsewhere: Web / backend: Wait until the log reached your own record, not until it is idle. • Native / systems: Commit waits, epoch reclamation and quiescence of readers. • Audio / DSP / graphics: Timeline semaphores: wait for a value, not for an idle queue. • Embedded: Wait for a DMA counter instead of an empty ring.
Watch out: The entries must be written in order. If entries can be dropped, count them as written, or the wait never ends.
Seen in Dragonfly: 87e593c681 2026-11-10 The writer of the snapshot stream takes the number of pushed bytes at entry as a fence. The comment says that data from other fibers cannot extend the wait.

### dragonfly-099 — Force a rest when background work has used its share
Lens: scheduling · Source: Dragonfly · Also: Go
Principle: Add up the real time that a background job has run in this burst. When it reaches a limit, stop the job for a fixed time. The ratio of the two times is the largest share of the processor that it can use.
Why it is faster: A job with short steps can still take a whole core if it is called again at once. A cap on the share protects the latency of others, and the job still finishes. The bookkeeping is two numbers.
Applies elsewhere: Web / backend: Throttle a reindex job by its own measured run time. • Native / systems: Compaction, scrubbing and garbage collection. • Audio / DSP / graphics: Limit shader compilation in the background. • Embedded: Keep a chip cool with a fixed duty cycle.
Watch out: A job that must keep up with new work can fall behind for ever. Raise the share when the backlog grows. Rest after each small piece for its measured time multiplied by the ratio, with a bound, because a suspended process measures far too much.
Seen in Dragonfly: a895afc971 2025-08-02 Added a processor budget for the migration of slots, with a default share of 0.2. The migration stalls when it has used more. • 4339cd4568 2026-08-24 Added a limit for the time of a defragmentation burst and a rest after it. The default is zero, which disables the limit. • Also seen in Go (golang-177): 21445b091e 2019-10-17 Makes the job that returns unused pages to the system pace itself by the measured time per page, with a moving average of the ratio between working and sleeping; it replaces a model with a fixed guess for the cost of a page. • 6f32d2050d 2021-10-25 Changes the target from 1% of one processor to 1% of the total processor time.

### dragonfly-101 — Refuse background work when its queue is long
Lens: scheduling · Source: Dragonfly
Principle: Moving an entry to disk is useful but not required. Limit the number of pending writes. When the limit is reached, leave the entry where it is and try again later. If memory is very short, slow the producers down for a short, limited time.
Why it is faster: A long queue adds delay and memory for each pending copy, and the disk does not get faster. Skipping keeps the main work fast. The cursor of the background job comes back to the same entries later.
Applies elsewhere: Web / backend: Skip previews and recommendations when the service is busy. • Native / systems: Prefetch, compaction and scrubbing. • Audio / DSP / graphics: Lower the detail level when a frame is late. • Embedded: Skip a debug message when the output buffer is full.
Watch out: Work that is skipped again and again never gets done. Watch the counter. Required work needs back pressure instead.
Seen in Dragonfly: 0e375295e8 2024-06-30 Skips a write to disk when the number of pending writes has reached a limit, 50 by default, and counts these cases. • 4a9a481998 2025-11-03 During active offloading, a client that writes a value waits for its write to disk, but at most 5 ms.

### dragonfly-112 — Write one file for each data owner in parallel
Lens: io · Source: Dragonfly
Principle: If each thread owns a part of the data, let it write its part to its own file. A small summary file connects the parts. Loading can also run in parallel.
Why it is faster: One common file needs a queue, and one thread must pass on all bytes. Separate files need no common state between the threads. The disk receives several streams at once.
Applies elsewhere: Web / backend: Export with one file for each worker. • Native / systems: Logs and checkpoints per thread. • Audio / DSP / graphics: One render tile per file, joined later. • Embedded: One log area for each core.
Watch out: A backup now consists of several files that belong together. Write the summary last, so that an incomplete set can be recognised. Many small files can be slower on a hard disk.
Seen in Dragonfly: 042800c2f4 2022-08-30 Lets a snapshot write one file for each shard. The shards save their files in parallel.

### dragonfly-116 — Store ASCII text with seven bits per character
Lens: compression · Source: Dragonfly
Principle: The top bit of each ASCII byte is zero. Remove it and store eight characters in seven bytes. Keep a mark that says whether the text is packed, because other text must stay as it is.
Why it is faster: Text of 8 to 18 characters often falls just outside an inline buffer. One eighth less space lets more keys stay inline or fit a smaller size class. Packing is a few shifts per group and works well with vectors.
Applies elsewhere: Web / backend: Tokens, ids and hexadecimal text in large caches; use 4 bits for hexadecimal digits. • Native / systems: Symbol names in object files and logs. • Audio / DSP / graphics: Glyph indices or small palette values that do not need 8 bits. • Embedded: Text messages on slow links, as SMS does.
Watch out: The number of packed bytes does not give the length for every size, so store the length or a flag. Random access to one character needs two bytes.
Seen in Dragonfly: e3d7f0a34e 2022-02-24 Added the 7-bit encoding for ASCII strings, so that strings of up to 18 characters fit into the 16 inline bytes. The mark tells the exact length again. • bcafd7e25d 2022-12-17 Added a vector form of the packing. The message reports 3.5 times the speed for a 1 KB string. • be5c0d0e30 2026-07-20 Uses the encoding also for the keys of the open addressing set, for lengths from 8 to 128.
Where it doesn't help: for texts that are read often: reading ran at 0.2-1.15x of plain text • for texts of small letters, digits and a few signs: see the path `letters-in-fewer-bits`; six bits for each character stored 1.87-38.7x and read 1.07-10.9x faster • when short texts sit in objects: see the path `short-text-in-each-object`; above 17 characters it gained nothing; keeping 23 characters in 24 bytes built 4.3-7.0x faster than heap strings, this 1.8-4.6x

### dragonfly-118 — Allocate task stacks from small pages and only as large as needed
Lens: platform · Source: Dragonfly
Principle: The system gives physical memory page by page at the first touch. A stack uses mostly its first few kilobytes. With 4 KB pages only these parts take memory. With 2 MB pages, stacks that are spread out keep whole large pages in use.
Why it is faster: A server with thousands of tasks pays for used pages, not for reserved addresses. A size just under a round number leaves space for the header of the allocator, so that a stack does not need one more page.
Applies elsewhere: Web / backend: Set the thread stack size of a service with many threads. • Native / systems: Coroutine stacks, sparse arrays and arenas with large reserves. • Audio / DSP / graphics: Sparse textures use the same idea for tiles. • Embedded: Measure the real stack depth of each task and set its size.
Watch out: More small pages need more entries in the address translation cache. A smaller stack needs a guard page and a test of the deepest call path. The snippet models resident memory only.
Seen in Dragonfly: f7292de4e7 2024-03-18 Allocates fiber stacks with the standard allocator and its 4 KB pages, and reduces their size. The message explains that the main allocator uses 2 MB pages, and that small pages save resident memory for stacks.
