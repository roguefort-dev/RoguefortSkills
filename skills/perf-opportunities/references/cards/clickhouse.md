# ClickHouse — technique cards (56)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### clickhouse-NNN " clickhouse.md

### clickhouse-002 — Presize before inserting one hash table into another in slot order
Lens: algorithms · Source: ClickHouse · Also: QuestDB
Principle: Walking table B in slot order and inserting into A sends keys to A in increasing hash order. If A must grow on the way, the keys crowd at the insertion front and chains get very long. Estimate how many keys of B are new from a small sample and grow A first.
Why it is faster: With the same hash function, neighbouring slots of B map to neighbouring slots of A, so growth happens at the worst moment, when one part of A is dense and the rest empty. Checking 256 keys gives a good estimate of the final size without assuming that nothing overlaps.
Applies elsewhere: Web / backend: Combining per-worker sets of ids. • Native / systems: Set union in compilers and linkers; any open-addressing table filled from another one. • Embedded: Merging two Robin Hood tables in fixed memory.
Watch out: A different seed per table avoids the clustering too, but then hashes cannot be reused. The first cells of B are a fair sample only because hash order is random with respect to the keys. If the target cannot grow first, take blocks of the source in a scattered order; this breaks the clusters too.
Seen in ClickHouse: 4ad5968c3b 2026-10-23 `HashSet::merge` samples up to 256 cells of the right side and resizes the left table to the expected size before inserting. The changelog reports that merging large `uniqExact` states became several times faster. • Also seen in QuestDB (questdb-070): 5cc1777f0e 2026-11-26 Partial group maps are merged block by block, with the block position multiplied by a 64-bit golden-ratio constant and masked by the block count.
Where it doesn't help: for joining a small and a 100 times larger table: adding the smaller table to the larger one was 32-550x as fast, if the larger one may become the result • for tables of one size that are at most half full: it tied from 100,000 keys, 1.00-1.13x, and with 1,000 keys it ran at 0.63-0.88x • for a plain copy of a whole table: see the path `copy-of-a-whole-hash-table`; copying its memory gave 5.86-44.9x over inserting into a growing table, the right size first 1.59-5.74x

### clickhouse-003 — Merge partial counts only until no unseen group can reach the top k
Lens: algorithms · Source: ClickHouse
Principle: Each thread holds partial counts per group. Visit the entries of every table from the largest down. For each new group fetch its full total from all tables. Stop when the k-th best total is at least the sum of the current heads, because no unseen group can exceed that sum.
Why it is faster: With skewed data the largest groups appear near the front of every list, so only a few hundred of millions of groups are merged. The bound holds because a group not seen yet has at most the current head value in each table.
Applies elsewhere: Web / backend: Top pages or top customers over sharded counters; ask each shard for its head only. • Native / systems: Merging per-thread profiles for a top-functions view. • Audio / DSP / graphics: Strongest partials across several analysis bands.
Watch out: Needs non-negative parts, or a bound per table that really holds. With flat distributions the bound falls slowly and the full merge is faster; ClickHouse requires a minimum number of cells per wanted row.
Seen in ClickHouse: 0285ce0165 2026-08-24 A related step keeps only the best `n` groups of each two-level bucket before materializing keys. • 485ffc0158 2026-10-21 Implements the threshold merge after Fagin for `GROUP BY ... ORDER BY aggregate LIMIT n`. It applies to aggregates with a bound for the merged value: `count`, sums of unsigned integers with saturating arithmetic, `uniqExact`, `min` and `max`. Signed and floating-point sums do not qualify.
Where it doesn't help: when all groups have about the same count: a full merge ran 1.69-3.70x faster, and still 1.96-2.70x if the search gives up after a fiftieth of the entries

### clickhouse-004 — Use the join's own direct-index table as the filter on the other input
Lens: algorithms · Source: ClickHouse
Principle: A pre-filter built from the join keys usually is a separate set or Bloom filter. When the join table is a plain array indexed by the key, it already answers "does this key exist" exactly, so publish it instead of building a second structure.
Why it is faster: No second pass over the build keys, no hashing on the probe side, no false positives. A range check plus one array read per row can be written without branches.
Applies elsewhere: Web / backend: Test ids against the loaded map itself, not a Bloom filter beside it. • Native / systems: Dense entity ids in games and simulations: a presence bitmap doubles as filter. • Embedded: A 64-Kbit bitmap answers membership for every 16-bit address exactly.
Watch out: The probe value must fit the build type before the narrowing, or a large value wraps onto an existing key. The table has to be complete before the filter is published.
Seen in ClickHouse: cedf04e1f4 2026-06-11 Publishes the hash join's `FixedHashMap` as the runtime filter of the probe side in place of the `Set` or Bloom filter; the range check and the null mask run in branch-free loops. • 5b561b4da2 2026-11-18 For 8-bit and 16-bit keys, replaces the Bloom filter with a bitset over every value of the type, at most 8 KiB, when there are too many keys for the exact set.
Where it doesn't help: unless only few rows probe a very large join table: see the path `prefilter-rows-by-join-keys`; a separate bitmap was 1.1-2.8x faster, building it included

### clickhouse-006 — Filter by row numbers when few survive and by mask when many do
Lens: algorithms · Source: ClickHouse · Also: Apache Arrow
Principle: A selection can be applied by copying listed rows or by scanning a mask. Choose by the share of rows kept, about one in eight, and copy consecutive kept rows as one range when the ranges are long enough.
Why it is faster: Listing rows costs time per surviving row, scanning costs time per input row, and one range copy moves many elements for the price of one call. The three cross over at different densities.
Applies elsewhere: Web / backend: Client-side table filters over typed arrays. • Native / systems: Compaction in garbage collectors and storage engines. • Audio / DSP / graphics: Copying dirty tiles: list them when few, scan the bitmap when many.
Watch out: Measure per element type: moving a wide nested value by index costs more than moving an integer, so the threshold differs. With many columns under one filter, unpack it once; the number of rows then also gives the exact size of every output.
Seen in ClickHouse: 8ca3c7be3a 2021-10-09 In the mask path for fixed-size strings, a 16-row group whose mask is all ones is copied whole; other groups visit only their set bits. • 663771cc68 2026-11-27 A sparse `PREWHERE` filter that keeps fewer than one row in eight is applied by index. For arrays, runs of consecutive rows are copied as one range from about eight elements per range. • Also seen in Apache Arrow (arrow-009): 648c739f46 2020-12-02 Table filtering first converts each chunk of the filter to indices. The message reports 1.22 s before and 59.3 ms after for a table of about 100 columns, close to the 59.2 ms of a record batch that already worked this way. • d0f3b5f3c7 2020-06-17 Introduced the fast conversion from filter to indices and used it for record batches.
Where it doesn't help: when the list of kept rows is already at hand: always copying by the list was never slower than choosing • when 2 to 8 columns of small values share one filter: making the list paid off up to nearly one half of the rows kept, not one eighth

### clickhouse-009 — Keep merge inputs in a sorted array when comparing is expensive
Lens: algorithms · Source: ClickHouse
Principle: In a k-way merge the front cursor advances and must be reinserted. In a sorted array of pointers this takes one comparison if it stays first, or a binary search and a shift. Use it when a comparison costs more than moving pointers.
Why it is faster: A heap needs up to two comparisons per level, the binary search only one. Shifting a few dozen pointers is one small memory move. For plain integers the heap wins, as the moves then dominate.
Applies elsewhere: Web / backend: Merging paginated sources with a string or locale comparison. • Native / systems: Timer queues with few entries; log-structured merges with composite keys. • Audio / DSP / graphics: Event merging of a few dozen tracks by time and priority.
Watch out: Decide by the real comparator, not by its type: a generic cursor over a single integer column is cheap and stays with the heap.
Seen in ClickHouse: c220c3f9c2 2026-09-07 Adds the sorted array of cursors for multi-column and collated keys, 7 to 8% faster on 64-way merges, and keeps the heap for single-column keys and for very many cursors. A sorted array is a valid heap, so the switch is free.

### clickhouse-010 — Take as many rows as stay ahead of the runner-up
Lens: algorithms · Source: ClickHouse · Also: VictoriaMetrics, Vectorscan, Git
Principle: In a k-way merge, find how many rows of the front input precede the second input's current row, and copy them as one range. Test the input's last row first: if that also precedes, the whole remaining input is one batch.
Why it is faster: Copies become ranges and the queue is touched once per batch, not once per row. Inputs that do not overlap, as is common with data that arrives in time order, need a single comparison each.
Applies elsewhere: Web / backend: Merging pages of time-ordered events from several shards. • Native / systems: Merge phase of external sorts, list merges in version-control tools. • Audio / DSP / graphics: Merging sorted note events of tracks that play one after another.
Watch out: On interleaved keys batches have length one and the detection is overhead, so allow switching it off. Decide on ties so that the merge stays stable. In a heap merge, a second entry from the same source needs no duplicate test, and the last source left needs no heap.
Seen in ClickHouse: cb018348cf 2022-06-20 Adds a batch variant of the sorting queue that yields a cursor and a count, used for `ORDER BY`, merges and window functions. • c220c3f9c2 2026-09-07 Detects the whole cursor as one batch in O(1) comparisons, skips runs of duplicate keys, and turns run detection on only after sampling shows runs of useful density. • Also seen in VictoriaMetrics (victoriametrics-002): 743ff84863 2022-07-09 The query-side merge of sample blocks finds the end of the run by binary search, after testing the last time stamp, and appends the run in one copy. • 980338861f 2024-01-23 The merge of index blocks tests the last item of a block first and leaves out the comparison inside its loop when that item is not greater than the next head. • Also seen in Vectorscan (vectorscan-113): 904e436f11 2015-10-20 Present in the import (src/rose/catchup.c, findSecondPlace): the leading engine runs up to the smaller location of heap entries 1 and 2. • Also seen in Git (git-015): a96e9a20f3 2024-02-12 Compares the records themselves instead of first formatting both keys into buffers: 180.7 to 162.1 ms for a walk over one million names. • 5730a9dccf 2024-02-12 Leaves out the comparison if the next record comes from the same table: 162.6 to 156.8 ms. • aad8ad6fe1 2024-03-04 Moves a source forward only when the next item is requested, which helps single lookups; about 1%, and a basis for the next step. • f8c1a8e2e1 2024-03-04 Bypasses the queue when only one table is left: 135.4 to 126.3 ms.

