# Tantivy — technique cards (40)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### tantivy-NNN " tantivy.md

### tantivy-004 — Ask an iterator whether it contains a value instead of moving it to the next match
Lens: algorithms · Source: Tantivy
Principle: An intersection needs a yes or no for its candidate, but a regular seek must also find the next match after a miss. Add a weaker operation that returns either found, or a lower bound for the next match. The driving iterator then decides where to go next.
Why it is faster: For iterators that have to scan or decode to find their next element, such as a filter over an unindexed column, the miss path is by far the most expensive one. The weak operation turns it into a single point lookup. The returned bound still lets the driver jump when one is cheaply available.
Applies elsewhere: Web / backend: Evaluate expensive predicates only on rows produced by a selective index. • Native / systems: Offer a contains operation on lazily evaluated sets beside their iterator. • Audio / DSP / graphics: Test visibility for the few picked objects and not for the full scene. • Embedded: Poll one status bit for a candidate channel rather than scanning for the next active one.
Watch out: After a miss, the iterator may be in a state where its current position means nothing. Document which calls are allowed next, and test all implementations against one shared contract test.
Seen in Tantivy: 923f0508f2 2025-12-30 Introduced the exact seek for intersections together with a cost estimate; unlike a normal seek it does not have to reach the next hit. • b86caeefe2 2026-01-23 Gave it a clear result type, found or lower bound, and fixed a case where the end marker was reported as a member. A small improvement across all intersection benchmarks was observed. • f313f22df7 2026-06-16 Implemented it as a point lookup for column range filters: intersections with a rare term became up to 98.05% faster (0.1052 ms after the change). • a03870d41b 2026-08-20 Same for existence filters: a term with 0.01% density combined with a column that is 0.1% populated became 99.7% faster. • 98ebbf922d 2026-01-30 Used it for exclusions, testing each excluded iterator in turn rather than building their union first. • 66ff8466d5 2026-09-08 Pitfall: the override for buffered unions was disabled, because a miss in one child followed by a hit in another could leave a child unaligned.

### tantivy-006 — Combine dense sorted streams through small bitmap windows
Lens: algorithms · Source: Tantivy
Principle: Process the id space in windows of a few thousand ids. Each stream sets its bits in a small bitmap, the bitmaps are combined with AND or OR, and a population count gives the number of results. Keep the window in the first-level cache.
Why it is faster: A merge compares and branches for each element, and a union needs a heap or a minimum search over all streams. Setting a bit is one independent operation per element, and the combination handles 64 ids per instruction. For counting, the ids never need to be materialised.
Applies elsewhere: Web / backend: Combine user segments or tag filters for a count without materialising ids. • Native / systems: Merge many sorted runs of integers with a window bitmap and no heap. • Audio / DSP / graphics: Compute the union of dirty rectangles or active tiles through bitmaps. • Embedded: Combine event masks of several channels with word-wide logic.
Watch out: For sparse streams most windows are empty, and clearing and scanning them dominates. Switch by density, and jump the window base to the next existing id. Measured for this catalogue on a Ryzen 9 7900X: below about one id in 256 it ran at 0.04x to 0.94x of a merge on 2 million ids, and a 4x4 SIMD block intersection was never slower
Seen in Tantivy: fb5476d5de 2018-02-02 Introduced the union that fills a bitmap over a horizon of ids and then drains it. • 9a706c296a 2018-02-19 Doubled that horizon from 32 to 64 words. • da3d372e6e 2018-02-19 Counts a union by population count on the window words without producing any id. • d2c1b8bc2c 2026-04-06 Added windowed counting for intersections in 1,024-id windows, used when the first list is dense. The current code requires it to cover at least 1/32 of the documents.

### tantivy-008 — Abandon a candidate when the remaining parts cannot save it
Lens: algorithms · Source: Tantivy
Principle: If a score is a sum of parts that become available one by one, precompute the sum of upper bounds of all later parts. After adding each part, compare the partial score plus that suffix bound with the threshold, and drop the candidate as soon as it cannot win.
Why it is faster: The expensive step is fetching the next part, which is a seek into another list. The test costs one addition and one comparison, and it removes the most expensive fetches first. The suffix sums are computed once per window and not per candidate.
Applies elsewhere: Web / backend: Stop computing a multi-part relevance or risk score once it cannot reach the cut. • Native / systems: Use partial distance elimination in nearest-neighbour search. • Audio / DSP / graphics: Leave the sum of absolute differences early in motion search. • Embedded: Abort a template match in a classifier when the remaining features cannot reach the limit.
Watch out: The bounds must be valid for the window in which they are used, so take the smallest end of all blocks involved. With floating-point sums, a different order of additions can change the last bit and flip a tie.
Seen in Tantivy: 63da5a21b2 2026-04-26 Added a block-max loop for intersections: the rarest term leads, its scores are computed for a whole block and filtered without branches, and the other terms are only consulted for survivors. The suffix sums improved three-term intersections by about 8% and left two-term queries unchanged.

### tantivy-009 — Invert the loops: let each source mark a bitmap
Lens: algorithms · Source: Tantivy
Principle: To find the rows that appear in at least one of many sources, do not ask every source about every row. Let each source list its own rows once and set a bit for each. The union is then read from the bitmap.
Why it is faster: Asking costs rows times sources. Marking costs the number of entries that exist, plus one pass over the bitmap. With thousands of sparse sources the difference is orders of magnitude.
Applies elsewhere: Web / backend: Compute the set of affected users from many change lists. • Native / systems: Compute the union of many posting lists or free lists. • Audio / DSP / graphics: Mark touched tiles from all draw calls before processing tiles. • Embedded: Collect all dirty channels from several event sources in one flag word.
Watch out: The bitmap costs memory for the whole row range even when few rows match. For two or three sources, direct checks are faster and can stop at the first hit.
Seen in Tantivy: 203751f2fe 2025-09-16 Existence queries over a dynamic JSON field checked every document in every sub-column. With a bitmap, 256 sub-columns became 99% faster and 65,536 became 99.97% faster. Four and five sub-columns became 43% and 21% slower, so the code keeps the direct check below four.

