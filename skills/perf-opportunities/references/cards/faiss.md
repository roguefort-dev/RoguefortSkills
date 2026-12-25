# Faiss — technique cards (72)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### faiss-NNN " faiss.md

### faiss-001 — Add a matrix-vector path for a batch of one
Lens: algorithms · Source: Faiss · Also: Eigen, OpenBLAS
Principle: A general matrix product packs its inputs into a friendly layout, and that cost is spread over many right-hand sides. For a single vector the packing can exceed the useful work. Detect the case and call a matrix-vector routine.
Why it is faster: Packing touches every element of the matrix once, which is as much memory traffic as the product itself. The matrix-vector routine reads the matrix in place. The test for a batch of one costs nothing.
Applies elsewhere: Web / backend: Give single-request inference its own path beside the batched one. • Native / systems: Skip sorting or indexing steps when a batch holds one element. • Audio / DSP / graphics: Apply one frame's transform without preparing a block pipeline. • Embedded: Provide a direct routine for one-shot transfers next to the queued one.
Watch out: Test both paths against each other, because the single path is easy to forget when the interface changes. Also test for a single row, a single number and an empty input before the general routine starts.
Seen in Faiss: 0236390f2f 2026-07-16 A linear transform always called the matrix product. For single queries, packing took 12.2% of cycles against 2.7% for the actual kernel, so a matrix-vector call was added. • Also seen in Eigen (eigen-037): cf12474a8b 2020-11-12 Products that turn out to be inner products use a dot product. The message shows 13.3 ns falling to 4.6 ns for length 1 and gains up to 32k elements. • d920d57f38 2016-01-12 Contraction of a 2-D with a 1-D tensor became at least 3 times faster, according to the message. • 902713db0e 2026-04-26 Sends all tensor contractions whose result is a vector to the matrix-vector kernel, for four layouts. • 32fa4e7aab 2026-12-08 A triangular solve with a single right side uses the vector solver. • Also seen in OpenBLAS (openblas-002): 3db5dbc88e 2024-07-31 Matrix products where one outer dimension is 1 are forwarded to the matrix-vector product. • cb48505251 2024-10-24 On 64-bit ARM the forwarding is limited to the cases that the matrix-vector routine handles efficiently. • 5bc2a45c49 2026-10-13 Complex products get the same forwarding, with modes for a conjugated vector.

### faiss-003 — Accept any split point in a range when partitioning
Lens: algorithms · Source: Faiss · Also: Git
Principle: If a buffer must shrink to roughly k items, do not insist on exactly k. Give the partition a range of acceptable counts. Search for a threshold by counting, stop as soon as the count is in the range, and compact once.
Why it is faster: Finding the exact k-th value needs further rounds of narrowing. With slack, a sampled guess is often good after a few counting passes. Counting and compaction have no data-dependent branches and vectorise well, which suits this shape.
Applies elsewhere: Web / backend: Trim caches to a size range rather than to an exact size. • Native / systems: Choose splitters in sample sort with a tolerance. • Audio / DSP / graphics: Pick a noise threshold that keeps roughly a target number of coefficients. • Embedded: Drop old log entries down to a low-water mark.
Watch out: Ties can make the range unreachable by threshold alone. Keep a counted share of the ties, and treat qmin = 0 and qmax >= n before the loop. When halving a graph for a search, a split within 0.1% of the middle costs no extra step; use exact values for small inputs.
Seen in Faiss: e1adde0d84 2020-11-04 Introduced the fuzzy partition with the reservoir: a shrink may keep any number between k and the midpoint of k and the capacity. • 6d0bc58db6 2020-12-03 Added vectorised counting and compaction for 16-bit values. • Also seen in Git (git-029): 0afcea70b1 2020-11-12 Accepts a commit within about 0.1% of the middle. In 1,000 random searches on the history of Git itself, the start was over three times faster in 456 cases; 146 searches needed one more step and 149 one less.
Where it doesn't help: for 16-bit values, compared with the selection of the library: it ran at 0.47-1.38x; gains over 1.05x came only with 20,000 or more items

### faiss-004 — Select approximate top items in parallel lanes, then merge
Lens: algorithms · Source: Faiss
Principle: When a small loss is acceptable, split the input into interleaved buckets, one per lane, and keep only the best N of each bucket. The bucket winners then go into the real heap. The result is exact unless one bucket holds more than N of the true top items.
Why it is faster: Each lane needs only compare and blend instructions, with no branches and no heap. The heap sees a few dozen values and not thousands. More buckets or a larger N raise accuracy and cost.
Applies elsewhere: Web / backend: Preselect ads or documents before a precise ranker. • Native / systems: Choose approximate eviction victims by sampling one per set. • Audio / DSP / graphics: Pick candidate codewords in a beam search encoder. • Embedded: Find near-maximal peaks with a fixed amount of work.
Watch out: Neighbouring inputs land in different buckets, but periodic data can concentrate the best items in one lane. Offer an exact mode and measure recall.
Seen in Faiss: b9bf2490a3 2023-01-03 Added bucketed selection with several bucket counts and depths, offered as optional modes for the beam search of residual quantisers. • bbab020925 2023-01-06 Compared value and index when merging, to keep the order that sequential insertion would have produced.
Where it doesn't help: when the exact best items are needed: with one item kept in each of 32 buckets only 70% to 90% of the true top 10 were found; three for each bucket found all

### faiss-006 — Replace the heap by counters when distances are small integers
Lens: algorithms · Source: Faiss
Principle: If scores can only take a small number of integer values, keep one list per value, each limited to k entries. Track the largest value that can still matter, and lower it as soon as k smaller items exist. The final result comes out sorted by reading the lists in order.
Why it is faster: An insertion is a store and an increment, with no comparisons against other entries. The threshold falls by itself as counts grow. Memory is the number of values times k, which is fine for Hamming distances and poor for wide ranges.
Applies elsewhere: Web / backend: Rank by star rating or small priority classes. • Native / systems: Schedule by bucketed priority instead of a heap. • Audio / DSP / graphics: Select blocks by quantised error level. • Embedded: Keep recent events by severity in fixed arrays.
Watch out: Memory grows with the value range times k for every concurrent query. Go back to a heap for long codes with large k.
Seen in Faiss: 6880286ea0 2018-07-06 Added a counter-based state per query for binary codes: per-distance lists, a threshold, and running counts below and at the threshold.
Where it doesn't help: for a small k such as 10 in a baseline build: it ran at 0.71-1.03x of a heap on packed integers

### faiss-008 — Stop a distance computation early with a bound on what is left
Lens: algorithms · Source: Faiss
Principle: Split vectors into a few levels and store the norm of the remaining part at each level. After each level, Cauchy-Schwarz bounds the contribution of the rest. An item whose best possible distance is already too large is dropped.
Why it is faster: The bound uses numbers that were stored in advance, so checking it costs a few operations. If a transform has moved most of the energy into the first dimensions, few levels are needed. Processing a batch per level keeps the memory accesses sequential.
Applies elsewhere: Web / backend: Bound a weighted score by the maximum of the features not yet read. • Native / systems: Abort edit-distance or cost sums once they pass the best known value. • Audio / DSP / graphics: Stop block matching when the partial error exceeds the best match. • Embedded: End a correlation early when the remaining energy cannot reach the trigger.
Watch out: Without a transform that concentrates energy, the bound stays loose and the checks cost time. Allow a small margin for rounding if results must be exact.
Seen in Faiss: f983e3ab69 2025-10-17 Added an inverted index that stores codes level by level with cumulative norms and prunes candidates after each level. • 06228410c6 2026-04-22 Specialised the kernels for common level widths, gave the case where all items are still active its own path, and compacted the active list without branches. • c374dd917b 2026-07-09 Applied the idea to graph search by expanding several candidates at once to fill a batch; titled as about 1.2 times faster.
Where it doesn't help: for many vectors of 128 dimensions, 65,536 in the test: a full vectorised distance ran 1.15-2.38x faster, whatever share passed the threshold

### faiss-009 — Abandon a candidate when a random projection makes it very unlikely
Lens: algorithms · Source: Faiss
Principle: Apply a random rotation to all vectors once. The squared distance over the first p of d dimensions is then a scaled estimate of the full distance. Drop a candidate when the partial value exceeds the threshold times a precomputed coefficient for p.
Why it is faster: After the rotation every dimension carries a similar share, so a prefix is a fair sample. The coefficient encodes the accepted error rate, and a table lookup replaces statistics in the loop. Exactness is given up for a controlled chance of missing a neighbour.
Applies elsewhere: Web / backend: Stop evaluating an experiment arm or ranker input when it is clearly behind. • Native / systems: Sample rows first and finish the check only for close calls. • Audio / DSP / graphics: Reject codebook entries after a few transform coefficients. • Embedded: Use sequential tests to end a measurement early.
Watch out: Seed the threshold with a good guess, or the first candidates are never pruned. Compare the final objective with an exact run on your data.
Seen in Faiss: 66c9d08265 2026-04-30 Added the coefficient table from chi-squared quantiles, a column-major block layout and the vector kernels. • b7618fadc7 2026-05-07 Built a k-means trainer on it: the distance to the previous centroid seeds the threshold, a matrix product covers the first dimensions, and the number of those dimensions adapts to the pruning rate. The messages report 1.5 to 4.8 times less wall time with under 0.05% change of the objective.
Where it doesn't help: for 8,192 or more vectors of random dimensions: a full vectorised distance was 2.0-2.9x faster

### faiss-010 — Stop an iterative optimiser when the objective stops moving
Lens: algorithms · Source: Faiss
Principle: A fixed iteration count wastes work on inputs that converge early. Track the objective, or whether any assignment changed, and leave the loop when the relative improvement falls below a tolerance. Keep the iteration count as an upper limit.
Why it is faster: The objective is normally a by-product of the step, so the test is free. With a deterministic update, an unchanged state means that all later iterations would repeat it. A tolerance above zero trades a little quality for time.
Applies elsewhere: Web / backend: End retraining or ranking iterations by tolerance instead of a fixed count. • Native / systems: Stop fixed-point analyses when no fact changed in a pass. • Audio / DSP / graphics: Limit solver iterations in physics or adaptive filters by residual. • Embedded: Leave a calibration loop when readings settle.
Watch out: Methods with random restarts or repair steps can improve again after a flat step. Require several flat steps in that case, and handle increases of the objective on purpose.
Seen in Faiss: d715490edc 2025-12-29 Stopped k-means when the objective of an iteration equals the previous one. • 1e4d2271a6 2026-03-17 Added a relative threshold below which the improvement counts as converged.

### faiss-012 — Build a large partition in two levels with sizes in proportion
Lens: algorithms · Source: Faiss
Principle: Finding C clusters directly costs about n times C distance computations per iteration. First split the data into about the square root of C coarse groups, then cluster each group on its own. Give each group a number of sub-clusters in proportion to its size.
Why it is faster: Every point is compared with about sqrt(C) centres on each level and not with all C. Groups are independent, so they can be processed one after another. The result is a little worse than direct clustering, and proportional counts reduce that loss.
Applies elsewhere: Web / backend: Shard by a coarse key first, then balance inside each shard. • Native / systems: Build large trees by partitioning top levels before the subtrees. • Audio / DSP / graphics: Build palettes or codebooks hierarchically. • Embedded: Classify coarsely, then with a small table per class.
Watch out: Points near a coarse boundary may miss their best final centre. Compare quality with a direct run on a sample.
Seen in Faiss: 016aa04602 2023-03-28 Made sub-cluster counts in proportion to the first-level group sizes the default, instead of the same count for each group. • b8fe92dfee 2022-02-28 Added the two-level method to the Python utilities, with a function that trains an inverted index this way. At this stage every group could receive the same number of sub-clusters.

### faiss-013 — Update the minimum with the newest centre only
Lens: algorithms · Source: Faiss · Also: libjxl
Principle: Greedy selection methods need the distance of each item to its nearest chosen centre. Keep that minimum in an array. When a centre is added, compute only the distance to the new one and lower the stored value.
Why it is faster: Recomputing against all chosen centres makes round t cost n times t, which adds up to a quadratic number in the count of centres. The incremental form costs n distances per round. Each round is a simple parallel loop over the items.
Applies elsewhere: Web / backend: Maintain nearest-replica or best-price values as options are added. • Native / systems: Apply the same idea in Prim's algorithm for spanning trees. • Audio / DSP / graphics: Place samples or stipples by farthest point. • Embedded: Track the closest obstacle as new points arrive.
Watch out: Removing a centre breaks the invariant. The items that relied on it must be recomputed.
Seen in Faiss: 8cd36b5ab0 2025-12-26 Added seeding methods for k-means that keep a running minimum per point. • 2688c34f94 2026-08-10 Parallelised the update of that array; the message reports about 2.7 times at four threads. • Also seen in libjxl (libjxl-002): 1f3389b507 2022-08-05 Rewrote the fast histogram clustering in this form, with a skip for items at distance zero, and let the slow mode start from its result and only merge more. Encode speed in the four rows of the message goes from 1.935 to 1.957, 1.915 to 1.954, 0.080 to 0.136 and 0.148 to 0.161 MP/s, the last two rows being the slow mode, and all files get slightly smaller. • 9a3fbdd404 2021-06-11 Skips empty histograms in the clustering. The message gives 16.63 to 17.01 MP/s and says that small images at the highest decoding speed setting gain most.

