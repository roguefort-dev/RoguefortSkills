# ScyllaDB — technique cards (26)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### scylladb-NNN " scylladb.md

### scylladb-002 — Let the search tell whether it met an equal key
Lens: algorithms · Source: ScyllaDB
Principle: If the comparison has three results, the search already knows whether some key was equal. Return that together with the position.
Why it is faster: The usual pattern of "lower bound, then test for equality" compares the found key once more. With long keys, or keys behind a pointer, this last comparison is a good part of the cost of a search in a shallow tree.
Applies elsewhere: Web / backend: Look up a key in a sorted array of strings. • Native / systems: Find or insert in an ordered map with one descent. • Audio / DSP / graphics: Find an event at an exact time in a sorted list. • Embedded: Search a sorted command table by name.
Watch out: If the search stops at the first equal key, it may not return the first of several equal ones. A less-than comparison gives only two results and cannot be used this way. Measured for this catalogue on a Ryzen 9 7900X: a search that only noted the equal key gained little (0.94-1.18x); leaving the search at the equal key gave 1.06-1.38x
Seen in ScyllaDB: fabf849fcb 2020-09-03 Used the hint of the lower bound search in the row cache to know a direct hit without a further key comparison.

### scylladb-007 — Put a table of offsets after entries of variable length
Lens: algorithms · Source: ScyllaDB · Also: Go
Principle: Entries of different length can only be searched one after the other. A table with the start of each entry makes any entry reachable, so a binary search is possible.
Why it is faster: A search in a thousand blocks parses about ten entries in place of five hundred on average, and only the parts of the index that hold those ten must be loaded. At the end of the data the table can be written after the entries, when all offsets are known.
Applies elsewhere: Web / backend: Search a sorted list of strings in one binary message. • Native / systems: Search variable records in a page. • Audio / DSP / graphics: Seek in a file of variable-length frames. • Embedded: Look up texts by number in a table in flash.
Watch out: Offsets are relative to a base; mix-ups of the base are a common error. For a few entries a scan is as fast. Each step of the search may be a disk read, so cache the blocks that hold the middle entries. Measured for this catalogue on a Ryzen 9 7900X: with 8 entries in an index that was not in the cache it ran at 0.88-1.07x; a start for every 16th entry was faster in 20,000 entries. With fixed-size sorted entries and the texts in a separate area, opening a mapped index only checks its header.
Seen in ScyllaDB: c0ee997614 2020-06-16 Used the offset table at the end of the inner index for a binary search. Before, the index was scanned from its start, with cost in processor time and disk reads that grew with the partition. • Also seen in Go (golang-046): 7510e597de 2022-07-06 Changes the index of a module so that opening it no longer fills tables with all packages; look-ups use a binary search in the mapped file, and texts now start with their length instead of ending with a zero byte.

### scylladb-010 — Build a filter again if its size estimate was wrong
Lens: algorithms · Source: ScyllaDB
Principle: A Bloom filter is sized before the number of keys is known. When the file is complete, compare the size with the right one and build the filter again if they are far apart.
Why it is faster: A filter that is much too small lets nearly all lookups through, and each costs a disk read for the whole life of the file. One that is too large wastes memory. Building it again takes one pass over the keys, once.
Applies elsewhere: Web / backend: Size a filter for a batch whose length is unknown. • Native / systems: Rebuild a hash table when loading has ended. • Audio / DSP / graphics: Rebuild a lookup table when its real range is known. • Embedded: Shrink a table in RAM after its content is final.
Watch out: The keys or their hashes must still be available at the end. For a moment both filters are in memory. Set the limits so that small errors do not cause a rebuild. Measured for this catalogue on a Ryzen 9 7900X: an estimate wrong by 10 made the build 0.46-0.60x as fast, and one 1.5 times too small stays wrong (48.6-50.4 false hits in 1,000, not 7.88-9.14)
Seen in ScyllaDB: 21e463b108 2024-06-24 Built such filters again with the real number of partitions before the file is closed. • 642f9a1966 2024-04-17 For files written by repair, estimated the partitions with a tenth of the total as a start, to save the memory of filters that are too large.

