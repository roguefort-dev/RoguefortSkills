# Valkey — technique cards (20)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### valkey-NNN " valkey.md

### valkey-001 — Fill a deleted slot from the end of its chain instead of leaving a tombstone
Lens: algorithms · Source: Valkey
Principle: On delete, clear the presence bit. If the bucket has an overflow chain, move the last entry of the chain into the hole and free the last bucket once it is empty. Postpone the move while an iterator needs stable positions.
Why it is faster: Lookups stop at the end of a chain, so shorter chains mean fewer lines touched. No tombstones collect, so no periodic cleanup rebuild is needed and a miss does not get slower over time.
Applies elsewhere: Web / backend: Swap-with-last removal keeps subscriber lists and connection pools dense when order does not matter. • Native / systems: Open tables with overflow areas, free lists and handle tables can use the same step. • Audio / DSP / graphics: Remove finished particles or voices by moving the last live one into the gap. • Embedded: Dense arrays avoid the worst-case scan over dead records on small devices.
Watch out: The move changes the position of an unrelated entry. A scan that is between two buckets may see it twice or miss it unless moves are held back during the scan. Measured for this catalogue on a Ryzen 9 7900X: in short chains it tied for found keys, and simply reusing free slots without filling them made deletes and inserts up to 1.3x faster
Seen in Valkey: c8ee5c2c46 2024-11-18 Deletion clears a presence bit. If the bucket is chained, an entry from the last bucket of the chain fills the hole, and the code postpones that compaction while rehashing is paused.

### valkey-002 — Reverse a half-done shrink by swapping the two tables
Lens: algorithms · Source: Valkey
Principle: While entries move from a large table to a small one, watch the load of the small table. If new entries overfill it, swap the roles of the two tables and restart the migration, so the large table becomes the target again. No new memory is needed.
Why it is faster: A shrink that was right a moment ago can be wrong after a burst of inserts. Finishing it leaves long chains in the small table, and then a second growth copies everything again. The large table still exists, so going back is free.
Applies elsewhere: Web / backend: Autoscaling with a drain phase can cancel the drain and promote the old pool again when load returns. • Native / systems: The same reversal works for memory compaction and for moving a queue to a smaller ring. • Audio / DSP / graphics: If a quality drop is still fading in when the load falls, swap the source and target of the fade. • Embedded: Keep both buffers until the switch is final; reversal then costs a pointer swap.
Watch out: Iterators and cursors that assume the table sizes must be told about the swap, or the swap must be refused while they are active. Measured for this catalogue on a Ryzen 9 7900X: with 200,000 keys and 35% of the shrink done it only tied (0.99-1.02x), since the move had ended before the tables could change roles
Seen in Valkey: 262b371da0 2026-02-24 An expand request during a shrink checks the fill of the small table; past the hard limit it swaps the tables, sets the migration index back to 0 and goes on in the other direction.

### valkey-004 — Draw a new random bucket for each probe when one fair item is wanted
Lens: algorithms · Source: Valkey
Principle: To choose a single random item from a sparse table, probe independent random buckets until enough candidates are seen, then choose among them. Do not continue linearly from an empty bucket.
Why it is faster: Walking on from an empty bucket favours the items just after an empty run. If those items are then deleted, the empty run grows, each later draw walks further, and random removal becomes slower and slower.
Applies elsewhere: Web / backend: Random eviction or random shard choice with holes in the id space should redraw, not step forward. • Native / systems: The same bias appears in port allocation and in free-slot search that always moves right. • Audio / DSP / graphics: Use rejection sampling for scattered points instead of sliding to the next free cell. • Embedded: Bound the number of draws and fall back to a scan for nearly empty tables.
Watch out: With a filled share of p the expected number of draws is 1/p. In an extremely sparse table, shrink it first. Buckets with many items still give each item a lower chance, which is why the project samples several buckets and then chooses. Measured for this catalogue on a Ryzen 9 7900X: with few empty buckets it ran at 0.55-1.06x of a linear step; one random slot, drawn again if empty, was as fair as many candidates and usually faster
Seen in Valkey: 45d03e6164 2025-05-19 Each scan call of the sampler now starts at a new random cursor, and a very sparse table uses a smaller sample. The message describes repeated SPOP making an empty region that grew and slowed each later draw.