### faiss-014 — Use sorted order and prefix sums for one-dimensional clustering
Lens: algorithms · Source: Faiss
Principle: In one dimension, optimal clusters are contiguous ranges of the sorted values. Prefix sums of the values and their squares give the cost of any range in constant time. Dynamic programming then finds the exact optimum without iterations or random starts.
Why it is faster: The general algorithm has to iterate and can end in a poor local optimum. Here the range cost is a few operations, and because the best split positions are monotone, each layer can be computed in near-linear time. Sorting is the only other cost.
Applies elsewhere: Web / backend: Choose histogram buckets or price tiers optimally. • Native / systems: Split sorted keys into ranges with minimal variance. • Audio / DSP / graphics: Compute non-uniform quantiser levels or a grey-scale palette. • Embedded: Derive a small companding table offline.
Watch out: Prefix sums of squares lose precision for large values. Subtract the mean first or use a wider type.
Seen in Faiss: 26abede812 2021-10-11 Added an exact one-dimensional k-means for quantising vector norms, with prefix sums and a matrix-searching method for monotone minima.
Where it doesn't help: for up to 1,024 values and 16 clusters if a worse result is acceptable: plain iterations were 3.4-14x faster, at 1.25 to 2.75 times the optimal cost

### faiss-015 — Compute the change of a move, not the whole objective
Lens: algorithms · Source: Faiss
Principle: In local search or annealing over permutations, a swap touches only the terms that involve the two swapped elements. Derive the difference in cost from those terms. Recompute the full cost only as an occasional check.
Why it is faster: With a pairwise objective over n elements, the full cost needs n squared terms, and the difference needs a number linear in n. The search can then try far more moves in the same time. Rounding errors build up slowly in the running total.
Applies elsewhere: Web / backend: Update schedule or routing scores per move. • Native / systems: Optimise data placement by the difference of a swap. • Audio / DSP / graphics: Tune dither patterns or blue noise masks by swapping pixels. • Embedded: Improve lookup orders offline with cheap move evaluation.
Watch out: Test the delta against a full recomputation in a unit test, including moves of neighbouring and equal elements. Measured for this catalogue on a Ryzen 9 7900X: in a sweep over split thresholds with 18 counts for each side it ran at 1.08-1.63x with 60 samples, but at 0.40-0.56x from 4,000 on, where most counts change at each step and the full sum runs in vector lanes.
Seen in Faiss: c670118a4e 2017-02-22 The initial import trains code assignments by simulated annealing in PolysemousTraining.cpp. Its objectives have a dedicated update method that visits only the affected rows and columns.

### faiss-016 — Turn all-pairs distances into a matrix product plus norms
Lens: algorithms · Source: Faiss
Principle: The squared distance equals the two squared norms minus twice the dot product. For many queries and many items, compute the norms once and obtain all dot products with a blocked matrix multiplication. Then combine the parts.
Why it is faster: A tuned matrix product keeps operands in registers and caches far better than a loop over pairs. The number of multiplications stays about the same. Subtracting large, nearly equal numbers costs accuracy for close pairs, and small inputs do not repay the packing.
Applies elsewhere: Web / backend: Batch similarity queries into one matrix call. • Native / systems: Express joint counts or co-occurrences as a product. • Audio / DSP / graphics: Correlate many templates with many frames in one product. • Embedded: Precompute norms so that only the dot product remains at run time.
Watch out: Choose block sizes so that the temporary matrix fits in a shared cache. Clamp negative results before taking a square root.
Seen in Faiss: c670118a4e 2017-02-22 The initial import computes exhaustive L2 search in utils.cpp with blocks of 4,096 queries by 1,024 vectors and precomputed norms. • c62ab3a696 2021-04-16 Computed the table of distances between all codewords of a product quantiser with matrix products; for 128 dimensions, two sub-quantisers and 8 bits, the message shows 0.0055773 s falling to 0.0001361 s.
Where it doesn't help: when direct distances can be computed in the same register tiles: it ran at 0.40-1.20x of them and was slower at 4 dimensions • for one query against a table larger than the cache, with 128 or more dimensions: stored norms with single rows gave 6.1-9.6x, with blocks of four rows only 2.7-5.1x

### faiss-017 — Split a formula by what each part depends on
Lens: algorithms · Source: Faiss · Also: SVT-AV1
Principle: Expand a score into terms that depend only on the query, only on stored data, or on both. Precompute the data-only terms, compute the query-only terms once, and leave only true cross terms for the inner loop.
Why it is faster: Terms that were recomputed for each query and partition become a table read or a single value. The method exchanges memory for time, and the table can be large. It pays off when partitions are long compared with the table size.
Applies elsewhere: Web / backend: Precompute the document part of a ranking formula at indexing time. • Native / systems: Factor cost models into static and per-request parts. • Audio / DSP / graphics: Separate the per-frame, per-object and per-pixel parts of a shading equation. • Embedded: Bake calibration terms and combine them with the live reading.
Watch out: Cap the table size and fall back to direct computation. The expansion can lose precision when large terms cancel.
Seen in Faiss: c670118a4e 2017-02-22 The initial import documents this expansion in IndexIVFPQ.cpp and offers the per-list table as an option. It notes that the table needs lists times sub-quantisers times centroids of storage. • Also seen in SVT-AV1 (svtav1-043): 94d361fd28 2026-10-31 Prepares the source terms of a block once for many variances. The AVX-512 versions are exact; the message gives −1.4% instructions and −0.36 to −0.49% cycles at four threads. • c434d646fa 2026-10-31 Arranges the source rows once per search instead of once per position in the 16-wide block search.

### faiss-018 — Skip pairs that were already compared in an earlier round
Lens: algorithms · Source: Faiss · Also: Lucene
Principle: Iterative refinement often compares the same pairs again. Mark each entry as new or old, and in every round combine only pairs with at least one new member. Mark the entries as old afterwards.
Why it is faster: Pairs of old entries gave their result in a previous round, so repeating them cannot change anything. As the process converges, few entries are new and rounds become cheap. Sampling the new entries limits the cost of the first rounds.
Applies elsewhere: Web / backend: Recompute recommendations only for changed users or items. • Native / systems: Use semi-naive evaluation in recursive queries and rule engines. • Audio / DSP / graphics: Test collisions only for pairs in which one object moved. • Embedded: Process only sensors that changed since the last scan.
Watch out: The pair results must not depend on state that changes between rounds. If they do, a changed entry must become new again.
Seen in Faiss: d6535a3d87 2021-02-25 Added NN-descent graph construction with a new flag per neighbour, joins that involve at least one new neighbour, and samples of forward and reverse neighbours. • Also seen in Lucene (lucene-071): 8af305892d 2023-05-15 While building the graph, each neighbour list remembers how many entries are sorted and checked. New neighbours are appended without order; when the list is full, they are sorted in and only pairs with them are compared.

### faiss-019 — Process distinct items and attach copies to a representative
Lens: algorithms · Source: Faiss · Also: libjxl
Principle: Real data often contains exact duplicates. Group equal records first, run the expensive algorithm on one representative per group, and link the copies in a chain. Expand the chain only when results are reported.
Why it is faster: Duplicates enlarge the input without adding information, and they can fill bounded lists with identical entries. Removing them makes the structure smaller and leaves room for useful links. Grouping costs one sort or hash pass.
Applies elsewhere: Web / backend: Deduplicate requests or documents before embedding, indexing or rendering. • Native / systems: Intern equal strings or shapes and process each once. • Audio / DSP / graphics: Weld identical vertices before mesh processing. • Embedded: Store repeated records as a count and one copy.
Watch out: Equal codes are not always equal originals after lossy compression. Deleting a representative needs care, because its copies depend on it. For training or counting work, give the representative the number of its copies as a weight, and respect it in every sum and limit.
Seen in Faiss: 9e1630901a 2026-10-23 Grouped identical codes before building a graph over distinct ones and followed the chain of copies when filling results. In the message's test, recall@10 rose from 0.68 to at least 0.95. • Also seen in libjxl (libjxl-013): f91e005063 2020-12-01 The learner for the modular trees adds each sample through a hash table with two possible places. If an equal sample is there, its count goes up and the new one is dropped. Counts have 16 bits, and a full entry is removed from the table so that a new one starts. If both places are taken, the sample is simply stored again.

### faiss-020 — Repeat only the items that failed the last check
Lens: algorithms · Source: Faiss · Also: V8
Principle: If a repair loop alternates between testing a sample and fixing problems, do not test the entire sample again in each round. Continue with the items that failed, or that depend on parts which are still wrong. Finish with a full test only if a guarantee is needed.
Why it is faster: The first round identifies the few difficult cases. Items that already succeed rarely change through a local repair. The rounds after the first therefore cost a small fraction of a complete pass.
Applies elsewhere: Web / backend: Re-run only failed records in a data migration. • Native / systems: Re-check only constraints touched by the last change. • Audio / DSP / graphics: Refine only pixels with high remaining error. • Embedded: Retry only the packets that were not acknowledged.
Watch out: Confirm that repairs seldom harm finished items, or run a full test at the end. When a round settles only a few items, keep for each key a list of items that wait for it.
Seen in Faiss: 840aa1f4af 2026-10-19 Added extra graph links for nodes at which searches wrongly end, found by searching with a sample. • c2d27c620f 2026-10-30 In later rounds, searched again only with the sample vectors that had ended at such nodes. The message reports the link step 1.6 to 2.3 times faster, for example 79.0 to 34.7 s. • Also seen in V8 (v8-028): 5cb08217a6 2018-06-27 In tables with weak keys the collector visits single pairs whose key and value were not reached yet, instead of all pairs of all such tables. The helpers also handle pairs at the end of their work, which shortens the final pause. No figures. Third landing after two reverts.

### faiss-021 — Choose between a mark array and a hash set by universe size
Lens: algorithms · Source: Faiss · Also: Lucene, SPIRV-Tools
Principle: A mark array is fastest while it fits in cache. If the universe is large and only a few entries are touched, a hash set reserved for the expected number of visits is better. Decide by the size of the universe, and measure the crossover.
Why it is faster: The array needs a cache miss, and often a page-table miss, per random entry in a large index, plus memory for each thread. The hash set touches memory in proportion to the visits. It costs more per operation, so it loses for small universes.
Applies elsewhere: Web / backend: Use bitmaps for small id ranges and hash sets for sparse ones. • Native / systems: Choose between dense and sparse sets in compilers' data-flow passes. • Audio / DSP / graphics: Hold dense grids for small scenes and hashed grids for large ones. • Embedded: Prefer a small open-addressing table when RAM is short.
Watch out: The crossover depends on batch size and cache size, so make it configurable. Reusing the mark array moves it upwards. Estimate the visits of a graph search as about k times the logarithm of the graph size. A range taken from a file can be huge by one bad entry; below a fixed size use bits, above it the set.
Seen in Faiss: a3a7627009 2026-02-13 Used a hash set for graph search on large indexes; the message places the crossover near 2 million entries without batching. • 379ee758b1 2026-06-08 Reserved capacity for the set to avoid rehashes during the search. • 4d1657471f 2026-07-21 Raised the threshold from 500 thousand to 10 million after new measurements. • Also seen in Lucene (lucene-107): 685049ffb6 2025-06-23 Searches use a plain bit set and not a sparse one if the expected visits reach 1/128 of the graph. • 2e21f30ef6 2026-11-02 For large graphs, a hash set of integers takes the place of the bits, both in building and in searching. The message says that clearing the bits dominated merges into large segments. • Also seen in SPIRV-Tools (spirv-060): 717e7877ca 2020-07-17 Replaced vectors of flags for the locations of inputs and outputs by hash sets, to fix a reported problem. • 00b106e769 2021-08-13 Added a limit: only the first 4,096 locations are checked, against excessive use of memory.

### faiss-022 — Sort small keys by parallel counting and in-place cycles
Lens: algorithms · Source: Faiss
Principle: For keys in a limited range, count per thread, combine the counts into start positions and write each item to its place. If memory for a second copy is short, move items along permutation cycles instead.
Why it is faster: Counting sort makes two linear passes and no comparisons. Threads can write without locks when each has its own range in every bucket. The cycle version moves each item once with constant extra memory, but with random accesses.
Applies elsewhere: Web / backend: Group records by tenant or partition id. • Native / systems: Build adjacency lists from edge lists. • Audio / DSP / graphics: Bin particles or fragments by cell. • Embedded: Sort events by small priority values in linear time.
Watch out: Many buckets times many threads makes the count tables large. Use several radix passes in that case.
Seen in Faiss: 9f13e43486 2022-12-08 Added parallel bucket sort for assignments and an in-place version for matrices that follows permutation cycles.
Where it doesn't help: for only 20,000 items with 65,536 possible keys: the same counting sort on one thread ran 5.88-11.1x faster than with 8

