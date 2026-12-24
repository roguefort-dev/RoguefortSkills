# Brotli — technique cards (30)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### brotli-NNN " brotli.md

### brotli-002 — Thread items into per-key lists as they arrive instead of sorting them later
Lens: algorithms · Source: Brotli · Also: Polars, DataFusion, HarfBuzz
Principle: When keys come from a small range, keep one linked list per key and append each item as it is produced. Using list heads placed in the same array as the links makes the append free of an "is it empty" test.
Why it is faster: The counting pass, the prefix sums and the scatter pass of a counting sort vanish, because the order is ready when the last item arrives. The links cost one small integer per item.
Applies elsewhere: Web / backend: Group rows by a small enum while streaming them from the database. • Native / systems: Timer wheels, priority buckets and free lists by size class. • Audio / DSP / graphics: Bucket draw calls by material as they are submitted. • Embedded: Uses one index per item and no second buffer.
Watch out: Walking the lists jumps through memory. For large item counts or several passes over the order, a compact sorted array reads faster. In a hash table from key to rows, each slot holds first and last row; drop the links if all keys are unique.
Seen in Brotli: db71549 2015-08-28 Code lengths are linked into `symbol_lists` and `next_symbol` while they are read, so the table builder walks symbols in order with no sorted array. • Also seen in Polars (polars-081): e6b75eb436 2026-09-30 The join table slot holds the key, first and last build row; further rows with the key are found through a `next` array that stays empty when all keys are unique. • Also seen in DataFusion (datafusion-086): 26c90c211e 2023-06-19 The hash join table held a small vector per hash value. The change replaces it by the last row number in the table and a `next` array for the rest. The estimated size of a table slot falls from 32 to 16 bytes, and the title names 5-15% improvement. • d3ae55ecc4 2026-11-09 The table is filled by walking slices of the build batch from the last to the first. The message says that rows are still inserted from the highest index down, so that the chains and the output order stay the same. • Also seen in HarfBuzz (harfbuzz-041): 3b34cf93d2 2026-02-21 Replaced the sort of the edges by buckets per pixel row and an active list. The message says that the sort had dominated the rendering time. • dc532931d6 2026-02-22 Removed expired edges in the same pass that processes the active ones. • 5d3489e29b 2026-11-29 Replaced a vector per row by one array of first edges and a link in each edge. The message gives 2.7% more throughput than the base across four text corpora, and 1,020 instead of 14,960 bytes for the buckets after one test run.
Where it doesn't help: when the lists are read often after building: use `meshopt-078` (Build item lists per key with counting, a prefix sum and a single offsets array); lists placed by counting were read at 0.7-4.5x of plain lists, linked ones at 0.03-1.3x • for sorting items whose keys are spread evenly: a counting sort ran 1.39-2x faster • for a handful of keys that are mostly absent, such as 18: the counting sort ran 1.30-1.33x faster

### brotli-006 — Start a follow-up search with the smallest result that could still win
Lens: algorithms · Source: Brotli
Principle: When a second search matters only if it beats an existing score, invert the scoring function under its most favourable assumption. That yields a minimum size, which serves as the initial best value.
Why it is faster: Cheap rejection tests against the current best work from the first candidate on, instead of only after a few full comparisons have raised it.
Applies elsewhere: Web / backend: Top-k queries: pass the current k-th score into the next shard. • Native / systems: Branch and bound: seed with the incumbent solution. • Audio / DSP / graphics: Mode decision in encoders: abort a mode when its partial cost exceeds the best. • Embedded: Bounds worst-case search time without changing results.
Watch out: The inversion must be optimistic, or valid winners are lost. If the search has side effects, such as also deciding whether to consult another source, keep those correct.
Seen in Brotli: b3d3723 2015-06-12 The shortest-path search similarly computes the minimum copy length that can still improve a node. • 558fc64 2026-09-29 "Use a better best_len in the lazy search": `MinimumBetterLength` inverts the score, assuming the cheapest possible distance.
Where it doesn't help: for data in which the second search rarely wins, such as text: it ran at 0.75-1.19x of no check; raising the bound after each improvement gave 0.80-0.95x on text

### brotli-011 — Index base forms only and derive the variants from how far the match reaches
Lens: algorithms · Source: Brotli
Principle: If stored items can appear in many affixed or truncated forms, do not index each form. Probe once for the base word, measure how many bytes agree, and read off which truncations and suffixes apply.
Why it is faster: The index stays small and is probed once, instead of once per variant. The variants come from a comparison that has to be made anyway.
Applies elsewhere: Web / backend: Stem-based search: look up the stem, then check the endings. • Native / systems: Symbol lookup with optional prefixes, or domain matching with subdomains. • Audio / DSP / graphics: Match the base texture tile and test flips and offsets afterwards. • Embedded: Keeps command dictionaries in flash compact.
Watch out: Changes at the front of a word, such as capitalisation, alter the hash and still need their own entries. The derived identifiers must agree with those the consumer expects.
Seen in Brotli: 6609883 2015-06-12 "Use a static hash table to look up dictionary words and transforms": each bucket packs count and offset in one word, and the omit-last-N forms and suffixes are derived from the match length and the bytes that follow.

