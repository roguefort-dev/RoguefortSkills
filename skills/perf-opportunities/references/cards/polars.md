# Polars — technique cards (38)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### polars-NNN " polars.md

### polars-001 — Trim the empty ends of a selection before choosing a path
Lens: algorithms · Source: Polars
Principle: Cut leading and trailing unselected items off both the mask and the data, then test for the cheap special cases. Real selections are often clustered, so a trimmed mask is frequently all ones.
Why it is faster: A selection of one contiguous run looks sparse over the whole array but is full after trimming, and a full mask is a slice or block copy. Finding the ends costs only a leading and trailing zero scan of the words.
Applies elsewhere: Web / backend: Time-range filters over ordered logs, where the matches form one block. • Native / systems: Dirty-range tracking: flush one contiguous span instead of scattered pieces. • Audio / DSP / graphics: Skip silent head and tail of a buffer; shrink a bounding box before filling. • Embedded: Send only the changed span of a display or sensor frame.
Watch out: A slice shares memory with the source, so a tiny result can pin a large buffer. Copy when the kept part is small. Measured for this catalogue on a Ryzen 9 7900X: with 1% or 50% of the rows kept at random it tied with walking set bits by word density, 0.86x to 1.05x; it gained when they formed one block.
Seen in Polars: 39705f1fd2 2024-11-18 The filter kernel first trims leading and trailing zeros from the mask, after which the all-set and none-set fast paths apply far more often. • c499e783da 2026-10-29 When the trimmed mask is all ones the result is a slice only if it covers at least half of the array; a shorter run is copied so it does not keep the whole array alive.

### polars-003 — Compute fixed-window min or max with prefix and suffix scans per block
Lens: algorithms · Source: Polars
Principle: For a sliding extremum with one constant window size, split the input into blocks of that size and precompute running results from each block's start and end. Any window is then the combination of one suffix and one prefix value.
Why it is faster: Each output takes about three comparisons whatever the window size, and the loops have no data-dependent branches. A queue also gives linear time, but with unpredictable pops for every element.
Applies elsewhere: Web / backend: Rolling worst-case latency per minute over dense samples. • Native / systems: Sliding maxima for flow control or bandwidth estimation with a fixed horizon. • Audio / DSP / graphics: Look-ahead limiters and peak hold; grey-scale erosion and dilation in images. • Embedded: Rolling peak detection with fixed cost per sample; process one window block at a time.
Watch out: Only for one constant window and an idempotent operation or careful non-overlap. Define NaN ordering first, and handle a window of zero apart (Polars returns nulls). Measured for this catalogue on a Ryzen 9 7900X: for windows of 3, combining shifted copies in passes of doubling width was 1.3x to 1.9x faster; at 16 it was up to 1.8x faster on long random data.
Seen in Polars: 5eaa754176 2026-10-26 Rolling min and max without weights use a van Herk style block scan, with prefix and suffix results per window-sized block, instead of a deque of candidates.

### polars-004 — Keep a queue of candidates for windows that only move forward
Lens: algorithms · Source: Polars · Also: QuestDB, DataFusion
Principle: When window starts and ends never move backwards but sizes vary, keep indices of values that can still win, in winning order. Drop beaten candidates when a value enters and expired ones when the window moves.
Why it is faster: Every index is pushed once and popped at most once, so all windows together cost linear time even if they overlap heavily. Rescanning costs the sum of the window sizes.
Applies elsewhere: Web / backend: Rate-limit or latency windows bounded by time stamps instead of counts. • Native / systems: Sliding-window minimum RTT, scheduler deadline windows. • Audio / DSP / graphics: Envelope followers with variable look-ahead; scanline depth ranges. • Embedded: Bounded ring buffer version: the queue never exceeds the largest window.
Watch out: If any start or stop moves backwards the result is silently wrong, so check or sort first. NaN must have a fixed place in the order. Measured for this catalogue on a Ryzen 9 7900X: for fixed windows, block scans were 1.5x to 5x faster from width 16 on; for changing windows over random data, rescanning when the minimum left was 1.1x to 1.9x faster.
Seen in Polars: a71ebb2ba4 2025-03-15 Rolling min and max use a monotonic deque of indices, giving linear time, including input with nulls. • 99f0e433d4 2026-01-20 The same structure returns the position instead of the value for grouped `arg_min` and `arg_max`. • 3dab4c47fa 2026-06-30 Extended to picking a value by the extremum of another column; the stated precondition is that window starts and ends never decrease. • Also seen in QuestDB (questdb-017): 3066500151 2024-11-26 Window functions for `max` and `min` keep a queue of ordered candidates in a ring buffer for frames that begin at a fixed distance, in place of a scan of the frame. • Also seen in DataFusion (datafusion-019): 8d2ffc96bc 2026-07-27 Sliding MIN and MAX move from two stacks to one deque of pairs of sequence number and value. The message names lower memory use and fewer clones as the benefits.

### polars-005 — Find order statistics by sampling a bracket and copying only what falls in it
Lens: algorithms · Source: Polars · Also: Dragonfly
Principle: To get a median or quantile, sort a small random sample, pick a low and a high pivot that almost surely enclose the wanted rank, then count values below and copy only values inside. Finish with an ordinary selection on the small rest.
Why it is faster: Two streaming passes with predictable memory access replace a sort of everything, and both split across threads by block. The counting proves whether the bracket holds the rank, so a bad sample costs time and never correctness.
Applies elsewhere: Web / backend: p50 and p99 over a large in-memory batch of durations. • Native / systems: Pivot choice in distributed sorting, trimming outliers, top-percent queries. • Audio / DSP / graphics: Median filters over big frames, percentile-based exposure and normalisation. • Embedded: Two passes over flash-resident data with a small RAM buffer for the bracket.
Watch out: Many equal values make the bracket large, so handle equal pivots by counting. Define where NaN and signed zero sort before comparing with raw float operators. Measured for this catalogue on a Ryzen 9 7900X: with 1,000 values plain quickselect was 1.2x to 1.6x faster; on already sorted input of up to 100,000 values a full sort won. To split a block in two, move its entries by comparison with the median without branches; this keeps their old order.
Seen in Polars: 967e6a0625 2026-11-13 Quantiles use a selection that samples 1024 values, brackets the rank with a three-sigma margin and copies only values in the bracket. Blocks are 32768 values, so 256 KiB of doubles fits in L2. • 0840243fa4 2026-11-12 The selection runs in parallel over fixed-length blocks, so results are the same for any thread count; inputs below two blocks run on one thread. • 9230612684 2026-11-11 Quantiles, and quantile or rank bins, are computed by selection instead of sorting the column. • Also seen in Dragonfly (dragonfly-010): 0a6fe048ff 2025-09-11 Splits a block with a selection of the middle value over an array of the values, and then distributes the entries in one pass.

