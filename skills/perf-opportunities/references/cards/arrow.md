# Apache Arrow — technique cards (26)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### arrow-NNN " arrow.md

### arrow-001 — Take the count from the finished bitmap, not inside the loop that makes it
Lens: algorithms · Source: Apache Arrow
Principle: If a loop both writes flag bits and counts them, drop the counter and count the ones of the finished bitmap with popcount.
Why it is faster: The first loop loses a branch and a second output, which often is what kept it scalar. The extra pass reads one bit per element, so it is a small part of the total.
Applies elsewhere: Web / backend: Validate a list into a bitmap and get the number of failures from it. • Native / systems: Mark reachable blocks first and compute the live count from the mark bits. • Audio / DSP / graphics: Count covered pixels from the finished mask. • Embedded: Derive the number of active channels from the enable word.
Watch out: This helps when the count is only needed at the end. Clear the unused bits after the end, or count with the exact length.
Seen in Apache Arrow: 723fa67093 2026-12-16 Removed the null counter from two loops that convert NumPy masks and values to bitmaps and calls the bitmap counter afterwards. It was changed together with the packed bit generation; for both together the message lists 34.0 to 3.2 ms, 45.1 to 6.6 ms and 45.7 to 6.6 ms.
Where it doesn't help: while the loop still jumps for each value: it gained nothing, 0.79-1.13x; it pays only once the bits are written without a jump

### arrow-002 — When looking for the n-th hit, scan in strides of the hits still missing
Lens: algorithms · Source: Apache Arrow
Principle: To find where the `n`-th marked element is, note that `k` slots can hold at most `k` marks. So scan as many slots as marks are missing, sum them without a test, and repeat.
Why it is faster: The search loses its exit test per element. Each stride is a plain sum that vectorizes. If the target is reached, it is exactly at the last slot of the stride.
Applies elsewhere: Web / backend: Find the position of the n-th line end in a chunk. • Native / systems: Locate the n-th free block in a flag array. • Audio / DSP / graphics: Skip to the n-th onset marker in a frame list. • Embedded: Find the n-th sync byte in a captured buffer.
Watch out: Near the target the strides get short, and with rare marks this degrades to one-slot strides. Add a minimum block size with a second look for that case if it matters.
Seen in Apache Arrow: 875e4df48e 2024-05-13 Finds the end of a number of nested records this way in Parquet's record reader. The message says that the function took half of the time for nested types and that some cases, such as one long remaining record, may be a bit slower.
Where it doesn't help: for few hits wanted at a time, about 10: use `folly-155` (Find the k-th set bit with bit deposit); level by level ran up to 3.33x faster; words with bit deposit instructions were often faster for short requests, up to 25x

### arrow-007 — Find good encoder settings on a sample, then try only the winners per block
Lens: algorithms · Source: Apache Arrow · Also: libjxl
Principle: First level: run the full search over all settings on a few values of a few blocks, and count which settings win. Second level: for each real block, compare only the handful that won most often.
Why it is faster: The search costs settings times values. Sampling cuts the values and the short list cuts the settings, while each block still gets a choice.
Applies elsewhere: Web / backend: Pick a compression level per tenant from a few responses. • Native / systems: Choose filter types for image rows from a short list. • Audio / DSP / graphics: Select a predictor or a window length per frame out of the winners of the first frames. • Embedded: Choose a baud rate or gain setting from a short training phase.
Watch out: The result can be larger than with a full search, never wrong. Data that changes its nature after the sample needs a new one, so repeat the sampling at intervals. If inputs fall into known kinds, keep a short list of winning settings for each kind, always with one general setting in it.
Seen in Apache Arrow: 875cd2ed9b 2026-10-12 The encoder looks at a few values from about eight blocks in each interval and tries all pairs of exponent and factor on them. It keeps a short list, and each block then picks from this list, again on a sample. • Also seen in libjxl (libjxl-012): 95246e5387 2024-08-29 The slowest lossless setting first tests how well palettes work for the image and then runs trials for that kind. On 84 images the mean speed goes from 0.004543083 to 0.02237144 megapixels per second of real time, with a mean size of 3.488567 compared with 3.488910 bits per pixel before.
Where it doesn't help: for choosing among 24 colour transforms of a whole picture: use `meshopt-031` (Decide per-stream settings from a sample of blocks); a probe that names 4 of them gave 3.74-8.87x, deciding on every eighth part 6.01-16x at the same size • if output up to 5% larger is acceptable: trying the few candidates on 32 values of each block instead of all was another 2.05-4.76x faster

