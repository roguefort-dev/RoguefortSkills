# LMDB — technique cards (31)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### lmdb-NNN " lmdb.md

### lmdb-002 — Search for the exact split point only when a count-based one could fail
Lens: algorithms · Source: LMDB
Principle: Cutting a page at half the item count is good enough when items are many and small. Walk the item sizes to find a safe cut only when there are few items or the new one is large. Derive the threshold from the page size, not from a fixed number.
Why it is faster: The walk touches every item header on the page, while halving the count is free. With many small items a half is very unlikely to overflow, so the walk would almost never change the outcome.
Applies elsewhere: Web / backend: Estimate batch sizes by count and measure bytes only near the limit. • Native / systems: Use a cheap bound first in packing and layout code, and run the exact pass on the rare failures. • Audio / DSP / graphics: Split render or audio work by count, and by measured cost only when a few items dominate. • Embedded: Do the exact fit test only when free space is close to the record size.
Watch out: The shortcut is a heuristic, and its thresholds were corrected three times here. Keep a fallback for a half that does not fit, and test with mixed sizes where all large items sit on one side. Measured for this catalogue on a Ryzen 9 7900X: with 8 items per page it tied, 0.90x to 1.00x
Seen in LMDB: 0c4c6fe 2012-09-27 Lowered the size that counts as large from a quarter to a sixteenth of the page, after layouts where one half holds small and the other large items. • 4f9fe9f 2019-01-30 Raised the item count below which the exact search runs from 20 to 32. • 6a1954d 2022-11-28 Made that count depend on the page size, since 32 was chosen for 4 KB pages and was too small for 16 KB pages.

### lmdb-004 — Merge two sorted lists in place from the back, with a sentinel
Lens: algorithms · Source: LMDB
Principle: If the target array has room for both lists, compute the final length and fill it from the last position down. Nothing unread is overwritten, so no temporary array is needed. A sentinel in front of the target removes one bounds check.
Why it is faster: Merging is linear in both lengths, whereas inserting each new value costs a shift per value. No second buffer is allocated. The loop ends when the new values run out, and the rest of the target is already in place.
Applies elsewhere: Web / backend: Merge new postings into a sorted array that has spare capacity. • Native / systems: This is the merge step of insertion into sorted runs in log-structured stores. • Audio / DSP / graphics: Merge incoming events into the sorted event buffer of the current block. • Embedded: Merge without a second buffer when RAM is short.
Watch out: Reserve the capacity first. The sentinel slot must be restored if it has another meaning, such as the length. Measured for this catalogue on a Ryzen 9 7900X: for 4 new keys in 5,000 or more, moving whole blocks between searched positions was 1.2x to 3.5x faster
Seen in LMDB: 983f896 2014-08-16 Made the backward merge of page lists a function of its own, using slot 0, which normally holds the count, as the sentinel. • e7f6767 2013-05-05 Inserts a run of freed pages into the free list with one shift of the tail.

### lmdb-005 — Detect a contiguous run in a sorted list with one comparison per position
Lens: algorithms · Source: LMDB
Principle: In a sorted list without repeats, the entries i and i + n - 1 differ by exactly n - 1 only when everything between them is contiguous. Compare just those two to find a run of n numbers.
Why it is faster: Counting the run length needs a check and a reset on every element. The two-ended test is a single subtraction and comparison, independent of n. Searching from the end that shrinks also turns the common removal into a truncation.
Applies elsewhere: Web / backend: Find n adjacent free seats, slots or addresses in a sorted list. • Native / systems: Use it to coalesce extents or to find sequential file blocks. • Audio / DSP / graphics: Find a gap-free range of frame numbers in a received set. • Embedded: Find a contiguous run of flash sectors for an image.
Watch out: Repeated or unsorted entries break the test silently. Check for unsigned wrap-around at the top of the number range. Measured for this catalogue on a Ryzen 9 7900X: with a bounds check on each access it ran at 0.77x to 1.24x of counting; without them it gained 1.7x to 2.5x
Seen in LMDB: f165507 2012-11-28 Lets multi-page items use the free list, testing the entries that are the run length apart. • c6f9323 2013-06-20 Rewrote the allocator around one loop that applies this test to the merged list.

### lmdb-006 — Delete from a sorted array by setting a spare low bit
Lens: algorithms · Source: LMDB
Principle: Store each number shifted left by one. To delete an entry, set its lowest bit and leave it in place. The order stays intact, searches for real numbers no longer match it, and a later pass that walks the array anyway removes the dead entries.
Why it is faster: Deleting becomes one store instead of moving the tail. The marked value still lies strictly between its neighbours, so binary search keeps working. The cleanup is linear once for any number of deletions.
Applies elsewhere: Web / backend: Mark deleted entries in sorted id arrays and compact them during the next merge. • Native / systems: Use spare bits of aligned pointers or offsets as state flags in flat maps. • Audio / DSP / graphics: Mark cancelled events in the sorted queue and skip them on playback. • Embedded: Clear one bit in a flash record to mark it invalid, without an erase.
Watch out: One bit of number range is lost. All users of the list must shift the search key and ignore dead entries, and re-adding a dead number needs care. Measured for this catalogue on a Ryzen 9 7900X: for a single deletion it ran at 0.13x to 0.38x of shifting; with all deletions known together, sorting them and filtering once was up to 2.4x faster
Seen in LMDB: 41bf5c9 2013-08-24 First version: overwrote a deleted entry with its neighbour and stripped the duplicates later. • 56c2a8d 2013-08-24 Replaced that by shifted numbers with a deleted bit in the lowest position, purged at the next spill.

