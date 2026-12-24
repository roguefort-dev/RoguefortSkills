# EnTT — technique cards (32)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### entt-NNN " entt.md

### entt-002 — Update a list and drop finished items in one backward pass
Lens: algorithms · Source: EnTT · Also: Cycles
Principle: Walk from the end. When an item finishes, move the last kept item over it and shrink the kept length. The moved item has been visited already, so nothing is skipped, and one truncation at the end removes all the finished items.
Why it is faster: It replaces a second pass that searches for finished items, and a shift of the survivors, with a few swaps. Items added during the pass can also be handled when the loop addresses them by index.
Applies elsewhere: Web / backend: Sweep expired sessions or finished jobs while ticking them. • Native / systems: Event-loop timers and coroutine schedulers. • Audio / DSP / graphics: Mix active voices and retire the finished ones in the same loop. • Embedded: Software-timer lists handled in a tick interrupt.
Watch out: The order of execution changes over time. If priorities or fairness depend on the order, use a stable compaction with a write index, which is also a single pass. In parallel, list the holes before the new end and the living items behind it, then copy pair by pair.
Seen in EnTT: 3b6dd23598 2021-03-27 The scheduler's update dropped the dead flag and the `remove_if` pass, and swaps finished processes to the end during the backward loop ("small review for perf improvements"). • Also seen in Cycles (cycles-061): 5db8d93df3 2021-09-20 The rewrite compacts path states before new work tiles are added: paths with an index at or above the number of active paths are moved into slots of ended ones. • 83bef4e1d3 2021-10-21 Did the same for shadow paths, only when more than half of the space is wasted. The message reports some scenes up to 1.5% slower and no clear gain in all scenes, but avoids a few shadow paths blocking many main paths. • 1dd23b7f1d 2024-10-29 Corrected the condition of the shadow compaction. It had skipped the work only below half the number of active paths, which cannot occur, so it ran far more often than intended.
Where it doesn't help: when nothing finishes: it ran at 0.84-1.04x of marking and filtering • when about half of the items finish at once: swap removal in a forward loop was up to 5x faster

### entt-003 — Sort small keys, then move the payloads along the cycles of the permutation
Lens: algorithms · Source: EnTT · Also: NumPy
Principle: Sort only the ids in place. The index still remembers where each id was, so it describes the permutation without extra memory. Follow each cycle and swap payloads into place, writing the new position into the index as you go.
Why it is faster: The sort moves small keys instead of large records, and no copy of the array is needed. The cycle walk visits each position once, so the payload phase is linear, with less than one swap per element.
Applies elsewhere: Web / backend: Reorder parallel typed-array columns by one key column. • Native / systems: Argsort-and-apply in column stores; reordering heavy structs. • Audio / DSP / graphics: Sort draw calls by key and then permute instance data in place. • Embedded: Sort records in place when there is no RAM for a second table.
Watch out: The comparison must not depend on the payload's current position once the moves start. Finish the key sort before the first swap. For small payloads a direct sort of the pairs is simpler and often faster. For a random order, shuffle the row numbers; with room for a second table, gather each row once instead of following cycles.
Seen in EnTT: 800751cbe0 2019-09-16 "sorting no longer requires allocations and is much faster": the index copy is gone, and the packed ids are sorted in place and applied by cycles. • 116825d604 2019-09-21 Writes the final position at each step of a cycle, so later elements of the cycle are already in place: "apply permutation in O(N) now". • Also seen in NumPy (numpy-072): 324b6df63d 2018-05-06 permutation of an array with several axes shuffles a list of row numbers and then takes the rows in one step, where it had shuffled the rows themselves.
Where it doesn't help: for rows of only 8 bytes: sorting the rows themselves ran 1.82-2.70x faster • when keys are fetched through the ids during the sort: copying the keys next to the ids first was 1.1-1.9x faster • when sorting by several keys only serves to find a good cut: use `box2d-002` (Choose split points from a small histogram instead of sorting); 16 bins gave 3.53-12.5x over sorting whole records, this 2.14-5.62x; the cut costs 0.10% to 0.34% more

### entt-004 — Copy another list's order with swaps instead of a comparison sort
Lens: algorithms · Source: EnTT
Principle: To make list A follow the order of list B, walk B and, for every member that A also contains, swap it to the next front position of A. The index of A finds the member at once. No comparison is needed.
Why it is faster: Linear in the length of B instead of n log n comparisons with rank lookups, and it needs no rank or membership array. When the lists already agree it does no swaps.
Applies elsewhere: Web / backend: Reorder a client list to match a ranking from the server. • Native / systems: Align two tables on a shared key so a later join is a sequential scan. • Audio / DSP / graphics: Put transforms in the draw order of the visible list before upload. • Embedded: Arrange a descriptor table in the order of a schedule table.
Watch out: The reference list must not contain duplicates. A later insertion or removal breaks the alignment, so repeat the call; it is cheap when little has changed.
Seen in EnTT: 75cb2cd1f7 2017-11-18 `respect` was a comparison sort over a bitmap of the other set's members. It became this walk with swaps, without a temporary array. • fe0d412b98 2023-10-18 Generalised to any iterator range as the source of the order.
Where it doesn't help: when all ids are shared, with up to 3,000 rows: building new arrays in the other order was 1.2-1.4x faster