### brotli-012 — Decide from a sparse sample of the data
Lens: algorithms · Source: Brotli · Also: libjxl
Principle: When a decision only needs approximate statistics, count every n-th item with a stride that is unrelated to typical record sizes. Use a prime such as 13, 29 or 43, and smooth the counts for items that were not seen.
Why it is faster: The scan shrinks by the stride, and the decision is made before any expensive stage starts. Sampling error falls with the square root of the sample size, so a few thousand samples are enough.
Applies elsewhere: Web / backend: Choose compression, index or plan from sampled rows. • Native / systems: Pivot selection, cache-policy tuning and profile collection. • Audio / DSP / graphics: Estimate loudness or histogram exposure from a subset of pixels. • Embedded: Fits a decision into a fixed time budget.
Watch out: Periodic data can align with the stride, and rare but important items are missed. Codes built from a sample must still give every possible item a valid code. When the sample is a few whole rows, spread them over the picture, and give every possible symbol a count of at least one. Draw the sample at random when the order of the data has structure, and cap its absolute size so that huge inputs cost no more.
Seen in Brotli: 945b0d0 2015-05-07 Decides on UTF-8 modelling by looking at 64-byte strides at 4 kB intervals. • d2e857d 2015-10-23 Estimates literal entropy from every 13th byte, and skips compression if it is above 7.92 bits per byte. • 417107b 2016-01-11 Builds literal codes for large blocks from every 29th byte, and tests block similarity and compressibility at a rate of 1 in 43. • Also seen in libjxl (libjxl-006): f413c429cf 2022-01-11 The first fast lossless encoder counts residuals in pieces of rows at pseudo-random places and codes the whole image with the result. • a010c1f8ff 2024-01-02 For streaming input, rows are now taken only from the middle group of the image unless the effort is very high. The message says that this should reduce the number of input requests significantly. • Also seen in libjxl (libjxl-015): 6b5144cb8e 2020-08-24 The modular encoder decides with a xorshift generator which pixels go into the samples for tree learning. The start values are constants, so the same input gives the same file.
Where it doesn't help: for short inputs, about 1,000 items: the sample was misleading: 5.97 instead of 7.78 bits per byte on random data; from 64,000 bytes the error was below 0.04 • for finding a maximum that few items reach: every 16th row missed the largest strength by up to 90.2 percent • for noticing data without matches in a compressor: use `zstd-021` (Accelerate through barren regions); a sample first gave 0.3-11.8x, a step that grows with failed tries 0.96-18.1x

### brotli-013 — Merge pairwise within small batches first, and only then across the survivors
Lens: algorithms · Source: Brotli
Principle: Greedy pairwise merging looks at all pairs, which is quadratic. Split the items into batches of 64, reduce each batch, then merge what remains. Keep a bounded list of candidate pairs with only the best one at the front.
Why it is faster: Batches cost n times 64 instead of n squared, and the final round sees far fewer items. A list that maintains only its best element is cheaper to update than a full heap, since each merge invalidates many pairs anyway.
Applies elsewhere: Web / backend: Near-duplicate grouping of log messages per shard, then globally. • Native / systems: Hierarchical clustering, region merging and compaction planning. • Audio / DSP / graphics: Palette reduction and mesh simplification per tile. • Embedded: Keeps the pair table within a fixed RAM budget.
Watch out: Similar items in different batches meet only in the last round, so batch neighbours that are likely to be alike. Weak batches can leave too many survivors for that round.
Seen in Brotli: c66e4e3 2013-10-23 The import already abandons a pair's cost calculation when it exceeds the best threshold. • 667f70a 2015-06-12 Clusters histograms at most 64 at a time before the final round. • b820c39 2016-03-15 Limits the pair queue to 64 per cluster in the second round and keeps just the best pair at the front.
Where it doesn't help: when nothing can be merged: looking at all pairs ran 1.11-2x faster • when the error must not grow, as for joining the closest colours: use `libvips-008` (Merge several close pairs after each full comparison); batches made 1.05 to 2.1 times the error; merging ten pairs for each full look gave 7.8-13x without loss • for only about 64 items: it tied, since they fill a single batch

### brotli-014 — Segment a stream greedily by comparing each new block with the last two kinds
Lens: algorithms · Source: Brotli
Principle: Collect items in blocks of a minimum size. At the end of each block, decide whether to merge it with the current kind, return to the previous kind, or open a new one. After repeated merges, enlarge the block so decisions become rarer.
Why it is faster: A single pass with a bounded number of comparisons per block replaces iterative refinement over the entire input. In uniform data the growing block size reduces the decision cost further.
Applies elsewhere: Web / backend: Group log lines or metrics into segments online. • Native / systems: Change-point detection and adaptive index blocks. • Audio / DSP / graphics: Split audio into stationary segments for adaptive transforms. • Embedded: Constant memory and one pass suit streaming devices.
Watch out: The greedy choice cannot be revised, so a minimum gain threshold is needed against noise. Too small a minimum block makes the statistics unreliable.
Seen in Brotli: 534654d 2015-03-27 Added a greedy block splitter that merges with the last or second-last type and raises the target block size after repeated merges. • 417107b 2016-01-11 The one-pass mode decides from a sample whether the next block may simply extend the current one.
Where it doesn't help: when the smallest output counts more than speed: use `libjxl-011` (Start with the smallest blocks and merge while it pays); it left outputs of 100-143 percent of the best size; merging small blocks while it pays reached 100, though this ran 1.56-5.65x faster

### brotli-016 — Use a tiny inlined sort for small arrays: insertion below about a dozen, fixed-gap Shell above
Lens: algorithms · Source: Brotli
Principle: A general library sort takes a comparison callback and is tuned for large inputs. For arrays of up to a few hundred items, an insertion sort or a Shell sort with a short constant gap list and an inlined comparison is enough.
Why it is faster: The comparison is no longer an indirect call, there is no recursion and no allocation, and the code is a few lines. For small arrays these constants outweigh the better asymptotic order.
Applies elsewhere: Web / backend: Sort the few items per request in place, without a comparator closure. • Native / systems: Small sorts in allocators, linkers and embedded databases. • Audio / DSP / graphics: Depth-sort the handful of transparent objects. • Embedded: No recursion means bounded stack use.
Watch out: Shell sort is not stable, so add the index as a tie-breaker if order matters. For thousands of items use a better algorithm.
Seen in Brotli: 3ccbf05 2016-06-13 The C encoder sorts tree nodes with an insertion sort for fewer than 13 items and otherwise a Shell sort with gaps 132, 57, 23, 10, 4 and 1; its memory manager has one with gaps 23, 10, 4 and 1.
Where it doesn't help: if the library sort can inline the comparison: the library sort was faster almost everywhere, up to 14x • above about 10 items, unless they are nearly sorted: even a sort with a callback was faster