### faiss-025 — Enumerate the smallest sums in order and sort only what is reached
Lens: laziness · Source: Faiss
Principle: To find the k smallest sums that take one term from each of several lists, start from the sum of all minima. Repeatedly pop the best sum from a heap and push its successors, which advance one list by one rank. Sort each list lazily, extending the sorted prefix only when a rank is requested.
Why it is faster: The full set of combinations grows exponentially, and only about k of them are visited. Most of each list is never sorted. The sorted prefix grows by a constant factor, so repeated extensions stay cheap in total.
Applies elsewhere: Web / backend: Combine ranked results of several services and stop at the first page. • Native / systems: Enumerate join combinations by increasing cost. • Audio / DSP / graphics: Search candidate gain and shape pairs in a vector quantiser. • Embedded: Iterate over parameter settings by rising cost until one is accepted.
Watch out: Successors that are reachable in two ways need duplicate handling, either as in the snippet or by a seen set. Accumulated float deltas can disturb the order of near-equal sums.
Seen in Faiss: c670118a4e 2017-02-22 The initial import contains this enumeration in IndexPQ.cpp for a multi-index quantiser. The lists are semi-sorted, starting with three elements and growing about fourfold. It pushes every successor and drops duplicates when they are popped.
Where it doesn't help: for few sums, such as two lists of 16 values: it only tied with computing all sums and selecting, 0.92-1.20x

### faiss-027 — Compute pairwise values when asked instead of filling the matrix
Lens: laziness · Source: Faiss
Principle: An algorithm with early exits may use only a small part of a pairwise matrix. Compute an entry when the algorithm asks for it, several at a time where possible. Precompute the full matrix only when most entries will be used.
Why it is faster: The full matrix costs n squared evaluations before the first decision. On-demand evaluation pays only for the entries inspected, and testing four at once keeps most of the benefit of batching. Memory for the matrix disappears as well.
Applies elsewhere: Web / backend: Fetch related records only for the pairs that survive filters. • Native / systems: Evaluate comparator costs lazily in a clustering or merge step. • Audio / DSP / graphics: Compute occlusion between objects only when a ray needs it. • Embedded: Avoid square tables that exceed memory.
Watch out: If the same pair is requested many times, a small cache or the full matrix wins. Measure the share of entries actually used.
Seen in Faiss: 4c7863fe66 2026-12-14 Dropped the full matrix of candidate distances in graph construction in favour of batches of four on demand; the message reports 2.97 to 0.62 s on GIST.

### faiss-028 — Do not rebuild derived tables that the user may not need
Lens: laziness · Source: Faiss · Also: astc-encoder
Principle: Precomputed tables that are derived from stored data can take longer to build than the file takes to read. Provide a load option that skips them, or build them on first use.
Why it is faster: A process that only inspects, merges or converts the data does not use the search tables. Skipping them saves start-up time and memory. The first operation that needs them has to build them or fall back to a direct computation.
Applies elsewhere: Web / backend: Warm caches in the background after the server accepts traffic. • Native / systems: Build secondary indexes on first query. • Audio / DSP / graphics: Generate mipmaps or wave tables when first used. • Embedded: Compute lookup tables on demand to shorten the boot.
Watch out: Document which operations need the table. A lazy build inside concurrent calls needs synchronisation. Go through the enabled options first and create a table when one refers to it; search loops over the tables get shorter too.
Seen in Faiss: 12b92e9fa5 2024-03-01 Added a read flag that skips the precomputed distance table. • 67d87275f8 2023-09-01 Extended the skip flag to the cross-product tables of residual quantisers, to avoid running out of memory while loading. • Also seen in astc-encoder (astcenc-023): 322577032e 2021-01-02 Creates a decimation table only when a block mode that is in use refers to it. • 2ae204131f 2020-12-31 Adds a flag for contexts that decode only their own output, so that the tables can leave out the modes the settings never produce. Such a context cannot decode arbitrary images. • 2f86d3c70c 2022-04-08 Records for each grid whether modes with one or two weight planes use it, because grids were processed for modes that were not enabled.

### faiss-031 — Keep per-item locks and work arrays between calls
Lens: amortization · Source: Faiss
Principle: An operation that allocates and initialises one lock per existing item makes each small append cost as much as the whole structure. Keep the array between calls and extend it geometrically. Offer a way to release it when building is finished.
Why it is faster: Set-up was proportional to the total size and now is proportional to the additions. Bulk loading in one call gains little, but incremental insertion improves in proportion to the number of calls. The array occupies memory while it is retained.
Applies elsewhere: Web / backend: Reuse connection or statement objects between small requests. • Native / systems: Hold scratch arrays in the object rather than in the call. • Audio / DSP / graphics: Keep plan and window tables between blocks. • Embedded: Allocate semaphores once at start-up.
Watch out: Copying or serialising the object must not copy the locks. Relocating a lock object that is in use is not permitted.
Seen in Faiss: 11e5d39160 2026-04-20 Added an option to retain the lock array of a graph index between additions, with geometric growth and a wrapper that manages the locks.

### faiss-033 — Run the common first stage once for all shards
Lens: caching · Source: Faiss · Also: Mesa
Principle: If shards use an identical first stage, such as routing, parsing or embedding, compute it once in the coordinator and pass the result to every shard. The shard interface needs an entry point that accepts the precomputed stage.
Why it is faster: Treating shards as opaque repeats the same work once per shard. The first stage can be a large share of the cost for small shards. The shards must agree on the model or version used in that stage.
Applies elsewhere: Web / backend: Parse and plan a query once before fan-out. • Native / systems: Hash a key once and pass the hash down all layers. • Audio / DSP / graphics: Compute one spectrum and share it among several analysers. • Embedded: Digitise once and distribute the samples to all consumers.
Watch out: Verify at start-up that all shards share the same first-stage version, or results will be silently wrong. Shared preparation in front of a loop over compiled variants must stay read-only or be cloned for each one.
Seen in Faiss: 1dc992bf26 2023-02-15 Added a sharded inverted index with a common coarse quantiser, so that the assignment of queries to lists is computed only once. • Also seen in Mesa (mesa-074): 5ebd766156 2025-08-11 The Intel compiler does most of its post-processing of compute and mesh shaders before cloning them for the different lane counts and runs one last optimisation loop per clone. The message calls the effect on compile time negligible and names the benefit that the processed form can be examined before the choice. • 3af4e63061 2025-08-11 Uses this position for the check that skips larger lane counts.

### faiss-035 — Shrink lookup tables until one table fits in a vector register
Lens: lookup-tables · Source: Faiss
Principle: When a loop sums table lookups over many records, cut the digit size so each table has 16 entries of one byte. A byte shuffle instruction then performs 16 or 32 lookups at once without touching memory. It needs data that tolerates coarser table values.
Why it is faster: A table in memory costs one load per lookup and competes for the first-level cache. A table held in a register is indexed by a shuffle, so a whole vector of records is looked up in one instruction. The price is precision: entries are 8 bits, and the best candidates usually need a second, exact pass.
Applies elsewhere: Web / backend: Score feature-hashed documents or bitmap filters by nibble tables before an exact re-rank. • Native / systems: Classify bytes in parsers with two nibble shuffles instead of a 256-entry table. • Audio / DSP / graphics: Apply small transfer curves or palette lookups to pixels 16 or 32 at a time. • Embedded: Use table-lookup instructions on Arm cores for small non-linear functions.
Watch out: Check the accumulator width against the number of tables, and check recall or error on real data; without a re-rank step the rounding of the tables goes straight into the result.
Seen in Faiss: 6d0bc58db6 2020-12-03 Added 4-bit product quantisation search: two sub-quantisers per 32 bytes, split into nibbles, each nibble indexing a 16-entry table held in a register. • 725d1132a4 2026-11-17 Extended the same scan to 16-bit table entries for a disk-backed index, sharing one kernel across AVX2 and NEON; the message reports 2.83 against 46.6 ns per code for AVX2 against scalar at 96 sub-quantisers on an AMD EPYC.

### faiss-036 — Look up the low and high bytes separately and recombine per segment
Lens: lookup-tables · Source: Faiss
Principle: When 8-bit table entries are too coarse, store 16-bit entries as two byte tables. Sum each byte plane in 16-bit lanes for as many terms as cannot overflow, then widen and combine as low + 256 * high.
Why it is faster: The register shuffle works on bytes, so a 16-bit entry costs two shuffles rather than a return to memory lookups. Widening to 32 bits happens once per segment, not once per term. The scan does about twice the work of the 8-bit version and in return needs far fewer exact checks.
Applies elsewhere: Web / backend: Use two-byte scores in vectorised rankers without wide lookups. • Native / systems: Compute table-driven CRC-like sums where entries exceed one byte. • Audio / DSP / graphics: Evaluate 16-bit gamma or window tables with byte shuffles. • Embedded: Build 16-bit lookups from 8-bit table instructions.
Watch out: Derive the segment length from the lane width and the largest entry. A segment that is one term too long wraps only on extreme inputs, so test with all entries at their maximum.
Seen in Faiss: 725d1132a4 2026-11-17 One shared kernel sums the byte tables over segments of 256 sub-quantisers, then widens. It replaced a scalar loop on aarch64 that the message describes as about 17 times slower than AVX2 on x86.

### faiss-037 — Build a table of subset sums from smaller subsets
Lens: lookup-tables · Source: Faiss · Also: SVT-AV1
Principle: A 16-entry table holding the sum of every subset of four values does not need a loop over the bits of each index. Every entry equals an earlier entry plus one value. Fill the table by doubling.
Why it is faster: The naive build does four tests for each of the 16 entries. Doubling does one addition per entry, with no branches, and it vectorises. The saving matters when tables are built per query and per partition, because building can then cost more than scanning.
Applies elsewhere: Web / backend: Precompute scores for all combinations of a few boolean features. • Native / systems: Build tables for grouped bit-matrix multiplication. • Audio / DSP / graphics: Generate distributed-arithmetic filter tables. • Embedded: Fill small FIR lookup tables at start-up without multiplications.
Watch out: Keep the addition order the same if exact float equality with the old table matters. Watch the total size when tables exist per query and per partition.
Seen in Faiss: 42765abc00 2026-04-16 Wrote the 16 sums directly in place of a triple nested loop, and avoided holding the full float and byte tables at the same time. At 768 dimensions fast scan went from 13% slower than the plain index to a consistent 2 to 4 times faster, for the three changes together. • Also seen in SVT-AV1 (svtav1-018): b7292868a4 2026-09-15 Builds the motion vector cost table that way per class, with eight constants for the fractional part above the first class. The message gives 9.80 times (EPYC 9D64) and 9.99 times (EPYC 7D13) for the table build.

### faiss-038 — Split a loop whose branch depends only on the index
Lens: branching-fast-paths · Source: Faiss
Principle: If a loop body asks whether the index is in the first or the second half, the answer is known in advance. Run both halves side by side with half as many iterations and no test.
Why it is faster: Removing the branch saves its cost in every iteration and lets the processor see independent work in the same iteration. Pairing the halves also doubles the instructions available per step. Unrolling further helps only while registers last.
Applies elsewhere: Web / backend: Separate header rows from body rows before the loop. • Native / systems: Peel boundary cells off stencil loops. • Audio / DSP / graphics: Process block edges apart from the interior of an image. • Embedded: Split loops over two memory banks or buffers.
Watch out: Check that the two halves do not depend on each other. Compilers may already do this, so confirm with the generated code or a benchmark.
Seen in Faiss: b2e91f685e 2024-04-24 Rewrote the emulated two-lane shuffle for Power this way and unrolled it by two; the message reports about 55% less run time for the fast-scan benchmark on Power 10.

### faiss-039 — Loop over blocks of records per table slice so the slice stays in L1
Lens: cpu-microopt · Source: Faiss
Principle: When every record reads one entry from each of many tables, and all tables together exceed the first-level cache, swap the loops. Process a block of records against a few tables, keep partial sums per record, then move to the next tables.
Why it is faster: Record by record, each lookup reaches into a different slice and misses the cache. Block by block, one small slice serves dozens of records. The partial sums live in memory, so very small batches lose time waiting for a store to reach the next load.
Applies elsewhere: Web / backend: Join a batch of keys against several dictionaries one dictionary at a time. • Native / systems: Evaluate decision-tree ensembles tree by tree over a block of rows. • Audio / DSP / graphics: Apply a chain of lookup-based colour stages to a tile, not to one pixel. • Embedded: Keep one coefficient page in fast memory and stream many samples through it.
Watch out: Set the minimum batch by measurement. If results must be bit-identical between code paths, keep the same summation order in both.
Seen in Faiss: 7648f5ffea 2026-10-30 Added a kernel that takes blocks of 64 codes and four sub-quantisers at a time, for tables of 1 KB per sub-quantiser that exceed L1 from 64 sub-quantisers up. • 45928315b6 2026-12-03 Kept the per-code kernel for fewer than 16 codes, because each reload of a partial sum waits for the previous store.
Where it doesn't help: when all tables together take only 8 to 64 KB: it ran at 0.44-1.35x; tables of 256 KB gained 1.66-1.77x