### polars-006 — Assign rank bins with the cut values alone
Lens: algorithms · Source: Polars
Principle: To put items into quantile bins you need only the values at the bin boundaries, not a full ordering. Locate each item among the boundaries, and hand out ranks only among items equal to a boundary, in input order.
Why it is faster: Selecting a few boundary values and doing a short binary search per item replaces sorting all items and scattering the ranks back. Every pass is a straight scan, so it splits across threads with one set of counters per range.
Applies elsewhere: Web / backend: Bucket customers into deciles without sorting the full table. • Native / systems: Range partitioning for a parallel sort or shuffle. • Audio / DSP / graphics: Quantise a histogram-equalised image into equal-count levels. • Embedded: Classify stored readings into percentile bands in two passes.
Watch out: Ties are the hard part: a stable sort gives them ranks in input order, so the counting pass must do the same. NaN and missing values need their own rule. Measured for this catalogue on a Ryzen 9 7900X: with value and position packed into one 64-bit word, ties need no counting, and that was as fast or up to 1.25x faster; on already sorted input an index sort was 2x to 12x faster.
Seen in Polars: 9230612684 2026-11-11 Quantile and rank bins locate every value among the distinct boundary values and count values between and equal to them per range of rows; prefix sums of the counts give each range the rank of its first tie.

### polars-010 — Turn an ascending order into a stable descending one without sorting
Lens: algorithms · Source: Polars
Principle: If data is already sorted the other way, reverse it. To keep equal items in their original order, reverse each run of equal items first, then reverse the whole index list.
Why it is faster: Two linear passes with sequential access and one allocation replace a full sort. A plain reversal alone would be wrong for ties, which is why the run step is there.
Applies elsewhere: Web / backend: Toggle a table between ascending and descending without re-sorting. • Native / systems: Serve reverse iteration from an ascending index. • Audio / DSP / graphics: Flip a depth-sorted draw list for back-to-front blending. • Embedded: Reverse a sorted record list in place.
Watch out: Depends on a correct sorted flag. NaN and missing values may have to stay at the same end when the direction flips. Measured for this catalogue on a Ryzen 9 7900X: writing each run of equal items forwards while walking from the end needs one pass and was as fast or up to 1.2x faster; with 1,000 rows almost all equal, a stable sort was 1.1x faster.
Seen in Polars: a6ca94dc92 2024-12-07 `arg_sort` and frame sort on a column flagged as sorted in the opposite direction build the index in linear time this way.

### polars-014 — Read a sample of both inputs before choosing roles
Lens: algorithms · Source: Polars
Principle: When the cost depends on which input is smaller, buffer a bounded sample from each and decide from what you see. Stop early if one input ends or is clearly larger.
Why it is faster: A hash table on the smaller side needs less memory and fewer cache misses. Sampling costs little because the buffered rows are used afterwards. Distinct-value estimates are computed only when the sizes alone do not settle the choice.
Applies elsewhere: Web / backend: Choose which of two lists to index before intersecting them. • Native / systems: Adaptive operators in query engines, merge order in version control. • Audio / DSP / graphics: Choose between two culling orders from a sample of objects. • Embedded: Look at the first block of data to choose a compression mode.
Watch out: A prefix is not a random sample; sorted or clustered data misleads it. Output order can depend on the chosen side.
Seen in Polars: af8d8d9e82 2025-02-12 The streaming equi-join samples both inputs up to a limit of 10 million rows to choose the build side; if one is more than ten times larger, the smaller is taken without estimating cardinality.

### polars-015 — Learn which state gives the most relief per second of I/O
Lens: algorithms · Source: Polars
Principle: When several components could write state to disk, score each by the memory it freed, for how long, divided by the I/O time spent. Pick by sampling from these estimates and let old observations fade.
Why it is faster: Spilling data that is read back at once costs two transfers for little relief. A fixed order cannot know this, but the measured byte-seconds per second of I/O can. Random sampling keeps trying options with uncertain scores.
Applies elsewhere: Web / backend: Choose which cache to shrink by measured refill cost. • Native / systems: Adaptive eviction among pools, garbage-collection region selection. • Audio / DSP / graphics: Choose which assets to evict by reload time and time until reuse. • Embedded: Choose which buffer moves to external RAM.
Watch out: The choices differ by design. Measure the reward in the unit you care about, and give new candidates a prior so they get tried.
Seen in Polars: 45a5bf2125 2026-06-16 The spiller chooses the context to spill by Thompson sampling over the observed relief in byte-seconds per I/O time, with decay.

### polars-016 — Pull conditions shared by all branches out of an OR
Lens: algorithms · Source: Polars
Principle: Rewrite `(a and b) or (a and c)` to `a and (b or c)`. Find shared terms by hash with an equality check. If a branch has nothing left, the OR disappears.
Why it is faster: The shared term is evaluated once. More important, as a top-level AND it can be used alone: pushed to a scan, used as join key or for skipping blocks. Inside the OR it could not.
Applies elsewhere: Web / backend: Simplify generated search filters before sending them to the database. • Native / systems: Rule engines, firewall rules, query and constraint solvers. • Audio / DSP / graphics: Test the common condition of several draw filters once. • Embedded: Merge decision tables that share guard conditions.
Watch out: Terms with side effects or errors must stay where they are. Factoring changes the evaluation order, so keep cheap guards ahead of costly tests.
Seen in Polars: 54d8935b6a 2026-05-21 Shared conjuncts are factored out of ORs of ANDs at every level of an expression, by hash buckets with a structural check. The comment argues that this holds under three-valued logic. • e7cc9c7ff2 2026-06-03 Range conditions on one column are merged to the tightest bounds, and a filter with an empty range is eliminated.