### brotli-017 — Turn repeated range sums into one subtraction with prefix sums
Lens: algorithms · Source: Brotli · Also: Bevy, libjxl
Principle: If a search asks many times for the total over arbitrary ranges, accumulate once from the start. The sum over a range is then the difference of two entries.
Why it is faster: Each query falls from linear in the range length to two loads and a subtraction. That turns a cubic search over all segments into a quadratic one.
Applies elsewhere: Web / backend: Usage totals between two dates. • Native / systems: Offset arrays, histograms with range queries and weighted sampling. • Audio / DSP / graphics: Summed-area tables for box filters; moving averages. • Embedded: Use a wrapping integer accumulator, whose differences remain correct.
Watch out: Floating-point prefix sums lose precision as the total grows, so prefer integers or restart per block. Changing one element invalidates all later entries. If all queries start at the same place, the stored totals are the answers; one that ends between two entries must interpolate.
Seen in Brotli: b3d3723 2015-06-12 The shortest-path parser keeps cumulative literal costs, so the cost of any literal run is one subtraction. • Also seen in Bevy (bevy-042): 81a25bb0c7 2025-01-23 Fills the depth slices of the haze volume in one march per column, so that each pixel later reads the value for its own depth. • Also seen in libjxl (libjxl-004): e9464f4099 2020-08-11 The LZ77 encoder that came with this import (`jxl/enc_ans.cc`) builds `sym_cost` as a running sum of the bit costs of all tokens and compares the difference of two entries with the cost of the copy.
Where it doesn't help: for few or short ranges, such as 64 ranges, or 4,096 of up to 16 values in 65,536: vectorised summing ran at least 1.85x and 3.85-4.17x faster • for a window that slides step by step over a picture: use `kfr-004` (Update a sliding sum incrementally and resynchronise it regularly); updating the sum of the last window gave 4.4-231x, full tables 3.5-215x

### brotli-018 — In a shortest-path search, extend only the few best start points and skip lengths that cannot win
Lens: algorithms · Source: Brotli
Principle: Rather than trying every earlier node as a start, keep a small sorted ring of the most promising ones. For each, compute the shortest edge that could still improve the target from the best known costs, and begin there.
Why it is faster: Work per node drops from all predecessors and lengths to a handful of starts and the useful lengths. The pruning bound is a short loop over costs that are already in cache.
Applies elsewhere: Web / backend: Beam search in autocomplete or spell correction. • Native / systems: Route planning and instruction selection. • Audio / DSP / graphics: Beat tracking, motion paths and trellis quantisation. • Embedded: A fixed beam width gives a fixed worst-case time.
Watch out: Pruning by a beam can lose the true optimum; pruning by a proven lower bound cannot. Keep the two apart when explaining changed results.
Seen in Brotli: b3d3723 2015-06-12 `StartPosQueue` holds 8 starts in a sorted ring, and `ComputeMinimumCopyLength` skips copy lengths that cannot improve on the known node costs. • 11df843 2017-02-06 Moved this search into its own file and stores a distance shortcut per node, so earlier path steps need not be walked repeatedly.

### brotli-021 — Begin each search with the answer of the previous item
Lens: algorithms · Source: Brotli
Principle: When successive items usually have the same best choice, evaluate the previous winner first and use its cost as the bound. Combined with an early exit in the cost function, most other candidates are abandoned quickly.
Why it is faster: A good initial bound makes the early exit effective from the first candidate. If a tie also favours the previous choice, runs of equal choices result, which are cheaper to store.
Applies elsewhere: Web / backend: Geo or range lookups: test the last result's interval first. • Native / systems: Branch-and-bound with a warm start; page or segment lookup caches. • Audio / DSP / graphics: Motion estimation begins with the neighbour's vector. • Embedded: Shortens the typical time of a nearest-codeword search.
Watch out: The worst case is unchanged, and the first candidate is computed twice unless it is skipped. The result on ties now depends on item order.
Seen in Brotli: c66e4e3 2013-10-23 When remapping histograms to clusters, each search starts with the cluster chosen for the previous one, and the cost function accepts a threshold for an early return.
Where it doesn't help: with few candidates, about 4, or when the best choice rarely repeats: it ran at 0.58-1.34x of computing every cost in full

### brotli-022 — Check once whether a selector map is constant, then use a loop that never evaluates the selector
Lens: laziness · Source: Brotli
Principle: If a table chosen per item turns out to be the same for every selector value, find that out when the map is loaded and run a loop with the table fixed.
Why it is faster: The selector computation and the map load disappear from every iteration, together with the dependency on the previous outputs that feed the selector. The test costs one pass over a small map.
Applies elsewhere: Web / backend: If a tenant has no per-row policy, choose the unfiltered query path once. • Native / systems: Test for a uniform dispatch table or a single format before the loop. • Audio / DSP / graphics: Skip per-pixel material selection in tiles that hold one material. • Embedded: Pick the constant-gain filter loop when the whole gain table is equal.
Watch out: Each extra loop is code to maintain. The map must not change while the short loop runs, so repeat the check after every block switch.
Seen in Brotli: fe6e5d1 2015-04-01 Detects a trivial literal context map per metablock and decodes with a context-free loop: "makes it 20% faster when decoding data with trivial context map". • 755b909 2016-05-31 Refined the check to one bit per block type, computed by OR-ing the XOR of each entry with a sample.
Where it doesn't help: when the map is not constant: it changed nothing, 0.97-1.02x

