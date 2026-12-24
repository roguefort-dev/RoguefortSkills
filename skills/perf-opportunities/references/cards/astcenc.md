# astc-encoder — technique cards (41)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### astcenc-NNN " astcenc.md

### astcenc-001 — Let the first trial's winner bound the search of the later trials
Lens: algorithms · Source: astc-encoder
Principle: When the same option list is searched again for each more complex configuration, search it fully once with the simplest one. The richer configurations spend bits elsewhere, so options finer than the first winner are unlikely to win and can be left out from then on.
Why it is faster: The first full search costs the same as before, but every later trial works on a shorter list, and the work that feeds only the removed options goes too. The price is that the rule is a heuristic: it can miss a better result.
Applies elsewhere: Web / backend: A query planner that has found the best join order for a small variant can cap the plan size for the larger variants. • Native / systems: In a compiler, let the register pressure of the first schedule limit the unroll factors that are tried next. • Audio / DSP / graphics: In a video encoder, let the transform size that won for the whole block limit the sizes tried for its parts. • Embedded: When tuning a controller per operating point, start each search from the range that won at the first point.
Watch out: Check on real data how often the full search would have chosen a removed option. The first trial must be able to fail without leaving a wrong limit. The snippet limits by position in the list; the project limits by the precision of the option.
Seen in astc-encoder: 43634960d4 2022-05-11 The first trial, with one plane and one partition, still looks at every mode; the weight precision of its winner becomes the upper limit for the later trials. Modes over the limit get a huge error, and grids that serve no remaining mode are skipped through a bitmask. The message calls it a heuristic that significantly helps -medium and -thorough. • 8213f0d1fa 2026-05-02 Reads the limit only when the first trial gave a real block, because a failed one has no mode to read.
Where it doesn't help: where a bit budget already rules out the fine options in later trials: it gained nothing, 0.94-1.12x

### astcenc-003 — Leave a family of variants after its first member is far off
Lens: algorithms · Source: astc-encoder
Principle: When variants of one configuration differ only in a detail, their results are strongly related. Try the most likely one first, and drop the others when it is already much worse than the best result so far.
Why it is faster: A bad first member predicts bad relatives, so the whole group costs one trial and not several. The factor states how much a relative may improve; a larger factor gives a safer and slower search.
Applies elsewhere: Web / backend: When probing mirrors or replicas by region, skip the other hosts of a region whose first host is far slower than the best so far. • Native / systems: In automatic tuning of kernels, drop all unroll variants of a tile size whose first variant is much slower. • Audio / DSP / graphics: In mode decision, drop the sub-modes of a prediction direction whose base mode is far off. • Embedded: In a radio channel scan, skip fine tuning around a carrier whose coarse power is far under the best.
Watch out: The order inside a group decides the quality of this rule. Measure how much relatives really differ, and set the factor from the tail of that distribution, not from the mean.
Seen in astc-encoder: 31191b196a 2021-06-13 Tries the alpha channel first as the one with its own weights, and leaves the loop over the channels when the error is more than twice the best error with one set of weights. • 48312bba78 2022-10-27 Leaves the loop between the two kinds of partition trial when the error so far is worse than that of the configuration with one partition less, times a preset limit and a factor of 2.0. The message states a minor loss of image quality. • aa80ce7d82 2023-01-02 Lowers the factor from 2.0 to 1.75 in both places.
Where it doesn't help: when hardly any time may be bought with quality: it gave only 1.00-1.41x with up to 0.685% more error

### astcenc-004 — Skip refinement of a candidate that cannot catch up
Lens: algorithms · Source: astc-encoder
Principle: Iterative refinement improves a candidate by a limited factor per round. Score each candidate for real before refining it, and stop when even the usual gain of the rounds left would not beat the best result already held.
Why it is faster: Most candidates start far behind the winner. Testing inside the refinement loop drops them after one cheap round, and the rounds go to candidates with a chance. The allowed factor comes from measured gains, so rare large gains are lost.
Applies elsewhere: Web / backend: In hyperparameter search, stop a run when its learning curve cannot reach the best score in the epochs left. • Native / systems: In a placement or packing solver, drop a start whose cost is out of reach of local search. • Audio / DSP / graphics: In motion search, refine to sub-pixel only those vectors whose whole-pixel cost is close to the best. • Embedded: In a calibration loop, stop iterating from a start point when the residual is far over the best one held.
Watch out: The snippet uses one linear factor with no constant term; the project adds a constant margin to the factor. If a round can make a result worse, keep the best state as well as the best score. Measure the gain per round again whenever the refinement step changes.
Seen in astc-encoder: e2eebcbec6 2021-01-20 Moves the real error check into the refinement loop, so that candidates unlikely to beat the best block are not refined, and so that refinement is judged by the actual error and not by an estimate. The message bases the rule on an analysis of how much refinement helps. • baf3be6020 2023-01-02 Tightens the threshold factor in the first check from 0.05 per round left plus 1.1 to 0.045 per round left plus 1.08. A comment gives an average gain of 3.5% per round.
Where it doesn't help: where each round of refinement gains much, so that late starters still catch up: use `opus-003` (Prune candidates that cannot win and shrink the survivor count); it left up to 34 times the error; keeping the best 2 after 3 rounds gave 4.58-5.26x with at most 1.19% more

### astcenc-007 — Drop options that this input cannot use
Lens: algorithms · Source: astc-encoder
Principle: Classify the input once with cheap tests: all equal, one channel constant, grey only. Then leave out every option that exists only to handle what is absent.
Why it is faster: Such options cost as much to try as useful ones but cannot win, because a simpler option gives the same result with less overhead. The classification often falls out of a pass over the data that is needed anyway.
Applies elsewhere: Web / backend: Skip locale, time zone or permission branches of a query when the row set has only one value for them. • Native / systems: Skip the exponent stream of a float column when all values are whole numbers. • Audio / DSP / graphics: Skip stereo tools when both channels are the same, and chroma work when the block is grey. • Embedded: Skip the temperature correction stage when the reading has not changed.
Watch out: Prove that the simpler option is never worse, including its header cost. A test for "constant" on filtered or converted values can differ from the same test on the source.
Seen in astc-encoder: 592f7d5886 2020-09-10 Skips the modes with separate weights for one channel on blocks that contain only luminance. The message gives 18% faster at -medium and 30% at -thorough for one texture, without an effect on quality. • 3166acdbc8 2021-06-02 Skips a separate weight plane for any channel that is constant in the block. • 1dd9eb7994 2021-03-26 Checks for error blocks and constant blocks before it fetches any table for a block query.
Where it doesn't help: for blocks with varied values, which do not qualify: it changed nothing, 0.98-1.06x • for a mixture in which only some blocks are constant but many have a narrow range: use `astcenc-029` (Solve inputs with a small value range exactly by table); it gave 1.13-1.16x, the exact table for narrow ranges 1.84-1.97x

### astcenc-009 — Bound the loops by a limit shared by all parts
Lens: algorithms · Source: astc-encoder
Principle: When a combination of parts must fit one shared limit, such as a sum of sizes, derive loop bounds from that limit. Combinations that cannot be valid are then never built, and the tables that hold them get smaller.
Why it is faster: The number of combinations grows with a power of the part count, while the shared limit cuts off most of the high corner. Bounds in the loop header cost nothing per item, unlike a test at the bottom of the nest.
Applies elsewhere: Web / backend: Bound the nested choices of a bundle or price builder by the remaining budget. • Native / systems: Bound instruction or register choices in a superoptimiser by the bytes left in the encoding. • Audio / DSP / graphics: Bound block split choices by the bits left for the frame. • Embedded: Bound the task sets in a schedule search by the remaining processor share.
Watch out: Derive the bound from the real rule and test it against the plain nest with all combinations; an error of one silently removes valid results. If a table is indexed by the sum, shrink it in the same change.
Seen in astc-encoder: 44a3e0faab 2026-11-07 Leaves out endpoint combinations for three and four partitions that exceed the format's limit of 18 integers, and shrinks the combined tables from 10 to 7 and from 13 to 6 columns. The message says that order, sums and ties stay the same for all reachable combinations. • 07d460beae 2026-11-07 Splits the loop over precision into fixed ranges, with fewer endpoint classes allowed as the precision rises. For two partitions these are four classes up to 32 levels, three up to 128 and two after that.
Where it doesn't help: without a real limit on the total: it ran at 0.64-3.25x of testing at the bottom • from about 10 classes for each part on: joining one part at a time was faster, with these bounds and a tight limit up to 273x against 14.1x