### lmdb-008 — Find the position with read-only access before making pages writable
Lens: laziness · Source: LMDB
Principle: In a copy-on-write structure, search first and check whether the operation will change anything. Only then copy the pages on the path. An insert that finds the key already present, or a delete that finds nothing, must not dirty a page.
Why it is faster: Each touched page costs an allocation, a copy, a write at commit and a freed page to track. All that is wasted if the operation ends without a change. The search is needed in both cases and costs the same.
Applies elsewhere: Web / backend: Compare before writing a row or a cache entry, and skip the update, its index work and its replication. • Native / systems: Take the write lock or break sharing only after the read-only check says it is needed. • Audio / DSP / graphics: Do not mark a texture or node dirty when the new value equals the old one. • Embedded: Read flash first and skip the erase if the content is already right.
Watch out: Pointers into pages found by the read-only search are replaced by the copy, so refresh them. With shared access, the check and the change must be under the same lock. Measured for this catalogue on a Ryzen 9 7900X: when every insert succeeds it tied, 0.99x to 1.11x
Seen in LMDB: d7bc4ba 2013-07-11 Moves the page touching after the cursor is positioned; the message says it avoids unnecessary rewrites of pages that do not change.

### lmdb-009 — Use kept counters to skip the most expensive level of a tree walk
Lens: laziness · Source: LMDB
Principle: To free a whole tree, only the numbers of its pages are needed, and those of the leaves are already listed in their parents. Read the leaves only if a counter says that they refer to further blocks, and stop reading as soon as all of these were found.
Why it is faster: Nearly all pages of a tree are leaves. Skipping them cuts the reads by about the fan-out, often a factor of a hundred, and on a cold cache each of those reads is a disk access.
Applies elsewhere: Web / backend: Keep a count of attachments per folder and skip the lookup if it is zero. • Native / systems: Store flags like "subtree has destructors" and drop whole arenas when they are clear. • Audio / DSP / graphics: Skip a mixer bus or scene node when its count of active children is zero. • Embedded: Keep a pending-events counter so that the scan of all channels can be skipped.
Watch out: The counter must be exact in every code path, or blocks leak. Check it in a consistency test.
Seen in LMDB: b6ac0cd 2015-07-04 Does not read the leaves of nested duplicate trees, which cannot refer to anything else. • c8dbd77 2016-04-09 Skips the leaves of any tree without sub-databases and overflow pages, and stops looking once the count of overflow pages has reached zero.

### lmdb-012 — Merge sparse pages only far below the split point, and inner pages only when they must
Lens: amortization · Source: LMDB · Also: Dragonfly
Principle: Splitting happens at 100 % full and leaves halves of about 50 %. Merge only when a page falls below a much lower limit such as 25 %. For inner pages, wait until just one child is left.
Why it is faster: If both limits were close, alternating inserts and deletes at the boundary would split and merge the same page again and again. Each such step rewrites three pages. Inner pages are few, so the space saved by filling them is small.
Applies elsewhere: Web / backend: Use separate grow and shrink limits for connection pools and autoscaling. • Native / systems: Shrink a hash table or vector at a quarter of its size, not at half. • Audio / DSP / graphics: Give level-of-detail and voice-stealing decisions two thresholds. • Embedded: Apply two-point control wherever a state change costs energy or wear.
Watch out: A store that only shrinks keeps many sparse pages. Offer a compaction step for that case. Measured for this catalogue on a Ryzen 9 7900X: with pages in memory it gained only 0.97x to 1.23x, and after deleting 60% of the keys it held up to 2.1x as many pages. In a hash segment an entry may not fit although slots are free, so be ready to move the moved entries back.
Seen in LMDB: d620d43 2011-06-27 First import: rebalancing starts only when a page is less than 25 % full. • 7267e0f 2015-09-26 Stops merging branch pages needlessly by giving them the lowest possible threshold. • Also seen in Dragonfly (dragonfly-028): 01a9e6d1f0 2024-01-15 Introduced the merge of two segments of the hash table. • a392709fb7 2026-02-25 Merges buddy segments when both together use less than 25 % of the space, and rolls back if an entry cannot be placed.

### lmdb-013 — When a buffer is full, evict a fraction of it and keep what is in use
Lens: amortization · Source: LMDB
Principle: On overflow, write out only a part of the dirty blocks, for example an eighth. Skip the ones that active iterators and tree roots point at, and take them from the end of the array, so that what remains needs no shifting.
Why it is faster: Writing everything out makes the next operations fetch and dirty the same blocks again. Evicting one block at a time runs the scan too often. A fixed fraction spreads the scan over many inserts and leaves most of the working set in place.
Applies elsewhere: Web / backend: Evict a slice of an in-process cache when it reaches the limit, not all of it. • Native / systems: Flush part of a write buffer and keep the hot blocks. • Audio / DSP / graphics: Drop a fraction of cached glyphs or tiles per overflow, never those of the current frame. • Embedded: Commit part of a RAM log to flash and keep the active records.
Watch out: The best fraction depends on the workload. Handle the case that everything is in use, or the caller loops for ever.
Seen in LMDB: e9ed4d7 2013-07-11 Introduced spilling of dirty pages in large transactions; roots and pages of active cursors are kept because they are needed again soon. • 7b1db13 2013-08-22 Changed from the whole list to one eighth. The comment calls spilling everything wasted effort and says testing showed an eighth to be better than 1/2, 1/4 or 1/10. It also flushes from the tail to save shifting.