### brotli-023 — Branch around an operation whose operand is almost always zero
Lens: laziness · Source: Brotli · Also: Eigen, OpenBLAS, Vectorscan
Principle: If a field is usually zero bits long, or a step usually has nothing to do, test for that and skip the read, the refill check and the arithmetic. This pays when the test is predictable.
Why it is faster: A correctly predicted branch costs about one cycle. The skipped path contains a refill check, a mask, a shift and an accumulator update that would lengthen the dependency chain.
Applies elsewhere: Web / backend: Avoid calling escape, trim or decode routines when a flag says nothing needs it. • Native / systems: Skip zero-length writes and empty batches before taking a lock. • Audio / DSP / graphics: Skip silent voices and zero-coefficient bands. • Embedded: Avoid peripheral access for an empty descriptor.
Watch out: When zero and non-zero cases mix evenly, the mispredictions cost more than the unconditional work. Measure the share of zeros on real data. After a step that makes an entry zero, store that zero and start the update behind it. When the factor governs a whole inner pass, a test before the pass gains with half zeros: 1.25x to 2.06x from 256 items per pass. A masked load that crosses a cache line costs its time even if all lanes are masked.
Seen in Brotli: 3cd3a10 2015-09-28 "Small speedup of command decoding": the read of insert extra bits is skipped when their count is zero, and the non-zero case is marked unlikely. • Also seen in Eigen (eigen-042): e7c07de549 2012-07-24 Skips rotations for entries that are zero, sets the known values directly and limits the update to the columns that can change. • Also seen in OpenBLAS (openblas-024): 03297ff9f0 2021-05-22 A short path for small symmetric rank-one updates tests each vector item and calls the column update only when it is not zero. • d6d7a6685d 2021-05-27 The same test in the short path for packed symmetric storage. • Also seen in Vectorscan (vectorscan-076): 73bc4440cf 2026-12-12 Skips the load of the history in the 64-byte string filter when there is none. The message says that a load over a line border costs 10 to 20 cycles even with an all-zero mask, and that with short values packed back to back most scans pay this.
Where it doesn't help: when about half of the operands are zero: it ran at 0.31-1.21x of always doing the work • for vector code over blocks of four inputs, about 85% zeros: use `croaring-034` (Decode bitmaps a byte at a time with a table of positions); a jump for each block gave 0.21-1.04x; listing the nonzero blocks first by a table gave 1.20-1.66x • for long lists, about 300,000 items, even with 90% zeros: it ran at 0.74-0.97x of always doing the work

### brotli-025 — Detect regions that cannot benefit and route them around the expensive stage
Lens: laziness · Source: Brotli
Principle: Some embedded data, for example base64 text or already compressed payloads, never yields matches. Find it with a fast marker search and a validity scan, then handle it with the cheapest method. Demand a minimum length, so that detection pays for itself.
Why it is faster: A byte search runs many bytes per cycle, while the avoided match search costs several cache misses per byte. Keeping the region out of the index also leaves room for useful entries.
Applies elsewhere: Web / backend: Do not compress images, video or encrypted payloads again. • Native / systems: Skip indexing of binary columns or minified bundles. • Audio / DSP / graphics: Bypass transient analysis in digital silence. • Embedded: Forward opaque payloads by DMA and parse only the headers.
Watch out: Repeated regions do benefit from the search, so test for whole-region duplicates. A false detection costs quality, and a marker may be cut by a chunk boundary.
Seen in Brotli: 037b70e 2026-07-14 Looks for `;base64,` with a byte search, skips match searching inside such regions and codes them with their own flat block type. • f297c64 2026-09-15 Added a minimum region length and a check for a duplicate of a whole region. • 7b93874 2026-10-20 Fixed the case in which a match covers the marker.

### brotli-028 — Append bookkeeping events to small logs and reconcile them in batches
Lens: amortization · Source: Brotli · Also: Go
Principle: If every operation has to be tracked, for example allocations for later clean-up, append it to a fixed array. When an array fills up, sort both logs, cancel matching pairs and merge the rest into the main list.
Why it is faster: The common operation is one store and one increment. Items that were created and released between two reconciliations never enter the main list, and the sorting cost is spread over many operations.
Applies elsewhere: Web / backend: Write-behind counters and event journals flushed in batches. • Native / systems: Deferred reference counting, LSM trees and remembered sets. • Audio / DSP / graphics: Queue parameter changes and apply them per block. • Embedded: Log events in an interrupt and evaluate them in the main loop.
Watch out: Anyone who reads the main list must reconcile first. If an identifier is reused within one batch, cancelling has to treat equal values as interchangeable, as it does here. If each thread has its own log, flush all logs at the end of a phase, and records must still be valid then.
Seen in Brotli: 3ccbf05 2016-06-13 The C encoder's memory manager logs up to 64 new and 64 released pointers; a full log triggers sorting, cancelling of equal pairs and a merge into the permanent list. • Also seen in Go (golang-048): e9079a69f3 2017-10-26 Adds a buffer per processor for the pointers that the collector has to hear about; the slow path runs only when it is full. The message estimates that the average cost falls by roughly a factor of 4. The code was not yet active in this commit. • 7e343134d3 2017-10-26 Makes the compiler use it; the benchmark for one such store goes from 73.5 to 19.2 ns on amd64, the only processor with the buffer at that time. • 21d82e6ac8 2022-11-01 Reserves room for several records with one call when several pointers are written in a row.
Where it doesn't help: with few live entries, about 32: searching the list ran 1.12-1.18x faster • for logs of only 64 events: a hash set ran 1.2-5.4x faster