### faiss-040 — Use plain loads with several partial sums where gathers are slow
Lens: cpu-microopt · Source: Faiss
Principle: A gather instruction is not always faster than separate loads. When a processor implements gathers as many small operations, scalar lookups into independent partial sums do better. Both parts matter: one running sum would serialise on the latency of the addition.
Why it is faster: Loads can issue in parallel, but additions into one variable form a chain. Four partial sums give four independent chains, so the core overlaps them. On processors with fast gathers the vector version still wins, so the choice depends on the machine.
Applies elsewhere: Web / backend: Sum dictionary-decoded values in a column scan. • Native / systems: Unroll pointer-indexed reductions such as sparse dot products. • Audio / DSP / graphics: Mix voices from indexed wavetables with parallel sums. • Embedded: Interleave two or more accumulators to hide multiply-accumulate latency.
Watch out: Benchmark on each processor family you ship to. Do not assume that a wider or newer instruction is the faster one.
Seen in Faiss: e353ed74de 2026-10-23 On Zen 3, 4 and 5 the gather kernels were slower than scalar lookups at every size measured, 8 to 384 sub-quantisers, while Intel favoured gathers. The single-code and four-code functions add in the same order, so their results are bit-identical.
Where it doesn't help: for only 8 tables in each record: one chain of additions ran 1.18-1.49x faster; 32 or more tables gave 0.97-1.34x • for a vector with gaps that is read for many rows: see the path `vector-with-gaps-read-many-times`; copying it once without gaps gave 2.1-13x for 64 rows, this 0.97-4.0x • when many items add table values for the same steps: see the path `two-small-sums-from-tables`; reading whole table rows in loop order gave 2.65-6.92x over single loads, this 1.40-1.88x

### faiss-047 — Merge terms before accumulating so that all sums stay in registers
Lens: cpu-microopt · Source: Faiss
Principle: Count the accumulators that an inner loop keeps alive, using the register width of the real hardware. If they do not fit next to the data and tables, combine terms first and keep one accumulator set instead of several partial ones. A native instruction that adds and widens in one step often makes this free.
Why it is faster: Once live values exceed the registers, the compiler spills them to the stack, and every step pays for stores and reloads. Code written for 256-bit registers needs twice as many registers when it is emulated on 128-bit ones. Partial sums that were free on one architecture then become the bottleneck.
Applies elsewhere: Web / backend: Limit the number of aggregates that one generated query loop updates. • Native / systems: Choose matrix micro-kernel sizes per architecture. • Audio / DSP / graphics: Split wide filter banks into groups that fit the register file. • Embedded: Unroll only as far as the few registers allow.
Watch out: Look for stack loads and stores in the assembly of the inner loop. Compilers differ, so repeat the check after an upgrade.
Seen in Faiss: a2f7943005 2026-10-07 Added a native Arm kernel with 12 accumulator registers for three queries, where the emulated 256-bit version had needed 24 of the 32 available. On Neoverse-V3 the message reports 1.31 to 1.42 times for flat 4-bit indexes on SIFT1M, with identical recall.

### faiss-048 — Quantise a family of tables with one scale that bounds the whole sum
Lens: cpu-microopt · Source: Faiss
Principle: When several tables are rounded to small integers and their entries are added, subtract each table's minimum, but use a single scale for all of them. Choose the scale so that both the largest entry and the largest possible sum fit, including the rounding error of every term.
Why it is faster: One scale keeps the integer sums comparable, so ranking can happen on integers and only the winners are converted back. Removing the minimum of each table uses the full 8-bit range. Bounding the sum avoids saturating arithmetic or widening in the inner loop.
Applies elsewhere: Web / backend: Turn per-feature score tables into bytes for a first-pass ranker. • Native / systems: Pack cost tables of a dynamic programme into 16-bit lanes. • Audio / DSP / graphics: Scale fixed-point filter coefficients by the worst-case gain, not by the largest tap. • Embedded: Derive the fixed-point format from the sum of absolute weights.
Watch out: Rounding each term half up can add M/2 to the sum. Leave that margin, and handle the case where all tables are constant, since the scale is then a division by zero.
Seen in Faiss: ec94295adc 2026-09-25 Replaced seven copies of the rule with one function that bounds the accumulated sum and reserves half a unit per rounded term. The message reports recall@1 going from 0.00 to 1.00 at 1,024 dimensions, with unchanged search speed.

### faiss-049 — Give one wide-range term its own integer multiplier
Lens: cpu-microopt · Source: Faiss
Principle: If one of the terms in a quantised sum has a much larger range than the others, do not let it set the common scale. Quantise it with a coarser scale that is an integer multiple of the common one, and multiply back after the lookup.
Why it is faster: With one scale, the largest range decides the step size of every table, so the small tables lose most of their levels. An integer multiplier keeps the sum in the same unit and costs one multiply on that term only. That term is then coarser than the rest.
Applies elsewhere: Web / backend: Combine a popularity score with fine-grained relevance scores in integer ranking. • Native / systems: Mix coarse and fine cost terms in integer schedulers. • Audio / DSP / graphics: Carry a large offset or gain term apart from the detail coefficients. • Embedded: Use two fixed-point formats linked by an integer factor.
Watch out: Include the multiplied term in the overflow bound of the accumulator, and check that its coarser step does not decide the ranking.
Seen in Faiss: 41007232d6 2022-02-22 Added fast scan for additive quantisers. Two extra columns encode the vector norm; a scaler object multiplies their looked-up values by an integer after the shuffle.

### faiss-050 — Add bytes in 16-bit lanes without unpacking, then undo the mixing once
Lens: cpu-microopt · Source: Faiss
Principle: To sum many byte vectors, treat each pair of bytes as one 16-bit word. Accumulate the words as they are, and separately accumulate the words shifted right by eight. A single subtraction at the end separates the even from the odd bytes.
Why it is faster: Unpacking needs two widening steps per input vector. Here each input costs two additions and one shift. The first accumulator is allowed to wrap, because unsigned arithmetic modulo 65,536 cancels exactly when the odd part is removed.
Applies elsewhere: Web / backend: Aggregate byte counters or histograms in columnar scans. • Native / systems: Sum per-byte popcounts or checksum terms. • Audio / DSP / graphics: Average 8-bit pixels over a window without widening each row. • Embedded: Sum bytes on 32-bit cores by treating a word as packed lanes.
Watch out: The final even and odd sums must each fit in 16 bits; only the mixed sum may wrap. With more terms, flush into wider lanes at a fixed interval.
Seen in Faiss: 6d0bc58db6 2020-12-03 The first fast-scan kernel keeps four accumulators per query and block, adds the raw words and the shifted words, and subtracts the shifted sum once after all sub-quantisers.
Where it doesn't help: in some baseline builds: widening with masks compiled better and ran 1.23-1.41x faster • for only 1 or 2 rows: it ran at 0.43-1.50x of widening each row; 8 and 100 rows gave 1.35-3.18x with 32 bytes at a time and 0.66-2.44x with 16

### faiss-051 — Move an affine decode from every record into the query
Lens: cpu-microopt · Source: Faiss
Principle: If stored values decode as offset + scale * code, do not decode each record before comparing it. Rewrite the formula so that the query is transformed once and the loop works on raw codes. One final multiply and add restores the true value.
Why it is faster: The transformation runs once per query rather than once per element per record. The inner loop loses a multiply and an add per element. The algebra is exact, but the rounding differs, so results can change in the last bits.
Applies elsewhere: Web / backend: Encode a filter constant into the column's compressed domain and compare codes. • Native / systems: Scale the search key, not every stored fixed-point entry. • Audio / DSP / graphics: Fold gain and bias into the coefficients rather than into each sample. • Embedded: Convert thresholds to raw converter units once instead of converting each reading.
Watch out: Handle a zero step. When some callers still use the decoded path, compare with a tolerance and not with equality.
Seen in Faiss: 1cb7601829 2026-05-29 Precomputed the adjusted query, scale and bias for uniform scalar quantisers, for L2 and inner product. The message reports up to 1.39 times the speed. • 1d40eebe82 2026-11-02 With one offset and step per dimension, folded the step into the query and the offsets into one bias for the inner product. • 494330fb1f 2026-10-13 For L2 with per-dimension steps, precomputed query minus offset, which leaves one fused subtract and one fused add per element.

### faiss-052 — Choose the number encoding so that a correction term vanishes
Lens: cpu-microopt · Source: Faiss
Principle: A dot product of offset-encoded integers needs a correction for the sum of the digits. If both sides encode only symmetric odd values, such as -3, -1, +1, +3, each bit stands for plus or minus a power of two. The product is then a constant minus twice the weighted count of differing bits.
Why it is faster: The offset encoding needs an AND count per bit plane and a separate count of set bits per record. The symmetric encoding needs only XOR counts, and the correction is a constant known in advance. The quantiser must be centred on zero, which suits data without a bias.
Applies elsewhere: Web / backend: Design binary embeddings so that the distance needs one XOR count. • Native / systems: Pick biased or balanced digit sets to simplify carry or sign handling. • Audio / DSP / graphics: Use mid-rise quantisers for zero-mean signals. • Embedded: Replace signed multiplication by XOR and popcount in tiny neural networks.
Watch out: The centred range must fit the data. For values with a real offset, remove the mean first or keep the correction term.
Seen in Faiss: 6470b8d9d0 2025-09-09 Added a centred mode for randomly rotated binary codes. The document-side popcount disappears, and at one query bit the message reports recall rising from 60.3% to 86.16% on a 1,024-dimensional test. • b1d61c3b88 2026-07-31 For the mode that keeps both terms, fused the AND count and the popcount into one pass over the record.
Where it doesn't help: when each record can store its own bit count: that only tied with this, 0.92-1.14x

### faiss-053 — Replace a library rounding call when the range is known
Lens: cpu-microopt · Source: Faiss
Principle: Library rounding must handle negative values, huge values, NaN and exact halves. If the input is known to be non-negative and small, adding one half and truncating is enough and compiles inline.
Why it is faster: Rounding half away from zero has no single instruction on x86, so the compiler emits a call that also blocks vectorisation. The short form is two instructions and vectorises. Values within a rounding error of a half may round the other way.
Applies elsewhere: Web / backend: Quantise scores or prices in bulk encoders. • Native / systems: Audit hot loops for calls into the maths library. • Audio / DSP / graphics: Convert float samples to integers with a biased truncation. • Embedded: Avoid soft-float library calls with integer arithmetic.
Watch out: Assert the range in debug builds. Do not use the short form where another component must reproduce the library result exactly.
Seen in Faiss: 0236390f2f 2026-07-16 The library call took 16.9% of cycles, about 330,000 calls per query. Together with a matrix-vector path for single queries, the change is titled as 80% more queries per second, measured on Cohere 1M with 1,024 dimensions.

### faiss-058 — Give each compiled variant its own symbol
Lens: compiler-build · Source: Faiss
Principle: When the same header is compiled several times with different instruction-set flags, inline functions and templates get identical names. The linker keeps an arbitrary copy. Add the variant as a template parameter or namespace, so each copy remains distinct.
Why it is faster: If the linker keeps the baseline copy, the fast variant quietly runs slow code. If it keeps the advanced copy, older processors crash. Distinct names make the outcome certain and cost nothing at run time.
Applies elsewhere: Web / backend: Isolate native modules that are built per platform. • Native / systems: Use per-variant namespaces for multi-architecture libraries. • Audio / DSP / graphics: Do the same for effect code compiled for several vector widths. • Embedded: Separate library builds with and without floating-point hardware.
Watch out: Small helpers count too, including those from third-party headers. Inspect the binary for wide registers in baseline functions, or run it under an emulator of an old processor.
Seen in Faiss: 5d635f354c 2026-10-10 Added the instruction-set level to a scalar distance helper. The linker had kept the copy built with AVX-512 flags, which then ran on the AVX2 path and died with an illegal instruction under emulation.

