# DataFusion — technique cards (38)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### datafusion-NNN " datafusion.md

### datafusion-004 — Replace a bitmap by one number if the marked rows are always a suffix
Lens: algorithms · Source: DataFusion
Principle: When both inputs are sorted and the condition is an inequality, a match at position k means a match at all later positions. The union of such suffixes is again a suffix, so the smallest k contains all the information of a bitmap.
Why it is faster: Marking is one minimum in place of a write per row, and between threads it is one atomic operation and no lock. The unmatched rows are the prefix before the mark, which can be returned as a view without a scan or a copy.
Applies elsewhere: Web / backend: Store the highest acknowledged sequence number and not a flag per message. • Native / systems: Track the dirty part of an append-only buffer with one offset. • Audio / DSP / graphics: Remember the first changed sample and render again from there. • Embedded: Keep the lowest changed address when the rest is rewritten anyway.
Watch out: It holds only while every mark covers all rows to the end. One scattered mark breaks it without a visible error. With NULL keys, make sure that they are sorted outside the marked part.
Seen in DataFusion: 8403871425 2026-08-29 The piecewise merge join drops its bitmap and its mutex and keeps the lowest marked index with an atomic `fetch_min`. A left join of one million buffered rows with 4,000 streamed rows goes from 4.789 to 2.662 seconds in the first run of the message.
Where it doesn't help: for 1,000 to 8,192 rows on the marked side: use `duckdb-013` (Join on inequalities by sorting and sweeping, not by nested loops); sorting and sweeping with marks was as fast or up to 1.28x faster • when only the rows with or without a partner are wanted, not the pairs: one search for the extreme key was 25-326x faster

### datafusion-005 — Compare each row with the extreme of the sorted side before you sort or search
Lens: algorithms · Source: DataFusion
Principle: For an inequality join, a row has a partner exactly if it matches the extreme key of the other side. Drop the rows that fail this one test first. For the rest, find the first partner with a binary search.
Why it is faster: One vectorized comparison per row replaces sorting, copying and walking for rows that give no result. The search takes a logarithmic number of steps, where the walk steps over each row that does not match.
Applies elsewhere: Web / backend: Reject bids below the lowest open offer before you match them. • Native / systems: Compare a ray with the bounding box of the whole mesh before you enter the tree. • Audio / DSP / graphics: Skip gain computation for blocks whose peak is below the threshold. • Embedded: Compare a time stamp with the last timer before you search the list.
Watch out: Rows that fail may still belong to the output of an outer join, and NULL keys fail too. If nearly all rows pass, the comparison is the only extra cost.
Seen in DataFusion: aaf5df1db1 2026-10-10 The piecewise merge join compares each streamed batch with the last buffered key, sorts and scans only the rows that pass, and finds the first match with a binary search. Its message says that a workload which is dominated by huge output stays about the same.
Where it doesn't help: when nearly every row has a partner: it only tied with sorting and searching all rows, 0.94-1.04x, and with a sort and sweep, 0.75-1.2x

### datafusion-020 — Rewrite a distinct count per group as two ordinary groupings
Lens: algorithms · Source: DataFusion
Principle: First group by the pair of group and value, which removes duplicates. Then count the rows per group. Both steps are plain groupings that can be split over workers by a hash.
Why it is faster: Sets of values per group are hard to merge and end up on one worker. Pairs can be spread evenly by their hash, even if one group is huge. Each step uses the fast path for grouping, with spilling and partitioning.
Applies elsewhere: Web / backend: Deduplicate (user, day) pairs first and count users afterwards. • Native / systems: Merge duplicate (cell, object) pairs and count per cell. • Audio / DSP / graphics: Reduce (track, clip) pairs and count clips per track. • Embedded: Deduplicate (node, message) pairs before counting.
Watch out: If other aggregates run in the same query, they must be computed in the first step in a form that can be combined. With several different distinct columns, the simple rewrite does not apply. Nulls must be left out of the count.
Seen in DataFusion: a60cdb07a5 2021-11-19 An optimizer rule turns an aggregate with a single distinct argument into two nested group-by steps.
Where it doesn't help: on one thread: use `datafusion-102` (Keep one set of (group, value) pairs in place of a set per group); one set of pairs with a counter for each group was about as fast, up to 1.33x faster, and simpler • for up to about 100 groups with many small whole numbers as values: use `tantivy-073` (Start with a hash set and switch to a bitmap once it is dense); a bitmap for each group gave 11.6-26x over a set for each group, this 1.0-2.53x on 8 threads

### datafusion-021 — Keep only k groups when a query wants the k best by a maximum
Lens: algorithms · Source: DataFusion
Principle: If a query orders groups by a maximum and wants the first k, a group can be dropped once k others are better. Its maximum can only rise through a new row, and that row will bring it back. Keep a table of k keys and a heap over their values.
Why it is faster: The table stays tiny and in the cache, however many keys exist. Most rows fail one comparison with the worst kept value and need no lookup.
Applies elsewhere: Web / backend: Show the ten most recently active users. • Native / systems: Keep the k highest peaks per object id. • Audio / DSP / graphics: List the loudest tracks by peak level. • Embedded: Show the nodes with the highest temperature.
Watch out: It works for a maximum in descending and a minimum in ascending order only. A sum or a count cannot be restored after a drop. Ties at the border can be resolved in any way.
Seen in DataFusion: 812864b3b6 2023-09-13 An aggregation based on a priority queue is added for queries with a limit. • 43cc870a95 2023-11-09 For DISTINCT with a limit, the aggregation stops soon after enough groups exist. • 6663e43480 2026-10-12 The heap and the table for string keys become concretely typed, and an insert reuses the storage slot of the removed key.
Where it doesn't help: when the values rise over time, with up to 10,000 groups: a full table of all groups ran 10-25x faster; testing blocks of 256 rows against the bound first repairs that

### datafusion-022 — Merge partial results with a branch number per row and a cursor per branch
Lens: algorithms · Source: DataFusion
Principle: If rows were split over branches and each branch computed results for its rows only, record the branch number of each row. One pass over these numbers takes the next result of the right branch.
Why it is faster: Without it, every partial result is first spread to full length and then combined with the others, so the work is the product of rows and branches. The merge moves each value once.
Applies elsewhere: Web / backend: Join results of several backends in request order. • Native / systems: Reassemble per-material results in pixel order. • Audio / DSP / graphics: Join voices processed by filter type in channel order. • Embedded: Return values read from two buses in list order.
Watch out: Each branch must keep the input order of its rows. With long runs of one branch, copy ranges. For numbers with cheap branches, computing all branches and selecting is faster.
Seen in DataFusion: e9431fc694 2025-10-28 CASE gets its own filtering and a merge of the partial results of all branches in place of a scatter per branch. • 32d26187a3 2025-11-05 For one condition with THEN and ELSE, a merge variant of `zip` takes results that are not aligned with the mask.
Where it doesn't help: when stretches of about 100 rows come from the same branch: copying each stretch at once was as fast or up to 2.3x faster than moving row by row