### tantivy-010 — Keep the top K in a buffer of 2K and cut it at the median
Lens: algorithms · Source: Tantivy · Also: Faiss
Principle: Append candidates to a buffer of twice the wanted size. When it is full, partition it around the K-th best element, drop the worse half, and use the K-th value as a threshold that rejects later candidates at once. Sort only the final K.
Why it is faster: Partitioning 2K elements is linear, and it happens once per K accepted items, so an accepted item costs constant time on average. A heap costs a logarithmic number of unpredictable swaps for each accepted item. Rejected items cost one comparison in both.
Applies elsewhere: Web / backend: Compute top products, slowest requests or best matches from a stream. • Native / systems: Use it for ORDER BY … LIMIT with a large limit. • Audio / DSP / graphics: Pick the loudest partials or brightest lights per frame. • Embedded: Use a fixed array of 2K entries for the K largest readings; no heap code is needed.
Watch out: The threshold lags behind the true K-th best between cuts. If other code uses it to skip work, a heap may be better. Ties are only right when ids arrive in ascending order; otherwise include the id in the comparison. Measured for this catalogue on a Ryzen 9 7900X: on ascending scores it ran at 0.21x to 0.91x of selecting once over all rows, and with block skipping on evenly spread scores a heap was up to 1.4x faster
Seen in Tantivy: b525f653c0 2023-09-27 Replaced the binary heap by this buffer with a linear-time selection. • c0f21a45ae 2025-12-18 Made the threshold test strict and wrote down the rule behind it: ids are pushed in ascending order, so an equal key can never displace an earlier one. • Also seen in Faiss (faiss-029): e1adde0d84 2020-11-04 Added a reservoir result collector for k of 100 and more; the message reports 10% to 50% faster search on datasets of 10,000 vectors. • 6d0bc58db6 2020-12-03 Reused the reservoir in the vector-scan result handlers.

### tantivy-013 — Fuse a small nested grouping into one flat grid
Lens: algorithms · Source: Tantivy
Principle: If items are grouped by A and then by B, and the product of both ranges is small, count into a flat array indexed by a times width plus b in a single pass. Expand the grid into the normal nested result at the end.
Why it is faster: The general path keeps per-group state, buffers row ids for each group and later fetches the second column again in scattered order. The grid needs two sequential column reads and one increment. Totals per outer group are row sums, so they need no counters of their own.
Applies elsewhere: Web / backend: Compute status by minute or country by device tables for a dashboard in one pass. • Native / systems: Aggregate by two small dictionary columns with a combined code. • Audio / DSP / graphics: Build a joint histogram of two image channels. • Embedded: Count state transitions in a small matrix.
Watch out: The row sums equal the group totals only if each row lands in exactly one inner cell. With filters, missing or multiple values, count the totals separately. Check the size of the product before allocating. Measured for this catalogue on a Ryzen 9 7900X: with 1000 x 1000 groups and only 20,000 rows, clearing and reading the grid made it run at 0.45x of row lists
Seen in Tantivy: 2c8536ab11 2026-06-10 Added the fused collector for a term grouping with a time histogram below it, used when the grid is small. It hands its result to the regular builders, so merging across segments stays unchanged. • 3bd8a6b4d1 2026-07-29 Avoids decoding the time column when all rows fall in one bucket, and splits hot cells into lanes. • ef13489d63 2026-06-11 Derives the totals from the grid when no bounds filter values, worth about 17%. The message adds that reading fields from memory in the hot loop, instead of from locals, measured about 15% slower.

### tantivy-015 — Search a prefix-compressed list without rebuilding the keys
Lens: algorithms · Source: Tantivy
Principle: In a sorted list where each key stores the length of the prefix it shares with its predecessor plus a suffix, a search needs only one number: how many bytes of the target are matched so far. If the next key shares more than that, it is still too small. If it shares less, it is already too large. Only an equal length requires a comparison.
Why it is faster: Most entries are decided by comparing two small integers. The bytes of the shared prefix are never copied or compared again, and each byte of the target is matched at most once per descent.
Applies elsewhere: Web / backend: Seek inside prefix-compressed index pages or sorted string blocks. • Native / systems: Search front-coded symbol tables and path lists. • Audio / DSP / graphics: Search delta-coded event lists by tracking state and not absolute values. • Embedded: Look up keys in compact flash dictionaries without a key buffer.
Watch out: The three cases are easy to get wrong when the target is a prefix of a key or the reverse, and for the empty key. Test with a tiny alphabet and compare with full key reconstruction. Measured for this catalogue on a Ryzen 9 7900X: if full sorted keys can be kept in memory, a binary search over them was 3.5x to 4.1x faster at 256 keys and over 25x at 4,096
Seen in Tantivy: a4f7ca8309 2023-03-06 Implemented the position lookup of a term directly on the delta reader, tracking the matched prefix length. • bec1b08bdf 2026-09-23 Moved this matching into a comparator shared by the streamers and used it for range bounds. The message explains that it does fewer slice comparisons overall, which improves throughput. • fcf5a25d93 2023-03-08 The reverse lookup from position to term uses the delta reader directly as well, and advances over entries without the general streaming layer.

### tantivy-016 — Test whether a pattern can match anything between two block keys
Lens: algorithms · Source: Tantivy
Principle: A sparse index knows the last key of each block, so all keys of a block lie in a known interval. Run the pattern automaton against the interval and read a block only if some string inside it could match.
Why it is faster: A few hundred automaton steps on index data that is already in memory replace a read and a decompression. The pattern does not need a fixed prefix for this, since any automaton that can report a dead state works.
Applies elsewhere: Web / backend: Skip index pages for LIKE patterns or regex filters with minimum and maximum keys. • Native / systems: Test sorted runs against a predicate on their key range. • Audio / DSP / graphics: Skip file chunks whose value range cannot contain a searched pattern. • Embedded: Skip log pages whose identifier range cannot match a mask.
Watch out: The test may answer true too often but never false by mistake. The interval is open at the lower end and closed at the upper one. Anything derived from position must come from the index.
Seen in Tantivy: 3c30a41c14 2024-07-13 Added the function that decides whether an automaton can match any key between two block boundaries. • 7e901f523b 2024-07-13 Used it to produce only the candidate blocks of a dictionary. • 1f6a8e74bb 2024-07-13 Made the streamer work over a dictionary of which only the candidate blocks are loaded. • 7f6685f5d6 2026-08-04 Pitfall: the ordinals were counted from the rows read, so skipped blocks shifted them, and a term was reported at 999 when its real position was 262,142.

### tantivy-018 — Search a large index through layers of every eighth entry
Lens: algorithms · Source: Tantivy
Principle: Above the full list of block checkpoints, store a second list with the last key of each group of eight, and repeat until one group remains. A lookup reads one group in each layer.
Why it is faster: A lookup touches a logarithmic number of small groups, each contiguous and compressed together. Nothing has to be loaded or decoded completely when the file is opened, and only the visited groups are paged in.
Applies elsewhere: Web / backend: Read only the needed parts of an index in object storage. • Native / systems: Build static B-trees from sorted data in one pass. • Audio / DSP / graphics: Store multi-level seek tables for long recordings. • Embedded: Look up records in flash with a few bytes read per level.
Watch out: Each layer costs at least one possible cache miss or read, so choose the group size to match a cache line or a page. Test the last incomplete group and targets beyond the end. Measured for this catalogue on a Ryzen 9 7900X: on an uncompressed array it gained only 1.1x to 1.2x over binary search on random targets, where a branchless binary search gained 3.6x to 5.4x up to 64,000 entries
Seen in Tantivy: 7f0e61b173 2020-11-10 Rebuilt the skip index in layers with a period of 8 checkpoints. Checkpoints hold start and end offsets and are compressed in groups, which the message says gives better compression.

