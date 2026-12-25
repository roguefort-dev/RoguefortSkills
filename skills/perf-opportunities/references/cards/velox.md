# Velox — technique cards (16)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### velox-NNN " velox.md

### velox-002 — Fill an open-addressing table less when many lookups miss
Lens: algorithms · Source: Velox
Principle: A lookup for a key that is not there goes on until it meets a free slot. With linear probing the length of that walk grows very fast near a full table, so lower the fill limit when misses are common.
Why it is faster: Full slots form long runs, and a miss has to walk to the end of its run. A little more memory shortens the runs a lot. Past the point where the table falls out of a cache level, a lower limit costs more than it saves.
Applies elsewhere: Web / backend: Deny lists and duplicate checks, where nearly every key is new. • Native / systems: Hash joins with a selective build side. • Audio / DSP / graphics: Hash grids for collision tests, where most cells are empty. • Embedded: Choose the fill limit from the RAM left, and measure misses, not hits.
Watch out: Both limits give the same answers; only memory and speed change. Capacities that double move between half the limit and the limit, so measure at both ends. Measured for this catalogue on a Ryzen 9 7900X: no gain (0.81-1.02x) where the number of keys gives both limits the same table size; otherwise it costs twice the memory
Seen in Velox: 90cf0b6fcb 2025-06-17 Lowers the load factor of the join and group-by table from 0.875 to 0.7. The message gives a simulation: at 7/8 full a probe visits 2.88 buckets on average, 1.88 with double hashing, and it puts the best load factor at about 0.7. Queries that mostly miss suffer most from a full table.

### velox-003 — Choose array, packed key or general hashing from the key ranges seen so far
Lens: algorithms · Source: Velox
Principle: Track the range or the distinct values of each key column. If the product of the ranges is small, combine the keys into one number and index an array with it; if it still fits a machine word, hash and compare that one number; otherwise compare the keys one by one.
Why it is faster: An array index needs no hash, no compare and no collisions. One packed word replaces a compare per column. The ranges cost a check per value, and a value outside them forces a new layout of the table.
Applies elsewhere: Web / backend: Counters per status, country and hour: an index instead of a map with a text key. • Native / systems: Group-by, joins, and state machines with several small enums. • Audio / DSP / graphics: Bin by quantised pitch, velocity and channel. • Embedded: Replace a hash by an index if the product of the ranges fits in RAM.
Watch out: Check the product of the spans for overflow before it is used, and set a limit that keeps the array inside a cache you can afford. One far-away value can make a range useless; keep distinct values as a second choice. Measured for this catalogue on a Ryzen 9 7900X: no gain (0.93-1.2x) for 30,000 x 30,000 values; with ranges known before, a plain array (duckdb-001) is mostly faster, 0.74-3.24x
Seen in Velox: 719915b91b 2021-08-08 The first import has three modes in velox/exec/HashTable.h: a general hash, an array for up to 2M entries (16 MB of pointers), and a normalized 64-bit key. Each key column keeps its range or its distinct values, and the table picks its mode from them. • 3792f28188 2023-09-05 A growing table in normalized-key mode does not compute the normalized keys again.

### velox-004 — Read short strings as integers so that number code can handle them
Lens: algorithms · Source: Velox · Also: .NET
Principle: A string of up to seven bytes fits in a 64-bit number together with its length. Give each length its own range of numbers; ranges, sets and packed keys made for integers then work for these strings as well.
Why it is faster: One integer replaces a pointer, a length and a byte loop. Codes, flags and short names are common keys, and most of them are this short. Longer strings still need the general path.
Applies elsewhere: Web / backend: Country, currency and language codes as map keys. • Native / systems: Keywords in a parser, column values with few letters. • Audio / DSP / graphics: Four-character chunk and format tags. • Embedded: Compare command words with one integer compare.
Watch out: The numbers sort first by length and not as text does. The snippet uses a dense numbering of all strings by length, which is simpler to state than a length field in the high bits; both keep "a" and "\0a" apart. It needs 57 bits for 7 bytes, so use a 64-bit type. Measured for this catalogue on a Ryzen 9 7900X: for 4-byte codes only 1.18-1.40x with the length on top and 1.07-1.23x with dense numbers; codes of 1 or 2 bytes are fastest as an array index, 4.87-6.48x
Seen in Velox: 719915b91b 2021-08-08 velox/exec/VectorHasher.h of the first import maps strings of up to 7 bytes to a 64-bit integer, with a separate range for each size, so that leading zero bytes count. Its largest range for a normalized key is 59 bits: 56 of data and 3 of length. • Also seen in .NET (dotnet-104): 64e7991a12 2019-09-12 Widened the existing integer keys for JSON property names from the first six bytes plus two bytes of length to the first seven bytes plus one byte for the length, so that names of up to seven bytes fit completely.