### datafusion-026 — Evaluate groups that end inside a batch directly and keep state only for the open one
Lens: algorithms · Source: DataFusion
Principle: In a stream sorted by group, only the last group of a batch can continue in the next one. All others are complete in memory. Compute them straight from the batch, and create saved state only for the group at the border.
Why it is faster: State per group means a key, a buffer and an object for every function. With groups of one or two rows, creating these costs far more than the computation. The direct path is a loop over ranges.
Applies elsewhere: Web / backend: Close complete sessions of a sorted log without a session store. • Native / systems: Process complete meshes of a chunk directly. • Audio / DSP / graphics: Render notes that start and end in the same block without a voice object. • Embedded: Handle frames that lie fully in the buffer without reassembly.
Watch out: The first group of a batch may continue the open one, so it needs the merge path. Both paths must give the same result, so test groups cut at every position.
Seen in DataFusion: 84276db3ab 2026-12-02 The bounded window operator evaluates partitions that start and end inside a batch with one call. The message gives 0.63 s for the operator on a million partitions of one row, against 0.21 s for the simpler operator on the same values, as the problem to solve.
Where it doesn't help: when groups have only a single row: use `questdb-010` (Aggregate ordered keys as a stream, without a hash table); one running group with a reused buffer ran 1.18-1.37x faster

### datafusion-027 — Find the n-th earlier value with a small queue in one pass
Lens: algorithms · Source: DataFusion
Principle: To fetch the value that lies n non-null entries before each row, keep the positions of the last n such entries in a ring. The oldest one is the answer for the current row.
Why it is faster: A list of all positions with a binary search per row costs a logarithm per row and memory for the full partition. The queue holds n numbers and moves by one step. Collecting positions first and gathering the values once avoids an object per row.
Applies elsewhere: Web / backend: Show the previous known price for each row. • Native / systems: Find the previous key frame for each frame. • Audio / DSP / graphics: Find the n-th previous onset for tempo tracking. • Embedded: Compare a reading with the n-th valid one before.
Watch out: The offset can be larger than the data, so do not allocate the ring for the full offset without a bound. For a look ahead, run the same loop from the end.
Seen in DataFusion: 7d42518fb8 2026-07-24 LEAD and LAG with IGNORE NULLS produce gather indices in one scan with a bounded queue. For 100,000 rows with half of them null, the message shows about 7 times for integers, 11 for string views and 22 for lists.
Where it doesn't help: when a list of the present positions exists anyway: walking it with a moving count was about as fast; the ring ran at 0.94-1.64x of it

### datafusion-028 — Test a long value list against block ranges with one binary search
Lens: algorithms · Source: DataFusion · Also: Apache Arrow
Principle: To see whether a block with a minimum and maximum can contain any of many wanted values, sort the values once. Find the first one that is not below the minimum, and check whether it is above the maximum.
Why it is faster: The plain form makes a comparison pair per value and block, and a long expression that has to be built and walked. The search takes a logarithmic number of steps, and the list stays a flat array.
Applies elsewhere: Web / backend: Test a list of ids against partition ranges. • Native / systems: Test cell ranges against a sorted list of dirty cells. • Audio / DSP / graphics: Test a block against a sorted list of event times. • Embedded: Test sectors against a sorted list of wanted addresses.
Watch out: The order of the list must be the same as the order behind the stored minimum and maximum, which is a trap for text and signed bytes. Missing bounds mean that the block has to be read.
Seen in DataFusion: 9ad1217c43 2026-08-27 Large string IN lists are kept as a sorted set in the Parquet pruning predicate. In the microbenchmark of the message, 1,024 values against 4,096 intervals fall from 68.8 to 0.198 ms. • eaf7fffbdc 2026-09-04 NOT IN lists follow, for lists without NULL. • Also seen in Apache Arrow (arrow-023): 359e129aa1 2026-12-14 Added this for `is_in` filters with value sets of up to 131,072 values and 8 MiB of strings. The comment says a sort of that size costs about as much as reading one row group of a million integers.
Where it doesn't help: with only about 5 wanted keys: testing each key against all blocks at once was about as fast, 0.40-1.73x of this • when a few needless block reads are acceptable: a range together with a bitmap of the keys was often faster

### datafusion-039 — Cut the batch to the part that can survive before you convert and append it
Lens: laziness · Source: DataFusion
Principle: If only the last n rows matter, at most the last n rows of a batch can be in the result. Compute how many old and new rows survive, and touch only these.
Why it is faster: Appending the whole batch and trimming later converts, allocates and moves rows that are thrown away at once. After the cut, the cost follows n and not the batch size.
Applies elsewhere: Web / backend: Read a log file from its end for the last lines. • Native / systems: Emit only the trail points that are still visible. • Audio / DSP / graphics: Write only the last block of samples to a history buffer. • Embedded: Keep only the newest readings of a burst.
Watch out: It is valid only if skipped rows have no effect, such as an error during conversion or a counter. For n larger than the batch, nothing changes.
Seen in DataFusion: 5fd5d51c65 2026-08-20 `nth_value` with a negative index keeps only the rows it can still return. In the benchmark of the message, the ordered variant with n = -1 falls from 6.4 ms to 1.23 microseconds.
Where it doesn't help: when each batch is shorter than the number of wanted rows: it only tied with appending everything and cutting, 0.91-1.11x • when the batches may stay in memory until the end: noting them and converting only the last ones was usually 2.6-48x faster

### datafusion-040 — Apply a selection only to the columns that the next expression reads
Lens: laziness · Source: DataFusion
Principle: Before you evaluate an expression on some of the rows, find out which columns it reads. Filter these and put placeholders in the other positions.
Why it is faster: A filter copies every selected value of each column it gets, and strings are the most expensive. Wide tables with narrow expressions copy mostly data that nobody looks at.
Applies elsewhere: Web / backend: Select only the fields that a template shows. • Native / systems: Cull only the vertex streams that the pass uses. • Audio / DSP / graphics: Copy only the channels that an effect processes. • Embedded: Read only the registers that the handler needs.
Watch out: Placeholders must have the right length, and an expression that reads one by mistake must fail loudly. Finding the read columns has a cost, so do it once when the plan is made.
Seen in DataFusion: c3e49fb212 2025-10-31 CASE evaluated its branches on record batches that were filtered with all columns. The batch is now projected to the used columns first. • 34eb6dc5bf 2026-11-11 Aggregates with a FILTER clause select only their own argument columns. Unread positions hold null arrays without data, and evaluation still happens after the filter, so that rejected rows cannot raise errors.
Where it doesn't help: for cheap expressions: use `duckdb-058` (Represent a filtered subset as an index list, not a copy); reading through a list of row numbers without any copy was 1.03-3.2x faster • when about 98% of the rows are selected: evaluating all rows and filtering the result was faster, 1.02-2.05x