### astcenc-010 — Replace data that nobody can see by one constant
Lens: algorithms · Source: astc-encoder
Principle: Parts of the input that do not affect the result, such as the colour under full transparency, may be replaced by a fixed value. The work for them disappears, and the output becomes more regular.
Why it is faster: A constant item takes the shortest path through the encoder. Equal output items also compress better in a later stage.
Applies elsewhere: Web / backend: Blank fields that a client is not allowed to see before serialising and compressing a response. • Native / systems: Zero the padding bytes of records before hashing or compressing pages. • Audio / DSP / graphics: Write silence for muted tracks, and zero motion for fully hidden blocks. • Embedded: Send a fixed code for channels that are switched off.
Watch out: Filtering reads neighbours: a hidden texel next to a visible one still shows through interpolation, so the test must include the filter radius. The option must be off when the hidden channel has another use.
Seen in astc-encoder: 1a7bb339da 2021-02-03 Writes a constant black block when every texel of a block has zero weight after the alpha filter radius is taken into account. The message describes the aim as better compression of the packaged textures, where artists extend colours past the visible edge.

### astcenc-013 — Shrink the key range before a counting sort
Lens: algorithms · Source: astc-encoder
Principle: If small integer keys have redundant values, map them to a dense range first. A counting sort then needs fewer counters to clear and sum, and the keys fit in bytes.
Why it is faster: For a short list, clearing and summing the counters costs as much as moving the items. When every key is even, halving it removes half of the counters without changing the order.
Applies elsewhere: Web / backend: Sort by rank or status through a dense enumeration, not through raw codes. • Native / systems: Bucket by size class, not by size. • Audio / DSP / graphics: Sort draw items by a compact material index. • Embedded: Order timers by slot number with a handful of counters.
Watch out: Halving is valid only if all keys share the dropped bit; otherwise different keys fall together. Keep an assertion on the key range, because a larger key writes outside the counters.
Seen in astc-encoder: 5d54501657 2015-04-28 Orders the partition patterns by the number of differing bits with a counting sort over 256 counters. • dcbfa4e027 2023-07-02 Halves the mismatch counts, since the sum of the xors counts each differing texel twice, stores them as bytes, and sorts with 64 counters in place of 256.
Where it doesn't help: for lists of 1024 items or more: it nearly tied with one counter per original key, 0.94-1.15x of its speed • when only the first few of a long list are needed, such as 8 of 1024: use `faiss-006` (Replace the heap by counters when distances are small integers); a list for each key gave 4.56-20.2x over a sort, smaller keys 3.10-12.9x

### astcenc-014 — Drop duplicate table entries by comparing a canonical form
Lens: algorithms · Source: astc-encoder
Principle: Two entries can be the same choice under different labels. Renumber the labels in order of first appearance, compare the results, and keep only the first of equal entries.
Why it is faster: Every duplicate that is removed is one candidate less in each later search, forever, for a one-time cost at start-up. The canonical form turns "equal up to renaming" into a plain comparison of words.
Applies elsewhere: Web / backend: Normalise query text or filter order before using it as a cache key. • Native / systems: Put commutative operands in a fixed order before value numbering. • Audio / DSP / graphics: Remove mirrored or rotated copies from a shape codebook when the coder can express the symmetry. • Embedded: Merge interrupt or state tables that differ only in numbering.
Watch out: A decoder must still accept the dropped codes from other encoders, so remove them only from the search. Compare every entry with all earlier ones or use a set; comparing only neighbours misses copies.
Seen in astc-encoder: 969589d53b 2022-03-10 Drops duplicate partition patterns, found through a canonical numbering, from the table when the context only has to decode its own output. • 0b730c1fe4 2022-03-17 Marks the duplicates as invalid in the candidate search for the other contexts, whose table still holds them. • cf1a817aa7 2022-04-03 Stores the duplicates after the entries used in the search, so that the search loop ends before them.

### astcenc-019 — Do not rank candidates when all of them will be tried
Lens: laziness · Source: astc-encoder
Principle: Ranking chooses which candidates to keep. If the number to keep is the whole list, the ranking has no effect on the set, so skip the scoring and use the natural order.
Why it is faster: Scoring can cost as much as a good part of the search: clustering, distance counts and a sort. One comparison of two counts avoids it at the highest effort setting.
Applies elsewhere: Web / backend: Skip relevance scoring when a query returns fewer rows than the page size, if the order does not matter. • Native / systems: Skip the choice of a victim when a cache still has free slots. • Audio / DSP / graphics: Skip voice priority sorting while there are fewer voices than slots. • Embedded: Skip task selection when all pending tasks fit in the time slot.
Watch out: Later steps may use the order, for example to break ties or to stop early on good candidates. In that case the result or the speed can change, so compare both.
Seen in astc-encoder: 070c03efe3 2026-12-09 Uses the plain order and skips the clustering score when the number of partitions to test equals the number that exist.
Where it doesn't help: when only part of the candidates is kept, such as half: the test for this case made no difference, 0.98-1.02x

### astcenc-021 — Skip the indexed load when the array is constant
Lens: laziness · Source: astc-encoder
Principle: If a flag tells that all elements of an array are equal, use the one value and skip the lookup. Compute the flag where the array is filled.
Why it is faster: The gather or indirect load is the expensive part of the loop. A test of the flag is well predicted and nearly free.
Applies elsewhere: Web / backend: Skip per-row currency lookups when the whole batch has one currency. • Native / systems: Store constant columns as one value with a flag. • Audio / DSP / graphics: Skip envelope reads during the sustain phase. • Embedded: Skip table reads for a calibration factor that is the same for all channels.
Watch out: The snippet also moves the multiply out of the loop, which is a further step than the commit took. The flag must be cleared by any code that changes one element.
Seen in astc-encoder: bae3c14324 2021-04-16 Skips a gather in the AVX2 path when the array of error scales is constant. The message says that this holds for about half of the cases and gives 1-2% better speed at -medium, for AVX2 builds only.
Where it doesn't help: when the array is never constant: it gained nothing, 0.96-1.03x • when single loads can replace the gather instructions: two single loads without a flag were as fast, 1.58-1.80x against 1.52-1.9x