### scylladb-012 — Put the result of a large merge at the level that fits its size
Lens: algorithms · Source: ScyllaDB
Principle: In a tiered layout each level has a size. Compute the level from the size of the result, not from the levels of the inputs.
Why it is faster: If the result lands on a level that is too small for it, the next automatic merges move it down piece by piece, which writes all of it again. The right level is some divisions away.
Applies elsewhere: Web / backend: Load a large import directly to the lowest level. • Native / systems: Put a large block directly in the pool for its size. • Audio / DSP / graphics: Store a rendered result at the right level of a mip chain. • Embedded: Choose the right tier of memory for a large table at once.
Watch out: The target level must have no overlapping data, or it must take part in the merge. A result that is just at a limit needs a clear rule. Compute with the size of the output, which can be much smaller than the inputs. Measured for this catalogue on a Ryzen 9 7900X: when the inputs came from a deeper level, the fitting level caused more writes (3.44-32.8 files a new file against 2.67-28.6) and saved 0.00-0.50 levels a read
Seen in ScyllaDB: 736c96cc6f 2022-04-28 Chose the ideal level for the output of a major compaction. It had used the highest level of the inputs. The message says that this saves needless work afterwards.

### scylladb-014 — After a few wins in a row, compare the winner with the runner-up only
Lens: algorithms · Source: ScyllaDB · Also: Lucene
Principle: In a merge of several sorted inputs, runs of items often come from the same one. After some wins keep that input out of the heap and compare it with the top of the heap alone.
Why it is faster: A heap needs several compares for each item to take out the smallest and put the next one in. With a favourite it is one compare for each item of a run. Waiting for a few wins avoids the extra moves when inputs alternate.
Applies elsewhere: Web / backend: Merge sorted pages of several shards. • Native / systems: Merge sorted runs in an external sort. • Audio / DSP / graphics: Merge event lists of many tracks. • Embedded: Merge logs of several devices by time.
Watch out: Decide who wins for equal keys, or the order of equal items changes. When the favourite ends, it must not return to the heap. With inputs that alternate strictly the mode never starts and costs a counter. Measured for this catalogue on a Ryzen 9 7900X: with mixed rows it ran at 0.79-1.10x of a plain heap; if rows further on can be read, whole batches from the winner gave 1.28-12.8x in runs
Seen in ScyllaDB: 2b4ca0c562 2019-10-30 Added this mode to the reader that combines files. It begins after three fragments from the same reader and ends at the first loss or at the end of a partition. • Also seen in Lucene (lucene-045): 21735161dc 2016-11-22 If the segments turn out to follow each other in the sort order, no merge by rows is done. • aaab028266 2023-01-12 The merge of sorted segments compares the next document with the smallest one in the queue before it touches the queue.

### scylladb-015 — Limit the rate of each key with a small table and a random test
Lens: algorithms · Source: ScyllaDB
Principle: Count recent requests per key in a table of fixed size and let the counts decay. Over the limit, reject with a probability that leaves on average the allowed rate.
Why it is faster: Memory and time for each request are constant, however many keys there are. Only frequent keys can go over the limit, and those stay in the table while rare ones make room. The random test needs no state for each time window.
Applies elsewhere: Web / backend: Protect a service from one very busy customer. • Native / systems: Limit log messages from the same source. • Audio / DSP / graphics: Limit retriggers of the same event. • Embedded: Limit messages of a faulty sensor on a bus.
Watch out: The rate is met only on average; for exact quotas use exact counters. Short bursts under the threshold pass. If the table is full, letting requests through is the safe choice. All copies of a request should use the same random number. Measured for this catalogue on a Ryzen 9 7900X: one refill time for each key in an equally small table was faster with two million keys (4.5-5.5x against 3.5-4.3x over lists of times) and rejects nothing by chance; the random test pays when copies must agree
Seen in ScyllaDB: 0fe8b55427 2022-06-22 Added the limiter to the replicas: a fixed table of a little more than 1 MB per shard, counts that decay over time, and rejection with a probability that keeps the accepted requests at the limit on average. • a55d7ad46d 2022-06-22 The design document for it: the coordinator draws the random number and sends it along, so that replicas with similar counts decide alike.

### scylladb-024 — Reuse a recent result and return the time for which it holds
Lens: amortization · Source: ScyllaDB
Principle: If many callers ask for the same expensive action, answer with the last result as long as it is young, and say up to which time it holds. The callers then use that time and stay correct.
Why it is faster: Requests come from many machines and many tasks, but one execution serves all of them. As the reuse is on the side that does the work, all callers profit, and no caller has to trust an assumption about freshness.
Applies elsewhere: Web / backend: Answer "synchronise now" requests with the time of the last run. • Native / systems: Share one disk flush between many writers of old data. • Audio / DSP / graphics: Return a snapshot with its position in the song. • Embedded: Return a sensor value with the time of its measurement.
Watch out: The time must be taken before the action starts, since later data may not be covered. A caller that needs newer data must be able to force a run. In a group, use the smallest time that any member returned. Measured for this catalogue on a Ryzen 9 7900X: with a request every 60 s it still ran 185 flushes for 200 requests; without the time in the answer, callers rely on data that is not flushed
Seen in ScyllaDB: b3b3e880d3 2024-10-30 Reused the flush of hints and batch log on each node for repairs and returned its real time, which repair then uses as its own. In the test with 20 repairs the time fell from 40.0 to 1.25 seconds.