### valkey-005 — Decide from the cursor alone whether a scan has already passed a key
Lens: algorithms · Source: Valkey
Principle: A scan in reverse-binary order has visited exactly the buckets whose reversed index is smaller than the reversed cursor. Compare the two numbers to know if a key was already emitted. It needs a table that does not shrink during the scan.
Why it is faster: The alternative is to remember every emitted key, which costs memory and a lookup per key. The comparison needs one hash and two bit reversals and stays right when the table grows in between.
Applies elsewhere: Web / backend: Live migrations can tell from a cursor whether an update must be sent as a change or will be covered by the copy. • Native / systems: Incremental checkpoints and online resharding need exactly this test on their write path. • Audio / DSP / graphics: A progressive renderer can test whether an edited tile was already drawn in this pass. • Embedded: One integer replaces a dirty map while a table is copied out over a slow link.
Watch out: A finished scan also returns cursor 0, so keep "not started" and "finished" apart in a separate flag. A shrink during the scan breaks the ordering. Measured for this catalogue on a Ryzen 9 7900X: with high hash bits as bucket number (dragonfly-005) a plain comparison with the cursor was mostly faster, by up to 2.3x; a bit per numbered key by up to 2.6x
Seen in Valkey: 5ae43a4038 2026-06-17 Adds this query and documents what holds when shrinking is blocked for the length of the scan: no entry is returned twice, and entries that exist throughout are returned. • acba5ddd06 2026-09-03 The snapshot without fork, added later, uses the key scan position to tell if a write touches a key that was already saved.

### valkey-007 — Detach the first or last item by following edge links, not by its key
Lens: algorithms · Source: Valkey
Principle: To pop the smallest or largest item, follow the leftmost or rightmost child at each level and cut the item off at the leaf. Hand the detached item to the caller, remove it from other indexes while it is still alive, and free it last.
Why it is faster: A pop that looks up the edge item, copies its key and calls the general delete repeats a full comparison search for a position that was already known. The copy costs an allocation as well.
Applies elsewhere: Web / backend: Take a job from a priority queue with one operation that returns and removes it. • Native / systems: Timer wheels, LRU lists and free lists should hand out the node itself. • Audio / DSP / graphics: Pull the next event from a schedule without a lookup by time. • Embedded: Pop by handle avoids a key copy on a small stack.
Watch out: Between detach and free the item belongs to nobody. Make sure that each error path frees it, and that counts on the edge path are updated. Measured for this catalogue on a Ryzen 9 7900X: with a hash index to maintain it gained 1.21-1.56x, without one 1.78-2.08x; taking whole runs of the first leaf was 1.08-2.44x as fast as one entry at a time
Seen in Valkey: d379883ae8 2026-10-16 ZPOP on the tree encoding detaches the edge item, removes it from the hash table, replies from it and frees it. The message reports 18% to 44% more throughput at COUNT 100 and 8% to 10% at COUNT 1. • 5b4a77b88f 2026-11-29 The compact list encoding deletes at the pointer it already holds. The old search from the head made a pop of N items from the end quadratic.