### datafusion-044 — Walk the text only as far as the wanted character
Lens: laziness · Source: DataFusion · Also: Velox
Principle: To turn a character position into a byte position, step through the characters and stop at the wanted one. Then slice the bytes. Do not decode the full text or count its length first.
Why it is faster: Positions near the start are common, so the walk is short, whatever the length of the text. The slice shares the memory of the input, so there is no new string per row.
Applies elsewhere: Web / backend: Take a preview of a long text without decoding it all. • Native / systems: Jump to a column in a long line. • Audio / DSP / graphics: Read the n-th token of a score line and stop. • Embedded: Find the n-th field of a sentence and leave the rest.
Watch out: A position behind the end still costs a full walk. Several positions in the same text should be found in one walk. In mixed text, counting the lead bytes of whole blocks keeps its speed, while skipping only blocks that are all ASCII does not.
Seen in DataFusion: 56a2be17d0 2025-12-31 `regexp_count` with a start position collected the rest of the string into a new one. It now finds the byte offset and slices. • 33ad1cc146 2026-08-10 It also counted the characters of the full string for each row. The message replaces this by a walk that stops early, shared with `regexp_instr`. • Also seen in Velox (velox-105): c696df4b29 2026-03-16 Two functions that limit a text to a number of characters skip vector-wide blocks of ASCII bytes, for inputs of at least 16 bytes. The numbers are in a linked page and not in the message.
Where it doesn't help: for about the first 50 characters of each text: use `polars-072` (Count UTF-8 characters by counting non-continuation bytes); testing eight bytes at a time was 2.2-5.1x faster than stopping character by character • for a position far into a text that mixes ASCII and other characters, from 400 bytes on: use `polars-072` (Count UTF-8 characters by counting non-continuation bytes); counting start bytes in whole blocks was 2.35-87x faster than skipping blocks of plain ASCII

### datafusion-045 — Compute a window once if its frame is the same for every row
Lens: laziness · Source: DataFusion
Principle: If both ends of a window are unbounded, each row sees the full partition. The plan shows this before any data is read. Compute one value and repeat it.
Why it is faster: The general path determines the frame for each row and updates or evaluates the state each time. The shortcut is one aggregate over the column and one fill.
Applies elsewhere: Web / backend: Compute a page total once and show it in every row. • Native / systems: Compute scene bounds once per frame. • Audio / DSP / graphics: Normalize a clip by one peak value. • Embedded: Compute the mean of a finished block once.
Watch out: The operator has to see the full partition before it can answer, so it cannot stream. An empty partition gives no row.
Seen in DataFusion: 0c30374049 2025-06-05 Aggregate windows check whether both bounds are unbounded, or the current row in range mode without an order. If so, they evaluate the aggregate once and expand it to an array.

### datafusion-049 — Create error text inside the failure branch
Lens: laziness · Source: DataFusion · Also: Velox, Apache Arrow, Go
Principle: Arguments are evaluated before a call. If a function takes a finished message or error object, the text is built even when nothing fails. Pass a function that builds it, or offer a lookup that returns "not found" without an error.
Why it is faster: Formatting allocates and may walk a large structure, for example to list all valid names. On the success path this is pure waste, and it runs per row or per node.
Applies elsewhere: Web / backend: Pass a function to the logger for expensive messages. • Native / systems: Build assertion texts in the failing branch. • Audio / DSP / graphics: Report a missing sample by code and not by text in the audio thread. • Embedded: Store error numbers and format them on the host.
Watch out: A closure captures its variables, so values that changed in between show their later state. An error that is caught and ignored as a normal case should be a plain return value. For a batch, record failed rows in a bitmap, and allocate the array of details at the first failure only if the caller wants it.
Seen in DataFusion: 22f9a92178 2026-09-17 A per-row `ok_or` with a formatted error becomes `ok_or_else`. The message shows 60.8 falling to 12.4 ms for 100,000 time stamps. • e2c3e18412 2026-06-24 The debug text of a plan node was built for a check that passed. A closure now builds it on demand. • 05d434f1fb 2026-09-24 Schema adaptation expects missing columns, so it uses a lookup that creates no error. • Also seen in Velox (velox-043): fc8bc1c134 2024-05-24 The error list is allocated once per batch, and no details are stored under TRY; a third part replaces a slow way to set nulls. Together 3 times for TRY(CAST) with many failing rows, where the old growth and the reference counts took about 30 % each. • b88aadccfb 2024-06-01 Errors are kept as flags plus an optional buffer of exceptions that is allocated only when one is stored; 10 to 20 % less CPU time. • Also seen in Apache Arrow (arrow-071): 4f8c5130b7 2019-11-19 Replaced joined strings in the checks of the Java part by templates with arguments. • 1938582783 2025-01-06 Moved similar error texts in the plan reader into one helper and marked the failures as unlikely. The reason in the message is the size of the binary. • 9a18992678 2026-10-27 Forces the inline expansion of the success path in the destructor of the status object, and leaves the deletion out of line. The message says that a read of a 6.7 GB file got 20 seconds shorter. • Also seen in Go (golang-045): 9a2a34e1c1 2018-07-08 The JSON decoder keeps the type itself in its error context and asks for the name only when it reports an error; a large document decodes in 29.9 instead of 31.0 ms.
Where it doesn't help: when about half of the lookups fail: it gained only 1.8-2.0x; an error that keeps its parts and makes the text when printed was 5.7-25x faster still

### datafusion-053 — Change a reservation by the difference and not by release and acquire
Lens: amortization · Source: DataFusion
Principle: When the need for memory changes from step to step, adjust the reservation by the difference. If the size is the same, do nothing.
Why it is faster: Release and acquire touch the shared pool twice, with a lock or contended atomics. Sizes from one chunk to the next are often equal. Between the two steps, another user could also take the memory, and the acquire would fail without need.
Applies elsewhere: Web / backend: Adjust a rate-limit lease by the difference. • Native / systems: Grow or shrink a GPU memory budget in one call. • Audio / DSP / graphics: Keep a voice slot when one note follows another. • Embedded: Extend a DMA buffer claim without giving it back.
Watch out: On failure, the old reservation remains, so the caller must release it or free some data. Peak statistics can differ from those of the two-step form.
Seen in DataFusion: 631c918039 2026-03-05 The sort replaces `free` followed by `try_grow` with `try_resize`. The message says that sorted output batches usually have the size of the input and that the calls are costly for some custom pools.
Where it doesn't help: when the size changes at every step: use `folly-025` (Return queue capacity in batches); reserving in steps of 1 MB kept by the worker was 3.1-7.4x faster

### datafusion-059 — Expand a constant into an array once and pass views of it
Lens: caching · Source: DataFusion · Also: Velox
Principle: If an interface accepts only arrays, a constant argument has to be expanded. Do this once at the largest batch size and give each call a view with the right length.
Why it is faster: The value never changes, so filling the array for each batch repeats an allocation and a full write. A view costs a few instructions, and the array stays in the cache.
Applies elsewhere: Web / backend: Reuse one buffer of padding bytes for all responses. • Native / systems: Bind one default-colour buffer for all meshes without colours. • Audio / DSP / graphics: Keep one block of silence for all inactive inputs. • Embedded: Point DMA at one constant word without address increment.
Watch out: The receiver must not write into the view. Limit the size of what is kept. A second interface that takes a scalar is better still if you can change it. The same works for the identity index list 0, 1, 2, ...: one read-only list serves the whole process.
Seen in DataFusion: 1c49b7f6d3 2026-10-09 Literal arguments of aggregates, as in `count(1)`, are evaluated once, and the arrays are reused by slices up to 1 MiB. The message puts the conversion at about 20% of the time of a simple `count(*)`. • Also seen in Velox (velox-065): 2a81516b84 2026-02-17 The limit for the shared list is raised from 10,000, since the elements of arrays and maps in a batch can be up to 1,000,000; the list exists once per process.
Where it doesn't help: when the interface does not demand an array: use `duckdb-111` (Let batches carry cheap encodings, read through one zero-copy accessor); a loop that takes the constant itself was 1.3-1.6x faster in every case

