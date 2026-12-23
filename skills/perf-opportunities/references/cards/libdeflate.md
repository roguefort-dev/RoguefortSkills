# libdeflate — technique cards (42)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### libdeflate-NNN " libdeflate.md

### libdeflate-001 — Start each block from the previous solution, weighted by similarity
Lens: algorithms · Source: libdeflate
Principle: Begin an iterative optimisation with a mix of the last block's final model and a default model. Choose the weights from a cheap measure of how much the data changed. Use the default alone after a large change.
Why it is faster: Neighbouring blocks usually resemble each other, so the old model is a far better first guess than a generic one, and fewer passes are needed. Blending keeps one odd block from steering the next into a poor local optimum. The similarity measure reuses statistics that exist already.
Applies elsewhere: Web / backend: Reusing the last query plan or autoscaler state as a starting point. • Native / systems: Incremental solvers, physics engines, JIT profile data. • Audio / DSP / graphics: Predicting encoder parameters from the previous frame; pitch tracking. • Embedded: Starting a sensor search near the last known value.
Watch out: Results now depend on earlier blocks, which makes output harder to reproduce for a single block. Reset the state where independent processing is required.
Seen in libdeflate: 3dca7de4bd 2021-12-31 Weighted the previous costs and the default costs by how different the blocks are, and derived the defaults from precomputed tables for a few match frequencies. • bf3e032f71 2021-12-31 Made sure the model carried over comes from the last pass, not from the one before it. • 9f016c88c1 2023-01-01 Used the defaults alone when the data has changed a lot.

### libdeflate-004 — Counting-sort the small keys and compare-sort only the large ones
Lens: algorithms · Source: libdeflate
Principle: If most keys are small and a few are huge, use one counter per small value and let the last bucket catch everything else. Then sort only that last bucket with a comparison sort. Pack key and payload in one word so that moves are single copies.
Why it is faster: Counting sort is linear and has no data-dependent branches, but needs a counter for each key value. The overflow bucket keeps the counter array as small as the item count. The comparison sort sees only a handful of items.
Applies elsewhere: Web / backend: Sorting by small counts such as votes, retries or priorities with rare outliers. • Native / systems: Bucketed priority queues, scheduling by short deadlines. • Audio / DSP / graphics: Depth or layer sorting with a few far objects. • Embedded: Sorting small tables in linear time with little code.
Watch out: If most keys land in the last bucket it falls back to the comparison sort plus overhead. Check that key and payload fit in one word. Measured for this catalogue on a Ryzen 9 7900X: when every key was large it ran at 0.67x to 0.86x of the comparison sort; radix sort was 1.6x to 2.6x faster than that sort from 288 items.
Seen in libdeflate: 6a982b7ac7 2014-12-27 The first import (deflate_compress.c) sorted symbols by frequency this way, with a heap sort for the last bucket and the symbol packed in the low 10 bits. Its comment records that a radix sort was no faster and a tuned quicksort only marginally faster than the heap sort.

### libdeflate-005 — Compute tree depths with one reverse array scan and limit them on the way
Lens: algorithms · Source: libdeflate
Principle: If every parent sits at a higher index than its children, scan the array backwards: each parent's depth is ready before it is needed. Keep only the number of leaves per depth. When a node would be too deep, attach it at the deepest level that still has a free leaf.
Why it is faster: No recursion, stack or child pointers are needed, and the scan is sequential. Limiting during the scan avoids a separate repair phase or an optimal algorithm that costs much more. The result is slightly suboptimal when the limit is hit and exact otherwise.
Applies elsewhere: Web / backend: Depths or subtree totals for trees stored in topological order. • Native / systems: Flattened syntax trees, scene graphs, file trees. • Audio / DSP / graphics: Transform hierarchies updated in one linear pass. • Embedded: No recursion, so stack use is constant.
Watch out: It needs the parent-after-child order. At the limit the result is valid but not optimal, so use an exact method if the last fraction of a percent matters.
Seen in libdeflate: 6a982b7ac7 2014-12-27 The first import (deflate_compress.c) computed the number of codes of each length in one reverse pass, with this simple rule for the maximum length.

### libdeflate-007 — Skip the prefix already known to match during an ordered search
Lens: algorithms · Source: libdeflate
Principle: In a search over sorted strings, remember how many characters the key shares with the nearest smaller and nearest larger entries seen so far. Everything between them shares at least the smaller of the two counts. Start the next comparison there.
Why it is faster: Long common prefixes make each comparison expensive, and a plain search repeats that work at every level. The bound turns repeated scans into a small amount of extra bookkeeping. It holds for binary search and for binary search trees.
Applies elsewhere: Web / backend: Binary search over sorted URLs, paths or composite keys. • Native / systems: B-tree pages, suffix arrays, sorted string tables. • Audio / DSP / graphics: Lookup in sorted preset or sample names. • Embedded: Searching string tables in slow external flash.
Watch out: The entries must be in true lexicographic order. When keys differ in the first character anyway, the bookkeeping gains nothing. Measured for this catalogue on a Ryzen 9 7900X: on random keys it ran at 0.62x to 1.07x; comparing whole words from the start was 1.02x to 3.1x faster than this with shared prefixes.
Seen in libdeflate: 6a982b7ac7 2014-12-27 The first import (bt_matchfinder.h): the binary tree match finder tracks the best common length on both sides and restarts each comparison at the smaller one, while it rebuilds the tree around the new position.

### libdeflate-009 — Sample the first few kilobytes to choose parameters
Lens: algorithms · Source: libdeflate
Principle: Look at a short prefix of the input, compute one simple statistic and map it to a tuning parameter through a small table. Correct the choice later with statistics that the main loop collects anyway.
Why it is faster: One pass over 4 KiB is negligible for large inputs, yet it picks a setting that suits the data from the start. Marking which byte values occur needs one store per byte and no branch. The later correction covers inputs whose beginning is not typical.
Applies elsewhere: Web / backend: Detect whether a payload is already compressed before compressing it. • Native / systems: Choose sort or join strategy from a sample of keys. • Audio / DSP / graphics: Estimate the noise floor or content type before choosing a coding mode. • Embedded: Auto-ranging a sensor from the first few readings.
Watch out: Headers often differ from the body. Refresh the decision regularly, and make sure a wrong first guess costs only efficiency, never correctness.
Seen in libdeflate: 69a7ca07fd 2021-12-31 Raised the minimum match length for data with few distinct byte values, such as DNA sequences, from a 4 KiB sample and later from the running counts. The search depth caps the value. • 074ef7db98 2022-01-04 Computed the value for each block in the slowest mode, to classify its statistics better. • 5c4cbdacaf 2023-07-22 Skipped the adjustment for inputs below 512 bytes, where another block type is likely to win.