### arrow-011 — Count distinct values by sorting a copy and measuring runs
Lens: algorithms · Source: Apache Arrow
Principle: Sort the values and walk over runs of equal neighbours. Each run gives one value and its count, and no hash table is needed.
Why it is faster: The sort works in place on a compact array, and the scan is sequential. A hash map with a node or slot per distinct value misses the cache when many values are distinct.
Applies elsewhere: Web / backend: Find the most frequent identifiers in a batch of log lines. • Native / systems: Count symbols after sorting a relocation table. • Audio / DSP / graphics: Find the most common colours of an image. • Embedded: Find repeated readings with a small in-place sort and no heap.
Watch out: With few distinct values and many repeats, a small hash table or counter array is better. NaN needs a fixed place in the order, or runs break apart.
Seen in Apache Arrow: 22bebf8278 2021-04-15 Rewrote the mode kernel this way for floats and for integers with a wide range, and kept counter arrays for narrow ranges. The message reports about 2 times the speed and says that the map only won with more than 100 repeats per value.
Where it doesn't help: for columns whose values repeat often: use `clickhouse-064` (Store a one-word state in the table slot that would hold its pointer); a hash table with the count in the slot ran 2.22-6.25x faster

### arrow-017 — Sort by the first key and visit the next key only inside ties
Lens: algorithms · Source: Apache Arrow
Principle: Sort all rows by column one. Then find ranges of equal values and sort only these ranges by column two, and so on.
Why it is faster: Each sort compares one typed column in a tight loop, without a jump to "the next key" in the comparison. Ranges with one row need no further work, so later columns are barely read.
Applies elsewhere: Web / backend: Sort a result by status, then date, then name. • Native / systems: Sort suffixes or records by their leading bytes first. • Audio / DSP / graphics: Sort draw calls by shader, then by material inside equal shaders. • Embedded: Sort events by priority, then by time inside each priority.
Watch out: With few distinct values in the first columns and many keys, the ranges stay long and all columns are sorted almost in full; compare all keys at once in that case. Treat nulls and NaN as ranges of their own.
Seen in Apache Arrow: 8ae596a9b6 2020-12-14 Added this for record batches with up to about 8 sort keys; more keys go to a sort that compares all keys at once. The largest gain in the message's table is 265%, for 8 integer keys. One row lost 11%, a batch with a single narrow key.
Where it doesn't help: when the first column rarely ties: use `highway-006` (Sort indices by packing key and index into one wide integer); it gained only 1.22-1.46x; sorting its value packed beside the row number was 1.12-1.42x faster

### arrow-018 — Compare nested columns by ranges and not element by element
Lens: algorithms · Source: Apache Arrow
Principle: If the offsets of two list columns differ by a constant, all lists have equal lengths. The items can then be compared as one long range, with one call.
Why it is faster: The call per element, with its type dispatch, is made once for the whole range. The range itself can go to a memory comparison.
Applies elsewhere: Web / backend: Compare two versions of a document tree by hashing runs of siblings. • Native / systems: Compare extents, not blocks, when verifying a copy. • Audio / DSP / graphics: Compare whole parameter blocks between frames. • Embedded: Verify flash against an image by sectors.
Watch out: Null entries may hide different data under them, so skip those ranges. Floats need their own comparison if NaN or signed zeros count as equal or unequal by option.
Seen in Apache Arrow: 9fadd56b0c 2020-11-23 Rewrote array comparison to work on ranges with one dispatch per range. The top rows of the message's table show 12490% more items per second for structs and 6001% for booleans, both without nulls. Lists with some nulls lost up to 52%. • 1567be0d74 2025-02-04 Compares runs of the same child in sparse unions in one step, where each element had made its own comparison.
Where it doesn't help: for columns that differ early, since all lengths are compared first: comparing the lengths in blocks of 512 was another 1.05-8.24x faster