### tantivy-021 — Parse a common prefix once and then look ahead
Lens: algorithms · Source: Tantivy
Principle: If two grammar alternatives start with the same construct, do not try the first, fail behind the construct and parse it again for the second. Parse it once and decide from the next token.
Why it is faster: If the construct is recursive, each nesting level doubles the work, so the time grows exponentially with depth. With one parse and one token of look-ahead it is linear.
Applies elsewhere: Web / backend: Check user-supplied query languages with deeply nested input. • Native / systems: Restructure parser combinator alternatives with a shared first part. • Audio / DSP / graphics: Parse nested patches or shader expressions with one token of look-ahead. • Embedded: Write command parsers without backtracking for bounded time.
Watch out: Exponential behaviour is invisible in tests with shallow input, so add a deep nesting test. Limit the depth as well, since recursion still uses stack.
Seen in Tantivy: 89f0cef807 2026-04-24 Fixed a query parser that needed exponential time for nested parentheses. A query nested 20 deep took 0.87 s and one nested 25 deep 28.23 s; both take less than a microsecond after the change. A plain one-word query went from 650 to 308 ns.

### tantivy-025 — Thread the current candidate through construction
Lens: laziness · Source: Tantivy
Principle: Creating an iterator often includes positioning it on its first match, which can be expensive. When several are created for an intersection, pass the largest position found so far into the next constructor. Stop constructing as soon as one reports that nothing is left.
Why it is faster: Positions before the current candidate can never be part of the result, so finding them is wasted. Later iterators start near the first possible match, and an empty intersection is detected before the remaining members are opened.
Applies elsewhere: Web / backend: Pass the highest cursor found so far to each further paginated source of a merge. • Native / systems: Give each opened run of a merge join the current lower bound. • Audio / DSP / graphics: Open additional media streams directly at the current play position. • Embedded: Start each log reader at the newest start time of the others.
Watch out: The bound can differ between the two forms before the final alignment, but the first common position is the same. The constructor must accept a target below its first element. Counted: with ordinary lists passing the bound on saved only 1% of the steps. It pays when opening is expensive or the lists often have nothing in common.
Seen in Tantivy: 79eedf4a81 2026-09-03 Added the joint operation of building a scorer and seeking it to the current candidate. The intersection threads its candidate through all members, and returns an empty result once the end is reached. Phrase queries have partial support for it.

### tantivy-027 — Rank by a cheap internal key and convert only the winners
Lens: laziness · Source: Tantivy
Principle: Rank by the raw stored representation as long as its order equals the order of the final value: an order-preserving integer, or a term number in a sorted dictionary. Convert to the public type after the K best are known.
Why it is faster: Millions of candidates are compared but only K are returned. Integer comparisons replace date construction or string fetches, which may involve decompression and allocation.
Applies elsewhere: Web / backend: Sort by the numeric column and format dates or currency only for the page shown. • Native / systems: Compare normalised key prefixes or dictionary codes in a sort. • Audio / DSP / graphics: Rank by squared distance or energy and take the root for the winners. • Embedded: Rank raw ADC counts and convert to units for display.
Watch out: Dictionary ordinals are only comparable inside one dictionary, so convert before merging partitions. The mapping must be strictly increasing, including negative numbers and missing values.
Seen in Tantivy: 674cae8ee2 2020-09-30 Top documents by a date or signed integer are now compared as raw 64-bit keys, and converted only for the selected ones; the message calls the earlier approach most likely catastrophic for dates. • 63c66005db 2025-12-01 Generalised it: a sort key has a separate segment-level form, and strings are compared by their dictionary ordinal.

### tantivy-031 — Offer an iteration mode that does not build unused fields
Lens: laziness · Source: Tantivy
Principle: If many callers read only part of each record, provide an iterator that skips the rest, and make it a different type so that access to the missing field does not compile.
Why it is faster: Rebuilding a key costs a copy for each entry, including those that a filter rejects. A type parameter whose buffer does nothing removes the copy with no runtime test, and the shared iteration code exists only once.
Applies elsewhere: Web / backend: Let an ORM or a row iterator skip columns that are not selected. • Native / systems: Provide values-only iteration for tree maps with derived keys. • Audio / DSP / graphics: Skip side data such as names in an animation or event stream. • Embedded: Parse only the needed fields of a frame and step over the others.
Watch out: Bounds and filters may still need parts of the skipped field. Here the upper-bound check had to be reformulated to work on prefix and suffix.
Seen in Tantivy: e988ecb7a1 2026-10-07 Added keyless streaming to the dictionary. The message notes that keys had been rebuilt even for entries that the automaton rejects, while many callers only use values or ordinals. Range queries, automaton queries and warm-up paths were switched over.

### tantivy-039 — Fetch adjacent offsets with one shared lookup
Lens: caching · Source: Tantivy
Principle: Variable-length records are described by offsets, and every read needs offset i and offset i + 1. Offer a pair read that locates the containing block once and decodes both. Fall back to two reads only when the pair straddles a block boundary.
Why it is faster: The block lookup, header load and parameter setup are shared, which roughly halves the overhead of the most common access pattern. The straddling case occurs once per block.
Applies elsewhere: Web / backend: Read both ends of a string slice from an offsets array in one call through a column interface. • Native / systems: Read row pointers of a sparse matrix or the bounds of a hash bucket as a pair. • Audio / DSP / graphics: Fetch the two neighbouring samples needed for interpolation from one compressed block. • Embedded: Read a start and end address from a flash directory in one bus transaction.
Watch out: The wrapper types around the column must forward the pair read, or callers silently get the default of two separate reads. Measured for this catalogue on a Ryzen 9 7900X: with 16-bit offsets and a cheap header, the pair read gained only 0.98x to 1.16x, because the compiler and processor already share most of the work
Seen in Tantivy: 13edc66706 2026-11-25 Added a pair read to the column interface, implemented it for the blockwise linear codec so that both offsets share the block lookup, and used it for multi-valued ranges and for the offsets of variable-length text blocks.

### tantivy-041 — Keep the automaton states of the shared prefix
Lens: caching · Source: Tantivy
Principle: When an automaton runs over sorted, prefix-compressed keys, keep the state after each byte in a stack. For the next key, cut the stack to the shared prefix length and feed only the suffix.
Why it is faster: Sorted keys share long prefixes, so most transitions would repeat those of the previous key. The stack makes the number of transitions equal to the number of suffix bytes stored.
Applies elsewhere: Web / backend: Match routes or globs over a sorted path list. • Native / systems: Walk a trie and a pattern in lockstep, with one state per depth. • Audio / DSP / graphics: Resume a parser or decoder state at a shared preset header. • Embedded: Validate sorted command strings with a small state stack.
Watch out: The stack must hold states for the whole current key, even for bytes after a failure, or later truncation reads the wrong entry. Alternatively store the failure depth. Measured for this catalogue on a Ryzen 9 7900X: with short keys over three letters and 32 to 256 entries it gained only 1.2x to 1.5x
Seen in Tantivy: aac95014b3 2026-09-23 Reworked the term streamer around the delta entries: the state stack is truncated to the common prefix. The start-up phase, which still checks the lower bound, is split from the main loop. • 6c311b311d 2026-09-24 Builds on the same stack and also remembers the depth from which every continuation is accepted.

