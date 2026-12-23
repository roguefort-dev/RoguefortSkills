# QuestDB — technique cards (23)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### questdb-NNN " questdb.md

### questdb-001 — Run only the radix passes that the range of the values needs
Lens: algorithms · Source: QuestDB · Also: Lucene
Principle: Subtract the smallest key first, then sort only the bytes that the largest difference can use. The keys must be fixed-size integers, and their minimum and maximum must be known or cheap to find.
Why it is faster: Each radix pass reads and moves every element once. Time stamps of one batch often differ only in their low bytes, so most passes over a full-width key would move the data without changing the order. The cost is a scan for the minimum and maximum, which a writer often knows already.
Applies elsewhere: Web / backend: Sort event ids or time stamps of one request by offset from the first one. • Native / systems: Batch sorts of row ids, page numbers or addresses that lie close together. • Audio / DSP / graphics: Sort draw calls by depth after subtracting the nearest depth in the frame. • Embedded: Sort sensor samples by a short offset from the start of the buffer.
Watch out: One outlier brings all passes back. Compute the range without signed overflow, and handle a range of zero, where no pass is needed. Measured for this catalogue on a Ryzen 9 7900X: with one outlier or random bits it ran at 0.76-1.10x of a radix sort that skips passes with one digit. Stop scanning for the range as soon as it is so wide that no pass can be saved.
Seen in QuestDB: 6141f92657 2021-04-26 The first version for out-of-order inserts: always eight passes, one for each byte of a 64-bit time stamp. • 7734da4591 2025-03-20 Moved the radix sort into its own header and sorts by the difference from the minimum, with the number of passes chosen from the number of bytes that the range needs. • Also seen in Lucene (lucene-005): ef45d4b2e1 2016-04-28 The sorter gets the number of bits that the values can have, so that it runs only the passes needed for them. • b5a4546a59 2026-11-22 Values that cluster in a part of the range are sorted as differences from the minimum. The message reports about 30% less time to build the document set of point range queries with clustered hits, and no measurable change for scattered hits.

### questdb-005 — Partition by the top byte in place, and skip bytes that are all equal
Lens: algorithms · Source: QuestDB · Also: Lucene
Principle: A radix sort that starts at the most significant byte can move the entries into their buckets by swap cycles, without a second buffer. A byte that has one value for all entries splits nothing, so go to the next byte at once.
Why it is faster: Wide entries (a long key and a row id) make the second buffer of a normal radix sort expensive in memory and in cache misses. Swap cycles move each entry about once. Long keys often begin with equal bytes, and skipping them in a loop saves a move of all entries and a level of recursion. Small buckets go to a comparison sort, which is better there.
Applies elsewhere: Web / backend: Sort long string keys such as URLs that share a prefix. • Native / systems: In-memory runs of a database sort with wide keys. • Audio / DSP / graphics: Sort packed 64-bit draw keys when no second buffer is available. • Embedded: Sort a table in place when RAM is only a little larger than the table.
Watch out: The sort is not stable. Add the row number to the key when equal keys must keep their order. Limit the recursion depth by going over to the comparison sort for small buckets. Measured for this catalogue on a Ryzen 9 7900X: with 16-byte keys it ran at 0.74-1.15x of the same sort with a second array, with 1,000 keys of 32 bytes at 0.71-0.85x. For texts of different length, count ended keys in a bucket of their own; that bucket is finished.
Seen in QuestDB: 68939d7bdc 2026-03-13 Added a sort for fixed-width `ORDER BY` keys: byte counts, swap cycles in place, equal bytes skipped in a loop, and a pattern-defeating quicksort for small or fully split parts. • 6a6fca5a0d 2026-06-16 Extended it to text and wide keys. Variable entries use the radix steps only for a 16-byte prefix in the entry; ties are finished by a comparison sort that reads the rest of the key. • Also seen in Lucene (lucene-004): be597a81ef 2016-05-24 The term hash sorts its terms with such a sort. Buckets with 100 entries or fewer and more than 8 levels of recursion use a comparison sort. • ecec5244df 2016-05-27 The sort becomes a general class, detects common prefixes, and serves building and merging of point indexes. • 8b84f6c096 2023-09-22 Buffered deleted terms are sorted with it too. • c6e76d3e01 2023-10-17 The terms of a query for a set of terms are sorted with it in place of a merge sort.