### brotli-032 — Use the previous block's model for the next block instead of building one first
Lens: caching · Source: Brotli · Also: Bevy
Principle: When neighbouring blocks have similar statistics, process a block with the model derived from the block before it while collecting counts for the next. For very small blocks use a fixed built-in model.
Why it is faster: One pass over the data replaces two, so there is no separate counting scan and no buffering of intermediate symbols. The model fits a little worse, which costs some density but no correctness.
Applies elsewhere: Web / backend: Compress a stream of similar JSON messages with statistics from earlier ones. • Native / systems: Join-order or cardinality estimates taken from the last run of a query. • Audio / DSP / graphics: Rate control that predicts the present frame from the previous one. • Embedded: Halves the passes over data in external memory.
Watch out: After a sudden change one block is coded badly. The model must be able to represent every symbol, including those absent from the previous block. If the guess only tunes speed, the output stays identical; if it limits the output size, keep a safe path for overflow.
Seen in Brotli: 1bf1b0a 2016-01-08 Quality 1 uses fixed prefix codes when a block has at most 128 commands, and stores common run patterns as ready-made bits. • 417107b 2016-01-11 The one-pass mode codes commands with the code built from the previous block and takes the literal code from a sample. If two neighbouring blocks are alike, it extends the earlier one by patching its stored length. • Also seen in Bevy (bevy-011): b16cea5476 2026-02-17 Chooses the size and far plane of light clusters from the results of the previous frame. The message reports a 28% speedup of the assignment and states that a frame can be less efficient but not wrong.
Where it doesn't help: when the statistics change along the data: use `libjxl-112` (Give every independent part its own statistics); output grew by up to 51%; on a changing picture a code for each part needed 4.44-4.45 bits per sample, the code of the rows before 5.67-6.83 • for small blocks, about 1 KB: it gained only 1.07-1.12x

### brotli-033 — Cache the result of accessors that return a fresh copy on each call
Lens: caching · Source: Brotli
Principle: Some language features look like field reads but clone an array every time, such as listing the values of an enum. Store the result once in a private constant.
Why it is faster: The call allocates and copies on every use and creates garbage in the hot path. The cached array is a plain load, and the runtime can treat its length as constant.
Applies elsewhere: Web / backend: Cache parsed regular expressions, formatters and `Object.keys` of constant objects. • Native / systems: Avoid repeated queries for constant system properties such as page size. • Audio / DSP / graphics: Resolve parameter lists and uniform locations at load time. • Embedded: Read identification registers once at boot.
Watch out: The cached array is mutable in many languages, so never hand it out. If the underlying set can change, the cache needs invalidation.
Seen in Brotli: a657d99 2017-03-22 Earlier replaced enums by integers inside the Java decoder. • 2ce0feb 2023-01-22 Caches the array returned by an enum's `values()` in the Java code.

### brotli-035 — Count upward normally and reverse the bits at the end, rather than incrementing a reversed number
Lens: lookup-tables · Source: Brotli
Principle: Bit-reversed order can be produced by an ordinary counter followed by a bit reversal from a byte table or a CPU instruction. This removes the carry loop of a reversed increment.
Why it is faster: The reversed increment loops once per carried bit, so its branch is hard to predict. An addition and one load, or one instruction where the CPU can reverse bits, take constant time.
Applies elsewhere: Web / backend: Low-discrepancy sampling of shards or keys. • Native / systems: Buddy allocators, radix structures and canonical code builders. • Audio / DSP / graphics: FFT reordering and van der Corput sequences for dithering. • Embedded: Use the core's bit-reverse instruction or addressing mode when it exists.
Watch out: Keys wider than the table need several lookups joined by shifts. Compare that with the instruction before adding a table to a small data cache.
Seen in Brotli: 85fede2 2015-10-02 "Avoid loop in GetNextKey": the canonical key is advanced by a step and mirrored through a 256-entry table or the ARM `RBIT` instruction. • 3b9d4a2 2016-10-27 Enabled the bit-reverse instruction for 64-bit ARM as well.
Where it doesn't help: if the compiler offers a bit-reverse function: that ran 1.5-4.1x faster, except for 256 values in a baseline build • for few codes, 19 or 288: it gained only 1.04-1.69x over a reversed counter

### brotli-036 — Replace a table over two keys by two small tables whose entries are OR-ed
Lens: lookup-tables · Source: Brotli
Principle: If a function of two bytes can be written as bits from the first combined with bits from the second, store one 256-entry table for each and combine them. Several modes can use the same code with different table pairs.
Why it is faster: Two 256-byte tables stay in L1, whereas a 64 KB product table does not. A single expression serves all modes, so the mode switch inside the loop goes away.
Applies elsewhere: Web / backend: Character-pair classification in tokenisers and validators. • Native / systems: Permission or flag lookups on two enums. • Audio / DSP / graphics: Pixel packing: one table for each channel, OR-ed into the output word. • Embedded: Two 256-byte flash tables fit where a 64 KB one cannot.
Watch out: The split exists only when the two contributions do not interact. Prove it by checking all pairs when the tables are generated.
Seen in Brotli: 94cd708 2015-08-10 The decoder computes the literal context as `context_lookup1[p1] | context_lookup2[p2]` for every mode, with the pair of pointers set at the block switch.
Where it doesn't help: when the lookups do not depend on each other: the full table ran 1.03-1.27x faster • for dimming 16-bit pixels, if a full table is ready, in a baseline build: use `snes9x-131` (Whole-value lookup tables for awkward per-channel ops); one table of 65,536 pixels gave 2.2-2.4x, tables for each channel 1.4x • for dimming 16-bit pixels in a native build: computing the channels in lanes ran about 3.33x faster