### valkey-010 — Repack sparse leaves at 50% fill into leaves at 80% fill
Lens: algorithms · Source: Valkey
Principle: After a delete, look at the total fill of all leaves under one bottom node, which is known from cached counts. Under a low mark, repack the items into fewer leaves at a higher target fill that still leaves room. The gap between the two marks prevents repeated splitting and packing.
Why it is faster: Leaves that are freed only when empty keep memory at its peak and spread items over many lines. Merging neighbours at the smallest chance causes churn. Work of at most one parent's leaves, after many deletes, is constant per delete on average.
Applies elsewhere: Web / backend: Merge small storage segments only when a group falls under half its capacity. • Native / systems: Slab and extent allocators, ropes and tile maps need the same gap between trigger and target. • Audio / DSP / graphics: Merge sparse particle blocks when their group is half empty. • Embedded: Repack record pages in flash only when it frees at least one page.
Watch out: A repack touches up to a full group in one call. Check that the group count really drops before moving anything. Measured for this catalogue on a Ryzen 9 7900X: deletes ran at 0.89-0.96x; merging neighbours as soon as two fit in one leaf used up to 1.25x less memory, but walks were mostly slower
Seen in Valkey: 35373fa80b 2026-11-09 Adds this to the sorted set tree. Only item pointers move, so other indexes stay valid. It is off while a forked child exists, to avoid page copies. In the message's example 67 of 197 leaves are freed.

### valkey-029 — Record which parts to hide and hide them only if someone looks
Lens: laziness · Source: Valkey
Principle: To mask secrets in a request for logging, store the positions in a small bitmap or list. Apply the mask when a log entry is really written. Leave the request itself unchanged.
Why it is faster: Replacing the values at once requires a copy of the whole argument array, because the command still needs the originals. Most requests are never logged.
Applies elsewhere: Web / backend: Attach redaction rules to a log event and apply them in the writer. • Native / systems: Copy-on-write of request data should wait for the first real change. • Audio / DSP / graphics: Store edits as a list and apply them at export. • Embedded: Keep a bit mask of invalid channels rather than rewriting the frame.
Watch out: Every reader of the arguments must respect the marks, also crash reports and monitors. A forgotten one leaks a secret.
Seen in Valkey: c0289c6a72 2026-04-09 Sensitive arguments are recorded by index, and the command log replaces them when it creates an entry.

### valkey-033 — Do maintenance in proportion to the work that the missing maintenance caused
Lens: amortization · Source: Valkey
Principle: If an operation has to walk over leftovers of an unfinished migration, let it move the migration forward by at least as many units as it walked over. The total walking cost is then bounded by the size of the leftovers.
Why it is faster: A fixed small step per operation lets each operation pay almost the full leftover size again and again, which is quadratic in total. A step proportional to the walk makes the sum linear.
Applies elsewhere: Web / backend: When reads must skip soft-deleted rows, let the read that skipped them purge that many. • Native / systems: Path compression in union-find and read-triggered compaction in log-structured stores follow this rule. • Audio / DSP / graphics: Voices that must skip dead list nodes should unlink what they skip. • Embedded: Repay skipped flash records by reclaiming them in the same pass, up to a time limit.
Watch out: The first operation now does more in one go. Cap it if a single long step is not acceptable, and skip it while migration is paused, for example during a fork. Measured for this catalogue on a Ryzen 9 7900X: setting only the start index behind the entry found, without moving entries, was 1.3-4.5x faster per request
Seen in Valkey: 9f05a35a6b 2026-11-04 Sampling a table that is shrinking now runs one migration step per old bucket that its scans visited. The message gives a 6-member sorted set, trimmed from 1 million, where a request for 1,000 random members blocked for 3.7 seconds.

### valkey-036 — Ask the object you already hold before you ask a second index
Lens: caching · Source: Valkey
Principle: When a fact is stored both in the object and in a side index, read it from the object. Go to the side index only if the object says that there is something to change there. Both must be updated together.
Why it is faster: A side index lookup is a hash and one or two misses, and for most objects the answer is "nothing here". The object is already in the cache.
Applies elsewhere: Web / backend: Keep a "has attachments" flag in the row and skip the join when it is false. • Native / systems: A flag in the inode or page descriptor can say that a side table has an entry. • Audio / DSP / graphics: Mark notes that have automation, and look up curves only for those. • Embedded: A flag bit in RAM avoids a search in flash.
Watch out: One code path that updates only one of the two copies breaks the rule without a visible error. Keep both updates in one function and compare them in tests. Measured for this catalogue on a Ryzen 9 7900X: with half or all of the objects in the side index a delete ran at 0.86-1.05x; reads with an empty side index tied, 0.98-1.09x
Seen in Valkey: d37dc527d0 2025-06-29 Rename, move, copy, TTL and other commands read the expiry from the object they already looked up, not from the expiry table. • fc5ff1fc89 2026-12-01 Overwriting a key goes to the expiry table only if the stored object has an expiry.