### astcenc-026 — Keep a derived array and patch only what a change touches
Lens: caching · Source: astc-encoder · Also: SVT-AV1
Principle: When a loop adjusts single elements of a small grid and each step needs the values interpolated from it, compute all interpolated values once. After an accepted change, update only the values that depend on the changed element.
Why it is faster: Most trial steps are rejected, so the derived values stay valid. Reading one value replaces the gather of several taps per item and per step.
Applies elsewhere: Web / backend: Keep totals per group and patch them when one cell of a table is edited. • Native / systems: Keep incremental hashes or line offsets, and update only the range after an edit. • Audio / DSP / graphics: Keep the residual of a sparse coder and subtract only the changed atom. • Embedded: Keep a running sum of a filter and add the difference when one tap changes.
Watch out: Floating-point patches drift, so use integers or rebuild now and then. The reverse index must match the forward one exactly. When most steps change something, recomputing in straight loops can win.
Seen in astc-encoder: 83be0a6d62 2026-11-04 Computes the full set of interpolated weights once and patches the entries that a changed grid weight contributes to. The message gives about 2% for -fast, 1% for -medium and 0% for -thorough. • Also seen in SVT-AV1 (svtav1-041): 32a43033cb 2026-10-31 Computes the contexts of larger blocks once before the optimisation loop, on x86, and refreshes the five positions that read a changed level. The message gives −2.1% instructions for the commit, which also contains other changes. • ad11d76a6c 2026-11-01 Passes the new level to the refresh as a value, to avoid a reload that would wait for the store just made.
Where it doesn't help: when nearly every step changes a value, such as a grid of 144 entries from any start: use `astcenc-039` (Score a small change by its quadratic, not by recomputing the error); patching gave 79.6-104x, scoring the change by its quadratic alone 118-148x • for a chain of choices that each depend on a sum over later neighbours, in a baseline build: making each sum again was up to 2.22x faster

### astcenc-027 — Store derived values with the entry, and reorder only indices
Lens: caching · Source: astc-encoder
Principle: In a move-to-front or recently-used list, keep the entries in fixed places and move small indices. Each entry can then carry values that are costly to derive, computed when it is inserted.
Why it is faster: Moving to the front shifts a few integers, not large records. Decoding and set-up run once per insertion, while the list is searched for every item.
Applies elsewhere: Web / backend: Keep parsed templates in the slots of a small recently-used cache. • Native / systems: Keep decoded dictionary entries or prepared keys in a slot table. • Audio / DSP / graphics: Keep the transformed form of codebook vectors with the vectors. • Embedded: Keep the sorted order of large records as an index array.
Watch out: The derived value must depend on the key only. The order array adds an indirection when the list is scanned, which costs more than it saves for very small entries. If order does not matter for the scan, go slot by slot
Seen in astc-encoder: 5d00dcd2b0 2026-11-17 Keeps the entries of the endpoint list in place with a separate order array, and stores the normalised axis of each entry. • feb050d8f4 2026-11-17 Stores the decoded endpoints and the projection vector in each entry as well, so that they are not computed for each block. • eb21560c46 2026-11-21 Passes the stored endpoints on to the scoring function, which had decoded them again.
Where it doesn't help: for small entries, about 50 bytes: moving indices ran at only 1.00-1.36x of moving the whole entries; storing the derived values brings most of the gain

### astcenc-029 — Solve inputs with a small value range exactly by table
Lens: lookup-tables · Source: astc-encoder
Principle: If the values of an item span a small range and the format has enough precision, an exact representation may exist. Look each value up in a table from value to code, and fall back to the general search at the first miss.
Why it is faster: The table turns a search into a few lookups per value, and an exact result ends the work for that item. A miss is found early and costs little against the full search.
Applies elsewhere: Web / backend: Encode short enumerations or small number ranges with an exact table before trying general compression. • Native / systems: Use a frame-of-reference code for a page whose value range is small, before other encodings. • Audio / DSP / graphics: Try palette or lossless coding for flat blocks before the transform search. • Embedded: Store a slowly moving signal as a base and small offsets when the range allows it.
Watch out: The table must be built from the decoder's own rounding. Set the size limits where the extra test pays for itself, since on noisy input it always fails.
Seen in astc-encoder: 9fcc53ca49 2026-12-02 Adds an exact fit for grey blocks of up to 30 texels whose values span at most 32 steps, with a table from value to weight and a fallback at any miss. The message says that it improves quality significantly and is still much faster than the full compressor.
Where it doesn't help: for blocks with a value range up to 15: use `brotli-025` (Detect regions that cannot benefit and route them around the expensive stage); a tie, 16.9-44.7x against 17.2-45.1x, but the other needs no test since small spans are always exact • for blocks with a wide value range: it ran at 0.96-1.22x of the plain search

### astcenc-031 — Compute packed sizes from a scale and a divisor in a table
Lens: lookup-tables · Source: astc-encoder
Principle: The size of n values with a fractional number of bits each is ceil(n·a / b), with b depending on the kind of code. Store a and a code for b per level, and use one formula for all.
Why it is faster: A chain of branches by kind is replaced by one table read and a little arithmetic. Size questions are asked for every option in a search, so they are hot.
Applies elsewhere: Web / backend: Store unit price and package size per plan, and use one formula. • Native / systems: Store the scale and shift per size class or instruction format. • Audio / DSP / graphics: Compute frame sizes from a table of ratios for bit rate and sample rate. • Embedded: Store timer prescaler pairs, not branches per clock mode.
Watch out: A division by a variable is slow; with only three divisors, a multiply and shift per entry is faster. Test the formula against the branches for all sizes in use, since rounding up is easy to get wrong. Use a multiply and shift, not a division
Seen in astc-encoder: 3a65a0db86 2021-01-26 Replaces the branches in the computation of sequence sizes by a table with a scale and a code for the divisor 1, 3 or 5.
Where it doesn't help: for small counts, up to about 216 values: use `ffmpeg-069` (Tabulate small-domain math: log2, square root, powers, digit conversion); a table of all sizes gave 2.38-10.9x, scale and divisor at most 1.25-7.51x • for finding the largest level that fits a size: searching with the formula gained nothing, 0.91-1.02x; a table of the answers gave 20.4-24.6x

### astcenc-032 — Test a running error sum at one or two points, not at each step
Lens: branching-fast-paths · Source: astc-encoder · Also: Velox
Principle: A sum of non-negative terms can be abandoned as soon as it passes the limit. Test it at a few fixed points, between straight vector loops, and not after each group.
Why it is faster: Candidates that fail usually fail by a wide margin, so one test in the first part catches most of them. The loops between the tests stay free of horizontal sums and branches.
Applies elsewhere: Web / backend: In nearest-neighbour search over vectors, compare the partial distance with the current worst neighbour after the first block of dimensions. • Native / systems: In a template match, test the running difference after each few rows. • Audio / DSP / graphics: In motion estimation, test the sum of absolute differences after a quarter of the block. • Embedded: In a matching filter on a small processor, test once in the middle and keep both halves as plain loops.
Watch out: The terms must not be negative, and the caller must treat the returned limit as "not better", not as an error value. For short inputs the test costs more than it saves. If early exits are rare in your data, remove the test.
Seen in astc-encoder: a06f1b288f 2026-11-21 Tests the partial weighted error once, after 16 texels, and returns early when it already reaches the worst cost in the full list of best candidates. While that list is not full there is no limit. • Also seen in Velox (velox-029): 1cdbc7b9d9 2026-12-20 The parameter search of the ALP float encoding leaves a pair once it has an exception and its estimate reaches the best at the same scale. The same pairs win, and float encoding takes 2.6 and 3.9 % less CPU time in two rewrites. • fdfbc1c1ad 2026-09-16 Pruning before the search: split positions are kept only where the share of set bits changes between neighbouring bit planes. Planning gets 1.17 times faster in the median with the same bytes; larger thresholds lost real edges, 1.3 % more bytes in one case. • 63d3d46a80 2026-12-20 Adds an optional cache for repeated searches on the same sample; the commit itself does not turn it on in the writer.
Where it doesn't help: for short sums, such as 36 items, or when candidates are about equally good: use `x264-067` (Replace early exits by one kernel that scores every option); it ran at 0.57-1.27x of whole sums; four candidates at once without a test gave 1.05-2.16x