### questdb-007 — Look for sorted runs with a few probes before you sort
Lens: algorithms · Source: QuestDB
Principle: Jump through the array in large steps and grow a run only around each probe. When the probes find long ordered runs, merge them; when they do not, sort as usual.
Why it is faster: Data from a time-ordered store is often sorted already, or made of a few sorted pieces. A test of all neighbours costs a full scan even on random data. Probes at a distance of about `n / log2(n)` cost only a few comparisons there, because a run around a random position ends at once.
Applies elsewhere: Web / backend: Sort lists in a user interface that are mostly in order after an edit. • Native / systems: Sorts of rows that come from an index or from time-ordered files. • Audio / DSP / graphics: Depth sorts that start with the order of the last frame. • Embedded: Sort event buffers that several drivers filled in order.
Watch out: The version shown gives up at the first short run. Data with one long run and one random part needs a finer rule. Descending runs need a strict comparison when the sort must be stable. Measured for this catalogue on a Ryzen 9 7900X: it won only with two sorted halves of 1,000 rows; on sorted rows one full check first was 1.15-3.00x as fast, on two longer halves a library sort 1.14-1.31x
Seen in QuestDB: 68939d7bdc 2026-03-13 The sort for encoded keys looks for ascending and descending runs by jumps of `n / log2(n)` entries and leaves sorted input alone. • 5cc1777f0e 2026-11-26 Merges the found runs: entries that are in place stay there, runs that do not overlap are rotated, and only the shorter run is copied to the side buffer.

### questdb-010 — Aggregate ordered keys as a stream, without a hash table
Lens: algorithms · Source: QuestDB · Also: DataFusion
Principle: When rows arrive ordered by the group key, or by a function that never decreases such as a time bucket, equal keys are neighbours. Keep one running group and send it out when the key changes.
Why it is faster: A hash table costs a hash, a probe and memory for all groups. A stream needs one comparison with the current key and memory for one group. The end of the group can also be computed as a time, so rows inside a bucket are compared with a bound and the bucket function is not called.
Applies elsewhere: Web / backend: Totals for each day over a list already sorted by date. • Native / systems: Aggregation after a merge join or an index scan. • Audio / DSP / graphics: RMS or peak for each block of a sample stream. • Embedded: Averages for each minute from a time-ordered log with constant RAM.
Watch out: It is only correct when the order is guaranteed. A bucket in local time can go backward at a clock change, so check that the key function never decreases.
Seen in QuestDB: 17e3fe2e97 2019-11-16 An early form: `SAMPLE BY` without key columns walks the time-ordered rows and keeps one group; the message says it runs a little faster than the general way. • 5cc1777f0e 2026-11-26 Added a stream `GROUP BY` for input that is ordered by its time bucket, with a parallel variant, in place of the hash table. • Also seen in DataFusion (datafusion-017): aec34205e9 2023-04-27 Aggregation on ordered input no longer waits for the end of the input before it gives results. • 5635e5c196 2026-10-01 For inputs ordered by all of several grouping columns, a variant finds the runs with the partition kernel and compares only the border key between batches. By its message, the earlier way still hashed each row and kept a table.

### questdb-012 — Search forward in leaps sized by the expected distance
Lens: algorithms · Source: QuestDB
Principle: When many ascending keys are looked up in one ascending list, start each search at the last hit and leap by the average distance between hits. Halve only the last leap.
Why it is faster: A new binary search over the whole list costs `log2(n)` far reads for each key. If hits are about `n / keys` apart, one or two leaps reach the right place, and the range to halve is small and near in memory. A lower limit on the leap stops very small steps.
Applies elsewhere: Web / backend: Intersect sorted id lists of very different lengths. • Native / systems: Join a short sorted key list with a long column. • Audio / DSP / graphics: Move through sorted events when the playback position only goes forward. • Embedded: Match sorted time stamps of two recorders.
Watch out: Clusters of keys make the average a poor guess; doubling the leap each time is safer then. Keys that are not ascending give wrong results. Measured for this catalogue on a Ryzen 9 7900X: leaps that double were as fast or faster for keys in clusters or close together; it won by 1.04-1.19x only for a key in 100 spread over the list
Seen in QuestDB: f88b088598 2021-07-09 Looks up the row ids of index entries in a sorted list with a linked search: it goes forward by a step taken from the ratio of both lengths, at least 32, and then halves the last step.