### valkey-038 — Keep the finished reply bytes and drop them when the source changes
Lens: caching · Source: Valkey
Principle: For a request whose answer is long, expensive to build and rarely changes, store the encoded reply. Keep one copy per protocol version or variant. Every function that changes the source clears the cache.
Why it is faster: Building the reply formats thousands of small pieces. Sending the cached copy is one append. Requests of this kind often come in waves, when many clients reconnect at the same time.
Applies elsewhere: Web / backend: Cache a rendered fragment together with a version number of its source. • Native / systems: Keep generated configuration or symbol listings until an input changes. • Audio / DSP / graphics: Cache rasterized text or static layers until their content changes. • Embedded: Keep a prebuilt status frame and patch it only on change.
Watch out: The answer may depend on more than the state, such as protocol version, address family or permissions. Each of these needs its own entry or must prevent caching. Measured for this catalogue on a Ryzen 9 7900X: if the source changes before every request, keeping a copy ran at 0.83-1.11x; lending the kept bytes instead of copying them avoids most of this loss
Seen in Valkey: c4782066e7 2024-05-23 Caches the reply of CLUSTER SLOTS, a command that clients request at connect time, and updates it when the cluster changes. • 5d7d542499 2026-02-04 Caches the reply of COMMAND. Loading or unloading a module clears it.

### valkey-043 — Repeat a safety lookup only for back ends that can call back into you
Lens: branching-fast-paths · Source: Valkey
Principle: After a call that might free the current object, code often looks the object up again by id. If only some implementations can call back during that call, let each one declare it, and do the second lookup only for those.
Why it is faster: The generic path pays the lookup for every completion, although for common back ends it always finds the same object. A flag in the driver table turns that into one predictable test.
Applies elsewhere: Web / backend: Reload a record after a hook only if a hook is registered. • Native / systems: Revalidate after dropping a lock only if the lock was really dropped. • Audio / DSP / graphics: Re-query a plugin's layout after a call only if the plugin says that it can change it. • Embedded: Skip the re-read of a descriptor for drivers that never complete inside the submit call.
Watch out: The flag is a promise. A back end that sets it wrongly gives a use after free, so default to the safe value for new ones and assert it in debug builds. Measured for this catalogue on a Ryzen 9 7900X: with a cheap hash the second lookup made a call 1.1-1.4x slower; comparing a generation number in the object's place (nginx-114) was up to 1.15x faster still, but needs memory that stays readable after the free
Seen in Valkey: 1e7a8f3105 2026-08-14 Restores a short path for finished reads. A second phase with a client lookup is needed only when a transport can call handlers from its state update. • 36aca4bfb8 2026-08-18 The same for finished writes; it removes one radix tree lookup per write completion for plain and TLS sockets.