### brotli-043 — Test once whether a ring copy wraps, and run a loop without masks when it does not
Lens: branching-fast-paths · Source: Brotli
Principle: Before copying inside a ring buffer, compare both end positions with the ring size. If neither range crosses the end, use plain increasing indices held in locals.
Why it is faster: The mask per byte and the wrap test vanish for nearly all copies, and a managed runtime can then remove bounds checks or use a block move. The up-front test costs two compares.
Applies elsewhere: Web / backend: Queue and log-tail reads from a circular buffer: one or two contiguous slices. • Native / systems: Socket ring buffers and lock-free queues. • Audio / DSP / graphics: Delay lines: split the block at the wrap point and vectorise each part. • Embedded: Program one DMA transfer if the block does not wrap, two if it does.
Watch out: The non-wrapping copy may still overlap itself when the distance is short, so a bulk move is legal only if the distance is at least the length.
Seen in Brotli: 21c118b 2017-04-05 Earlier Java pass: keeps the position in range so most accesses need no mask, and copies uncompressed runs in bulk. • 4363f2d 2017-05-07 Java decoder: with the non-wrapping path, the "geo corpus decodes ~5% faster, fetchlogs corpus decodes ~25% faster". • 0a84e9b 2017-05-07 Carried the same change to the C# port.
Where it doesn't help: for very short copies, about 6 bytes: it gained only 1.04-1.24x • for long copies, about 600 bytes: copying the straight runs as blocks was up to 9x faster • for weighted sums over long windows: use `skia-123` (Write a ring buffer twice so windows are contiguous); writing every sample twice, so that no window wraps, ran at 0.84-22.5x of one test for each window

### brotli-051 — Move the logarithm of the total out of the sum and take the others from a table
Lens: cpu-microopt · Source: Brotli
Principle: The sum of `-c * log2(c / total)` equals `total * log2(total)` minus the sum of `c * log2(c)`. The division vanishes, the total needs one logarithm, and small integer counts can use a table.
Why it is faster: Each term drops from a division plus a library logarithm to one load and a multiply-add. Counts are mostly small, so a 256-entry table answers nearly all of them.
Applies elsewhere: Web / backend: Information-gain scoring in feature selection and log analysis. • Native / systems: Decision-tree training and compression cost models. • Audio / DSP / graphics: Rate estimates for quantiser decisions. • Embedded: Use a fixed-point log table, which needs no floating-point library.
Watch out: Subtracting two large sums loses some low-order precision, so results differ in the last digits. That can flip exact ties in comparisons.
Seen in Brotli: c66e4e3 2013-10-23 Imported a `FastLog2` with a table for small integers. • ca3a7a9 2015-03-30 Used it in the bit-entropy function. • 667f70a 2015-06-12 Computes the logarithm of the total once when estimating the cost of a histogram.
Where it doesn't help: when most counts are empty or above the table size, in a baseline build: it gained only 1.00-1.16x • for chances stored as floats, where no table of counts fits: use `astcenc-050` (Multiply probabilities and take one logarithm); one logarithm of the product, read from the float's bits, gave 2.46-8.62x over a library logarithm for each

### brotli-052 — Express heuristic scores as scaled integers
Lens: cpu-microopt · Source: Brotli
Principle: If a score is a weighted sum of small integers, multiply the weights by a common factor and compute in integers. A heuristic does not need more precision than its tuned constants have.
Why it is faster: Integer add, multiply and compare have short latency and avoid conversions between register files. On CPUs with weak or no floating-point units the difference is large.
Applies elsewhere: Web / backend: Ranking by fixed weights in hot request paths; it also makes the order reproducible. • Native / systems: Cost functions in allocators, schedulers and register allocation. • Audio / DSP / graphics: Decision thresholds in encoders and voice stealing. • Embedded: Removes soft-float calls on cores without a floating-point unit.
Watch out: Check the largest possible product against the integer width, and let intermediate penalties go negative only in a signed type. Results change slightly wherever the rounding differed.
Seen in Brotli: 2048189 2016-07-26 Introduced integer scores in the encoder; the message says this "may improve performance if FPU is slow".
Where it doesn't help: for a small number of candidates, about 8: it tied with floats, 0.97-1.03x

### brotli-054 — Fold key masking into the hash multiplier and fix the shift at compile time
Lens: cpu-microopt · Source: Brotli
Principle: A multiplicative hash of the low `k` bytes of a word does not need them isolated first. Shift the multiplier left by the unused bits once; the product then ignores the upper key bytes because they overflow away.
Why it is faster: Two or three operations per hash become one multiplication and one constant shift. In a matcher the hash runs for every input position, so a saved instruction counts.
Applies elsewhere: Web / backend: Hash short fixed-length keys such as country or currency codes from one load. • Native / systems: Hash tables keyed by packed structs with unused upper bits. • Audio / DSP / graphics: Tile-coordinate hashing in sparse grids. • Embedded: One multiply is often cheaper than a mask constant from the literal pool.
Watch out: It relies on wrap-around at the word size and on little-endian loads. The table gets different hash values than with masking on the original multiplier, so the switch must be made everywhere at once.
Seen in Brotli: 6511d6b 2015-08-28 The fast hashers use the form with a separate shift for their 5-byte hash. • 0a63f99 2016-09-21 Quality 0 and 1 use hashes with shifts fixed at compile time, one compiled variant per table size. • 779a49b 2023-07-20 Earlier replaced a run-time hash mask by a constant. • 117b68b 2023-08-02 "speedup encoder on q5-9 / 1MB+ files": the multiplier is shifted by `64 - 5 * 8` at start and the result shift became the constant 49.
Where it doesn't help: if the key length and table size are constants at compile time: it tied, 0.96-1.03x, because the compiler folds the masks itself; against values known only at run time it gained 1.09-1.16x

### brotli-056 — Compute derivable tables at start-up or on first use instead of shipping them
Lens: compiler-build · Source: Brotli
Principle: If a large constant table can be produced by a few lines of code, leave it zero-initialised in the binary and fill it once. Offer build-time choices: stored, filled at load, or filled on first use behind a once-guard.
Why it is faster: The binary and its download shrink, and pages that are never used are never read from disk. The table costs some microseconds at start in return.
Applies elsewhere: Web / backend: Generate lookup tables in the bundle's init code when that is shorter than the literal. • Native / systems: Libraries that are linked by many small programs. • Audio / DSP / graphics: Sine and window tables built from a recurrence. • Embedded: The choice reverses here: flash is cheaper than RAM, so keep constant tables in flash.
Watch out: Lazy filling needs a thread-safe guard whose check costs something on each use. Written pages are private to each process, whereas constant data is shared.
Seen in Brotli: bf6231d 2025-08-05 Introduced static initialisation modes: none, early and lazy. • 29e040b 2025-08-06 "Use static init to reduce encoder library size". • 20ed137 2025-09-04 Applied it to the decoder, whose command lookup table is computed instead of stored.

