# NumPy — technique cards (7)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### numpy-NNN " numpy.md

### numpy-003 — Compute the bin of a value directly and correct it by at most one
Lens: algorithms · Source: NumPy
Principle: With bins of equal width the bin number is (value - low) * count / width. Rounding can put values at an edge into the neighbour, so compare with the true edges and move by one if needed.
Why it is faster: The calculation is constant work per value, whereas sorting or a binary search takes a number of comparisons that grows with the logarithm and mispredicts branches. Two comparisons restore the exact result.
Applies elsewhere: Web / backend: Assign latencies to linear buckets without searching. • Native / systems: Use logarithmic buckets by taking the exponent bits first. • Audio / DSP / graphics: Find the table cell of a uniformly sampled curve and the pixel of a tile grid this way. • Embedded: Use fixed-point arithmetic with one multiplication and a shift.
Watch out: It works only for equal widths, or after a transformation that makes them equal. A single correction step is enough only while the bins are much wider than the rounding error. Values outside the range and NaN must be removed first. Measured for this catalogue on a Ryzen 9 7900X: with 10 bins and nearly all values in one bin it tied with halving, 0.84x to 1.06x; for values on the edges, correcting without jumps was faster in most cases
Seen in NumPy: 34b582aada 2015-07-21 histogram with equal bins computes the indexes and counts them, in place of sorting each block and searching the edges. It keeps the blocks of 65536 values; a comment says that working in blocks is twice as fast for 10^8 values and needs a third of the memory. • 65279ff854 2016-05-24 Added the correction by one against the real edges, since the index can be off when a value lies within about one rounding unit of an edge.

### numpy-007 — Cut off what is already in place before merging two sorted runs
Lens: algorithms · Source: NumPy
Principle: Before two neighbouring sorted runs are merged, find where the first element of the second run belongs in the first, and where the last element of the first run belongs in the second. Everything outside is in its final place. Merge only the middle.
Why it is faster: Two searches with a logarithmic number of comparisons can save copying and comparing most of the data when the input is partly ordered. The buffer has to hold only the smaller of the two remaining pieces.
Applies elsewhere: Web / backend: Append a sorted batch to a sorted list by testing the border first. • Native / systems: Skip compaction of files whose key ranges do not overlap. • Audio / DSP / graphics: Merge event lists of two time blocks that touch only at the border. • Embedded: Keeps the temporary buffer small when new log entries are nearly in order.
Watch out: To keep the order of equal elements, the first search must go behind equal ones and the second in front of them. With randomly mixed runs, the two searches are wasted, though cheap. The snippet uses plain binary searches. Measured for this catalogue on a Ryzen 9 7900X: on randomly mixed runs it only tied with copying the shorter run whole, 0.83x to 1.10x; only runs with a small overlap gained, 3.2x to 3.6x
Seen in NumPy: 19952f4ad0 2018-11-12 The timsort for numbers searches both places by doubling steps and binary search before it merges, and copies the smaller remaining side to the buffer.

### numpy-008 — Invert a permutation by writing, not by sorting it
Lens: algorithms · Source: NumPy
Principle: If order[i] says which old element comes to place i, then the place of each old element is found by one loop that writes rank[order[i]] = i. A second sort to get back to the old order is not needed.
Why it is faster: The loop is linear and has no comparisons. Sorting the permutation again costs n log n with unpredictable branches.
Applies elsewhere: Web / backend: Compute ranks of search results from the sorted order. • Native / systems: Restore the original order after a batch was sorted for locality. • Audio / DSP / graphics: Map sorted voices or draw calls back to their slots. • Embedded: Works in one pass with one index array in RAM.
Watch out: The writes jump through memory, so very large permutations miss the cache on almost every step. The input must be a true permutation; with duplicates some places stay unset.
Seen in NumPy: a85c17727f 2014-08-27 unique with the inverse mapping replaced its second sort by such an assignment. • 704dcc00cd 2015-01-25 The sort-based membership test did the same to bring its answers back to the original order.

### numpy-011 — Choose a few items from many without writing out the whole list
Lens: algorithms · Source: NumPy
Principle: To draw k different numbers out of n, a shuffled list of all n numbers is needed only if k is close to n. For small k use the method of Floyd: go through the last k numbers, draw one up to the current number, and take the current number itself if the drawn one was taken before.
Why it is faster: Work and memory depend on k instead of n. The method needs exactly k draws and never has to try again.
Applies elsewhere: Web / backend: Pick 10 winners or test records out of millions of identifiers. • Native / systems: Shuffle only the first k places of an existing array when k is moderate. • Audio / DSP / graphics: Choose random grains or particles out of a large pool. • Embedded: Keep the taken numbers in a small sorted array if k is tiny.
Watch out: The set method alone gives a random selection but not a random order, so the final shuffle is needed if order counts. For large k the hash set is slower than the list. Changing the limit changes the sequence for a seed. Measured for this catalogue on a Ryzen 9 7900X: shuffling only the end of a full list was faster for 3 of 100 and from 2% chosen (0.23x to 0.84x); from half chosen one bit per number won
Seen in NumPy: b2f9bea1aa 2019-04-13 choice without replacement in the new generator class uses this set method for small samples and otherwise shuffles only the end of the list; the message speaks of a large improvement for small sizes. • fdbd9c1ace 2019-07-05 Gave the shuffle of the end of the list a typed loop for 64-bit integers that runs without the interpreter lock. The current source uses the set method for populations up to 10,000 and for samples of at most a fiftieth of larger ones, a twentieth if the order is free.