### entt-007 — Let the caller choose the sort algorithm that fits the data
Lens: algorithms · Source: EnTT
Principle: A container cannot know whether its data is random, nearly sorted or keyed by small integers, but the caller often does. Take the algorithm as a parameter with a sound default, and pass extra arguments through to it.
Why it is faster: Insertion sort on nearly sorted data does about one comparison per element, while a general sort still pays for its full partitioning. Making it a parameter costs nothing when the call is resolved at compile time.
Applies elsewhere: Web / backend: Re-sort a leaderboard after a few score changes. • Native / systems: Containers that accept a radix or parallel sort for large integer keys. • Audio / DSP / graphics: Depth order from frame to frame changes little, which suits insertion sort. • Embedded: Small sorted tables that get one new element at a time.
Watch out: Insertion sort is quadratic on data that is not nearly sorted, and a scene cut or a bulk insert makes it so. Equal keys can end up in a different order between algorithms, so do not rely on the order of ties.
Seen in EnTT: d3b6ed78d9 2018-04-30 Added the custom sort function. The README gives the reason: for "an almost sorted pool, quick sort could be much, much slower than insertion sort". • d57e55b719 2018-06-12 Extra arguments are forwarded to the standard sort, which also allows an execution policy to be passed.
Where it doesn't help: for about 100 rows in random order, if the caller picks insertion sort: the general sort ran 1.08-1.20x faster; insertion gains when neighbours are swapped, 3.9-5.3x

### entt-008 — Gather the doomed items into one range, then delete the range table by table
Lens: algorithms · Source: EnTT
Principle: To delete a set of ids from many tables, first bring the ids together at one end of the main list. The list itself then serves as the batch, and every table can process it in one call without copying the ids.
Why it is faster: It turns ids × tables calls into one call per table. Each table's data stays hot during its call, the type dispatch happens once per table, and tables can use their fast range paths. The gathering step is linear in the number of ids.
Applies elsewhere: Web / backend: Delete a tenant's or a user's rows with one statement per table. • Native / systems: Batch eviction across an index and its secondary indices. • Audio / DSP / graphics: Remove an unloaded scene's objects from every component table. • Embedded: Drop all state of a disconnected node from several fixed tables.
Watch out: Removal hooks now run grouped by table and not by item, which can surprise code that expects an item to vanish as a unit. A later commit (c61e98009) rolled back similar paths for remove and erase because benchmarks showed "they are not worth it", so measure each case.
Seen in EnTT: 44bccaaad6 2021-06-28 Added fast paths that walk pool by pool to destroy, remove and erase for ranges. • b6d0921177 2023-12-19 `destroy` for a range calls `sort_as` to gather the entities at one end of the entity storage and then passes that range to each pool.
Where it doesn't help: with the ids already in an array: it ran at 0.80-1.05x of only exchanging the two loops

### entt-010 — Give each type a small sequential number and index an array with it
Lens: algorithms · Source: EnTT
Principle: When a program looks up per-type state by type, assign each type the next integer the first time it is used. The lookup is then an array access. Keep the hash or name for cases where a number that differs between runs or modules is not acceptable.
Why it is faster: One bounds check and one load replace a linear search or a hash probe. The number is read from a static variable of the type.
Applies elsewhere: Web / backend: Numeric ids for message types that index a handler array. • Native / systems: Component, event or plugin-service registries. • Audio / DSP / graphics: Effect-type numbers that index processing functions. • Embedded: Message ids used directly as an index into a const handler table.
Watch out: The numbers depend on the order of first use, so do not save or send them. Shared libraries may each hold their own counter. The array is as long as the number of types ever seen, even for registries that use only a few.
Seen in EnTT: 3706fbdfee 2017-10-18 The family class hands out a sequential number per type through a static local variable. • 74f3df83db 2020-04-01 The dispatcher uses "only sequential indexes now" and dropped its search by type id. • 5259142eb6 2020-04-05 The registry uses the index where one is available and falls back to a search by id otherwise. • 7ab08779dc 2021-09-10 Reintroduced the sequential index next to the hash "for performance reasons", which replaced a search over the pools.

### entt-011 — Save the list head with the data instead of rebuilding the list on load
Lens: algorithms · Source: EnTT
Principle: When a structure is embedded in the data itself, its few entry points are all that is missing after a bulk copy. Store them next to the data and restore them, so no element has to be processed again.
Why it is faster: Restoring becomes a block copy plus one assignment. Rebuilding tests every slot and rewrites the links in the free ones.
Applies elsewhere: Web / backend: Save an index's root and free list with a snapshot. • Native / systems: Superblocks and memory-mapped structures that open without a scan. • Audio / DSP / graphics: Save a scene's allocator state with the scene. • Embedded: Keep the head and tail of a flash log in a checkpoint record.
Watch out: A head that does not match the data corrupts the structure on the first allocation. Write both from the same consistent state, and validate the head when the source is not trusted.
Seen in EnTT: 2d4b00ec24 2020-10-27 "made ::assign much faster": the registry exposes the head of its list of destroyed entities, and the bulk assignment takes it as a parameter.
Where it doesn't help: for a large table with few free slots, a million slots and 1% free: it gained only 1.17x, because the copy dominates

### entt-012 — Walk tables in lockstep while their ids agree, then fall back
Lens: algorithms · Source: EnTT
Principle: Tables that are filled together often share a common leading run in the same order. Compare the ids at the same position; while they are equal, use the payloads at that position directly. At the first difference switch to ordinary lookups for the rest.
Why it is faster: In the agreeing part all accesses are sequential, and the only test is an equality of ids. The fallback starts where the prefix ends, so an unlucky order costs one failed comparison.
Applies elsewhere: Web / backend: Merge two lists from the same source by position until the ids diverge. • Native / systems: Diffs, prefix comparison before a full alignment, joins of clustered tables. • Audio / DSP / graphics: Matching vertex or skin streams that usually share their order. • Embedded: Compare a new configuration to the stored one and process only from the first difference.
Watch out: One early removal shifts the rest and ends the fast part. If the workload removes often, keep the orders aligned explicitly instead.
Seen in EnTT: d6ef0956e6 2018-05-17 "performance improvements": each multi-component view first advanced iterators over all pools while the entities matched and then continued with checks and lookups. Later versions rely on groups for this case.
Where it doesn't help: when the two tables are in different orders: it only tied with plain lookups for the second table, 0.91-1.21x • for finding the fields of messages by name: use `haproxy-008` (Use a seeded 64-bit hash as the identity instead of a registry or string compare); using the hash as the name gave 4.81-8.24x over a library map, walking in step 0.35-3.92x