### velox-009 — Combine values in pairs so that an interpreted function sees large batches
Lens: algorithms · Source: Velox
Principle: Folding a list one value at a time calls the user's function n times with one value. If the function is associative, combine neighbours, then the results, and so on; that takes about log2(n) calls, each on a whole batch.
Why it is faster: The number of evaluated pairs is the same, but the fixed cost of a call is paid log2(n) times and not n times. It is the usual way to run a dependent loop on a machine built for batches.
Applies elsewhere: Web / backend: Merge many partial results through one bulk call per round. • Native / systems: User-defined aggregates, tree reductions on a cluster. • Audio / DSP / graphics: GPU reductions, downsampling by halves. • Embedded: Merge sorted runs in pairs with one DMA job per round.
Watch out: The order of the operands is kept here, but the grouping changes: floating-point sums differ in the last digits, and a function that is not associative gives another result. Measured for this catalogue on a Ryzen 9 7900X: with thousands of short lists, one call for the next value of all lists (duckdb-108) is 3.3-13x faster; walking the tree for single values won except for medium-sized lists
Seen in Velox: b56ad89ab0 2023-09-13 reduce_agg evaluates its lambdas log2(n) times instead of n times: 1.11 s to 5.20 ms without groups and 1.14 s to 13.67 ms with groups. A built-in sum takes 1.72 and 1.75 ms. Sorted input is not supported in this form.

### velox-026 — Find bits that never change with one OR and one AND over the data
Lens: algorithms · Source: Velox
Principle: The OR of all values shows which bits are ever 1, the AND which are always 1. Where both agree the bit is constant: store it once, and leave those positions out of every search and every decode loop.
Why it is faster: One cheap pass can remove a large part of a search whose cost grows with the square of the width. In decoding, the constant part is folded into one OR instead of a stream of its own.
Applies elsewhere: Web / backend: Compact ids that share their high bits. • Native / systems: Integer compression, frame-of-reference coding. • Audio / DSP / graphics: Channels that never use all bits. • Embedded: Pack a sensor value into the bits that move.
Watch out: Constant bits in the middle of the range stay inside it. One outlier makes the range wide again; block-wise ranges help. Measured for this catalogue on a Ryzen 9 7900X: saves nothing with one value far off, needs 19 bits against 15 for multiples of 100 (tantivy-105) and one bit more than duckdb-070 for rising numbers
Seen in Velox: e647cd3d18 2026-09-16 The search for the best split of integers into bit fields runs only over the active range, constant parts are stored once: 233.3 to 174.8 ns per value on average over three rounds, and also fewer bits per value (7.7931 to 7.7314). • 07fd55cb3f 2026-09-16 In decoding, sections with a constant are read once and merged into the write of the first section, instead of filling and combining 4,096 copies per step.

### velox-031 — Cut a range out of encoded data without decoding it
Lens: algorithms · Source: Velox
Principle: To take rows from a run-length stream, keep the whole runs at both ends and store beside them how many rows to skip and how many to deliver. Sums and counts over a range can be computed per run in the same way.
Why it is faster: The cost depends on the number of runs and not of rows, and the packed run lengths can be copied as they are. Trimming the first and last run exactly would mean packing them all again.
Applies elsewhere: Web / backend: Cut a compressed log by whole blocks plus an offset. • Native / systems: Column files, rope and piece tables. • Audio / DSP / graphics: Trim audio at packet borders with a skip count. • Embedded: Send a stored block with a start offset.
Watch out: Repeated slices stack wrapper on wrapper unless they are merged. Readers have to know the wrapper. Measured for this catalogue on a Ryzen 9 7900X: 1.0-2.9x as fast as exact cutting; a view that copies nothing is mostly a little faster, 0.75-1.4x of the copy
Seen in Velox: a6a7a19d44 2026-09-01 Slicing keeps the runs at the edges whole and adds a wrapper with the offset if the range does not end at runs; the wrapper costs a few bytes, as a comment in the diff says. • 5a98cfe198 2026-09-01 Adds the wrapper encoding. • 2aea5e5719 2026-11-19 The number of elements in a slice of arrays is the sum of their lengths, taken run by run or by one multiplication if all lengths are equal.