### brotli-067 — Split analysis from output with a compact buffer of packed decisions
Lens: memory-layout · Source: Brotli · Also: libjxl
Principle: Let a first pass write each decision as one word that holds code and argument, with raw items in a separate array. Then build statistics and write the output in a second loop over these buffers.
Why it is faster: The first loop keeps only the search state in registers and cache, the second only the output state. Both are short and predictable, and exact statistics become available before output starts.
Applies elsewhere: Web / backend: Parse into flat typed arrays and render from these. • Native / systems: Lexer and emitter stages in assemblers or query engines. • Audio / DSP / graphics: Command lists: cull and sort first, submit in a tight loop. • Embedded: One word per event suits a queue between interrupt and main loop.
Watch out: The buffer must be sized for the worst number of decisions, and blocks should be small enough to keep it in L2. The extra field must fit in its bits.
Seen in Brotli: 417107b 2016-01-11 The two-pass mode stores each command as `code | extra << 8` in 32 bits and literals in their own byte buffer, then builds exact codes and writes the block. • Also seen in libjxl (libjxl-111): e051c78199 2023-02-23 The sequential path of the jpegli encoder gathers tokens and then builds the histograms from them: 30.876 to 37.062 MP/s with the same file size in the message. • ac850cf961 2023-06-02 Extended this to progressive files. The message says 50% faster with 50% more memory. jpegli left the repository in 852c44e806.
Where it doesn't help: in a build without newer vector instructions, if the decisions already lie in one flat array of two-word records: the flat array ran 1.43-1.56x faster; counting already in the first loop gained 1.04-1.25x

### brotli-068 — Lay out a cost table so that the inner loop walks along memory
Lens: memory-layout · Source: Brotli
Principle: If for each input symbol every model is evaluated, store the costs of one symbol for all models next to each other: `cost[symbol * models + model]` rather than one table per model.
Why it is faster: The inner loop reads one or two consecutive cache lines and can be vectorised. The untransposed layout touches one line per model for every symbol.
Applies elsewhere: Web / backend: Score one item against many users with item-major matrices. • Native / systems: Viterbi decoders, classifiers and automata that advance many states per symbol. • Audio / DSP / graphics: Evaluate all codebook entries for one vector component at a time. • Embedded: Row order also matters for burst reads from external memory.
Watch out: Building the transposed table costs a pass, so the input must be long enough. If only a few models are active, the wide rows waste cache.
Seen in Brotli: c66e4e3 2013-10-23 The block splitter's `insert_cost` table is indexed by symbol first and histogram second.
Where it doesn't help: with only 2 models: one pass over the input for each model was about 2x faster • with only 500 input symbols: it ran at 0.76-1.20x of one table per model

### brotli-069 — Keep only what the backward pass of a dynamic program needs
Lens: memory-layout · Source: Brotli
Principle: The forward pass often needs full costs for just the current row. For the path keep one bit per cell, such as "a switch would have been cheaper here", plus the best state per step, and recompute other fields while walking back.
Why it is faster: Memory drops from a word per cell to a bit per cell, so the table stays in cache and allocation shrinks. Packed nodes help a program with one node per input byte in the same way.
Applies elsewhere: Web / backend: Diff and alignment algorithms on long texts. • Native / systems: Viterbi decoding and register allocation. • Audio / DSP / graphics: Seam carving, beat tracking and time warping. • Embedded: Bit-per-state survivor memory is standard in small radio receivers.
Watch out: One bit is enough only if every switch comes from the same predecessor, the best state of that step. More general transitions need more bits.
Seen in Brotli: c66e4e3 2013-10-23 The import runs this splitter with a cap on the cost above the best state, which makes one signal per cell sufficient. • b820c39 2016-03-15 "Reduce memory usage of brotli encoder at quality 10 and 11": the block splitter stores a switch-signal bitmap, and parse nodes are packed into 16 bytes with length and distance fields sharing words.
Where it doesn't help: with 64 states per step: it ran at only 0.82-1.34x of storing one full word per cell

### brotli-072 — Collect output of unknown size in a list of growing blocks and join once
Lens: allocation · Source: Brotli · Also: Go, V8, .NET, CPython
Principle: Instead of enlarging one buffer and copying its contents each time, allocate a further block when the current one is full, with increasing sizes. At the end, allocate the exact result and copy each block once.
Why it is faster: Every byte is copied at most once more, whereas resizing copies old data repeatedly and touches new pages. If a single block was enough, it can be handed over with no copy.
Applies elsewhere: Web / backend: Collect chunks in an array and call `Buffer.concat` once. • Native / systems: Arena-backed string builders and serializers; write the list with vectored I/O. • Audio / DSP / graphics: Record audio of unknown length into fixed-size segments. • Embedded: Chained packet buffers avoid large contiguous allocations.
Watch out: During the final join both the blocks and the result exist. If the consumer accepts a list of parts, skip the join. Access by index needs a block lookup.
Seen in Brotli: c8df4b3 2022-12-29 The Python output buffer became a list of blocks growing from 32 KB up to 256 MB, with a fast path for a single block, which avoids the copying of repeated resizes. • Also seen in Go (golang-152): 481c6df7b9 2025-11-20 Reads into a list of buffers, the first of 512 bytes, the next of 256 and each further one half as large again, and copies them into a result of the exact size. The geometric mean over many input sizes goes from 132.2 to 66.32 µs, with 49.70% fewer bytes allocated. Inputs that end within the first buffer are returned without a copy. • Also seen in V8 (v8-159): 8148f972e8 2012-10-19 The JSON writer allocates text pieces that grow exponentially, which creates less work for the garbage collector. • 2e977cf48d 2025-02-12 The newer fast JSON writer does the same with its buffer segments, up to 32 kB, the largest size of its memory manager. • Also seen in .NET (dotnet-197): f44d62ca7d 2024-01-08 Replaced three older array builders of the query library by one that uses a small stack segment and pooled further segments. The message notes that it handles several sources being concatenated less well than the code before. • 3922062977 2024-07-16 Used it for lists where the operator does not know its result size. • b76e25fa54 2016-09-28 Had introduced segments for unknown sizes in this library earlier. • Also seen in CPython (cpython-136): f9bedb630e 2021-04-28 Three modules for compression share such a list of blocks, whose sizes grow in steps from 32 KiB to 256 MiB; often 5 to 20 % faster because of less copying. • d301587369 2025-10-15 In another place, the change went in the opposite direction: a list of byte objects per read became one growing buffer, and the message gives 4 times. Many small objects cost more there than the enlarging.
Where it doesn't help: when the size or an upper limit of it is known beforehand, for example from a header: use `h2o-046` (Size buffers from what you already know: per-use defaults, declared lengths, last capacity); taking the room at once gave 1.11-1.58x over a doubled buffer, joined blocks 0.59-1.07x • for about a million items that must end up in one contiguous array: an ordinary growing array was faster; over all sizes the blocks ran at 0.73-1.36x of it