### libdeflate-010 — Map effort levels to different algorithms, not only different limits
Lens: algorithms · Source: libdeflate · Also: Brotli
Principle: An algorithm has a useful range. Beyond it, more depth gives little, and a simpler method with larger limits, or a stronger method with smaller ones, is the better deal. Measure the trade-off curve and place each level on its best algorithm.
Why it is faster: Turning up one parameter runs into diminishing returns. Switching the method changes the cost structure: a low level can drop chains entirely, and a high level can afford several optimisation passes.
Applies elsewhere: Web / backend: Search quality tiers, image resizing presets, report precision settings. • Native / systems: Sort, join and allocation strategies chosen by size. • Audio / DSP / graphics: Resampler or reverb quality settings with different structures. • Embedded: Select a method per power mode.
Watch out: Every algorithm needs tests and maintenance. Check that the levels stay ordered: a higher level must not be both slower and worse on typical data. When a size hint takes part in the choice, a wrong hint may cost only speed, never correctness.
Seen in libdeflate: 1b3eaf2f13 2021-12-31 Added the two-step look-ahead variant. • f7d3a70d4c 2021-12-31 Moved levels 8 and 9 from the iterative method to the two-step variant with deep limits. • 5e9226fff8 2022-01-01 Gave level 1 its own compressor with a simple bucket table and no block splitting. • Also seen in Brotli (brotli-019): b4f39bf 2014-10-28 Uses smaller effort settings below quality 9 and compile-time switches for the cost model and the dictionary. • 7cde616 2015-05-07 Gives each quality level its own hasher type and skips optimisation stages for quality 4 and below. • 2048189 2016-07-26 Uses the forgetful-chain hasher for qualities 5 to 9 with small windows and collects the thresholds in one header. • c94c6f8 2018-10-02 The tool selects the smallest sufficient window for each file.

### libdeflate-012 — Offer a whole-buffer interface with a size bound instead of a stream
Lens: algorithms · Source: libdeflate
Principle: If callers hold the complete input in memory, process it in one call. Provide a function for the maximum output size, so they can allocate once. Report the actual size, and check claimed sizes for plausibility.
Why it is faster: A streaming interface must be able to stop and resume at any byte, so state is saved and buffers are copied between calls. With complete buffers the window is the output itself, checks can be grouped, and no internal copy is needed.
Applies elsewhere: Web / backend: Handle request bodies of bounded size as one buffer instead of piping them. • Native / systems: Block-based storage formats, image chunks, packets. • Audio / DSP / graphics: Offline rendering with complete clips in memory. • Embedded: Fixed frames processed in place, without a stream state machine.
Watch out: It is unsuitable for data larger than memory or for low-latency streams. Never allocate from an untrusted length field without a limit.
Seen in libdeflate: 6a982b7ac7 2014-12-27 The first import (libdeflate.h) already offered only whole-buffer functions. • e43a7171de 2016-01-23 Added functions that return the maximum compressed size. • 7be1effacc 2016-01-23 Let the decompressor report the actual size when the caller knows only an upper limit. • 572e4c5db0 2022-01-14 Limited the allocation derived from a stored length to 1032 times the compressed size, the largest possible expansion.

### libdeflate-013 — End an iterative refinement when its input repeats
Lens: laziness · Source: libdeflate
Principle: If each pass depends only on a model derived from the previous result, an unchanged model means the next pass gives the same result. Compare the new model with the old one and stop. The comparison must cover everything the pass reads.
Why it is faster: The usual test, "did the result improve", needs one more full pass to notice that nothing changed. A memory compare of a small model costs next to nothing compared with a pass. The output is identical, because only repeats are skipped.
Applies elsewhere: Web / backend: Layout, constraint or dataflow passes that rerun until stable. • Native / systems: Compiler optimisation loops, k-means, PageRank-style iterations. • Audio / DSP / graphics: Parameter smoothing: skip coefficient updates once the target is reached. • Embedded: Control loops that can sleep while inputs and outputs are unchanged.
Watch out: Padding and unused entries must be initialised or the comparison fails at random. It detects a fixed point only, not a cycle between two states.
Seen in libdeflate: b4c2673322 2026-10-25 Compared the updated cost model with the one just used. Between 7 and 14% of all passes at level 12 had been repeats. Speed rose by 2.0% at level 11 and 7.2% at level 12 on Zen 5, and by 1.9 and 6.6% on an M4. • 89d90e7878 2026-10-30 Tested the pass counter first, so the comparison is skipped when no pass is left anyway. • d481967251 2026-10-30 Cleared the never-used model entries once at allocation instead of per block, since a whole-memory compare needs them to be defined.

### libdeflate-014 — Stop optimising when a pass gains less than it is worth
Lens: laziness · Source: libdeflate · Also: astc-encoder
Principle: Set a maximum number of passes and a minimum gain per pass. End the loop when the gain is below the threshold, and keep the settings that gave the best result so far. This lets the maximum be raised for difficult inputs.
Why it is faster: Most inputs settle after a few passes, while a fixed count is wasteful for easy ones and too low for hard ones. A cheap exact measure of the result moves the effort to where it pays.
Applies elsewhere: Web / backend: Anytime algorithms in request handlers with a quality target. • Native / systems: Query plan search, bin packing, register allocation heuristics. • Audio / DSP / graphics: Iterative solvers and encoder rate control. • Embedded: Calibration routines with an accuracy limit and a time limit.
Watch out: Progress can stall for one pass and continue afterwards. Choose the threshold on real data, and use an exact cost, since an estimated one can stop too early. It also works across families of rising cost: compare the best of the last two families before trying the next, costlier one.
Seen in libdeflate: 7380364b4e 2023-01-01 Added an exact cost calculation and a minimum improvement, set per level. • 470a681d05 2023-01-01 Went back to an earlier solution when the last pass was worse by at least a set number of bits. • ec03d361f2 2023-01-01 Raised the pass limits at levels 11 and 12 to 4 and 10, which the early stop made affordable. • Also seen in astc-encoder (astcenc-002): c81eef8982 2021-04-20 Skips blocks with three partitions and two planes, and blocks with four partitions, when the best three-partition error is worse than the best two-partition error times a preset factor. The same kind of test was already there for two against one. The factor is 1.0 for the fastest preset and 10 for exhaustive. • f7ed26ee6c 2022-10-27 Tightens the factors, for example from 2.5 to 1.2 for one of the thorough settings. The message states a minor effect on image quality.

### libdeflate-016 — Skip rebuilding derived tables that are already loaded
Lens: caching · Source: libdeflate
Principle: If a mode uses fixed tables, build them the first time and set a flag. Clear the flag only when something else overwrites the storage. Repeated uses of the same mode then cost one test.
Why it is faster: Building the tables is far more work than decoding a tiny block. An input of many tiny blocks turns that into the dominant cost, and an attacker can choose such input. The flag bounds the cost of each block by its size instead of by the table size.
Applies elsewhere: Web / backend: Compiled templates, prepared statements, locale tables: keep the last one and compare before rebuilding. • Native / systems: GPU or driver state: do not re-upload what is already bound. • Audio / DSP / graphics: Filter coefficients: recompute only when a parameter really changed. • Embedded: Peripheral reconfiguration: skip it when the mode register already matches.
Watch out: Every path that overwrites the shared storage must clear the flag, including error exits. A stale flag decodes with the wrong tables.
Seen in libdeflate: 569f738807 2016-01-30 In the compressor of that time, built the fixed codes only when the first short block needed them. • 57cab078f1 2018-12-23 Skipped the rebuild when the fixed tables were still loaded. The worst case improved about 14 times: a stream of empty fixed blocks went from 0.36 to 175 MB/s, and a reported reproducer from 3.3 to 219 MB/s. A regression test covers these streams.