### scylladb-027 — Apply decay to a counter when it is used
Lens: amortization · Source: ScyllaDB
Principle: Store with each counter the number of the time window in which it was last brought up to date. When it is touched, shift it by the number of windows that have passed.
Why it is faster: Halving all counters at once is a long pause over the whole table. The lazy way touches only entries that are in use and a few more per tick. The window number needs few bits if every entry is visited before the number repeats.
Applies elsewhere: Web / backend: Decay popularity scores of articles. • Native / systems: Age entries of a cache policy. • Audio / DSP / graphics: Let peak meters fall over time. • Embedded: Age error counts of many devices.
Watch out: The background walk must pass all entries before the window number repeats, or an old entry looks new. A shift by the word width or more is undefined, so test for it. Reading a counter must apply the decay too. Measured for this catalogue on a Ryzen 9 7900X: it shortens the pause, not the total: additions ran at 0.37-0.86x of the speed with a timer, at 0.51-1.05x with window numbers in their own array
Seen in ScyllaDB: 0fe8b55427 2022-06-22 Did this in the table of the rate limiter: each entry holds a small window number, and a timer refreshes a few entries at a time so that no number is seen a second time. The message says that all operations take constant time, the timer included.

### scylladb-030 — Keep the hash of a value and hash the hashes
Lens: caching · Source: ScyllaDB
Principle: A digest over many values can be made from one stored hash for each value. A value that does not change between two digests need not be read again.
Why it is faster: The first digest pays for hashing the bytes; later ones combine one number per value. That helps most when a popular row is read again and again and only its digest is wanted. It costs a few bytes for each value and a rule to clear them.
Applies elsewhere: Web / backend: Build an entity tag for a list from stored tags of its items. • Native / systems: Hash directory trees from stored file hashes. • Audio / DSP / graphics: Find changed blocks of a texture or sample library. • Embedded: Compare configuration tables of two devices.
Watch out: All parties that compare digests must use the same way, so a running cluster needs a switch-over. Clear the stored hash in the same step that changes the value. Use the length or the position in the mix, so that moved values change the digest. Measured for this catalogue on a Ryzen 9 7900X: if all values change before each read it ran at 0.84-1.52x of hashing all bytes; for whole rows that stay, one digest was faster (26.5-3310x against 2.79-437x)
Seen in ScyllaDB: 99a3e3aa76 2018-02-01 Added storage to a row for the hash of each cell, outside the cell itself so that comparing cells did not change. • ec5b7fb553 2018-02-01 Computed the cell hashes when a read asks for a digest, so that they stay with the row for later reads.

### scylladb-031 — Cache single rows and mark where rows may be missing
Lens: caching · Source: ScyllaDB
Principle: Cache a sorted set in pieces, and store with each entry whether everything between it and its neighbour is present too. Then a part of the set can be cached and evicted, and the cache can still answer that a row does not exist.
Why it is faster: If a group can only be cached as a whole, one popular row keeps a million others in memory, and evicting the group frees them all at once with a long pause. With gap marks eviction removes single cold rows, and range scans go to the disk only for real gaps.
Applies elsewhere: Web / backend: Cache pages of a sorted list from an API and know which parts are complete. • Native / systems: Cache directory listings or key ranges of a remote store. • Audio / DSP / graphics: Cache parts of a long waveform overview. • Embedded: Keep the parts of a remote parameter table that are in use.
Watch out: Each insertion and each eviction must set the marks correctly; a mark that is wrongly set hides data. Use an end marker so that the last gap has an owner. The marks are per entry, so entries need a little more memory. Measured for this catalogue on a Ryzen 9 7900X: for groups of 5 rows it needed 0.68 requests a read, plain single rows 0.59; without range reads, an entry for each absent row did as well
Seen in ScyllaDB: 9b011bff18 2016-06-23 Added a flag to the entries of the row cache that says that nothing lies between two of them on disk. Scans set it, and removing the neighbour clears it, so later range reads skip the disk. • 381bf02f55 2018-03-06 Evicted single rows where whole partitions had been evicted before.