### clickhouse-011 — Remember where each key prefix's run ends
Lens: algorithms · Source: ClickHouse
Principle: For data sorted by several columns, search the end of the run of column one, then of column two inside it, and so on. Keep each result: the next group mostly lies inside the same outer run, so only the inner columns are searched again.
Why it is faster: The leading column has the longest runs. Searching its end for every small group repeats the same galloping search over the same values thousands of times.
Applies elsewhere: Web / backend: Grouped rendering of rows sorted by (customer, date). • Native / systems: Iterating a sorted composite index, trie construction from sorted keys. • Audio / DSP / graphics: State-sorted draw lists: pass, material and mesh runs.
Watch out: The remembered end is valid only while the scan moves forward inside the same block.
Seen in ClickHouse: 9f7b790ba0 2026-06-25 Searches run ends with a linear probe followed by vector comparison, and on dictionary indexes instead of values. Floating-point values are excluded, because two different entries can compare equal. • 83c1e5c749 2026-10-08 `SortedKeyRuns` remembers the last run found for each key prefix. The changelog states about 3.5 times faster for the query of the issue; a single key column keeps the stateless inlined search, which was faster there.

### clickhouse-013 — Let the last radix pass write the final form
Lens: algorithms · Source: ClickHouse
Principle: Least-significant-digit radix sort moves records back and forth between two buffers. Let the last pass undo the key transformation and write only what the caller wants, such as the row number, straight to the destination.
Why it is faster: An odd number of passes otherwise needs a full copy back, and a separate loop reads all records again to extract the index and restore the keys. Both disappear.
Applies elsewhere: Web / backend: Typed-array radix sort that returns a permutation. • Native / systems: Suffix array construction, bucketed partitioning in joins. • Audio / DSP / graphics: Sorting draw keys and emitting only draw indices. • Embedded: Avoids the third buffer.
Watch out: Prefetch distances and unrolling depend on the processor. Pick the variant at run time and measure on each family. Let the first pass read the key column directly too. Measured for this catalogue on a Ryzen 9 7900X: writing row numbers in the last pass gained 1.00-1.15x with digits of 8 bits and 0.89-1.10x with 11 bits; a first pass that reads the key column gained another 1.01-1.13x and 0.98-1.11x.
Seen in ClickHouse: 34eb533842 2020-05-23 Removes redundant data moves by writing directly to the destination on the last pass. • 9386d32847 2025-09-04 Unrolls the scatter loop for vector code, and prefetches in software only on Intel processors, where measurements showed a gain; on AMD x86 and ARM it did not help or slowed the sort.
Where it doesn't help: for a large gain: with row numbers it brought at most 1.15x, at any size from 1,000 to 10 million rows

### clickhouse-015 — Accept a whole index range once it cannot fail the filter
Lens: algorithms · Source: ClickHouse · Also: DataFusion, Lucene
Principle: While searching a tree or sparse index by recursive splitting, evaluate two answers per range: "can be true" and "can be false". Discard if it cannot be true, and accept it unsplit if it cannot be false.
Why it is faster: Without the second answer a query that selects a large consecutive piece descends to every single block of it. With it, only the ranges at the edges are split.
Applies elsewhere: Web / backend: Permission trees: an allowed folder needs no checks below it. • Native / systems: Bounding volume queries: a node fully inside is reported whole. • Audio / DSP / graphics: Fully visible subtrees skip further frustum tests.
Watch out: "Can be false" must be conservative: when unknown, say yes. NULLs often make a range that looks complete contain rows that fail.
Seen in ClickHouse: 937f841054 2026-05-30 Generic exclusion search no longer splits ranges that are always true. The fix of the mask merge matters: "can be false" of a union is the OR of its parts. • e57415595b 2026-07-08 Adds a step limit: the largest remaining ranges are split first, and what is left is read whole. • Also seen in DataFusion (datafusion-076): 3f501f4b9e 2026-05-15 Row groups that are known to match fully skip the row filter and page pruning in the Parquet scan. • 1fd29c9391 2026-06-20 The page index is not loaded if the statistics of the row groups already settle all of them. • 3ace5a0ede 2026-08-25 The decoder turns the row filter off for runs of such row groups and on again after them. • f427fb788f 2026-09-30 Bloom filters are not read for them either. • Also seen in Lucene (lucene-009): 0311e20f81 2015-06-03 A block tree over latitude and longitude answers box and polygon queries. It uses recursive splits, with ids in blocks on disk and split values in memory.

### clickhouse-016 — Do not index terms that match a large part of the data
Lens: algorithms · Source: ClickHouse · Also: CPython
Principle: A posting list that names most rows does not help to skip anything. Stop collecting for a term beyond a limit, mark it as "everywhere", and fall back to scanning for it.
Why it is faster: The most frequent terms hold most of the index volume while answering no query faster than a scan. Dropping them makes the index smaller and faster to build and read.
Applies elsewhere: Web / backend: Stop words in client-side search. • Native / systems: Skip symbols that occur in every file in a code index. • Audio / DSP / graphics: No spatial index entry for objects that cover the whole scene.
Watch out: The marker must be distinct from "not found". Combined conditions should use the rarer term and check the frequent one on the remaining rows. When comparing two texts, use the left-out lines only to extend matches that rarer lines have found.
Seen in ClickHouse: 96a82df75a 2023-10-17 Tokens with more than `max_rows_in_postings_list` matches are not stored; this replaced a density setting that users found hard to understand. • Also seen in CPython (cpython-027): 81b9251d59 2002-04-29 The comparison of sequences ignores elements that make up more than 1 % of a sequence with at least 200 elements. The message speaks of an enormous gain for sequences with many repeated elements and calls the rule experimental.

### clickhouse-017 — Run the expensive merge only where key ranges overlap
Lens: algorithms · Source: ClickHouse
Principle: Before deduplicating or merging sorted files, sweep over the start and end keys of their ranges. Stretches covered by one file only can be copied through; only overlapping stretches need the merge.
Why it is faster: The merge compares rows and works in one stream, while plain reading is parallel and vectorized. In data that arrives by time, most ranges do not overlap.
Applies elsewhere: Web / backend: Merging edit ranges: only conflicting regions need the slow path. • Native / systems: Compaction that moves files without rewriting them. • Audio / DSP / graphics: Cross-fade only where clips overlap; copy the rest.
Watch out: A range must be proved free of duplicates within its own file as well; versions of one key in the same file still need the merge.
Seen in ClickHouse: 1b6c5f6a98 2023-12-28 `FINAL` extracts non-intersecting mark ranges with a sweep over range starts and ends. The changelog says speed is then almost the same as without `FINAL` when few keys are duplicated. • 65ac905032 2024-01-14 For the rest, a vertical `FINAL` records only the positions of surviving rows, in a cache-friendlier way than copying them.

### clickhouse-021 — Return repeated rows as an index column over the original data
Lens: laziness · Source: ClickHouse · Also: Velox
Principle: A join or an expansion that repeats rows can output the original column plus an array of row numbers. Later steps read through the index, compute once per original row, or copy only at the end.
Why it is faster: Wide strings and nested values are not copied for every repetition. Filters and limits further on work on small integers, and many copied rows would have been thrown away.
Applies elsewhere: Web / backend: Send a parent record once and refer to it by id in child rows. • Native / systems: Instanced geometry, flyweight objects. • Audio / DSP / graphics: Repeat a tile or sample by reference in the display or play list.
Watch out: Bad when few rows remain but the base is large: the whole base stays in memory and `expensive` runs for unused rows. Compact the base when the index covers little of it.
Seen in ClickHouse: 8cb04b3438 2025-10-28 Introduces `ColumnReplicated`, an index over a nested column whose index type grows from 8 to 64 bits as needed, for join and array-join output; filtering first drops unused rows from the indexed data. • Also seen in Velox (velox-112): 7773f764e7 2024-06-01 Merge join wraps its input batches with index arrays instead of copying into new buffers; the right side is copied only if an output batch spans several right batches. The message reports about 10 times faster code and about 4 times in a real pipeline. • 5c55c637a8 2024-08-13 Cross joins with a single build batch wrap both sides in the same way; the message says this also avoids output batches that are too small. A first version was taken back and this is the one that was landed again.

### clickhouse-022 — Do not search for unmatched entries when every entry matched
Lens: laziness · Source: ClickHouse
Principle: Outer joins, diffs and mark-and-sweep all end with a walk over everything to find entries that were never touched. Check the compact flag array first and skip the walk when no flag is clear.
Why it is faster: The flags are dense and can be tested many at a time, while the walk goes through the hash table and every stored row. In key relationships that always match, the walk finds nothing.
Applies elsewhere: Web / backend: Synchronising two lists: skip the delete pass when all old ids were seen. • Native / systems: Sweep phases per block: skip blocks whose mark bits are all set. • Embedded: Checking which sensors did not report within a cycle.
Watch out: Rows whose keys can never match, such as NULLs, are not in the flags and must be counted separately.
Seen in ClickHouse: d741c98608 2026-10-10 `RIGHT` and `FULL` hash joins skip the walk when every key was used. The changelog gives the walk's share for 50 million keys: about 10% of query time for `hash` and 15% for `parallel_hash`.