### libdeflate-018 — Reorder steps so one computed statistic serves them all
Lens: caching · Source: libdeflate
Principle: Look for steps that scan the same data for the same counts. Move the consumers next to the producer, before anything overwrites the shared buffer, and pass the result along. State the dependency in the interface.
Why it is faster: A histogram pass touches every input byte, so a second one costs as much as the first. Reusing it needs only a scan over 256 counters. Totals that were already accumulated likewise need no second summation.
Applies elsewhere: Web / backend: Compute length, hash and validation of a payload in one pass. • Native / systems: Column statistics shared by the planner and the encoder. • Audio / DSP / graphics: One spectrum shared by the meter, the detector and the display. • Embedded: One sensor scan that feeds all derived values.
Watch out: Sharing a scratch buffer creates a hidden order dependency. Document which contents are expected on entry and assert it in debug builds.
Seen in libdeflate: 4f7fb20776 2021-12-31 Added the known number of new observations to the total instead of summing the counters again. • 26ecf6bbbb 2022-05-22 Merged two loops over the same symbol counts, so both cost sums are built in one scan. • a8cac98cc5 2026-11-09 The byte counts of each block were computed twice; the initial cost estimate now reuses the first ones, and an assertion checks that they add up to the block length.

### libdeflate-021 — Resolve two short symbols with one table lookup
Lens: lookup-tables · Source: libdeflate
Principle: If two complete codes often fit inside the index bits, store both results in the entry. The loop then writes both and advances by one or two. Build the pair entries only when the data is large enough and the codes are short enough to pay for it.
Why it is faster: Variable-length decoding is a serial chain, because the next index depends on the length of the current code. Each lookup therefore costs a full load latency, however wide the machine is. Two symbols per link halves the chain for frequent symbols, which are the ones with short codes.
Applies elsewhere: Web / backend: Table-driven UTF-8 or base64 decoding of two or more characters per step. • Native / systems: Instruction decoders and regex automata that consume two input bytes per transition. • Audio / DSP / graphics: Entropy decoding in audio, image and video codecs with skewed symbol statistics. • Embedded: Only with memory to spare: the table doubles for each extra index bit.
Watch out: The bigger table costs build time and cache. Gate it on expected output size and on whether pairs can fit at all; uniform data never uses them. Measured for this catalogue on a Ryzen 9 7900X: with average codes above 6 bits it gained nothing, 0.94x to 1.01x; including the table build, 1000 symbols ran at 0.68x to 0.96x.
Seen in libdeflate: ff1f7cb0a4 2026-11-22 Added entries for two literals and for a literal followed by a match length, and enlarged the index from 11 to 12 bits. Pairs are built only with at least 8 KiB of output space left and when some pair fits. The extra paths compile to branchless code.

### libdeflate-022 — Build a replicated lookup table by doubling it
Lens: lookup-tables · Source: libdeflate
Principle: A prefix-indexed table repeats short codes at a regular stride. Grow the table one index bit at a time instead: write each code once at the current size, then copy the finished half to make the next size. The codes must be processed in order of length.
Why it is faster: Strided fills touch the table in scattered single-element stores, and short codes need very many of them. Doubling turns the replication into block copies, which run at full vector width and hit memory in order. Each code itself costs a single store.
Applies elsewhere: Web / backend: Expanding wildcard or prefix routes into a dense dispatch table. • Native / systems: Longest-prefix-match tables, instruction decode tables, perfect hash tables. • Audio / DSP / graphics: Building periodic wavetables or dither patterns by copying the finished part. • Embedded: Generating tables in RAM at boot instead of storing them in flash.
Watch out: The order matters: a copy also replicates slots that are not final yet, which is fine only if they are overwritten later. An incomplete code leaves stale values. Measured for this catalogue on a Ryzen 9 7900X: when codes filled most of the table it ran at 0.72x to 0.86x of the plain strided fill.
Seen in libdeflate: bfc3f610e1 2018-12-25 Split the main table from the second-level tables first, so each loop handles one simple case. • 1c3609da7b 2018-12-25 Prepared per-symbol results in advance, leaving one OR and one store per code. • a64bd1e830 2018-12-27 Replaced the strided fill with table doubling and block copies.

### libdeflate-025 — Fold a two-range lookup into one table with a computed shift
Lens: lookup-tables · Source: libdeflate
Principle: If a mapping repeats its pattern at a coarser scale, use one small table for both ranges. Derive the shift and the added constant from the sign of a subtraction. The input must stay inside the range for which that bit trick was designed.
Why it is faster: A full table for 32768 inputs fills a first-level cache. Two small tables with a branch mispredict when inputs straddle the boundary. One 256-byte table and a few arithmetic steps avoid both problems.
Applies elsewhere: Web / backend: Size-class lookup in allocators and buffer pools. • Native / systems: Histogram buckets with logarithmic spacing. • Audio / DSP / graphics: Piecewise gain curves, companding, colour transfer functions. • Embedded: Small tables in flash that cover a wide range.
Watch out: The bit trick works only up to its designed maximum. Assert the range, and check every input once, since the whole domain is small enough to test. Measured for this catalogue on a Ryzen 9 7900X: with a predictable range test it ran at 0.48x to 0.89x of the branch; in a native build a vectorised bit scan was over 4x faster than this.
Seen in libdeflate: 88d45c7e1c 2022-01-01 Kept the small table for the faster levels, and the full 32 KiB map only for the slow levels that look up far more offsets. • a50c51bc9e 2023-07-09 Halved the table to 256 entries and removed the branch, which slightly improved levels 1 to 9.

### libdeflate-028 — Test the common case first and guard all rare cases with one shared flag
Lens: branching-fast-paths · Source: libdeflate
Principle: Give every unusual entry a common "exceptional" bit, set when the table is built. The hot path tests the usual kind first and then only that one bit. Which rare case it is gets sorted out after leaving the hot path.
Why it is faster: Each extra test costs an instruction and a branch predictor slot on every item, even if it is almost never taken. One combined flag turns several rare tests into one. Putting the most frequent kind in the sign bit makes its test the cheapest available.
Applies elsewhere: Web / backend: Request middleware: one precomputed "needs special handling" flag on the route instead of five checks. • Native / systems: Object headers with a single slow-path bit covering locks, finalisers and hash state. • Audio / DSP / graphics: Voice or particle flags: one bit meaning "has any modulation" before testing each kind. • Embedded: Interrupt status: test the combined error mask once before decoding which error fired.
Watch out: The flag must be set by everything that creates a rare entry. Missing it on one path sends a rare case down the common path without any error. Measured for this catalogue on a Ryzen 9 7900X: when rare kinds made up half of the entries it ran at 0.95x to 0.98x of the plain test order.
Seen in libdeflate: 72b2ce0d28 2022-08-21 Introduced the shared exceptional flag for end-of-block entries and pointers to second-level tables. • 55409b1120 2022-09-06 Documented the flag layout and used it in both the fast loop and the careful loop. • 4cd3576b22 2022-09-10 Moved the end-of-block test after the literal test on the second-level path, saving a branch for the common result.

### libdeflate-030 — Split the loop where a safety check becomes always true
Lens: branching-fast-paths · Source: libdeflate
Principle: Some checks can only fail near the start, for example "does this back-reference point before the buffer" when the distance has a maximum. Run a checked version up to that point and an unchecked version after it. The bound must hold even for hostile input.
Why it is faster: The check costs a load, a subtraction, a compare and a branch on every item. It also keeps the start pointer live in a register or on the stack. The second loop needs none of that, which frees registers as well.
Applies elsewhere: Web / backend: Sliding-window rate limiters or moving averages: special-case the warm-up, then drop the "enough samples yet" test. • Native / systems: LZ decoders, delta decoders, ring buffers that become full. • Audio / DSP / graphics: Delay lines and FIR filters: handle the first taps separately. • Embedded: Sensor filters that need a start-up phase before steady state.
Watch out: It duplicates the loop code. The proof must cover every value the input can encode, including reserved ones; libdeflate mapped unused symbols to valid distances for that reason.
Seen in libdeflate: 37286a0066 2026-11-22 Instantiated the decode loop twice, checked for the first 32 KiB of output and unchecked after that. On Ice Lake-SP it cut decompression time by 4.1% with clang and 2.6% with gcc at level 1, and by 2.2 to 3.8% on the other files. The gcc version no longer reloads anything from the stack per iteration.