### arrow-024 — Reject a whole folder with one test
Lens: algorithms · Source: Apache Arrow
Principle: Store files and their common folders in depth-first order and note for each folder where its subtree ends. Evaluate the condition at the folder and jump over the subtree if it can not hold.
Why it is faster: The condition is evaluated once for each distinct prefix and not for each file. With thousands of files per folder nearly all tests disappear.
Applies elsewhere: Web / backend: Permission checks on nested resources. • Native / systems: Cull an object hierarchy by bounding volumes. • Audio / DSP / graphics: Skip a muted group with all of its tracks. • Embedded: Skip a whole module in a tree of configuration settings.
Watch out: A test at the folder may only reject if it is certain for everything inside. The order and the end positions have to be built again when files change.
Seen in Apache Arrow: 26fc75157a 2021-03-12 Sorted the partition expressions of a file dataset into such a forest and walks through it when a filter selects files. A filter that is always true skips the walk.
Where it doesn't help: with one file in each folder and a filter that rejects no upper folder: it ran at 0.66-1.02x of testing each file • from about 10 files in a folder on: folders that hold ranges of files ran 1.28-26.2x faster than files as nodes

### arrow-026 — Keep the lookup table of a growing union and add to it
Lens: algorithms · Source: Apache Arrow
Principle: When many partial dictionaries are merged one after the other, keep the hash table of the union between the steps. Produce the final list only at the end.
Why it is faster: If the union is finished after every step and taken in again at the next, all earlier entries are hashed each time, which grows with the square of the number of parts. With the open table each input entry is hashed once.
Applies elsewhere: Web / backend: Merge label sets from many shards. • Native / systems: Merge symbol tables of object files. • Audio / DSP / graphics: Merge palettes or materials of many tiles. • Embedded: Add identifiers to one table while logs arrive.
Watch out: The maps from old to new numbers stay valid only if the union never reorders its entries. The table stays in memory during the whole merge.
Seen in Apache Arrow: ec41209ea0 2023-12-23 Keeps one unifier across the chunks of a dictionary column and asks for the result only when it is needed. With a single dictionary no unifier is made at all.
Where it doesn't help: for a large dictionary with few rows, such as 100,000 words for 500 rows: use `datafusion-093` (Compact the dictionary when a slice refers to only a few of its values); looking up the text of each row ran 100x faster; cutting the dictionary down first gave 51.8-68.8x over this

### arrow-032 — Find the end of a document by its structure only
Lens: algorithms · Source: Apache Arrow
Principle: To cut a stream into documents it is enough to follow nesting and quotes. Leave checking numbers, names and values to the parser that reads the piece later anyway.
Why it is faster: The cut needs no values, no allocations and no error texts, and each byte is parsed only once in full. In a parallel reader this serial step limits the total speed.
Applies elsewhere: Web / backend: Cut a stream of messages for workers. • Native / systems: Skip function bodies in a first pass over source code. • Audio / DSP / graphics: Jump over unknown chunks by their length. • Embedded: Forward complete frames without decoding them.
Watch out: Faulty documents are noticed later and maybe in another thread, so errors can appear at another place. Nesting alone does not find the end of plain numbers between line breaks. The snippet is a simplified scan byte by byte; the library used by the project works with bit masks.
Seen in Apache Arrow: 65974f5316 2026-09-28 Let the JSON splitter use the document bounds from the first stage of its parser library and dropped the parse. The message gives 394.8 MiB/s to 2.22 GiB/s for one block and 333.7 MiB/s to 1.22 GiB/s for several.
Where it doesn't help: if each document ends with a line break: use `simdjson-017` (Process record streams in fixed batches, cut at the last complete record); searching only the line breaks gave 2.5-14.4x over a full parser, this 1.12-1.24x • when the nesting is followed byte by byte: it gained only 1.12-1.24x; masks of 64 bytes gave 1.93-2.19x, but only in a native build

### arrow-036 — Keep the list of links on the side that has to be cleaned up
Lens: algorithms · Source: Apache Arrow
Principle: Each client keeps the set of the objects it holds. Each object keeps only a number of users.
Why it is faster: When a client leaves, only its own objects have to be visited. Before, each object had to be asked whether it knew this client. A number is also much smaller than a set per object.
Applies elsewhere: Web / backend: Store the subscriptions with the connection. • Native / systems: Keep the locks of a transaction in the transaction. • Audio / DSP / graphics: Keep the textures of a scene with the scene. • Embedded: Keep the timers of a task in the task.
Watch out: The question "who uses this object?" can no longer be answered directly. The number and the sets must always change together.
Seen in Apache Arrow: 38db8edeee 2018-05-15 Made this change in the Plasma object store, which was part of the repository then. The message explains that the store had to walk through all objects at each disconnect.
Where it doesn't help: for clients that hold few objects, about 10, and mostly take and give back single ones: taking and giving back was 1.16-2.38x slower • for clients that leave often, unless they hold very few of very many objects: use `duckdb-101` (Use the full machine word: bit-parallel logic over 64 elements at a time); a bit for each object ran at 0.72-4.49x of it, but at 0.15-0.26x with 10 of 100,000 held