### astcenc-033 — Pick the cheaper end first, then update the best once
Lens: branching-fast-paths · Source: astc-encoder
Principle: When a range shrinks from either end, decide first which end is cheaper to drop, apply that one step, and compare with the best result once.
Why it is faster: Handling both ends in turn doubles the compare-and-select work and touches the same best slot twice. One decision and one update do the same job with a shorter chain of dependent operations.
Applies elsewhere: Web / backend: Decide which side of a sliding window to drop once per step. • Native / systems: Choose the shorter side in a two-ended merge before moving data. • Audio / DSP / graphics: Trim silence from the quieter end in each step. • Embedded: Shed the load with the lowest priority in one decision per tick.
Watch out: Adding a common term can make two different costs equal in floating point, so the tie may fall differently than in the version that compares the sums.
Seen in astc-encoder: 7a9664f254 2026-11-05 Selects the cheaper end first and then updates the best result once, with the same preference for the low end when both are equal. The message counts one instruction less per step and calls the improvement minor.
Where it doesn't help: when many ranges have to be shrunk at once: eight blocks side by side, one in each lane, gave 2.03-2.38x against 1.20-1.46x

### astcenc-034 — Compute the new value with selects and branch once on "changed"
Lens: branching-fast-paths · Source: astc-encoder
Principle: Replace a chain of branches that each apply their own update by two small conditional assignments of the new value. Then run one shared update if the value differs from the old one.
Why it is faster: The simple assignments can compile to selects, so data-dependent mispredictions fall from two or three to at most one. The update code exists once, which also helps the instruction cache.
Applies elsewhere: Web / backend: Compute the next state first, then notify subscribers once if it changed. • Native / systems: Compute the new priority or level with selects before one relink. • Audio / DSP / graphics: Compute the new gain step, then rebuild coefficients once. • Embedded: Compute the target output pattern first and write the port once.
Watch out: At the ends of a range, "previous" or "next" may equal the current value; then no update runs, which is right only if the first form did nothing useful there either. Compilers may turn selects back into branches, so look at the generated code.
Seen in astc-encoder: f707a9d9ed 2026-11-30 Computes the new weight with two simple conditions followed by one update branch, to reduce mispredictions.
Where it doesn't help: for small grids of 16 or 36 entries: one branch tied with two, 0.93-1.07x; only 144 entries from any start gained, 1.16-1.26x

### astcenc-036 — Compare two groupings by xor and popcount, and count each mismatch once
Lens: cpu-microopt · Source: astc-encoder
Principle: Store which items belong to each group as bit masks. The number of items on which two groupings disagree is then a few xor and population count operations. Use the fact that the masks cover every item exactly once to leave out half of them.
Why it is faster: One 64-bit word compares 64 items. With two groups, the second mask is the complement of the first, so swapping the labels turns m mismatches into n minus m, and one population count answers both cases.
Applies elsewhere: Web / backend: Compare feature or permission sets of users as bit sets. • Native / systems: Compare live-register sets or page sets with word operations. • Audio / DSP / graphics: Compare binary image descriptors or segmentation masks. • Embedded: Compare port states or error-correcting code words with one xor.
Watch out: The complement trick needs both masks to cover the same n items and nothing outside them. With three or more groups all label orders must still be tried. Without a population count instruction the count is a dozen operations.
Seen in astc-encoder: 5d54501657 2015-04-28 The first public version already compares the result of a clustering step with every stored pattern through 64-bit masks, xor and bit counts. • 127715bb24 2026-11-13 Uses one bit count and min(m, n - m) for two groups. For three groups it takes the smallest of six counts of the or of two xors, in which each differing texel counts once. • 1092b1d429 2026-11-29 Removes the storage and set-up of the second mask for two groups, which the previous change had left unused.
Where it doesn't help: for 3 or 4 groups in a native build: use `liquiddsp-035` (Correlate binary sequences as packed bits with XOR and popcount); comparing all masks was simpler and no slower, 4.09-4.33x against 3.50-4.14x • if the processor has a byte shuffle: use `faiss-103` (Count bits with a 16-entry shuffle and reduce once); counting bits with a 16-entry shuffle gave 51.1-106x, half of the masks 3.50-19.8x

### astcenc-038 — Convert an integer to a small float through the big float format
Lens: cpu-microopt · Source: astc-encoder
Principle: To turn a 16-bit integer into a 16-bit float, let the hardware convert it to a 32-bit float, then rebias the exponent and shift the bits into place.
Why it is faster: The integer-to-float instruction finds the leading bit and builds exponent and mantissa in one step. This replaces a count of leading zeros and shifts by a different amount per lane.
Applies elsewhere: Web / backend: Use it in WebGL code that fills half-float textures from integers. • Native / systems: Use the same trick to find the integer logarithm of values in vector lanes. • Audio / DSP / graphics: Use it when uploading height maps or audio into half-float buffers. • Embedded: Use it on cores with a float unit but no instruction for half floats.
Watch out: Values that become subnormal in the small format, here those under four, need another path. The shift truncates; rounding needs an added half unit. Larger integers than the mantissa holds are rounded by the first conversion.
Seen in astc-encoder: 654d0d4d76 2026-11-17 Converts 16-bit normalised values to half floats in this way, with a single add and shift, tested over the whole range from 0 to 65,535. Values under four and the largest value keep their special cases.
Where it doesn't help: if the processor has the F16C instruction and the build uses no wide lanes: use `ffmpeg-296` (Use a compiler-native type only when the target executes it in hardware); the instruction gave 25.6-130x, the way through the float format 18.9-54.7x; in native builds both were about equal

### astcenc-039 — Score a small change by its quadratic, not by recomputing the error
Lens: cpu-microopt · Source: astc-encoder
Principle: Moving one parameter by d changes a squared error by 2·d·A + d²·B, where A and B are sums over the affected items. Compute A and B once, and compare as many steps as you like.
Why it is faster: Three full errors for "down, stay, up" become two sums, and the current error is not needed at all. If B depends only on fixed data, it can be stored, which leaves one sum.
Applies elsewhere: Web / backend: Evaluate a move of one item between clusters from sums, not from all distances. • Native / systems: Evaluate swaps in a placement solver by their delta. • Audio / DSP / graphics: Update one codebook gain or one pulse position from correlation and energy. • Embedded: Tune one coefficient at a time from two accumulated sums.
Watch out: Only for quadratic costs, and only while the current errors stay up to date after each accepted step. Clamped values break the formula at the ends of the range. Subtracting nearly equal terms can flip close decisions, so a small quality change is normal.
Seen in astc-encoder: 3184885d6c 2026-11-05 Replaces three complete errors per affected texel by the two coefficients. The message gives about 3.5%, 2.5% and 2% better speed for fast, medium and thorough, with minor differences in quality from the changed rounding. • 42062dbafc 2026-11-24 Uses the form d * (2 * A + d * B) in more places, with B computed in advance for each partition when the weights are not interpolated. • f1734d4eb3 2026-11-30 Precomputes the sums of contributions and squared contributions when the error scale is constant.
Where it doesn't help: for grids in which few items touch an entry, such as 144 entries: it tied with recomputing the change over only the touched items, 118-148x against 86.2-152x