### libdeflate-031 — Fill unused table slots with valid entries so the loop needs no error test
Lens: branching-fast-paths · Source: libdeflate
Principle: Map impossible or unused keys to some legitimate entry when the table is built. The hot loop can then trust every entry. Detect corrupt input by a different, cheaper check, or accept that it decodes to harmless output.
Why it is faster: An "invalid" marker has to be tested on every lookup even though valid data never contains it. Making all slots safe moves that cost to the builder, which runs once. It also strengthens bounds, because every entry is known to be in range.
Applies elsewhere: Web / backend: Dispatch arrays whose empty slots point to a default handler instead of null. • Native / systems: Jump tables, character class tables, opcode maps with a safe trap entry. • Audio / DSP / graphics: Clamp or wrap texture and wavetable lookups with guard entries. • Embedded: Interrupt vector tables filled with a default handler.
Watch out: Use this only when wrong output on corrupt input is acceptable or caught later, for example by a checksum. The filler must be safe in every way: length, distance and memory access.
Seen in libdeflate: 446e2268b3 2016-01-27 Accepted codes with a single used symbol and filled the whole table with default entries, so stray bits never hit an unset slot. • 480e0310db 2016-01-30 Used the one real symbol as the filler instead of symbol zero. • db964c0584 2023-09-09 Mapped every permitted incomplete code to a complete code made of real symbols, noting that a special error symbol would slow the decoder for no real benefit. • 37286a0066 2026-11-22 Relied on all offset entries, including the two unused symbols, being valid distances to prove a bounds check unnecessary.

### libdeflate-032 — Track a running minimum with conditional selects
Lens: branching-fast-paths · Source: libdeflate
Principle: If it is hard to predict whether a candidate beats the best so far, compute the comparison and select the new values without branching. Keep the running best in local variables and store it once at the end.
Why it is faster: A mispredicted branch throws away ten to twenty cycles of work. A compare and two conditional moves cost a few cycles always. Keeping the results in locals matters, because a conditional store to memory cannot be turned into a select.
Applies elsewhere: Web / backend: Top-1 selection and scoring loops over ranking candidates. • Native / systems: Query planners, schedulers, nearest-neighbour searches. • Audio / DSP / graphics: Peak detection, codebook search, motion search. • Embedded: Predicated instructions on many small cores do the same.
Watch out: If the branch is predictable, a select is slower, because it adds a data dependency on both inputs. Compilers may turn a select back into a branch, so check the generated code. Measured for this catalogue on a Ryzen 9 7900X: it ran at 0.67x to 1.06x of the plain loop; packing cost and index was 1.5x to 7.7x faster.
Seen in libdeflate: 2b7cdc542d 2026-10-27 Replaced the branch in the cheapest-path search. Mispredictions had taken about 40% of the cycles on a text file at level 12. Levels 10, 11 and 12 became 20.6, 26.6 and 26.7% faster with gcc and 17.3, 22.4 and 22.5% with clang.

### libdeflate-033 — Test for the minimum useful run with one word compare
Lens: branching-fast-paths · Source: libdeflate
Principle: If only runs of at least four count, compare four bytes at once with a word filled with the first byte. When they differ, treat the item as single right away. Extend the run a word at a time only after the test succeeds.
Why it is faster: Most runs are short, so a loop that extends first ends at an unpredictable point nearly every time. One comparison with a mostly constant outcome replaces it. Long runs gain too, because they advance eight bytes per step.
Applies elsewhere: Web / backend: Detecting indentation or repeated separators in text. • Native / systems: Run-length encoders, sparse page detection, diff tools. • Audio / DSP / graphics: Silence detection, runs of equal pixels. • Embedded: Compressing log or bitmap data before sending it.
Watch out: On big-endian machines the position of the first difference is found from the other end. Keep the byte path for the last few items. Measured for this catalogue on a Ryzen 9 7900X: on runs of 1 to 8 items it tied at 1.00x to 1.03x; scanning words from the first byte was 1.3x to 1.4x faster there.
Seen in libdeflate: aa5181e825 2026-11-23 Checked the first four code lengths as one 32-bit word before extending a run, ignored the fourth without a branch when the value is zero, and extended by words. The cycles spent in the function fell by more than half.

### libdeflate-035 — Write separate loops for finding the first hit and for improving it
Lens: branching-fast-paths · Source: libdeflate
Principle: A search has two phases with different tests: get any hit, then beat it. Give each phase its own loop. Likewise, let callers with different starting conditions have their own inlined copy of the search.
Why it is faster: Each loop contains only the test it needs, with fewer live variables. Branch predictors index by address, so separate copies learn separate patterns: an initial search and an attempt to improve a good match behave very differently. The price is code size.
Applies elsewhere: Web / backend: Router or cache lookups with a distinct first-probe path. • Native / systems: Index scans that switch loops once the first row qualifies. • Audio / DSP / graphics: Voice stealing or peak search: first any candidate, then a better one. • Embedded: Bootstrap and steady-state phases of protocol parsers.
Watch out: Duplicated code can drift apart and grows the instruction cache footprint. Generate both loops from one inlined function with constant parameters where possible. Measured for this catalogue on a Ryzen 9 7900X: with 16 or more candidates that mostly shared the first bytes, one loop with the best-length check was 1.1x to 1.3x faster.
Seen in libdeflate: 6a982b7ac7 2014-12-27 The first import (hc_matchfinder.h) already had one loop for the first match and one for longer ones. • 3a19fbae6f 2015-11-21 Kept the two loops when the match finders were reworked; the header comment says that together they are faster than a single general loop, and recommends separate inlined calls so that branches are predicted independently. • 193dedc73f 2021-12-31 Kept two call sites for the initial search and the look-ahead search when match scoring changed.

### libdeflate-036 — Skip alignment and set-up work for short input
Lens: branching-fast-paths · Source: libdeflate · Also: OpenBLAS
Principle: Preparation such as aligning a pointer costs the same for every call but pays back per byte. Put it behind a length test. Test the short cases first with code made for them.
Why it is faster: On recent CPUs an unaligned load instruction is as fast as an aligned one if the address happens to be aligned, so alignment is an option and not a requirement. Short inputs then avoid one or two partial blocks. Long inputs still avoid loads that cross cache lines.
Applies elsewhere: Web / backend: Skip worker start-up or pool creation for small jobs. • Native / systems: memcpy, hashing, sorting: direct paths for small sizes. • Audio / DSP / graphics: Skip FFT planning or resampler priming for short clips. • Embedded: DMA or cache maintenance only above a size threshold.
Watch out: The best threshold depends on the CPU generation. Benchmark short, medium and long inputs separately, since an average hides regressions.
Seen in libdeflate: d77657b6e7 2022-06-10 Saved one or two partial blocks on short inputs by not aligning. • 51dd9caa19 2024-03-03 Applied the rule to Adler-32 and improved the handling of leftover bytes. • 5d15bcedd0 2024-03-10 Aligned only for very large inputs, and separated that decision from the choice of the main loop. • Also seen in OpenBLAS (openblas-025): d6d7a6685d 2021-05-27 Small rank-one updates without gaps skip the buffer allocation. • f84197c1a7 2021-05-29 The same for small triangular solves. • 1dea57ab25 2021-07-14 The shortcut for the matrix-vector product is turned off; a comment in the code says that it corrupted the stack on x86-64 under several systems. • 2845f54eb8 2021-10-20 The shortcut for the complex triangular solve is removed as dangerous, because that routine always uses the buffer. • 4b3769823a 2021-10-24 The shortcut for the real triangular solve is taken back too.