### questdb-013 — Walk a chain of ascending blocks from its tail and look only at the first value
Lens: algorithms · Source: QuestDB
Principle: An index that only grows can keep its row numbers in linked blocks. To find the newest entry at or before a limit, step backward block by block and compare the limit with the first value of each block.
Why it is faster: A block whose first value is too large holds no answer, so one read skips the whole block. Questions about recent rows stop near the tail. Only the block that is left needs a search inside.
Applies elsewhere: Web / backend: Paging backward through append-only lists of ids for each user. • Native / systems: Posting lists and undo chains stored in blocks. • Audio / DSP / graphics: Find the last automation event before a time in blocks of events. • Embedded: Search a chained log in flash from the newest sector.
Watch out: Very old limits still walk the whole chain. Add a directory of first values when this is common. Measured for this catalogue on a Ryzen 9 7900X: with answers anywhere in a chain of 64 or more blocks, a list of first values beside it was 1.45-52.6x as fast
Seen in QuestDB: 14175e5ca5 2021-06-14 The native `LATEST BY` over the symbol index reads the first value of a block, moves to the previous block while it is larger than the limit, and searches only the last one. The commit subject says the query became 2 to 4 times faster.

### questdb-014 — Remember every key that a backward scan passes
Lens: algorithms · Source: QuestDB
Principle: When you scan backward for the newest earlier row of one key, store the newest row of each other key that you meet. Keep two marks for the scanned area, and never read a row twice.
Why it is faster: A separate scan for each lookup reads the same rows again and again, which is quadratic in the worst case. With the notes, a later lookup finds its key in the table, or continues where the last scan stopped. Forward rows are added once as time moves on, so each row is read at most once.
Applies elsewhere: Web / backend: Find the last known price or status for each event in a feed. • Native / systems: As-of joins over logs sorted by time. • Audio / DSP / graphics: Resolve the last controller value before each note. • Embedded: Attach the last sensor reading of each channel to an event.
Watch out: The two tables hold every key that was passed, so many distinct keys need much memory. For rare lookups in a large table an index per key can be better. Measured for this catalogue on a Ryzen 9 7900X: with 10 left rows against a million it ran at 0.01x of a plain backward scan; with equally many rows it only tied with one sweep over both
Seen in QuestDB: f4005227b9 2025-11-10 Added the dense algorithm for `ASOF JOIN` with a key: one forward scan and one backward scan share the notes, for data where left and right rows are closely interleaved. • 6c79b4181a 2026-03-16 Uses the same backward scan with notes in the parallel join of horizons, for each frame of rows.

### questdb-015 — Store a search result with the range for which it holds
Lens: algorithms · Source: QuestDB
Principle: If a search went from position `p` back to `r` and found its key there, then `r` is the answer for each position from `r` to `p`. Store both ends. A later search from a higher position needs to look only at the new part, down to the old upper end.
Why it is faster: Rare keys cause long backward scans, and the next lookup of the same key would do nearly the same scan again. The stored range turns the total work for a key into one pass over the rows. A failed search can be stored too, so a missing key is not looked for twice.
Applies elsewhere: Web / backend: Cache "current plan of this customer" with its valid dates. • Native / systems: Backward searches in logs or version chains. • Audio / DSP / graphics: Cache the active tempo or key signature with its time range. • Embedded: Remember the last fault of each type with the range already checked.
Watch out: The ranges are valid only while the rows do not change. Drop them when the data can be rewritten, and limit the number of stored keys. Measured for this catalogue on a Ryzen 9 7900X: with keys that occur often it ran at 0.39-1.87x of a plain backward scan; it won for rare or missing keys
Seen in QuestDB: f51825a74e 2025-10-28 Added the memoized `ASOF JOIN` for one symbol key. It stores row and validity period for each symbol, extends the period on reuse, stores missing symbols too, and can note other symbols that it passes.