### datafusion-068 — Turn a chain of constant comparisons into one table lookup
Lens: lookup-tables · Source: DataFusion · Also: Go
Principle: If an expression maps constants to constants, build a map from the constant to the branch number once. Then find the branch for each row and gather the results from a small array that ends with the default.
Why it is faster: The chain costs one pass over the rows for each branch, plus a merge of partial results. With the table, the cost per row does not depend on the number of branches, and the result array is built in one step.
Applies elsewhere: Web / backend: Map status codes to labels with an object. • Native / systems: Map surface types to friction values with an array. • Audio / DSP / graphics: Map controller numbers to parameters with a table. • Embedded: Decode opcodes with a table in flash.
Watch out: If a constant is listed twice, the first branch must win. NULL matches no branch and takes the default. Results that are expressions must not be evaluated for branches that nobody takes if they can fail.
Seen in DataFusion: d85595e032 2025-12-09 CASE expressions whose conditions and results are literals get their own evaluation method with a lookup table. The title names 2.5 to 22.5 times. • Also seen in Go (golang-071): 2a902c8a8a 2026-03-18 Lets the compiler create such a table for selections whose cases return integer constants; with unpredictable values the benchmarks take 62.65% and 63.89% less time, with predictable ones 16.97% and 11.21% less. • 540f8c2b50 2022-04-25 Is the more general step before: a table of jump targets on ARM64, which takes 21.17% and 28.87% less time for integers with unpredictable values, but 2.37% more for texts.
Where it doesn't help: with 2 to 8 constants, unless nearly all rows match the first: use `datafusion-081` (Replace a hash lookup by comparisons with all candidates when there are few); it ran at 0.08-1.8x of one pass per constant; comparing each value with all constants gave 0.81-5.94x • when the constants are whole numbers close together: use `duckdb-001` (Replace hashing with direct addressing when the key domain is small and dense); using the value itself as the index was 1.48-2.22x faster

### datafusion-081 — Replace a hash lookup by comparisons with all candidates when there are few
Lens: simd · Source: DataFusion
Principle: For up to about a cache line or two of constants, compare each value with all of them and select the matching index without a branch. Work in small chunks with the constant in the outer loop.
Why it is faster: A hash lookup computes a hash, loads a slot, compares and branches for each value. The compare and select steps run on many values at once. The time also no longer depends on how the constants fall into the slots of the table.
Applies elsewhere: Web / backend: Match a method name code against eight known ones. • Native / systems: Classify tiles against a few type codes. • Audio / DSP / graphics: Match chunk tags of a file against the known set. • Embedded: Match a received id against the filter list.
Watch out: The time grows with the number of constants, so a limit is needed. Duplicates change which index wins: here it is the last one. Whether the loop is vectorized depends on the compiler and the target.
Seen in DataFusion: 9f208b63d1 2026-11-18 CASE over a primitive type uses this up to 128 bytes of literals and at most 32 of them. On an Apple M4 Pro, the message gives 44 to 88% less time for 2 to 32 literals of 32 bits, compared with the hash map.
Where it doesn't help: with about 200 constants: use `datafusion-068` (Turn a chain of constant comparisons into one table lookup); a lookup table ran 1.10-20x faster • with only 2 constants: it tied with one pass over the rows for each constant, 0.81-1.95x

### datafusion-085 — Compute the edit distance a column at a time in machine words
Lens: simd · Source: DataFusion
Principle: Neighbouring cells of the distance table differ by at most one. Store the differences of a column as two bit vectors. A few logical operations and one addition then give the next column. The shorter text must fit into a word.
Why it is faster: One step handles up to 64 cells. The table with one cell at a time needs a comparison, two minima and a store for each cell. The carry of the addition propagates runs of matches.
Applies elsewhere: Web / backend: Rank spelling suggestions. • Native / systems: Match asset names with typing errors. • Audio / DSP / graphics: Compare short note sequences. • Embedded: Match a noisy bit pattern with a few errors.
Watch out: The table of positions has to be cleared between rows; for short patterns, clear only the used entries. Texts with multi-byte characters need another path. Longer patterns need several words with carries.
Seen in DataFusion: 0f8f3b9d8b 2026-09-17 `levenshtein` uses the algorithm by Myers if both texts are ASCII and the shorter one has at most 64 bytes. The message shows 84% less time for strings of 32 characters and 55% for 8.
Where it doesn't help: for texts of about 5 bytes, if all 256 positions are cleared for each pair: a plain table with one row ran 1.09-1.39x faster • for texts that are mostly alike: cutting off equal ends first was 1.6-2.5x faster • for one word against a sorted list of about 100,000 words: use `tantivy-041` (Keep the automaton states of the shared prefix); an automaton that keeps the states of shared prefixes gave 17.3-89.3x over the full table, this 4.19-27.8x

### datafusion-088 — Evaluate a cross product row by batch and keep only what passes
Lens: memory-layout · Source: DataFusion
Principle: A nested loop over two sets does not need all pairs in memory at once. Take one row of the first set as a constant, test it against one batch of the second, and append the hits to the output.
Why it is faster: The full product of two batches overflows the caches and mostly holds pairs that the filter removes at once. With one row against one batch, the intermediate data stays at the size of a batch, and comparing a column with a constant is a fast loop.
Applies elsewhere: Web / backend: Compare one document with a page of others and store only the similar pairs. • Native / systems: Test one body against the array of candidates and write contacts directly. • Audio / DSP / graphics: Correlate one template with a block of the signal at a time. • Embedded: Match one rule against the packet table without a pair buffer.
Watch out: If the inner batch is tiny, the fixed cost per call dominates; then combine several outer rows. The order of the output follows the outer row and the position in the batch.
Seen in DataFusion: 1206019e1a 2025-08-15 The nested loop join was rewritten this way. The title names five times the speed and 1% of the memory use, and the comments added to the operator say that the intermediate data stays at about one batch. • 2a6f3aafca 2025-11-13 When the right side has very few rows, the loop works on several left rows at a time, since one row per call would leave the batches too small.
Where it doesn't help: when only a yes or no for each row is wanted: use `duckdb-012` (Exploit key uniqueness and existence-only semantics in joins); marks without any pairs were 1.01-72x faster, most when many pairs match