### clickhouse-034 — Index a dense cache by the combined dictionary positions of several keys
Lens: caching · Source: ClickHouse
Principle: When every key column is dictionary-coded and the product of the dictionary sizes is small, the tuple of positions is itself a small integer. Use it to index an array of already found group states, and build and hash the real key only the first time.
Why it is faster: Two or three small integer multiplications and one array load replace serializing, hashing and comparing strings for every repeated tuple. The hash table still holds the real keys, so merging and output do not change.
Applies elsewhere: Web / backend: Authorization checks by (role, action, resource type). • Native / systems: Dispatch on (type, type) pairs in interpreters and collision systems. • Audio / DSP / graphics: Blend-state or material pairs mapped to a pipeline object. • Embedded: Table by (state, event) in place of a chain of comparisons.
Watch out: Dictionary positions change from block to block, so clear the cache with the dictionary. For a block with fewer rows than the array has entries the clearing costs more than it saves.
Seen in ClickHouse: c5ac2f75d6 2026-10-07 Adds `lc_cache` to serialized aggregation: an array of state pointers indexed by the linearized `LowCardinality` positions, enabled when all keys are non-nullable dictionary columns and the product is at most 65,536.
Where it doesn't help: when a block has only few rows for each combination of keys: see the path `group-by-two-dictionary-columns`; hashing the pair of global dictionary numbers gave 3-11x over joined text keys, this 0.94-1.8x • when the number of different texts is bounded over all blocks: see the path `group-by-two-dictionary-columns`; an array indexed by global numbers gave 7.8-40x over joined text keys and was best nearly everywhere

### clickhouse-036 — Cache per filter which data blocks contained no match
Lens: caching · Source: ClickHouse
Principle: While scanning with a filter, record one bit per block: "no row matched". The next query with the same filter skips these blocks. The key is the hash of the condition plus the identity of the immutable data part.
Why it is faster: The result needs one bit per few thousand rows, far less than caching rows, and serves every query that uses the condition, whatever it selects. Immutable parts need no invalidation.
Applies elsewhere: Web / backend: Remember per filter which pages of an append-only log had no hits. • Native / systems: Build systems: files in which a pattern is known not to occur, by content hash. • Audio / DSP / graphics: Skip silent clips or empty tiles found in an earlier pass.
Watch out: The condition must be deterministic and hashed completely, including settings that change its meaning. Row-level security and deleted-row masks belong in the key.
Seen in ClickHouse: 0066dbb895 2025-03-03 Adds the query condition cache: a bit vector of marks per condition and part. • 1f992922c7 2025-09-17 Can leave out predicates that match most blocks, and avoids exclusive locks when the bits already have the wanted value. • 68cd40cf31 2026-10-08 Extends it to the moving threshold of `ORDER BY ... LIMIT n` reads, keyed by the parameters of the sort.

### clickhouse-037 — Cache the result of a rounded, wider condition when the clock is involved
Lens: caching · Source: ClickHouse
Principle: A condition such as `time >= now - 10 days` changes its constant every second. Derive a weaker one with the constant rounded down to a grid, cache what that one excludes, and still evaluate the exact condition on the rows.
Why it is faster: All queries within one grid step share an entry. Blocks excluded by the wider condition are excluded by the exact one too, so skipping them is safe.
Applies elsewhere: Web / backend: Dashboard queries over "the last 24 hours": align the cached window to minutes. • Native / systems: Memoization with quantized keys and an exact final test. • Audio / DSP / graphics: Cache geometry for a slightly larger view and clip exactly.
Watch out: Round towards the weaker side: down for lower bounds, up for upper bounds. Rounding the result itself would be wrong; only the skipping may use the grid.
Seen in ClickHouse: ce8b083de0 2026-10-13 Derives deterministic conditions from ones with the current time; the grid step is chosen from fixed steps in proportion to the distance from now, so that the key changes roughly once per the same fraction of the window. An upper bound such as `time < now()` is not reused by later queries.

### clickhouse-040 — Cache what the exception unwinder decodes for each address
Lens: caching · Source: ClickHouse
Principle: Throwing walks the stack and decodes compressed tables for every return address. Keep a cache from address to decoded rule, including the landing pads where execution resumes.
Why it is faster: Programs that skip bad records by exception throw from the same few places hundreds of thousands of times, and decode the same table entries each time.
Applies elsewhere: Native / systems: Profilers and sampling stack walkers. • Web / backend: Source-map lookups for repeated errors. • Audio / DSP / graphics: Profilers in game engines that resolve the same return addresses in every frame.
Watch out: Unloading a library or freeing generated code invalidates entries. Concurrent readers must never see a half-written entry; use sequence numbers. Not throwing at all is still faster.
Seen in ClickHouse: ae97027438 2026-12-03 Caches the unwind rules of landing pads in the bundled unwinding library. The changelog gives about 14% less CPU time for a query that skips 200,000 malformed CSV rows.

### clickhouse-041 — Compare the field that differed last time first
Lens: branching-fast-paths · Source: ClickHouse
Principle: When you only need to know whether two records differ, the order of the fields is free. Start with the field that decided the previous comparison.
Why it is faster: In sorted data the leading fields are equal for long stretches and the last ones change on every row. The previous deciding field therefore settles most comparisons at the first step.
Applies elsewhere: Web / backend: Change detection between two versions of a record or a props object. • Native / systems: Comparing cache keys or struct states in incremental builds. • Audio / DSP / graphics: Render-state comparison: the texture changes more often than the shader.
Watch out: Works for equality only, never for ordering. The test must have no side effects or errors that depend on the order of the fields.
Seen in ClickHouse: b0d854940a 2024-12-29 The merging algorithms for sorted parts remember `prev_unequal_column` and test it first when checking whether the next row starts a new group.
Where it doesn't help: when the compared columns are numbers: comparing a whole column at a time was 1.2-42x faster • when about 50 neighbouring rows are equal: it ran at 0.6-0.9x of comparing the fields in their plain order

### clickhouse-049 — Prove time zone properties once and use plain arithmetic
Lens: cpu-microopt · Source: ClickHouse
Principle: When the time zone is loaded, find out whether its offset ever changes in the supported range, and whether it changes only by whole hours. If so, compute hours, minutes and day shifts by division instead of a lookup.
Why it is faster: The table lookup is a cache miss and prevents vectorization. UTC and many other zones have a fixed offset, so the arithmetic path covers a large part of real use.
Applies elsewhere: Web / backend: Format timestamps in UTC without a date library. • Native / systems: Calendar code in log and telemetry pipelines. • Embedded: Devices that only know a fixed offset.
Watch out: The table must cover days before the epoch west of Greenwich. Subtraction by a negated delta overflows for the smallest integer, which the commit had to handle.
Seen in ClickHouse: dcb40fa74c 2026-07-21 `addDays` and `addWeeks` add seconds directly in zones with a fixed offset, if both ends lie inside the table's range. • 6f50bc9e68 2026-09-06 `toHour` and `toMinute` use arithmetic in zones whose offset does not change after 1970, or keeps a constant minute of the hour.
Where it doesn't help: with 64-bit division in a build without AVX-512: it gained only 1.14-1.27x; 32-bit arithmetic, where the times fit, gave 4.2-4.7x • for the hour in a zone with summer time: it gained nothing, 1.0x

### clickhouse-050 — Check overflow against bounds computed before the loop
Lens: cpu-microopt · Source: ClickHouse · Also: FLAC
Principle: To scale values with saturation, compute the largest and smallest input that still fit. Inside the loop compare with these bounds and multiply. When the input type cannot overflow at all, only multiply.
Why it is faster: Overflow detection by division costs a division per value, and helper functions for the general case do not vectorize. Two comparisons and one multiplication do.
Applies elsewhere: Web / backend: Fixed-point money conversion with a range check on input. • Native / systems: Unit conversion of timestamps, decimal rescaling. • Audio / DSP / graphics: Gain with saturation on integer samples. • Embedded: Replaces a slow division on small cores.
Watch out: Limits are not symmetric in two's complement, so derive both bounds. Round the lower bound towards zero.
Seen in ClickHouse: 18b700fc24 2026-12-13 Conversion of dates and times to sub-second types uses a plain multiplication if the range of the source type allows it, and precomputed bounds otherwise. The changelog gives 1.3 to 4.4 times faster. • Also seen in FLAC (flac-049): 1bec35e337 2022-04-04 Made the decoder reject residuals that do not fit in 32 bits: the block reader computes the largest allowed unary part from the parameter once and compares the unary parts with it in its main loop. Parameter 0 and the slow path at the end of the buffered data are not checked.