### entt-016 — Compact by filling known holes from the end in one pass
Lens: amortization · Source: EnTT
Principle: When the holes are already linked in a list, compaction needs no scan for them. Walk the list and move the last live element into each hole that lies before the shrinking end. Holes beyond the end disappear by truncation.
Why it is faster: The number of moves is at most the number of holes, independent of how many elements survive. A shifting compaction rewrites every element after the first hole and its index entry. Doing it in one batch also pays the cost once for many deletions.
Applies elsewhere: Web / backend: Periodic cleanup of a slot table after many disconnects. • Native / systems: Vacuuming of heap pages and defragmentation of handle-based heaps. • Audio / DSP / graphics: Compacting a particle or draw list between frames. • Embedded: Garbage collection of a RAM table while idle.
Watch out: It invalidates positions, which is the property that in-place deletion was chosen for. Run it only where no reference is held, and use the shifting version if order matters.
Seen in EnTT: d49e7ba4b2 2021-06-21 Introduced `compact` together with in-place deletion. • 3c4d13d8b9 2021-08-16 Kept the same loop when versions moved into the index: take the next hole, move the last live element, trim trailing tombstones.
Where it doesn't help: with about 60% holes: a stable shift ran 1.92-3.70x faster and keeps the order • with 10% holes in 500,000 slots: a stable shift ran 1.82-1.85x faster

### entt-017 — Maintain a join result as members change instead of recomputing it
Lens: amortization · Source: EnTT
Principle: When the same multi-set query runs far more often than its inputs change, store the result. On insertion test only the changed id against the other sets; on removal drop it from the result. Building the result the first time costs one ordinary query.
Why it is faster: Iteration touches only the matches, with no failed candidates and no membership tests. The cost moves to updates and is constant per change. It pays when iterations outnumber changes by enough to cover the extra bookkeeping.
Applies elsewhere: Web / backend: Materialised views and pre-filtered lists updated by change events. • Native / systems: Incremental view maintenance, ready lists in event loops. • Audio / DSP / graphics: A list of audible voices or visible objects updated when their flags change. • Embedded: A list of due or enabled channels updated on configuration writes instead of scanned on each tick.
Watch out: Every path that changes an input must fire the hook, including bulk load and clear. Each stored join also taxes every insertion and removal, so keep it for the hot queries.
Seen in EnTT: 3706fbdfee 2017-10-18 The second version's registry already keeps listener sets next to the pools: adding a component tests the other components and records the entity, and removing one drops it. • 47e9330646 2019-02-08 Turned into groups, either as a separate set of matching entities or as a prefix inside the owned pools.
Where it doesn't help: when all members match: it ran at 0.76-1.33x of the full join • when members are replaced often: replacing one cost 1.2-2.5x as much as without the stored result

### entt-019 — Take a queue as a batch and clear it once
Lens: amortization · Source: EnTT
Principle: To deliver queued events, fix the batch first, by its length or by swapping the queue with an empty one. Deliver all of it and drop it with one operation. Events that are added during delivery go into the next batch.
Why it is faster: Removing each event from the front of an array shifts all the others, which is quadratic. Batch removal is linear at most, and with the swap no element is moved at all.
Applies elsewhere: Web / backend: Microbatch flushes, such as state updates or log lines collected during a tick. • Native / systems: Swap a mutex-protected queue under the lock and process it outside. • Audio / DSP / graphics: Double-buffered event queues between the user-interface and audio threads. • Embedded: An interrupt fills one buffer while the main loop drains the other.
Watch out: A fresh queue on every call loses its capacity, so keep two buffers and exchange them if allocation matters. Decide what an exception during delivery does to the rest of the batch.
Seen in EnTT: b2fad7a567 2019-09-10 Delivery reads a fixed number of events by index and erases them with one range erase. • beda424de1 2026-01-22 Swaps the container out before delivery, so that listeners can enqueue the same event type safely. The commit is a correctness fix for issue 1303.
Where it doesn't help: when the queue is walked by index and its range is dropped once: that was equally fast, 0.92-1.05x

### entt-020 — Copy the check value into the index so one load answers the membership test
Lens: caching · Source: EnTT
Principle: When an index entry has spare bits, store in it the part of the target record that a lookup must compare. The test then ends at the index and does not follow it. Every write to the record's check value must also update the copy.
Why it is faster: The usual test loads the index and then the record, and the second load depends on the first and often misses the cache. With the check bits in the index entry, xor and one unsigned compare decide everything. Absent slots use a sentinel whose version matches no live handle, so they need no separate branch.
Applies elsewhere: Web / backend: Keep a short hash tag or the expiry epoch beside the pointer in an in-memory cache index, so misses never touch the entry. • Native / systems: Tag bits in a hash table's control array, or an index page that carries a key prefix. • Audio / DSP / graphics: Generation bits in a voice lookup table, so a stale voice is rejected without touching voice state. • Embedded: Keep a sector's sequence number in the RAM map instead of reading flash to validate it.
Watch out: The copy must be updated wherever the position or the version changes: move, swap, sort and version bump. One missed site gives a silent false negative.
Seen in EnTT: 3c4d13d8b9 2021-08-16 Sparse entries now carry the entity's version ("no more unused bits"), and `contains` became the xor and compare shown here. The message adds that multi-type views no longer need tombstone checks, because a tombstone fails the version test.