### datafusion-090 — Describe pending output as runs and copy each value once
Lens: memory-layout · Source: DataFusion · Also: Velox, V8
Principle: When the output consists of ranges of one input and repeated values of another, record start, length and value. When a batch is complete, reserve the space and copy the runs straight to their final place.
Why it is faster: Building a small result per run and appending it later writes each value twice and allocates in between. A copy of a run is a block move, and a repeated value is a fill, both of which run at memory speed.
Applies elsewhere: Web / backend: Assemble a response from slices of cached fragments with one write. • Native / systems: Copy spans of unchanged tiles and not single tiles. • Audio / DSP / graphics: Render held samples as a fill. • Embedded: Send descriptors for address ranges to the DMA controller.
Watch out: With runs of length one, the run list is larger than the data and the block copy is slower than a direct store. Keep the inputs alive until the runs are written. If all ranges of a group join up within one batch, return a slice of that batch and copy nothing. When the final size is known beforehand, copy each run at once and skip the list of runs.
Seen in DataFusion: 198ab43f87 2026-11-02 In the piecewise merge join, repeating the streamed row took 32% of the busy samples and the second copy in the coalescer 30%. The join now keeps runs of the buffered side with one streamed row number each and builds each output batch directly. • 024bd89603 2021-07-08 The early sort-preserving merge pushed rows one at a time. It now extends the output by runs from the same input, which the message measures as 3 to 12% faster. • 7f493a5656 2026-10-19 The sort-merge join appends its output index pairs in bulk. • Also seen in Velox (velox-056): 4c5cb048bc 2022-08-30 Adds a copy call that takes many ranges, so that the shared string buffers are looked up once and not per nested array. • 7817bc193c 2022-11-08 Rows with several fields: the ranges are collected and each child is copied once; 223.55 to 16.16 ns. • 568652c5f5 2026-08-05 The current run is collected in local variables; the title is the whole message. • c8802c38b2 2026-12-21 Rows gathered from spill files: runs of consecutive rows become one range, and all ranges of a source go into one call. • ed14c2c55f 2026-12-21 The same for merged arrays, maps and nested tables; up to 16 ranges need no allocation, and simple types are written directly. • Also seen in Velox (velox-115): afb236a9f3 2025-04-11 array_agg and arbitrary take clustered input as ranges and copy in bulk when the result is read; 3 times for one common query shape. The message also adds an option to flush results early. • 024259c2d4 2025-06-20 arbitrary returns references to the source if all groups come from the same batch: more than 10 times less CPU time and memory in streaming aggregation. It was backed out after four days and landed again a day later (08b8357e6e): a slice is wrong if there are nulls at its start or end, so these cases are now excluded. • dc2dd123d6 2025-12-09 array_agg needs no copy if each group is one contiguous range, also if the ranges do not touch. • 792f6a3f3b 2026-02-24 If the range covers the whole batch, the batch itself is returned, since even a slice is expensive for rows with many fields. • Also seen in V8 (v8-157): bf9d096326 2008-12-08 Text replacement with regular expressions made a slice object for each stretch between two matches. Without them, replacement got around 33% faster.
Where it doesn't help: when most runs have only one row: use `duckdb-084` (Build outputs at their final size, in their final place); a single gather at the final size ran 1.05-2.86x faster; with runs of 4 rows it was a tie, 0.86-1.15x • for rows picked at random from many batches: use `duckdb-021` (Partition a batch with counting sort into one selection array); grouping the requests by batch gave 1.8-2.7x over a call for each row, runs only 0.36-0.89x

### datafusion-091 — Let the merge produce positions and gather the columns afterwards
Lens: memory-layout · Source: DataFusion
Principle: While merging, write only the batch number and the row number of each output row. When a batch is complete, build each column in one pass from this list.
Why it is faster: The merge loop touches the keys and one small output array, so wide rows do not push the keys out of the cache. The gather pass knows the type of its column and runs a tight loop, which knows the final size in advance.
Applies elsewhere: Web / backend: Sort ids first and load the full records of one page. • Native / systems: Sort draw indices and not the draw structures. • Audio / DSP / graphics: Order events by index and copy the payload at the end. • Embedded: Merge record addresses and move the records once.
Watch out: All input batches must stay alive until the gather. When one input gives long stretches, copying ranges is faster than a list of single positions.
Seen in DataFusion: 2a2e147984 2023-04-07 The batch builder of the merge calls the `interleave` kernel with pairs of batch and row. The title names about 10% faster merges.
Where it doesn't help: when stretches of 20 rows or more come from one input: use `clickhouse-010` (Take as many rows as stay ahead of the runner-up); copying whole ranges was up to 5.9x faster • with only one column: it gained little, from 1.0x

### datafusion-093 — Compact the dictionary when a slice refers to only a few of its values
Lens: memory-layout · Source: DataFusion · Also: Velox
Principle: A slice of a dictionary column keeps the full list of values. If the list is longer than the slice, build a new one with only the values in use and renumber the codes.
Why it is faster: Later steps do work per dictionary value: they hash it, change its case or write it to disk. If a large result is cut into slices and every slice carries all values, this work grows with the product of slices and values.
Applies elsewhere: Web / backend: Send only the referenced entities with each page of a result. • Native / systems: Trim the bone palette per mesh part. • Audio / DSP / graphics: Store only the used samples with an exported project. • Embedded: Ship only the used strings of a language table.
Watch out: Compaction creates a new dictionary object, so a cache that is keyed by its identity misses afterwards; the first commit mentions this. For dictionaries that are only a little larger, keep them.
Seen in DataFusion: bc1be2c5a0 2026-11-07 Slices of the aggregate output with more values than rows keep only the values they refer to. Other batches are compacted beyond 64 values per row. The message gives 78.8 s before and 42.8 s after for a partitioned ClickBench run with dictionaries enabled. • 6a988079ff 2026-11-04 Before a batch is written to a spill file, dictionaries with more values than keys are compacted. • Also seen in Velox (velox-160): 032358e0f1 2024-02-21 The page serializer finds the smallest part of the dictionary that the rows need and rewrites the indices.
Where it doesn't help: when 300 or more of the values are in use: hashing the text of each row ran 1.10-3.23x faster, and marking each value at its first row was at least 1.3x faster than compacting • when the same long dictionary comes with every batch: use `duckdb-093` (Cache per-distinct-value results next to the dictionary, keyed by dictionary identity); keeping its hashes gave 14-24.3x over a hash for each row, compacting 0.31-3.59x

### datafusion-096 — Reorder all rows with one gather and give each target a slice
Lens: memory-layout · Source: DataFusion · Also: SPIRV-Tools
Principle: To split a batch over many targets, join the row lists of all targets to one permutation. Gather each column once with it. Every target then gets a view of its range.
Why it is faster: A gather call has a fixed cost for type dispatch and allocation. With one call per column and target, this grows with the number of targets while the rows per call shrink.
Applies elsewhere: Web / backend: Sort records by shard once and send ranges. • Native / systems: Sort instances by mesh once and draw ranges. • Audio / DSP / graphics: Sort events by track once and hand out ranges. • Embedded: Sort samples by channel once and pass pointers.
Watch out: All targets keep the shared buffer alive until the last slice is dropped. If consumers run at different speeds or memory is charged per slice, separate copies are better. Moving one element at a time behind its predecessor needs a search and a shift per element; a single gather replaces both.
Seen in DataFusion: 1ab146ad6c 2026-05-15 Hash repartitioning concatenates the row indices of all partitions, calls `take_arrays` once per input batch and returns slices. • ace554cf8f 2026-12-04 Slices share buffers, and each was charged for the full batch. With a memory limit and preserved order, each partition now gets buffers of its own. The message shows a query that needed 1765 MB at 16 partitions. • Also seen in SPIRV-Tools (spirv-009): d51dc53d2c 2022-08-31 The function that puts blocks into their structured order now fills the vector anew from the computed order. Before, it moved each block behind its predecessor by a call that searched for it.
Where it doesn't help: with only about 4 targets: it only tied with a gather for each target, 0.95-1.22x