### polars-019 — Produce yes/no answers for all rows directly from the join probe
Lens: algorithms · Source: Polars · Also: DataFusion
Principle: For "is this key in that set", let the probe write one bit per input row in input order. With several partitions, run one pass over the keys and choose the partition per key.
Why it is faster: Emitting matching row numbers and turning them back into a column needs a second step to restore order. A bit per row is compact, already in order, and can be combined with other masks.
Applies elsewhere: Web / backend: Annotate a page of items with "is favourite" in one pass. • Native / systems: Selection masks in query engines, reachability flags. • Audio / DSP / graphics: Mark visible instances in a mask instead of building lists. • Embedded: One bit per sensor for "in alarm set".
Watch out: Null keys need a defined answer (unknown or false). If few rows match, an index list is smaller. When an OR or CASE chain asks every partition's table, compute the partition of the key by its hash first and ask only that table.
Seen in Polars: c28c25a7eb 2025-03-29 `is_in` in the streaming engine is lowered to a semi-join that writes a bitmap, with an option to invert it. • e8dde26462 2026-12-04 In-memory semi and anti joins probe all partitions in a single pass instead of one pass per partition. • Also seen in DataFusion (datafusion-002): e77a370b9f 2026-11-02 The filter that a partitioned join pushes to its scan was a CASE with one branch per partition. The commit replaces it by one lookup which routes each row to its table with the hash that the lookup needs anyway. With filter pushdown on, TPC-H takes 0.77 times the time and query 17 takes 0.49 times. • ced13f8b84 2026-11-11 Partitions that use a directly indexed array can take part as well. The filter needs no CASE for them any more.

### polars-022 — Use a cheaper encoding when the bytes only serve equality
Lens: laziness · Source: Polars
Principle: If a serialised key is only hashed and compared, drop what decoding or ordering needs: keep fixed-size fields as they are and replace long fields by a wide hash.
Why it is faster: Order-preserving and reversible encodings flip bits, escape bytes and copy full strings. An equality-only form is smaller and has a fixed size, which makes it faster to write, hash and compare.
Applies elsewhere: Web / backend: Cache keys built from request parameters: hash the long body, keep the ids. • Native / systems: Deduplication keys, shuffle partitioning, content fingerprints. • Audio / DSP / graphics: Identify identical render states by a hash of their blocks. • Embedded: Compare configuration images by digest instead of full content.
Watch out: The keys differ by design between the two sides. Hash collisions become possible, so use enough bits, or verify the originals where a false match is not acceptable. Measured for this catalogue on a Ryzen 9 7900X: with 1,000 texts of about 40 bytes, hashing and comparing the columns themselves was up to 1.5x faster in the baseline build.
Seen in Polars: 7e25b66365 2026-11-30 Rows that are only needed for their hash use a separate row encoding that cannot be decoded and in which strings are written as hashes. • 4e1447fb17 2026-10-28 Row encoding has layouts for keys whose fields all have fixed size, so offsets need no per-row computation.

### polars-031 — Replace a reused scratch table once it is far too big
Lens: amortization · Source: Polars
Principle: Reusing a hash set across groups saves allocations, but clearing it costs time proportional to its capacity. When capacity is several times what the next group needs, build a fresh, smaller one.
Why it is faster: One huge group would otherwise make every later small group pay for wiping a huge table. The rule keeps the total cost close to the total number of items, while small tables are still reused.
Applies elsewhere: Web / backend: Per-request scratch maps in a long-lived worker after one giant request. • Native / systems: Visited sets in graph searches, arenas and string buffers reused across jobs. • Audio / DSP / graphics: Reset only the used part of a scratch buffer when block sizes vary. • Embedded: Clear a used-slot list instead of the full table when RAM is fixed.
Watch out: Alternating large and small groups can cause repeated allocation, so keep a gap between the two thresholds. An alternative is a generation number per slot. Measured for this catalogue on a Ryzen 9 7900X: with large and small groups in turn it was 1.8x to 3.8x slower than clearing; using only a prefix of the table that fits the group was faster still.
Seen in Polars: 878246bf34 2026-05-27 Per-group `n_unique` reuses one hash set, but rebuilds it when its capacity is above 1024 and more than four times what the group needs, because `clear()` costs time proportional to capacity.

### polars-032 — Validate encoding once for the whole batch
Lens: amortization · Source: Polars · Also: ClickHouse
Principle: Append raw bytes for many fields to one buffer and check the buffer once at the end, plus a cheap test that each field starts on a character boundary.
Why it is faster: A validator is fastest on long input, where it runs vectorised, and has a fixed start-up cost for each call. Short fields spend most of their time in that overhead.
Applies elsewhere: Web / backend: Validate a request body once, not each parsed header or field. • Native / systems: Checksums and bounds validation over a batch of records. • Audio / DSP / graphics: Scan a whole buffer for NaN once, not per voice. • Embedded: One CRC per frame instead of one per field.
Watch out: Without the boundary test, two invalid halves can join into a valid character. Error messages lose the exact field unless you re-check on failure. Measured for this catalogue on a Ryzen 9 7900X: with fields of about 3,000 bytes it ran at 0.68x to 1.00x of checking each field, and with mostly multi-byte text at 1.03x to 1.21x.
Seen in Polars: 1e28cc74c1 2024-10-07 The CSV reader pushes raw bytes into the string builder and validates UTF-8 once per batch instead of once per field; the subject mentions `18%` and `25%`. • Also seen in ClickHouse (clickhouse-007): 0fd52c36c6 2024-05-13 Checks once whether a whole string column is ASCII and then runs the byte versions of the UTF-8 functions; the changelog gives 1.07 to 1.62 times faster overall. • b11de69bab 2026-10-07 `isValidUTF8` makes one call over the whole column in place of one per row and resumes after a row that contains the first invalid byte. The changelog gives up to 2.8 times faster on short strings.

### polars-037 — Hash short strings as one fixed-size word
Lens: caching · Source: Polars
Principle: When a short key is stored inline in canonical form, with zeroed padding and its length, hash the whole fixed-size block instead of a variable-length byte range.
Why it is faster: A variable-length hash branches on the length and handles tails. A fixed 16-byte input is a constant number of instructions with no loop and no pointer to follow.
Applies elsewhere: Web / backend: Short cache keys packed in two 64-bit numbers. • Native / systems: Interning tables, short identifiers in compilers. • Audio / DSP / graphics: Hash a packed vertex or a quantised parameter tuple as one block. • Embedded: Tag names packed into a fixed word before a table lookup.
Watch out: The hash values differ from the byte-wise ones by design, so every producer and consumer of the table must use the same rule. Non-zero padding would make equal keys hash differently. Measured for this catalogue on a Ryzen 9 7900X: when every string was too long to be inline, it tied with hashing by overlapping loads, 0.97x to 1.07x.
Seen in Polars: 2d9c89f574 2026-10-09 Views of up to 12 bytes are hashed directly from their 16 bytes; longer ones hash the external bytes.