### valkey-051 — At the end of a resumable scan step, prefetch what the next step will read
Lens: cpu-microopt · Source: Valkey
Principle: A cursor-based scan knows its next position before it returns. Compute that position first and prefetch the bucket there, so the caller's work between two calls hides the miss. Do this only for callers that will continue from the cursor.
Why it is faster: Scan order in a table that can be resized is bit-reversed, so consecutive buckets are far apart and the hardware prefetcher sees no pattern. The scan itself is the only place that knows the next address.
Applies elsewhere: Web / backend: A paged reader can start loading the next page as it returns the current one. • Native / systems: Generators and coroutines over linked structures can prefetch the next node just before they yield. • Audio / DSP / graphics: A streaming sampler can request the next grain's data when it hands over the current one. • Embedded: Start the next flash read by DMA before you process the current block.
Watch out: If callers often stop after one step, or jump to random places, the prefetch wastes memory bandwidth. Make it a flag that the caller sets. Measured for this catalogue on a Ryzen 9 7900X: it gained 1.08-1.45x with 2 million entries, but only 0.95-1.09x with 200,000 or fewer
Seen in Valkey: 9bf65d1a6a 2026-12-21 Adds a scan flag that prefetches the entries of the current bucket and the bucket of the next call. Samplers that start at a random cursor do not set it. The message gives 162.5 to 119.5 microseconds for one SCAN with COUNT 1000 on 20 million keys.

### valkey-065 — Route through a tree node by comparing a few distinguishing bytes of all keys at once
Lens: simd · Source: Valkey
Principle: In each inner node store the prefix that all separator keys share, plus the next 4 bytes of each key, laid out in columns: first bytes together, second bytes together and so on. A search compares the target with all first bytes at once, narrows the ties by the next column, and reads full keys only if a tie remains.
Why it is faster: A binary search over 61 string pointers costs about six cache misses. The columns are a few adjacent lines inside the node, and vector compares process a whole row, so most levels are passed without touching any key.
Applies elsewhere: Web / backend: Sorted blocks of URLs or paths share long prefixes; strip the prefix, then filter by the next bytes. • Native / systems: Applies to B-tree pages, file name directories and symbol indexes. • Audio / DSP / graphics: Bounding boxes in a wide tree node are stored in columns for the same reason. • Embedded: Two feature bytes per key already avoid most reads from slow external memory.
Watch out: Changing the first or last key of a node can shorten the shared prefix, and then all rows must be rebuilt. The snippet scans remaining ties one by one, where the project uses a binary search. Measured for this catalogue on a Ryzen 9 7900X: with long equal parts after the shared start it ran at 0.75-1.01x of a binary search, and without vector instructions at 0.36-3.69x
Seen in Valkey: a34bb4c8b9 2026-08-11 Inner nodes hold a common prefix and four rows of feature bytes, searched with AVX2 or NEON and a scalar version elsewhere. Bytes are stored with the top bit flipped, since the vector compare is signed. The message reports ZRANK up 19% and score updates up 105% against the skip list.

### valkey-071 — Give each hash bucket one cache line with a presence mask and a tag byte per slot
Lens: memory-layout · Source: Valkey
Principle: Store a small set of slots, a bit mask of used slots and one spare hash byte per slot together in one cache line. A lookup reads that line and follows a pointer only when the tag byte matches. The tag must come from hash bits that do not pick the bucket.
Why it is faster: A chained table pays one cache miss for the bucket, one per chain node and one per key compared. Here one line answers most misses outright, and a wrong key is read only about once in 256 tag comparisons. The price is a fixed slot count per line and a bit of work to keep mask and tags in step with the pointers.
Applies elsewhere: Web / backend: An in-process cache or session index with tens of millions of entries spends most lookup time on misses; tagged buckets remove the misses for keys that are absent. • Native / systems: Symbol tables, connection tables and page tables in user space gain the same way when the entry is a separate allocation. • Audio / DSP / graphics: Voxel or tile hashes that are probed once per sample benefit when most probes hit empty space. • Embedded: On cores with 32-byte lines use fewer slots per bucket, and keep the bucket size equal to the line.
Watch out: The tag bits must be independent of the index bits. With a table so large that both overlap, tags in one bucket become equal and stop filtering. Measured for this catalogue on a Ryzen 9 7900X: against a flat table with a row of tags (abseil-081) lines filled to 7 slots ran at 0.69-1.47x, lines with up to 4 texts at 0.92-1.76x with more memory
Seen in Valkey: c8ee5c2c46 2024-11-18 Adds the table: 64-byte buckets with a presence mask, one hash byte per slot, up to 7 entry pointers, and a child bucket for overflow. • 4efff42f04 2024-11-18 Moves the command table to it. The message estimates the new table at about 4.5 times faster than the old one, and overall CPU time 2.79% lower in a SET benchmark. • 3eb8314be6 2024-09-11 Moves the main key space to it, with the key embedded in the value object so that a bucket slot points straight at the object. • ab627d6721 2025-01-08 Moves sorted sets to it; the message gives 24 bytes of overhead per item before and 9 after.