### astcenc-040 — Derive complementary sums after the loop
Lens: cpu-microopt · Source: astc-encoder · Also: FLAC
Principle: If two weights add up to one, most of the sums with the second weight follow from those with the first and from the plain totals. Accumulate the smallest set in the loop, and derive the rest once at the end.
Why it is faster: Each accumulator dropped saves a multiply and an add per item and a register. The derivation runs once per group.
Applies elsewhere: Web / backend: Derive failures from totals and successes, not from a second counter per event. • Native / systems: Derive the sums of one side of a split from the parent and the other side in decision trees. • Audio / DSP / graphics: Derive the side energy from total and mid, or the foreground moments from total and background. • Embedded: Keep count, sum and sum of squares, and derive the rest when a report is due.
Watch out: The difference of large, similar sums loses digits in single precision; check the worst case, such as weights all close to one. The derived value can come out slightly negative where the direct sum cannot.
Seen in astc-encoder: b26bfead8e 2026-11-05 Moves the moments and the complementary colour vector out of the texel loop, at the cost of small differences in rounding. • c21a1d2823 2026-11-24 Does the same for blocks with two sets of weights, and takes the total from the block mean. • Also seen in FLAC (flac-058): 35306a812b 2022-08-19 Added a window function that analyses a block whole and in ever smaller parts. The autocorrelation of the whole block is kept; for a part only the part is windowed, and the counterpart "whole without this part" is obtained by subtraction without another pass. The same tapers are reused for the parts. Presets 6 to 8 were switched to it. • 29a28338c3 2014-08-10 The earlier windows that select a part of the block or cut a part out of it, each of which needs its own pass over the samples.
Where it doesn't help: when the sums are computed in vector lanes: it nearly tied with making all five sums, 1.68-4.97x against 1.63-4.61x • for thousands of weights close to one in 32-bit floats: the fit was up to 32 times less exact

### astcenc-042 — Round to integers so that float sums are exact in any order
Lens: cpu-microopt · Source: astc-encoder
Principle: A 32-bit float holds every integer up to 2 to the power 24 exactly. If the values are integers and the largest possible sum stays within that range, every partial sum is exact, so items may be added in any order with any lane count.
Why it is faster: Results stay identical across vector widths without a fixed, narrow order of accumulation. Full-width accumulators and one reduction at the end become allowed.
Applies elsewhere: Web / backend: Sum money as whole cents, so that parallel sums agree. • Native / systems: Accumulate in scaled integers when threads split the work in changing ways. • Audio / DSP / graphics: Sum pixel or sample values as integers before converting for the mean. • Embedded: Use the float unit as an exact 24-bit adder where integer adds are slow or absent.
Watch out: One value or item over the limit breaks the promise silently, so assert the bound. Rounding changes the data by up to half a unit. Products and squares leave the range at once.
Seen in astc-encoder: 42174d4f9e 2026-12-14 Rounds the texel values, which lie in 0 to 65,535, after loading. At most 216 of them are added, so the sums stay within 2 to the power 24, and the message concludes that any order gives the same result. It adds reductions that sum two, three or four vectors at once.
Where it doesn't help: for short lists, about 16 numbers: a plain loop ran up to 7.69x faster • when the values must first be rounded inside the loop: the gain for long lists fell from 17.6-30.9x to 6.91-15.8x

### astcenc-043 — Find the extremes once if the mapping keeps the order
Lens: cpu-microopt · Source: astc-encoder
Principle: A mapping that never decreases sends the smallest input to the smallest output. To find the extremes of the mapped values for many scales and offsets, compute the minimum and maximum of the input once and map only those two.
Why it is faster: The search for a minimum leaves the inner loop, together with the logic that restarts a sum whenever a new minimum appears. The set-up is one pass over the data for all steps.
Applies elsewhere: Web / backend: Compute an axis range once and transform it on zoom. • Native / systems: Keep zone minimum and maximum in raw values, and map the query bounds through the same function. • Audio / DSP / graphics: Find the peak once, and derive the peak after a gain change. • Embedded: Convert the alarm limits into raw sensor units, not every reading into degrees.
Watch out: Rounding and clamping keep the order, but a wrapping cast does not. A negative scale swaps the two ends. The mapping of the minimum must use exactly the same operations as that of the items.
Seen in astc-encoder: 33082c288a 2024-11-09 Computes the smallest and largest weight before the loop over the steps and removes the restarts. The message gives about 0.7% less time for 4x4 blocks and 1.2% for 6x6 and larger at -thorough, with little gain at -fast.

### astcenc-045 — Approximate atan2 with one division and a short formula
Lens: cpu-microopt · Source: astc-encoder
Principle: Direction estimates often need an angle to only two or three digits. Apply a short rational formula to the ratio of the smaller to the larger component, and fix up the octant.
Why it is faster: The library function handles all special cases with full precision and is often not vectorised. With min and max choosing the ratio, one division and no branches remain, and all lanes follow the same path.
Applies elsewhere: Web / backend: Use it for swipe directions or map headings, where a degree is enough. • Native / systems: Use it for bucketing vectors by direction. • Audio / DSP / graphics: Use it for gradient orientation, stereo position or phase displays. • Embedded: Use it for a compass or motor angle on a processor without fast trigonometry.
Watch out: Both components zero gives zero divided by zero; exclude or guard it. The squares can overflow or vanish for extreme inputs. Measure the effect on the final result, not only the error of the angle.
Seen in astc-encoder: 240bec3f0f 2020-01-12 Replaces the library atan2 by an approximation with the term z / (1 + 0.28 * z * z). • 19ef6ffce8 2026-11-24 Adds a version for a known input range that uses the minimum and maximum of the two sizes and selects, with one division and no special cases.
Where it doesn't help: when an error of 5 thousandths of a radian is too large: use `volk-050` (Vectorize inverse trigonometry by folding arguments with reciprocals and odd polynomials); a polynomial in 8 lanes was up to 2,400 times more exact at 15.5-64.4x, against 22.2-94.7x here

### astcenc-050 — Multiply probabilities and take one logarithm
Lens: cpu-microopt · Source: astc-encoder · Also: Cycles
Principle: The cost of several independent symbols is the sum of their logarithms, which equals the logarithm of the product of the ratios. Multiply first, and call an approximate logarithm once.
Why it is faster: One division and one logarithm serve all symbols. If counts are small and there are few symbols, the products stay well within the range of a float.
Applies elsewhere: Web / backend: Combine likelihood ratios of a few features before one logarithm. • Native / systems: Estimate the entropy of a record header in a compressor in this way. • Audio / DSP / graphics: Estimate the bits of a pair of symbols in rate decisions. • Embedded: Use one table lookup for the logarithm of the final ratio.
Watch out: Products of many terms overflow or underflow, so split them into groups. An approximate logarithm is fine for ranking, but do not use it to size buffers. For decay along a path, add the exponents; for an early end, compare the sum with the logarithm of the limit.
Seen in astc-encoder: 5d00dcd2b0 2026-11-17 Estimates the cost of the first two bytes of a block from two histograms with this product and one approximate logarithm. It halves all counts every 256 updates, so that the statistics follow recent blocks. • Also seen in Cycles (cycles-042): 70c02f1479 2014-08-14 The transmittance of varying volumes for shadow rays sums the exponents and calls the exponential function every 8th step and at the end. The message gives about 5% on a cube with a wave texture. The optional ray marching for volumes in the current source still tests every 8th step.
Where it doesn't help: for costs from integer counts that fit a table, up to about 4096: use `ffmpeg-069` (Tabulate small-domain math: log2, square root, powers, digit conversion); tables of logarithms gave 3.26-5.11x, the product 2.41-3.52x • for long products of factors between 0.000001 and 1: use `sleef-027` (Keep the exponent as a separate whole number during a long calculation); keeping the exponent separate ran 1.00-1.26x faster, in 4 lanes 1.21-9.51x • for light through a medium whose density is cheap to compute: one exponential for every 8th step ran at 0.30-1.05x of one at each step