### tantivy-048 — Look up the length class of a byte in a 16-entry table
Lens: lookup-tables · Source: Tantivy
Principle: When the leading bits of a byte determine a length, index a tiny table with its high four bits. This replaces decoding the element or testing one bit pattern after another.
Why it is faster: The table fits in 16 bytes, and the lookup is a shift and a load for all inputs. Mixed data does not cause mispredictions, and no code point has to be assembled just to find where the next one starts.
Applies elsewhere: Web / backend: Classify characters in a tokenizer by table. • Native / systems: Decode instruction or message lengths from the first byte. • Audio / DSP / graphics: Find the length of MIDI messages from the status nibble. • Embedded: Dispatch protocol frames by a type nibble.
Watch out: The table assumes valid input. A continuation byte as the first byte gives a wrong but harmless step here, and a truncated last character runs past the end, so validate first. Measured for this catalogue on a Ryzen 9 7900X: it ran at 0.20x to 0.49x of the branches on uniform text, 1.3x to 1.6x on long mixed text; testing every byte branch-free was over 2x faster
Seen in Tantivy: e75bb1d6a1 2018-10-30 Fixed n-gram tokenisation for non-ASCII text, decoding each code point only once and taking its width from a table of 16 entries.

### tantivy-049 — Search a small fixed block by counting comparisons
Lens: branching-fast-paths · Source: Tantivy
Principle: In a sorted block of fixed size, compare the target with several evenly spaced pivots at once and count how many are smaller. The count selects the sub-block. Repeat until a few elements remain, and count those too. Every search does the same work, so nothing has to be predicted.
Why it is faster: A classic binary search takes a branch that goes either way half of the time, and each step waits for the one before. Counting has no data-dependent branch, and the comparisons inside a level are independent, so they run in parallel or as one vector compare. More comparisons are executed, but they cost less than one misprediction.
Applies elsewhere: Web / backend: Search the keys of a B-tree node or a small sorted route table. • Native / systems: Lay out index nodes so that one level of pivots fills one or two vector registers. • Audio / DSP / graphics: Find a segment in a short breakpoint table for an envelope or a transfer curve. • Embedded: Get constant-time lookups in calibration tables, which also helps worst-case timing analysis.
Watch out: Real blocks are often partly filled. Pad the unused tail with the largest possible value so that the search needs no length. Look at the generated code, because compilers sometimes turn the conditional add back into a branch. Measured for this catalogue on a Ryzen 9 7900X: on independent lookups a branchless binary search was 1.1x to 2.1x faster in most cases, and in-order targets in cached blocks ran at 0.35x to 0.73x of the branchy search
Seen in Tantivy: 6892995d02 2026-06-28 Replaced the seven-step branchless binary search with an 8-way search over the 128-entry block. The title reports 10% faster intersections. • 82bee54a00 2026-06-29 Dropped the unchecked indexing again, as the compiler proves the bounds for fan-outs from 2 to 32 and removes the checks itself. • f0ee69d9e9 2021-07-30 Before that, a plain branchless binary search had replaced a combination of exponential and vectorised linear search: the intersection benchmark went from 2,093,697 to 1,747,726 ns, and skipping with 10% density from 615,229 to 478,830 ns. • a8cc5208f1 2019-03-20 The earlier vectorised linear search counted smaller values over the whole block, which uses the same counting idea.

### tantivy-052 — Find a bucket by counting the boundaries that are not larger
Lens: branching-fast-paths · Source: Tantivy
Principle: With at most a handful of buckets, precompute the first raw value of every bucket and compute the bucket as the number of boundaries that are less than or equal to the value. Fill unused boundary slots with a value above any input.
Why it is faster: This replaces decoding, a subtraction and a division for each value by a fixed number of comparisons without branches, which fit in one vector register. The boundaries live in the raw encoded domain, so the value is never decoded.
Applies elsewhere: Web / backend: Map latencies to the few buckets of a metrics histogram. • Native / systems: Assign keys to partitions by comparing with a few splitters. • Audio / DSP / graphics: Select a velocity layer, a detail level or a tone band. • Embedded: Classify a battery voltage into a few charge levels.
Watch out: The cost grows with the number of buckets, so switch to division or a search at around eight. Find the boundaries with the same rounding as the original formula, for example by a binary search on that formula. Measured for this catalogue on a Ryzen 9 7900X: at 8 buckets without AVX it only tied the division, at 16 it ran at 0.54x to 0.63x, while a prepared reciprocal gained about 1.5x
Seen in Tantivy: 3bd8a6b4d1 2026-07-29 Precomputes boundaries for histograms that cover few buckets, and skips reading the time column when there is only one bucket.

### tantivy-053 — Assign all ids up front when the table is small
Lens: branching-fast-paths · Source: Tantivy
Principle: Creating per-group state at first sight puts a test in front of every update. If the number of possible groups is small, create all of them before the loop and drop the test. For large sparse ranges, keep the lazy variant so that unused groups cost nothing.
Why it is faster: The first-seen branch disappears together with its load and compare. The setup is bounded by the threshold. Making the choice a compile-time parameter keeps each loop free of the mode check as well.
Applies elsewhere: Web / backend: Pre-create metric series for all known labels. • Native / systems: Pre-fault or pre-initialise small tables before a parallel loop. • Audio / DSP / graphics: Preallocate all voices or channels at load time. • Embedded: Initialise all driver contexts at boot rather than on first use.
Watch out: Eager groups that never occur must be filtered from the result. They also enlarge everything that is sized by the number of ids, such as nested state. Measured for this catalogue on a Ryzen 9 7900X: it ran at 0.88x to 1.43x of the lazy test, which predicts well; counting directly by key without ids was 1.2x to 2.7x faster than both
Seen in Tantivy: 277e59776b 2026-07-06 Bucket ids are assigned eagerly below 4,096 terms and lazily above. Both are instances of one generic type with a compile-time flag. The message states that eager assignment fixes a 6 to 11% regression in the hot loop.

### tantivy-060 — Override bulk operations in adapters and wrappers
Lens: compiler-build · Source: Tantivy
Principle: An interface often has a slow default for iteration and range reads, built from single reads. A wrapper that maps, boxes or shares another object must forward these bulk methods to the wrapped object. If it does not, the fast implementation underneath is never reached.
Why it is faster: A single read may have to search or decode a block from its start, so a scan made of single reads can be far more expensive than one sequential pass. Forwarding restores the cost of the underlying sequential path.
Applies elsewhere: Web / backend: Make stream and collection wrappers forward bulk read, size and iterate methods. • Native / systems: Forward vectored writes and sized reads through I/O adapters. • Audio / DSP / graphics: Let a processing-node wrapper forward the block method, not the per-sample one. • Embedded: Forward burst transfers through a bus abstraction layer.
Watch out: Nothing fails when the forwarding is missing; the code is only slow. Add a benchmark through the wrapper type, or remove the default implementation so that a missing method is a compile error.
Seen in Tantivy: e029fdfca7 2022-09-15 A monotonic mapping wrapper used the default range read and iterator, which caused a very strong regression for some columns used in merges. Both are now forwarded. • 20c87903b2 2022-09-23 Training the linear codec called the random access method for each position, which is slow for multi-valued columns. Passing the iterator brought a merge benchmark from 158.3 ms to 73.9 ms.