### questdb-018 — Split quoted text for parallel parsing by counting quotes
Lens: algorithms · Source: QuestDB
Principle: Whether a line break in CSV ends a record depends on the number of quotes before it. Each worker counts the quotes of its chunk and notes the first line break for both cases, an even and an odd start. A short pass over the counts then picks the right case for each chunk.
Why it is faster: A single scan of the whole file to find record borders would limit the speed to one core. The counting runs in parallel, and the serial part handles only a few numbers for each chunk.
Applies elsewhere: Web / backend: Parse large CSV uploads with several workers. • Native / systems: Split any text whose state depends on a parity or a small state machine. • Audio / DSP / graphics: Find start points in a long stream with toggled modes. • Embedded: Resume the parse of a log block without its predecessor.
Watch out: It relies on quotes that are doubled inside quoted fields. A backslash as escape sign needs more start states. A chunk inside one long quoted field has no start and must be joined to the one before it. Measured for this catalogue on a Ryzen 9 7900X: at 1 MB, 8 threads ran at 0.05-0.13x of one thread that scans 64 bytes at once, at 32 MB at 0.78-1.73x
Seen in QuestDB: 792cca6fea 2022-07-22 The parallel CSV import counts quotes for each chunk, together with the first line break and the number of lines for an even and an odd start, and then chooses by the sum of the quotes before it.

### questdb-022 — Carry a filter over to the other side of a join
Lens: algorithms · Source: QuestDB
Principle: If `a.id = b.id` and `a.id = 5`, then `b.id = 5` too. Add the derived filter to the other table before the join.
Why it is faster: The filter then cuts both inputs at the source, where an index or partition pruning can use it. The join gets fewer rows and a smaller table to build.
Applies elsewhere: Web / backend: Pass the tenant id to each query of a request, not only to the first. • Native / systems: Query planners; prefilters for hash joins. • Audio / DSP / graphics: Cull both lists by the same region before a pair test. • Embedded: Filter both message streams by device id before matching them.
Watch out: Outer joins need care: a filter on the side that can be missing may be added to its input, but must not remove rows of the kept side. Types and collations of both columns must agree. Measured for this catalogue on a Ryzen 9 7900X: without an index it ran at 0.80-1.50x of building the join table from the filtered side; the large gain needs an index or partitions
Seen in QuestDB: bbcc900158 2015-10-11 The early join optimiser derives constant filters for other tables from the equality conditions of the join. • 795e26321f 2026-06-13 Carries filters over to further join inputs in the current optimiser.

### questdb-026 — Read minimum, maximum, first and last of a sorted column from its ends
Lens: laziness · Source: QuestDB
Principle: If a column is stored in order, its minimum is the first value and its maximum the last one. With a filter, find the first match from each end and stop.
Why it is faster: The scan of all rows becomes one or two reads. A filtered `min` or `max` stops at the first match, because no later row can be better.
Applies elsewhere: Web / backend: "Latest entry" from an index in descending order with a limit of one. • Native / systems: Aggregates over cluster keys in databases. • Audio / DSP / graphics: Length of a sorted event list from its last event. • Embedded: Oldest and newest record of a ring log.
Watch out: The order must be guaranteed by the store, including rows that arrive late. A filter that matches nothing still reads all rows. Measured for this catalogue on a Ryzen 9 7900X: with no match, or one in the middle, it ran at 0.39-1.01x of a full scan; testing blocks without jumps gave 0.59-3.76x
Seen in QuestDB: 2246e55996 2024-06-24 Rewrites a `last` aggregate on the time column so that it reads from the end of the table. • 807cd23395 2026-01-05 Speeds up `min` and `max` on the time column by the order of its rows.