### libdeflate-039 — Repeat a short pattern by storing one loaded word at the pattern stride
Lens: cpu-microopt · Source: libdeflate
Principle: To extend a pattern of fewer than eight bytes, load one word containing it and store that same word repeatedly, moving forward by the pattern length. Each store overwrites the invalid tail of the one before. For a single repeated byte, multiply the byte by 0x0101...01 to fill the word.
Why it is faster: Reading back bytes that were just written makes each step depend on the previous store. When the load straddles two recent stores the CPU cannot forward them and stalls. Loading once removes the dependency, so the stores run back to back.
Applies elsewhere: Web / backend: Padding, fill and repeat operations on binary buffers. • Native / systems: Run-length and LZ decoding, memset with a multi-byte pattern. • Audio / DSP / graphics: Tiling small textures, repeating short loops, filling pixel spans with 3-byte colours. • Embedded: DMA-free display fills with 16-bit or 24-bit pixels.
Watch out: The word load reads bytes after the pattern that may be uninitialised. That is fine for the result, but tools such as memory sanitizers flag it, and the bytes must be inside the allocation. Measured for this catalogue on a Ryzen 9 7900X: for 600-byte copies with periods of 1, 2 or 4, storing a 16-byte pattern register was 3x to 8.5x faster.
Seen in libdeflate: 58040af596 2022-08-27 Handled distances from 2 up to the word size with overlapping word copies at the pattern stride. • 14c520dcee 2022-08-28 Filled the word for distance 1 with one multiplication instead of three shift-and-OR steps. • 78c2b44455 2026-11-22 Moved the load out of the loop, which removed the store-forwarding chain; instructions per iteration fell from 8 to 5 with gcc on x86-64 and from 8 to 6 with clang. • 8f0c93c1b4 2026-11-22 Built a full vector of the pattern with one table-driven byte shuffle and stored it at the largest multiple of the pattern length that fits. The strides are kept in the unused first row of the shuffle table, so everything fits in four cache lines.

### libdeflate-040 — Let the common record imply its own step size
Lens: cpu-microopt · Source: libdeflate
Principle: When walking a list of variable-size items, encode the most frequent kind so that its step is known from the branch taken, not from a field in the record. The formats must stay distinguishable by value.
Why it is faster: If the position advances by a field that was just loaded, every step waits for that load, and the walk is a serial chain. If the branch says "literal", the CPU adds the constant one and speculates onward. During long runs of the common kind the loads overlap.
Applies elsewhere: Web / backend: Token streams and bytecode where most entries have the same length. • Native / systems: UTF-8 scanning with a separate path for single-byte characters. • Audio / DSP / graphics: MIDI-style or command-list playback with a one-word common event. • Embedded: Compact scripts in flash with a one-byte default instruction.
Watch out: It pays only when the branch is well predicted. If common and rare items alternate at random, the loaded step may be cheaper than the mispredictions.
Seen in libdeflate: 8e28c7ae25 2026-11-14 Stored literals as their bare value and advanced by a constant for them, which avoids dependent loads during literal runs and gave slightly faster compression at levels 10 to 12. • c7e5386b30 2026-11-14 Used the same property to test for up to four literals in a row before writing them out together.

### libdeflate-044 — Split a serial computation into chunks, run them interleaved, then combine
Lens: cpu-microopt · Source: libdeflate
Principle: If a state update is linear, compute several neighbouring chunks at the same time, each from its own state. Then shift the earlier results past the later chunks and add them. The cost of combining must be small against the chunk length.
Why it is faster: A checksum instruction may take three cycles but start every cycle, so a serial loop uses a third of its capacity. Three interleaved chunks fill it. A fast combine step, such as one multiplication, makes even short chunks worthwhile.
Applies elsewhere: Web / backend: Parallel hashing of file parts whose results can be merged. • Native / systems: CRC, Adler, polynomial hashes, decimal parsing. • Audio / DSP / graphics: Recursive filters rewritten in block form. • Embedded: Chained use of a hardware CRC unit with several contexts.
Watch out: Reading from several places at once can defeat the hardware prefetcher. Check the simple loop on small cores before replacing it. Measured for this catalogue on a Ryzen 9 7900X: with table lookups as the step, carry-less folding was 2.5x to 9.7x faster from 300 bytes; with a CRC instruction three chunks gained 2.1x to 2.9x.
Seen in libdeflate: 6db64ab7af 2022-06-05 Checksummed several chunks at once with the scalar Arm instruction. • 1509ceb9e2 2022-06-10 Combined the partial results with a carryless multiplication, which made variable and much smaller chunks practical. • 24fecc0821 2022-06-11 Added prefetching and a constant-length special case for the largest chunk, after the method had been slower than the simple loop on a Cortex-A55.

### libdeflate-045 — Let unused high bits hold garbage and mask only where the value is read
Lens: cpu-microopt · Source: libdeflate
Principle: When a packed value has the needed field in its low bits, add or subtract the whole word instead of extracting the field first. The upper bits become meaningless but never disturb the lower ones. Mask at the few places that read the result.
Why it is faster: Carries and borrows only travel upward, so the low field stays correct. That removes a mask instruction from every step of the hot chain. Variable shifts on common CPUs already ignore the high bits of the count, so there the mask is free.
Applies elsewhere: Web / backend: Packed state words in WebAssembly decoders and hashers. • Native / systems: Allocator headers and lock words with a small counter in the low bits. • Audio / DSP / graphics: Fixed-point phase accumulators: let the integer part overflow and mask at table lookup. • Embedded: Ring buffer indices that run freely and are masked only on access.
Watch out: Every read of the value must mask, including debug output and comparisons. One forgotten mask compiles cleanly and fails only for some entries.
Seen in libdeflate: 72b2ce0d28 2022-08-21 Kept the number of bits to consume in the low byte of each table entry and subtracted the entire entry from the bit count. • 58040af596 2022-08-27 Extended the same idea to the bit extraction code and replaced helper macros with explicit shifts. • a0fead590b 2022-09-10 Called the extract-low-bits instruction explicitly, because it reads only the low byte of the count and gcc did not reliably generate it. • 82dc0e8332 2026-11-22 Used 32-bit arithmetic and a mask of 31 for counts known to be small, so compilers folded the mask into the shift; it also removed a stack spill in the gcc x86-64 fast loop. • d4acd62b67 2026-11-22 Chose shift-count masks that match what the shift instruction already does, so no separate mask is emitted. • f4a4ccbb1f 2026-11-22 Used the same explicit form with clang and MSVC as well.