### entt-021 — Store the row positions with each cached match
Lens: caching · Source: EnTT · Also: Bevy
Principle: A cached join that keeps only ids still has to find each id's row in every column table. Store those positions in the match as well, so that iteration reads the payloads directly. Update the stored position when a row moves.
Why it is faster: It removes one index lookup per column and per match. Those lookups are dependent loads that often miss the cache. The price is a wider match record and an extra update whenever a removal relocates a row.
Applies elsewhere: Web / backend: Keep resolved row numbers in a cached query result instead of primary keys. • Native / systems: Join indices in column stores. • Audio / DSP / graphics: Resolved buffer offsets in a prepared draw list. • Embedded: A precomputed table of register or buffer addresses per active channel.
Watch out: Any operation that reorders a table invalidates the positions. The original had to drop all cached views on sort. A missed update reads the wrong row without an error.
Seen in EnTT: 8f9934a7f4 2018-11-12 Persistent views started to store an array of component positions per entity and to patch it when a pool moves its last element. The commit title says "boost persistent views (around 100x)"; it gives no test setting. The design was later replaced by groups. • Also seen in Bevy (bevy-046): 85b366a8a2 2025-02-11 Stores the index of the input record with each entity in a render bin. The message reports 3.18 to 2.42 ms.

### entt-023 — Do not resolve again when the context is the same
Lens: caching · Source: EnTT
Principle: A cached lookup result is valid for the context it came from. When an object is copied or moved, compare the contexts, carry the result over if they match, and look it up again only if they differ.
Why it is faster: One pointer comparison replaces a hash lookup on every copy and move. Programs with a single context never look anything up again.
Applies elsewhere: Web / backend: Carry a resolved tenant configuration along with derived request objects. • Native / systems: Locale, allocator or database-schema handles attached to values. • Audio / DSP / graphics: Bound GPU state: skip the bind when the pipeline or device context is unchanged. • Embedded: Skip reprogramming a bus when the next device uses the same settings.
Watch out: The cached result must not change within a context. If registrations can be replaced, add a version to the comparison.
Seen in EnTT: f61fd4584a 2025-08-28 "skip unnecessary resolve calls (perf)": copy and move constructors resolve only when the contexts differ. • fdaaeea52d 2025-09-08 Keeps the same test and leaves the node unresolved, not resolved at once, when the contexts differ.

### entt-028 — Split a mixed-source batch into one loop per source
Lens: branching-fast-paths · Source: EnTT
Principle: If each item comes from a reuse list while it lasts and from fresh storage afterwards, the source changes only once. Run a loop that drains the reuse list and then a loop that appends, with the storage grown once in between.
Why it is faster: The fresh loop has no test of the reuse list and no per-item growth check. It writes consecutive values to consecutive slots, which is the simplest possible loop.
Applies elsewhere: Web / backend: Reuse pooled buffers first, then allocate the rest in one request. • Native / systems: Slab refill, thread-cache refill and batch id allocation. • Audio / DSP / graphics: Spawn a burst of particles: recycle dead ones, then extend. • Embedded: Take blocks from the free list and then from the untouched end of the pool.
Watch out: Both loops must respect the maximum number of slots. Check the total before the second loop so that a failure does not leave half the batch created.
Seen in EnTT: b010824dbd 2020-09-08 Range creation became a loop that recycles while the free list lasts and a loop that generates new identifiers. • d797af695b 2021-05-16 "much faster range ::create": the second loop resizes the entity array once and writes by position.
Where it doesn't help: for batches of about 10 items: it tied, 0.93-1.07x

### entt-031 — Check one key against the smallest extent, then use unchecked lookups
Lens: branching-fast-paths · Source: EnTT
Principle: When the same key is looked up in several tables, compare it with the smallest table size once. If it passes, all the lookups are in range and can omit their own test. If it fails, at least one table cannot contain it, so the match fails anyway.
Why it is faster: It replaces a bounds check per table by one per key, and leaves a tight loop that only tests the entry.
Applies elsewhere: Web / backend: Validate an index once before reading several parallel typed arrays. • Native / systems: Column stores: check a row number against the row count once. • Audio / DSP / graphics: Clamp a texel or sample position once for all channels. • Embedded: Validate a channel number at the entry point, not in every accessor.
Watch out: The extents must not shrink between the check and the use. Keep an assertion in the unchecked version. With paged tables an entry also depends on its page being present, so the shortcut no longer covers everything.
Seen in EnTT: a2e243d992 2018-03-07 "improved multi component standard view": added `extent` and an unchecked `fast` test to the sparse set. • 1dd9da4dff 2018-03-11 The view's iteration compares the entity with the extent once and then calls `fast` on the other pools. • f2eb0c8427 2018-03-11 The registry got the same kind of unchecked validity test, guarded by a debug assertion.
Where it doesn't help: for only 2 tables: the result varied from 0.55x to 3.42x • with 4 or 8 tables in a native build: it mostly tied, 0.92-1.14x

### entt-033 — Apply a batch table by table, not item by item
Lens: cpu-microopt · Source: EnTT
Principle: When the same set of items is applied to several independent tables, exchange the loops so that each table handles the whole batch. If the batch is a view of one of those tables, process that table last.
Why it is faster: Lookup and dispatch of each table happen once instead of once per item, and the working set is one table at a time. Each table can also use its own range path.
Applies elsewhere: Web / backend: One multi-row statement per table instead of a loop over rows with a statement for each table. • Native / systems: Loop interchange over columns, shards or indices. • Audio / DSP / graphics: Run one effect over the whole block before the next effect. • Embedded: Program one peripheral for all channels before turning to the next.
Watch out: The tables must be independent. If a hook on one table reads another one, the item is seen in a half-removed state.
Seen in EnTT: ea33673daa 2021-02-16 "faster, better ::clear": clears each pool as a whole and then releases the identifiers, instead of destroying entity by entity. • 266c1fcdcb 2022-01-28 Looks the pools up once per range instead of once per entity. • 1e9c9fe5f8 2023-01-11 "better, faster range-remove": removal of several component types runs pool by pool, and the pool that supplies the iterators is swapped to the end.
Where it doesn't help: for only 4 tables: it gained only 1.08-1.23x