### astcenc-052 — Turn off unneeded float guarantees one by one
Lens: compiler-build · Source: astc-encoder
Principle: Strict float results do not require every float guarantee. Keep the order of operations fixed, but tell the compiler that nobody reads float exceptions or the error variable of math functions.
Why it is faster: If a trap could happen at any operation, the compiler may not speculate or vectorise conditional code. If a square root may set an error variable, it needs a branch and a library call. Neither affects the values.
Applies elsewhere: Web / backend: The WebAssembly toolchain accepts the same flags. • Native / systems: Check with the compiler's vectorisation report which guarantee blocks a loop. • Audio / DSP / graphics: Use these two flags where full fast-math would change the sound or image. • Embedded: They also let the compiler use the hardware square root on small cores.
Watch out: Code that enables float exceptions or reads the error variable needs the guarantees. The effect of a flag can change between compiler versions, so run a speed test on each compiler you support.
Seen in astc-encoder: 2bed807e63 2026-11-08 Sets -fno-trapping-math explicitly after -fno-unsafe-math-optimizations. The message says that some Clang versions switched trapping on with the latter flag, which cost 15-20% since release 5.4, and that the change restores it. • 195c77cd0f 2026-04-17 The earlier change that brought in the flag, to avoid warnings of newer Clang versions. • 6a1adc9762 2026-04-30 Adds -fno-math-errno for GCC and Clang.

### astcenc-057 — Assign items to the nearest centre with lanes of items
Lens: simd · Source: astc-encoder
Principle: Keep the coordinates in one array per axis, compute the distance from one centre to many items at once, and select the smaller distance and its index per lane. Loop over the centres outside the lanes.
Why it is faster: Every lane does useful work, where a vector per item leaves lanes empty and needs a horizontal sum. The select replaces a branch that random data mispredicts.
Applies elsewhere: Web / backend: Assign points to regions or users to segments over typed arrays. • Native / systems: Assign vectors to the lists of an inverted-file index. • Audio / DSP / graphics: Map pixels to a palette, or vectors to a codebook. • Embedded: Classify samples against a few prototypes with the dual multiply unit.
Watch out: The snippet loops over all items per centre; the project keeps the group of lanes in registers and loops over the centres inside. That form saves the store and reload of the running best. The sum must be formed in the same order if results have to match bit for bit.
Seen in astc-encoder: e90c039ea4 2026-11-08 Computes the distances for a vector of texels at a time from the existing arrays per channel. It keeps the order of the weighted sum and the rule that the first cluster wins ties. The message gives about 1% less compression time for a photo set with AVX2.
Where it doesn't help: if squared lengths can be prepared, so that distances become products: use `faiss-016` (Turn all-pairs distances into a matrix product plus norms); lengths and products were mostly a little faster, 5.13-35x against 5.22-30.6x

### astcenc-066 — Let the load widen narrow data
Lens: simd · Source: astc-encoder
Principle: Store tables in the narrowest type, and use loads that extend each element to the lane width in the same instruction. To build one index vector from several lists, copy the 4 bytes of each list with one 32-bit load.
Why it is faster: A separate load and two widening steps become one instruction. Copying four bytes at a time replaces lane inserts across the register, which are slow.
Applies elsewhere: Web / backend: Read packed bytes through a 32-bit view and split them once. • Native / systems: Use sign- or zero-extending loads for columns stored in few bits. • Audio / DSP / graphics: Load 8-bit pixels straight into 32-bit lanes before converting to float. • Embedded: Use the byte-to-halfword unpack instructions on packed sensor data.
Watch out: The word load reads four bytes, so each list needs padding at its end. In a language with aliasing rules, copy through a fixed-size memory copy, not through a cast pointer.
Seen in astc-encoder: 44e3b94bea 2024-08-07 Uses the loads of SVE that widen bytes to lanes. The message gives 1-5% on one server core, growing with the block size. • 46ca211143 2026-12-14 Collects texel indices for several candidates as bytes, with a 4-byte copy for each, and no longer widens them first. The message calls it beneficial on most targets and explains why it also helps with 16 lanes.
Where it doesn't help: for long rows of bytes in a native build: it ran at 0.23-1.07x of the plain loop that the compiler vectorised • for 4 bytes from each of 4 lists in 4 lanes: it tied with inserting single bytes, 0.95-1.03x

### astcenc-071 — Interpolate byte weights with a byte lookup and a dot-product instruction
Lens: simd · Source: astc-encoder
Principle: Keep grid values and tap weights as bytes. Look up the four values of an item with one shuffle and combine them with one instruction that multiplies four byte pairs and adds them.
Why it is faster: Each 32-bit lane does four multiplies and three adds at once, in place of four gathers and four float operations. The tables shrink to a quarter.
Applies elsewhere: Web / backend: Use the relaxed dot product of WebAssembly for small image filters. • Native / systems: Use it for quantised vector similarity and small matrix products. • Audio / DSP / graphics: Use it for bilinear scaling and short filters on 8-bit samples. • Embedded: Use the dual or quad multiply instruction with packed bytes.
Watch out: On some instruction sets the pair sums saturate at 16 bits, which these small weights avoid. Signed and unsigned operands sit in fixed positions. Do not write narrow and read wide right after.
Seen in astc-encoder: 0a3a099e82 2026-11-30 Introduces the integer form with byte lookups and dot products. The message says that it is faster, but by less than expected, because loading weights just written in small pieces with one wide load causes large store-forwarding penalties. • 81711744eb 2026-11-30 Uses the same form with four taps when weights are unpacked, in place of a loop over a variable number of taps. • 740badb7ae 2026-11-30 Changes the tables of ideal weights from floats to bytes from 0 to 255, which the message calls four times finer than real weights.
Where it doesn't help: if the processor has VNNI and many items are computed at once: use `ffmpeg-168` (Use integer dot-product instructions, and split kernels so each half can use the best instruction set); 64 entries at a time gave 8.20-15.9x, this 5.94-11x • when every item has its own grid entry, so nothing is interpolated: use `dav1d-024` (Split a filter by which parameters are zero and simplify each version); leaving out the identity steps gave 13.9-19.6x against 5.94-11x • without a dot-product instruction: use `pcsx2-193` (Use a byte shuffle as a 16-entry lookup table); a tie: looking up tap by tap in registers gave 4.39-11.3x and is simpler

### astcenc-074 — Sort a table so that each subset you need is a prefix
Lens: memory-layout · Source: astc-encoder
Principle: If different phases loop over different subsets of a table, and the subsets nest, store the entries in bands from the smallest subset to the rest. Each phase then loops from zero to its own count.
Why it is faster: The filter test per entry disappears, and each phase touches one contiguous range. The nested counts are a few integers.
Applies elsewhere: Web / backend: Order routes or rules so that the ones for anonymous users come first. • Native / systems: Keep live objects at the front of a pool and swap at the border. • Audio / DSP / graphics: Order draw items by pass, and mixer channels by "active" first. • Embedded: Order the device list so that the ones polled at every tick form a prefix.
Watch out: Works for nested subsets only; subsets that overlap need index lists. Anything that stored a position in the old order needs a remap, and tie breaking may change with the order.
Seen in astc-encoder: f05c858051 2021-06-14 Builds the block modes in two passes, so that the modes that are always searched come first and form a prefix. • ed8ff199d8 2022-04-03 Extends this to bands of modes with a count for each, and orders the grids in the same way. • cf1a817aa7 2022-04-03 Orders the partition table in bands too: the entries used in the search come first, with one count for them and one for all.
Where it doesn't help: when the subsets do not nest, or memory for copies does not matter: use `entt-049` (Pair a sparse index with a packed array so lookup and iteration are both cheap); a packed table for each phase was equally fast, 1.29-9.23x against 1.25-9.55x, and allows any subset