### lmdb-015 — Keep the last known oldest reader and rescan only when it blocks progress
Lens: caching · Source: LMDB
Principle: The oldest version in use can only move forward. A remembered value is therefore always a safe lower bound. Use it first, and scan the table again only when the bound says no and a newer answer might say yes.
Why it is faster: The scan touches one cache line per reader, and those lines are being written by other cores. Most allocations are satisfied by the old bound, so they skip all that traffic. At most one rescan per request is useful.
Applies elsewhere: Web / backend: Cache the slowest consumer's offset in a log and recompute it only when trimming is refused. • Native / systems: Ring buffers can cache the other side's index and reload it only when the ring looks full or empty. • Audio / DSP / graphics: Cache the oldest frame still used by the GPU and query the fence only when a buffer is needed. • Embedded: Keep the last tail pointer read from a DMA engine and read the slow register only when space runs out.
Watch out: It is safe only for values that move in one direction. If a reader may pin an older version than the current one, the bound can become wrong. Measured for this catalogue on a Ryzen 9 7900X: when the oldest reader blocks every request it ran at 0.80x to 1.02x of always scanning
Seen in LMDB: 29fd241 2014-09-09 Stores the oldest reader found last time and walks the readers table again only when that value would stop the search; one rescan per allocation.

### lmdb-018 — Adjust other open iterators after a change instead of making them search again
Lens: caching · Source: LMDB
Principle: Keep all iterators of a transaction on a list. When one of them copies, splits or shifts a page, walk the list and correct the page pointers and indexes of those that stand on the same page.
Why it is faster: The list is usually very short, and the correction is a pointer comparison plus an addition. The alternative is to invalidate every iterator and pay for a full search from the root on its next use, or to forbid open iterators during changes.
Applies elsewhere: Web / backend: Shift the cursors of other users in a collaborative editor instead of resolving positions again. • Native / systems: Editors keep marks and selections valid the same way after inserts. • Audio / DSP / graphics: Adjust play positions when a region is inserted before them. • Embedded: Correct reader indexes when compacting a queue in place.
Watch out: Every operation that moves items needs its own correction, including merges and splits. Missing one gives silent wrong positions, so test with several iterators open.
Seen in LMDB: b9d13a2 2011-09-21 Links all cursors to their transaction and updates every other cursor on the same page or node when it changes; nested transactions work on shadow copies that are merged back on commit.

### lmdb-019 — Read a block's state from its own version stamp instead of searching lists
Lens: caching · Source: LMDB
Principle: Give every open transaction a work number above all committed versions, and write it into each block it makes writable. Comparing the stamp with two numbers then tells whether the block is old, already written out by this transaction, or writable now.
Why it is faster: One comparison on a header that is already loaded replaces binary searches in the dirty list and the spill list, repeated for each enclosing transaction. Nested transactions get higher work numbers, so blocks of a parent are recognised as well.
Applies elsewhere: Web / backend: Stamp cached entities with the id of the request that owns them instead of keeping a visited set. • Native / systems: Use an epoch mark in nodes for graph walks; no set and no clearing pass is needed. • Audio / DSP / graphics: Stamp voices or draw items with the frame number to see whether they were already processed. • Embedded: Compare a sequence number in a buffer header instead of searching a pending list.
Watch out: Work numbers must never repeat within the life of a block. Replace the stamp by the real version before the block becomes visible to others.
Seen in LMDB: 3b55853 2017-07-25 Tells whether a page was spilled from its transaction number and drops searches in the spill lists. • f1db84d 2017-07-25 Extends the number to a work id per transaction, so nested transactions need no search of the dirty list either. • 8b31a4a 2017-07-29 Skips the search of the innermost spill list by looking in the dirty list first. • adfa8f7 2017-07-25 Removes the separate dirty flag, and in writable-map mode the dirty and spill lists as well.

### lmdb-020 — Map aligned groups of pages on demand when the address space is small
Lens: caching · Source: LMDB
Principle: If a file is larger than the address space, map it in aligned groups of pages and keep a sorted table of the mapped groups. Let the caller say how many pages it needs, so that a long item is mapped in one step.
Why it is faster: Mapping and unmapping are system calls that change page tables and flush translations. One call per 16 pages, plus the good chance that the next page is in the same group, saves most of them.
Applies elsewhere: Web / backend: Fetch aligned ranges of a remote file and cache them by range number. • Native / systems: Use a sliding set of windows over huge files in 32-bit or memory-limited processes. • Audio / DSP / graphics: Stream sample libraries in aligned blocks with a table of loaded blocks. • Embedded: Use the same scheme for bank switching or an external memory window.
Watch out: Pointers into a group are valid only while it is referenced, so count references. The mapping must respect the system's allocation granularity.
Seen in LMDB: 61559e2 2014-09-18 First version for 32-bit systems: maps single pages when they are needed. • 69ca43c 2015-12-17 Maps groups of 16 pages; the comment names the 64 KB boundary that Windows requires and fewer map and unmap calls. • ad7933b 2017-06-29 Passes the expected number of pages in, so the page need not be mapped first just to read how long the item is.