### datafusion-098 — Return a view when the selected row numbers form an unbroken run
Lens: allocation · Source: DataFusion
Principle: Operators often build a list of row numbers and copy those rows. If the numbers are consecutive, the result is just a part of the input. Detect this case and return a view with an offset and a length.
Why it is faster: The copy costs time per value and per column, the view costs a constant amount per column. The test is one subtraction for most lists that are not runs, and a simple loop that can be vectorized for the rest.
Applies elsewhere: Web / backend: Serve a page of a sorted list as a window on the cached array. • Native / systems: Pass a sub-span to the next stage when no element was filtered out. • Audio / DSP / graphics: Play an unedited region directly from the source buffer. • Embedded: Hand out a pointer into the receive buffer for a frame without gaps.
Watch out: A view keeps the full buffer alive and may be charged for it in memory accounting. The buffers must not be changed later. For very short runs the copy is as cheap.
Seen in DataFusion: 9660c98743 2026-02-22 The sort-merge join replaces `take` by a slice when the indices are a contiguous ascending range. On 100,000 rows with unique keys the inner join falls from 5.11 to 3.88 ms. • 5229dac6c4 2026-12-16 The hash join slices its probe columns when every row of a run matches once. It does so only if the run covers at least half of the batch, because a slice keeps the whole batch in memory. The check has no early exit and takes 0.14 in place of 0.6 ns per index on an x86 machine.
Where it doesn't help: for lists that are sorted and without repeats: use `croaring-016` (Check a run against a sorted list by its two ends only); comparing only both ends of the list was up to 14.7x faster than the full test • for lists that are no unbroken run: it gained nothing, 0.79-1.14x

### datafusion-101 — When a vector is split, copy the shorter part and hand over the buffer with the longer one
Lens: allocation · Source: DataFusion
Principle: To take the first n values out of a vector, one of the two parts needs a new buffer. Choose the shorter part for the copy. If the front is nearly everything, give the old buffer away and allocate only for the tail.
Why it is faster: The new buffer never holds more than half of the values. If the front is nearly everything, only the short tail is copied. If the front is the shorter part, the rest still moves down inside its old buffer. This matters most when memory is short, because an emit that frees memory must not first allocate a second large buffer.
Applies elsewhere: Web / backend: Split a large response buffer at a frame border. • Native / systems: Hand a full particle array to a job and keep only the rest. • Audio / DSP / graphics: Pass a filled record buffer on and copy the few extra samples. • Embedded: Swap the packet buffer and move only the trailing bytes.
Watch out: Shrinking may itself copy if the allocator cannot cut the block in place. The caller gets a buffer whose size differs from what it asked for, which matters if capacity is charged.
Seen in DataFusion: bbf9078b9c 2026-05-19 An early emit takes a prefix that is close to the full length. Draining and collecting copied it all. The helper now allocates the smaller of the two parts. • 0add0469eb 2026-05-27 The prefix that kept the original buffer also kept its capacity, so by the accounting no memory was released. The helper now shrinks it and is shared with two further places.
Where it doesn't help: when up to half of the list is handed out: it only tied with copying the front, middle 0.99x; at 50% copying the rest was up to 2.1x faster

### datafusion-102 — Keep one set of (group, value) pairs in place of a set per group
Lens: allocation · Source: DataFusion
Principle: For distinct values per group, put the group number into the key and use a single hash set. An insert that adds a new pair raises the counter of its group.
Why it is faster: A hash table per group has a header and a minimum size, which dominates when groups are small. It also needs a pointer chase per row. One table grows as a whole, and a batch is processed in one loop.
Applies elsewhere: Web / backend: Count distinct visitors per page with one set. • Native / systems: Store contact pairs of all bodies in one table. • Audio / DSP / graphics: Track active notes of all channels in one set. • Embedded: Keep one subscription table with pairs of client and topic.
Watch out: The combined key must be exact; two parts that are mixed into one hash can collide. Removing one finished group requires a pass over the whole set, so per-group tables suit input where groups end early.
Seen in DataFusion: 5f8b131602 2026-04-21 The grouped distinct count for primitive types uses one set of pairs and a vector of counts. • 290e26347b 2026-10-22 For distinct lists, all groups share one buffer of encoded values and one set of pairs of group and value index. The lists are built with a counting sort. • d25ffaab49 2026-09-06 Where one table per group remains, it is no longer allocated at its working size in advance. By the message, a query with 4,000 groups of two short strings needs 2.0 MB and not 36 MB.
Where it doesn't help: for about 100 groups with few values each: a set for each group ran 1.45-1.56x faster • for up to about 100 groups with many small whole numbers as values: use `tantivy-073` (Start with a hash set and switch to a bitmap once it is dense); a bitmap for each group gave 11.6-26x over a set for each group, this at most 1.3x

### datafusion-106 — Rewrite a tree in place when you own it
Lens: allocation · Source: DataFusion
Principle: Pass the tree by ownership through the rewrite. Take a child out of its slot, transform it, and put it back into the same slot. Allocate only for nodes that really change shape.
Why it is faster: A rewrite that borrows the tree must copy every node on the way, even if nothing changes, including names and schemas. In place, an unchanged node costs a visit. The memory of the boxes is reused.
Applies elsewhere: Web / backend: Transform a syntax tree with ownership and not with copies. • Native / systems: Update a scene graph in place between frames. • Audio / DSP / graphics: Change an effect graph in place while it is offline. • Embedded: Patch a command list in its buffer.
Watch out: A shared node has to be copied before the change. If the transformation fails halfway, the slot must still hold something valid; the project puts a default value there. Without the old tree, a failed rule cannot be undone, unless a copy is kept.
Seen in DataFusion: cb21404bd3 2024-04-09 `map_children` of the logical plan avoids clones by changing children in place. • 03d8ba1f0d 2024-04-10 The optimizer passes owned plans to its rules. The title names 10% faster planning. • 58e0b599a2 2024-04-11 Rules get a `rewrite` method on owned plans, which expression simplification uses first. • 526f0cb10e 2026-04-21 The boxes and shared pointers around children are reused. For TPC-H query 13, the message shows about 22% fewer bytes allocated in planning.
Where it doesn't help: when a rule changes nothing in the tree: it only tied with rebuilding just the path to a change, 0.76-1.27x