### faiss-059 — Compare a block with the threshold, then visit only the set bits
Lens: simd · Source: Faiss
Principle: In a top-k or range scan most candidates fail. Compare a whole vector of cheap scores with the current threshold, turn the result into a bit mask, and leave at once if the mask is zero. Handle survivors one by one and test each again, since the threshold may have moved.
Why it is faster: The common case becomes one compare and one well-predicted branch per block instead of one unpredictable branch per item. The scalar path runs only for real candidates. The gain shrinks when a large share of the block passes.
Applies elsewhere: Web / backend: Filter rows in a query engine before materialising them. • Native / systems: Scan log or packet headers for rare matches. • Audio / DSP / graphics: Gate audio blocks or cull objects by a bounding value. • Embedded: Test a block of samples against an alarm limit.
Watch out: Mask off lanes beyond the end of the data, and re-test survivors with the live threshold or the heap receives items it should refuse.
Seen in Faiss: 6d0bc58db6 2020-12-03 The result handlers receive 32 distances per block, compare them with the current threshold, return if nothing passes and otherwise iterate over the set bits.
Where it doesn't help: when nearly every item is accepted, as with descending scores and k of 1 or 10: it ran at 0.50-0.76x of the plain form • for many candidates, 256 blocks, with long exact tests: see the path `candidates-after-improvement`; comparing all bounds again after each gain was up to 1.8x faster in a native build

### faiss-062 — Let packed bits act directly as a lane mask
Lens: simd · Source: Faiss
Principle: To sum the floats whose bit is set, do not test bits one at a time through a helper function. Load a group of bits, use it as a lane mask, and add only the selected lanes.
Why it is faster: A call and a data-dependent choice per element block vectorisation. Mask registers accept the packed bits as they are, and narrower instruction sets can expand the bits with one compare. One accumulator vector replaces many scalar additions.
Applies elsewhere: Web / backend: Aggregate a column under a selection bitmap. • Native / systems: Sum weights of the active entries in a bitset. • Audio / DSP / graphics: Accumulate samples under a coverage or voice-activity mask. • Embedded: Unroll the bit test over one byte and use conditional execution.
Watch out: Look for helper functions that sit in another translation unit. A profile shows them as many tiny calls and not as one hot loop.
Seen in Faiss: fc65960150 2026-10-27 Replaced an out-of-line bit test per dimension with a vector masked sum. The message reports 41 to 67 times on the static AVX2 build and 64 to 123 times on the AVX-512 build, with identical result ids.

### faiss-063 — Keep the running minimum in registers instead of storing all distances
Lens: simd · Source: Faiss · Also: astc-encoder
Principle: When only the nearest item is needed, do not write all distances to a buffer and scan them afterwards. Compare each vector of distances with a register of best values as it is produced, and blend the matching indices along with it.
Why it is faster: The buffer costs a store and a load per distance and pushes useful data out of the cache. A compare and two blends keep everything in registers, without branches. The final reduction over the lanes happens once.
Applies elsewhere: Web / backend: Find the cheapest route or replica in one vector pass. • Native / systems: Compute minimum and position in a single scan. • Audio / DSP / graphics: Search motion vectors or codebooks without a cost buffer. • Embedded: Track peaks while samples stream in.
Watch out: With equal minima, different lanes can hold different positions. Reduce by value and then by smallest index if the first occurrence must win.
Seen in Faiss: b32abc95c2 2022-03-29 Tracked the nearest centroid in registers while encoding product-quantised codes. • 536aa99da7 2022-04-13 Specialised the matrix-product search for a single nearest neighbour with vector compare and blend. • 0b74765cca 2022-11-14 Fused the dot products and the minimum search in one kernel, so no temporary distances are written or read; it speeds up training with small sub-vectors. • a1b6ea4607 2026-12-14 Fed register tiles of a block product directly into top-k selection; the message reports 15.60 to 8.48 s for a graph build over Deep 10M on 158 threads. • Also seen in astc-encoder (astcenc-072): f07c43108b 2020-09-11 Tracks the best partition, or the best two, while the errors are computed, and removes the arrays that were scanned afterwards. • d81f1f68c1 2021-09-28 Tracks the best entry while the error array is filled, so that the first candidate needs no scan. The array stays for the later candidates.
Where it doesn't help: for lists of about 64 items: storing the distances and scanning them with vector instructions ran 1.06-1.41x faster

### faiss-066 — Interleave records in blocks as wide as the vector unit
Lens: memory-layout · Source: Faiss · Also: ispc
Principle: If a scan applies the same operation to the same field of every record, store fixed-size blocks in which field m of all records in the block is contiguous. The block size is the number of lanes, or a multiple of it. Appends write into the last partial block.
Why it is faster: One load then fills a register with useful operands, and no gather or shuffle is needed to assemble them. Memory is still read in order. Random access to one record becomes slower, because its bytes are spread over the block, and the tail block carries padding.
Applies elsewhere: Web / backend: Keep analytics columns in row groups sized to the vector width. • Native / systems: Batch hash-table fingerprints or tree keys per cache line. • Audio / DSP / graphics: Hold voices, particles or filter states as arrays of structures of arrays. • Embedded: Order sensor channels so that a single multi-lane load covers one channel.
Watch out: Every reader must know the layout. Provide pack, unpack and append helpers, and make the scan mask out padding lanes in the last block.
Seen in Faiss: 6d0bc58db6 2020-12-03 Packed 4-bit codes into aligned blocks of 32 vectors, with a packing routine and a block-aware list type. • 90c891b616 2020-12-15 Interleaved GPU inverted lists by 32 vectors so that a warp reads one component per lane. • 20497a03bc 2026-02-25 Stored the per-vector correction factors next to the code block they belong to, so that the scan advances through one stream with a block stride. • Also seen in ispc (ispc-058): db5db5aefd 2012-03-05 Adds the `soa<N>` type qualifier: arrays of such structures are stored in blocks of N values per field and indexed in two stages. N must be a positive power of two. The performance guide advises structure-of-arrays layouts where possible, because the values for all lanes are then contiguous.

### faiss-067 — Store short vectors by component so one instruction compares many
Lens: memory-layout · Source: Faiss
Principle: For many short vectors compared with one query, keep a second copy in which component i of all vectors is contiguous. Each step then takes one query component and a full vector of table components. Precomputed squared lengths remove part of the work.
Why it is faster: With 4 components per vector, a row-wise kernel fills only part of a register and needs a horizontal sum per item. By component, every lane belongs to a different item and no horizontal step remains. The copy costs memory and must be refreshed when the vectors change.
Applies elsewhere: Web / backend: Keep a columnar copy of small feature vectors used in every request. • Native / systems: Lay out small matrices or bounding boxes by component. • Audio / DSP / graphics: Search vector-quantisation codebooks by component. • Embedded: Order coefficient tables to match the load-multiple instruction.
Watch out: A strided layout with a scalar fallback can be slower than the original. Ask whether a kernel exists before choosing the layout.
Seen in Faiss: 771b1a8e37 2022-11-06 Added a transposed centroid table with squared lengths for encoding, with explicit calls to fill and clear it. • 0519c048c2 2023-02-15 Used the same table to build distance tables. • 2732125789 2026-10-20 Dispatched more sub-vector sizes to the vector kernels, which had covered only a few. • c3ddf15155 2026-12-08 Returned to the row layout where no transposed kernel exists: at 40 components the row path took 94 to 106 microseconds per table and the strided scalar loop 542 to 597. • e280b7c3ad 2026-12-18 Added one kernel for any sub-vector size; the message reports 1.3 to 6.5 times faster search on x86 for sizes that had none.
Where it doesn't help: for vectors of 64 dimensions: a vectorised distance for each record ran 1.12-5x faster • for the nearest of a few centres with four channels: see the path `nearest-of-a-few-centres`; comparing 8 items with one centre gave 5.22-30.6x over item by item, one item with 8 centres 0.25-3.63x

### faiss-068 — Decode compressed input block by block instead of all at once
Lens: memory-layout · Source: Faiss · Also: OpenBLAS
Principle: If a computation needs values in a wide format but the input is stored in a narrow one, do not convert the entire input first. Convert a block that fits in cache, process it, and reuse the buffer.
Why it is faster: The converted copy may be several times larger than the input and has to be written to and read back from main memory. A small buffer stays in cache and bounds the extra memory. Blocks still allow vectorised and matrix kernels.
Applies elsewhere: Web / backend: Stream-decode JSON or Parquet columns in batches. • Native / systems: Unpack compressed pages into a per-thread buffer. • Audio / DSP / graphics: Convert sample formats per audio block, not per file. • Embedded: Expand packed assets line by line.
Watch out: Algorithms with several passes decode again in each pass. Compare the decode cost with the memory saved. Packed panels that no later pass reads can share one small buffer too; it saves memory, not time (0.93x to 1.00x). If widening is one shift, do it in the register inside the loop: 1.28x to 7.77x as fast as blocks in a buffer.
Seen in Faiss: ae4466d57e 2026-10-02 Ran the seeding step of k-means directly on half-precision rows, decoding bounded blocks per thread instead of building a complete 32-bit copy. • Also seen in OpenBLAS (openblas-016): 342bbc3871 2011-01-24 Present at the start: when all rows fit one block, the driver sets the stride between packed panels to zero, so every panel is written to the same place. • Also seen in OpenBLAS (openblas-018): be327eefd1 2026-11-12 The generic dot product of 16-bit floats converts blocks of 1024 items on the stack instead of allocating two full arrays. On one Zen 2 thread the message gives 1.65 to 1.89 times at n = 1024 and 7.39 to 8.11 times for 100,000 to 1,000,000. • e330629299 2026-11-10 The generic matrix-vector kernels compute from the 16-bit data in place; each call copied 6 * m * n bytes before.

### faiss-069 — Store only the triangle of a pairwise table
Lens: memory-layout · Source: Faiss
Principle: When a table of interactions between M groups is symmetric, or only earlier groups are ever combined with later ones, store only those blocks. Keep the diagonal, which has a different use, as a separate short array.
Why it is faster: Dropping the mirrored half and the diagonal blocks halves the memory for many groups. The remaining blocks for one group are contiguous, which suits a loop over all earlier groups. Index arithmetic becomes slightly more complex.
Applies elsewhere: Web / backend: Hold pairwise similarity or conflict matrices as triangles. • Native / systems: Store distances between nodes once per pair. • Audio / DSP / graphics: Keep symmetric covariance matrices packed. • Embedded: Halve calibration cross-tables in flash.
Watch out: Wrap the indexing in one function. Library routines may expect the full layout.
Seen in Faiss: 9dc75d026d 2023-09-01 Stored only the products of each codebook with the preceding ones for beam-search encoding, and kept the squared norms apart.
Where it doesn't help: when lookups matter more than memory, with 4 or 8 sub-tables in a native build: lookups in the full table ran 1.18-1.20x faster

### faiss-070 — Read large records in place and gather only small ones
Lens: memory-layout · Source: Faiss · Also: SPIRV-Tools
Principle: Copying scattered records into a contiguous buffer helps small records, because the copy is cheap and later access is sequential. For large records the copy itself dominates. Choose by record size and pass pointers for large ones.
Why it is faster: Each large record already spans many cache lines, so it streams well wherever it lies. A copy doubles the memory traffic and pushes other data out of the cache. For small records the copy avoids repeated cache and page misses.
Applies elsewhere: Web / backend: Send large blobs by reference and small ones inline. • Native / systems: Use scatter-gather writes for large buffers and one copy for small ones. • Audio / DSP / graphics: Reference textures, but copy small vertex attributes. • Embedded: Use DMA from the source for large blocks and copy short ones.
Watch out: The storage must not move while pointers are in use. Find the threshold on real hardware and leave a comment with its origin.
Seen in Faiss: 05e0413024 2026-12-15 Used pointers into the vector storage from 768 dimensions up, where the message reports 5.97 to 3.43 s on GIST; below that, gathered rows were faster. • Also seen in SPIRV-Tools (spirv-069): c4dc046399 2018-03-20 Added the pass. The message says that shaders made from HLSL hold many copies of very large arrays, which take time and give drivers trouble because of the space. It handles simple cases only: the source is never written, the target is written exactly once and as a whole, and that write comes before all reads. • bac6ca7568 2025-03-06 The pass also accepts copies between two types that have the same shape but different declarations.

### faiss-071 — Size per-request tables by what is visited
Lens: memory-layout · Source: Faiss
Principle: If a request touches only P of L partitions, do not allocate one entry per partition. Index the table by the position in the request's visit list. Pass that position along with the partition id.
Why it is faster: Memory falls from requests times L to requests times P. Smaller tables stay in cache and need less initialisation. The visit rank is already known in the loop that visits the partitions.
Applies elsewhere: Web / backend: Allocate per selected column, not per column of the schema. • Native / systems: Number live variables compactly before building tables. • Audio / DSP / graphics: Hold per-visible-object data in frame-local arrays. • Embedded: Map active channels to a small dense range.
Watch out: A list visited twice in one request gets two entries, which is correct but must be expected by consumers.
Seen in Faiss: 6ca45d23a7 2025-10-30 Stored query factors per visited list and not per existing list, which the message puts at 1,000 times less memory for 10,000 lists and 10 probes.