### brotli-079 — Parse optimistically and restore a small checkpoint when the input runs out
Lens: io · Source: Brotli
Principle: Save the few variables that describe the reader position before a multi-part item. Parse without partial-progress states; if data is missing, restore the checkpoint, report "need more", and repeat the item on the next call.
Why it is faster: There is no resumable state for every field, so the parser has fewer branches and less stored state. Repeated work is limited to one item per input chunk, provided items are short.
Applies elsewhere: Web / backend: Protocol parsers over sockets: retry a frame header when more bytes arrive. • Native / systems: Log or replication readers at the tail of a growing file. • Audio / DSP / graphics: Demuxers that wait for a complete packet header. • Embedded: Peek in the UART ring and consume only complete messages.
Watch out: With large items and tiny chunks the retries become quadratic, so long payloads need real progress tracking. Nothing visible may be written before the item is complete.
Seen in Brotli: c0ba6d6 2015-11-06 The streaming decoder saves and restores the bit-reader state around multi-part reads in its safe paths. • 4b2b2d4 2019-04-12 The slow 32-bit read keeps such a "memento" and restores it when bits are missing.
Where it doesn't help: when the input arrives in chunks of one byte: a decoder that keeps its partial progress ran 2.44-3.23x faster • for chunks of 32 bytes and records of up to 20 bytes: a decoder that keeps its partial progress ran 1.06-1.16x faster • for units of 1 byte in pieces of 256 bytes or more: use `jpegturbo-001` (Run an unchecked decoder while plenty of input remains and redo rare failures in the careful one); saving the state only near the end of the input gave 3.65-6.43x over a copy before each unit, this 1-2.87x

### brotli-081 — Keep the next unread bit at bit zero of the accumulator
Lens: compression · Source: Brotli
Principle: Consume bits by shifting the accumulator down rather than advancing a separate bit offset that every peek must apply. Only the refill then needs a variable shift by the count of valid bits.
Why it is faster: Peeking, the most frequent operation, becomes a plain mask or a direct table index with no shift. Several peeks between refills each save an instruction on the critical path from one symbol to the next.
Applies elsewhere: Web / backend: Applies to any bit-packed column or bitmap reader written in managed code. • Native / systems: Use it in packet-field extractors and bitset iterators. • Audio / DSP / graphics: Entropy-coded audio and image streams that read bits lowest first. • Embedded: Cores without a barrel shifter gain more, as each variable shift costs time per bit.
Watch out: Consuming now writes the accumulator, so code that peeks far more often than it consumes gains less. Both snippets need 8 bytes at the start and 4 spare bytes behind the data.
Seen in Brotli: e252f1f 2023-05-04 Changed the decoder's accumulator to hold the next bits at bit 0 and count valid bits; the message gives a "0.5-2.9%" decoder speedup.
Where it doesn't help: when the widths of the fields are known beforehand: a single bit index that moves on was up to 2.7x faster • in table-driven decoding, where each width depends on the data: it gained only 1.06-1.13x over a moving offset

### brotli-082 — Append bit fields with one shifted word store at the current byte
Lens: compression · Source: Brotli
Principle: Merge the value, shifted by the bit offset, with the current partial byte and store a whole 64-bit word there. Later bytes are overwritten with zeros, which is just what the next append needs.
Why it is faster: The byte loop with its data-dependent trip count becomes a fixed sequence of load, shift, OR and store with no branches.
Applies elsewhere: Web / backend: Binary telemetry encoders can collect several small fields in one word first. • Native / systems: Bit-packed indexes and compressed bitmaps. • Audio / DSP / graphics: Residual writers in audio and image encoders. • Embedded: Use a 32-bit store and 25-bit fields on 32-bit cores.
Watch out: The store wipes up to seven bytes behind the data, so nothing valid may follow, and slack is required. Bits above the declared width in the value would corrupt later fields.
Seen in Brotli: c66e4e3 2013-10-23 `WriteBits` of the first encoder writes up to 56 bits in one go this way. • 417107b 2016-01-11 The fast modes write whole code headers and length runs through the same routine as precomputed bit patterns.
Where it doesn't help: when many fields are written in one loop: use `x264-094` (Accumulate coder output and flush whole bytes); an accumulator held in registers was 1.9-2.8x faster; this won, 1.03-1.14x, only with the writer state in memory between calls • for groups of several short fields: use `astcenc-095` (Merge the fields of a group and write them at once); merging the fields before writing gave 1.11-1.48x over a writer call for each field, this 0.57-0.79x