### scylladb-036 — Do not fill the cache with expired data
Lens: caching · Source: ScyllaDB
Principle: Check whether an entry is still alive before it goes into the cache. Dead entries are never an answer, but they take room and must be skipped on each read.
Why it is faster: Expired rows push out rows that are asked for, and each later read has to step over them. Dropping them once, on the way in, removes that cost from all later reads.
Applies elsewhere: Web / backend: Skip expired sessions when a cache is warmed. • Native / systems: Skip invisible row versions when pages are read. • Audio / DSP / graphics: Leave ended notes out of a playback queue. • Embedded: Leave outdated readings out of a RAM table.
Watch out: A dead entry may still hide an older live one in another place; then it must not simply vanish. If the cache also states that nothing lies between two entries, that statement must stay true. Clocks of different machines can differ. Measured for this catalogue on a Ryzen 9 7900X: the gaps must be marked as empty: without that every range with an expired row went to the disk (1.00 requests, not 0.73); with 10% expired it saved little
Seen in ScyllaDB: ce96b472d3 2023-01-25 Changed the filter in front of the row cache to remove all expired rows, because reads became slow when many expired deletion markers were in the cache.

### scylladb-038 — Keep the reader open between two pages of a result
Lens: caching · Source: ScyllaDB
Principle: At the end of a page put the open reader aside under an identifier. The next request for that query takes it and goes on; if it is gone, open a new one at the stored position.
Why it is faster: A new reader searches files, reads indexes and decodes a first block only to get back to the place where the last page ended. The parked one stands there already. As it is only a shortcut, it can be closed at any time.
Applies elsewhere: Web / backend: Keep a database cursor between two pages of a list. • Native / systems: Keep a directory handle or decompressor between calls. • Audio / DSP / graphics: Keep a decoder at the end of the last block. • Embedded: Keep a file open between two parts of a transfer.
Watch out: Parked readers hold memory and keep old files alive, so limit their number and age. The next page may be asked from another machine. The position must be compared, since a client may repeat a page. Measured for this catalogue on a Ryzen 9 7900X: with pages of 5,000 rows it gained 1.01-1.11x, and results of one page ran at 0.91-0.99x; a parked reader of 16 files held 16664 bytes
Seen in ScyllaDB: bbfe17437e 2018-03-13 Added the cache of query readers. Each is taken out when it is used and is dropped after a time limit. • 212b2dabc4 2018-03-13 Closed parked readers, the oldest first, when new reads need their permits.

### scylladb-047 — Write into a scratch buffer to learn the length
Lens: cpu-microopt · Source: ScyllaDB
Principle: If a record begins with its length, do not compute the length in a pass of its own. Write the record to a reused buffer, then write the length and the bytes.
Why it is faster: A pass for the size walks the same fields and takes the same branches as the writer. A copy of some hundred bytes that are in the cache is much cheaper. The two passes can also never disagree.
Applies elsewhere: Web / backend: Write length-prefixed messages. • Native / systems: Write debug or unwind sections. • Audio / DSP / graphics: Write chunks of a sound or image file. • Embedded: Write framed packets to a serial port.
Watch out: For very large records the copy is visible; reserve the place of the length and fill it in later if the output allows it. The buffer should keep its memory between records. If the length field has a variable size, the scratch buffer solves that as well. Measured for this catalogue on a Ryzen 9 7900X: 64 KB texts ran at 0.53-0.56x of adding up the sizes first; a reserved place for a fixed-size length was always better (1.02-2.66x), so use the buffer when written output cannot change
Seen in ScyllaDB: 0a9f5b563a 2018-11-21 Wrote each row into a temporary buffer once in place of walking it twice, first for its size and then to write it. The message reports about 10% more flush throughput for small partitions.

### scylladb-049 — Compare the rough sizes of two numbers before you bring them to one scale
Lens: cpu-microopt · Source: ScyllaDB
Principle: Two decimal numbers with different scales can often be ordered from their sign and their number of bits. Do the exact comparison, which needs large multiplications, only when the rough sizes are too close.
Why it is faster: The exact way multiplies a big integer by a power of ten, so its cost and its memory grow with the difference in scale. The position of the highest bit costs a few instructions and gives the logarithm within a known error. The trade-off is one more test for values of like size.
Applies elsewhere: Web / backend: Compare amounts with different numbers of decimal places in a sort without making strings or big integers. • Native / systems: Order fractions or rationals by their exponents first. • Audio / DSP / graphics: Compare levels in decibels before computing exact energies. • Embedded: Reject far-away sensor values with exponents before a software multiplication.
Watch out: The logarithms are rounded, so the test needs a margin; for a scale of thousands of millions the rounding error of a 64-bit float is already near 0.0000005. The formula and the margin in the example are for illustration and differ from those of the project. Equal values with different scales must reach the exact comparison. Measured for this catalogue on a Ryzen 9 7900X: for values of like or equal size it ran at 0.83-1.26x; scaling only the side with the smaller scale gave 1.12-1.98x there, so do both
Seen in ScyllaDB: b6a9c79af3 2024-12-03 Added early returns to the comparison of decimals: for equal scales, for different signs, for zero, and for values whose sizes, estimated from the number of bits, are far apart. The message says that comparing extreme values used huge amounts of memory and could make a node unresponsive when the type is part of a key.