### libdeflate-047 — Compare running totals relative to a moving base so they fit narrow lanes
Lens: cpu-microopt · Source: libdeflate
Principle: In a sliding-window recurrence only the differences inside the window matter. Store totals truncated to a small number of bits and subtract a nearby base before comparing. The spread inside one window must be known to fit.
Why it is faster: Narrow elements put two or four times as many lanes in a vector and leave bits free for other fields. Modular arithmetic makes truncation harmless as long as differences stay below the lane range, so no wide additions are needed.
Applies elsewhere: Web / backend: Sequence numbers and timestamps compared by signed difference. • Native / systems: Dynamic programming over long inputs: alignment, diff, compression parsing. • Audio / DSP / graphics: Path metrics in Viterbi decoders. • Embedded: 16-bit timers: compare differences, never absolute values.
Watch out: You need a proof of the maximum spread, including artificial end-of-data values. A single very large sentinel breaks the scheme.
Seen in libdeflate: e6e177f80c 2026-11-09 Stored path costs truncated to 23 bits so that 9 bits remain for a length in each 32-bit lane, and moved the base whenever the relative cost reached a threshold. The proof that no live value can wrap is written next to the code.

### libdeflate-049 — Approximate a logarithmic cost with a bit scan
Lens: cpu-microopt · Source: libdeflate
Principle: If a cost grows with the logarithm of a value, use the index of its highest set bit as the estimate. Combine it with other terms through small integer weights. Compare differences between options instead of absolute costs.
Why it is faster: A bit scan is a single fast instruction, while the exact cost needs tables that may not exist yet or a floating-point logarithm. Ranking two options needs only the sign of the difference, so a rough estimate is enough.
Applies elsewhere: Web / backend: Ranking cache entries by size class and age. • Native / systems: Allocator size classes, cost models in query planners. • Audio / DSP / graphics: Loudness or exposure comparisons in octaves. • Embedded: Integer-only decisions on cores with a leading-zero instruction.
Watch out: The estimate moves in whole steps and jumps at powers of two. Values of zero must be excluded, because the bit scan is undefined there.
Seen in libdeflate: 193dedc73f 2021-12-31 Included the distance in the comparison of two matches this way, noting that it is usually worthwhile to consider it quickly. • 1b3eaf2f13 2021-12-31 Used the same formula with a higher threshold for a match two positions ahead.

### libdeflate-050 — Replace the final division by two multiplications with precomputed constants
Lens: cpu-microopt · Source: libdeflate
Principle: Dividing by a fixed value can be done by multiplying with a precomputed reciprocal to get the quotient, then multiplying back and subtracting. In carryless arithmetic the quotient is exact, so no correction step is needed.
Why it is faster: A bitwise or table-based reduction is a chain of dependent steps. Two multiplications have a short fixed latency and need no tables in memory. This matters most for short inputs, where the final step is a large part of the total.
Applies elsewhere: Web / backend: Hash-to-bucket mapping with a fixed prime bucket count. • Native / systems: Modular arithmetic, big-number and finite-field code. • Audio / DSP / graphics: Wrapping phases to a fixed table length. • Embedded: Cores without a hardware divider.
Watch out: With ordinary integers the estimated quotient can be off by one, so a correction is needed. Compilers already do this for constants known at compile time. Measured for this catalogue on a Ryzen 9 7900X: in a dependent chain of 64-bit reductions, four parallel byte-table lookups were 1.7x faster.
Seen in libdeflate: 0c043dd602 2016-10-14 The first carryless-multiply CRC finished its last block this way. • dad2871a88 2024-11-17 Reduced directly from the 128-bit state with fewer steps. • 9164a91347 2025-02-17 Shortened the sequence again, and used the same method on Arm.

### libdeflate-052 — Move the hot loop into its own function that is never inlined
Lens: compiler-build · Source: libdeflate
Principle: Put the performance-critical loop in a separate function that receives only what it needs, and pass rarely used state through a small context struct. Mark it so the compiler does not inline it back.
Why it is faster: Register allocation works on whole functions. Inside a large function, header parsing, error handling and table building all keep variables alive around the loop and push loop variables onto the stack. In its own function the loop competes with nothing, so its state stays in registers. One call per block costs nothing by comparison.
Applies elsewhere: Web / backend: JavaScript engines optimise small functions better too: split the inner loop from setup and error handling. • Native / systems: Interpreters, parsers and codecs whose main function has grown large. • Audio / DSP / graphics: The per-block inner kernel of an audio callback, separated from parameter handling. • Embedded: Lets you place only the hot function in fast RAM.
Watch out: Look at the generated code. If the loop needs many arguments, the call can spill them again, and a context struct read inside the loop undoes the benefit.
Seen in libdeflate: 3a6a7c31e2 2022-05-22 On the compression side, kept the output bit buffer, bit count and pointer in local variables instead of a struct that had to be reloaded after each store. • c074c92931 2026-11-22 Moved the decode loop into a non-inline function; with clang on x86-64 this removed most spills and reloads in the loop. • 37286a0066 2026-11-22 Built two such functions from one shared body and moved the context pointer out of the unchecked one.

### libdeflate-057 — Switch off size-saving compiler passes for hot files
Lens: compiler-build · Source: libdeflate
Principle: A new compiler version may enable passes that share repeated instruction sequences between functions. Check the profile after each toolchain upgrade for unfamiliar functions. Disable the pass for the performance-critical files only.
Why it is faster: Outlining replaces a repeated sequence by a call to a shared copy. Inside a hot loop this adds a call and a return per iteration. The compiler does not know which loops are hot without profile data.
Applies elsewhere: Web / backend: Check bundler and minifier settings that split hot functions. • Native / systems: Per-file optimisation levels for kernels in a large project. • Audio / DSP / graphics: Separate flags for DSP sources and user interface sources. • Embedded: Size flags globally, speed flags for interrupt handlers and inner loops.
Watch out: Moving code can change the speed of other functions; here two files decompressed 5 to 10% slower on one CPU. Measure the entire program, not only the changed file.
Seen in libdeflate: 68351dca87 2026-11-25 About 10% of the time at one level was spent in an outlined loop body on an Apple M5. Turning the pass off for the compressor gained 4.9 to 6.6% at levels 5 to 7 on an M1, 5.1 to 6.2% on an M4 and 1.8 to 2.4% on an M5, for 776 more bytes.

### libdeflate-058 — Make sure small fixed-size copies compile to single instructions
Lens: compiler-build · Source: libdeflate
Principle: The portable way to read an unaligned word is a fixed-size memory copy. That is only fast if the compiler treats the copy as built-in. Verify it for every build mode, and force it where flags turn it off.
Why it is faster: A built-in copy of eight bytes is one load. A library call costs a jump, saved registers and a size dispatch, at the very place where the code runs most often.
Applies elsewhere: Web / backend: Use DataView or typed views in loops, not slice copies, and check the profile. • Native / systems: Any portable parser or hash with unaligned reads. • Audio / DSP / graphics: Type punning between float and integer samples. • Embedded: Debug and size builds of firmware, where this matters most.
Watch out: It is invisible in the source and in a normal release build. Count the calls to the copy function in the generated library as part of the build check.
Seen in libdeflate: 14be043724 2020-05-08 Did the same for freestanding builds with gcc-style compilers. • 0f5238f0ad 2020-05-08 Used fixed-size copies everywhere instead of packed structs, which a compiler release had miscompiled. • 0079686dd6 2026-11-10 Forced the built-in with MSVC in size-optimised builds. On x64, level 1 compression became 236% faster and decompression 454% faster, calls fell from 604 to 12, and the library shrank from 82944 to 73728 bytes. • ef2aef703f 2026-11-30 Added an option to leave out simple fallback copies, because a linker could pick them over optimised versions for the whole program.