### tantivy-066 — Index only the entries that have data
Lens: memory-layout · Source: Tantivy
Principle: A start-offset array with one entry per row is wasteful when most rows are empty. Store offsets only for the rows that have values, and put a compact presence index in front that maps a row to its position in the short array.
Why it is faster: Building, storing and merging are proportional to the rows with data and not to all rows. The trade-off is an extra presence lookup on each read, which hurts tables that are nearly full.
Applies elsewhere: Web / backend: Keep rarely used attributes of an entity in a side table keyed by presence. • Native / systems: Store overflow chains or rare metadata outside the main array. • Audio / DSP / graphics: Store per-tile or per-note overrides only where they exist. • Embedded: Keep a short table of configured channels instead of one slot for each possible channel.
Watch out: Measure reads as well as writes: here the same commit made one path much faster and another much slower. Batch the presence lookups to win back most of the difference.
Seen in Tantivy: 59084143ef 2024-06-19 Placed an optional index in front of multi-valued columns. Merging two sparse columns became 78% faster, while a merge of columns with two values per row became 34% slower and value access on sparse multi-valued columns also became much slower. • 93280f56fb 2026-09-29 Recovered a part of the read cost by translating matches back to documents in one sequential pass.

### tantivy-068 — Hold short lists fully decoded instead of giving each a block cursor
Lens: memory-layout · Source: Tantivy
Principle: A streaming cursor over a compressed list carries decode buffers of a fixed size. If a query opens thousands of short lists, these buffers exceed the lists themselves. Below a length limit, decode the list into exact-size arrays and use a plain index as the cursor.
Why it is faster: Memory per list becomes proportional to its content, so far more lists fit in cache. Advancing is an array step with no block logic. Long lists keep the streaming cursor, which has bounded memory.
Applies elsewhere: Web / backend: Load small result sets at once and stream only the large ones. • Native / systems: Give small files or sorted runs an exact-size buffer in a many-way merge. • Audio / DSP / graphics: Decode short sound effects fully and stream only the music. • Embedded: Copy short strings from flash to RAM and stream long ones.
Watch out: The limit should come from the real size of the cursor, so recompute it when the buffers change. Cap the total, since many short lists can still add up.
Seen in Tantivy: aebae9965d 2024-10-21 Added loaded posting lists for terms with fewer than 100 documents in regex phrase queries. The regular cursor takes 1,840 bytes, equivalent to 460 document ids. Terms are also grouped by frequency so that whole groups can be ruled out early.

### tantivy-069 — Choose the counting structure from the known key range
Lens: memory-layout · Source: Tantivy
Principle: When the largest key is known before the scan, choose the container by it: replicated counters for a handful of keys, a flat array for thousands, a paged array for millions, and a hash map beyond that.
Why it is faster: Direct indexing has no hash, no probe and no key comparison. A flat array stays fast as long as it fits in cache and its setup cost is small beside the scan. Paging avoids touching memory for ranges that never occur.
Applies elsewhere: Web / backend: Group by enum or small id columns with an array. • Native / systems: Choose the join or aggregation table from column statistics. • Audio / DSP / graphics: Use a direct lookup for note numbers or palette indices. • Embedded: Use fixed arrays for ids that are known to be small.
Watch out: Statistics may be missing or loose, and one outlier key moves everything to a slower tier. Check the limits against the memory budget when many instances exist at the same time. Measured for this catalogue on a Ryzen 9 7900X: on 20,000 keys spread over a million values the paged tier ran at 0.74x to 0.85x of the hash map, so weigh the row count as well
Seen in Tantivy: c363bbd23d 2025-11-21 Uses a vector as the map for top-level term aggregations on columns with few terms. • 65b5a1a306 2026-01-06 Added the paged map for the middle range, and a variant without nested state. • 277e59776b 2026-07-06 Raised the limit of the flat vector from 100 to 20,000 terms; the largest gain was 40% on 1,000 Zipf-distributed terms. • 5f23bb7e65 2023-02-23 The opposite choice for histograms: a hash map replaced a dense vector to handle sparse data with small intervals, at 1.3 to 2 times the cost for dense data.

### tantivy-070 — Allocate a direct-index table page by page
Lens: memory-layout · Source: Tantivy · Also: EnTT
Principle: Split a large key range into pages of a fixed power-of-two size, and keep a directory of page pointers. Allocate a page when its first key arrives. A presence bitmap in each page tells real entries from empty ones.
Why it is faster: Access is a shift, a pointer load and an index, without hashing. Only touched regions use memory and need clearing. Walking the pages in order gives sorted keys, which a hash map does not.
Applies elsewhere: Web / backend: Store sparse per-user counters keyed by a dense numeric id. • Native / systems: Use two-level tables for page tables, handle tables or Unicode properties. • Audio / DSP / graphics: Store sparse tile maps or automation data in chunks. • Embedded: Allocate rarely used register shadows in small pages.
Watch out: Keys spread evenly over the range touch every page and then cost more than a hash map. Keep the page small enough that a single entry does not waste much, and account for page memory when limits apply. Measured for this catalogue on a Ryzen 9 7900X: 20,000 random keys below 100 million ran at 0.06x of a hash map, and with keys below 5,000 a flat array was 1.3x to 3.2x faster
Seen in Tantivy: 65b5a1a306 2026-01-06 Added the paged term map with 1,024 entries per page and a presence bitmap. • 5cc7f880d0 2026-12-04 Changed the memo table for computed expressions to lazily allocated pages of 256 slots. • d0fad88bac 2026-05-04 Uses the same geometry for a paged bitmap of distinct term ordinals, so memory follows the pages touched and not the largest ordinal. • Also seen in EnTT (entt-059): f7eed0e2af 2019-03-27 Replaced the flat reverse array with pages allocated on demand and filled with the null value. The configuration guide says the sparse arrays "are paged to reduce memory usage", with 4096 elements per page by default.