### velox-049 — Look into a compressed row set per batch and do not expand it first
Lens: laziness · Source: Velox
Principle: A set of row numbers stored as sorted arrays, runs and bitmaps can stay in this form. For each batch, find the container and mark the rows of this range directly in the batch's bitmap.
Why it is faster: Expanding the set to a list takes eight bytes per row and a pass over everything, even over parts that are never read. A binary search and a few fills give the same result.
Applies elsewhere: Web / backend: Keep range lists of selected rows as ranges. • Native / systems: Deletion vectors, bitmap indexes, free lists. • Audio / DSP / graphics: Mute regions of a track applied per block. • Embedded: Bad-block lists tested by sector range.
Watch out: Searching needs sorted, non-overlapping content, so check data that comes from outside. If the set is dense and read in full, a plain bitmap is as good. Measured for this catalogue on a Ryzen 9 7900X: 0.91-1.39x when all batches are read and 1 in 1,000 rows is deleted; remembering the place in the container gives 2.47-5.4x there
Seen in Velox: 992cf2e58b 2026-11-02 Deleted rows of a file are kept in the containers of the file format; with half of 1M rows deleted, the expanded list took 4 MB, a sort and about 5 ms. The reader now rejects containers that are not sorted, which it used to accept. • 1e11aefa3c 2026-11-02 The writer goes over sorted positions once and writes the containers directly; the sort and two passes over maps had been about 80 % of the time. The output is the same byte for byte. • 753518ed2d 2026-12-20 Two sparse array containers are merged as arrays instead of through a bitmap of 65,536 bits.

### velox-070 — Manage a disk cache in large regions with counts that fade
Lens: caching · Source: Velox
Principle: Divide the cache file into regions of many megabytes. Count reads per region, reduce all counts from time to time, and when space is needed clear a whole region with a low count that nobody is reading.
Why it is faster: No free list for small holes is needed, writes are sequential, and the bookkeeping is a few numbers per region. Fading lets regions that were popular long ago go.
Applies elsewhere: Web / backend: Cache storage by month or chunk instead of per item. • Native / systems: Disk caches, log-structured stores. • Audio / DSP / graphics: Tile caches on disk. • Embedded: Flash erase blocks as the unit of eviction.
Watch out: Popular entries in a cold region are lost with it. The rate of fading in the snippet is an example. Measured for this catalogue on a Ryzen 9 7900X: when popularity shifts slowly, 84% of bytes came from far away against 50%; starting new regions at the average count gave 52%, evicting the region read longest ago 51%
Seen in Velox: 1ecf036601 2021-12-23 The file of the disk cache consists of regions; a region is the unit for eviction, pins and access counts, and older counts decay. • 5c4903fe2c 2024-05-08 A fix: with large scores the sum for the average overflowed, no region qualified and nothing could be written any more.

### velox-080 — Copy a fixed number of bytes and mask off what is too much
Lens: branching-fast-paths · Source: Velox · Also: Skia
Principle: For short strings, always load the largest inline size and clear the bytes past the real length. Do this for a group of strings after one test that all of them are short.
Why it is faster: A copy with a variable length is a call with several branches that are hard to predict, since the lengths vary. A fixed-size load and a mask have none.
Applies elsewhere: Web / backend: Fixed-width records in binary protocols. • Native / systems: String columns, varints, small tuples. • Audio / DSP / graphics: Copy a full vector of samples and fade the rest. • Embedded: Load a whole word and mask it instead of single bytes.
Watch out: Reading past the end needs padding behind the buffer. The masked bytes must really be zero if handles are compared as integers. Measured for this catalogue on a Ryzen 9 7900X: only 1.92-2.27x when half of the texts are longer than 12 bytes, against 5.37-9.52x for short ones
Seen in Velox: 3355f492ab 2023-10-17 The direct string reader handles eight consecutive short strings together with copies of fixed size and bit operations. Together with a second change in the same commit it saves 30 % CPU time on a typical query. A first landing on the same day was reverted. • Also seen in Skia (skia-069): fb3beb0591 2018-06-18 Loads 8 characters and masks them for short JSON strings that are not at the end of the input; about 19% faster on a workstation and 5% on a Pixel C. • 0edad3e46d 2018-08-13 Inlines the string comparison in JSON lookups; around 5% of the loading time of animation files.