### polars-038 — Put a small bounded cache in front of an expensive parse
Lens: caching · Source: Polars · Also: Skia
Principle: When a column repeats the same strings, cache parsed results in a small fixed-size table sized near the square root of the input length. A collision overwrites the old entry.
Why it is faster: Repeated values cost one hash and one compare instead of a full parse. The size bound keeps the cache in the CPU caches and limits waste if every value is distinct, where an unbounded map would grow as large as the data.
Applies elsewhere: Web / backend: Parse date headers, user agents or decimal prices in bulk imports. • Native / systems: Direct-mapped memo tables for path resolution or symbol demangling. • Audio / DSP / graphics: Cache filter coefficients by quantised cutoff during modulation. • Embedded: A handful of slots for repeated unit conversions or lookups.
Watch out: On mostly distinct input it only adds a hash and compare, so allow turning it off. The parse must depend on nothing but its key. Measured for this catalogue on a Ryzen 9 7900X: on all-different texts it ran at 0.57x to 1.04x of plain parsing; with thousands of recurring values in random order a full map was up to 3.4x faster. With few different keys, clearing the whole small table when it is full is simpler than choosing an entry to drop.
Seen in Polars: a1afbc4b78 2022-11-25 Date and time parsing got a cache of already converted strings, on by default. • ef69d139d7 2024-04-22 The cache became a fixed-size one with about sqrt(n) entries instead of an unbounded map. • Also seen in Skia (skia-044): b07e9a8826 2019-04-19 Puts a character-to-glyph cache before the FreeType calls and resets it when it holds more than 512 entries. The message says most of the time went into creating and destroying FreeType objects.

### polars-044 — Prefetch only into memory you can spare
Lens: caching · Source: Polars
Principle: Read ahead spilled or remote data while free memory is above a margin, with separate limits for the prefetched share and the number of prefetch tasks. Stop when the margin is gone.
Why it is faster: Prefetching hides latency, but data loaded too early pushes out something else, which must then be written and read again. The margin avoids that loop, and the task limit keeps bandwidth for reads that are needed now.
Applies elsewhere: Web / backend: Preload next pages only on fast links and with free memory. • Native / systems: Read-ahead in databases, speculative compilation. • Audio / DSP / graphics: Stream upcoming samples or textures into a fixed pool. • Embedded: Fill the spare half of a double buffer, never more.
Watch out: How much is loaded early differs by design. Measure hits: prefetched but unused data is pure cost.
Seen in Polars: 6fed8a1dac 2026-09-07 Spilled data is prefetched, with its own memory fraction and task limits. • b1f2c319b4 2026-10-05 Prefetching happens only while there is memory headroom.

### polars-046 — Compare trees by a wide hash instead of walking them
Lens: caching · Source: Polars · Also: DataFusion
Principle: Compute a hash of each subtree from its own fields and its children's hashes. Use a hash so wide that equal values can be taken as equal trees, and drop the confirming traversal.
Why it is faster: Finding common subtrees compares many pairs, and each full comparison walks both trees. A combined hash is computed once per node, and a comparison is then a fixed number of bytes.
Applies elsewhere: Web / backend: Skip rendering or work when the content digest is unchanged. • Native / systems: Merkle trees, build caches, hash-consed compiler IR. • Audio / DSP / graphics: Reuse a frozen track when the hash of its effect chain matches. • Embedded: Compare configuration trees by digest over a slow link.
Watch out: Every field that matters has to enter the hash, or different nodes are merged. A 64-bit non-cryptographic hash is too weak to go without a check. Measured for this catalogue on a Ryzen 9 7900X: a cryptographic 256-bit hash usually lost to walking, down to 0.04x; use a cheap 128-bit mix. For finding repeats on one thread, numbering equal children was up to 2.1x faster.
Seen in Polars: 6932c69318 2025-11-28 Common subplan elimination compares plans by a 256-bit BLAKE3 hash instead of traversing the plan and its expressions. • 70b7bf99bb 2023-08-09 Common subexpression elimination identifies expressions by hash; large list values may be hashed by address when a cheap hash is enough. • Also seen in DataFusion (datafusion-031): ede5598d55 2024-06-24 Common subexpression elimination hashes the content of a node without its children and combines this with their hashes in the first pass. The title names 10% faster planning.

### polars-049 — Move missing values aside before sorting
Lens: branching-fast-paths · Source: Polars
Principle: Separate the null entries first, sort only the valid part with a plain comparator, and attach the nulls at the requested end.
Why it is faster: A comparator that handles nulls tests two flags on every comparison, about n log n times. The partition tests one flag per element once, and the sort then works on fewer and smaller items.
Applies elsewhere: Web / backend: Sort rows by an optional field: split out the missing ones first. • Native / systems: NaN partition before a float sort, tombstones before compaction. • Audio / DSP / graphics: Drop inactive voices or particles before ordering by priority. • Embedded: Remove invalid readings before a median sort.
Watch out: For an index sort, keep the nulls in input order if the sort promises stability. Set the validity mask to match the new layout. Measured for this catalogue on a Ryzen 9 7900X: on sorted columns without missing values it ran at 0.54x to 0.96x, and with 30 rows, 99% missing, at 0.52x to 0.67x of a null-aware sort.
Seen in Polars: cf2c94b579 2024-06-12 Sorting views and row-encoded keys partitions valid entries to one end using the set-bit iterator and sorts only that slice. • 1dce3f4759 2024-06-07 `arg_sort` got a separate path for columns with no nulls that stores plain values instead of optional ones.

### polars-054 — Keep a small flag in the unused top bit of an index
Lens: cpu-microopt · Source: Polars
Principle: If an index never needs its highest bit, store a "seen" flag there, in the entry the probe reads anyway. Check it before writing, and write only on the first match.
Why it is faster: The flag arrives with the slot in the same cache line, while a separate bitmap is one more access at a random place. Skipping repeated writes keeps the line shared between threads.
Applies elsewhere: Web / backend: Pack a dirty flag into a numeric id in a typed array. • Native / systems: Tagged pointers, mark bits in garbage collectors, deleted flags in slots. • Audio / DSP / graphics: Sign bit as "voice released" marker in an index list. • Embedded: Use spare address bits for state to save a byte array.
Watch out: The index range is halved, so check the limit. Shared entries need relaxed atomic loads and stores; setting the bit twice is harmless. Measured for this catalogue on a Ryzen 9 7900X: on one thread a separate bitmap was up to 3.4x faster; the bit in the entry won only when eight threads kept hitting few slots, 1.1x to 1.5x over bytes.
Seen in Polars: 89724f92e7 2026-10-19 The matched flag sits in the top bit of the first row index of the table entry and is checked before the shared bitset is touched. • e6b75eb436 2026-09-30 The new join table layout stores this mark in the slot, next to the key.