### numpy-022 — Remember the borders found by one selection for the next one
Lens: caching · Source: NumPy
Principle: After a selection, each pivot is in its final place and divides the array into independent ranges. When several positions are wanted, store these places and start each further search in the smallest range around its position.
Why it is faster: The first query pays for the full passes. The two middle elements of an even-sized median, or neighbouring percentiles, lie in the same small range, so the next queries hardly touch the rest.
Applies elsewhere: Web / backend: Answer several percentiles of one batch in one go. • Native / systems: Keep the piece boundaries of an incrementally sorted column between queries. • Audio / DSP / graphics: Compute the quartiles and the median of a level histogram from one working copy. • Embedded: Take lower and upper trimming limits of a sample window from one pass.
Watch out: The stored places are valid only as long as nobody changes the array. With many positions, sorting once is simpler and faster. The list of places needs a limit; forgetting some is harmless for correctness if the ranges stay valid. Measured for this catalogue on a Ryzen 9 7900X: from 200,000 values, bounds from a sample were 2.3x to 10x faster; with 10 quantiles of 100 values it ran at 0.31x to 0.53x of one full sort
Seen in NumPy: 9c4c1c432b 2013-05-18 The selection stores its pivots on a small stack of fixed size, and calls with several positions reuse them; the message names the even-sized median and interpolated percentiles as cases that profit.

### numpy-024 — Store a resolved result under the original request as well
Lens: caching · Source: NumPy
Principle: Finding the function for a call can take several steps: the exact types are not found, the arguments are converted to a common type, and the search runs again. Save the final answer also under the types that were asked for, not only under the converted ones.
Why it is faster: The next call with the same types then needs one lookup. Otherwise the cache does hold the answer, but only at the end of the slow way that has to be walked each time.
Applies elsewhere: Web / backend: Cache a redirect target or a resolved route under the address that was requested. • Native / systems: Store the result of overload or symbol lookup at the call site. • Audio / DSP / graphics: Cache the converter chain for a pair of formats under that pair. • Embedded: Resolve a configuration name once and keep the handle.
Watch out: Every change in the rules must clear all derived entries, which are now spread over more keys. Limit the size if requests can take any form. Store failures only on purpose. Measured for this catalogue on a Ryzen 9 7900X: with an empty cache it ran at 0.48x to 0.90x, and without mixed types it gained nothing; a table of all type pairs was 1.7x to 6.4x faster
Seen in NumPy: c07469eaf4 2021-06-21 Added a small hash table for this dispatch, which compares its keys, the type objects, by address only. • 0353fef122 2021-12-04 Results found after a type promotion are also stored under the original types; the message speaks of large slowdowns before, with integer array plus float array as its example. • 279da819df 2026-07-15 The chosen inner loop is kept on the method object and no longer looked up per call; its release note says roughly 10 % faster for scalars and small arrays.

### numpy-055 — Compare signed with unsigned integers by a sign test, not through floats
Lens: cpu-microopt · Source: NumPy
Principle: There is no larger integer type that holds both 64-bit signed and unsigned values, so mixed comparisons are often done in floating point. Ask first whether the signed value is negative; if not, both numbers can be compared as unsigned.
Why it is faster: The conversion to floating point costs an instruction per operand, more for unsigned values on some processors, and needs conversion buffers in array code. The sign test is one comparison, and the result is exact as well.
Applies elsewhere: Web / backend: Compare a signed offset with an unsigned length without converting to double. • Native / systems: Use the safe comparison functions of the standard library, which do exactly this. • Audio / DSP / graphics: Compare signed sample positions with unsigned buffer sizes this way. • Embedded: Avoids software floating point on cores without a floating-point unit.
Watch out: Results change for values beyond 2^53, where the float comparison was wrong; code that relied on it will notice. The opposite direction, unsigned less than signed, needs its own form: s >= 0 and u < as_unsigned(s). Measured for this catalogue on a Ryzen 9 7900X: the form with a short-circuit "or" ran at 0.21x to 1.04x of floats for random signs; joining both tests without a jump gave 0.95x to 1.42x
Seen in NumPy: ec8d5db302 2023-05-04 Comparisons between signed and unsigned integers got loops of their own instead of being promoted to float. The message expects the mix of 64-bit types to be faster because no cast is needed, and smaller types that need a cast in either case to be somewhat slower.