### arrow-041 — Take a side result out of a shared scan if most callers do not use it
Lens: laziness · Source: Apache Arrow
Principle: A helper that returns one more number "because it is passing by anyway" makes all callers pay for it. Move that count into a function of its own for the callers that need it.
Why it is faster: The main scan reads one array and not two, and its loop gets simpler. Callers that computed the number later anyway no longer do it twice.
Applies elsewhere: Web / backend: Do not compute the total count of matches when the client only wants the first page. • Native / systems: Leave size totals out of a directory walk that only looks for a name. • Audio / DSP / graphics: Compute loudness only while a meter is visible. • Embedded: Update statistics counters only in diagnostic builds.
Watch out: A caller that needs both now passes over the data twice. If that caller is the hot one, keep the joined version for it.
Seen in Apache Arrow: 2886a55a02 2026-12-01 Finding the ends of records no longer counts the values from the definition levels. The one caller that needs the count makes a second scan.

### arrow-044 — Write rows in storage format only for keys that are new
Lens: laziness · Source: Apache Arrow
Principle: Hash and compare directly on the input columns. Convert a row to the compact format of the table only when its key was not found.
Why it is faster: In grouping most rows belong to a group that already exists. For these the conversion to a row, a write of all key bytes, was only needed for the comparison and disappears.
Applies elsewhere: Web / backend: Serialize an object for the cache only after a miss. • Native / systems: Intern a string from a view and copy it only when it is new. • Audio / DSP / graphics: Build a pipeline state object only when its description is unknown. • Embedded: Write a configuration record to flash only if it differs.
Watch out: The same new key can appear several times in one batch, so the insertion has to look again. Comparing two formats needs careful treatment of null and padding.
Seen in Apache Arrow: 92712af84e 2021-08-30 Compares the columns with the stored rows and encodes only the selected rows that open new groups. The same change also moved hashing to columns, so the gains in its table belong to both.
Where it doesn't help: with few groups, up to about 5,000: it tied with writing every row, 0.94-0.99x at 100 groups and 0.99-1.15x at 5,000 • if a 128-bit hash may stand for the text without comparing it: use `polars-022` (Use a cheaper encoding when the bytes only serve equality); the hash in place of the text ran 1.13-2.11x faster

### arrow-053 — Gather values at full width, then choose the storage width per group
Lens: amortization · Source: Apache Arrow
Principle: Append each value to a small array of wide integers. When it is full, join all values with OR, find the needed width once, widen the store if necessary, and copy the group.
Why it is faster: The test for the width and the choice of the store loop happen once per group and not once per value. The OR has the same highest bit as the largest value.
Applies elsewhere: Web / backend: Encode ids with the smallest type that fits. • Native / systems: Build index buffers that start with 16 bits. • Audio / DSP / graphics: Pick the bit depth per block of samples. • Embedded: Pack sensor values per frame with one width.
Watch out: The small array must be flushed before the length, the values or the finished result are read. For signed values the test needs a different form, because negative numbers set the high bits.
Seen in Apache Arrow: e87110f174 2018-11-30 Added a scratch area of 64-bit values to the builder for integers of adaptive width, and a detection of the width that joins 16 values at a time. The message describes both steps without numbers.
Where it doesn't help: for a long column in which one large number comes late: it gained almost nothing over a width test for each value, 0.97-1.17x

### arrow-072 — In a binary search for the first match, do not test the neighbour
Lens: branching-fast-paths · Source: Apache Arrow
Principle: When the middle item is equal, note its position and go on searching to the left. When the range is empty, the last noted position is the first match.
Why it is faster: The version that stops early has to test the neighbour and the border at each match. The simple loop has fewer branches and never needs more than the logarithm of the size in steps.
Applies elsewhere: Web / backend: Find the first event after a time. • Native / systems: Find the start of a key range in an index. • Audio / DSP / graphics: Find the first key frame at a time. • Embedded: Search a sorted table of settings.
Watch out: The input must be sorted. If a comparison is very costly and matches are usually unique, the early stop can be better.
Seen in Apache Arrow: 94fe2d5870 2019-08-09 Changed both directions of the range search in Java in this way. The message calls the code clearer and names the drawback that the loop can run a few more times after the result has been found.
Where it doesn't help: for a value that fills much of the list, such as 1,000 equal ones among 10,000: it ran at 0.84-1.04x of a search that stops at a match with a neighbour test • for large lists, from about 10,000 items on: use `folly-044` (Choose branching or branch-free search by predictability and cache state); halving without a jump was faster, 1.07-1.44x at 4 million