### questdb-027 — Scan backward when only the last rows are wanted
Lens: laziness · Source: QuestDB
Principle: A request for the last N matching rows can read from the end, stop after N matches, and then turn the result around.
Why it is faster: A forward scan must read everything, since it cannot know which matches are the last. The backward scan reads only the tail, and in a time-ordered store the tail is the part that is most likely in memory.
Applies elsewhere: Web / backend: Show the newest messages of a chat without a count of all. • Native / systems: Read the tail of a log file block by block from its end. • Audio / DSP / graphics: Draw the last seconds of a waveform from the end of its buffer. • Embedded: Send the last N events of a ring log on request.
Watch out: Formats that can only be decoded forward need start points for each block. The result must be turned around if the caller expects the stored order. Measured for this catalogue on a Ryzen 9 7900X: if no row matches it ran at 0.80-1.25x of a forward scan; testing whole blocks without jumps gave 1.71-6.79x
Seen in QuestDB: cfe1013664 2022-01-11 A negative limit on a time-ordered table scans backward and stops when enough rows are found. • a0547a14ae 2024-11-06 Uses the fast path for negative limits with a wildcard selection too.

### questdb-032 — Hold the newest rows back in a sorted side area
Lens: amortization · Source: QuestDB
Principle: If rows arrive slightly out of order, do not merge the newest ones into the main store yet. Keep them in a small area next to it, sort new rows into this area, and move only the old part, which later rows will hardly touch.
Why it is faster: A late row then changes the small area and not a large sorted file. Each row is written to its final place about once. The area is bounded, so the cost of sorting it is bounded too.
Applies elsewhere: Web / backend: Buffer events for some seconds before writing daily files. • Native / systems: Memory tables in front of sorted files. • Audio / DSP / graphics: Reorder buffers for note events or video frames. • Embedded: Hold sensor packets from several nodes for a moment, then append in order.
Watch out: Rows in the area must be readable by queries or the delay must be stated. The area must be durable if the commit was confirmed. The snippet sends very late rows through a full merge. Measured for this catalogue on a Ryzen 9 7900X: with rows from anywhere in one batch of 50 it wrote each row 2.36-10.6 times; in memory, merging in place from the first change was 1.12-7.64x as fast
Seen in QuestDB: a1fc23c6cf 2023-03-23 Keeps rows of applied log segments in a lag area up to a row limit when a later transaction may still reach into their time range. • fb0e64c11c 2023-04-04 When the data is in order, the lag is written directly behind the last partition, and a commit only has to mark its rows as visible. • 8d4e0e68b5 2023-11-28 Trims a full lag to a third of its limit, so that the next batches have room again.

### questdb-033 — Split a large sorted file before the changed part
Lens: amortization · Source: QuestDB
Principle: If a late row falls near the end of a large sorted part, leave the long prefix where it is and write only the tail as a new part. Join the pieces again later, in a quiet moment.
Why it is faster: Rewriting costs in proportion to the part, not to the change. With a split, the write is as long as the tail behind the insert point. Joining later pays the copy once for many late batches.
Applies elsewhere: Web / backend: Store long documents or lists in chunks, so an edit rewrites one chunk. • Native / systems: Pages in B-trees, ropes, segment files. • Audio / DSP / graphics: Edit lists that refer to pieces of the original audio. • Embedded: Append changed records to a new flash block, not rewrite the old ones.
Watch out: Each split adds files and seeks for readers, so the number must be limited. Rows with the same key as the cut must stay on one side when duplicates are removed. Measured for this catalogue on a Ryzen 9 7900X: in memory, merging in place from the first change ran at 0.61-1.70x of it; the split needs files that must not be overwritten
Seen in QuestDB: 979e508124 2023-05-11 Splits a partition on an out-of-order commit when the unchanged prefix is large enough, in absolute rows and in relation to the merged part, and later squashes the splits together.