### datafusion-109 — Protect the table with a read lock and update its counters atomically
Lens: concurrency · Source: DataFusion
Principle: If threads mostly update counters in a table whose entries rarely change, take the lock in shared mode and use atomic operations on the counter. Only adding, removing and reporting need the exclusive mode.
Why it is faster: With an exclusive lock, all updates run one after the other, even for unrelated entries. In shared mode they run side by side, and only updates of the same counter meet.
Applies elsewhere: Web / backend: Count requests per route in a fixed table. • Native / systems: Count draw calls per category from several threads. • Audio / DSP / graphics: Update meters per channel from worker threads. • Embedded: Count errors per device with atomic adds.
Watch out: A read lock still writes to a shared cache line, so many cores on short sections still slow each other down; hold a direct reference to the counter then. Waiting writers can be starved, depending on the lock.
Seen in DataFusion: 97f72625f4 2026-09-17 The pool that tracks memory consumers changes from a mutex to a read-write lock. Growing and shrinking read the map. The peak is now computed from the value that the own addition returned, since reading the counter again can miss a peak.
Where it doesn't help: when only one thread uses the table: a mutex ran 1.33-1.47x faster • when a user can keep a direct reference to its counter: counting through it without the lock was 3.7-36x faster • for use counts of shared items: use `envoy-115` (Lock only on the final refcount release; CAS everything else); locking only for the last user gained typically 8.98x with 2 to 8 threads, the read lock 2.65x

### datafusion-111 — Read blocks in the order of their statistics, best first
Lens: scheduling · Source: DataFusion
Principle: If only the best k rows are needed and each block stores its minimum and maximum, sort the blocks by the bound that matters. The limit becomes tight after the first blocks, and the others fail the test.
Why it is faster: In file order the best values may come last, so every block is decoded before the limit helps. Sorting a list of block headers is cheap next to decoding one block.
Applies elsewhere: Web / backend: Ask the shard with the best score bound first. • Native / systems: Visit the nearest node of a bounding tree first. • Audio / DSP / graphics: Analyse the loudest segments first when you look for peaks. • Embedded: Scan the flash sector with the newest header first.
Watch out: Blocks without statistics need a place in the order that is always safe. Reading out of file order costs seeks on slow disks. The order of tied rows changes.
Seen in DataFusion: 102da39c7f 2026-05-17 For ORDER BY with LIMIT on Parquet, files in the shared work queue and row groups inside a file are ordered by the minimum of the sort column. For descending requests, the row group order is reversed.
Where it doesn't help: for about 100,000 rows in random order: use `duckdb-032` (Publish a tightening Top-N boundary as a live scan filter); skipping blocks in file order was as fast or up to 1.49x faster • for clustered or nearly sorted data: it ran at 0.63-2.3x of skipping blocks in file order

### datafusion-112 — Take rows with equal keys from the inputs in turn
Lens: scheduling · Source: DataFusion
Principle: When several inputs of a merge show the same key, any of them may go first. Prefer the one that was used least since the ties began. Reset the counters by raising an epoch number, not by clearing them.
Why it is faster: If the lowest input number always wins, one producer runs while the buffers of the others fill or their tasks stop. Alternating keeps all producers busy and the buffers short. The epoch makes the reset a single write.
Applies elsewhere: Web / backend: Rotate between tenants whose jobs have equal priority. • Native / systems: Alternate between loaders with equally urgent assets. • Audio / DSP / graphics: Rotate the voice allocation among equal channels. • Embedded: Serve interrupt sources of equal priority in turn.
Watch out: The merge is no longer stable: equal rows change their order across inputs. Read both counters through the epoch check, or old values decide.
Seen in DataFusion: f23360f1e0 2024-10-31 The sort-preserving merge counts polls for each input during a run of equal keys and prefers the input with fewer. The comments name growing buffers of the upstream operator as the reason. • 3cabfa9be6 2026-08-27 A fix: the epoch was checked only for the winner, so old counts of the challenger leaked in. On data with five distinct keys, 260,000 of 300,000 rows came out in runs of 20,000 from one input.
Where it doesn't help: when only about 4 rows share a key: counted in a model: it changed nothing • for long stretches of equal keys: counted in a model: taking the next input behind the last winner was as good without any counters

### datafusion-116 — Drop files that cannot match before you divide the work
Lens: scheduling · Source: DataFusion
Principle: If statistics or paths already exclude files, remove them first and then divide the rest over the workers. The same holds one step earlier: list only the directory that can contain matches.
Why it is faster: Neighbouring files often hold neighbouring values, so a range filter leaves files that sit in one share. One worker then does everything. Divided afterwards, the remaining files spread evenly, and the row estimates for the plan become better.
Applies elsewhere: Web / backend: Filter the shards first and then assign them to workers. • Native / systems: Cull objects before you split them over threads. • Audio / DSP / graphics: Drop silent tracks before you distribute the mix. • Embedded: Skip empty sectors before you divide a scan.
Watch out: Files with missing or inexact statistics must stay. The filter on rows is still needed. A filter whose value is known only at run time cannot be used at this point.
Seen in DataFusion: fd101e99c2 2026-11-09 Listing tables prune files by statistics before grouping. In the example of the message, two matching files of eight used to land in one of four groups. • e640ae03b4 2026-09-24 On a miss in the list cache, only the needed path prefix is listed and not the whole table.
Where it doesn't help: when all files are needed: counted in a model: it changed nothing • when the needed files are spread evenly over the list: counted in a model: it changed little, the last worker took 1.09 against 1.19 times the mean

### datafusion-117 — Start each round-robin sender at another target
Lens: scheduling · Source: DataFusion
Principle: If several senders deal out batches in turn, let sender i begin at a position that is spread evenly over the targets. Otherwise all begin at target zero.
Why it is faster: With few batches per sender, the first targets get one from each and the last ones none. An offset costs one computation at the start and balances even a single batch per sender.
Applies elsewhere: Web / backend: Start clients at different backends. • Native / systems: Start worker threads at different queues. • Audio / DSP / graphics: Start note allocation at another voice per channel. • Embedded: Start nodes in different time slots.
Watch out: Senders with very different amounts still cause skew. If another part relies on the first batch going to target zero, the change breaks it.
Seen in DataFusion: c2ba08717e 2025-11-23 The first output index is computed from the input partition, the number of input partitions and the number of outputs. When the order is preserved, it starts at zero as before.
Where it doesn't help: when there are at least as many senders as targets: counted in a model: starting at the sender's own number was as good

### datafusion-120 — Merge only as many files early as the last pass needs
Lens: io · Source: DataFusion · Also: Velox
Principle: When there are more sorted files than one merge can take, some must be merged first. The last merge can handle as many as the limit allows, so in the early step merge just enough files to reach that number. If several early merges are needed, make the first one small and the others full.
Why it is faster: Every file in an early merge is written a second time. Files that stay untouched are read once, in the final pass. A full early merge leaves the final one half empty and rewrites data without need.
Applies elsewhere: Web / backend: Plan the merge of exported parts so that most are read once. • Native / systems: Combine only as many cached chunks as the slot limit needs. • Audio / DSP / graphics: Bounce only the tracks that exceed the number of free channels. • Embedded: Compact only the sectors that free enough space.
Watch out: The order of the files changes, so this does not fit a merge that must keep the order of equal keys by file. The snippet assumes that the final pass can use the full fan-in; the project leaves room for memory that others may take, so in its example three files remain and not seven.
Seen in DataFusion: f029e2b1ac 2026-09-29 For aggregate spills, an intermediate merge takes only enough inputs to leave a final pass that fits the reserved buffers. In the example of the message, eight equal runs with a fan-in of seven are reduced by a merge of six files instead of seven. • Also seen in Velox (velox-150): 4940973a65 2025-12-04 The local merge can work in several rounds, to cap the number of open spill files and the memory for them.
Where it doesn't help: when full merges fit exactly, for example 19, 55, 100 or 1,000 files with a limit of 10: counted in a model: it saved nothing