### valkey-084 — Give pages of a retired array back in slices as you pass them
Lens: allocation · Source: Valkey
Principle: While a large array is being drained from front to back, tell the operating system every few pages that the drained pages are no longer needed. Advise only whole pages that lie fully inside the drained part.
Why it is faster: Freeing a multi-gigabyte block at the end makes the kernel release every page in one call, which stalls the thread. The same work in small slices is spread over the whole migration, and the final free finds almost nothing resident.
Applies elsewhere: Web / backend: Free a retired in-memory index in chunks between requests instead of dropping it in one call. • Native / systems: Use the same advice for consumed parts of large mapped logs and message buffers. • Audio / DSP / graphics: Release decoded parts of a long clip as playback passes them. • Embedded: With a paged external memory driver, unmap in small runs to keep interrupts short.
Watch out: The released range reads back as zero on Linux. Nothing may still read it, and pages shared with the allocator's own headers must be left out. Measured for this catalogue on a Ryzen 9 7900X: all time rose by 1.2-2x; a helper thread that frees the block at the end shortened the longest pause far more (18-271x against 3.5-9x), but saves no peak memory
Seen in Valkey: 9669b26706 2026-05-07 After each 16 pages of migrated buckets the code calls madvise with MADV_DONTNEED on them. The message says that freeing the old table of tens of millions of keys took tens of milliseconds at the end of a rehash.

### valkey-122 — Let a worker poll for new events while the main thread works on the current ones
Lens: io · Source: Valkey
Principle: When the main thread has events to handle, give a worker one job: a non-blocking poll. The main thread then finds the next set of events ready. If there is nothing to do, it polls by itself and may sleep.
Why it is faster: Polling many sockets is a costly system call. It moves off the busiest thread and runs in parallel with command execution, yet the main thread still decides what happens to each event.
Applies elsewhere: Web / backend: Prefetch the next batch from a broker while you handle the current one. • Native / systems: Works for completion queues, timers and directory watches with an expensive query. • Audio / DSP / graphics: Query the state of input devices on a helper thread during the frame. • Embedded: Start the next sensor or bus scan before you process the last result.
Watch out: The model counts time only and ignores hand-over cost. The event set may be changed by the main thread during the poll, so registration needs a lock or a rule about who may touch it. Measured for this catalogue on a Ryzen 9 7900X: without work between polls it ran at 0.74-1.10x, and with 1000 sockets and 20 µs of work at 0.90-1.09x
Seen in Valkey: 94bc15cb71 2024-07-19 Adds the poll job. The message says that polling could take up to 30% of the main thread's time, and that the job is sent only when there are events to handle.

### valkey-129 — Run commands at once and hold back only the replies until the log is on disk
Lens: io · Source: Valkey
Principle: Execute writes in memory, append them to the log and let a background thread sync the log. Mark each reply with the log position that it depends on, and send it when that position is durable. Replies to reads of changed keys wait as well.
Why it is faster: Waiting for the disk on the main thread stops all clients for each sync. With held replies the thread goes on, and one sync covers all commands that arrived meanwhile.
Applies elsewhere: Web / backend: Acknowledge a request when its queue offset is committed, not after a sync per request. • Native / systems: Group commit in databases has the same effect with waiting threads. • Audio / DSP / graphics: Show an edit at once and mark it as saved when the journal is written. • Embedded: Queue records and report them as stored after the flash page is programmed.
Watch out: Every channel that can reveal an unsaved change must wait too, such as reads, notifications and cache invalidations. A disk that hangs needs a time limit. Measured for this catalogue on a Ryzen 9 7900X: if every client also writes, throughput only equalled one sync per turn, and with 1 or 10% writes a write waited about twice as long
Seen in Valkey: f08a767ab5 2026-12-11 Moves write and sync of the log off the main thread for the strictest durability setting and holds replies back by offset. It is off by default. Notifications are delayed in the same way.