### clickhouse-051 — Multiply wide integers with two-limb halves
Lens: cpu-microopt · Source: ClickHouse
Principle: For a fixed size of 256 bits write the product out with 128-bit partial products, and leave out all parts above the result. Let division test first whether both operands fit in one limb.
Why it is faster: Generic loops over 32-bit or 64-bit limbs do carry handling for each pair and compute parts that are cut off. Real values in wide columns are mostly small, so the narrow path is taken often.
Applies elsewhere: Web / backend: Split BigInt work into Number paths when values are small. • Native / systems: Elliptic-curve and decimal arithmetic. • Embedded: Use the 32 by 32 to 64-bit multiply instruction explicitly.
Watch out: Signed operands work unchanged only because the result is cut to the operand size; a widening product needs sign handling. Measured for this catalogue on a Ryzen 9 7900X: 3.6x over 32-bit limbs in a plain build and level with them with AVX-512, where the compiler works on several numbers at once; 0.78-1.07x over a loop of 64-bit limbs with 128-bit products.
Seen in ClickHouse: 4fd1db73a1 2020-09-29 Special case for 256-bit multiplication with 128-bit halves, in place of the shift-and-add loop. • 9556805354 2026-11-04 Inlines division into the signed operators, so that operands which fit in 64 bits stay in registers and use one native division.

### clickhouse-054 — Place the functions that run at start next to each other
Lens: compiler-build · Source: ClickHouse · Also: .NET, Bun
Principle: Trace which functions run between process start and the first result, and give the linker this order. Regenerate the trace as part of the release build.
Why it is faster: Code is loaded in pages. If the few thousand start-up functions are spread over a large binary, each brings in a page of cold code from disk; side by side they fill a small part of it.
Applies elsewhere: Web / backend: Critical modules in the first chunk of a bundle. • Native / systems: Browsers, editors and command-line tools with large binaries. • Embedded: Place boot code in one flash region that is copied to RAM.
Watch out: Only cold starts gain; with a warm page cache little changes. An order file goes stale with the code, and a failed trace must not leave an old one that looks up to date. Order functions by traces of several scenarios, because an order from one trace helps the untraced scenarios less. Store the length of this run in the file and request it with one read-ahead call before the first use. Measured for this catalogue on a Ryzen 9 7900X: counted model, mean of 100 random programs: a start touched 3.1x fewer pages in the use that was traced and as many as before in the others; with traces of all four uses 2.8x fewer in each, and 3.8x with the rarely used parts apart as well (lmdb-028)
Seen in ClickHouse: 31b127b16e 2026-10-14 Keeps the start-up section prefix when linking: 2,843 static initializers move from 2,695 pages spread over 449 MiB to 362 pages in 1.9 MiB. • 5083a73a05 2026-12-12 Traces the start-up symbol order from the binary during the release link. The changelog says a cold start reads less than half as much of the executable. • Also seen in .NET (dotnet-191): fdd9b9fc81 2020-05-19 In images that combine several modules, the compiler sorts ordinary methods by module first, and generic ones close to others for the same types. A JSON web benchmark went from 237,827 to 270,306 requests per second, with a working set smaller by about 10 MB. • Also seen in Bun (bun-081): adc354d998 2026-08-25 compiled programs put the bytecode of all modules loaded at start in one run and ask for it before the script engine starts. The message measures a 24 MB run on macOS: about 1,500 disk reads and 36 ms by page faults, about 5 ms by one request. • 4227e466c4 2026-09-24 adds order files: a recorded run lists which functions and strings are read, and the next build places them together. It is an option of the build.

### clickhouse-055 — Pack relative relocations and export no symbols from an executable
Lens: compiler-build · Source: ClickHouse
Principle: A position-independent program patches every stored pointer at start. Store these patches in the packed relative format, and do not export symbols that no plugin needs.
Why it is faster: An ordinary entry takes 24 bytes, while packed ones use about a bit each for neighbouring pointers. Exported symbols have to be read by the dynamic linker on every launch.
Applies elsewhere: Native / systems: Any large C++ or Rust executable with many tables of pointers. • Web / backend: Tree shaking with explicit exports. • Embedded: Garbage-collected sections in firmware.
Watch out: Stack traces that use the dynamic symbol table lose names, so read debug symbols instead. Folding identical functions gives them one address, which breaks code that compares function pointers.
Seen in ClickHouse: 4eae2d8517 2026-03-26 Puts functions and data into their own sections, drops unused ones and folds identical code, for a smaller binary. • 2891b16ce4 2026-06-18 Stops exporting dynamic symbols on macOS; the changelog gives about three times faster start. • 0ad0b0ca07 2026-10-22 Links the static binary with packed relocations: about 1.4 million entries shrink from 34 MB to 254 KB.

### clickhouse-057 — Compare a block with itself shifted by one to find runs, then look up once per run
Lens: simd · Source: ClickHouse · Also: VictoriaMetrics
Principle: Compare the keys of a 64-row window with their right neighbours in vector lanes and pack the results into one word: each set bit ends a run. Do one table lookup per set bit and add the run length. Leave this path when a window has too many runs.
Why it is faster: Sorted or clustered data repeats its key, and a lookup costs far more than a vector comparison. The bit loop has no unpredictable branch per row. The cut-off keeps random data close to the plain loop.
Applies elsewhere: Web / backend: Log aggregation where consecutive lines share tenant or service. • Native / systems: Run-length encoding, deduplicating sorted id lists. • Audio / DSP / graphics: Merging equal neighbouring pixels or tiles into one draw call.
Watch out: Compare the bits the table compares. NULL slots with leftover values, or floats with two zeros, make bit equality differ from key equality. The shifted load reads one key past the window, so a full 32-row vector version needs key[i + 32] to be readable.
Seen in ClickHouse: b9728f2d25 2026-12-05 In the frozen loop of the adaptive aggregator a row is compared with the previous one before hashing; string keys keep the plain loop because the comparison did not pay there. • 2fc6242df9 2026-12-07 Counts runs of equal 4- or 8-byte keys in windows of 64 rows for `GROUP BY` with a lone `count()`. A window with more than 48 runs is counted row by row; measurements showed that switching back and forth costs more, so more than 40 runs end the path for the rest of the range. The changelog gives 3 times faster for `GROUP BY CounterID` over 100 million rows, 1.26 times for `RegionID`. • Also seen in VictoriaMetrics (victoriametrics-027): d3442b40b2 2020-07-21 Added a bulk insert for the id set. It had a fast path for batches in which all ids share their high bits. • eb103e1527 2021-03-15 Replaced the all-or-nothing test by cutting the batch into runs at both levels of the set, which helps large sorted batches.
Where it doesn't help: for keys without runs, evenly spread or skewed: it only tied with a lookup for each row, 0.93-1.05x • for runs of about 100 rows among 1,000 different keys: see the path `count-per-hashed-key`; remembering the last key was up to 1.14x faster • for adding ids to a set in no particular order: adding them one by one ran 1.10-1.33x faster

### clickhouse-058 — Assemble a compound key with one byte shuffle per column
Lens: simd · Source: ClickHouse
Principle: Several narrow key columns form one 128-bit key. Precompute for each column a byte-shuffle mask that moves its value to its final offset and clears the rest, then load, shuffle and OR.
Why it is faster: The general way copies one, two, four or eight bytes per column through a switch on the width. A shuffle does the same in one instruction whatever the width, so the row loop has no branches and no variable-size copies.
Applies elsewhere: Web / backend: Composite cache keys from ids of mixed width in WebAssembly SIMD. • Native / systems: Packing vertex or network headers from separate arrays. • Audio / DSP / graphics: Pixel format conversion with a constant swizzle.
Watch out: Each load reads 16 bytes, so every column needs at least 15 readable bytes after its last value. ClickHouse guarantees this by padding its arrays.
Seen in ClickHouse: c7ab86b8c3 2021-02-15 `HashMethodKeysFixed` computes an SSSE3 shuffle mask per key column, used when all keys fit in 128 bits and none is nullable or dictionary-coded.
Where it doesn't help: when all rows are packed in order: writing 1,024 rows column by column with fixed widths was 1.0-2.1x faster • for rows picked at random out of about a million, or for 8 columns of 2 bytes: writing column by column was as fast or up to 1.52x faster • for grouping by columns that hold few different values: see the path `groups-by-two-small-keys`; a direct array over the key ranges was as fast or up to 2.56x faster

### clickhouse-060 — Gather the summaries of many blocks into columns before testing them
Lens: simd · Source: ClickHouse
Principle: A min-max index can be tested block by block or all at once. Read the summaries of all candidate blocks into arrays, and evaluate the condition over the arrays with the ordinary vectorized code.
Why it is faster: Interpreting the condition for one block costs the set-up of the evaluator each time, mostly for a single row. In bulk the set-up is paid once and the comparison is a tight loop.
Applies elsewhere: Web / backend: Test a page of cached summaries with one typed-array loop. • Native / systems: Structure-of-arrays bounding boxes. • Audio / DSP / graphics: Batch frustum culling of all objects against six planes.
Watch out: Reading all summaries may load index blocks that the block-by-block way would have skipped after a coarser index. Run the coarse one first.
Seen in ClickHouse: a19a058575 2025-04-13 Adds bulk filtering to secondary indexes; the commit titles speak of much faster min-max and other indexes, without a number. • 473c1b82e2 2025-08-15 Applies cheap min-max indexes first, then the others by growing file size, so that costly ones see fewer blocks.