### entt-038 — Read the driving column through the cursor and look up only the others
Lens: cpu-microopt · Source: EnTT
Principle: In a join driven by one packed table, the row of the driving element is the loop position. Read its payload at that position and use the index only for the other tables.
Why it is faster: It saves an index lookup per element for the leading table and turns random access into a sequential read. With a single table no lookups remain.
Applies elsewhere: Web / backend: Reuse the row already in hand from the outer query instead of fetching it again by id. • Native / systems: Index-nested-loop joins where the outer row is streamed. • Audio / DSP / graphics: Walk positions and ids together, and look up only the material. • Embedded: Iterate a record table by pointer instead of calling a getter by id in the loop.
Watch out: The loop body must not reorder the leading table, or position and id come apart. The direction of the payload walk must match that of the id walk.
Seen in EnTT: 70608df843 2019-03-21 "improved multi component view": `each` advances a raw iterator over the leading pool together with the entities and takes that component from it.
Where it doesn't help: when few rows match, 5% of 1,000: it ran at 0.79-1.04x of reading both columns through the index

### entt-039 — Overwrite with a move when the old value is about to die
Lens: cpu-microopt · Source: EnTT
Principle: A swap keeps both values. If one of them is discarded right after, a single move into place is enough. The same holds for a move constructor that default-constructs an object and then swaps with it.
Why it is faster: A swap takes three moves and a temporary, and an overwrite takes one. For large elements this is a clear reduction in memory traffic.
Applies elsewhere: Web / backend: Assign the last element and pop instead of a destructuring swap. • Native / systems: Heap sift operations: hold the element aside and shift parents down, then place it once. • Audio / DSP / graphics: Remove particles by overwriting with the last one. • Embedded: Fewer copies when compacting tables of large records.
Watch out: Moving an element onto itself is unsafe for some types, so handle the last element. After the overwrite, the old value's cleanup has already run inside the assignment, which matters if it calls back into the container.
Seen in EnTT: 77ea28bef2 2019-04-29 Replacing a component assigns by move instead of swapping with a temporary. • 8d08ffc4ae 2019-06-10 "slightly faster destroy": the swap with the last instance became a move into the freed position. • d55cefc086 2021-04-04 "no redundant copies, better perf": move construction and assignment of the reflected value initialise members directly instead of default-constructing and swapping.

### entt-041 — Put an element in its final place instead of placing and then swapping
Lens: cpu-microopt · Source: EnTT
Principle: If the final position is known when the element is created, write it there. Appending it first and swapping it afterwards does the same work twice, including the index updates.
Why it is faster: It saves a swap of two entries and two index writes per element. In a loop that creates filler elements up to a requested id, the saving applies to each one.
Applies elsewhere: Web / backend: Insert at the right index with one splice instead of a push followed by a sort. • Native / systems: Construct in place; compute the partition slot before writing. • Audio / DSP / graphics: Write a voice directly into its priority slot. • Embedded: Write a record once at its final flash address, since every rewrite costs an erase cycle.
Watch out: The bookkeeping for the displaced element is easy to get wrong when the target slot is one of those created in the same call. Test the empty table and the case where no gap has to be filled.
Seen in EnTT: a6fea6727b 2023-09-12 "improve emplace(N) with non-sequential entities": the requested entity is placed first, and the entities that fill the gap are then added as released ones directly. Before, each filler was emplaced, moved to the released part and had its version restored.

### entt-043 — Do not hash a key that is already a hash
Lens: cpu-microopt · Source: EnTT · Also: Polars, Bevy
Principle: If keys are hash values or otherwise well distributed integers, give the map an identity function as its hasher. The bucket index comes directly from the key.
Why it is faster: Lookup skips a mixing step, and a comparison of keys is one integer compare. The distribution stays as good as that of the first hash.
Applies elsewhere: Web / backend: Maps keyed by content digests, or by random ids in numeric form. • Native / systems: Tables keyed by precomputed 64-bit hashes. • Audio / DSP / graphics: Pipeline caches keyed by a state hash. • Embedded: Small tables keyed by a CRC that the protocol already carries.
Watch out: Sequential ids, aligned addresses and other structured keys are not hashes. With a mask they use the low bits only and can pile up in a few buckets. A table that takes its control bits from the top of the hash needs those bits to vary too. With composite keys, store the hash beside the key, so that only likely hits pay for the full comparison.
Seen in EnTT: fc3de662c3 2021-10-28 The registry combines its hash maps with an identity function "when the key is a hashed string already". • 17a9cd5666 2021-11-11 The resource cache does the same for its ids. • Also seen in Polars (polars-064): 67323e7882 2021-04-26 The reverse mapping of the global string cache uses an identity hasher for its 32-bit ids. The message reports -24.6% in `bench_global_cache`, to 8.9989 ms. • Also seen in Bevy (bevy-043): 69760c78cf 2024-01-13 Maps keyed by type id use a hasher that passes the id through. The message reports 10 to 15% faster lookups. • b3a1db60f2 2022-02-18 Adds a key wrapper that carries its precomputed hash and still compares the key on equality, replacing a map that was keyed by the hash alone.
Where it doesn't help: for keys that are multiples of a power of two, such as 65,536: use `meshopt-006` (Move entropy to the low bits before a cheap multiplicative hash); it ran at 0.01-0.07x of the library hash; folding high bits down before a multiplication gave 2.08-5.7x • for absent keys among dense ids, in a table that takes tags from the top of the hash: use `meshopt-006` (Move entropy to the low bits before a cheap multiplicative hash); it ran at 0.01x of the library hash; folding and multiplying gave 1.66-2.27x

### entt-045 — Hash constant strings at compile time and compare integers at run time
Lens: compiler-build · Source: EnTT
Principle: Names that appear in source code never change, so their hash can be a constant. Pass the hash and not the text, and compare or index by it. Force evaluation at compile time where the language allows it.
Why it is faster: The lookup skips a loop over the characters, and equality is one integer compare instead of a string compare. The text is only needed for diagnostics.
Applies elsewhere: Web / backend: Intern event or metric names to numeric ids at module load or build time. • Native / systems: Switch over string hashes, resource ids, message type ids. • Audio / DSP / graphics: Shader uniform and parameter names resolved to ids at build time. • Embedded: Command and key names replaced by hashes to save flash and time.
Watch out: Two names can collide. Check for collisions at registration in debug builds, and never use such a hash for untrusted input without a full comparison.
Seen in EnTT: c630cb1de2 2017-11-11 Added a hashed string whose constructor computes the hash in a constant expression. • 12b0a8650d 2025-01-17 Literals and array overloads use a compile-time-only function when the compiler supports it, so evaluation cannot slip to run time.