### scylladb-051 — Compare identifiers as two whole numbers after reordering the bytes
Lens: cpu-microopt · Source: ScyllaDB
Principle: If the sort order of a 16-byte value is defined over its bytes in an odd sequence, rearrange the bytes with shifts so that one integer comparison gives the same order.
Why it is faster: Two loads, some shifts and at most two compares replace up to sixteen byte loads and branches. The order of signed bytes becomes an unsigned word order when the top bit of each byte is flipped, which is one XOR.
Applies elsewhere: Web / backend: Sort time-based identifiers by creation time in memory. • Native / systems: Compare network addresses or version tuples packed in one word. • Audio / DSP / graphics: Order events by a packed bar, beat and tick number. • Embedded: Compare packed dates from a clock chip.
Watch out: Load the bytes with the highest one first, or swap them, else the integer order is not the byte order. Keep odd legacy rules, such as signed bytes, exactly as they are when data on disk is sorted by them. Measured for this catalogue on a Ryzen 9 7900X: it lost with random times (0.81-0.96x), gained when the times were equal (1.22-1.29x), in a sort (1.42-1.75x) and in a search in 1,000 (1.11-1.15x), and tied in a search in a million; if the format is free, store the bytes in sort order
Seen in ScyllaDB: 0af3758aff 2021-01-21 Wrote new comparisons for time-based identifiers that work on 64-bit integers and keep the old order. The message refers to a micro benchmark with a speed-up of 2 to 4 times.

### scylladb-053 — Take the part number from the top bits of a uniform key
Lens: cpu-microopt · Source: ScyllaDB
Principle: When the key space is divided in a power of two of equal parts, the number of the part is the top bits of the key.
Why it is faster: A shift replaces a search over the limits of the parts, needs no table and cannot miss the cache. It works because the keys are hashed and so spread evenly.
Applies elsewhere: Web / backend: Choose a shard from the top bits of a hash. • Native / systems: Choose a partition in a radix join or sort. • Audio / DSP / graphics: Choose a tile from the top bits of a coordinate. • Embedded: Choose a flash bank from address bits.
Watch out: Signed keys must be moved to an unsigned range first. With one part the shift would be as wide as the word, which is undefined in many languages. A key that is not hashed gives very uneven parts.
Seen in ScyllaDB: fceb5f8cf6 2023-04-24 Introduced tables that are divided in tablets, with a power of two as their number. The tablet of a token is computed from its top bits.

### scylladb-057 — OR all bytes together and test the result once
Lens: simd · Source: ScyllaDB · Also: Apache Arrow, CPython
Principle: To check that no byte has a certain bit, OR the data word by word and look at the bit at the end. This fits when nearly all inputs pass.
Why it is faster: There is no branch per byte, and a word covers eight bytes. Two independent OR chains let the processor run two loads and two ORs in the same cycle. The trade-off: an input that fails early is still read to its end, and a very short one gains nothing.
Applies elsewhere: Web / backend: Check that a header or an identifier is plain ASCII before you take a faster path. • Native / systems: Find out whether any flag is set in a large array of status bytes. • Audio / DSP / graphics: Test a block of samples for any value over a power-of-two limit. • Embedded: Check a buffer for the erased state by AND over words.
Watch out: If the position of the first bad byte is needed, search for it only after the test has failed. For very long inputs test once per block of some KiB, so that bad data is refused early. Measured for this catalogue on a Ryzen 9 7900X: for 1 to 16 bytes it ran at 0.84-1.04x unless the last words overlap (1.22-1.70x); 64-byte tests with exits won at 129 bytes. The same test chooses the width of an element: any limit of the form 2^n - 1 works.
Seen in ScyllaDB: 422987ab04 2018-12-24 Replaced a byte by byte test of ASCII text with an OR over eight-byte words in two streams. The table in the message shows 3,377 to 15,110 MB/s for 129 bytes and 1,691 to 1,635 MB/s for 9 bytes. • Also seen in Apache Arrow (arrow-067): d7dc0212a2 2020-05-24 Added an ASCII check that ORs blocks of 32 bytes. For large ASCII input on x86 the message shows 4997 ns before and 2363 ns after, for tiny input 2.39 ns before and 6.36 ns after. • Also seen in CPython (cpython-108): dd4e2f0153 2011-10-13 The search for the largest character of a string got loops per width and, for one byte, a test of whole words. • ff042f1377 2026-11-09 Replaced the comparisons by an OR over 16 words with one test per block, for all three widths. • 60eca2df18 2026-11-14 The search for the first byte that is not ASCII combines eight words per branch: 1.53 times faster for 4096 bytes, 1.09 times for 200 bytes. The existing loop then finds the exact place. • a7c5099797 2026-11-22 When strings are joined, the widths of all parts are combined with OR, and one test tells if all are equal.