### velox-092 — Visit one source column at a time, even if the output is ordered by row
Lens: cpu-microopt · Source: Velox
Principle: To turn many columns into rows of key and value, do not read across all columns for each row. First compute from counts where each row begins, then walk column by column over the set bits of its presence bitmap and write each value to its place.
Why it is faster: Reading a hundred columns side by side needs a hundred open cache lines and prefetch streams. One column after the other is a plain forward read; the writes go to known places. Going from set bit to set bit also avoids a test for each row.
Applies elsewhere: Web / backend: Pivot tables: process one series after the other. • Native / systems: Transposes, feature stores, column-to-row output. • Audio / DSP / graphics: Interleave channels by blocks and not sample by sample if there are many. • Embedded: Read one flash page completely before the next.
Watch out: The rows are written in several visits, so the output must fit the cache too; for very long outputs work in blocks of rows. If nearly every value is present, plain row order can be faster. Measured for this catalogue on a Ryzen 9 7900X: with 97% of the values present 0.36-0.77x of row order; testing each value instead of visiting the set bits ran at 0.11-1.29x
Seen in Velox: 208603fb30 2023-09-22 Flat map decoding for simple values: a bitmap in row order is filled column by column, its set bits give the size and the order of the copies; 4 to 5 times faster. • 5906234195 2024-03-18 A reader for merged flat maps copies values in batches and in an order that suits the cache; the title says 3 times faster. • 1bad4cfb39 2024-04-16 The selective reader goes through presence bits and values one child at a time and reuses its vectors.

### velox-094 — Turn day numbers into dates with a fixed row of multiplications
Lens: cpu-microopt · Source: Velox · Also: .NET
Principle: Let the year begin in March, so that the leap day is the last day and month lengths follow a linear rule. Then century, year, month and day come out of a few multiplications, shifts and remainders, without tables, loops or branches.
Why it is faster: Every step has a known short latency, and no branch depends on the date. A search for the year with a correction loop has both. The fixed sequence can also run in vector lanes.
Applies elsewhere: Web / backend: Group events by month, format many timestamps. • Native / systems: Databases, log processing, file systems. • Audio / DSP / graphics: Not common; the same trick gives bar and beat from a tick count. • Embedded: Clock displays without a library, if 64-bit products are cheap.
Watch out: The multipliers are exact only in a limited range; keep a check and a fallback, as the project does. Negative day numbers need the shift to a positive base first. Measured for this catalogue on a Ryzen 9 7900X: one date at a time only 0.33-1.0x of the closed formula (ares-096); within 200 years a table (duckdb-100) is 1.1-2.9x faster
Seen in Velox: 7b55920934 2026-05-05 Date conversion with the algorithm of Neri and Schneider: 2.95 to 3.81 times for day number to date, 1.16 to 25.1 times for the reverse. Values outside the exact range keep the old code. • 9edecbb1f9 2024-06-11 Before that, a call to the C library's timegm in date_trunc was replaced by own code: 140.78 to 4.46 CPU days for some queries. • Also seen in .NET (dotnet-119): 85beaecef7 2022-07-31 Computed year, month, day and day of the year from the tick count this way. The title gives 30% for these properties. • bf17dd65ff 2022-08-06 Worked further on the year and day-of-year properties a few days later.

### velox-097 — Skip difference-coded values by adding up the differences
Lens: cpu-microopt · Source: Velox
Principle: To skip values that are stored as differences, only the last value matters. Add the differences without computing the values between, and if a block has one constant difference, multiply it by the count.
Why it is faster: Rebuilding each value makes every step wait for the one before. A plain sum can run in parallel lanes, and a constant block costs one multiplication.
Applies elsewhere: Web / backend: Seek in delta-coded time series. • Native / systems: Posting lists, column readers, log offsets. • Audio / DSP / graphics: Skip frames in a delta-coded animation track. • Embedded: Jump over logged samples in flash.
Watch out: The sum must wrap in the same way as the decoder does. For long skips stored values at block starts are better still. Measured for this catalogue on a Ryzen 9 7900X: 0.87-2.34x for skips of about 10 values; keeping the first value of each block (rocksdb-059, 8 bytes) is 1.28-172x faster for longer skips
Seen in Velox: 512d2409a4 2026-08-27 Skipping in the Parquet delta decoder: constant miniblocks by a multiplication, whole miniblocks by a sum without the chain of dependences, the rest through the batched decoder. The message has a title only; this is from the diff.