### entt-048 — Use one operation function per type instead of a set of function pointers
Lens: compiler-build · Source: EnTT
Principle: A type-erased wrapper needs copy, move, destroy and compare for each stored type. One function that switches on an operation code gives the same behaviour, and the wrapper stores a single pointer.
Why it is faster: The object shrinks by one pointer per operation, and fewer functions are generated per type, which reduces symbols, relocations and build time. The switch on a constant operation is cheap next to the indirect call.
Applies elsewhere: Web / backend: One reducer-style handler with an action code instead of many bound callbacks per instance. • Native / systems: Type-erased values, plugin entry points, device-control interfaces. • Audio / DSP / graphics: Plugin interfaces with one dispatcher entry. • Embedded: One driver control function with a command code.
Watch out: All operations share one signature, so arguments lose their types. Move an operation that is very hot out into its own pointer or an inline case, which this library later did for destruction and data access.
Seen in EnTT: c95041d7c3 2020-11-30 The standalone `any` uses one function with an operation code. • d7ed72ac06 2020-11-30 The reflected value went from three factory pointers to a "single vtable function to reduce instantiations and storage requirements". • e6ddd5d9c2 2021-05-02 Moved the owned/reference distinction out of the function into a policy field: "drastically reduced the number of instantiations/size of vtable".
Where it doesn't help: for random operations on many objects, about a million: separate function pointers ran 1.20-1.22x faster

### entt-049 — Pair a sparse index with a packed array so lookup and iteration are both cheap
Lens: memory-layout · Source: EnTT · Also: astc-encoder, Go, .NET
Principle: Keep the members packed in one contiguous array and let a second array, indexed by id, say where each member sits. Membership, insertion and removal take constant time, and a full walk touches only live members. The ids must be small integers, or be mapped to small integers first.
Why it is faster: A walk over the packed array is sequential, so the prefetcher works and no empty slot is visited. A lookup is one indexed load instead of a hash and a probe. The price is an index entry for every possible id and one more array to update on each change.
Applies elsewhere: Web / backend: Connection tables, session slots or feature-flag sets keyed by a small integer id that are looked up by id and also swept regularly. • Native / systems: Process tables, handle tables, worklists in compilers (sets of basic blocks or registers). • Audio / DSP / graphics: Active voices, live particles or visible draw items: walk only the active ones, find any by id. • Embedded: Pending-timer or active-channel sets with fixed arrays and no heap.
Watch out: Random access by id still costs an extra indirection, and the index array grows with the largest id rather than with the number of members. Page it, or use a hash map, when ids are sparse. A packed member array also gives a random member with one index draw.
Seen in EnTT: b0b8ee7aea 2017-03-24 The first import already has this shape in `component_pool.hpp`: a `reverse` array from entity to position, plus parallel `direct` (entities) and `data` (components) vectors. Views walk `direct` only. • af70573634 2017-08-30 The structure became a standalone sparse set class that pools and views share. • Also seen in astc-encoder (astcenc-073): 46fabaa19e 2020-10-29 Packs the valid block modes densely, because only a small part of the 2,048 codes is valid, and adds a table from code to packed index. • cdd6abbebf 2022-03-10 Drops partition patterns in which some partition has no texel, packs the rest, and stores the count and a remap index. • 2d16287fe7 2022-10-18 Removes the checks for invalid entries from the loops, since the packed table no longer has any. • Also seen in Go (golang-014): 190d0d3e69 2024-03-16 Replaces a map of waiting connection requests by an array for the random choice in the database pool; the benchmark falls from 1,818.0 to 452.4 ns. The message states that the policy itself stays the same. • Also seen in .NET (dotnet-187): 5ab0b7c2fd 2023-06-27 The compiler keeps details about structures that it splits into fields. Since most variables are not split, the flat array by variable number was replaced by a list of the affected ones and an array that maps variables to it. The message mentions the double lookup and expects the change to be better for compile time all the same.
Where it doesn't help: for lookups by id: it ranged from 0.43x to 2.66x of a flagged array with holes, because of the extra step • for a map from small codes that is only looked up: use `duckdb-001` (Replace hashing with direct addressing when the key domain is small and dense); an array over the whole range gave 2.87-13.5x over a hash table, this 1.20-5.43x • for taking any entry until none is left, 131,072 slots: use `haproxy-012` (Iterate only the items that need work: keep explicit active lists and dense survivors); a list of used slots ran 2.01-3.54x faster than searching on from the last place, this 1.21-1.49x