### scylladb-067 — Store only what can differ, and rebuild the rest
Lens: memory-layout · Source: ScyllaDB
Principle: A general type often has a field that is the same for every entry of a certain table. Store the part that differs and rebuild the general value when it is read.
Why it is faster: A tag of one byte next to a 64-bit value costs eight bytes because of alignment. In a table that is in memory for each file this is a visible part, and the rebuild is a constant in a register.
Applies elsewhere: Web / backend: Keep plain identifiers in a column and add the type when reading. • Native / systems: Store offsets in place of tagged pointers. • Audio / DSP / graphics: Store note numbers in place of full event objects. • Embedded: Leave constant fields out of the records in flash.
Watch out: Check the assumption when the entry is made, not when it is read. If a second kind is ever needed, the format must change. Look also for fields that a later change has left behind.
Seen in ScyllaDB: 01466be7b9 2023-04-10 Stored the bare 64-bit token in the summary entries, since all of them are real keys and the kind is always the same. In the example the entries take 1,417,216 bytes and had taken 1,771,520. • 6b5cd9ac7b 2023-04-10 Stopped writing the token a second time into the memory pool of the summary, where it was no longer read. In the example the footprint fell from 756,004 to 624,932 bytes.

### scylladb-071 — Drop old entries before you move data out of full blocks
Lens: allocation · Source: ScyllaDB
Principle: Memory can be freed by moving live objects together or by dropping cached ones. While the emptiest block is still nearly full, dropping is cheaper; move objects only out of blocks with enough holes.
Why it is faster: To gain one free block from blocks that are 85% full, about seven blocks must be emptied and six rewritten. If entries are dropped in the order in which they were written, whole blocks become empty by themselves and nothing has to be moved.
Applies elsewhere: Web / backend: Manage a cache in log-structured memory. • Native / systems: Choose between compaction and expiry in a storage engine. • Audio / DSP / graphics: Manage a cache of decoded audio blocks. • Embedded: Collect garbage in a flash log with droppable records.
Watch out: Data that cannot be loaded again must never be dropped. If too much is evicted, the hit rate falls and the cost moves to the disk. Choose the limit from the cost of a miss and of a move. Measured for this catalogue on a Ryzen 9 7900X: each lower limit cost hits: at 85% misses rose from 39.6 to 40.2%, at 50% to 42.3%; with even use, dropping the emptiest block whole did better
Seen in ScyllaDB: 20f4c9bf23 2017-04-21 Stopped eviction as soon as the emptiest segment was under the limit, and no longer when the whole region was. The message lists reclaim times with one of 144 ms before the change. • 3775a9ecec 2018-05-15 Preferred eviction to compaction more strongly. At a fill of 85% seven segments must be compacted for one free segment. In an appending workload two objects had to be moved for each new one before the change.