### velox-107 — Process packed 4-bit values as two vectors, the even and the odd ones
Lens: simd · Source: Velox
Principle: Vector units have no 4-bit lanes. Load bytes that hold two values each, take the high halves with a shift and the low halves with a mask, compute on both, and join them again.
Why it is faster: 32 bytes give 64 values in a few operations, without unpacking to a wider layout in memory. Rare values that do not fit into 4 bits are marked by the largest code and handled one by one.
Applies elsewhere: Web / backend: Not common; bit-packed columns in the browser work the same way. • Native / systems: Sketches, 4-bit quantised vectors, nibble maps. • Audio / DSP / graphics: 4-bit palettes and block-compressed weights. • Embedded: Two BCD digits or two samples per byte in one 32-bit word.
Watch out: If the two inputs have different baselines, add them before the maximum, as the project does; the snippet assumes equal ones. A sketch smaller than one vector still needs the scalar code. Measured for this catalogue on a Ryzen 9 7900X: only 1.6-3.8x for 16 counters, where the same split in 64-bit words was 1.7x faster in the native build
Seen in Velox: f83270fc35 2024-04-10 Merging of compact cardinality sketches, which store 4-bit differences from a baseline and a short list of overflows: 4, 2.5 and 25 times in microbenchmarks for 11, 12 and 16 hash bits, and 2 to 3 times end to end.

### velox-108 — Compute whole vectors and ignore the lanes that were not selected
Lens: simd · Source: Velox
Principle: If writing a value for an unselected row does no harm, process every vector that has at least one selected row completely. Only the check for errors looks at the selected lanes.
Why it is faster: Picking single rows costs a branch or a scatter per row; a full vector costs the same for one or all lanes. Vectors without any selected row are skipped.
Applies elsewhere: Web / backend: Fill a whole page of results and hide the filtered ones. • Native / systems: Selection vectors, masked arithmetic, SQL expressions. • Audio / DSP / graphics: Shade all four pixels of a quad. • Embedded: Process whole words of flags.
Watch out: The operation must not trap or have side effects on unselected input: no division by a possible zero, no memory access through an unselected index. Measured for this catalogue on a Ryzen 9 7900X: below about 10% selected rows, visiting the set bits (polars-116) is 1.0-2.2x faster
Seen in Velox: 39d5706c70 2022-10-13 Integer keys are checked and scaled with vector instructions, and ids of rows that are not selected are written as well; a helper visits only batches with at least one selected row.

### velox-154 — Read small files completely with the first request
Lens: io · Source: Velox
Principle: If a file has at most a few megabytes, fetch all of it at once and serve header, index and data from memory. If the layout is known from elsewhere, use it and skip the discovery reads.
Why it is faster: Each dependent read waits for the one before: the tail tells where the index is, the index where the data is. For small files these round trips take longer than the transfer.
Applies elsewhere: Web / backend: Inline small resources in the first response. • Native / systems: Object stores, file formats with footers. • Audio / DSP / graphics: Pack small assets into one file. • Embedded: Read a small configuration block whole.
Watch out: If only one column of the file is wanted, this reads too much. A layout from outside can be old, so check it against the file. Measured for this catalogue on a Ryzen 9 7900X: one 20 KB part of a 5 MB file took 80 ms against 61; at 1 ms to the first byte it is slower from 400 KB on
Seen in Velox: 819b146900 2026-06-15 Files up to a threshold (4 MB by default for batch jobs) are read once; before, a file with N stripes took 1 + N requests. The message says that another reader of the project already did this. • 6de3b6ddbb 2026-02-26 A caller that knows the file layout can pass it in, and the reads that only find the footer fall away.

### velox-156 — Join only those reads that are about equally likely to be used
Lens: io · Source: Velox
Principle: Track how often each column is really read after it was requested. Put requests into classes of similar frequency, join them within a class, fetch the frequent class ahead, and the others at first use.
Why it is faster: One request for frequent and rare columns together brings many bytes for nothing. Separate requests for each column cost too many round trips.
Applies elsewhere: Web / backend: Bundle code by how often routes need it. • Native / systems: Column scans, readahead in databases. • Audio / DSP / graphics: Group assets that are used together. • Embedded: Keep hot settings in one page, rare ones in another.
Watch out: The limits in the snippet are examples. New columns have no history; treat them as frequent. Counts must be kept per query shape or they mix. Measured for this catalogue on a Ryzen 9 7900X: no gain if all columns are always used; if all are rarely used, join only the frequent class: 0.6-0.9 MB for a group instead of 7.9-10.7
Seen in Velox: 2b90ad2698 2022-01-25 The cached input divides requests by access frequency and by where the data is (memory, local disk, remote), and joins loads inside these classes. The densest class is scheduled ahead if threads are available; the others load at first use.