### entt-051 — Grow a packed array by adding fixed-size pages instead of reallocating it
Lens: memory-layout · Source: EnTT · Also: Mesa
Principle: Store the elements in equally sized pages reached through a small page table. Growth adds a page and copies only page pointers, so elements never move because of an insertion. Use a power-of-two page size so that finding an element is a shift and a mask.
Why it is faster: Doubling a flat array moves every element and invalidates every pointer into it, which gives a latency spike proportional to the size. Pages bound the cost of growth and keep addresses stable, while the walk stays sequential within each page. Each access pays one more load for the page pointer.
Applies elsewhere: Web / backend: Append-only in-memory logs or arenas where other structures hold references to the records. • Native / systems: Object pools and interning tables that hand out raw pointers while they grow. • Audio / DSP / graphics: Particle or event arrays that grow during a frame, where a large copy would miss the deadline. • Embedded: A growing buffer built from fixed-size blocks of a block allocator, with no large contiguous area.
Watch out: Code that needs one contiguous span, such as a file write or a GPU upload, must handle page boundaries. Walk page by page in hot loops so that the page lookup is not repeated for each element. Numbers from a counter can serve as such an index instead of a hash table; more levels keep unused areas free of memory.
Seen in EnTT: 6194e12616 2021-05-11 Component storage moved from one vector to pages; the message lists "pointer stability when assigning components". • 755699c31b 2021-05-24 Split the page size in two, 4096 entries for the sparse side and 1024 elements for the component side. The configuration guide states the purposes: the first reduces memory use, the second gives pointer stability on creation. • Also seen in Mesa (mesa-095): 09ec6917c1 2019-10-05 Adds the general structure to the shared utilities, a tree of nodes that serves as an array with gaps. • a3d7c71ac2 2024-02-06 The tables from object number to object of the OpenGL front end use it in place of a hash table. The message gives 19% less overhead of the lookup in a profile and warns that the profile could be inaccurate. • f6e565f364 2026-10-03 Makes the walk over existing nodes inline and keeps the general function for all other cases. In one test the message gives 150 to 96 micro-operations per draw for the name lookup.
Where it doesn't help: for random reads: it ran at 0.52-0.92x of one contiguous array • for appending many small items, 50,000 of 8 bytes: an array that doubles ran 1.15-1.35x faster • for objects numbered by a counter while all are in use: use `duckdb-001` (Replace hashing with direct addressing when the key domain is small and dense); one array over the range gave 2.07-3.36x over a hash table, pages 0.72-2.35x

### entt-052 — Store membership only when the attached value carries no data
Lens: memory-layout · Source: EnTT
Principle: A marker that has no fields is fully described by the set of ids that carry it. Detect that at compile time or at schema time, and keep only the id set, with no value array and no value construction.
Why it is faster: Insertion, removal and iteration skip a whole array: no allocation, no writes and no cache lines for bytes that hold nothing. Iteration loads ids only.
Applies elsewhere: Web / backend: Sets of user ids for a boolean flag instead of a map from id to `true`; join tables with no extra columns. • Native / systems: Specialise a map whose value is a unit type into a set. • Audio / DSP / graphics: Per-voice flags such as muted or looping kept as id sets instead of parallel arrays of a flag struct. • Embedded: A bitmap or id list for device flags instead of an array of one-field records.
Watch out: Code that expects the address of a distinct value for each member breaks. Offer an opt-out for callers that need one, as the library does with a compile-time switch.
Seen in EnTT: d32c8e9457 2018-12-26 Introduced as "empty type optimization": the storage for an empty component keeps a single instance and iterates over indices only. The guide says iterations are faster because only the entities are considered, and that less memory is used.

### entt-053 — Keep hash-map entries in a packed array and chain them by index
Lens: memory-layout · Source: EnTT
Principle: Let the buckets hold only the position of the first entry, and store all entries contiguously, each with the position of the next one in its chain. Removal moves the last entry into the hole and repairs the one link that pointed to it.
Why it is faster: Node-based maps allocate per entry and scatter entries over the heap, so iteration is a pointer chase. Here iteration is a linear array walk, insertion is an append with no allocation of its own, and a rehash rebuilds only the small index array while the links are rewritten in place. A lookup still costs a bucket load plus an entry load.
Applies elsewhere: Web / backend: Registries that are read by key and also dumped or swept often, such as metrics, routes or sessions. • Native / systems: Symbol tables and interning maps that need stable iteration and few allocations. • Audio / DSP / graphics: Resource caches by id that are walked every frame to age or upload entries. • Embedded: A hash map in two fixed arrays, without a node allocator.
Watch out: Appending can move the entries, and removal moves the last one, so references are not stable. The move needs the last entry's bucket again, so store the hash if it is expensive to compute.
Seen in EnTT: af249098cd 2021-10-12 Added as a "sparse set based dense hash map": a vector of bucket heads plus a packed vector of nodes with a `next` index. The container guide states the aim: a packed array of elements "so as to reduce the number of jumps in memory during iterations". • 7359018880 2025-11-13 `find` follows the indices directly instead of going through bucket iterators.
Where it doesn't help: when lookups dominate: open addressing with entries in the slots was up to 2.2x faster; the gain here is in building and walking

### entt-056 — Keep live items as a prefix and recycle the tail
Lens: memory-layout · Source: EnTT
Principle: Hold live and free items in one array with a single boundary: everything before it is live, everything after it is free and ready for reuse. Releasing swaps the item with the last live one and moves the boundary back; acquiring moves the boundary forward.
Why it is faster: Walking the live items needs no per-item test, so the loop has no unpredictable branch, and the number of live items is the boundary itself. No separate free list is needed, and recycled items keep their data, such as a version number. Each release costs one swap and two index updates.
Applies elsewhere: Web / backend: Connection or worker pools: busy ones first, idle ones after, one integer in between. • Native / systems: Object pools, thread parking lists and free-page arrays. • Audio / DSP / graphics: Voice or particle pools where the mixer walks exactly the active prefix. • Embedded: Fixed message-buffer pools without link fields.
Watch out: Items move when others are released, so outside references need an index from id to position. Do not hold positions across a release.
Seen in EnTT: 01bc93459b 2022-12-19 The commit message for the benchmark update says the new entity storage "enables the fast path in all cases". • 9f31803ba7 2023-01-24 The entity storage became "swap-only": alive entities form the prefix `[0, length)`, destruction bumps the version and swaps to the boundary, and creation takes the entity at the boundary when there is one. • 9b81532ced 2024-03-20 Iterating the entities computes both ends from the boundary: "branch-less each/reach, no scoped iterators".
Where it doesn't help: with 95% live items in a native build: testing a flag in each item ran 1.08-1.69x faster