### faiss-072 — Store the scan bits and the remaining bits separately, each once
Lens: memory-layout · Source: Faiss
Principle: A two-stage search scans the leading bits of a code and refines with the full code. Do not store the full code next to the leading bits. Store only the rest, and join the two parts when refining.
Why it is faster: The leading bits already exist in the scan layout, so a second copy wastes memory. Joining costs a shift and an OR for the few refined items. The scan itself is unchanged.
Applies elsewhere: Web / backend: Split keys into an indexed prefix and a stored suffix. • Native / systems: Hold hash tags in the bucket and the remaining bits in the entry. • Audio / DSP / graphics: Store a base layer and an enhancement layer. • Embedded: Pack coarse and fine readings into separate arrays.
Watch out: Every update must write both parts. Items that are refined often may justify the full copy for its locality.
Seen in Faiss: 7f6bf10b1c 2026-09-25 Kept only the bits that the fast scan does not read; an 8-bit code now takes 8 instead of 12 bits per dimension, for flat and inverted indexes.

### faiss-075 — Free the source while the target grows
Lens: allocation · Source: Faiss · Also: Polars
Principle: When converting one large structure into another, avoid holding both completely. Convert part by part and release each source part when it is done. Drop temporary buffers as soon as their last reader has finished.
Why it is faster: Peak memory decides which machine is needed or whether a job is killed. Merging an allocation pass and a fill pass into one loop allows each part to be replaced in turn. The conversion can no longer restart from the untouched source.
Applies elsewhere: Web / backend: Stream migrations instead of loading both versions. • Native / systems: Free compiler passes' data structures as soon as the next form exists. • Audio / DSP / graphics: Release source images after the upload to the GPU. • Embedded: Convert in place, block by block.
Watch out: Allocators may keep freed memory. Check resident memory and not only the sum of allocations, and think about failures halfway.
Seen in Faiss: 1e69d5ab20 2026-05-04 Merged two loops so that each list is allocated and replaced in turn; for a 148 GB index the message describes a spike of 165 GB against about 9 GB steady. • 3f08095cee 2026-09-25 Released a training sample directly after it was transformed; average memory fell by 323.7 MiB in the measured build. • Also seen in Polars (polars-100): 09bedd3c89 2026-11-04 Joins build from spilled frames in batches: low-priority tasks insert into the partitions while high-priority tasks load the next batch and free the previous one, with frames still in memory first. • a26073c8b2 2026-10-25 The final phase of a sort limits how many buckets are sorted ahead by memory, and compacts owned frames so their old chunks are released.

### faiss-078 — Build in growing batches against a frozen snapshot
Lens: concurrency · Source: Faiss
Principle: Parallel insertion into a shared structure needs locks and gives a different result on each run. Instead, insert in batches: all items of a batch search the frozen structure, then their updates are merged. Let batch sizes grow with the structure, and cap them at a small share of the total.
Why it is faster: Reading a frozen structure needs no locks. Reverse updates are collected in a buffer, partitioned by target and applied with one owner per target, so there is no contention. If merging sorts by a total order, the result does not depend on the number of threads.
Applies elsewhere: Web / backend: Apply writes to an index in batches over an immutable snapshot. • Native / systems: Build spatial trees or graphs in rounds. • Audio / DSP / graphics: Update particle neighbour lists from the previous frame's state. • Embedded: Collect changes and apply them in one critical section.
Watch out: Items in one batch do not see each other until the merge. Keep batches small relative to the structure, and check quality for data in an unlucky order.
Seen in Faiss: a424dcb809 2026-08-10 Added a deterministic graph build with prefix-doubling batches, a buffer of reverse links filled through an atomic position, and a partition by target so that one thread merges each group. • a74867cf56 2026-09-14 Removed the lock-based construction, which leaves the batch build as the only one.

### faiss-080 — Scale the interval between checks with the number of threads
Lens: concurrency · Source: Faiss
Principle: If work is cut into chunks so that a cancel request can be noticed, the chunk size must reflect the total throughput. Multiply the single-thread chunk by the number of threads. The delay until a check stays the same in time.
Why it is faster: Each chunk is a parallel region with a barrier. With many threads, a chunk sized for one thread gives each of them only a few items, and the barriers dominate. Larger chunks keep the work per thread constant.
Applies elsewhere: Web / backend: Set progress or heartbeat intervals by time and not by item count. • Native / systems: Scale safepoint or poll intervals with parallelism. • Audio / DSP / graphics: Check for abort per frame group in parallel renderers. • Embedded: Feed the watchdog by elapsed time.
Watch out: If actual threads are fewer than the maximum, the reaction gets slower. Limit the period where a fast response is required.
Seen in Faiss: 0a32a42fea 2026-10-26 Multiplied the search period of graph indexes by the thread count: training with 65,536 centroids on 316 threads went from 51.3 to 18.6 s for HNSW32.

### faiss-084 — Build one hash table in parallel by address range
Lens: concurrency · Source: Faiss · Also: Velox
Principle: Let the high bits of the slot number define a partition. Sort the keys by partition, then let each thread insert the keys of whole partitions. Probing wraps within the partition, so threads never touch the same slots.
Why it is faster: No locks or atomic operations are needed for insertion, and each thread works in a cache-friendly range. Lookups must use the same wrap rule. An unlucky partition can fill up while the table has room elsewhere.
Applies elsewhere: Web / backend: Load a cache snapshot with one worker per hash range. • Native / systems: Use radix partitioning in hash joins. • Audio / DSP / graphics: Build spatial hashes per frame in parallel. • Embedded: Give each core its own range of a shared table.
Watch out: Keep the load factor moderate and define what happens when a partition is full: retry with a larger table. Choose it for entries wider than one atomic word. Keys that would run past their range go to a short list that one thread inserts at the end; lookups need no extra rule.
Seen in Faiss: b9ea339617 2023-05-16 Added a hash table from 64-bit ids to 64-bit positions for direct lookup, filled in parallel by buckets and probed with the same wrap rule; a full bucket raises an error. • Also seen in Velox (velox-134): 765cc2d793 2022-09-19 Join build: the partition of a row is a range of tag groups, stored as bytes side by side; one thread per partition; overflow rows are inserted on one thread after the parallel part. • ce9ff5a71c 2026-04-25 The hashes of overflow rows are kept from the parallel part and no longer computed a second time.
Where it doesn't help: for only 20,000 keys: building on one thread ran 2-2.56x faster than with 8 • for large tables whose entries fit one atomic word: inserts by compare-and-swap were about as fast

### faiss-085 — Merge two sorted runs in parallel by splitting at pivots
Lens: concurrency · Source: Faiss · Also: Polars
Principle: Sorting segments in parallel leaves the merges as a serial bottleneck. Cut one run into equal pieces and find the matching positions in the other run by binary search. Each pair of pieces is merged independently into a known output range.
Why it is faster: The last merge handles all n items and would otherwise use one thread. Splitting costs a few binary searches. The pieces can be unequal in the second run, which limits the balance.
Applies elsewhere: Web / backend: Merge sorted shards with several workers. • Native / systems: Compact sorted runs in a storage engine by key range. • Audio / DSP / graphics: Combine sorted draw lists from several threads. • Embedded: Split a merge between two cores.
Watch out: Runs with one frequent value give badly balanced pieces. Test empty runs and more pieces than items. For a join, take cut keys from both inputs, so each key falls in one piece and both sides stay bounded.
Seen in Faiss: c670118a4e 2017-02-22 The initial import has a parallel argsort that sorts segments and merges them with several threads. • 9f13e43486 2022-12-08 Moved this code to a sorting module next to the parallel bucket sort. • Also seen in Polars (polars-099): 21949514ad 2026-10-31 The streaming merge join splits windows at keys sampled from both sides, every block length of rows, so each key lands in one partition and the estimated cost is linear rather than build times probe rows. • 35a2cb73fd 2026-11-04 Null keys got a defined place in the comparison order, so a run of null rows is no longer rescanned for each probe row.

### faiss-086 — Release the interpreter's global lock around native work
Lens: concurrency · Source: Faiss · Also: Brotli, NumPy
Principle: When a scripting language calls native code that runs long and does not touch interpreter objects, release the global lock for that time. Put this in the binding generator so that all functions get it.
Why it is faster: Other threads of the script can run, start further native calls or perform I/O. The release costs little compared with a long call. Callbacks into the interpreter must take the lock again first.
Applies elsewhere: Web / backend: Release the lock in database drivers, compression and hashing modules. • Native / systems: Declare native calls as blocking in runtimes with managed threads. • Audio / DSP / graphics: Let the interface stay responsive while a filter runs. • Embedded: Drop the scripting lock around waits for hardware.
Watch out: Input arrays can be changed by other threads during the call. Very short functions may lose more by the lock operations than they gain. Decide in each call by the number of elements, and keep the lock for loops of a few hundred cheap steps.
Seen in Faiss: c670118a4e 2017-02-22 The Python bindings of the initial import release the lock around every wrapped call through one rule in swigfaiss.swig. • Also seen in Brotli (brotli-073): 0ee4161 2016-12-12 The Python binding releases the global interpreter lock around the pure C blocks of compression, decompression and dictionary setup. • Also seen in NumPy (numpy-080): 5a5e86f4fc 2013-07-12 Added the threshold of 500 elements to the simple loops over two or three arrays, the output included; about 5 % faster for short three-operand loops. • 48558df899 2014-01-14 Applied it to reductions and to filling an array with one value; small reductions became about 10 % faster, as they avoid two pairs of saving and restoring. The limit is the same today.

### faiss-088 — Pass the remaining work budget into the loop that spends it
Lens: scheduling · Source: Faiss · Also: Faust
Principle: If a request may scan at most N items, do not check the limit only between batches. Give each scan the remaining budget and let it stop inside a batch. Result limits work the same way: stop once every requested slot is filled and no better item can come.
Why it is faster: Batches vary in size, so a check between them overshoots by up to the largest batch. An exact budget bounds the worst-case latency and makes results comparable between storage layouts. The cost is one minimum per batch.
Applies elsewhere: Web / backend: Cap rows read per request inside the storage iterator. • Native / systems: Give garbage collection or compaction steps an exact byte budget. • Audio / DSP / graphics: Limit rays, voices or iterations per frame inside the loop. • Embedded: Bound the work of a background task by a cycle budget.
Watch out: Truncating a batch favours the items stored first. If the order carries meaning, sort batches so that the promising ones come early. A printer should know the length limit too: a graph with shared parts, printed as a tree, can grow exponentially before it is cut.
Seen in Faiss: 75bd1fcacc 2023-01-09 Passed the remaining code budget into the inverted-list scan, so that the limit applies within a list too. • 799bf3aaec 2026-05-01 Added a mode that keeps probing lists past the nominal limit until k results are full, with early stops for the cases where more lists cannot help. • Also seen in Faust (faust-016): 8d0c841036 2026-09-13 The compiler made a name for every function application by printing its argument in full and keeping a few dozen characters. The print now has a budget of 4096 nodes and characters. A chain of eight conditional steps compiled in 0.14 s instead of 5.6 s. With drawings the time fell from 53 to 0.3 s, for which an occurrence map that nobody read was removed too. The generated C++ is byte-identical.

### faiss-089 — Switch algorithms on total work, not on one dimension
Lens: scheduling · Source: Faiss · Also: OpenBLAS
Principle: A rule such as "use the heavy method from 20 items" ignores how large each item is. Express the threshold in the quantity that determines the cost, for example items times dimension. Set it from measurements over both axes.
Why it is faster: The overhead of the heavy method is repaid by total work. With small items a fixed count switches too early, and with large items too late. The product follows the real break-even much better at no cost.
Applies elsewhere: Web / backend: Batch requests by bytes and not by count. • Native / systems: Choose a parallel sort by total bytes. • Audio / DSP / graphics: Switch from direct to FFT convolution by signal times kernel length. • Embedded: Choose DMA or a copy loop by transfer size.
Watch out: The break-even also moves with thread count and library version. Keep the limit configurable. Count the work in numbers read and not in calls: a walk through a graph also reads links. Measured for this catalogue on a Ryzen 9 7900X: with a filter that allowed 10% of 20,000 vectors, the scan was 4.9-7.4x faster than the walk with 16 numbers for each vector, and the walk 3.2-4.3x faster than the scan with 768
Seen in Faiss: 8d8881ee3f 2026-04-04 Replaced a fixed query count with a limit on queries times dimensions, near 128,000. For 20 queries of 128 dimensions the message reports the direct vector path as 10 to 25 times faster than the matrix library. • Also seen in OpenBLAS (openblas-081): a495ffc554 2023-03-26 The limit for symmetric updates changes from the number of rows alone to the product of the triangle size and the inner dimension. • 8533aca964 2019-01-23 The triangular solve decides by the product of rows and columns instead of a single dimension. • 1d51ca5798 2024-10-11 The matrix-vector product for 16-bit floats uses the number of items instead of the number of rows.