### astcenc-077 — Pack a two-dimensional table by its real row length
Lens: memory-layout · Source: astc-encoder
Principle: If the largest number of columns and the largest number of rows never occur together, a fixed two-dimensional array is mostly empty. Store rows back to back with the stride of this instance.
Why it is faster: The table takes the real product and not the product of two maxima. More of it fits in the first cache level, and lines hold no unused padding.
Applies elsewhere: Web / backend: Store ragged rows in one typed array with a stride per block. • Native / systems: Use it for adjacency lists of bounded degree and for page directories. • Audio / DSP / graphics: Use it for polyphase filter banks whose length depends on the ratio. • Embedded: Use it to fit several configurations into one shared buffer.
Watch out: The stride becomes a variable, so index arithmetic needs a multiply that a power of two avoided. For vector loops round the stride up to whole vectors. One very long row brings the waste back; offsets per row then help.
Seen in astc-encoder: 3830c92803 2026-12-14 Packs the tables of texels per weight densely, because the largest number of weights and the largest number of texels per weight never occur together. It also stores the largest texel count of each group of weights, which was found again at each use. The message says that the tables shrink substantially with fewer first-level cache misses.
Where it doesn't help: for tables in which one row is much longer than the others: use `duckdb-063` (Store variable-length values as one byte blob plus an offsets array; derive what you can); an offset array without gaps took 504-565 bytes for each table against 1170-5650, at 0.89-1.19x of the starting speed • when speed is the goal and the tables fit in cache: it changed little, 0.96-1.25x

### astcenc-078 — Drop a pre-joined copy if following the index is cheap
Lens: memory-layout · Source: astc-encoder
Principle: A table that stores data[index[i]] for every i saves one indirect load, but adds memory for each instance. When many instances are visited, remove the copy and follow the index.
Why it is faster: The extra load hits the first cache level and costs a few cycles. The removed copy caused cache misses that cost far more, as well as set-up time.
Applies elsewhere: Web / backend: Store ids in lists and look names up, when the lists are many and the names few. • Native / systems: Drop denormalised columns that push the working set out of the cache. • Audio / DSP / graphics: Index into one shared window table, not a copy per stream. • Embedded: Remove tables that a multiply can replace when flash wait states dominate.
Watch out: This is the reverse of merging two lookups into one table; which one wins depends on how much memory is touched. Small benchmarks favour the copy, so measure with the full set of tables in use.
Seen in astc-encoder: d5aff7f6b9 2023-01-02 Removes such joined arrays. The message says that the plain form is marginally slower on perfect memory, but that better caching offsets the loss, and that set-up time and memory fall, most of all for large blocks.
Where it doesn't help: while the tables fit the caches: the joined copy ran up to 1.28x faster • if several tables share the same values and weights: use `zstd-067` (Fold everything derived from a lookup into the table entry itself); multiplying the shared values once gave 1.24-2.69x over the joined copy

### astcenc-081 — Do not overwrite the input during a trial, so nothing must be restored
Lens: memory-layout · Source: astc-encoder · Also: libjxl
Principle: If a trial writes its reconstruction over the working copy of the input, every trial must begin with a fresh copy. Compute the comparison value by value and leave the input alone.
Why it is faster: The copy before each trial and the write of the output both vanish. The error is computed while the reconstructed value is still in a register.
Applies elsewhere: Web / backend: Validate a change set against the state without cloning the state for each attempt. • Native / systems: Evaluate moves in a solver without applying and undoing them. • Audio / DSP / graphics: Compute the distortion of a mode in the reconstruction loop. • Embedded: Saves a whole buffer where memory is short.
Watch out: If later code reads the working copy in its converted form, it must now read the source or convert back. Such round trips are where the small changes come from. If a trial has to write, give it a second buffer and swap the buffers when it wins; measuring without writing is faster still.
Seen in astc-encoder: 6369d2ddf7 2020-10-30 Removes the second copy of the block and computes the error of a trial directly. The message puts the overhead at 10-15% for the fast searches; the measured quality is identical for normal images, with minor changes for HDR images. • Also seen in libjxl (libjxl-029): 0c2500dbe7 2025-07-14 The search for the best reversible colour transform applied each one in place and then inverted it. It now keeps the three original channels aside and writes the candidates into the image. `CHANGELOG.md` lists it with other work as up to 4x faster for forward colour transforms and upsampling.
Where it doesn't help: when most trials are clearly worse than the best one: leaving a trial as soon as it has lost gave 2.43-3.71x, whole trials 1.47-1.88x • for many settings tried on a whole picture: use `meshopt-031` (Decide per-stream settings from a sample of blocks); letting every eighth part decide gave 6.01-16x, measuring without writing 1.30-2.60x

### astcenc-087 — Seed the history of each work item from samples of its own data
Lens: concurrency · Source: astc-encoder
Principle: Algorithms with a history, such as recently used values or adaptive counts, block parallel work, because each part needs the state after the one before. Let each work item start with a history built from a small random sample of its own range.
Why it is faster: Work items become independent, so any thread can take any of them, and the output does not depend on the thread count. The sample avoids the poor decisions of an empty history at the start.
Applies elsewhere: Web / backend: Warm per-shard caches or rate estimates from a sample of the shard. • Native / systems: Prime the dictionary of independent compression frames from their own data. • Audio / DSP / graphics: Start the adaptive model of each slice from a table chosen by a quick look at the slice. • Embedded: Start a filter from the average of a few readings, not from zero.
Watch out: Smaller work items mean more parallelism and more lost history. The random seed must not depend on thread or time, or the output changes between runs. The seed formula of the snippet is an example.
Seen in astc-encoder: 5d00dcd2b0 2026-11-17 Processes up to 4,096 blocks per work item. Each pass over an item resets the lists and the histogram, and fills them from up to 64 randomly chosen blocks of the item, with a seed made from its start position and the pass number.
Where it doesn't help: for large parts, such as 4096 settings each: it saved at most 0.5% against an empty history; parts of 64 gained

### astcenc-092 — Spend a smaller search budget on easy items
Lens: scheduling · Source: astc-encoder
Principle: When an early result is already close to the target, cap the rest of the search. The full budget goes to the items that are far from it.
Why it is faster: The gain still possible on an easy item is small, while its search costs as much as that of a hard one. Item counts are usually dominated by easy ones, so a cap there moves the total.
Applies elsewhere: Web / backend: Give a page that already meets its size target fewer optimisation rounds. • Native / systems: Spend fewer solver restarts on a function with low register pressure. • Audio / DSP / graphics: Give flat or static blocks a smaller motion search range. • Embedded: Run the short version of a detector when the first stage reports a clear signal.
Watch out: Choose the threshold from a plot of gain against first error, not by guess. It depends on the item size, as the limit on the texel count shows.
Seen in astc-encoder: f39d8d9ef7 2026-12-03 Limits the partition search to 48 candidates for blocks of up to 36 texels whose error so far is within 40 times the target, at the thorough preset and higher.
Where it doesn't help: when most items are hard, such as noise: it gained nothing, 0.98-1.09x, against 1.77-1.91x on a mixture

### astcenc-095 — Merge the fields of a group and write them at once
Lens: compression · Source: astc-encoder
Principle: If a group of values is stored as alternating short fields, split the writer by kind of group before the loop. Combine neighbouring fields into one word, so that a group takes a few writes.
Why it is faster: Each call of a bit writer reads, shifts, masks and stores. Merging fields cuts the number of calls, and the split by kind removes branches from the inner loop. No temporary arrays are needed.
Applies elsewhere: Web / backend: Build header words with shifts, and write them once. • Native / systems: Assemble instruction or packet fields in a register, then store. • Audio / DSP / graphics: Merge sign, exponent and mantissa codes into one write in entropy coders. • Embedded: Compose a register value first, then do one bus write.
Watch out: The merged width must fit the writer's limit. The last, partial group writes fewer code bits, so it needs its own path. Values with stray high bits must be masked, or they damage the next field.
Seen in astc-encoder: 497e2705f0 2021-01-29 Splits the integer sequence encoder by the three kinds of groups, removes its temporary buffers, unrolls whole groups, and packs the low bits of a value with the bits of the group code that follow it.
Where it doesn't help: when several writes per group remain, such as five: use `x264-094` (Accumulate coder output and flush whole bytes); keeping the bits in a register gave 1.42-1.80x, merged fields 1.11-1.48x • if the whole group fits in one word: a single write for it gave 1.87-4.52x, merging only neighbouring fields 1.11-1.48x