### tantivy-071 — Use one collector with group numbers instead of an object per group
Lens: memory-layout · Source: Tantivy
Principle: Nested grouping often clones a tree of collector objects for every group. Give each group a dense number, and let a single collector per request node hold arrays indexed by that number. Configuration that does not depend on the group is stored once.
Why it is faster: Creating a group becomes an append to an array where it was a set of allocations. State is contiguous, there is a single dynamic call per batch, and shared settings are no longer copied thousands of times.
Applies elsewhere: Web / backend: Keep per-session counters in arrays keyed by a session number. • Native / systems: Replace per-entity objects by component arrays. • Audio / DSP / graphics: Store voice state in arrays by voice index rather than in objects. • Embedded: Keep channel state in static arrays with one handler.
Watch out: Freeing a single group is hard in this layout, so it suits data that is released all at once. If group numbers are assigned but never used, the arrays grow for nothing. Measured for this catalogue on a Ryzen 9 7900X: with 100 groups and 200,000 rows it ran at 0.73x to 0.99x of separate objects, which are then all in cache
Seen in Tantivy: f8e79271ab 2025-10-14 Moved precomputed request data from the collectors to a node of the request tree, because 10,000 nested collectors had each repeated it. • 65b5a1a306 2026-01-06 Completed the change: one collector per request, which is told the parent bucket for each batch. The changelog lists a large speed-up and memory reduction for nested high-cardinality aggregations. • 93ff7365b0 2024-06-06 Passing the request into the top-hits collector, where each had kept its own copy, cut memory by 43.64% and time by about 21%.

### tantivy-072 — Buffer pairs by partition before touching per-group state
Lens: memory-layout · Source: Tantivy
Principle: When rows hit many groups in random order, do not update the group state at once. Append row and group to one of a few partitions chosen by the group number, and process partition by partition when the buffer is full. With few groups, keep a row list for each group instead.
Why it is faster: Appending is sequential and cheap. During processing, a partition touches only a fraction of the group state, so the same cache lines are used repeatedly, and rows of the same group can be handed over as one slice.
Applies elsewhere: Web / backend: Batch updates by shard or by key prefix before writing them to a store. • Native / systems: Use radix partitioning ahead of a hash aggregation or join. • Audio / DSP / graphics: Sort draw items or particles by tile before shading. • Embedded: Collect writes by flash sector before programming.
Watch out: Order is preserved only inside a group. If one group receives most rows, the buffering is pure overhead. Remember to flush before reading any state. Measured for this catalogue on a Ryzen 9 7900X: flushing every 2,048 rows ran at 0.40x to 1.03x of direct updates to 64-byte states; only partitioning all 16 million rows over a million groups gained, 1.4x to 1.8x
Seen in Tantivy: c363bbd23d 2025-11-21 Started to buffer rows for nested aggregations. • 65b5a1a306 2026-01-06 Uses two buffers: lists per bucket for few buckets, and 16 partitions for many. The flush threshold was raised to 2,048 rows.

### tantivy-073 — Start with a hash set and switch to a bitmap once it is dense
Lens: memory-layout · Source: Tantivy
Principle: For a set of small integers with a known maximum, begin with a hash set. When the number of elements passes a fraction of the range, convert to a bitmap. If the range is tiny, use the bitmap from the start.
Why it is faster: A hash set entry takes around ten bytes or more, while a bitmap spends one bit per possible value. At one element in 32 the bitmap is already smaller, and inserts no longer need hashing or resizing.
Applies elsewhere: Web / backend: Track seen numeric ids during an import or deduplication. • Native / systems: Switch visited sets in graph search or liveness sets in a compiler. • Audio / DSP / graphics: Track active cells or voices by density. • Embedded: Use a small list of pending items that turns into a flag array.
Watch out: Conversion happens in the middle of the hot loop, so it must be rare and one-way. For groups that are created in the thousands, bound the bitmap by pages or by a total budget. Measured for this catalogue on a Ryzen 9 7900X: below the switching density it ran at 0.24x to 0.74x of a hash set sized in advance; where memory allows, a bitmap from the start was up to 4x faster
Seen in Tantivy: d0fad88bac 2026-05-04 Distinct counts use a plain bitmap below 256 terms, and otherwise a hash set that is promoted to a paged bitmap at about 3% density. The changelog reports up to 13x for the group of cardinality changes.

### tantivy-077 — Append to many lists through linked blocks of doubling size
Lens: memory-layout · Source: Tantivy
Principle: When millions of lists grow at the same time and most stay tiny, give each a chain of blocks in a shared arena. Start with a few bytes and double the size of each further block up to a limit.
Why it is faster: Growing an array copies its content and leaves holes in the arena. A chain never copies, small lists waste only a few bytes, and long lists have few links. Reading is sequential inside blocks, with one jump per block.
Applies elsewhere: Web / backend: Collect values per key during a group-by or an inverted index build. • Native / systems: Store adjacency lists while a graph is being loaded. • Audio / DSP / graphics: Record events per track with unknown length. • Embedded: Share one memory pool between many message queues.
Watch out: Random access by position is not possible without walking the chain. If one list dominates, a normal growing array is simpler and reads faster. Measured for this catalogue on a Ryzen 9 7900X: with 100 lists it ran at 0.6x to 0.7x of growing arrays, and with a million equally short lists an arena with doubling copies was 1.3x to 1.4x faster
Seen in Tantivy: 619b65b0f3 2016-08-28 Replaced the growing vector of each term by an unrolled linked list. • 24d2e3f6c1 2016-09-05 Grew the blocks exponentially and moved them into the arena. • 27f202083c 2023-06-08 Removed the inline first block and keeps the remaining capacity and block number in 16 bits each. A first block of 8 bytes is allocated on the first write.

### tantivy-078 — Replace a repeated long key part by a small id
Lens: memory-layout · Source: Tantivy
Principle: When keys consist of a long repeated part, such as a path, and a short variable part, assign an integer to each distinct path and build the key from that integer. At the end map the numbers to their sorted order.
Why it is faster: Shorter keys take less arena memory, hash faster and compare faster. The path is stored once and not once per value. Remapping the numbers to sorted order is linear and restores the ordering that the output needs.
Applies elsewhere: Web / backend: Replace metric names plus label sets by series ids. • Native / systems: Use symbol ids for qualified names in a compiler. • Audio / DSP / graphics: Use handles for asset paths in scene data. • Embedded: Use numeric topic aliases, as some messaging protocols do.
Watch out: Unordered ids must never leak into output whose order matters. The table itself grows with the number of distinct prefixes, so it can blow up if user data ends up in it. Measured for this catalogue on a Ryzen 9 7900X: with 10,000 records and 20,000 possible paths, few ids repeat, and it ran at 0.72x to 0.75x of copying the path
Seen in Tantivy: 28dd6b6546 2023-11-01 Collects JSON paths in a table while indexing and puts an unordered id in the term key. Ids are replaced by ordered ones before the terms are sorted and written.

### tantivy-082 — Open only the inputs of the group being merged
Lens: memory-layout · Source: Tantivy
Principle: When many named parts are merged from several sources and their names are sorted, walk all name lists together. Open the parts of the current name, merge them, and release them before the next name.
Why it is faster: Peak memory falls from all parts of all sources to the parts of a single name. The sorted name lists are streamed, so not even the full list of names is needed.
Applies elsewhere: Web / backend: Join sorted exports from several systems key by key. • Native / systems: Compact partitions one key range at a time. • Audio / DSP / graphics: Mix stems section by section, not whole files. • Embedded: Merge configuration blocks from several sources with one buffer.
Watch out: A single huge group still determines the peak. Statistics that are needed about all groups in advance must come from metadata and not from opened parts.
Seen in Tantivy: 59460c767f 2023-08-21 The merge of columnar files loads the columns of the current name only. This is possible because the dictionary streams the columns in lexicographic order.