### valkey-132 — Send the snapshot and the live changes at the same time over two connections
Lens: networking · Source: Valkey
Principle: Give a new follower one connection for the snapshot and a second one for all changes that happen since its start. The follower buffers the changes and applies them once the snapshot is loaded. The leader need not hold them back.
Why it is faster: On a single connection the changes must wait at the leader until the snapshot has been sent, so its memory grows with write rate times transfer time. A separate connection also allows a helper process to write the snapshot directly, without passing it through the main process.
Applies elsewhere: Web / backend: Load the initial state by a cacheable request while the event stream is already open and buffering. • Native / systems: Live migration of virtual machines and databases copies the base image and tracks changes in parallel. • Audio / DSP / graphics: Load a long sample in the background while note events are queued with time stamps. • Embedded: Send a firmware image on one channel and keep the control channel responsive.
Watch out: Both parts must agree on the exact start position. The follower needs a limit for its local buffer and a plan for when it is full.
Seen in Valkey: ff6b780fe6 2024-07-17 Adds full synchronization over two channels. The message reports that the sync time may drop by about 50%, that write latency during a sync is 5% to 7.5% better, and that over 60% less memory holds the differences.

### valkey-134 — Give competing nodes different start delays from an order they all know
Lens: networking · Source: Valkey
Principle: If several nodes would act at the same moment and disturb each other, let each compute its rank from shared data, such as sorted ids. Each waits rank times a fixed step before it starts.
Why it is faster: Simultaneous elections split the votes, so all fail and repeat after a timeout. Ordered starts succeed one after another in the first round, without any extra messages.
Applies elsewhere: Web / backend: Offset cache refreshes of several servers by their index. • Native / systems: Stagger periodic jobs of many processes on one machine. • Audio / DSP / graphics: Spread updates of many agents over frames by their id. • Embedded: Assign transmit slots by node address.
Watch out: Nodes may disagree on the list for a moment, so collisions must still be handled. The last rank waits longest, so keep the step small.
Seen in Valkey: 211b250aad 2025-01-11 If several primaries fail together, the replicas of each delay their election by 500 ms times the rank of the failed primary. With a single failure, nothing changes.

### valkey-136 — Release each object in the snapshot child as soon as it has been written
Lens: platform · Source: Valkey
Principle: In a forked child that writes a snapshot, free objects through the allocator after serializing them. Whole free pages then go back to the system before the parent writes to them.
Why it is faster: When the parent changes a page that the child still maps, the kernel copies it. If the child has already given the page up, no copy is needed. A system hint for page release does nothing for objects smaller than a page, whereas the allocator can collect small frees into full pages.
Applies elsewhere: Web / backend: Worker processes that inherit a large heap should avoid writing to it, including reference counts. • Native / systems: Checkpointing by fork in simulators and databases has the same cost. • Audio / DSP / graphics: An export process forked from an editor can drop each layer after encoding. • Embedded: Relevant only on systems with virtual memory.
Watch out: The free also writes allocator metadata, which copies those pages in the child. Measure the total, since the balance depends on object size and page size.
Seen in Valkey: 90475af594 2024-12-01 Strings are freed through the allocator after they are saved, not by a page hint, which has no effect on smaller buffers. The free uses the known size to stay cheap. • 8755cb156f 2026-08-31 Temporary compression buffers in the child are given a fixed minimum size, so that all come from one size class. Exact sizes were spread over many classes and touched shared pages, up to about the size of the data set.