### arrow-077 — Replace a running sum by a formula when all steps are equal
Lens: cpu-microopt · Source: Apache Arrow · Also: Cycles
Principle: Delta decoding adds each stored difference to the value before. If a block is marked as having no variation, value `i` is `first + i * step`, which needs no earlier result.
Why it is faster: The running sum is a chain in which each element waits for the previous one, so it runs at one add latency per value at best. The formula makes all elements independent and vectorizable, and the packed bits need not be read.
Applies elsewhere: Web / backend: Generate evenly spaced timestamps or ids from start and step. • Native / systems: Expand arithmetic progressions in a compressed log index. • Audio / DSP / graphics: Fill a linear ramp from its start and slope. • Embedded: Replay a constant sampling interval without a table.
Watch out: Use wrapping unsigned arithmetic so that the formula overflows exactly like the sum. Do not use this for floating point where the accumulated rounding must be reproduced. Decay along a path through a uniform medium is such a sum: one exponential replaces all steps, also with light made on the way.
Seen in Apache Arrow: 8b50bb1654 2026-02-24 When the bit width of a mini-block is zero, the decoder computes the values directly. The message's table for constant steps shows +195.5% to +218.3% for 32-bit and +37.9% to +43.8% for 64-bit integers. • Also seen in Cycles (cycles-012): d6a652c6c1 2014-04-03 Volumes without any node that varies in space are detected automatically and rendered faster as homogeneous ones, which the user had to declare by hand before. For scripts in the external shading language the message says variation has to be assumed. • 07b6279d2c 2025-05-23 Homogeneous volumes got analytic formulas again within the null-event integrator, with a short series for small optical depth.
Where it doesn't help: for data without equal steps: it changed nothing, 0.96-1.02x

### arrow-081 — Compute variance of integers from exact sums in a single pass
Lens: cpu-microopt · Source: Apache Arrow
Principle: For integers, the sum and the sum of squares can be exact if the accumulators are wide enough. The variance follows from both with one rounding at the end.
Why it is faster: The usual two-pass method reads the data twice and works in floats. One pass over integers reads it once, and integer sums can be reordered and vectorized freely.
Applies elsewhere: Web / backend: Keep count, sum and sum of squares of latencies in integer microseconds. • Native / systems: Merge statistics of shards by adding three integers. • Audio / DSP / graphics: Compute the RMS of 16-bit samples with a wide accumulator. • Embedded: Track the noise of an ADC in integers on a processor without floating point.
Watch out: Check the widths: squares of 32-bit values need 64 bits each and more for their sum. Subtract in integers and convert afterwards, because the difference of two large floats would lose its digits.
Seen in Apache Arrow: e2d8dc38cd 2020-10-22 Added this path for integers of up to 32 bits, with a 64-bit sum and a 128-bit sum of squares. The input is cut into chunks so that the 64-bit sum cannot overflow. Floats and 64-bit integers stay with two passes.
Where it doesn't help: for short lists of about 100 numbers, or in a build without wide registers, if a small rounding error is fine: two passes over floats in 8 lanes ran 1.43-2x and 1.64-1.72x faster, but less exact • for only the sum of 32-bit numbers with an overflow check: use `yyjson-019` (Skip overflow checks for as many steps as can never overflow); one 64-bit sum with a single test gave 1.59-13.2x over a test per addition, two half sums 1.06-6.2x