### astcenc-097 — Move the last wide load back so that it stays in the buffer
Lens: compression · Source: astc-encoder
Principle: Near the end of a short buffer, load the last full word that lies inside it, and correct the shift for the bits skipped. Only buffers shorter than a word need a slow path.
Why it is faster: The wide load works for every group, so no byte loop is needed at the end, and no padding is demanded from the caller. The correction is one minimum and one subtraction.
Applies elsewhere: Web / backend: Read with a data view at the smaller of the offset and length minus 8. • Native / systems: Use it in string compares, hashes and varint readers at the end of a page. • Audio / DSP / graphics: Use it for the last block of a bitstream reader. • Embedded: Use it with 32-bit loads at the end of a packet.
Watch out: The shift plus the count must stay within the word: with 8 bytes and a start bit up to 7, at most 57 bits are safe in the general case. Assumes a little-endian load.
Seen in astc-encoder: 2349416c21 2026-11-17 Uses this in the decoder for plain bit fields: the byte offset is limited to eight bytes before the end of the input, and the bit offset is corrected. Shorter inputs are read in pieces.
Where it doesn't help: in a baseline build: use `libdeflate-077` (Read virtual zeros past the end and check for overread once); reading virtual zeros past the end gave 1.76-7.88x, moving the load back 1.25-5.71x • if the width is one of a few known values: use `highway-063` (Compile an additional version in which a run-time size is a constant); a version compiled for each width gave 2.88-31x, moving the load back at most 1.25-7.66x

### astcenc-098 — Compare parts of a packed block through a mask
Lens: compression · Source: astc-encoder
Principle: If two fields of a packed block together fill it, such as "top n bits" and "the rest", build a mask from n and compare or combine blocks with bitwise operations. No field has to be decoded.
Why it is faster: A 128-bit block is two machine words, so a comparison of either part takes a few operations. Combining the endpoints of one block with the weights of another is one "and" per part and one "or".
Applies elsewhere: Web / backend: Compare network prefixes with a mask made from the prefix length. • Native / systems: Compare keys that ignore a version or flag field in one operation. • Audio / DSP / graphics: Reuse the header of one packed block with the payload of another. • Embedded: Match message identifiers through mask and value, like a bus filter.
Watch out: The field borders must be the same in both blocks: here only blocks with the same number of weight bits can be combined. Word order matters if the mask is built from bytes.
Seen in astc-encoder: 5d00dcd2b0 2026-11-17 Handles blocks as two 64-bit words with a mask made from the number of weight bits, to search lists for equal weights or equal endpoints and to combine parts of two blocks.
Where it doesn't help: if a mask is built for each part instead of one for the whole block: it gave only 1.4-2.74x, against 4.07-7.87x with one mask • for searching a list in which most blocks already differ in the upper word: testing that word first gave 4.85-12.9x against 4.07-7.87x

### astcenc-101 — Clamp a vertical filter once per row, not per pixel
Lens: signal-processing · Source: astc-encoder
Principle: For the vertical pass, the number of rows cut off at the top or bottom is the same for all pixels of a row. Compute the kernel range and the correction factor before the loop over the row.
Why it is faster: The inner loops run over whole rows in lanes with no test. The division by the sum of the used weights becomes one multiply with a value computed once per row.
Applies elsewhere: Web / backend: Compute the visible row range once per scroll event, not per cell. • Native / systems: Hoist boundary handling in stencils to the outer dimension. • Audio / DSP / graphics: Use it for vertical blur, scaling and matrix-form filters. • Embedded: Use it to filter line by line with a few line buffers.
Watch out: The order of the loops matters: walk along the row inside, or each step misses the cache. Multiplying by the reciprocal rounds differently from dividing.
Seen in astc-encoder: 5d00dcd2b0 2026-11-17 Computes the kernel range and the scale once per row in the passes along the second and third axis.
Where it doesn't help: for many taps on long rows, such as 17 taps on 2048 pixels: use `libvips-059` (Put the loop over filter taps outside and a block of pixels inside); one tap for 256 pixels at a time gave 25.6-51.4x, the clamped kernel 20.6-22.7x

### astcenc-104 — Fix the shape of float accumulators to get equal results on all targets
Lens: platform · Source: astc-encoder
Principle: Float sums depend on the order of additions. Define one shape, for example four partial sums and a fixed final order, and let wider vectors fold into it. Give this accumulator its own type.
Why it is faster: Outputs match bit for bit on every machine, so tests can compare exact results and caches can be shared. The cost is visible in one place, and one switch removes it for builds that do not need it.
Applies elsewhere: Web / backend: Fix the order of reductions when server and client must agree on a computed value. • Native / systems: Use it for reproducible builds, simulations and distributed checksums of floats. • Audio / DSP / graphics: Use it for golden-image tests across machines. • Embedded: Use it when a host model must match the device exactly.
Watch out: The compiler must not fuse multiply and add or reorder sums on its own. Math library functions differ between platforms too. Bit-equal results on one compiler version are not a promise for the next.
Seen in astc-encoder: 75fddf3e63 2021-02-25 Makes the scalar, 4-lane and 8-lane builds give equal output with accumulators that are always four wide. The message measured a loss of about 2% for 6x6 blocks at -thorough from one part of the first version, a rounding of loop counts. • 873824ab74 2021-02-25 Removes that rounding of the loop counts. • 1af6398950 2022-04-24 Gives accumulators their own type, so that the width can be changed in one place. • d705270606 2022-04-24 Adds a build without this guarantee, to measure its cost. The message gives 1% better speed with AVX2.
Where it doesn't help: for short lists, such as 5 or 16 numbers: it ran at 0.35-1.15x of one plain chain • if the values are whole numbers and the sum stays below 2 to the power 24: use `astcenc-042` (Round to integers so that float sums are exact in any order); exact sums gave 17.6-30.9x with equal results everywhere, the fixed shape 3.91-4.85x

### astcenc-105 — Make threads span all processor groups on big machines
Lens: platform · Source: astc-encoder · Also: Stockfish
Principle: Some systems put logical CPUs into groups of at most 64, and a process may start with only one group. Count the CPUs of all groups, and assign threads to groups explicitly.
Why it is faster: Without this step, half or more of a large machine stays idle while the program believes that it uses every core.
Applies elsewhere: Web / backend: Check that a server runtime sees all CPUs of its host or container. • Native / systems: Set the affinity for each group, and prefer memory of the same node. • Audio / DSP / graphics: Check render farm nodes with many cores for idle groups. • Embedded: The same question arises with several clusters of cores: check that the scheduler uses each one.
Watch out: Newer versions of the system spread threads over groups by default, so test before adding code. Build affinity masks in 64-bit arithmetic: a shift of a 32-bit one is wrong for 32 CPUs or more in a group. Container limits must still be respected.
Seen in astc-encoder: 9372b7cda7 2023-11-24 Counts processors over all groups on Windows and sets the group of each worker thread, so that the command line tool can use more than 64 cores. • Also seen in Stockfish (stockfish-140): 0d9a9f5e98 2016-11-22 Assigns threads to processor groups on Windows, where a process was limited to 64 logical processors. On a machine with 88 hardware threads the gain between 44 and 88 threads is about 30%. • a169c78b6d 2024-05-17 Replaces this by a general scheme that distributes threads over memory nodes and binds them on Linux and Windows.