### datafusion-121 — Store the largest batch size of each spill file and derive the merge width from it
Lens: io · Source: DataFusion
Principle: A merge holds a batch of every input. Record the size of the largest batch when a file is written. Before the merge, add up these sizes and open only as many files as the budget covers. Repeat with intermediate files if some remain.
Why it is faster: A fixed merge width is too large for wide rows, where it fails, and too small for narrow ones, where it causes extra passes. The recorded size gives the exact need before anything is opened.
Applies elsewhere: Web / backend: Limit parallel downloads by the announced sizes. • Native / systems: Stream as many tiles at once as the staging budget allows. • Audio / DSP / graphics: Open as many sample streams as the buffer memory covers. • Embedded: Choose the number of merge inputs from the free RAM.
Watch out: At least two inputs must fit, or there is no progress. Then the batches have to be split. Sizes in memory differ from sizes on disk, so record the former.
Seen in DataFusion: 5421825b62 2025-07-29 A multi-level merge takes as many sorted streams and spill files as fit in the memory reservation, writes the result as a new spill file, and repeats until one pass is enough. Each spill file carries the memory size of its largest batch.
Where it doesn't help: when inputs with small batches stand in front of the list: counted in a model: up to 49.5 bytes were read for each input byte

### datafusion-125 — Turn a short string into one wide integer that sorts in the same order
Lens: compression · Source: DataFusion
Principle: A string of at most 12 bytes and its length fit into 128 bits. Put the bytes into the high part with the first byte on top, fill with zeros, and put the length into the low part. An integer comparison then gives the string order.
Why it is faster: The byte swap is one instruction, and the comparison has no loop, no call and no branch on the length. The length decides between strings that differ only by zero bytes at the end, which look the same after filling.
Applies elsewhere: Web / backend: Sort country codes, tickers and short names as integers. • Native / systems: Compare four-character tags as 32-bit numbers. • Audio / DSP / graphics: Order chunk identifiers of audio files as integers. • Embedded: Compare short device names without a string loop.
Watch out: The bytes must be loaded in big-endian order, or the last character decides first. The length has to be placed as a normal number in the low bits as well. Values longer than the inline part need another path.
Seen in DataFusion: 15a8738d06 2025-06-24 The merge cursors for string views get a comparison that treats short inline values separately. The title names 1.4 times for one sort query. • 0185da6f60 2025-07-04 A 128-bit key from 96 bits of data and 32 bits of length replaces the comparison of the inline bytes.
Where it doesn't help: for sorting random short texts, if the integers are made anew at each comparison: use `duckdb-060` (Fixed-size string headers with an inline prefix (short strings fully inline)); comparing the first four bytes first was 1.5-1.6x faster, and 2.2-2.4x if half of the texts exceed 12 bytes

### datafusion-127 — Cut a part out of a packed short string with a shift and a mask
Lens: compression · Source: DataFusion
Principle: If a short string is stored inside a machine word, a part of it is the word shifted right by the start and masked to the length. No byte loop and no copy routine is needed.
Why it is faster: Copying a variable number of bytes usually ends in a jump on the length, which is hard to predict for real data. Shift and mask take the same few instructions for every length, and the function is small enough to be inlined.
Applies elsewhere: Web / backend: Cut the prefix from a packed short key. • Native / systems: Extract a field from a packed vertex attribute. • Audio / DSP / graphics: Extract bytes from a packed MIDI message. • Embedded: Take a bit field out of a frame word.
Watch out: The byte order decides about the shift direction. A shift by the full width is undefined in many languages. Long strings need a new prefix and offset, and a long string with a short part must move into the inline form.
Seen in DataFusion: bd86190155 2026-10-05 A helper derives a view for a substring from an existing view with bit operations. The general function that builds views jumps on the length and is not inlined, by the message. • 55b2f093bb 2026-10-08 The helper replaces private versions in `trim`, `substr`, `split_part` and `substring_index`.
Where it doesn't help: when reading a few bytes beyond the value is allowed: loading 16 bytes from the start of the part and masking by a table was 2.7-3.8x faster

### datafusion-129 — Store lengths and not offsets when the data will be compressed
Lens: compression · Source: DataFusion
Principle: Offsets into a text buffer rise all the time, so a general compressor finds hardly any repetition. Their differences are the lengths, which are small and similar. Convert before writing and sum up after reading.
Why it is faster: The conversion is a subtraction per row, and the way back an addition per row. The compressor then sees many equal byte patterns. Smaller files cost less disk time, which can pay for the conversion.
Applies elsewhere: Web / backend: Send differences of sorted ids in a response. • Native / systems: Store index buffers as differences. • Audio / DSP / graphics: Store event times as distances. • Embedded: Log time stamps as differences to the last one.
Watch out: Random access to one row needs the sum of all lengths before it, so keep the offsets where rows are read singly. Without compression, nothing is gained if both types have the same width.
Seen in DataFusion: 3284dc6728 2026-11-06 Compressed spill files store text columns as value lengths plus bytes. In the example of the message, LZ4 files fall from 54.0 to 17.1 MB and Zstandard files from 32.0 to 8.9 MB. Files whose first batch has fewer than 128 rows keep offsets, and uncompressed files are unchanged.
Where it doesn't help: when speed counts and not size, unless most texts are empty: plain offsets were written 2.7-7.7x and read 20-33x faster • for texts of varied length, if the lengths may be stored bit-packed: use `duckdb-070` (Bitpack integers with frame-of-reference and delta modes); packed lengths without a compressor were 1.47-5.8x faster and 3.1-3.7x smaller

### datafusion-130 — Count shared buffers once, and keep the set of known ones inline while it is small
Lens: observability · Source: DataFusion
Principle: Slices of the same buffer must not each be charged for all of it. Remember the identities of the buffers that were counted. For the first 16, a small array without allocation is enough; then move to a hash set.
Why it is faster: Too high counts make a program spill or fail although memory is free. The accounting itself runs for every batch, so it should not allocate. A scan over up to 16 pointers fits in two cache lines.
Applies elsewhere: Web / backend: Count shared response bodies once in a cache limit. • Native / systems: Count a texture once if several materials use it. • Audio / DSP / graphics: Count a sample once if several zones play it. • Embedded: Count shared packet buffers once in a pool report.
Watch out: An address is an identity only while the buffer is alive. When one owner releases its slice, the buffer may still be held by others, so the release has to be counted by the same rule.
Seen in DataFusion: c7be84a18c 2026-08-17 The memory accounting for record batches walks arrays directly, keeps the first 16 buffer identities inline and then changes to a hash set. • e0d64fca0f 2026-10-14 The external sort counts buffers shared between its batches once. In the example of the message, a sort after an aggregation needed a limit of 24 MB and now runs in 6 MB.
Where it doesn't help: for thousands of mixed slices of up to 16 buffers: a plain hash set from the start ran 1.89-2.44x faster • with more than 16 buffers: it only tied with a plain hash set, 0.94-1.3x