### polars-056 — Do wide arithmetic in the narrow type when the whole block fits
Lens: cpu-microopt · Source: Polars · Also: HarfBuzz
Principle: Data stored in a wide type often holds small values. OR together the overflow evidence of a block, and if it is clean run the arithmetic at machine width. Otherwise use the wide code.
Why it is faster: 128-bit multiply and divide are multi-instruction sequences or library calls, while 64-bit ones are single instructions that also vectorise. The test is a few cheap operations per value, and checking per block lets one large value end the attempt early.
Applies elsewhere: Web / backend: Money or big-integer columns where nearly all amounts fit a normal integer. • Native / systems: Big-number libraries, 64-bit division on data that fits 32 bits. • Audio / DSP / graphics: Process 24-bit audio in 16-bit lanes when the block peak allows it. • Embedded: Avoid software 64-bit math on 32-bit cores when a block stays small.
Watch out: Results must fit too, not only inputs. Garbage in ignored or null slots also takes part in the test and can force the slow path. Measured for this catalogue on a Ryzen 9 7900X: adding a constant to 128-bit values ran at 0.6x to 1.1x, and for division a test per value was as fast; overflow-tested multiplication gained 1.2x to 1.8x. Count the contributions first, then choose the narrow or the wide version for the whole job.
Seen in Polars: 74dd736d65 2026-09-29 128-bit decimal operations run in 64 bits when the values fit: the high half XORed with the sign spread of the low half is OR-ed over blocks of 1024, with an early stop and fall back to the 128-bit code. • Also seen in HarfBuzz (harfbuzz-119): c87f86eff1 2026-09-21 Kept the compact accumulators for rows with at most 127 active edges and added 64-bit ones for denser rows, created on first need.

### polars-058 — Compute variance per block and merge the block summaries
Lens: cpu-microopt · Source: Polars
Principle: For variance, covariance or correlation, compute the mean of a small block, then the deviation products around that mean, and merge (count, mean, sum of products) with the numerically stable combine formula.
Why it is faster: The classic one-value-at-a-time update divides per element and chains every step on the last. Within a block both passes are plain sums that vectorise, and the division happens once per block. Using a local mean keeps the products small and accurate.
Applies elsewhere: Web / backend: Latency statistics merged across workers or time buckets. • Native / systems: Parallel or distributed statistics: each thread returns a mergeable summary. • Audio / DSP / graphics: Block RMS around a DC offset; variance shadow or noise estimates per tile. • Embedded: Noise estimation on ADC blocks with one division per block.
Watch out: Results differ from the serial formula in the last bits. Compare with a tolerance, and keep the block size fixed so results do not depend on the thread count. Measured for this catalogue on a Ryzen 9 7900X: while the data fitted in cache, one pass for the mean and one for the deviations was up to 1.9x faster and more accurate far from zero.
Seen in Polars: 94a58ffb2e 2024-10-22 Variance, covariance and correlation process blocks of 128: the block mean first, then products of deviations with reassociable adds, and the states are merged with a numerically stable combine (Schubert and Gertz 2018).

### polars-059 — Count NaN and infinity separately in a running sum
Lens: cpu-microopt · Source: Polars
Principle: In a sliding sum, add zero in place of a non-finite value and count how many such values are inside. Report NaN while the count is above zero, and the running sum otherwise.
Why it is faster: Once NaN enters an accumulator it cannot be subtracted out, so the usual repair is to recompute the full window whenever one leaves. A counter keeps the update constant time whatever the data holds.
Applies elsewhere: Web / backend: Rolling metrics where a failed probe reports NaN. • Native / systems: Incremental aggregates over telemetry with invalid markers. • Audio / DSP / graphics: Moving averages that must recover after one bad sample instead of staying NaN. • Embedded: Sensor dropouts in a moving average: count them and carry on.
Watch out: Decide what infinity should give: here it yields NaN, while a direct sum could give infinity. Rounding drift from adding and removing remains, so recompute now and then. Measured for this catalogue on a Ryzen 9 7900X: remembering the position of the last bad value and restarting the sum behind it was 1.1x to 2x faster wherever windows only move forward.
Seen in Polars: 5ae1a1cdd1 2025-10-29 Rolling variance and higher moments insert 0.0 for non-finite values and count them, so a NaN leaving the window no longer forces a full recomputation; the output is NaN while the count is above zero.

### polars-070 — Widen small integers inside the loop and select zero for missing values
Lens: simd · Source: Polars · Also: QuestDB
Principle: Sum 8- and 16-bit values straight into a wide accumulator, and turn a missing value into the neutral element with a select. No converted copy of the input is made, and there is no branch on validity.
Why it is faster: Converting the column first writes and then reads a temporary several times the input's size. The compiler vectorises the widening add directly, and the select keeps the loop free of unpredictable branches.
Applies elsewhere: Web / backend: Totals over byte or short typed arrays without mapping to a new array. • Native / systems: Histogram totals, byte-frequency sums, checksum loops. • Audio / DSP / graphics: Energy of 16-bit PCM into 64 bits; sum of absolute differences on 8-bit pixels. • Embedded: Average 12-bit ADC readings straight from the DMA buffer.
Watch out: The slot under a missing value is still read, so it must be readable memory. For float data use a real select, because multiplying by zero turns NaN or infinity into NaN. Measured for this catalogue on a Ryzen 9 7900X: without wide vector instructions it only tied with a test per value, 0.8x to 1.4x, unless validity was random; at 99% missing, walking the set bits was far faster. For a minimum select the largest value of the type, for a maximum the smallest one.
Seen in Polars: e79f01007f 2026-06-25 Sums of small integer columns are folded straight into 64-bit integers, upcasting in the loop, and nulls select zero instead of taking a branch. • Also seen in QuestDB (questdb-044): 8d15e315e5 2020-03-23 The vectorised sum, average, minimum and maximum over whole columns choose a neutral value for null lanes and count the other lanes from the mask. • 5cc1777f0e 2026-11-26 The plain C++ versions add a selected value. For floating point the neutral value is negative zero, which leaves every sum unchanged, and the select stays out of the chain of additions.