### lmdb-021 — Mark idle entries with the value that can never win the comparison
Lens: branching-fast-paths · Source: LMDB
Principle: When scanning entries for a minimum, let inactive ones hold the largest possible number. The scan then needs one comparison per entry and no separate active flag, and an entry can be switched off by one store.
Why it is faster: It removes a branch and a second field from the scan. Because activity and value are the same word, a concurrent scanner can never combine the flag of one state with the value of another.
Applies elsewhere: Web / backend: Store an infinite expiry time for entries without expiry, so the sweep has one test. • Native / systems: Fill unused lanes of a minimum search with the maximum value, which also makes it easy to vectorise. • Audio / DSP / graphics: Give silent voices an infinitely late start time in a voice scheduler. • Embedded: Set unused software timers to the largest tick count.
Watch out: The largest value must be impossible as real data. Zero-filled new memory means version 0, the oldest of all, so initialise slots before they become visible.
Seen in LMDB: a35f9b2 2012-09-17 Resets reader entries to the largest transaction number in one store; the message names the avoided race, the avoided extra check and the possibility to stop the scan early.

### lmdb-025 — Compare unaligned integers from the most significant unit, in the largest guaranteed unit
Lens: cpu-microopt · Source: LMDB
Principle: For integers stored little-endian at addresses that are not fully aligned, compare units from the high end down and stop at the first difference. If the layout guarantees two-byte alignment, use two-byte units.
Why it is faster: The first differing unit decides, so close numbers need more steps and distant ones finish at once. Two-byte units halve the steps compared with bytes. No unaligned full-word load is needed, which some processors reject or emulate slowly.
Applies elsewhere: Web / backend: In binary protocols, pad fields to 2, 4 or 8 bytes and read them with whole loads. • Native / systems: Compare big keys word by word; for big-endian bytes, load and swap once. • Audio / DSP / graphics: Compare 64-bit time stamps as two 32-bit halves from the top on 32-bit cores. • Embedded: On processors without unaligned access, guarantee alignment in the format and drop the byte loops.
Watch out: On current 64-bit processors a single unaligned load through a memory copy is usually faster still. Padding costs space in each record. Measured for this catalogue on a Ryzen 9 7900X: one unaligned load was 1.1x to 1.3x faster on x86, and against single bytes it gained only 1.00x to 1.14x
Seen in LMDB: f9c8796 2011-09-06 Compares integer keys from the high byte down on little-endian machines. • 5e6a864 2011-09-06 Pads node sizes so that nodes always start at an even address. • 1b69295 2011-09-08 Uses the new guarantee to compare 16-bit units; the message is about speeding up the integer comparison.

### lmdb-026 — Copy the used ends of a page and skip the gap
Lens: cpu-microopt · Source: LMDB
Principle: When duplicating a page with free space in the middle, copy the front part and the back part separately. Round both borders outward to the word size. Use one full copy if the gap is too small to matter.
Why it is faster: Pages of a tree are often one half to two thirds full, so a good part of the copy is free space. Rounded borders let the copy routine use whole words. Skipping the gap also avoids loading its cache lines.
Applies elsewhere: Web / backend: Copy only the filled part of pooled buffers. • Native / systems: Apply it when growing hash tables, ring buffers and arenas: copy the live ranges only. • Audio / DSP / graphics: Copy the dirty rectangle or the active channels, not the whole surface. • Embedded: Move only the valid bytes of a frame between buffers.
Watch out: Compute the borders from trusted fields, since a damaged page could give wild lengths. The gap in the copy holds old bytes, which matters for checksums and secrecy. Measured for this catalogue on a Ryzen 9 7900X: with 95% of the page in use it tied, 0.97x to 1.13x
Seen in LMDB: d1120fb 2012-07-31 Added the partial page copy; the message calls it a write optimisation that avoids copying unused portions of pages. • 7030ad1 2013-06-13 Rounds the borders to word size, and also uses the partial copy for pages that are dirty in a parent transaction.

### lmdb-028 — Place rarely used functions in a separate code section
Lens: compiler-build · Source: LMDB · Also: .NET
Principle: Mark setup, teardown, configuration and dump functions so that the linker puts them away from the hot ones. The functions that run in every operation then lie close together.
Why it is faster: The instruction cache and the instruction address cache load whole lines and pages. If cold code lies between hot functions, part of each loaded line or page is never used. Only the placement changes, the code stays the same.
Applies elsewhere: Web / backend: In script bundles, split rarely used routes and admin code into chunks loaded on demand. • Native / systems: Use cold attributes, or let profile-guided optimisation do the ordering. • Audio / DSP / graphics: Keep setup and error paths out of the file section that holds the audio callback. • Embedded: Put hot code in fast RAM and start-up code in slow flash with linker sections.
Watch out: Named sections can clash with other settings of the linker or platform. Small programs that fit the cache gain nothing.
Seen in LMDB: 7d996d7 2014-07-05 Marks the infrequently used environment functions with a section attribute to keep them away from the main code. • Also seen in .NET (dotnet-184): 0ac73485c9 2022-10-27 Added support for functions split into a hot and a cold part to the ahead-of-time compiler of the main runtime, behind a command-line option that is off by default. • 3401228a49 2022-06-29 A simple rule for functions without a good split point in the main body: exception handlers are placed behind it, so they can be moved out together if all of them are cold. At that time only test modes used it.