### clickhouse-064 — Store a one-word state in the table slot that would hold its pointer
Lens: memory-layout · Source: ClickHouse
Principle: Generic grouping stores a pointer to an allocated state per key. When the state fits in the pointer's own space, as a counter does, keep it there and update it during the lookup.
Why it is faster: No allocation per group, no second cache miss through the pointer, and no second pass that applies updates to an array of state addresses. The slot is already in cache because the lookup just touched it.
Applies elsewhere: Web / backend: Rate limiters and hit counters: the number in the map, not an object. • Native / systems: Reference counts or flags stored in unused pointer slots of a directory. • Embedded: Small tables where a pointer per entry costs as much RAM as the data.
Watch out: Every other user of the table must know the slot is not a pointer: merging, spilling, destruction. ClickHouse switches the mode off for key types whose lookup caches a copy of the slot. Measured for this catalogue on a Ryzen 9 7900X: when far apart values repeat often, a library map with a cheap hash and the count in its entry was 1.05-1.29x as fast as an own flat table with the count in the slot.
Seen in ClickHouse: f8deb30459 2025-06-19 When the only aggregate is `count()` over a column without NULLs, the counter lives in the pointer-sized mapped value of the hash table and is raised during probing, with no aggregation state in the arena.

### clickhouse-065 — Fill the hash table more densely before giving up on memory
Lens: memory-layout · Source: ClickHouse · Also: Stockfish
Principle: A half-empty table wastes memory to keep probes short. When the next doubling would break the memory limit, switch the same buffer to Robin Hood order and allow a much higher fill, instead of spilling to disk or failing.
Why it is faster: Entries sorted by their ideal slot let a lookup stop as soon as it meets an entry closer to home, so misses stay short even in a nearly full table. A few more probes are far cheaper than disk I/O.
Applies elsewhere: Web / backend: In-process caches close to their container memory limit. • Native / systems: Linkers and build tools that hold a huge symbol table on small machines. • Embedded: Fixed RAM tables: Robin Hood order permits a fill of about 90 percent.
Watch out: Inserts now move other entries, so no pointer to a slot may be held across an insert, and the hash must be cheap to recompute or stored. Doubling the density is a loss for random hits when memory is plentiful. A search for an absent key may stop at the first entry that is closer to its own home than the searched key.
Seen in ClickHouse: 4da313bbba 2026-10-15 Introduces the mode for large hash tables: a higher load factor, chains ordered by optimal position, switched in place without growing the buffer. • b271a92907 2026-11-13 Turns it off by default for joins. The changelog says joins with random keys became up to 1.8 times faster without it, while the table takes up to 1.75 times the memory. • e0ecc807c0 2026-12-03 Brings it back only under memory pressure: a growth budget decides, and an existing table can even be halved. The changelog says the same memory holds up to 1.8 times more keys and that this was 2.3 to 3.9 times faster than spilling at 8 threads. • Also seen in Stockfish (stockfish-019): 166bf90e41 2018-08-29 Uses the method for a table of files and shrinks it from 65,536 to 4,096 entries. For a full set the longest search falls from 68 to 11 probes, while the average stays at 2.05. • caff844556 2026-11-20 Replaces a cuckoo table by this method; the message explains the gain of 1.15% ± 0.27 with locality and predictable lookups.
Where it doesn't help: for a table filled up to about 87%: see the path `absent-keys-and-table-fill`; a table with tags was 1.1-4.6x faster; use this only at higher fill • when most searched keys are present: keys in the first free slot were found 1.2-1.8x faster

### clickhouse-070 — Keep positions and values of non-default rows only
Lens: memory-layout · Source: ClickHouse · Also: Oxc, SuperCollider
Principle: When nearly all rows hold the default value, store the others with their row numbers. Apply functions to the short value list plus once to the default, and aggregate the defaults with one call that takes a count.
Why it is faster: Work becomes proportional to the rare values. A sum ignores zeros completely, and minimum or count handles a million defaults in one step.
Applies elsewhere: Web / backend: Feature flags or optional counters that are zero for almost every user. • Native / systems: Sparse matrices, sparse files, delta tables against a base image. • Audio / DSP / graphics: Automation curves and silence: process events, not samples.
Watch out: The count-times-default shortcut is exact for integers only; repeated floating-point addition of a non-zero default rounds differently. Order-dependent aggregates need the positions. In a stack, the top value counts for the current level only if its stored level equals the depth.
Seen in ClickHouse: 9e3242f186 2022-05-29 Aggregate functions get `addManyDefaults`, which adds many default rows of a sparse column in one step. • 7ff3579115 2023-07-23 Uses the sparse format by default when the share of default values is above 0.9375. • a55639f9bb 2025-07-18 Implements it for the conditional `-If` combinators, too. • 7b9dc5a472 2026-09-07 Copies repeated index runs in a sparse column as runs. • 0e42176d26 2026-11-11 A filter computed from a sparse column that keeps exactly its non-default rows shares the value array instead of copying it. • Also seen in Oxc (oxc-081): 28fe80a6a7 2024-09-23 Uses it for the transform of logical assignment operators. • 618e89ecf7 2024-09-23 Introduces the split stack for the arrow function transform. The message gives 24 bytes per block before and roughly 1 byte after, if few blocks need a statement added. • Also seen in SuperCollider (supercollider-012): ac38c7ddb3 2008-06-30 The sparse array class gets its own sum, minimum and maximum that go over the stored values and handle the default once. The first version still printed a debug line in the sum.
Where it doesn't help: when the values that are not the default come in runs of about 50 rows: see the path `column-of-mostly-defaults`; run encoding was 7-27x faster for sums and filters • for adding to a dense column with 6 to 30% of the rows filled: it ran at 0.67-1.15x of a column with every value stored

### clickhouse-071 — Do not embed a process-wide statistics object in every small object
Lens: memory-layout · Source: ClickHouse
Principle: A type meant to exist once per process or thread, such as a table of all counters, becomes very expensive when it is embedded in something that exists per open file. Store only the few entries the object needs, or allocate the table when tracing is on.
Why it is faster: Counter tables grow as counters are added and are padded against false sharing, so the embedded copy grows silently. Smaller objects also construct and reset faster.
Applies elsewhere: Web / backend: Per-connection or per-request objects that carry loggers and metrics. • Native / systems: Print `sizeof` of common types in a test and fail when it jumps. • Audio / DSP / graphics: Per-voice or per-particle debug data.
Watch out: A map per object is itself not free. If the numbers are always needed, a short fixed list of the relevant counters is the better form.
Seen in ClickHouse: 3561bc3928 2026-02-05 The cached read buffer held a full counters object of 1,144 cache-line-aligned entries, about 73 KiB. The author saw these buffers use about 90 GiB. The commit title states a size reduction of 50 times. • c5937c4fd7 2026-05-15 Removes the virtual table from setting fields, of which every settings object holds a great many.

### clickhouse-074 — Limit merged blocks by bytes as well as rows
Lens: memory-layout · Source: ClickHouse · Also: Velox
Principle: Compute the average row width from the inputs and choose the number of rows per output block so that it stays near a byte target, with a small minimum.
Why it is faster: A fixed row count means a few hundred kilobytes for a narrow table and hundreds of megabytes for a wide one. Wide blocks leave the caches and hold much memory per merge step.
Applies elsewhere: Web / backend: Page size of exports and cursors by bytes, not by a row count. • Native / systems: Batch sizes in pipelines, message batching. • Audio / DSP / graphics: Tile sizes chosen by bytes per pixel.
Watch out: Row widths may vary a lot; the average helps memory only on average. Very small blocks raise the overhead per block.
Seen in ClickHouse: a5ec7e84c7 2024-05-06 Adds a byte target for blocks produced by the external merge sort, with at least 128 rows. The changelog says memory use falls and sorting tables with many columns becomes 2 times faster. • 79b420671a 2026-10-09 Computes the reservation for such blocks from the first chunk; walking over all chunks for every output block had cost up to 18.7% in one benchmark on Neoverse-V2. • Also seen in Velox (velox-146): 45b50e52e1 2021-11-22 Scans had used 1K rows; for narrow and sparse data, timers and other costs per batch were up to 10 % of the profile. The batch now aims at up to 10 MB, based on an estimate from the reader. • 36ee087205 2023-04-15 Aggregation, sorting and window functions choose their output rows in the same way.

### clickhouse-075 — Do not keep index columns that can never decide a search
Lens: memory-layout · Source: ClickHouse
Principle: In a sparse index over a compound key, measure how often each column changes between neighbouring entries. Once a column changes almost every time, the columns after it hardly ever decide a comparison, so leave them out of memory.
Why it is faster: Long keys often carry a wide suffix such as a URL or an id behind a timestamp. The prefix alone prunes nearly as well, and the index shrinks by the width of the suffix.
Applies elsewhere: Web / backend: Truncated separator keys in custom B-trees and page indexes. • Native / systems: Prefix-compressed fence keys, tries that stop at the first unique byte. • Embedded: Short search keys in RAM with the full key in flash.
Watch out: The search result may include one more block per boundary. Code that wants the exact key, for example for uniqueness, has to read it from storage.
Seen in ClickHouse: bdc884dfa5 2024-03-12 Cuts the suffix columns if a column changes in at least 0.9 of the steps. Range analysis then leaves columns that were not loaded out of consideration. • 4ad33b8667 2026-06-22 Key analysis for long primary keys: the time depends on the columns a filter uses, not on the length of the key; missing columns count as unlimited ranges.