### libdeflate-059 — Call a helper with constants so the compiler computes the result
Lens: compiler-build · Source: libdeflate
Principle: If a value depends on a choice among a few constants, call the calculation inside each branch with that constant. The compiler then stores the finished results. Computing after the branches have merged prevents this.
Why it is faster: After the merge the input is a variable, so the arithmetic has to run each time. Inside the branch it is a literal, and constant folding removes the whole calculation. The source keeps a readable formula instead of magic numbers.
Applies elsewhere: Web / backend: Precompute header strings or masks per route at module load. • Native / systems: Format headers, protocol versions, flag words. • Audio / DSP / graphics: Coefficients for a few fixed sample rates. • Embedded: Register values per clock setting folded into flash.
Watch out: Some compilers do this transformation themselves and others never do, so look at the output. The gain is small unless the function is called very often.
Seen in libdeflate: b1cc48d4da 2026-11-27 Built the four possible stream headers this way. With clang on arm64, each call runs 7 fewer instructions and the object shrinks from 252 to 224 bytes; with gcc the size stayed at 500 bytes.

### libdeflate-065 — Sum in narrow per-position counters and multiply once per chunk
Lens: simd · Source: libdeflate
Principle: If each vector lane is always multiplied by the same weight, first add up the raw values per lane. Multiply the totals by the weights once at the end. The lanes may be narrow as long as the chunk is short enough.
Why it is faster: It moves widening and multiplication out of the inner loop, which then contains only loads and additions. Narrow lanes keep more elements in each vector. The chunk limit follows directly from the lane width divided by the largest input.
Applies elsewhere: Web / backend: Weighted scores with fixed weights: total each column first. • Native / systems: Column aggregates in analytics, matrix-vector products with small integers. • Audio / DSP / graphics: Windowed sums of 8-bit pixels or samples. • Embedded: Multiply-accumulate on cores with slow multiplication.
Watch out: The multiply may treat lanes as signed, which halves the allowed chunk length. State the limit as a formula in the code. Measured for this catalogue on a Ryzen 9 7900X: from 4096 bytes, byte dot-product instructions with four accumulators were 1.3x to 3.3x faster.
Seen in libdeflate: 1bd972195e 2016-09-03 Used 16-bit byte sums and limited the chunk length by signed or unsigned overflow, depending on the multiply instruction. • 7180cdaa6c 2022-06-11 Switched the 256-bit version to this method. It got faster on Zen 1, Zen 3 and Ice Lake and showed no significant change on Comet Lake and Skylake. • f3ebd4344a 2022-06-12 Raised the Arm version to 64 bytes per iteration with unsigned 16-bit sums.

### libdeflate-068 — Store the next few nodes in each linked-list link
Lens: memory-layout · Source: libdeflate
Principle: When a list is walked far more often than it is changed, let each node hold the next several nodes packed in one word. A new node at the head builds its link from the old head and the old head's link. The nodes visited and their order stay the same.
Why it is faster: Walking a list is a chain of dependent loads, and each step costs a full cache latency when the links do not fit in the first-level cache. With four hops per link only every fourth step waits for memory, and that load can start four steps early. Insertion becomes slower because it must read the old head's link.
Applies elsewhere: Web / backend: LRU chains or adjacency lists stored in typed arrays with small integer ids. • Native / systems: Hash table collision chains, free lists, posting lists that only grow at the head. • Audio / DSP / graphics: Event or voice lists walked every block and changed rarely. • Embedded: Little gain without a cache hierarchy; memory use is four times larger.
Watch out: It only works when nodes are added at the head and never removed from the middle, since a removal would leave stale hops in other links. Short chains get slower.
Seen in libdeflate: 91093ec40f 2026-10-24 Packed four 16-bit positions into each 64-bit link for the levels that search deeply. On Zen 5 with gcc the average gain was 8.6, 19.4, 34.3, 43.6 and 49.9% at levels 5 to 9, and on an Apple M4 2.0 to 30.0%, for 192 KiB more memory and identical output. Shallow levels keep single links because insertion would cost more than it saves.

### libdeflate-070 — Use small inline buckets instead of chains when you check few candidates
Lens: memory-layout · Source: libdeflate
Principle: If only one or two candidates per key will ever be examined, store them directly in the hash slot. Insert by shifting the older entry down. Older entries are lost, which is acceptable for a cache-like search.
Why it is faster: A chain needs a second array and a dependent load per step. A bucket of two 16-bit entries is a single 4-byte access, already loaded with the first entry. Insertion touches one cache line.
Applies elsewhere: Web / backend: Set-associative in-process caches: two or four ways per slot in a typed array. • Native / systems: Flow tables, translation caches, memo tables. • Audio / DSP / graphics: Small caches of rendered glyphs or resampled grains. • Embedded: Fixed memory, constant time, no allocation.
Watch out: Hot keys push each other out. If deeper searches are also offered, keep the chain version for those. Measured for this catalogue on a Ryzen 9 7900X: with 512K slots and few repeated keys it tied with the chain at 1.01x.
Seen in libdeflate: a11c44317b 2016-05-21 Gave the table for 3-byte matches two entries per bucket in the slowest mode, to find more short matches. • 19816c5e26 2022-01-01 Added a match finder with two entries per bucket and hand-unrolled search code for that size. • 5e9226fff8 2022-01-01 Used it for level 1, together with simple block splitting, for more speed with little loss of compression.

### libdeflate-071 — Use the start of a large table instead of a separate small one
Lens: memory-layout · Source: libdeflate
Principle: When a small lookup table equals the first part of a bigger one, build only the bigger one and point both users at it. Keep the small table only in builds that do not contain the big one.
Why it is faster: It removes duplicate read-only data and lets both code paths warm the same cache lines. The generated code is the same apart from the address.
Applies elsewhere: Web / backend: Views on typed arrays instead of copied sub-tables. • Native / systems: Character class, trigonometric and CRC tables. • Audio / DSP / graphics: Smaller wavetables that are a prefix or a strided view of a larger one. • Embedded: Direct flash savings.
Watch out: If the big table is otherwise unused in a certain build, sharing pulls it in and makes that build larger.
Seen in libdeflate: f03160041e 2026-11-28 Pointed the byte-wise CRC at the start of the sliced table when both are built. The object file shrank from 17563 to 16539 bytes with gcc and from 17876 to 16852 with clang.

### libdeflate-072 — Compute the exact worst-case size offline and allocate it once
Lens: allocation · Source: libdeflate
Principle: When a structure has a provable maximum size, work it out ahead of time and embed a fixed array of that size. Let buffers that are never live at the same time share the space. No growth logic or capacity check remains.
Why it is faster: A growable table needs capacity tests while it is being filled, reallocation and pointer chasing. A fixed array inside the context object has a constant offset and no failure path. Overlaying short-lived buffers keeps the working set small enough for cache.
Applies elsewhere: Web / backend: Preallocated response buffers sized from the schema maximum. • Native / systems: Parser stacks, page headers, per-thread scratch space. • Audio / DSP / graphics: Voice pools and delay buffers sized for the maximum rate and polyphony. • Embedded: Static allocation with no heap at all, checked at build time.
Watch out: The bound must come from a proof or an exhaustive search, not from observation. Tie the constant to its assumptions with an assertion so they cannot drift apart.
Seen in libdeflate: 16f3b420a0 2016-01-22 Replaced loose table bounds with exact worst-case values, for example 402 entries for the offset table. • fe903f62f1 2022-06-12 Let a table of combined length codes share memory with header data that is no longer needed at that point. • ac5f0b03c6 2022-08-23 Kept a compile-time assertion tying the index bits to the matching worst-case size. • cde07e2710 2026-11-22 Added a script to the repository that computes the values, such as 4382 entries for 288 symbols with 12 index bits.