### lmdb-029 — Write a length-prefixed slice from the middle of an array without copying
Lens: memory-layout · Source: LMDB · Also: uWebSockets
Principle: A record format wants a count followed by values, and the values already lie in a larger array. Put the count in the word just before the slice, write from there, and restore the word if it is still needed.
Why it is faster: The alternative is a scratch buffer and a copy for each chunk, or two separate writes. Overwriting one word makes the slice a finished record at once.
Applies elsewhere: Web / backend: Leave room before a payload so that a protocol header can be put in front without a copy. • Native / systems: Keep headroom in packet and string buffers for later prefixes. • Audio / DSP / graphics: Write chunk headers directly in front of sample data in one buffer. • Embedded: Reserve the bytes for address and length before the data in a DMA buffer.
Watch out: It breaks if somebody else reads the array at the same time, or if the store is asynchronous. The first slice needs a real word in front of it. It works behind the slice too: save the bytes there, write the end marker that a library wants, call it, then restore them.
Seen in LMDB: 5e59695 2013-02-14 Advances a pointer through the list and writes each count over the last value already consumed, instead of moving the remaining values down. • 99427aa 2013-06-12 Saves the word before the slice, writes the count there, stores the record and puts the word back. • Also seen in uWebSockets (uws-020): f1b10ed221 2023-09-04 Saves the 4 bytes behind the compressed message before it writes the end marker of deflate there, and restores them afterwards, so that the next message in the buffer stays intact.

### lmdb-032 — Keep small offsets in key order and let the items lie in any order
Lens: memory-layout · Source: LMDB
Principle: Divide a page into an array of offsets that grows from the front and items that are added from the back. Inserting moves only offsets. The free space is always one gap in the middle.
Why it is faster: Two bytes per entry are moved instead of whole items of many bytes. Binary search reads a dense offset array and then only the keys it compares. An item can be placed without knowing the sizes of the others.
Applies elsewhere: Web / backend: Pack variable-size values into one binary value with an offset table in front. • Native / systems: Use it for log blocks, string tables and record batches. • Audio / DSP / graphics: Put variable-size events into a fixed block, with sorted offsets. • Embedded: Manage variable records in one flash or EEPROM page.
Watch out: Deleting an item in the middle leaves a hole that must be closed by moving items and correcting offsets. Pages are limited to what the offset type can address. Measured for this catalogue on a Ryzen 9 7900X: for items of one size arriving in ascending order, a packed array without offsets was 1.1x to 1.3x faster
Seen in LMDB: d620d43 2011-06-27 First import: pages keep a lower and an upper bound of free space, 16-bit offsets at the front and nodes at the back.

### lmdb-033 — Drop offsets and headers when all entries have the same size
Lens: memory-layout · Source: LMDB · Also: QuestDB
Principle: If every key in a table has the same size and there is no separate value, store the keys as a plain array and keep the size once per table. The address is then base plus index times size.
Why it is faster: For 8-byte keys, a 2-byte offset and an 8-byte header would more than double the space. More keys per page mean fewer pages and a flatter tree. Binary search needs no offset load, and a whole page can be handed out as one array.
Applies elsewhere: Web / backend: Store id lists and postings as plain integer arrays, not as arrays of objects. • Native / systems: Specialise containers for fixed-size elements and keep the generic form for the rest. • Audio / DSP / graphics: Keep sample data and vertex attributes as contiguous typed arrays. • Embedded: Use fixed-size records wherever possible; the index arithmetic replaces a table.
Watch out: Inserting in the middle now moves whole keys, which is fine for small ones only. The size can never change after the first entry. Measured for this catalogue on a Ryzen 9 7900X: filling pages in random order with keys of 24 and 120 bytes ran at 0.53x to 0.78x of a page with offsets
Seen in LMDB: 88a5f35 2011-08-14 Reserved a page type flag for the format. • 590c728 2011-08-21 Implemented tables with fixed-size duplicate values: the size is kept in the database record, and keys on these pages have no node header. • Also seen in QuestDB (questdb-075): bc56a6cf31 2026-06-15 The row store for cached window queries allocates its index of row offsets only if a column has a variable size; the class comment explains the formula for fixed rows.

### lmdb-040 — Reuse a block at once if it was created and dropped in the same transaction
Lens: allocation · Source: LMDB
Principle: A block that became dirty in the current transaction was never visible to anyone else. When it is dropped, put it on a short stack and serve the next request from there, before taking blocks from the shared free list.
Why it is faster: The block is already in memory and on the dirty list, so reusing it costs two pointer moves. Otherwise it would have to wait until all readers are gone, take a place in the stored free list, and be written for nothing.
Applies elsewhere: Web / backend: Recycle temporary objects within a request before they reach a shared pool. • Native / systems: Free nodes that were never published directly, without waiting for a grace period. • Audio / DSP / graphics: Return scratch buffers of the current frame to a frame-local stack. • Embedded: Reuse a buffer that was not yet handed to the DMA engine.
Watch out: With nested transactions the block may belong to the parent, so check who owns it. Leftover blocks must not be written or lost at commit.
Seen in LMDB: 7cab7b9 2014-06-21 Pages dirtied and deleted in the same transaction are reused, instead of consuming pages from the free list. • 1e7eeed 2014-08-17 Counts the loose pages and merges what is left into the free list at the end of the commit, once no more pages are needed. • e7f6767 2013-05-05 Does the same for multi-page items: runs created in this transaction go straight back to the current free list.