### clickhouse-076 — Store a table of equal numbers as one number and a count
Lens: memory-layout · Source: ClickHouse · Also: Lucene
Principle: When per-block row counts or offsets are all the same except the last, keep the constant, the number of blocks and the last value. Replace the array lookup with a multiplication.
Why it is faster: Metadata kept for every block of every file adds up when there are very many files. The constant form has a fixed size, and a position needs no memory access.
Applies elsewhere: Web / backend: Fixed page sizes make offsets computable; keep a list for exceptions only. • Native / systems: Strided index buffers, uniform sample tables in media containers. • Audio / DSP / graphics: Constant frame durations stored as a run. • Embedded: Sector tables with a common size.
Watch out: Verify uniformity while writing, with the short last entry as the only exception. Keep the general form behind the same interface for old or irregular data. If no row has more than one value, the offsets vanish and readers can use the loop for plain single-value columns.
Seen in ClickHouse: 208fd6efe1 2024-11-16 Converts the index granularity of a part to a constant form when possible and adds a setting to always choose a constant granularity. • 827b4f0e14 2026-09-20 Pages of row numbers that are consecutive are stored as first value and count, with nothing bit-packed or decoded. • Also seen in Lucene (lucene-082): 276147ca0d 2013-10-24 The writer of multi-valued string fields checks whether every document has at most one value. If so, it stores the field in the form for single values.

### clickhouse-078 — Move an argument into a call and back rather than sharing it
Lens: memory-layout · Source: ClickHouse
Principle: If a value is needed again after a call, move it into the argument list and move it back afterwards. At its last use, move it for good. Work out the last uses once, when the program is built.
Why it is faster: Copying a shared pointer writes to its reference count twice, atomically, for each argument, operation and block. With small blocks that is a noticeable share, and with shared constants it is contended.
Applies elsewhere: Native / systems: Interpreters and expression evaluators with counted references. • Web / backend: Transfer array buffers to a worker and back. • Audio / DSP / graphics: Effect chains that pass one buffer along.
Watch out: If the call throws, the slot stays empty, so restore it or discard the whole block. A callee that keeps its arguments breaks the scheme.
Seen in ClickHouse: 8e28f07661 2026-12-09 `ExpressionActions` moves columns to the function's arguments and back, except when a lazy function keeps them or a column is passed twice. The changelog gives about 8% for queries on small blocks with 16 threads.

### clickhouse-080 — Reserve a hash table from the size it reached last time
Lens: allocation · Source: ClickHouse · Also: QuestDB
Principle: A recurring job usually produces about as many distinct keys as it did before. Store the final size under a hash of the job's shape and reserve that much on the next run, within a cap.
Why it is faster: Growing by doubling moves every entry several times and touches fresh pages at each step. One reservation removes all of it. The lookup of the old size costs one small cache access per job.
Applies elsewhere: Web / backend: Response buffers and result maps keyed by route or query template. • Native / systems: Compiler symbol tables per file, sized from the previous build. • Audio / DSP / graphics: Particle or voice pools sized from the previous scene load.
Watch out: A stale hint over-allocates, so cap it and overwrite it after every run. A limit that stops the job early makes the reservation wasteful: skip it there. With parallel parts, the median of their sizes is a hint that one odd part cannot spoil.
Seen in ClickHouse: 30f2a942c5 2022-03-30 Collects the sizes of `GROUP BY` hash tables in `HashTablesStatistics` and reserves them for later runs of the same query, also for two-level tables, with settings for the number of entries and the largest preallocation. • 006fdd32d4 2023-01-09 Uses the prediction only when the cached size is large enough, since preallocating for small tables did not pay. • 2797514bd2 2026-08-24 Streams the plan step straight into the hash for the statistics key; before, a copy of every large literal was built only to be hashed. • Also seen in QuestDB (questdb-035): 67a2b481c6 2024-05-17 Parallel `GROUP BY` stores the median size of the partial maps and the merged size of each shard, and sizes the maps of the next run by them, within limits.
Where it doesn't help: when the remembered size is ten times too large, from 100,000 keys on: starting small and doubling ran 1.30-3.57x faster • with about 8 rows for each key: it gained only 0.98-1.24x

### clickhouse-081 — Destroy large result sets on several threads, and only if they own anything
Lens: allocation · Source: ClickHouse
Principle: Tearing down millions of small states takes as long as building them did, and it often happens in one destructor on the thread the user waits for. Move each part to a worker, but skip parts that are small.
Why it is faster: The parts were built independently, so they can be freed independently. After a query with a limit most states were never moved out, which makes the destructor the longest step.
Applies elsewhere: Web / backend: Dropping a large in-memory cache or parsed document. • Native / systems: Freeing an AST or a scene; or leak it on purpose right before exit. • Audio / DSP / graphics: Unloading a level while the next one starts.
Watch out: With a thread-caching allocator the memory returns to the freeing threads' caches, not to the thread that allocates next.
Seen in ClickHouse: 097458a4a6 2022-06-11 `ManyAggregatedData` destroys variants of at least 100,000 entries on a thread pool. The changelog gives about 2.5 times faster for a `uniq` per group query over 10 million rows with `LIMIT 100`.
Where it doesn't help: for small results of about 1,000 pieces a part: freeing them on one thread ran 2.5x faster • when the caller must go on soon and the memory may be freed later: see the path `free-many-results`; a background thread let the caller go on 11-2400x sooner

### clickhouse-085 — Put long-lived metadata into its own allocator arena
Lens: allocation · Source: ClickHouse · Also: RocksDB
Principle: Allocate objects that live for hours, such as file metadata or compiled code, from a separate arena. The arenas that serve short-lived buffers can then return whole pages.
Why it is faster: One surviving small object keeps its page resident. When long and short lives mix, freed query memory stays in use as fragments; separated, it comes back in full pages.
Applies elsewhere: Web / backend: Keep caches in off-heap buffers away from request garbage. • Native / systems: Region allocators by lifetime in compilers and games. • Audio / DSP / graphics: Streaming pool apart from the level-long pool. • Embedded: Two static pools: boot-time objects and per-message buffers.
Watch out: Memory that is freed under another arena's scope is fine for the allocator, but the scope must cover the allocation, including library calls inside. Tuning throughput against fragmentation needs both numbers. Large cache buffers are another candidate; spread them over several arenas, and keep them out of core dumps.
Seen in ClickHouse: 9fb0fb1f3b 2025-05-27 Raises the limit up to which a larger free extent may be split. On a machine with 2 × 240 vCPUs the commit states 1.96 times the queries per second and page faults down to 29%. • c7d5efb0b5 2026-05-08 Routes per-part and per-table metadata to a dedicated jemalloc arena, so that survivors do not pin pages that could otherwise decay. • 4abadfd93c 2026-05-18 Sends allocations of 64 MiB and more to a separate arena to reduce page faults; the default of 8 MiB would have caught buffers that are allocated all the time. • 2eca119f0c 2026-05-28 Does the same for the bookkeeping of the just-in-time compiler. • cde8db133d 2026-08-31 Goes back to the default of that limit to reduce fragmentation. • Also seen in RocksDB (rocksdb-085): 682db81385 2017-10-27 Cache-line-aligned allocation via jemalloc. • 1cf5deb8fd 2018-10-02 A pluggable allocator for cache memory, threaded through block reads and compression (renamed `MemoryAllocator` in f560c8f5c8). • 5f5fddabc7 2018-10-26 Port of folly's `JemallocNodumpAllocator`; 327097c952 thread-local tcache "to reduce mutex contention inside Jemalloc arena"; cf1df5d3cb limits tcache memory. • 925d8252e5 2023-05-01 `num_arenas`: the arena is chosen with a `thread_local` random number and `FastRange32`. In a MyRocks test with 8 arenas, query latency fell 73% (37.1 to 10.2 s) for +3% RSS.

### clickhouse-086 — Use fewer allocator arenas in programs that run briefly
Lens: allocation · Source: ClickHouse
Principle: Per-processor arenas avoid contention in a long-running server. A command-line tool that lives for a second should share a few, and create special arenas only when first used.
Why it is faster: Each arena touches its own first pages, and with huge pages even whole megabytes. A short process pays these page faults and has no time to profit from the separation.
Applies elsewhere: Web / backend: Serverless functions: fewer pools, smaller defaults. • Native / systems: Compilers, linters and test runners started many times. • Audio / DSP / graphics: Offline converters started once per file.
Watch out: Read the processor mask of the process, not of the machine, and respect a setting by the user. A tool that is also used for long jobs may need the server's settings.
Seen in ClickHouse: d7640f32be 2026-11-08 `clickhouse-local` uses one arena per 8 processors. The changelog gives, on 16 processors, 15% fewer page faults, 9% less peak memory and about 5 to 10% less time on ClickBench over Parquet files. • 335506e47e 2026-11-27 Creates the arenas for memory excluded from core dumps on first use per processor; on a 32-processor machine with huge pages `clickhouse --version` uses 48 MiB less.

### clickhouse-087 — Let each thread keep frequent keys and route rare keys to one owner
Lens: concurrency · Source: ClickHouse
Principle: Give every thread a small table. When it reaches a cache-sized limit, freeze it: known keys keep updating it, unknown keys are appended to a buffer chosen by hash. Afterwards one worker per partition merges the small tables and aggregates the buffered rows once.
Why it is faster: Pure thread-local tables store every rare key once per thread and outgrow the caches. Pure partitioning by hash sends the frequent keys through a buffer for nothing. Freezing keeps the hot keys local and gives the long tail a single owner.
Applies elsewhere: Web / backend: Per-tenant counters where a few tenants dominate and millions are rare. • Native / systems: Parallel word count, symbol interning, allocation profilers. • Audio / DSP / graphics: Binning of particles into cells when most fall into few cells.
Watch out: If "rare" keys in fact repeat often, staging stores each occurrence. ClickHouse detects this, thaws the table, and remembers the verdict for later runs of the query.
Seen in ClickHouse: e3362f107a 2026-08-15 Adds the adaptive aggregator: tables freeze at 16,384 keys, later new keys are staged by hash and aggregated once in the bucket-parallel merge. A thread whose staged keys keep repeating may thaw its table. • 414302af3c 2026-11-13 Merges the small tables through an index of their cells by partition, built by each thread while its table is still in cache, instead of converting them to two-level tables. • 74889c0497 2026-11-18 Extends it to a single `Nullable` key.
Where it doesn't help: for a million different keys and more: see the path `count-keys-in-threads`; dividing all rows by the hash of the key first was 1.1-1.6x faster • for about 100,000 evenly frequent keys: plain tables of all keys in each thread were 1.4-1.7x faster