### questdb-041 — Join dictionary columns by translating the codes, not by comparing text
Lens: caching · Source: QuestDB · Also: Lucene
Principle: Two tables can hold the same text under different codes. Translate each code of one side to the code of the other side once, store the result in an array, and compare integers from then on. A text that the other dictionary does not hold cannot match at all.
Why it is faster: Hashing and comparing strings for every row costs far more than reading an array by code. Each distinct value needs one text look-up. In a self-join both sides have the same dictionary, so the codes can be compared directly.
Applies elsewhere: Web / backend: Map category names to ids at the edge and compare ids inside. • Native / systems: Joins on dictionary-coded or interned columns. • Audio / DSP / graphics: Translate bone or parameter names to indexes once at load time. • Embedded: Map signal names of two modules to numbers at start-up.
Watch out: Codes are valid only for one version of a dictionary; new entries need a new look-up. The words in each dictionary must be distinct. Measured for this catalogue on a Ryzen 9 7900X: with ten times as many dictionary entries as rows it ran at 0.27-0.39x of hashing the text of each row. If all dictionaries are sorted, one merge maps every part to global codes, and the difference to the local code packs well.
Seen in QuestDB: 7feee4a824 2024-07-05 Self-joins on symbol columns compare the integer codes, because both sides use one dictionary. • f4005227b9 2025-11-10 A time join leaves out the search for a left row when its symbol is not in the dictionary of the right table. • b08c7b7139 2026-02-19 `CASE` on a symbol column looks up the codes of the constants once and then compares integers. • 8ac5ec1d5f 2026-04-09 Hash joins on symbol keys read the key through a record that translates codes from one table to the other. • f56e72425c 2026-09-30 Joins on symbol keys use a translation of codes with less memory, in a paged integer map. • Also seen in Lucene (lucene-003): e97145a1dd 2014-06-20 The map from global codes back to a segment names the first segment that has the term, wherever the merge meets it. If the first segment has most values, this saves much memory. • 3df97d3f0c 2017-07-14 The class for this map moves out and its building gets faster, as the title says; facets, joins and exports use it.

### questdb-042 — Keep the bounds of the last time bucket and test them first
Lens: caching · Source: QuestDB
Principle: When rows come nearly in time order, the next one usually falls in the same day, month or hour as the last. Store start and end of that bucket and run the calendar function only when a time falls outside.
Why it is faster: Rounding to a calendar unit in a time zone needs divisions, leap-year rules and a look-up of clock changes. The test against two bounds is two comparisons that are easy to predict.
Applies elsewhere: Web / backend: Date formatting and grouping of logs by local day. • Native / systems: Partition routing of time-ordered inserts. • Audio / DSP / graphics: Find the envelope segment or tempo section for the next sample. • Embedded: Convert ticks to calendar time and keep the day part.
Watch out: Random input misses each time and pays the extra test. Near clock changes a local bucket can consist of two separate ranges, so the stored range must be only the part that is surely valid. Measured for this catalogue on a Ryzen 9 7900X: on rows in random order it ran at 0.66-0.90x of a hash table for each row
Seen in QuestDB: 6c63556431 2026-10-06 Keeps the range of the last bucket in the floor function of time-zone aware `SAMPLE BY`. Calendar units and buckets near a clock change get no range or a narrower one, so they use the full function.

### questdb-047 — Put the source of a merged row in the top bit of its index
Lens: branching-fast-paths · Source: QuestDB
Principle: A merge plan says for each output row where it comes from. Store the row number and, in the top bit, which of two sources holds it. Copy loops use the bit as an index into a small array of base addresses.
Why it is faster: The merge of time stamps runs once and the plan is used again for each column. The choice of the source is then a read from a two-entry table and not a branch that changes at random. The entries stay one word wide.
Applies elsewhere: Web / backend: Apply one merge plan to several parallel arrays. • Native / systems: Merges of sorted column files. • Audio / DSP / graphics: Tag voice or buffer number in the top bits of a sample index. • Embedded: Pack bank number and offset in one word.
Watch out: Sign extension can spoil the row number; use unsigned shifts. More than two sources need more bits and leave fewer for the row. Measured for this catalogue on a Ryzen 9 7900X: with 1% new rows, or all new rows in one block, copying blocks from one source was 1.23-6.80x as fast
Seen in QuestDB: 6141f92657 2021-04-26 The merge index for out-of-order inserts carries the source in the top bit of the row number, and the merge copy loops for all column widths choose the address by that bit. • 414a8e396d 2023-09-05 Uses the same merge index to compute the exact length of merged variable-size columns before the copy.