### arrow-092 — Store "equal to the one before" in a spare bit of the sorted index
Lens: compiler-build · Source: Apache Arrow
Principle: After sorting, one pass that knows the value type compares neighbours and sets the top bit of an index for each repeat. All later steps look at the bit and never at the values.
Why it is faster: The typed part shrinks to one short loop, and the ranking rules exist once for all types. They also no longer make random accesses to the values.
Applies elsewhere: Web / backend: Mark group starts once and run several aggregates over the groups. • Native / systems: Keep a flag in the low bits of aligned offsets. • Audio / DSP / graphics: Mark repeated vertices after a sort and build the index buffer from that. • Embedded: Use the top bit of a 16-bit sample index as an end mark.
Watch out: The indices must stay under the marker bit, and every reader has to mask it. Clear the bits before handing the index to other code.
Seen in Apache Arrow: 04249b9137 2025-01-13 Split the ranking kernels in this way. The message counts about 45 kB less code and calls the speed mostly neutral, with slight regressions especially for input that is all null.
Where it doesn't help: for a single kind of rank over few rows, about 10,000 numbers: comparing the values themselves ran 1.45-1.89x faster; marks pay with several kinds, long texts or millions of rows

### arrow-097 — Check the index before the read and not the value after it
Lens: compiler-build · Source: Apache Arrow
Principle: Compare the index with the length first. Then read, knowing that the results are plain integers.
Why it is faster: In JavaScript, a read past the end gives "undefined". A variable that can be a number or something else keeps the just-in-time compiler from using plain integer code.
Applies elsewhere: Web / backend: Check array indexes before the access in hot script code. • Native / systems: Test the length once before a loop. • Audio / DSP / graphics: Keep vertex arrays free of holes. • Embedded: Test a packet length before its fields are read.
Watch out: The snippet assumes that the index is not negative. The effect depends on the engine, so measure it.
Seen in Apache Arrow: adfa60504b 2022-04-06 Did this for the offsets of texts and binary values. The message says that the function took up to about 15% of the decoding time in Chrome and close to 40% in Safari, and that it nearly vanished from the profile. One table went from 1.9 s to 1.7 s in Chrome.
Where it doesn't help: when every index is in range: it cost 26-32% more time for lengths; it pays when some indices lie past the end

### arrow-098 — Compute a small group of flags first, then pack them into bits
Lens: simd · Source: Apache Arrow
Principle: When a predicate produces a bitmap, split the inner loop in two: evaluate the predicate for eight elements into eight bytes, then build one output byte from them.
Why it is faster: The first loop holds only comparisons, so the compiler can vectorize it. The packing is a fixed expression with no branches and no read of the output byte.
Applies elsewhere: Web / backend: Turn a column filter into a selection bitmap. • Native / systems: Build a bitmap of slots that are due from an array of deadlines. • Audio / DSP / graphics: Make a one-bit mask from a threshold on eight pixels at a time. • Embedded: Pack eight sampled inputs into a byte with one expression.
Watch out: The gain depends on the compiler and on how costly the predicate is. If the predicate itself does not vectorize, as with strings, the split may cost time.
Seen in Apache Arrow: 27b869ae5d 2018-06-08 Introduced a generator that builds each byte of the bitmap in a register, eight results at a time. The message reports 2.9 times the speed of the earlier bitmap writer for the unrolled form. • 8b9f6b9d28 2020-11-19 Separated the eight evaluations from the packing. With gcc 8, comparisons of 64-bit integers gained 191% to 268% in the message's table, while string comparisons ranged from +2.3% to -12.9%; with clang 8 some integer rows lost up to 9.2% and string rows up to 43.8%. • 723fa67093 2026-12-16 Applied it to the null bitmaps made from NumPy data, with a raw pointer for contiguous input.
Where it doesn't help: in a native build: use `meshopt-050` (Gather one bit per byte with a single 64-bit multiply); gathering 64 flags at a time ran 1.31-30.7x faster; shifting each bit into a word was also up to 4.55x faster