### tantivy-083 — Grow an arena by pages so that nothing ever moves
Lens: allocation · Source: Tantivy
Principle: Allocate from fixed-size pages. An address is one integer whose high bits select the page and whose low bits give the offset. When a request does not fit in the current page, open a new one.
Why it is faster: A growing array copies everything when it is full and needs old and new space at the same time. Pages are never copied, so the peak equals the data, and addresses are stable. Allocation is an addition and one comparison.
Applies elsewhere: Web / backend: Use per-request arenas made of chunks. • Native / systems: Store nodes of a tree or graph with 32-bit addresses. • Audio / DSP / graphics: Append undo history or recorded samples in chunks without a pause for copying. • Embedded: Take pages from a fixed pool so that the memory limit is explicit.
Watch out: Space at the end of a page is lost when a request does not fit, and an object can never be larger than a page. Handle large objects separately. Measured for this catalogue on a Ryzen 9 7900X: for 256 KiB in total, one 1 MiB page ran at 0.36x of a growing array, so start with a small page
Seen in Tantivy: b59132966f 2018-06-04 Changed the heap from one block sized in advance to a paged memory arena, and gave the hash table a size derived from the thread budget.

### tantivy-092 — Load asynchronously, then decode on a separate CPU pool in bounded batches
Lens: scheduling · Source: Tantivy
Principle: Split a scan over remote data into two stages. The asynchronous stage only fetches blocks. The CPU stage decompresses and filters them on worker threads. Hand over limited batches so that memory stays bounded and both stages overlap.
Why it is faster: Decompression inside an asynchronous task blocks every other request that shares the thread. Bounded batches free the buffers early, let the CPU work start before the last block arrives, and make cancellation possible between batches.
Applies elsewhere: Web / backend: Send JSON parsing, image or crypto work to a worker pool. • Native / systems: Separate I/O reactors from compute threads. • Audio / DSP / graphics: Decode on worker threads and keep the audio or render thread free. • Embedded: Do the processing in a low-priority task and only copy data in the interrupt.
Watch out: Handing over very small pieces costs more than the work, so batch them. Check what happens to running CPU jobs when the request is cancelled.
Seen in Tantivy: 175a529c41 2025-01-03 Moved dictionary decompression for automaton queries to an executor that the caller supplies. • 096893e98d 2026-11-19 Streams the selected dictionary blocks when building bitmaps, requests postings after each batch, and releases the posting buffers after decoding it.

### tantivy-093 — Warm caches for a new version before anyone can see it
Lens: scheduling · Source: Tantivy
Principle: When a new snapshot is ready, run the registered warm-up steps on it first. Replace the published pointer after that. Queries continue on the old snapshot in the meantime.
Why it is faster: The first queries on a new snapshot would otherwise all miss at the same moment and pay for loading. Done before the switch, the same work runs once in the background and adds no latency to a request.
Applies elsewhere: Web / backend: Fill caches and connection pools before a new instance receives traffic. • Native / systems: Prefault a new index file before swapping it in. • Audio / DSP / graphics: Compile shaders or load samples before a scene or preset switch. • Embedded: Prepare the second configuration bank completely and then flip.
Watch out: Old and new snapshot exist at the same time, so memory peaks. A slow or failing warmer delays fresh data, so give it a time limit and a policy for errors.
Seen in Tantivy: 99d4b1a177 2022-01-20 Added an interface for warmers in the index reader. They run when a new searcher is created. The version identifier lists segments with their deletion state, so artefacts can be reused for unchanged segments and collected when obsolete.

### tantivy-098 — Put the index of a block after its content
Lens: io · Source: Tantivy
Principle: When a block needs a table of item positions, append the items directly to the output and write the table and its length last. A reader starts at the end of the block.
Why it is faster: The table is only known after the items are written. Placing it in front forces a separate buffer and one more copy. The table also gives direct access to any item, where length prefixes would have to be walked.
Applies elsewhere: Web / backend: Write archives and columnar files with a footer, so uploads can stream. • Native / systems: Use page layouts whose slot directory grows from the end. • Audio / DSP / graphics: Append seek tables after the media data in a streaming encoder. • Embedded: Close a flash log page with its index.
Watch out: A truncated file loses its index, so store a checksum or be able to rebuild it. A reader that only streams forward cannot use a trailing index.
Seen in Tantivy: 5945dbf0bd 2022-10-04 Replaced length prefixes in store blocks by a position table, to make reading small documents faster. The table was placed at the end because that saves a memory copy when writing.

### tantivy-103 — Extract several packed values from each word load
Lens: compression · Source: Tantivy
Principle: When a run of consecutive bit-packed values is wanted, one eight-byte load often holds two, four or eight of them. Choose the number per load from the bit width once, before the loop. Check the end of the whole range once as well.
Why it is faster: Loads, address computation and bounds checks are shared by several values, and the inner extraction loop has a constant trip count that a compiler can unroll and vectorise. The width test does not change inside the run, so it predicts perfectly or is hoisted out.
Applies elsewhere: Web / backend: Decode column pages in blocks of 64 or 128 rows instead of one row at a time. • Native / systems: Unpack adjacency lists, posting lists or offsets into a stack buffer before processing them. • Audio / DSP / graphics: Expand 4, 10 or 12 bit samples and texels four at a time. • Embedded: Unpack ADC results that a DMA controller stored in packed form.
Watch out: The number per load must satisfy width times count plus 7 at most 64, except for byte-aligned widths. A loop that is one value too greedy is wrong only at some bit offsets, so test every width at every start offset.
Seen in Tantivy: 4a660f59d2 2026-09-14 Added a range decoder: four values per load up to 14 bits (and at 16), two per load up to 28 bits (and at 32), one per load above that. Pull request #3106, which holds this series, is listed in the changelog as up to 35% faster column access. • 4ede8d64f2 2026-09-15 Decodes eight values per load for 64-value blocks when the width is at most 8, and compiles separate readers for widths 1 to 7 so that the shifts and masks become constants. • 21a6913217 2026-09-16 Replaced the mixed fast and tail split with a single check of the last value: a range that touches the final partial load is decoded entirely by the scalar path.