### faiss-090 — Split work along the axis that has enough items
Lens: scheduling · Source: Faiss
Principle: A loop over queries cannot use many threads when there are only a few queries. In that case split the data instead: each thread scans its segment for all queries and keeps its own partial results. Merge them at the end.
Why it is faster: The number of parallel tasks is bounded by the length of the axis that is split. Segments of data give every thread work even for a single request. The price is one set of partial results per thread and a merge step.
Applies elsewhere: Web / backend: Fan out one heavy request over partitions. • Native / systems: Parallelise inside a large file when there are few files. • Audio / DSP / graphics: Split a single image into tiles, but many images by image. • Embedded: Divide one long buffer between two cores.
Watch out: Limit the memory for partial results, and make the merge independent of the number of segments.
Seen in Faiss: 17fd3332c7 2026-04-30 Split the database over threads when there are fewer queries than threads: four queries on a million vectors of 128 dimensions with 12 threads went from 56.7 to 8.4 ms. • 1eeeab464c 2026-11-11 Extended the split to larger query counts, where the message shows throughput dropping from 1,286 to 164 queries per second between 59 and 60 queries on 60 threads. • 7ac4a6c2b2 2026-10-30 Looped over segment numbers instead of thread ids, so that no segment is lost when the runtime provides fewer threads. • 230a97f7cb 2022-08-31 Parallelised over both queries and probed lists of an inverted index for small batches.

### faiss-091 — Replace a barrier per block by one long parallel region
Lens: scheduling · Source: Faiss
Principle: If a loop runs over many blocks and starts a parallel region in each, invert the nesting. Start the threads once, give each its own segment, and let it walk its blocks alone. Synchronise only for the final merge.
Why it is faster: Each region ends with a barrier, where all threads wait for the slowest. The cost grows with the number of blocks and of threads, while the work per block may be small. Private segments need private buffers, so bound the block size by memory and refuse the method when the total is too large.
Applies elsewhere: Web / backend: Let workers process whole partitions and merge once, not page by page. • Native / systems: Hoist the parallel region out of time-step or block loops. • Audio / DSP / graphics: Render complete tiles per thread, not one parallel pass per line. • Embedded: Synchronise two cores per buffer and not per sample group.
Watch out: Private partial results grow with threads times queries. Avoid nested threading: the library call inside a segment must run on one thread.
Seen in Faiss: 7767c63963 2026-11-11 Used the segment method for larger query counts whenever its buffers fit in 256 MiB. The message counts about 20,000 synchronisations for 10 million vectors in the block method, whose throughput fell from 188 to 10 queries per second between 125 and 250 queries per call on 176 threads. • 1eeeab464c 2026-11-11 Had raised the limit for the segment method before, after throughput had dropped 3 to 11 times at the switch to the block method.

### faiss-092 — Look for serial steps between parallel ones
Lens: scheduling · Source: Faiss
Principle: After the main computation has been parallelised, the remaining serial steps set the limit. Check the collection of results, the final sort and the merge. If items are independent, give them the same parallel loop.
Why it is faster: While one thread post-processes, all others wait. The share of that step grows with the number of cores. Results per query are independent, so no lock is needed.
Applies elsewhere: Web / backend: Profile response assembly after parallel fetches. • Native / systems: Parallelise the final write or checksum of a build step. • Audio / DSP / graphics: Check mixing and format conversion after parallel rendering. • Embedded: Move post-processing from the main loop into the idle core.
Watch out: A benchmark across parameter values shows such gaps: a cheaper request that takes longer points to a missing parallel path.
Seen in Faiss: 061b68b43a 2021-04-30 Restored multithreading in the result handler of the flat index after a regression report. • 2322afd2d8 2026-05-06 Parallelised three loops after the matrix product, among them the final heap sort, with a minimum size. • 9fcb73f287 2026-12-03 Did the same for the single-result handler; the message notes that asking for one result had been 2.5 to 2.7 times slower than asking for two.

### faiss-094 — Use shrinking chunks when task costs vary
Lens: scheduling · Source: Faiss · Also: libjxl, SLEEF
Principle: If iterations take different time, equal static shares leave threads idle at the end, and handing out single items costs a synchronisation each. Guided scheduling starts with large chunks and makes them smaller toward the end.
Why it is faster: Large first chunks keep the number of scheduling operations low. Small last chunks even out the differences. The benefit depends on the spread of the task times.
Applies elsewhere: Web / backend: Split large work lists into decreasing batches for workers. • Native / systems: Combine with work stealing for irregular recursion. • Audio / DSP / graphics: Schedule tiles of uneven complexity. • Embedded: Hand out large jobs first on dual-core parts.
Watch out: If the expensive items come first, a large first chunk can be the bottleneck. Shuffle or use dynamic scheduling there. Cut the shrinking chunks into a list beforehand; then one atomic add on an index claims a chunk.
Seen in Faiss: f276c47c76 2023-05-04 Changed the query loop of the HNSW search to guided scheduling; the message calls it a minor speed-up. • Also seen in libjxl (libjxl-097): ff09371267 2019-12-27 `jxl/threads/thread_parallel_runner.cc` in the first import works this way with relaxed atomics. A comment compares the schedules: one fixed piece per thread is slower, fixed small pieces are competitive with a well chosen size, and this form was preferred because it has no parameter. • Also seen in SLEEF (sleef-041): 7eee766f6b 2025-08-31 Adds such a parallel loop for the transforms, as an experimental option in place of OpenMP: chunks for up to 3/4, 7/8 and 15/16 of the items and the rest, with sizes of a quarter down to 1/32 of an equal share, are listed first and taken with a relaxed atomic addition.

### faiss-095 — Let a container either own its memory or view a mapped file
Lens: io · Source: Faiss · Also: Lucene, BoringSSL
Principle: Give array members a type that either owns a buffer or refers to external memory. A loader can then point them into a memory-mapped file or a received buffer. Readers use the same interface in both cases.
Why it is faster: Loading becomes a matter of parsing headers, and pages are read on first access. Several processes share the same physical pages. Data on disk must have the layout and alignment used in memory.
Applies elsewhere: Web / backend: Map large read-only dictionaries shared by workers. • Native / systems: Use formats that can be read in place for caches. • Audio / DSP / graphics: Map sample libraries and textures. • Embedded: Read constant tables directly from flash.
Watch out: The mapping must outlive all views. Random access to a cold file causes page faults in the middle of requests, so warm it up where latency matters. A top-level handle that holds its state inside needs no allocation, but must not move while others point to it.
Seen in Faiss: 55a3c2aff4 2025-03-11 Introduced the owned-or-view vector together with memory-mapped and zero-copy readers. • e09c72d189 2026-12-02 Extended it to id maps and graph levels and offsets, which had still copied about 20 bytes per document. • 2bfb420af3 2026-12-11 Aligned stored batches to four bytes so that packed codes with float factors can be mapped too, and kept copied loading for old files. • Also seen in Lucene (lucene-133): ec801b4c54 2019-02-19 The transducer that serves as index of the term dictionary can be read from its file. The default format does this for memory-mapped directories, except for primary key fields. • Also seen in BoringSSL (boringssl-089): 15ba28f839 2022-06-24 Turns the byte builder into one type with two variants, told apart by a flag: a top-level builder that owns its buffer record, and a child that borrows it. Setting up a builder on a fixed buffer no longer allocates and can no longer fail, at the price of a few more branches. The message gives no timing.

### faiss-096 — Keep a small filter in memory and full records on disk
Lens: io · Source: Faiss
Principle: If the data exceeds memory, keep a compact code per record in RAM that yields a lower bound. Read only the pages of records that may still be among the best. Visit pages in the order of their best bound, and stop when no remaining bound can win.
Why it is faster: The filter removes most reads, and grouping candidates by page lets one read serve several records. The best-first order tightens the threshold early. A limited number of parallel requests keeps the device busy without reading pages that would soon be pruned.
Applies elsewhere: Web / backend: Hold key fingerprints in RAM and values on SSD. • Native / systems: Use zone maps or filters to skip pages in storage engines. • Audio / DSP / graphics: Stream detail levels only for regions that pass a coarse test. • Embedded: Keep an index in RAM and the log in external flash.
Watch out: If the bound is statistical, the result is approximate. Many queries with weak bounds turn into random reads of nearly the whole file. Measured for this catalogue on a Ryzen 9 7900X: exact search in 64,000 vectors gained 3.0-6.1x with every read from the drive, 11-15x with 16 reads at once on data without groups, with codes of 8 bits per number. Codes of 2 bits ran at 0.02-0.48x with one read at a time, so spend enough memory on the code.
Seen in Faiss: c8f2838672 2026-11-16 Split binary codes with extra bits: the sign bits of the first dimensions stay in RAM, the rest goes to SSD. Pages are read by ascending bound with 16 requests in flight per thread by default.

### faiss-097 — Wait for a completion instead of polling
Lens: io · Source: Faiss
Principle: In an asynchronous I/O loop, poll without waiting only while other useful work exists. When nothing can be submitted, or the queue is full, ask the kernel to return after at least one completion.
Why it is faster: A loop that polls for zero or more events makes a system call each time, consumes a core and slows other threads. Blocking for one event gives the core back. Latency barely changes, since there was nothing else to do.
Applies elsewhere: Web / backend: Use blocking waits with a timeout in event loops. • Native / systems: Avoid spinning on try-lock or empty queues. • Audio / DSP / graphics: Let the audio thread sleep on its device event. • Embedded: Enter a wait-for-interrupt state when idle.
Watch out: Never block when nothing is in flight. Under very low latency targets, a short spin before blocking may be justified.
Seen in Faiss: b9b78ec03e 2026-11-17 Set the minimum number of events to one when no request can be submitted. With polling, CPU per query had grown from 1,035 to 28,500 thousand cycles between 1 and 64 threads in the message's test.

### faiss-099 — Copy through a pooled ring of pinned buffers
Lens: io · Source: Faiss
Principle: Direct transfers from ordinary memory make the driver stage the data itself or pin the caller's pages for each copy. Keep a small ring of pinned buffers per device, copy into one while the device reads another, and use events to know when a buffer is free. Pool the ring between calls.
Why it is faster: Pinning is slow, so reuse matters. Overlapping the host copy with the device copy hides the cost of the additional step. The buffers permanently occupy memory that cannot be swapped.
Applies elsewhere: Web / backend: Pool aligned buffers for direct file or network I/O. • Native / systems: Use registered buffers with asynchronous I/O interfaces. • Audio / DSP / graphics: Stream textures or vertex data through a persistent mapped ring. • Embedded: Alternate two DMA buffers for continuous transfers.
Watch out: Return the ring to the pool only after all events are complete. For small copies, the overhead exceeds the gain.
Seen in Faiss: 3fc6bcd956 2026-10-12 Copied pageable host memory of more than 64 KiB through pinned buffers in double-buffered 16 MiB chunks on AMD GPUs, with buffers pooled per device. The runtime had pinned the caller's pages for each copy, and the change was made to stop memory access faults on that path.

### faiss-101 — Tile a job so that data larger than device memory still fits
Lens: gpu-rendering · Source: Faiss
Principle: If neither input fits into device memory together with its results, cut both into tiles. Upload one tile pair, compute, and merge the partial results on the host. Choose tile sizes from a given memory limit.
Why it is faster: The device runs large dense kernels, for which it is efficient, and memory use is bounded. The merge on the host handles only k results per query and tile. Transfers cost time, so keep one tile on the device while looping over the other.
Applies elsewhere: Web / backend: Stream batches through an inference device with bounded memory. • Native / systems: Use external-memory joins with the same nesting. • Audio / DSP / graphics: Render images larger than texture limits in tiles. • Embedded: Process external RAM through a small internal buffer.
Watch out: Tiny tiles leave the device idle. Overlap transfer and computation with a second buffer if possible.
Seen in Faiss: 1c1879b17c 2023-05-23 Added limits for the memory used by brute-force search on the GPU; queries and vectors are split and the heaps are merged on the host.

### faiss-102 — Use contiguous access order for each hardware thread
Lens: gpu-rendering · Source: Faiss
Principle: On a GPU, threads of a group should read neighbouring addresses together, while each CPU thread should read a contiguous range. For transposition and copies, pick the assignment of elements to threads accordingly, and make common shapes a special case.
Why it is faster: Accesses of a group to the same line are combined into one memory transaction. A wrong stride makes each thread touch a separate line. Specialising frequent axis orders removes general index arithmetic.
Applies elsewhere: Web / backend: Convert row batches to columns with block copies where possible. • Native / systems: Use blocked transposes on CPUs. • Audio / DSP / graphics: Choose dispatch group shapes that match the texture tiling. • Embedded: Use two-dimensional DMA for transposition.
Watch out: With a stride that is too small, elements are processed several times and the result is still correct. Only a count or a profile reveals it.
Seen in Faiss: d8b64b5122 2021-01-19 Reworked the GPU transpose: corrected the thread stride to all threads of the grid, reordered dimensions, and added a specialised path for swapping outer axes.