### lmdb-041 — Store a growing list as block-sized records, not as one big one
Lens: allocation · Source: LMDB
Principle: When a list must be saved in the same space it manages, cut it into records that fit one block. A large single record would need a contiguous run, which is the hardest thing to find.
Why it is faster: One-block allocations nearly always succeed from fragmented space without a search. The file does not grow just to hold its own free list. Each record can also be read and reclaimed separately later.
Applies elsewhere: Web / backend: Split large values into fixed-size parts instead of one huge object. • Native / systems: Use chunked arrays where contiguous memory is scarce. • Audio / DSP / graphics: Store long automation or index data in fixed blocks of the project file. • Embedded: Spread logs and tables over single flash pages.
Watch out: Saving the list may itself allocate or free blocks and change the list, so repeat until it is stable.
Seen in LMDB: 52ecd38 2013-02-12 Writes the free list in chunks that fit on one page so that no contiguous overflow pages are needed. • 99427aa 2013-06-12 Reworked saving into a loop that spreads the rest of the list over reserved records until sizes no longer change.

### lmdb-044 — Give each reader thread its own cache-line-sized slot and keep it
Lens: concurrency · Source: LMDB · Also: QuestDB
Principle: Readers of a versioned structure only have to announce which version they use. Give each thread a permanent slot in a shared table, padded to a cache line, and remember its address in thread-local storage. A lock is needed only the first time, to claim the slot.
Why it is faster: A shared reader count or a reader-writer lock makes every read transaction write the same cache line, which then travels between cores. With private slots, starting and ending a read are plain stores to a line that this core already owns. Readers do not slow each other or the writer.
Applies elsewhere: Web / backend: Use per-thread or per-worker epoch slots for read-mostly caches and routing tables. • Native / systems: The same layout suits epoch reclamation, hazard pointers and per-core counters. • Audio / DSP / graphics: Let the audio thread announce the parameter version it uses in its own slot; the UI thread frees old versions later. • Embedded: On multi-core controllers, give each core one flag word in its own line or its local RAM.
Watch out: Threads that die must release their slot. Slots cost a scan for whoever looks for the oldest reader, so keep the table small. A reader must store its version, then with a full fence read the current version again, and repeat if it changed.
Seen in LMDB: f367441 2011-06-28 Introduced the shared reader table with entries padded to 64 bytes, a separate line for the writer mutex, and thread-specific data that remembers the slot. • 19f5eeb 2011-08-12 Reworked the padding so that it rounds up when an entry is larger than one line. • c65ca29 2015-01-17 Fixed the claiming order for scanners that take no lock: reset the slot, publish the new slot count, and only then set the owner. • Also seen in LMDB (lmdb-045): bd6d2e6 2014-10-17 Added the retry loop to fix inconsistent reads and crashes: the writer could recycle pages between the reader's load of the version and its store into the table. • a35f9b2 2012-09-17 An earlier step against the same race: idle slots hold the largest number, so a slot is never seen in a half-reset state. • Also seen in QuestDB (questdb-083): 7645480f17 2025-05-02 Added a second transaction scoreboard with one entry for each reader, a count of active readers for a quick "nobody is reading" answer, and the highest reader number to shorten the scan.

### lmdb-048 — Limit the search for a perfect fit, in proportion to the request
Lens: scheduling · Source: LMDB
Principle: Searching the free list for a contiguous run may never succeed when it is fragmented. Allow a number of extra steps that grows with the requested size, then take fresh space at the end.
Why it is faster: Without a limit, each large allocation reads the whole free list, and commit time grows with its length. With a fixed small limit, the store grows although space is free. A limit scaled to the request keeps the cost close to that of writing the item.
Applies elsewhere: Web / backend: Cap the candidates a scheduler or matcher examines per request. • Native / systems: Limit probes in best-fit allocators and defragmenters, and scale the cap with the request size. • Audio / DSP / graphics: Limit motion or pattern search steps by the size of the block. • Embedded: Bound any search in the main loop so that the worst case is known.
Watch out: The limit trades file size for time. Tune it on fragmented real data, and check first that a free run can exist at all. Measured for this catalogue on a Ryzen 9 7900X: with fewer free batches than the limit allows it tied, 1.00x to 1.06x
Seen in LMDB: 9a5d437 2012-12-06 An early fixed limit, raised to 60 attempts. • 890f1da 2013-02-17 Removed the limit, to use whatever is available. • 2db55c7 2014-06-18 Put a limit back, tied to the number of pages: the comment says an infinite search slows down too much when the free list is large. • dc7f253 2014-06-18 Made the new limit take effect. • 39ed8be 2014-06-18 Changed the factor to 20, chosen from empirical testing. • 5ee99f1 2014-09-13 Changed it to 60: on a known data set this gave the same file growth as version 2.4.39, while 20 led to significant growth.