### polars-071 — Compute values and the validity mask in two separate loops
Lens: simd · Source: Polars · Also: DataFusion
Principle: Instead of producing optional results one at a time, write all plain values in one loop and build the validity bits in another, using what you know about their shape.
Why it is faster: Pushing an optional value updates two buffers with a branch per element. Split up, the value loop is a simple select, and the mask of a forward fill is just a run of zeros followed by ones.
Applies elsewhere: Web / backend: Build a data array and a presence bitset apart when encoding columns. • Native / systems: Struct-of-arrays results with error flags kept in their own bitmap. • Audio / DSP / graphics: Hold-last-value on dropouts, with a separate gap mask. • Embedded: Latch sensor values in one buffer and status bits in another.
Watch out: The value under a cleared bit must still be defined if anyone compares buffers bytewise. Measured for this catalogue on a Ryzen 9 7900X: when half the values were missing at random, copying everything and filling only the gaps was up to 3.5x faster. Combine the input null bitmaps with AND, 64 rows per operation, before the loop over the values.
Seen in Polars: a1ff7ee8ba 2024-05-25 Numeric forward and backward fill scan plain values first, then build the bitmap from the number of leading nulls as one constant run plus a run of ones. • Also seen in DataFusion (datafusion-082): 794f30e0d8 2026-04-24 String builders without null tracking per row are introduced and used in `lower` and `upper`. The null buffer is passed in at the end. • 014457014d 2026-04-30 A common trait covers these builders, and `repeat` computes the union of the null buffers once before the loop.

### polars-072 — Count UTF-8 characters by counting non-continuation bytes
Lens: simd · Source: Polars · Also: QuestDB
Principle: The number of code points equals the number of bytes that are not of the form 10xxxxxx. Count those in bulk instead of decoding, using byte-wide counters per block.
Why it is faster: Decoding branches on each lead byte. The byte test is one signed comparison, so a full vector of bytes is handled per step, and 8-bit counters keep the most lanes. Blocks shorter than 256 bytes cannot overflow a byte counter.
Applies elsewhere: Web / backend: Enforce a character limit on UTF-8 bodies before decoding. • Native / systems: Column positions in compilers and editors, cursor movement in terminals. • Audio / DSP / graphics: Lay out captions: count glyph-bearing bytes before shaping. • Embedded: Truncate text for a display at a character boundary with no tables.
Watch out: This counts code points, not user-perceived characters. On invalid UTF-8 the two methods disagree. Measured for this catalogue on a Ryzen 9 7900X: for strings of about 12 ASCII bytes it ran at 0.85x to 1.01x of stepping by character; counting in 8-byte words was faster there.
Seen in Polars: e8663dd2d1 2026-10-15 `len_chars` subtracts continuation bytes, summing 8-bit lanes in blocks of 128, then words of 8, then the overlapping last 8 bytes; short inline strings are done with one 128-bit mask and a bit count. • c6dfa94b3f 2026-01-21 Turning a character index into a byte index counts code point starts 16 bytes at a time and skips the bulk loop when the index is small; an index at or past the byte length returns at once. • Also seen in QuestDB (questdb-061): dcd021bb30 2024-04-26 Computes the length of a text column value by testing eight bytes in one word. • 7805cf5970 2024-11-25 Returns the byte length at once when the ASCII flag of the value is set.

### polars-077 — Edit the shared byte buffer directly when lengths do not change
Lens: memory-layout · Source: Polars · Also: ClickHouse
Principle: If a replacement is as long as what it replaces, offsets and lengths stay valid. Copy the whole buffer once and overwrite matches in place; for single bytes, run one pass over all strings at once.
Why it is faster: Building every result string separately means an allocation or append and a new offset per row. A one-byte replacement over the joined buffer ignores row boundaries and vectorises as a compare and select.
Applies elsewhere: Web / backend: Normalise separators across a batch of joined strings. • Native / systems: Case folding of ASCII, path separator changes, masking digits. • Audio / DSP / graphics: Palette swaps, sample-wise substitution over packed clips. • Embedded: In-place token substitution in a transmit buffer.
Watch out: One-byte patterns must be ASCII, or they could hit part of a longer character. A longer pattern can match across a row boundary, so search it per row.
Seen in Polars: 51220dc229 2023-03-15 Replacing one byte by one byte runs over the whole values buffer and keeps the offsets; the subject claims about `15x`. • de0af33140 2023-03-16 Literal replacement with equal lengths copies the buffer once and overwrites each match in place; the subject claims about `2x`. • Also seen in ClickHouse (clickhouse-072): 7408f67fb2 2026-07-02 `replaceAll` with a one-byte pattern and replacement copies the column once and rewrites matching bytes in place; replacing a pattern by itself only copies.

### polars-089 — Point all-zero buffers at one shared zero block
Lens: allocation · Source: Polars
Principle: Keep one large read-only block of zeros for the life of the process and let every small all-zero buffer refer to it. More generally, wrap static data in the normal buffer type without reference counting.
Why it is faster: No allocation, clearing or freeing takes place, and the same physical memory stays warm. Skipping the reference count removes an atomic operation that several threads would contend on.
Applies elsewhere: Web / backend: Share one empty buffer, empty array or default headers object. • Native / systems: The zero page for untouched memory, static empty nodes. • Audio / DSP / graphics: One silence buffer for all idle inputs; one white texture as default. • Embedded: Place zero and default tables in flash.
Watch out: The block must never be written: enforce copy-on-write or a read-only mapping.
Seen in Polars: b2c8f00cb1 2026-01-20 One leaked block of 8 MiB backs all smaller zeroed buffers, for example the masks of all-null columns. • 43cc962da2 2024-09-11 The shared storage type can hold static data, whose slices need no reference counting.

### polars-090 — Let the allocator keep free pages only while memory is plentiful
Lens: allocation · Source: Polars
Principle: Allocators cache freed pages for speed. Limit that cache, purge before growing beyond the budget, and return pages at once while the program is spilling to disk.
Why it is faster: Reusing cached pages avoids system calls and page faults, which is right in normal times. Under pressure the same pages count against the budget and cause extra spilling, which costs far more than a page fault.
Applies elsewhere: Web / backend: Shrink buffer pools when a container nears its memory limit. • Native / systems: Decay settings in allocators, page-cache trimming. • Audio / DSP / graphics: Release pooled textures on a low-memory signal. • Embedded: Return a scratch arena to the shared heap before a large transfer.
Watch out: The memory held differs by design. Purging too eagerly brings page faults back into the hot path, so switch with some hysteresis.
Seen in Polars: cb74f6db10 2026-11-25 The allocator gets a limit on dirty pages and purges before the process grows further. • d02c62175a 2026-10-24 While data is spilled, freed pages go back to the operating system right away.