### faiss-103 — Count bits with a 16-entry shuffle and reduce once
Lens: compression · Source: Faiss · Also: Valkey
Principle: Without a vector popcount instruction, split bytes into nibbles, look both up in a 16-entry table of bit counts, and add. Sum the byte counts into wide lanes and do the horizontal reduction only once, after the last block.
Why it is faster: A shuffle counts a full vector of nibbles at a time, while scalar popcount handles eight bytes per instruction. Moving the reduction out of the loop matters as much as the count itself, because each reduction needs several dependent steps.
Applies elsewhere: Web / backend: Count set bits in filter bitmaps and sketches. • Native / systems: Compute population counts for bitmap allocators or bitboards. • Audio / DSP / graphics: Count coverage mask bits in tiled rasterisers. • Embedded: Use a 16-entry byte table on cores without a popcount instruction.
Watch out: For short inputs the set-up and the reduction cost more than a few scalar popcounts. Measure at your actual record size.
Seen in Faiss: 1ec0011679 2026-10-27 Replaced scalar popcounts with the nibble table at the AVX-512 level that has no vector popcount. At the level that has one, kept a single vector accumulator instead of reducing after every 64 bytes. • 3c7042f17a 2026-09-10 Let the binary index scans reach the kernels with a native vector popcount; the message reports 1.58 times at 256 bits and 1.41 times at 512 bits on Genoa. • Also seen in Valkey (valkey-067): 79d504742d 2025-02-26 BITCOUNT gets an AVX2 version that looks up 4-bit halves in a vector register. The message shows +116% throughput at 64 KB and +514% at 1 MB, and no gain at 256 bytes. • af25a5247a 2025-05-11 A NEON version uses the per-byte count instruction on blocks of 64 bytes. The message shows +706% at 1 MB.
Where it doesn't help: in a native build with a vector population count: the plain loop, vectorised by the compiler, ran 1.05-1.96x faster • if only the single-word count instruction exists: see the path `ones-in-a-bitmap`; it gave 7.2-15x over a table load for each byte from 256 bytes on, the shuffle 7.2-10.5x • for only 8 bytes: a table load for each byte ran 1.25-1.67x faster

### faiss-104 — Store small integers as bit planes and multiply with AND and popcount
Lens: compression · Source: Faiss · Also: Lucene
Principle: To compute dot products between a one-bit vector and a vector of few-bit integers, rearrange the integers into planes, where plane j holds bit j of every element. The dot product is the weighted sum of popcounts of the ANDed planes.
Why it is faster: A popcount handles 64 or more elements per instruction, so the cost depends on the number of bits and not on the element type. Building the planes costs one pass per query and is repaid over many records. Compare-and-extract instructions build whole words of the planes at once.
Applies elsewhere: Web / backend: Aggregate small integers under a bitmap filter with bit-sliced columns. • Native / systems: Count matching flags over many objects. • Audio / DSP / graphics: Evaluate one-bit sigma-delta streams against multi-bit coefficients. • Embedded: Run binary-weight layers on cores that have a popcount.
Watch out: The method loses its advantage as the number of bits grows. Keep padding bits zero in both operands.
Seen in Faiss: b7f2b0f1fd 2026-07-08 Replaced the per-bit construction of the planes with vector tests that emit 32 or 64 bits of a plane per step. • b1d61c3b88 2026-07-31 Computes the ANDed plane counts and the record's own bit count in the same loop. • Also seen in Lucene (lucene-154): 8856a5f4eb 2025-03-04 A format with one bit per stored value and 4 bits per query value computes this product with bit counts, with a scalar and a vectorised form. Values are centred and each vector gets its own range to keep accuracy.
Where it doesn't help: for integers of 4 or more bits: bytes masked by expanded bits and summed with vector instructions were 1.6-6.0x faster

### faiss-106 — Convert a float to a short unsigned key that sorts the same way
Lens: compression · Source: Faiss · Also: Lucene
Principle: To pack a distance with an id or to sort by integers, convert the float's bits to an unsigned number with the same order. For non-negative values set the sign bit, and for negative values invert all bits. Dropping low mantissa bits gives a 16-bit key.
Why it is faster: Integer comparisons and radix methods replace float comparisons, and a smaller key means more records per cache line. Appending the id gives a total order, so ties break the same way on every run. The short key merges values that differ only in the dropped bits.
Applies elsewhere: Web / backend: Create sortable byte keys for numeric columns. • Native / systems: Radix-sort floats or pack them into atomic words. • Audio / DSP / graphics: Sort draw calls by quantised depth and material id. • Embedded: Keep priorities and ids in one 32-bit word.
Watch out: Values that share a key are ordered by id and not by distance. Re-check with full precision where the difference matters. Store the largest id minus the id in the low bits if the smaller id should win among equal scores.
Seen in Faiss: 7a057952fd 2026-10-06 Kept bounded candidate lists of a graph build as short distance keys with ids, ordered by both, so that parallel insertion in any order gives the same list. • Also seen in Lucene (lucene-109): a309bd6da9 2025-06-06 The queue of the collector for the best scores becomes a heap of 64-bit integers with this layout.
Where it doesn't help: for only 1,000 items, if the short keys go into a counting sort: sorting the floats ran 2.04x faster than counting over 65,536 keys • for collecting the best hits with k up to 100: see the path `best-hits-by-score-and-number`; testing blocks against the threshold gave 7.6-19.3x over a plain heap, packed keys 1.02-2.32x

### faiss-107 — Number a constrained set of vectors by counting instead of listing
Lens: compression · Source: Faiss · Also: Vectorscan
Principle: When only vectors with a certain property occur, for example a fixed sum of squares, give each a consecutive number. Split the vector in halves and use tables of how many halves exist for each partial sum. Encoding and decoding then walk down a small tree.
Why it is faster: The code is as short as the number of valid vectors allows, and no list of them is stored. The tables hold only counts per level and sum. Decoding costs a search per tree level, so caching the decoded vectors for the lowest levels saves most steps.
Applies elsewhere: Web / backend: Turn combinations or permutations into dense integer ids. • Native / systems: Rank sparse bitmaps with a fixed number of set bits. • Audio / DSP / graphics: Encode pulse vectors in audio codecs. • Embedded: Pack constrained configurations into minimal bits.
Watch out: The counts grow quickly and can exceed 64 bits. Check the limits for the chosen dimension and norm. For marks with a minimum distance d the count obeys count(n) = count(n - 1) + count(n - d).
Seen in Faiss: 36ddba9196 2019-09-20 Added a lattice codec for points on a sphere with counts per level and radius, binary search in the cumulative counts for decoding, and a cache for the lowest levels. • Also seen in Vectorscan (vectorscan-116): 904e436f11 2015-10-20 Present in the import (src/nfa/repeat.c and repeatcompile.cpp) as the "sparse optimal" repeat form, with a table built by the recurrence f(r, m) = f(r - 1, m) + f(r - m, m).

### faiss-108 — Compute the position in a packed layout once per record
Lens: compression · Source: Faiss
Principle: Accessor functions for interleaved layouts often derive block, lane and byte from the record number on every field. When reading an entire record, compute these once and step through the fields with a fixed stride.
Why it is faster: The divisions, remainders and bounds logic repeat for every field although only the field number changes. A stride loop needs one addition per field. Tables or shifts can replace the remaining nibble logic.
Applies elsewhere: Web / backend: Resolve the row group and offset once when reading a row from columns. • Native / systems: Use cursors, not indexed getters, for compressed arrays. • Audio / DSP / graphics: Step by the pitch within a tiled image. • Embedded: Advance a bit pointer instead of recomputing it.
Watch out: Real layouts permute lanes within a block. Keep the simple getter as a reference and compare both in tests. Measured for this catalogue on a Ryzen 9 7900X: 2.39-6.11x faster than a call for each field with the data in cache, 1.79-3.26x far beyond it. Where the compiler can inline the getter into the loop over the fields, that alone brought 1.80-4.32x and this change 0.93-1.47x over it; with a constant block size the inlined getter was about as fast or faster for 64 and 256 fields.
Seen in Faiss: ec5e70c655 2026-04-14 Unpacked whole codes from the interleaved fast-scan layout with one address computation per code; the message reports 3.8 to 5.1 times faster unpacking.

### faiss-109 — Replace a dense random matrix with sign flips and butterflies
Lens: signal-processing · Source: Faiss
Principle: A random rotation spreads energy evenly over the dimensions. A dense matrix is not needed for that. Multiply by random signs, apply a fast Walsh-Hadamard transform, and repeat about three times.
Why it is faster: The dense product costs d squared multiplications and d squared stored values. The structured form needs d log d additions and three sign vectors. The dimension must be padded to a power of two, and the result is only approximately a uniform random rotation.
Applies elsewhere: Web / backend: Compress feature vectors with a fast random projection. • Native / systems: Randomise sketches without storing large matrices. • Audio / DSP / graphics: Decorrelate blocks or build diffusion stages of a reverb. • Embedded: Apply a transform that needs only additions and sign changes.
Watch out: Padding can almost double the dimension. Data with special structure may need all three rounds, so check that the energy is really spread.
Seen in Faiss: db9ba35118 2026-03-03 Added a transform with three rounds of random signs and a vectorised Walsh-Hadamard transform, as an alternative to a dense random rotation.
Where it doesn't help: for short vectors of length 16: the dense product ran 2.63-3.13x faster

### faiss-111 — Test that the fast path is really used
Lens: observability · Source: Faiss · Also: Opus
Principle: Optimised variants can be bypassed without any error: a wrong type alias, a missing registration or a missing compiler flag falls back to a slow version that gives the same results. Expose which implementation ran, and assert it in tests.
Why it is faster: Functional tests cannot see the difference, because the fallback is correct. A counter or a name of the selected kernel makes the failure visible at once. This costs one query per call site in the tests and nothing in production.
Applies elsewhere: Web / backend: Assert in integration tests that the cache or index was hit. • Native / systems: Log the chosen implementation at start-up. • Audio / DSP / graphics: Verify that hardware decoding or a compute path is active. • Embedded: Check that data runs from fast memory and that the accelerator was used.
Watch out: Allow for test machines without the feature: compare with what the machine should select, not with a constant. Usual causes: a call that names the portable version directly, a test for one feature when the kernel uses two (AVX2 and FMA), a level compared with == instead of >=, and a build that presumes one level and thereby shuts off the next.
Seen in Faiss: e2359156e0 2026-05-18 Fixed scanners that had been using emulated vector types; the message reports 27 to 44 times lower throughput while all tests passed. • 4a23937417 2026-06-21 Wired up a 512-bit encoding kernel that existed but was not selected, with encoding about six times slower in the meantime. • 3c7042f17a 2026-09-10 Made binary index scans reach the kernels that use the processor's vector popcount. • 204ada93a1 2020-11-30 Added the missing half-precision conversion flag to the build; without it the scalar quantiser had compiled to its unoptimised code. • Also seen in Opus (opus-120): a1ae821c 2016-09-07 In `compute_band_energies` (`celt/bands.c`) and `pitch_search` (`celt/pitch.c`), `celt_inner_prod_c(...)` becomes `celt_inner_prod(..., arch)`, with an `arch` parameter added through `celt_encoder.c` and `opus_multistream_encoder.c`. The message notes x86 float then uses `celt_inner_prod_sse()`; no measurement given. • 9a2c0e34 2023-06-14 `opus_cpu_feature_check()` in `celt/x86/x86cpu.c` now requires CPUID leaf 1 bits 28 (AVX) and 12 (FMA) plus leaf 7 EBX bit 5 (AVX2) before setting `HW_AVX2`; `configure.ac` switches the tier flags from `-mavx` to AVX/FMA/AVX2 flags. No measurement given. • ed900603 2023-11-21 In `silk/x86/main_sse.h` the SSE4.1 static override now requires `!defined(OPUS_X86_MAY_HAVE_AVX2)`, and `silk/x86/x86_silk_map.c` builds its RTCD tables unless `OPUS_X86_PRESUME_AVX2` (was `OPUS_X86_PRESUME_SSE4_1`). Commit subject: "Avoids AVX2 optimizations being disabled". No measurement given. • 9b1da1fb 2024-02-15 In `silk/arm/NSQ_neon.h`, `silk_short_prediction_create_arch_coef` and `silk_noise_shape_quantizer_short_prediction` tested `arch == OPUS_ARCH_ARM_NEON`, so DOTPROD-capable CPUs used the C version; changed to `arch >= OPUS_ARCH_ARM_NEON`. No measurement given.