### entt-057 — Keep matching rows in the same leading positions of several arrays
Lens: memory-layout · Source: EnTT
Principle: When a loop always reads the same columns together, arrange those arrays so that rows present in all of them occupy positions 0 to n in the same order. The join then becomes a parallel walk of plain arrays. One arrangement can serve only one main join, or joins nested inside each other.
Why it is faster: A join through indices costs a lookup and usually a random access per row and column. With aligned prefixes every column is read sequentially at the same position, which suits the prefetcher and vectorisation. The cost moves to insertion and removal, which swap one row per column when a row enters or leaves the match.
Applies elsewhere: Web / backend: Column stores that keep rows matching a hot filter clustered at the front of each segment. • Native / systems: Structure-of-arrays engines whose main loop always reads the same fields. • Audio / DSP / graphics: Voices that have both a filter and an envelope kept first, so the combined pass is one straight loop. • Embedded: Active sensors that also have calibration data kept first in both tables.
Watch out: An array can follow only one ordering, so a second unrelated group cannot own it. Adding a row to the match during iteration moves rows under the loop.
Seen in EnTT: 47e9330646 2019-02-08 Introduced groups. An owning group keeps a length, and its `each` advances raw iterators over all owned pools together. The guide says that the more components a group owns, the faster it is to iterate, and that groups are an intrusive tool with a price to pay. • 9dde644fd0 2019-09-30 Nested groups let several groups share the same pools when one is a refinement of the other.
Where it doesn't help: when members are replaced often: replacing one cost 1.2-5.9x as much as in plain sets

### entt-066 — Find the used pages from the live items when shrinking
Lens: allocation · Source: EnTT
Principle: To trim a paged index, do not scan every page for non-empty entries. Walk the live items, move the page of each one to a new page table once, and free whatever is left. Stop as soon as every old page has been claimed.
Why it is faster: The cost follows the number of live items, usually far fewer than the entries in all pages. The early exit makes the common case, where every page is in use, end quickly.
Applies elsewhere: Web / backend: Trim a two-level id map after a mass logout or tenant removal. • Native / systems: Sparse files, page tables and shadow maps. • Audio / DSP / graphics: Release virtual-texture or tile pages that no visible object uses. • Embedded: Return block-map pages to the pool during idle time.
Watch out: Freed pages are allocated again if the same ids return, so shrinking inside a steady workload only adds churn. Do it at phase changes.
Seen in EnTT: 476822e6c4 2025-01-28 `shrink_to_fit` now also cleans the sparse array this way, with an exit once every page has been moved. • fdb6214879 2025-02-14 Follow-up that skips tombstones while walking the packed array and covers corner cases.
Where it doesn't help: when many old pages are full of live items, such as every second one: scanning the pages was 2.6-2.9x faster

### entt-069 — Make synchronisation opt-in when most users run a single thread
Lens: concurrency · Source: EnTT · Also: Cycles
Principle: A library that uses atomics for safety makes every user pay for them. Hide the type of the shared variable behind a build switch, plain by default, and document when it must be turned on.
Why it is faster: An atomic read-modify-write is slower than a plain increment even without contention, and it blocks compiler optimisations around it. With the switch off the variable is an ordinary integer.
Applies elsewhere: Web / backend: Mostly relevant to native add-ons; the parallel is to avoid shared-memory primitives in single-threaded workers. • Native / systems: Reference counts and id generators in header-only libraries. • Audio / DSP / graphics: Single-threaded offline renderers that share code with a real-time engine. • Embedded: Disable critical sections in builds without preemption.
Watch out: A user who adds threads and misses the switch gets a silent data race. The guide for this library recommends the switch whenever threads are used, even with thread-local data. Mixing modules built with different settings is an error.
Seen in EnTT: c8925b2ae3 2019-11-11 "using atomics is no longer the default": the switch changed from opting out to opting in. • 5702c50680 2020-03-28 The type index generator uses the same conditional type for its counter. • Also seen in Cycles (cycles-078): 421bb320b2 2017-11-10 Launched the denoising kernels for all offsets at once on GPUs, which made the additions to shared buffers atomic; small tiles had left too little work per launch. • 2d837724e4 2018-04-01 Gave the CPU its own accumulation functions without atomics, because offsets are not processed in parallel there. The message speaks of a considerable speedup. This denoiser was removed in 2021.

### entt-070 — Derive a parallel schedule from declared reads and writes
Lens: scheduling · Source: EnTT · Also: Csound
Principle: Let each task state which resources it reads and which it writes. For each resource, link the last writer to the readers after it and those readers to the next writer. Remove the edges that are implied by others, and every pair of tasks without a path between them can run at the same time.
Why it is faster: Tasks that only read, or that touch different data, run in parallel without locks. The analysis runs once, not on every pass. The reduced graph leaves few dependencies for the scheduler to track.
Applies elsewhere: Web / backend: Build pipelines and data loaders that run independent queries at the same time. • Native / systems: Job systems, database query plans, build systems. • Audio / DSP / graphics: Render graphs and audio node graphs with declared inputs and outputs. • Embedded: Static assignment of tasks to cores from declared shared data.
Watch out: The result is only as right as the declarations: an undeclared write is a data race. Closure and reduction are cubic in the number of tasks, so do it at start-up. Very short tasks cost more to schedule than they save. A task with unknown effects, such as a plugin, must be treated as conflicting with every other task.
Seen in EnTT: dec0f28a2b 2020-10-02 Added the organizer. It extracts read-only and read-write types from function signatures, fills an adjacency matrix per resource, and applies transitive closure and reduction. • 9b54ee37a6 2023-01-11 The generic flow builder with the same three steps on plain ids: set up the graph, closure, reduction. • Also seen in Csound (csound-078): 5c3fb6902b 2011-05-07 Merged the first parallel engine, which compares the global variables read and written by the active notes. • 5e31270386 2013-01-22 Built the graph of a new dispatcher from these sets; the commit also makes the intersection test return its result. • cf731b615e 2026-11-21 Collected the read and write sets from the compiled instruments, as bit masks for engine resources and pointer sets for variables, instead of from the syntax tree.