### clickhouse-089 — Try every free lock once, then block on one instead of spinning
Lens: concurrency · Source: ClickHouse
Principle: When a thread has work for several locked targets, take the ones that are free first. For the rest, wait on the mutex. Do not run round them again and again with try-lock.
Why it is faster: The first round keeps threads apart without waiting. Repeating it burns a core for as long as the holder works, and the holder may be compressing or writing. A blocked thread leaves the CPU to it.
Applies elsewhere: Web / backend: Workers that flush to several partition files or shards. • Native / systems: Sharded allocators and log buffers. • Audio / DSP / graphics: Asset packers that write to several archives.
Watch out: Waiting on locks one after another is only safe because each is released before the next is taken. If only one of several equal slots is needed, let threads wait at different ones.
Seen in ClickHouse: edec5a61a8 2026-11-22 Removes such loops from the grace hash join and from the parallel build of the hash join. The changelog states 13 times less CPU time and about twice the speed for a grace hash join with 8 buckets and 32 threads.
Where it doesn't help: when wall time counts and not processor time: going round with try-lock finished 1.0-1.3x sooner, and up to 2.1x if an outsider held a lock • when no other thread holds a lock for long: waiting for the locks in a fixed order was faster

### clickhouse-096 — Replace one all-to-all exchange by several smaller ones
Lens: concurrency · Source: ClickHouse
Principle: A step that connects N producers with M consumers through one lock becomes a hot spot. Divide it into groups that each connect a share of the inputs with a share of the outputs.
Why it is faster: Each group has its own lock with fewer users. As the square root of the group count grows, contention falls, while the balance within a group is nearly as good as over all.
Applies elsewhere: Web / backend: Sharded in-process queues and caches. • Native / systems: Work distribution across sockets, striped locks. • Audio / DSP / graphics: Job systems with a queue per worker group.
Watch out: Work can pile up in one group while another is idle. Choose the number of outputs per group large enough, and leave small pipelines alone.
Seen in ClickHouse: c6e6fd7613 2023-07-24 Splits the cache of open files into several maps with a lock each. • 20d7626d00 2025-06-04 Splits the resize step of the query pipeline into groups when there are many streams. The comment names lock contention on the status of a graph node, which lowered CPU use and cost kernel time.

### clickhouse-099 — Merge fewer files at a time when the number of files nears the limit
Lens: scheduling · Source: ClickHouse
Principle: Background merging trades write amplification against the number of files. As a partition gets closer to its file limit, lower the maximum number of files per merge so that merges are short and more of them finish.
Why it is faster: Wide merges are efficient but occupy a worker for long, and the backlog grows meanwhile until inserts are refused. Narrow merges cut the count sooner at the price of extra rewriting.
Applies elsewhere: Web / backend: Batch sizes of queue consumers that shrink as latency limits approach. • Native / systems: Compaction in log-structured stores, incremental garbage collection. • Audio / DSP / graphics: Shorter work slices as the frame deadline approaches.
Watch out: Extra write amplification uses the same disk that is already overloaded. The interpolation shown is this sketch's own; the commit has its own formula.
Seen in ClickHouse: 3ad41b29ec 2023-02-16 Runs concurrent merges round robin instead of strictly shortest first, because in overloaded servers large merges were starved by small ones. • a72d1fbfbd 2025-12-05 Lowers the maximum width from the fullness of the partition. The changelog names the trade: more write amplification, fewer "too many parts" errors.

### clickhouse-101 — Plan each job with its share of the processors, not all of them
Lens: scheduling · Source: ClickHouse
Principle: When starting a job, divide the number of worker slots by the number of running jobs, with at least one, and create only that many streams. An idle machine still gives one job everything.
Why it is faster: Every stream needs buffers and hash tables whether or not a core serves it. A job planned for all cores while sharing them uses the memory of full parallelism at the speed of a fraction.
Applies elsewhere: Web / backend: Worker pools per request in a server with many users. • Native / systems: Parallel builds inside parallel builds. • Audio / DSP / graphics: Offline renders beside a live session.
Watch out: The share is fixed at the start, while the load may drop a moment later. Pair it with stealing or with splitting work finely.
Seen in ClickHouse: edf6b02723 2022-07-28 Introduces the slots: threads of all queries together are limited, and each query gets some slots and more when they become free. • 8a99854508 2026-02-02 Makes max-min fairness the default, so that queries with fewer slots are served first. • 77e12e3c1e 2026-10-13 Chooses the streams of a query from the fair share of slots if the user gave no number. The changelog names higher throughput and lower memory with many concurrent queries.

### clickhouse-102 — Keep later stages as narrow as the reader chose to be
Lens: scheduling · Source: ClickHouse
Principle: If the first stage reduced its parallelism because there is little data, pass that decision on. Later stages must not expand to all cores again.
Why it is faster: Waking dozens of threads for near-empty streams costs more than the work itself, and it grows with the number of cores, so short jobs get slower on larger machines.
Applies elsewhere: Web / backend: Do not fan out for requests with three items. • Native / systems: Parallel loops with a minimum grain per thread. • Audio / DSP / graphics: Process a short tail block on one thread.
Watch out: A selective reader can still produce much later work, for example through a join. Base the decision on estimated rows at that point if they are known.
Seen in ClickHouse: b288a9be2d 2026-03-27 The read step records that it deliberately reduced its streams, and the aggregation step caps its output accordingly. For grouping sets it still expands, because their small stream count says nothing about data volume.

### clickhouse-104 — Count waiting submitters before letting a worker exit
Lens: scheduling · Source: ClickHouse
Principle: A pool that ends surplus threads must count not only queued jobs but also callers blocked on a full queue. Each of them is about to add a job.
Why it is faster: Otherwise, in a full pool, each finished job ends a thread and lets one caller in, who then has to create a new thread. Every job pays for the creation of a thread.
Applies elsewhere: Web / backend: Connection pools: do not close a connection while requests queue for one. • Native / systems: Free-list trimming that takes pending demand into account. • Audio / DSP / graphics: Keep decoder instances while requests are waiting.
Watch out: A caller that fails without taking its slot must reduce the count again and wake a thread that stayed for it.
Seen in ClickHouse: e74167f94e 2026-12-10 Keeps `ThreadPool` threads for schedulers that wait for a slot. The changelog names loading many tables at server start as an example.

### clickhouse-106 — Move size-reducing functions down and other functions up
Lens: scheduling · Source: ClickHouse
Principle: Evaluate a function that turns a wide value into a small one, such as `length`, before sorting or filtering. Evaluate all others after the sort and limit if the sort does not need them.
Why it is faster: Sorting and filtering copy every column they carry. A number is cheaper to carry than a string, and a costly function is wasted on rows that the limit removes.
Applies elsewhere: Web / backend: Select `length(body)` in the query, not the body. • Native / systems: Key-value sorts that carry a pointer or summary. • Audio / DSP / graphics: Reduce blocks to peak values before sorting them by loudness.
Watch out: The moved function must be deterministic and must not fail on rows that would have been removed.
Seen in ClickHouse: 4479b68980 2022-04-05 Moves functions that the sort does not need above it. The changelog gives about 20 times faster for a hash computed over 100 million rows with `LIMIT 5`. • 55e5ac561c 2026-08-21 Pushes `length`, `empty` and similar functions below sorting and filtering, but not where counting characters would then have to read every byte of rows that the filter removes.

### clickhouse-109 — Write all files first, then sync them together before acknowledging
Lens: io · Source: ClickHouse · Also: Git
Principle: If one request creates many files, do not sync each one before writing the next. Collect the open files, start write-back while continuing, and wait for all of them once, before the acknowledgement.
Why it is faster: Each sync waits for the device and for its journal; many syncs in flight share journal commits and use the device's parallelism. The durability promise is only made at the acknowledgement.
Applies elsewhere: Web / backend: Batch uploads: one commit at the end of the request. • Native / systems: Package managers and compilers writing many outputs. • Embedded: Flash writes: program all pages, then write one commit record.
Watch out: Other readers may see a part before it is durable. If the sync fails, records that would let a retry be skipped as duplicate have to be removed first.
Seen in ClickHouse: ad9d84dc7a 2026-11-07 Groups the syncs of all parts of an insert until just before it is acknowledged; on by default for non-replicated tables, since another replica could otherwise rely on a part that is not yet durable. • Also seen in Git (git-162): abf38abec2 2022-03-10 Adds a mode that hands data to the drive without emptying its cache, as a base for batches. • 2c23d1b477 2022-04-04 Names the interface "transaction" and allows nesting, so that lower layers need not know whether a batch is open. • 23a3a303ab 2022-04-04 Uses it for adding many files to the index; a flush makes them visible early where a caller waits for messages.