### tantivy-104 — Store distances from a fitted line instead of the values
Lens: compression · Source: Tantivy
Principle: Offsets, timestamps and counters grow almost linearly. Fit a line, shift it down to the smallest distance so that every residual is non-negative, and bit-pack the residuals. Any value is still one lookup, unlike with delta coding.
Why it is faster: The width of a residual depends on the deviation from the line and not on the size of the values, so arrays shrink and more of them stay in cache. Random access costs one multiply, one shift, two additions and one packed read. A line per block of 512 values adapts to local slope at the cost of a small block header.
Applies elsewhere: Web / backend: Compress auto-increment ids and event timestamps in column storage while keeping point lookups. • Native / systems: Store file offsets, string offsets or row pointers of a sparse matrix this way. • Audio / DSP / graphics: Store cue points or keyframe times that follow a regular grid. • Embedded: Keep a sampled clock-drift table as one line and a few bits per entry.
Watch out: Floating-point lines can round differently in writer and reader, so use fixed point. Shuffled data has a residual as wide as the values: estimate the packed size of each candidate layout first and keep the smallest. Measured for this catalogue on a Ryzen 9 7900X: it saves space rather than time: random reads ran at 0.16x to 0.86x of a plain array for a line per 512 values; shuffled values became slightly larger
Seen in Tantivy: ea72cf34d6 2022-09-05 Reimplemented the global and the 512-value blockwise linear codecs with an integer line in place of a floating-point slope, so that evaluation is exact and the same on every machine. • 9ebc5ed053 2023-12-04 Uses the same idea for the block addresses of a sorted dictionary: per group of blocks, a slope plus bit-packed deviations, with a better approximation that allows negative corrections.

### tantivy-105 — Remove the minimum and the common divisor before packing
Lens: compression · Source: Tantivy
Principle: Subtract the minimum and divide by the greatest common divisor of the differences before choosing a bit width. Timestamps in microseconds that were recorded in whole seconds lose about 20 useless bits each. The two constants live once in the header.
Why it is faster: The packed width is set by the number of distinct steps and not by the unit of measurement. Less data has to be read, and more values come out of each word. Reading adds one multiply and one add, which can be skipped for a divisor of one, or avoided by filtering in the encoded domain.
Applies elsewhere: Web / backend: Store prices in cents or timestamps in seconds without asking the user to declare the precision. • Native / systems: Pack aligned addresses or block numbers by dropping their common factor. • Audio / DSP / graphics: Store quantised gains or tick positions that sit on a grid. • Embedded: Shrink logged readings whose sensor step is coarser than the unit they are stored in.
Watch out: One odd value sets the divisor to one. Computing the divisor needs a full pass over the data; stop as soon as it reaches one. Measured for this catalogue on a Ryzen 9 7900X: it saves space (47 to 27 bits) rather than time: random reads ran at 0.5x to 1.4x and scans at 0.1x to 0.4x of a plain array
Seen in Tantivy: 7e032a9efd 2022-07-20 Applied the common divisor as a preprocessing step in front of every column codec. The file size expected by one of its permutation tests went from 10,175 to 93 bytes. • 298b5dd726 2022-08-24 Kept the repeated division during encoding cheap by preparing a divider object once for each column.

### tantivy-106 — Cut the large empty ranges out of a sparse value domain
Lens: compression · Source: Tantivy
Principle: Values from a huge domain, such as 128-bit addresses, usually sit in a few dense clusters. Remove the largest unused gaps from the number line and number the remaining positions consecutively. The result keeps the order and fits in far fewer bits.
Why it is faster: The code width depends on the total length of the clusters. Order is kept, so range queries still work on the codes, and 128-bit comparisons become 32-bit ones. Each kept range costs a table entry, so a gap is only worth cutting when the bits saved over all values exceed that entry.
Applies elsewhere: Web / backend: Compact sharded ids that embed a tenant or a region in their high bits. • Native / systems: Map sparse virtual addresses or opcodes into a dense table index. • Audio / DSP / graphics: Compact Unicode ranges in a font glyph map. • Embedded: Turn scattered register addresses into dense indices for a shadow copy.
Watch out: A query bound can fall inside a removed gap, so the mapping has to define what happens there. Round the lower bound up and the upper bound down. New values that land in a removed gap force a rebuild, so this suits immutable data. Measured for this catalogue on a Ryzen 9 7900X: with 10,000 values it only tied (0.90x to 1.13x) a 128-bit comparison with a branch, against 2.8x to 4.4x from a million values
Seen in Tantivy: bc85947105 2022-09-08 Added the codec for IP addresses: it collects the gaps between sorted distinct values, removes the largest ones while the saving exceeds their storage cost, and bit-packs the compacted codes. • 694a056255 2023-03-27 Switched the compacted space to 32-bit codes so that the vector filter for 32-bit integers applies to address ranges.

### tantivy-107 — Subtract one from quantities that are never zero
Lens: compression · Source: Tantivy
Principle: Gaps between distinct sorted ids and occurrence counts are at least one. Store them minus one before bit packing. Runs of consecutive ids and counts of one then become all zeros and take a width of zero bits.
Why it is faster: The change saves a bit whenever the block maximum is a power of two, and removes the payload completely in the most common dense case. A zero-width block needs no reads, only the header. Decoding adds one constant.
Applies elsewhere: Web / backend: Store list lengths, page counts or version steps that start at one with this offset. • Native / systems: Store distances between set bits or free blocks. • Audio / DSP / graphics: Store run lengths and durations minus one, as many media formats do. • Embedded: Store packet lengths minus one so that a full 256 fits in a byte.
Watch out: A single zero underflows to the largest value and destroys the block width, so the at-least-one property must be guaranteed. Mark the format version, because old readers would be off by one without noticing. Measured for this catalogue on a Ryzen 9 7900X: without a separate path for width zero, decoding ran at 0.7x to 0.8x of plain gaps; gaps averaging 2 to 20 shrank by under 10%
Seen in Tantivy: 0d4589219b 2023-10-20 Added gap-minus-one coding of document ids and stores term frequencies minus one; it also stopped writing frequencies for JSON integer terms.

### tantivy-108 — Build a variable-length integer in a register and write it once
Lens: compression · Source: Tantivy
Principle: Spread the 7-bit groups into the bytes of a 64-bit word with masks and shifts, set the end marker, and determine the length by comparing the value with the class limits. Then copy the bytes with one store.
Why it is faster: The byte loop has one branch and one buffer append, with a capacity check, for each byte. The composed word needs one short decision, and small values, which are the common case, take the first exit.
Applies elsewhere: Web / backend: Write protocol buffers or binary logs with small integers. • Native / systems: Encode offsets and lengths in a storage format. • Audio / DSP / graphics: Write delta times in event streams. • Embedded: Encode telemetry fields without a loop.
Watch out: Writing the full word needs spare room after the current position, so reserve eight bytes. The byte order of the store matters. Here the high bit marks the last byte, while many formats use it to mark continuation. Measured for this catalogue on a Ryzen 9 7900X: values below 100 ran at 0.71x to 0.82x of the byte loop, and long mixed input gained only 1.04x to 1.13x, against 1.2x to 4.4x for bit deposit
Seen in Tantivy: 98ca703daa 2019-01-13 Added the serialisation of 32-bit integers that returns a 64-bit word and its length, for the values recorded during indexing. • 7b31100208 2023-04-25 Restructured it because varint encoding showed up in indexing profiles: ordered comparisons, inlining, and one write of the whole word.