### scylladb-072 — Fill a reserve first, then run with clean-up switched off
Lens: allocation · Source: ScyllaDB
Principle: If cleaning memory moves objects, do it before a piece of work starts. Run the work from a reserve with clean-up switched off, and repeat it with a larger reserve if it runs out.
Why it is faster: Inside the work no address can change, so nothing needs to be looked up again after an allocation. The reserve adapts to the largest need, so repeats become rare. Filling it costs more than switching clean-up off, so the two are kept apart.
Applies elsewhere: Web / backend: Run a transaction with a pre-allocated undo log and grow it on failure. • Native / systems: Run a parser on an arena and repeat it with a larger one. • Audio / DSP / graphics: Prepare all buffers before entering a real-time callback. • Embedded: Run a critical section only when its pool has been filled.
Watch out: The work must have no effect when it fails, since it is run again. Keep it short, because memory pressure is ignored during that time. Let the reserve shrink again after a peak. Measured for this catalogue on a Ryzen 9 7900X: against a lookup only after the generation changed it gained little (0.91-1.32x), and could lose (0.85-1.24x) when one update in 100 outgrew the reserve
Seen in ScyllaDB: d825ae37bf 2018-01-30 Split the section into a part that fills the reserve and one that runs with reclaiming disabled, so that a loop pays for the reserve once and can enter the inner part many times. • ae660eeec4 2021-05-02 Lowered the smallest reserve from 10 segments to 1, because most requests need a few hundred bytes. The example in the message evicts 128 objects where it had evicted about 50,000.

### scylladb-090 — Start another reader only when all present ones wait
Lens: scheduling · Source: ScyllaDB
Principle: Admit a new unit of work only if every active one is blocked on something other than the processor.
Why it is faster: On one core more units that want to compute do not finish more work; they only hold more memory for a longer time. While all wait for the disk, another one uses time that would be lost. The number adapts by itself to the mix of cached and uncached reads.
Applies elsewhere: Web / backend: Admit requests in a server with one event loop. • Native / systems: Set the number of build or import jobs. • Audio / DSP / graphics: Set the number of loaders next to playback. • Embedded: Start another task only when others wait for hardware.
Watch out: Always let at least one go on, or nothing starts. Work must report truly when it blocks and when it continues. Some work must bypass the test, such as reads that are needed to end another one. Measured for this catalogue on a Ryzen 9 7900X: if the disk is the limit, it keeps admitting: 197-198 reads held memory where 4 were as fast; elsewhere a fixed 16 finished at the same time
Seen in ScyllaDB: 1b7eea0f52 2021-07-14 Changed the admission of reads: besides free memory it needs all present reads to be blocked. Admission also happens before the cache is read, no longer only before the disk.

### scylladb-098 — Split large files in runs and free inputs during the merge
Lens: io · Source: ScyllaDB
Principle: Write a sorted file as a sequence of parts that do not overlap. A merge can then delete each input part as soon as all of it is in finished output parts.
Why it is faster: With single files the inputs stay until the end, so a merge needs as much free space as it reads. With parts it needs room for a few of them. Readers can also use finished parts early.
Applies elsewhere: Web / backend: Rewrite a large table in chunks. • Native / systems: Sort files larger than half of the free disk. • Audio / DSP / graphics: Convert a long recording in segments. • Embedded: Move a log to a new format sector by sector.
Watch out: A crash in the middle leaves a mixture: old data must not come back because its deletion marker went first. Make an output part durable before you delete an input. Do not delete parts that a reader still has open. Measured for this catalogue on a Ryzen 9 7900X: inputs that are still one file each saved nothing, and parts of 10% held 13.1-13.8% extra instead of 1.43% with parts of 1%
Seen in ScyllaDB: 4f68cb34a6 2018-11-24 Introduced the run: files with a common identifier that do not overlap and are handled as one. • 91260cf91b 2019-10-12 Repaired the early release of inputs. Parts of two inputs overlapped in a chain, so none could be deleted; deletion markers are now kept in extra temporary files until the merge is complete.

### scylladb-100 — Send fewer reads to machines with a cold cache
Lens: networking · Source: ScyllaDB
Principle: Choose among copies in proportion to 1 / (1 - hit rate), so that all have the same number of cache misses. One random number is enough to choose several different copies with the right probabilities.
Why it is faster: After a restart a machine misses nearly always, and with equal shares it slows down each request that includes it. Its share now starts small and grows as its cache fills. Systematic sampling needs one random number and one pass over the probabilities.
Applies elsewhere: Web / backend: Warm up new cache servers behind a load balancer. • Native / systems: Distribute jobs over workers with different warm caches. • Audio / DSP / graphics: Send render jobs to machines that have the assets loaded. • Embedded: Prefer the gateway that has the wanted data in RAM.
Watch out: No probability may be larger than 1 / k when k copies are chosen. Hit rates come late, so change shares slowly. A machine that gets no requests never warms up: keep a minimum share. The way of limiting in the example is a simple one and not that of the project. Measured for this catalogue on a Ryzen 9 7900X: with like hit rates it changed nothing; the less loaded of two gave nearly the same latency, and even shares warmed the cold server sooner (8.19-8.36 s, not 31.3-37.8)
Seen in ScyllaDB: 991ec4a16c 2017-06-13 Collected the average hit rate of each table over all shards from time to time. • 87094849fa 2017-06-13 Chose the replicas of a read by these rates if the feature is enabled, with some preference for the local node. The code picks k different replicas with one random number. • b6b4df9a47 2021-06-17 Limited the hit rate in the formula to 0.95. Between 99.9% and 99.8% the old formula sent twice the requests to one node although misses hardly mattered there.