### arrow-100 — Validate a whole batch through its minimum and maximum
Lens: simd · Source: Apache Arrow · Also: libjxl, NumPy
Principle: To check that all values lie in a range, compute the minimum and maximum of the batch and test the two results once. The main loop can then rely on valid input and has no exit.
Why it is faster: A loop that may leave at any element cannot be vectorized easily. Minimum and maximum are plain reductions, and the branch runs once per batch.
Applies elsewhere: Web / backend: Check ids of a bulk request against a table size before the lookups. • Native / systems: Validate index buffers before use. • Audio / DSP / graphics: Check that samples fit the output range before a fast conversion. • Embedded: Verify a block of set points once before applying them.
Watch out: The error no longer names the element, so search for it on the failure path. Nothing of the batch may be used before the test. After an error nothing has been written, unlike in a single pass that tests and copies item by item.
Seen in Apache Arrow: 5389008df0 2020-06-04 Checks the range of each batch of levels by minimum and maximum before turning it into bits; the loop before raised the error at the element. • 36f655f44c 2026-10-06 Wrote the reduction with explicit vectors for three instruction sets, since the AVX2 build of the old code was not vectorized. The message gives 513 ns without, 54.9 ns with SSE4.2 and 28.7 ns with AVX2. • Also seen in libjxl (libjxl-038): 59419fae9a 2023-07-16 In `DecodeContextMap` the check of each cluster number against `kMaxClusters` inside the loop became a running maximum and one check after it. The same commit made symbol reading inline and specialised, so its effect is not separated. • Also seen in NumPy (numpy-033): fa35a252de 2013-10-25 For a single index array into a one-dimensional array, plain loops for elements of 1, 2, 4 and 8 bytes, and a general one for other sizes, replaced the iterator (16 bytes was added in 2023). In assignments the indexes are all checked beforehand, and the writing loop only adjusts negative ones.
Where it doesn't help: when each code is looked up in a table right after the test: testing each code beside its lookup ran 1.01-1.32x faster than a separate pass • for copying items by a list of places, in cache and with no place below zero: a test right before each copy ran 1.30-1.79x faster

### arrow-114 — Choose the width of stored ids from the capacity of the table
Lens: memory-layout · Source: Apache Arrow
Principle: An index into a table can never be larger than the table. Store ids with 8, 16 or 32 bits depending on the current capacity and change the width only when the table grows anyway.
Why it is faster: Small tables become several times denser and stay in the first cache levels. The width is constant for a whole batch of lookups, so it costs one variable shift or one specialized loop.
Applies elsewhere: Web / backend: Position lists in compact dictionaries. • Native / systems: Free lists and handle tables. • Audio / DSP / graphics: Index buffers with 16 bits for small meshes. • Embedded: Tables of links in RAM with one byte per link.
Watch out: Reserved values such as "none" also need room in the narrow type. The code for each width has to be tested right at the limits.
Seen in Apache Arrow: c697a41ab9 2021-05-20 Stores group ids in 8, 16 or 32 bits after the number of blocks in the table; the lookup takes the width once for the whole batch.
Where it doesn't help: when speed is the goal: it did not make lookups faster, 0.76-1.11x • for tables too large for a narrower id: nothing was saved at 197,270 texts, against 46% of the memory at 97

### arrow-115 — Allow a higher load in large hash tables than in small ones
Lens: memory-layout · Source: Apache Arrow
Principle: Grow a table that fits the cache when it is half full. Let a larger one fill to three quarters.
Why it is faster: In a small table memory is cheap and short probe sequences pay. In a large one each lookup is a cache miss anyway, so fewer bytes per entry matter more than one more probe in the same cache line.
Applies elsewhere: Web / backend: In-memory indexes with many millions of entries. • Native / systems: General hash map libraries. • Audio / DSP / graphics: Large spatial hashes next to small per-cell ones. • Embedded: A bigger table in external memory next to one in internal memory.
Watch out: High load suits layouts that check several slots per cache line. With plain linear probing the length of unsuccessful searches rises steeply beyond three quarters.
Seen in Apache Arrow: c697a41ab9 2021-05-20 Grows tables of up to 512 blocks, about 12 KB as a comment says, when half full, and larger ones at 75%.
Where it doesn't help: for tables of up to about 10,000 entries, or where the higher load avoids no doubling: it changed nothing, 0.83-1.14x of the speed and no memory saved

### arrow-116 — Put the accessors into one shared type and only the index into each row
Lens: memory-layout · Source: Apache Arrow
Principle: Build an object with the accessors for all columns once per table. A row is a small object that inherits from it and holds its own index.
Why it is faster: Defining accessors for each row costs work per row and column. It also makes many differently built objects, for which the engine can not reuse fast code.
Applies elsewhere: Web / backend: Make row models with a class and not with closures. • Native / systems: Use one method table for many small handles. • Audio / DSP / graphics: Use one node type with an index into arrays. • Embedded: Store a driver table once and only an id per device.
Watch out: The table must outlive the rows. Column names can clash with the names of the row's own fields, so hide those.
Seen in Apache Arrow: 75b3166081 2019-02-12 Creates the prototype when the generator for a vector is made, and changed the way rows are bound to it. The message shows 1,114.78 ms before and 154.96 ms after in its benchmark.