### polars-094 — Let workers run out of order and restore order from sequence numbers
Lens: concurrency · Source: Polars · Also: Bevy
Principle: Give each block a sequence number, let every worker collect its own results, and rebuild the order at the end from the numbers in parallel. If order does not matter, number the output freshly so that it needs no merging.
Why it is faster: A single merging consumer that always waits for the next number is a serial bottleneck and stalls everyone behind a slow block. Per-worker lists need no coordination, and placing results by position can be split across threads.
Applies elsewhere: Web / backend: Process pages of a list concurrently and place results by index. • Native / systems: Parallel compression with numbered blocks, ordered log shipping. • Audio / DSP / graphics: Render tiles or stems in any order and place them by position. • Embedded: Number packets from two radios and reorder at the sink.
Watch out: Everything is buffered until the end; for streaming output use a bounded reorder window. Sequence numbers must be unique and complete. Measured for this catalogue on a Ryzen 9 7900X: with small or few results it tied with one appending thread, 0.71x to 1.12x; where counting first is cheap, writing straight in place was up to 2.4x faster.
Seen in Polars: c8166a802a 2024-06-24 Ordered collection keeps a list per worker with sequence ids and linearises them in parallel at the end, replacing a serial k-way merge. • 7b69723431 2025-03-19 Unordered joins relabel their output blocks with a fresh atomic counter to speed up the linearizer, and size output builders from the observed matches per key. • Also seen in Bevy (bevy-123): f4dab8a4e8 2024-02-08 Queues the encoding of heavy passes as tasks, runs them in parallel and sorts the command buffers by index. That interface was dropped with a later rewrite of the render graph. • 14d366b9b5 2026-07-14 Finishes the command encoders of all systems in parallel and restores their order.

### polars-096 — Register a single waiter in an atomic slot, not under a lock
Lens: concurrency · Source: Polars
Principle: If at most one task waits for an event, publish its wake-up handle and the finished state through atomics. The waiter stores its handle first and then checks the state again.
Why it is faster: A lock costs two atomic operations on both sides and can block the finishing task. With one waiter there is nothing to queue, so a slot and a state are enough. The second check closes the gap in which completion could slip between check and registration.
Applies elsewhere: Web / backend: One-shot completion flags shared with a worker through `Atomics`. • Native / systems: Futures, one-shot channels, thread join handles. • Audio / DSP / graphics: Signal the render thread from a worker without a lock. • Embedded: Interrupt handler sets a flag, the main loop registers and re-checks.
Watch out: Needs sequentially consistent operations (a store followed by a load must not be reordered), and it breaks silently with two waiters. A late wake after `poll` returned true must be harmless. Prefer a tested library type. Measured for this catalogue on a Ryzen 9 7900X: with two threads racing over a million events a lock was about 3.5x faster; shorter races varied from 0.5x to 3.1x; flag and handle in one word was faster.
Seen in Polars: e1179c8d83 2025-01-07 Joining a task uses an atomic waker instead of a waker guarded by a mutex.

### polars-101 — Wake a worker close to the data first
Lens: scheduling · Source: Polars
Principle: On machines with several memory regions, record which region each worker belongs to. When new work appears, prefer an idle worker in the region of the thread that created it, and go elsewhere only if none is idle.
Why it is faster: Fresh data sits in the caches and local memory of the producing region. A worker there reads it without crossing the interconnect. The fallback keeps all cores busy.
Applies elsewhere: Web / backend: Route follow-up jobs to the process that already holds the session. • Native / systems: Work stealing by cache or socket distance. • Audio / DSP / graphics: Keep a voice group or tile row on the same core cluster. • Embedded: On dual-core chips, run the consumer on the core that owns the RAM bank.
Watch out: The chosen worker differs by design. Strong affinity can leave remote cores idle, and containers may hide the topology.
Seen in Polars: 4e69898ff0 2026-08-11 The async executor of the streaming engine became NUMA-aware: waking looks for an idle worker in the waking thread's region first.

### polars-104 — Divide the last pieces of work among all threads
Lens: scheduling · Source: Polars
Principle: With one large task per thread, the final tasks leave most threads idle. Look ahead to know when the last tasks start and split those more finely.
Why it is faster: Total time is set by the thread that finishes last. Coarse tasks are cheap for most of the run, and splitting is only needed where there is nothing else for idle threads to do.
Applies elsewhere: Web / backend: Shard the final large export page further when workers run dry. • Native / systems: Guided self-scheduling, link-time work queues. • Audio / DSP / graphics: Subdivide the last render tiles. • Embedded: Share the last frame between both cores.
Watch out: Splitting must be possible without repeating shared set-up such as a dictionary decode. Unknown input length needs a look-ahead of one task. Measured for this catalogue on a Ryzen 9 7900X: with 16 equal tasks for eight threads and a set-up of 20% per piece it ran at 0.88x to 0.92x; with 60 tasks it changed nothing.
Seen in Polars: c7888ded87 2025-01-31 The Parquet reader looks one row group ahead to recognise the last one, and splits its decoding among all threads.

### polars-105 — Ask for memory before starting work, and wait for relief in progress
Lens: scheduling · Source: Polars
Principle: Operators reserve memory for state that cannot be spilled from one shared pool, before allocating. If the pool is exhausted while spills are running, wait for those instead of starting more.
Why it is faster: Independent guesses about free memory add up to overcommitment, followed by swapping or an abort. One account keeps the sum below the limit, and waiting for spills already under way avoids writing out more data than needed.
Applies elsewhere: Web / backend: Limit concurrent uploads by total bytes, not by count. • Native / systems: Sort and hash memory grants, build systems with memory-aware job slots. • Audio / DSP / graphics: Reserve texture budget before streaming a new level. • Embedded: Static memory plan per task, checked before start.
Watch out: Peak memory differs by design; the work done is the same. A task that holds one grant and waits for another can deadlock, so request all at once or in a fixed order.
Seen in Polars: 24df2cfaa4 2026-11-03 Streaming operators take a grant from a shared pool for memory they cannot spill. • 48de7aeb5f 2026-10-25 Tasks over the memory budget wait for spills already in progress.

### polars-107 — Apply trivial steps inside the neighbouring stage
Lens: scheduling · Source: Polars
Principle: Renaming, reordering or adding constants does not deserve its own pipeline stage. Let the connection between two real stages apply it on the way through.
Why it is faster: A stage means a task per thread, a channel hand-over and a wake-up for each block. The trivial step itself is a few pointer moves per block and is lost in that overhead.
Applies elsewhere: Web / backend: Merge tiny middleware or stream transforms into one function. • Native / systems: Operator fusion in compilers and stream processors. • Audio / DSP / graphics: Fold a gain or channel swap into the next processor's loop. • Embedded: Do unit scaling inside the driver callback.
Watch out: Fused steps vanish from per-stage metrics. Keep them pure and cheap; a slow step needs its own parallelism.
Seen in Polars: 01941d3e23 2026-12-08 Column renames and constant columns in the streaming plan are applied by the bridge between nodes, with no additional stage.