### libdeflate-074 — Give look-ahead work a fraction of the normal effort
Lens: scheduling · Source: libdeflate
Principle: When you already hold a good result and only check whether waiting would be better, reduce the search budget for that check. Halve it for one step ahead and quarter it for two.
Why it is faster: Look-ahead results are usually thrown away. Its value falls the better the current result is and the farther ahead you look, so equal effort is badly spent. A smaller budget keeps most of the gain for a fraction of the time.
Applies elsewhere: Web / backend: Speculative prefetch of the next page with a lower priority and budget. • Native / systems: Branch-and-bound probes, compiler inlining trials. • Audio / DSP / graphics: Look-ahead limiters or encoders that test alternatives at lower quality. • Embedded: Opportunistic work in idle slots with a strict time share.
Watch out: The fractions are heuristics. Tune them against the quality metric, because a budget that is too small makes the whole look-ahead useless.
Seen in libdeflate: 6a982b7ac7 2014-12-27 The first import (deflate_compress.c) already halved the maximum search depth for the search one position ahead. • 1b3eaf2f13 2021-12-31 Added a variant that also looks two positions ahead, with a quarter of the depth and a larger improvement required.

### libdeflate-077 — Read virtual zeros past the end and check for overread once
Lens: compression · Source: libdeflate · Also: libjxl
Principle: A decoder with lookahead often asks for more bits than remain, even in valid input. Supply zero bits, count how many bytes were invented, and compare that count with what is left in the buffer at the end. Stop early if the count passes the buffer size.
Why it is faster: It removes the need to tell real truncation from harmless lookahead on every symbol. The refill keeps one simple shape and the error test runs once per stream. Capping the count keeps truncated input from decoding zeros for a long time.
Applies elsewhere: Web / backend: Parsers over a byte array with a sentinel terminator, so the scanner needs no length test per character. • Native / systems: Tokenisers and bit readers on memory-mapped or network buffers. • Audio / DSP / graphics: Filters that read zero samples past the end of a clip. • Embedded: Serial protocol decoders that validate length once per frame.
Watch out: Output written before the final check is untrusted, so do not act on it early. Without the cap, truncated input can produce a lot of output from nothing.
Seen in libdeflate: 6a982b7ac7 2014-12-27 The first import (deflate_decompress.c) marked missing bytes as filled with zeros and counted them, so that lookahead needs no special case. • 3f21ec9d61 2022-01-14 Added the cap: decoding stops once more bytes have been invented than the bit buffer can hold, instead of relying on the output filling up. • Also seen in libjxl (libjxl-106): ff09371267 2019-12-27 In the import, `jxl/dec_bit_reader.h` counts the bytes that a refill takes past the end in `overread_bytes_`, and `Close()` reports whether all reads were within bounds. • fcab7df756 2024-12-03 Moved the bounds checked refill out of the header into a source file, so that the rare path is no longer part of every inlined read.

### libdeflate-079 — Compute the exact output size first, then write without checks
Lens: compression · Source: libdeflate
Principle: The size of an encoded block follows from symbol counts and code lengths, before any byte is written. Use it to choose the cheapest representation and to test the output space once. The writing loop then needs no overflow handling.
Why it is faster: The sum over a few hundred symbols is tiny compared with writing thousands of items. One test replaces a check or clamp in every flush. If the block does not fit, the work of writing it is skipped altogether.
Applies elsewhere: Web / backend: Compute Content-Length and allocate the response once before serialising. • Native / systems: Two-pass serialisers for protobuf-like formats. • Audio / DSP / graphics: Choosing between raw, delta and entropy-coded audio blocks. • Embedded: Check free flash or packet space once per record.
Watch out: The computed size must be exact. Assert after writing that the real size matches, since an error here becomes a buffer overflow. Measured for this catalogue on a Ryzen 9 7900X: in a baseline build it gained at most 1.10x over a check per symbol, and ran at 0.80x on 256-symbol blocks.
Seen in libdeflate: 92e6c1ff01 2016-05-21 Computed the cost of each block type from the counts and wrote the cheapest. • 26ecf6bbbb 2022-05-22 Merged the loops that add up the costs. • b8f2e78bdd 2023-08-06 Used the exact cost to check the output space once per block, dropped the clamp in every flush, stopped at the first block that does not fit, and removed 9 bytes of slack from the documented output bound.

### libdeflate-080 — Limit the largest item so more items fit in one batch
Lens: compression · Source: libdeflate
Principle: Choose format parameters so that several worst-case items fit in one machine word. Then append that many before flushing. A slightly lower limit can cost almost nothing in quality.
Why it is faster: The flush after each symbol costs a store, a shift and two updates. With codes of at most 14 bits, four symbols plus seven leftover bits need 63 bits, so one flush serves four symbols. With 15 bits only three would be safe.
Applies elsewhere: Web / backend: Fixed maximum field sizes that let several fields share one write. • Native / systems: Varint formats limited to what one word load can parse. • Audio / DSP / graphics: Limiting code lengths in entropy coders for faster software decoding. • Embedded: Choosing 10-bit samples so that three fit in one 32-bit word.
Watch out: State the arithmetic in a static assertion. Measure the quality loss of the lower limit, because it depends on the size of the alphabet. Measured for this catalogue on a Ryzen 9 7900X: on fixed 8-bit codes it tied with storing only when the word is full, at 0.95x to 1.13x.
Seen in libdeflate: 3a19fbae6f 2015-11-21 Introduced the group of four literals with one flush, tied to the maximum code length. • 3bc42e23d6 2021-12-31 Named and documented the 14-bit limit as a tuning parameter of the compressor. • 3a6a7c31e2 2022-05-22 Rewrote the output loop with a compile-time test of how many worst-case codes fit. • c7e5386b30 2026-11-14 Added the four-literal path to levels 10 to 12.

### libdeflate-086 — Let tests switch CPU features off to reach every variant
Lens: observability · Source: libdeflate
Principle: In test builds, read a list of features to disable and apply it to the detected set. Run the test suite and the benchmarks once per combination. Keep the switch out of production builds.
Why it is faster: Run-time selection picks only the best variant on the developer's machine, so the others go untested and unmeasured. A switch allows fair comparison of variants on the same CPU, which is the basis for deciding which ones deserve to exist.
Applies elsewhere: Web / backend: Feature flags that force fallback paths in integration tests. • Native / systems: Libraries with several vector levels or allocation strategies. • Audio / DSP / graphics: Comparing scalar and vector kernels for identical output. • Embedded: Running the portable C path on hardware that has accelerators.
Watch out: The switch must not be reachable in production, where an outside setting could change behaviour. The interface should be documented as unstable.
Seen in libdeflate: 5729095d2d 2020-10-05 Added an environment variable, for test builds only, that disables named CPU features without editing the source. • f3e8fd135c 2026-11-28 Kept the run-time check in test builds even where the normal build removes a variant.