### questdb-050 — Group by the base column and compute the derived keys afterwards
Lens: cpu-microopt · Source: QuestDB
Principle: If several group keys are functions of one column, such as `x`, `x - 1` and `x - 2`, then the column alone gives the same groups. Use it as the only key and compute the others for each result row.
Why it is faster: The hash key gets shorter, often short enough for a table with fixed keys, and hashing and comparing cost less for each row. The derived values are computed once for each group and not once for each row.
Applies elsewhere: Web / backend: Group by the date once and format year and month labels later. • Native / systems: Drop keys that depend on a primary key. • Audio / DSP / graphics: Batch draws by material id and look up its attributes later. • Embedded: Count by raw code and convert the unit in the report.
Watch out: The base column must be one of the keys, or the functions must be one-to-one; otherwise groups that should be joined stay separate. Overflow and nulls must behave the same in both places.
Seen in QuestDB: 6c5462ea5d 2025-09-26 Rewrites `GROUP BY` queries whose keys are simple expressions over the same column: the inner query groups by the column, and the outer one computes the expressions.

### questdb-051 — Take the shortest digits of a floating-point number as an integer, not as text
Lens: cpu-microopt · Source: QuestDB
Principle: To turn a double into a decimal, get the shortest digits and the power of ten as integers directly from the conversion algorithm. For numbers that are small integers, skip the algorithm.
Why it is faster: The common way prints the number and parses the text again: two loops over characters and a buffer for each value. The printing algorithm already has digits and exponent as integers before it writes a character. Whole numbers need only a comparison and a cast.
Applies elsewhere: Web / backend: Avoid `parseFloat(x.toFixed(n))` in hot loops. • Native / systems: Casts between floating-point and decimal columns. • Audio / DSP / graphics: Show rounded parameter values without building strings. • Embedded: Print sensor values from integer digits on small devices.
Watch out: The shortest digits are the usual reading of a number, not its exact binary value. NaN and infinity need their own answer, and the decimal type can be too small for the exponent. Measured for this catalogue on a Ryzen 9 7900X: for prices with two decimal places, scaling by a power of ten and back first was 2.26-3.31x as fast
Seen in QuestDB: 1fc8adc183 2026-02-20 Converts doubles to decimals through the digits and exponent of the Ryu algorithm and not through text. • 2a00bb4253 2026-02-22 Builds the decimal with one multiplication by a power of ten from a table, in place of work for each digit.

### questdb-065 — Test a set of prefixes as pairs of mask and value
Lens: simd · Source: QuestDB
Principle: To ask whether a code begins with one of several prefixes, shift each prefix to its place and store it with a mask of the bits that count. A code matches when `(code & mask) == value` for any pair. Prefixes of different lengths then need the same operations.
Why it is faster: One `and` and one compare for each pair work on a whole vector of codes, and the results are joined with `or`. There is no branch on the length of a prefix and no text comparison.
Applies elsewhere: Web / backend: Match addresses against a list of network ranges. • Native / systems: Routing tables with few entries; opcode decoders. • Audio / DSP / graphics: Test which quadtree or octree cells hold a Morton code. • Embedded: Hardware-like address filters for bus messages.
Watch out: For many prefixes, a trie or a sorted list of ranges is better than testing each one. A null value must not look like a real code. Measured for this catalogue on a Ryzen 9 7900X: with 100 or 1,000 prefixes a table by the top 12 bits was 4.13-39.7x as fast, with 16 prefixes 1.28-1.61x
Seen in QuestDB: d1b5d68efc 2021-07-13 Added a native filter for latest rows by geohash: it takes a list of prefix and mask pairs, tests all of them against a vector of hashes and keeps the matching rows. • 36c569f52d 2021-08-13 Makes the filter work for hashes of all storage sizes.