### polars-112 — Fetch the end of a file with a suffix request instead of asking for its size first
Lens: networking · Source: Polars
Principle: If the metadata sits at the end, request "the last N bytes". The reply contains the data and, in its headers, the total size.
Why it is faster: It saves a full round trip per file, which is most of the time for many small files. If N was too small, one more request for the exact rest is needed.
Applies elsewhere: Web / backend: Read zip directories, PDF trailers or log tails from object storage. • Native / systems: Container formats with an index at the end. • Audio / DSP / graphics: Media files with their index atom at the end. • Embedded: Read the last log page of a remote device in one transaction.
Watch out: Some servers do not support suffix ranges or ignore them and send the full file, so check the status code. Handle a zero-length object.
Seen in Polars: 07988fc518 2026-09-15 A suffix range request yields the Parquet footer and the object size at once, without a separate size request; Azure falls back to two requests.

### polars-113 — Let a rate limit follow demand until the first throttle response
Lens: networking · Source: Polars · Also: Velox
Principle: Start with a modest limit and keep it a few times above the measured demand while the server never complains. After the first rejection, cut the rate and then grow in small steps.
Why it is faster: A cautious fixed ramp delays short jobs that the server could have served at once. Once a rejection has shown where the limit is, slow growth around that point avoids repeated rejections and retries.
Applies elsewhere: Web / backend: Client-side limits for third-party APIs with undocumented quotas. • Native / systems: Slow start and congestion avoidance in transport protocols. • Audio / DSP / graphics: Adaptive bitrate: rise quickly at first, carefully after a stall. • Embedded: Raise bus speed until the first error, then back off a step.
Watch out: The rates differ by design. Many clients that start together can trip the limit at once, so add jitter and honour retry hints. For open requests: add one per success, halve on overload, keep at least one, and ignore errors that come from bad input.
Seen in Polars: bd4b38fafe 2026-11-05 The cloud read limiter is kept at four times the measured demand or more, checked every 100 ms, until a throttle response arrives. After that it grows by constant factors per busy interval without throttling. • Also seen in Velox (velox-142): dc9e9f369b 2026-04-20 Remote calls in batches adjust the number of open batches: one more after a success, half after a batch with more than 50 % real errors or a retry signal. A large input is also cut into calls of a set size. • 349e414fd8 2026-10-14 In a later version that reacts to latency, successes without a usable time still let the window grow by one per full window of clean results, and any error resets the count.

### polars-116 — Walk set bits a word at a time, and treat full words as a range
Lens: compression · Source: Polars · Also: Valkey, DataFusion, Velox
Principle: To visit the positions selected by a bitmap, load a whole word, skip it when zero, extract set bits one by one when mixed, and emit a plain counted loop when it is all ones. It pays when masks are mostly empty or mostly full.
Why it is faster: Testing every bit costs a load, a shift and a hard-to-predict branch per position. A word test disposes of 32 or 64 positions at once, and a counted loop over a full word needs no bit manipulation. Mixed words cost one iteration per set bit.
Applies elsewhere: Web / backend: Permission or feature bitsets, roaring-style id sets, allow-lists over dense ids. • Native / systems: Free-slot bitmaps in allocators, dirty-page maps, ready-lists in event loops. • Audio / DSP / graphics: Active-voice masks, tile coverage masks, visibility bitsets. • Embedded: Pending-interrupt words and GPIO change masks: use count-trailing-zeros instead of polling each bit.
Watch out: Bits past the logical end must be cleared, or the loop reports positions that do not exist. For alternating masks the per-word bookkeeping can lose to a branch-free selection. Measured for this catalogue on a Ryzen 9 7900X: with half the rows selected at random, always storing and moving on by the bit was up to 1.4x faster.
Seen in Polars: 3ec0fdbe0e 2026-11-06 The set-bit iterator walks consecutive full words as a plain range, so that, per its comment, dense stretches cost about as much as counting. A variant without an exact length avoids counting the bits first. • c75fecd64c 2024-02-29 Boolean filters read the mask in 32-, 56- or 64-bit words and use the set-bit index iterator; the commit subject claims `1-100x`. • 9394679e70 2024-03-28 The bitmap iterator loads a 64-bit word at a time and takes the odd-sized load up front, so every load in the hot loop is a full 8 bytes. • Also seen in Valkey (valkey-135): faac14ab9c 2025-11-26 Cluster messages carry a bitmap of slots. Two functions now read it as 64-bit words and leave the loop early when the answer is known. • Also seen in DataFusion (datafusion-075): 05b6de3e47 2026-12-02 Hashing of primitive columns with nulls works in chunks of 64 rows. A chunk with at least 48 valid rows is hashed completely, and the old hashes of its null rows are written back. • 042727ced2 2026-11-08 Spreading dictionary hashes over rows with null keys visits only valid keys, so the cost depends on their number. • b40ef06a7a 2026-10-11 The same loop had been split into four variants, one for each combination of nulls in keys and values. • Also seen in Velox (velox-078): 92adc0a6ce 2022-02-10 Loops over a selection had two speeds, full and slow, and one unselected row made a batch of 1,000 take 536.78 instead of 315.71 microseconds. The new loop treats each word by itself and slows down only with the number of unset bits.

### polars-117 — Combine a mask of a mask with a bit-deposit, not through index lists
Lens: compression · Source: Polars
Principle: When a second mask describes only the items that passed a first mask, expand it into the positions of the first mask's ones, a word at a time. The result is one mask over the original items.
Why it is faster: Each word takes one deposit instruction and one population count, instead of a loop over items with two cursors. A full first word passes the second mask through unchanged. Without a fast deposit instruction, loop over the set bits only.
Applies elsewhere: Web / backend: Multi-stage filters in a search service, where the second stage only saw survivors. • Native / systems: Nested selection vectors in interpreters and query engines. • Audio / DSP / graphics: Two-level culling: per-tile mask, then a mask over only the visible items. • Embedded: Sparse register updates described by a mask over enabled channels.
Watch out: Some CPUs implement deposit in slow microcode, so choose at run time. The inner mask must have exactly as many entries as the outer mask has ones. Measured for this catalogue on a Ryzen 9 7900X: without a deposit instruction, and with 1% of the rows passing the first test, an index list was 7x faster than depositing by shifts.
Seen in Polars: 9cb2c047d5 2026-12-01 Two predicate masks, where the inner one indexes the set bits of the outer one, are composed 32 bits at a time with a parallel bit deposit where the CPU has a fast one, else with a lowest-set-bit loop; an all-ones word passes the inner bits straight through.