### arrow-155 — Run the decoder once without input to learn what it reads
Lens: io · Source: Apache Arrow
Principle: Give the decoder a source that only notes the position and size of each read. Load the noted ranges in one go, then run the decoder again with the real bytes.
Why it is faster: The knowledge about the layout stays in one place, the decoder. There is no second piece of code that has to compute the same offsets for prefetching, and all ranges are known before the first request.
Applies elsewhere: Web / backend: Collect all keys that a page template asks for, then load them in one query. • Native / systems: Find all file parts a loader touches, then read them together. • Audio / DSP / graphics: Dry-run a frame to collect the textures it needs. • Embedded: Collect register reads and send them as one bus transfer.
Watch out: Which bytes are read may depend on the metadata, but not on the content of the recorded reads. The dry run has a cost of its own, so it must be cheap compared with the input.
Seen in Apache Arrow: 09b79a10ac 2021-11-03 Added a file object that performs no input and records ranges, joining neighbours, for reading selected columns of an IPC file. • 7029f90ea3 2022-01-14 Brought selected-column reading to the asynchronous reader, with the cache for merged ranges. The message says that the synchronous path is left as it was.
Where it doesn't help: when all columns of a small file are wanted: use `rocksdb-140` (Sort pending reads by offset and merge neighbours into fewer, larger I/Os); reading the whole body was up to 7.14x faster; merging neighbouring reads across the gaps ties with it

### arrow-161 — List a whole tree by prefix and not folder by folder
Lens: networking · Source: Apache Arrow
Principle: In a store with flat keys, folders are only parts of the names. Ask for all keys with a prefix in large pages, and rebuild the folders on this side if they are needed.
Why it is faster: The number of requests depends on the number of files and no longer on the number of folders. A tree with many nearly empty folders needs only a few pages.
Applies elsewhere: Web / backend: Load a comment tree with one query by thread id. • Native / systems: Read an archive index in one go. • Audio / DSP / graphics: Load an asset tree from one manifest. • Embedded: Dump a parameter tree by address range.
Watch out: Pages of one listing follow each other, so a huge flat listing can not be spread over threads as easily as folders. Empty folders need care.
Seen in Apache Arrow: 3ac880df2e 2023-07-25 Uses the listing without a delimiter for recursive requests to S3. The message speaks of one call for every 1000 files and names the case that can get slower: a depth limit greater than one, where files are listed only to be dropped. • d1b8ac07ef 2020-12-08 An earlier way was to walk the folders in parallel. The message gives 12 seconds before and 2 seconds after for 12944 entries. The flat listing has replaced it for recursive listings.
Where it doesn't help: when only the top level is wanted: it needed 201 requests, a listing limited to one level 1 • for folders with 100 or more files each, if many requests may run at once: use `ripgrep-047` (Give each worker its own stack and steal only when it runs dry); 64 threads over the folders ran 4.79-5.91x faster

### arrow-169 — Decode run-length flags straight into the bitmap
Lens: compression · Source: Apache Arrow
Principle: If the source stores flags as runs and packed bits, and the target wants packed bits, go directly: fill a range for a run and copy bits for a packed group. Skip the array with one number per flag.
Why it is faster: The detour expands each bit to a 16-bit number and compares it back to a bit. The direct path costs one fill for each run and moves packed groups in words.
Applies elsewhere: Web / backend: Load a compressed permission set into a bitmap without listing its members. • Native / systems: Expand an extent list into an allocation map. • Audio / DSP / graphics: Decode run-length one-bit images row by row into packed rows. • Embedded: Unpack a compressed display mask into the frame buffer.
Watch out: This fits only when one bit per element is all that is needed; deeper nesting has more than two levels. Track the output bit position, since runs end inside bytes.
Seen in Apache Arrow: e74bb67919 2026-06-25 Added a decoder that writes the mixed runs and bit-packed groups of a one-bit column into a bitmap. • d4ab42ba54 2026-10-28 Used it to read flat optional Parquet columns, whose definition levels need one bit. It sits behind an internal option, because the array of levels is then no longer available to callers.
Where it doesn't help: for flags in short runs, about 5 to 60: use `duckdb-101` (Use the full machine word: bit-parallel logic over 64 elements at a time); filling and copying whole words ran 1.41-4.03x faster than the byte version • in a native build with many flags stored singly: use `ffmpeg-092` (Turn element-at-a-time run handling into one bulk fill or copy per run); decoding whole runs to numbers and packing them afterwards ran up to 2.44x faster