### clickhouse-111 — Encode what start-up needs in the file name
Lens: io · Source: ClickHouse
Principle: A cache directory is scanned at start to learn every file's size. Write the size into the name once the file is complete, so that listing the directory is enough.
Why it is faster: One `stat` per file is a system call and often a disk seek; a directory listing returns many names per call. For millions of small files this decides the start-up time.
Applies elsewhere: Web / backend: Content hash and length in asset names. • Native / systems: Sequence and key ranges in names of log-structured files. • Audio / DSP / graphics: Sample rate or tile coordinates in cache file names.
Watch out: The rename has to come after the last write, and open readers may still know the old name. Truncation after a crash is not noticed; verify when the file is first read. Measured for this catalogue on a Ryzen 9 7900X: 27-48x over a question for each file, but on Windows the directory listing already carries the sizes, and reading them there was equal (0.99-1.03x) without a rename. One list file, written at the end, was 2.0-2.2x faster still with 100 files and 11-12x with 3,000.
Seen in ClickHouse: 427f5d8c76 2026-07-16 The filesystem cache renames a completed segment to `<offset>_<size>` and skips the `stat` when loading; old names remain supported.

### clickhouse-112 — Start the local disk write and the network send at the same time
Lens: io · Source: ClickHouse
Principle: A leader that must have an entry on its own disk and on a majority can do both in parallel. Count its own copy only when the disk confirms it.
Why it is faster: The delays overlap instead of adding up. Entries that arrive during one sync are written by the next, so batches grow by themselves under load.
Applies elsewhere: Web / backend: Write to the database and the search index concurrently, answer when both are done. • Native / systems: Mirrored writes, asynchronous journals. • Audio / DSP / graphics: Record to disk while streaming live.
Watch out: The time differs by design. The leader must not report its own copy as durable early, or a crash can lose an entry that was confirmed.
Seen in ClickHouse: 4a145b6c96 2022-11-30 Batches requests that are already queued while the previous append is still in progress. • b1d11ce0e1 2022-12-04 Keeper appends its log in parallel with replication and reports the last durable index to the consensus library. • 5fad0b4482 2026-11-05 Puts several requests into one log entry; the changelog gives up to 40% more throughput for some write-heavy loads.

### clickhouse-113 — Decode across short gaps and drop the unwanted values afterwards
Lens: io · Source: ClickHouse
Principle: When the wanted rows form many short runs, join runs separated by a gap below a small number of bytes, decode them as one range, and remove the gap's values with a compacting copy.
Why it is faster: Every separate run costs a skip and a restart of the decoder, often more than decoding a few extra values. Long runs also let the decoder use its vector code.
Applies elsewhere: Web / backend: Merge byte ranges of HTTP requests when the gap is small. • Native / systems: Coalescing page faults or disk reads. • Audio / DSP / graphics: Decode through short muted gaps instead of seeking.
Watch out: Values in the gap must be harmless to decode; a conversion that may fail on them must not run. Wide values cost more to compact than the restart saves.
Seen in ClickHouse: 9390c7908e 2026-10-21 Another saving in the same reader: functions in the filter are evaluated once per dictionary value. • 1df12edc67 2026-11-17 The Parquet reader joins runs up to 128 bytes of failing values apart, for types of up to 8 bytes that are copied unchanged. Before, random filters could make pre-filtering slower than none.
Where it doesn't help: for formats that are cheap to decode, such as byte swaps or bit-packed numbers: it ran at 0.46-1.4x of a decoder call for each run • for variable-length numbers with gaps wider than 2 values: it ran at 0.76-1.4x; only gaps of 2 gained 1.5-2.4x

### clickhouse-114 — Give the first attempt a short timeout and later ones the normal one
Lens: networking · Source: ClickHouse
Principle: When a service usually answers in milliseconds but sometimes hangs, let the first try fail fast and retry on another connection. Raise the timeout on each retry up to the normal value.
Why it is faster: A stuck connection or a slow server node is an outlier, and a second request most likely hits a healthy one. Waiting for the full timeout would turn one bad node into the latency of the whole job.
Applies elsewhere: Web / backend: `fetch` with an abort signal of a few hundred milliseconds on the first try. • Native / systems: Lock or lease acquisition with growing patience. • Audio / DSP / graphics: Streaming assets from a CDN with a fallback mirror.
Watch out: Only for requests that may be repeated safely. If the service is slow as a whole, short timeouts multiply its load, so the later attempts must be patient.
Seen in ClickHouse: a950595c24 2023-11-19 Adaptive timeouts for S3: the first attempt uses low send and receive timeouts. Requests that are expected to be slow, such as completing a multipart upload, deletes and patches, keep the long one.

### clickhouse-115 — Ask a second replica when the first is late, without dropping the first
Lens: networking · Source: ClickHouse · Also: ScyllaDB
Principle: If no data arrives within a short hedge delay, send the same request to another replica and keep both running. Use the first that answers and cancel the other. Restart the delay while progress is being made.
Why it is faster: The slowest few percent of answers come from temporary causes at one server. A second independent request is unlikely to be slow as well, and it is sent only for the late few percent.
Applies elsewhere: Web / backend: Reads from replicated stores and search shards. • Native / systems: Duplicate reads from mirrored disks. • Audio / DSP / graphics: Requesting a media segment from a second CDN when the buffer runs low.
Watch out: The latency differs by design. Only for idempotent reads, and limit hedges to a small share of requests, or an overloaded cluster receives double load. Set the delay at the 99th percentile of recent answer times; that costs about one more request in a hundred.
Seen in ClickHouse: cb122160ae 2021-03-03 Hedged requests for remote queries: a further connection is opened when none was established, or no data came, within the set timeouts. The first connection to send a non-empty progress or data packet wins; after progress the replica is no longer changed. • Also seen in ScyllaDB (scylladb-102): 6723748aff 2015-08-23 Added the read executors that contact one more replica when the answer is late, or always. • 4659800ab9 2016-06-16 Let the user set the waiting time. • 9e85921006 2021-06-13 Measured the time of each single request to a replica for the percentile. Before, the measured value contained the effect of the second requests, a feedback that the message describes in detail.

### clickhouse-117 — Request exactly the bytes you will read so that the connection can be reused
Lens: networking · Source: ClickHouse
Principle: Send a closed byte range even if it ends at the end of the object. The client library then knows when the body is complete and gives the connection back at once.
Why it is faster: With an open range the library notices the end only when a further read reports it. A caller that stops after the last needed byte never does that read, so the connection stays occupied and every new stream opens another one.
Applies elsewhere: Web / backend: Always drain or bound response bodies so that keep-alive works. • Native / systems: Length-prefixed protocols in place of read-until-close. • Audio / DSP / graphics: Range requests for media segments.
Watch out: If the size is unknown, as with a server that sends no length, the bound cannot be set; then drain the body explicitly.
Seen in ClickHouse: a7cd48316a 2026-08-07 Removes a per-task right bound that had made readers send duplicated requests when the ranges were fragmented. • 9d47bbf50a 2026-09-13 Passes the right bound also when it is exactly the end of the object. The changelog says streams that read the same part no longer open a new connection for each range.

### clickhouse-118 — Put random characters at the front of object names
Lens: networking · Source: ClickHouse
Principle: Object stores partition their key space by prefix and limit the request rate per partition. Begin names with a few random characters, and keep the readable name in your own metadata.
Why it is faster: Names that begin with a date or a table name all fall into one partition, so the whole load hits one limit. Random prefixes spread the load as soon as the store splits the key space.
Applies elsewhere: Web / backend: Upload keys for user files; partition keys in key-value stores. • Native / systems: Hash-sharded directories when a file system slows down with large ones. • Audio / DSP / graphics: Asset stores addressed by content hash.
Watch out: Listing by table is no longer possible without the catalogue, so losing it loses the names. Clean up orphans by comparing the store with the catalogue.
Seen in ClickHouse: 4c30dbc905 2022-09-05 Generates 32 random letters and uses the first three as a prefix, following the guidance of the storage provider.

### clickhouse-121 — Avoid a memory mapping per small stack
Lens: platform · Source: ClickHouse
Principle: With thousands of fibers, do not map each stack with its own guard page. Take them from the allocator with page alignment, and keep guard pages for debug builds.
Why it is faster: Each guard page splits a mapping into parts with different rights. The kernel limits the number of mappings, and at the limit unrelated allocations fail; mapping and protecting also cost system calls.
Applies elsewhere: Native / systems: Green threads, coroutine libraries, large numbers of small mappings of files. • Web / backend: Servers with a fiber per connection. • Audio / DSP / graphics: Job systems with fiber pools.
Watch out: A stack overflow now silently overwrites neighbouring memory. Compensate with stack-size checks, generous sizes, and tests in the build with guard pages.
Seen in ClickHouse: c94638219d 2025-04-17 Changes `FiberStack` from `mmap` to `aligned_alloc` and drops guard pages in release builds. The changelog gives the reason: under heavy load `vm.max_map_count` can be reached.

### clickhouse-122 — Trigger a strategy change by the memory of the structure itself
Lens: observability · Source: ClickHouse
Principle: A switch such as "partition the table when memory exceeds 50 MB" should look at the memory of that table. Attach a separate counter around its updates instead of reading the total of the whole job.
Why it is faster: The job's total includes input blocks and other operators, so small tables were partitioned because something else was large. Partitioned tables cost more to create, fill and merge, which is wasted for small results.
Applies elsewhere: Web / backend: Flush a write buffer by its own size, not by the heap size of the process. • Native / systems: Compaction or defragmentation triggers per arena. • Audio / DSP / graphics: Streaming pools: evict by the pool's bytes, not by total video memory.
Watch out: Memory that is freed by another thread, or handed over to another owner, needs a correction, or the counter drifts.
Seen in ClickHouse: 8fa9200c0a 2026-07-01 Adds a memory tracker under the query's tracker that covers only the aggregation state. The two-level conversion now uses it; materializing the input was moved out of the measured part.