### questdb-068 — Use a table made for the exact key width, with zero as the empty mark
Lens: memory-layout · Source: QuestDB
Principle: If the key fits into 2, 4 or 8 bytes, store key and value side by side in the slot and compare keys as one integer. Let the key zero mean "empty", and keep the real key zero in a place of its own.
Why it is faster: There is no offset to follow, no stored length and no loop over key bytes, so a hit costs one cache miss. Two-byte keys can index an array directly and need no hash. A separate state byte for each slot is not needed either.
Applies elsewhere: Web / backend: Typed arrays in place of `Map` for integer keys. • Native / systems: Group-by and join tables, id sets. • Audio / DSP / graphics: Tables keyed by packed colours, edges or voxel positions. • Embedded: Direct tables for 8-bit or small 16-bit keys.
Watch out: Large values make the slots wide and the scan over empty slots slow; go over to an indirect layout then. Iteration order is no longer the order of insertion. Measured for this catalogue on a Ryzen 9 7900X: with only 10 keys, keys and sums in two arrays were up to 1.47x as fast; 16-bit keys are better used as array index, 1.58-5.74x
Seen in QuestDB: 95e5cf3a3d 2024-01-15 Added maps for keys of up to 8 and 16 bytes with the entry in the slot, and a choice by the size of key and value. • 76d34b49ec 2024-01-31 Added maps for keys of up to four and two bytes; the last one is a plain table that is addressed by the key. • 1583b84286 2025-12-03 Limits these maps to keys with a single column.

### questdb-087 — Let the requesting thread wait briefly before it takes tasks back
Lens: scheduling · Source: QuestDB
Principle: A thread that split its query into tasks can also run them. If enough tasks are already running on other workers, it should wait for their results and not start a long task itself. If nobody takes the tasks, it does them.
Why it is faster: Results are usually needed in order. If the owner is busy with a late task, finished early results wait for it and the query takes longer. When all workers are busy elsewhere, taking the tasks itself keeps the query going. The number of started tasks shows which case it is.
Applies elsewhere: Web / backend: Let the main thread merge results and leave the chunks to workers. • Native / systems: Fork-join pools and parallel scans with ordered output. • Audio / DSP / graphics: The render thread waits for jobs before it helps with one. • Embedded: On two cores, wait a moment for the other before taking its job.
Watch out: Spinning burns a core, which harms a machine that is already full; limit it by time. Tasks that started and then hang must not hold the owner forever. Measured for this catalogue on a Ryzen 9 7900X: with fewer or busy workers the query ended later, at 0.55-1.00x of the speed of always helping; it won with free workers and a short ring
Seen in QuestDB: f7c8afda6e 2024-05-29 Added a work stealing strategy that counts started tasks: the query owner spins for a while and steals only if too few tasks are in progress. A comment names latency on large multicore machines as the goal. • 81437b1185 2026-01-11 Adds a configured time limit for this spinning.

### questdb-089 — Give the queue slot back before you run the task
Lens: scheduling · Source: QuestDB
Principle: If results may arrive in any order, a worker needs the queue slot only to learn what to do. Copy the few words, release the slot, then do the work and count it down.
Why it is faster: In a ring queue a slot can be used again only when all slots before it are free. One slow task then blocks the whole ring, and producers and other queries wait. With an early release the ring holds only tasks that are not started yet.
Applies elsewhere: Web / backend: Acknowledge a queue entry early if a repeat is handled elsewhere. • Native / systems: Thread pools with a shared ring; request dispatchers. • Audio / DSP / graphics: Job queues where long and short jobs are mixed. • Embedded: Copy a message out of a mailbox and free the mailbox at once.
Watch out: Buffers for the result can no longer live in the slot and need their own owner. An error after the release must still count down, or the query waits forever. If the order matters, keep the slot. Measured for this catalogue on a Ryzen 9 7900X: with tasks of one length it changed nothing; with a ring of 256 places and one long task in 20 all work ended at the same time
Seen in QuestDB: b06bd2a94e 2026-02-17 Added an unordered kind of parallel scan for `GROUP BY` and top-K: workers read the frame number, release the queue slot at once, and signal the end by a latch. The commit contains a benchmark for the blocking at the head of the queue.