### scylladb-105 — Compare hashes of small ranges and send only missing rows
Lens: networking · Source: ScyllaDB
Principle: To bring two copies in line, both read the same small range into memory and compare one combined hash. Only if it differs do they compare the hashes of single rows and exchange those that are missing.
Why it is faster: The data is read once for both the comparison and the transfer. When the copies agree, a few bytes per range are sent. When they differ, one hash per row and the rows themselves are sent, not the whole range.
Applies elsewhere: Web / backend: Synchronise a local store with a server. • Native / systems: Synchronise directories by blocks. • Audio / DSP / graphics: Synchronise projects or sample libraries. • Embedded: Update a table in a device over a slow link.
Watch out: Both sides must cut the range at the same key. An XOR of hashes cancels equal pairs, so each row may occur once only. Short hashes can collide: with a 64-bit hash that is rare but not impossible. Measured for this catalogue on a Ryzen 9 7900X: if all rows of 50 bytes differ it sent 58 bytes a row instead of 50; with differences in groups of 100, whole ranges of 100 rows sent as little
Seen in ScyllaDB: c96fc1d585 2018-12-25 The merge that introduced repair on the level of rows. With 0.1% of the rows different, the time fell from 211 to 44 minutes, and the bytes sent from 162 to 1.15 GiB. With no difference it fell from 43 to 24 minutes.

### scylladb-107 — Read a variable-length number with one wide load
Lens: compression · Source: ScyllaDB
Principle: When the first byte tells how many bytes follow, load eight bytes at once and shift away those that do not belong to the number. The buffer must have eight readable bytes after the first one.
Why it is faster: One load and two shifts replace a loop with a load and a hard-to-predict end for each number. Shifts on registers cost much less than further loads. Near the end of the buffer the plain loop is still needed.
Applies elsewhere: Web / backend: Decode length prefixes of a binary protocol from a receive buffer. • Native / systems: Read compact integers from an index or a column file. • Audio / DSP / graphics: Read packed event times of a MIDI-like stream. • Embedded: Decode small counters from a log in memory-mapped flash.
Watch out: Never read past the end of the buffer: test the remaining length first. A shift by the full width of the word is undefined in many languages, so the case of no further bytes needs its own path. Mind the byte order of the load. Measured for this catalogue on a Ryzen 9 7900X: of the gain, part is the format: against a loop over seven-bit groups it read one-byte and mostly small numbers at only 0.75-1.49x
Seen in ScyllaDB: 552fc0c6b9 2019-03-14 Changed the decoder to read eight bytes at a time and to shift out the unneeded part instead of a byte loop. The merge of the series gives 14.4 ns before and 4.14 ns after for each number.

### scylladb-108 — Write the usual short number and its padding with one store
Lens: compression · Source: ScyllaDB
Principle: When a number nearly always fits in two bytes and is followed by padding, compute both bytes with a few bit operations and write them together with the zero padding in one wide store.
Why it is faster: The general encoder is a loop over the bytes of the gap. For small values the whole gap is a constant pattern plus twelve bits, so it can be made in a register. Each allocation writes such a header, so the few instructions count.
Applies elsewhere: Web / backend: Write small length prefixes of a message format. • Native / systems: Write object headers in a custom allocator. • Audio / DSP / graphics: Write short run lengths in an encoder for images. • Embedded: Write small field tags into a telemetry packet.
Watch out: The store touches eight bytes, so the gap must be at least that long, and nothing that must survive may stand there. The general path must remain for larger values and shorter gaps, and both must give the same bytes. Measured for this catalogue on a Ryzen 9 7900X: a loop for zeros beyond eight bytes gave only 1.12-1.38x, a second wide store 3.48-8.36x; bit deposit reached 8.74-9.83x there
Seen in ScyllaDB: 1782b0c6b9 2021-06-16 Added the short encoder: values that fit in two encoded bytes are computed with masks and written with 64-bit stores into the gap in front of the object. • 8d0780fb92 2021-06-16 Used it when an object is allocated, where the value and the size of the gap are known to fit. The general encoder stayed for freeing, where values can be larger.