### lmdb-049 — Move the cleanup trigger away when a sweep finds nothing
Lens: scheduling · Source: LMDB
Principle: Start sweeping a table well before it is full. If a sweep frees nothing, halve the remaining margin so that the next one comes later. If it frees something, move the margin back towards its original size.
Why it is faster: When everything is in use, a fixed trigger would scan the full table on every insert. Halving the margin limits the number of useless scans to the logarithm of the table size. In the normal case the early trigger keeps the table small and searches short.
Applies elsewhere: Web / backend: Back off cache or session cleanup when the last run found nothing. • Native / systems: Garbage collectors raise the next trigger after an unproductive collection for the same reason. • Audio / DSP / graphics: Reduce the rate of a voice-stealing or level-of-detail scan while nothing can be freed. • Embedded: Run flash garbage collection less often while all blocks hold live data.
Watch out: Without the way back, one bad phase switches early cleanup off for good. Test both the all-in-use and the all-free case. Measured for this catalogue on a Ryzen 9 7900X: when every sweep frees entries it ran at 0.80x to 0.86x of a fixed trigger
Seen in LMDB: 2fadfbb 2015-12-18 Doubled the tables of mapped ranges and added this adaptive trigger for both the private and the shared one.

### lmdb-051 — Commit by overwriting the older of two fixed root slots
Lens: io · Source: LMDB
Principle: Write all new data to unused places, flush, then write one small root record into the slot that does not hold the current root. The version number picks the slot. Recovery takes the valid slot with the highest version. The root record must be written as a unit, or carry a check that reveals a torn write.
Why it is faster: There is no log to write first and replay later, so data goes to disk once. Two fixed slots also replace a chain of root records at the end of the file that open would have to walk and validate, and the file no longer grows by one root page per commit.
Applies elsewhere: Web / backend: Publish configuration or model files as version A and B plus one small pointer record, and roll back by reading the other slot. • Native / systems: Use for any single-file format with crash safety: write new blocks, flush, flip the root. • Audio / DSP / graphics: Save large projects by writing only changed chunks and flipping a header; a crash leaves the previous save intact. • Embedded: Keep two settings sectors in flash with a counter; write the older one and boot from the newer valid one.
Watch out: Blocks freed by version N are still reachable from the other slot, so do not reuse them until that slot is overwritten too. Both flushes matter: without the first, the root may reach the disk before its data.
Seen in LMDB: 421ee6b 2011-06-28 Replaced a meta page appended at the end of the file, with a pointer to the previous one and a SHA hash, by two meta pages that take turns. • b802bcf 2012-07-05 Put back one extra transaction of delay before freed pages are reused: without it the data could reach the disk, the meta page not, and the surviving older root would point at overwritten pages.

### lmdb-052 — Write the tiny commit record through a synchronous handle, or let the next commit flush it
Lens: io · Source: LMDB
Principle: A commit often ends with a small record followed by a second full flush. Open the file a second time with write-through and send only that record through it. If losing the very last commit is acceptable, write it normally: the data flush of the next commit will carry it.
Why it is faster: A flush call covers every dirty page of the file and is a separate system call. A write-through write covers just its own bytes. Dropping even that turns two device waits per commit into one, at the price of durability, not of consistency.
Applies elsewhere: Web / backend: In an append-only event store, let the data flush of batch N+1 make the marker of batch N durable when clients accept that window. • Native / systems: Keep one buffered and one write-through handle for the same file and choose per write. • Audio / DSP / graphics: Recorders can flush audio blocks and leave the index update to the next block's flush. • Embedded: On flash file systems, combine the state record with the next data write instead of a separate sync.
Watch out: The lazy form is safe only if reuse of old blocks waits for a root that is known to be durable. Check that the platform's write-through flag really passes the drive cache.
Seen in LMDB: 88a5f35 2011-08-14 Writes the meta page through a handle opened for synchronous data and removes the second sync call. • 8e1ebbb 2012-04-12 Skips opening the second handle in read-only and no-sync modes, where it is never used. • df7ddb6 2012-07-05 Added an option not to flush the meta page after a commit; its documentation says the next transaction's data flush writes it, and a system crash may lose the last committed transaction.

### lmdb-053 — Use the data-only sync, and the full one only when the file has grown
Lens: io · Source: LMDB
Principle: A data-only sync skips file metadata such as the modification time. Use it for every commit that writes inside the known file size. Remember the size, and use the full sync for commits that move the end of the file.
Why it is faster: Writing the inode usually means a second device write in another place, or a journal commit. Most commits reuse free space and do not change the size, so they can skip it. The rare growing commit pays for safety on file systems that forget the new size.
Applies elsewhere: Web / backend: Preallocate log segments, then use the data-only sync for each append. • Native / systems: Track the file size in the writer and choose the sync call from it. • Audio / DSP / graphics: Preallocate recording files so that a take never changes the file size while it runs. • Embedded: Same rule for embedded Linux on eMMC, where every journal commit costs an erase cycle share.
Watch out: Advance the remembered size only after the sync succeeded. File systems differ, so test the growth case with power cuts.
Seen in LMDB: 88a5f35 2011-08-14 Switched the commit from a full file sync to a data-only sync. • 0018eeb 2014-12-18 Goes back to the full sync for commits that grew the file, because common Linux file systems did not write the needed metadata correctly.

### lmdb-054 — Join neighbouring dirty blocks into one gathered, positioned write
Lens: io · Source: LMDB · Also: libuv
Principle: Walk the dirty blocks in file order and collect them while each begins where the last one ended. Write the group with one gather call that carries its own offset. Cut the group at a gap, at the vector limit and at a byte limit.
Why it is faster: One system call and one device request replace many, and consecutive blocks reach the disk as one sequential transfer. The gather list avoids copying the blocks together first. An offset argument saves the seek call and its shared file position.
Applies elsewhere: Web / backend: Merge adjacent byte ranges before asking an object store for them. • Native / systems: Sort and merge dirty ranges in any cache write-back, then submit them as vectors. • Audio / DSP / graphics: Merge adjacent dirty rectangles or buffer ranges before uploading to the GPU. • Embedded: Join adjacent page programs into one multi-page flash command.
Watch out: Handle short writes and interrupted calls for the whole group. Check that the first block number cannot match by accident when the group is empty. Cut long lists at the limit of the system (IOV_MAX).
Seen in LMDB: d620d43 2011-06-27 First import: a commit gathers up to 64 pages per write call. • 421ee6b 2011-06-28 Pages can now land anywhere in the file, so the group is cut whenever the next page number is not the expected one. • d6d2638 2013-06-22 Uses a positioned gather write where available and drops the separate seek. • b0facd0 2026-04-15 Splits single blocks above 1 GB so that every write stays within the maximum size. • Also seen in libuv (libuv-092): 13dd3502a7 2014-02-09 fs read/write take `bufs`/`nbufs`; `preadv` on the BSDs, a raw-syscall path on Linux with a `static int no_preadv` fallback. • 269ff0beae 2014-02-26 glibc `preadv` on Linux 2.6.30+; af96f458e2 fixes kernels without it. • 895e77639e 2013-04-08 Stream writes cap `iovcnt` at `IOV_MAX`. • 2bf782777f 2015-08-04 `uv__fs_buf_iter` loops `min(nbufs, iovmax)` chunks for fs read/write, advancing `req->off`, with `sysconf(_SC_IOV_MAX)` cached.

### lmdb-055 — Let trusted writers modify the mapping itself and drop private copies
Lens: io · Source: LMDB
Principle: Normally a writer keeps changed pages in heap buffers and writes them at commit. If the program can accept the risk of stray writes reaching the file, map it writable and build new pages directly in place. Copy-on-write still protects readers and crash recovery.
Why it is faster: This removes one buffer allocation, one copy and one write call per page, and later also the list of dirty pages with its searches. The kernel already knows which pages changed. The loss is protection: a wild pointer in the program can now damage the file silently.
Applies elsewhere: Web / backend: Build a cache file or index directly in a mapped temporary file, then rename it. • Native / systems: Construct output objects in their final shared-memory location instead of building and copying. • Audio / DSP / graphics: Render straight into the mapped upload buffer rather than into a staging copy. • Embedded: Fill the DMA descriptor memory in place instead of a shadow structure.
Watch out: The kernel may write pages at any time and in any order, so unfinished pages must be unreachable from a durable root. Keep the safe mode as the default.
Seen in LMDB: d8a8946 2012-09-04 Added the writable-map mode; pages come from the map and are appended to the dirty list without sorting. • adfa8f7 2017-07-25 Dropped the dirty and spill lists in this mode; a version stamp in the page tells that it is already owned, and the page flush has nothing to do.

### lmdb-059 — Stamp each block with its version and back up only the newer ones
Lens: io · Source: LMDB
Principle: Write the version of the committing transaction into every block header. An incremental backup then copies the blocks whose stamp is above the version of the last backup, with no separate change log.
Why it is faster: The stamp costs a few bytes in a block that is written anyway. Selecting blocks is one integer comparison, and the amount written depends on what changed and not on the size of the store. The scan still has to read each header.
Applies elsewhere: Web / backend: Keep an updated-version column and replicate rows above the last seen version. • Native / systems: Use per-block generation numbers for snapshots, sync tools and build caches. • Audio / DSP / graphics: Stamp tiles or chunks of a project and autosave only the newer ones. • Embedded: Send only the parameter pages changed since the last sync over a slow link.
Watch out: Run it inside a snapshot, or the version boundary is not clean. Loading must happen on exactly the base the dump was made against.
Seen in LMDB: a7fc32c 2014-07-06 Added an incremental dump that writes only pages whose transaction number is above the given one, and a loader that puts them back. • 4fadb70 2026-04-21 Brought the feature to a later branch, still skipping over multi-page blocks by their stored page count.

### lmdb-062 — Let an operating system lock tell whether a process is still alive
Lens: platform · Source: LMDB
Principle: Each process takes a one-byte file lock at an offset equal to its process number and holds it for life. Others test that lock when they need to know. The system releases it at exit, however the process ends.
Why it is faster: No heartbeat has to be written and no timeout has to be waited for. The cost is one system call per process at start, and one test per suspect when cleaning up. The common read path does nothing at all.
Applies elsewhere: Web / backend: Hold an advisory database lock for the life of a worker so that others can take over its jobs at once. • Native / systems: Use it for lock files, shared-memory registries and single-instance checks. • Audio / DSP / graphics: Detect a crashed plug-in host process by its lock instead of polling it. • Embedded: On embedded Linux, a supervisor can test locks instead of collecting periodic pings.
Watch out: POSIX record locks vanish when the process closes any handle to that file, and a process cannot see its own lock by testing. Network file systems may behave differently.
Seen in LMDB: a4bbe57 2013-07-18 Added the check for stale reader entries; on POSIX it uses a single byte lock at an offset equal to the process number, on Windows it asks whether the process exists.
