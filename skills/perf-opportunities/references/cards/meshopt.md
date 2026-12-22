# meshoptimizer — technique cards (76)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### meshopt-NNN " meshopt.md

### meshopt-001 — Choose among encodings by measuring size, then encode once
Lens: algorithms · Source: meshoptimizer
Principle: When a compressor tries several modes and keeps the smallest, it needs only the size of each candidate, not its bytes. Write a size function that mirrors the encoder and run the real encoder on the winner alone. Sizes that differ in one term can share the rest.
Why it is faster: The size of a packed group is a constant plus a count, which is far cheaper than shifting and storing the bits. Encoding work falls from the number of modes to one.
Applies elsewhere: Web / backend: Picking between JSON, delta or dictionary forms of a payload before serialising. • Native / systems: Column encoding selection in a database, block-type choice in a compressor. • Audio / DSP / graphics: Rice parameter or predictor order selection in lossless audio. • Embedded: Choosing a radio frame format by computed length.
Watch out: The measuring function must match the encoder exactly, or the output overflows its estimate; assert equality in debug builds.
Seen in meshoptimizer: 007c26bb31 2018-04-09 Estimated the size for every bit width rather than re-encoding with each; about 2x faster encoding. • 681f6b1de6 2024-12-19 Computed both control modes from shared measurements since they differ only in the 0-bit and 8-bit cases; about 20% faster at level 1 with an identical bitstream. • Also seen in meshoptimizer (meshopt-008): f8a66949b5 2019-01-31 Early version estimated the number of occupied cells with an oversized byte table, which is approximate but close. • f0c936d21c 2019-02-10 Counts surviving triangles from cell ids without a remap table; the whole simplification became more than 25% faster. • 99ab49af67 2019-02-17 Removed short-circuit branches from the counter; about 40% faster on some workloads, up to 4% overall. • 8754a70e85 2019-10-01 Counts unique cells for point clouds with a dedicated hash set; 200 ms down to 150 ms for 3 million points. • c9d3635bc9 2026-07-24 Looks the number of output triangles up in a 256-entry table per cube configuration when only counting.

### meshopt-002 — Score many candidates on a bitwise-OR summary of each group
Lens: algorithms · Source: meshoptimizer
Principle: When a group cost depends only on which bits are ever set, OR the group together once and evaluate every candidate on that one word. Remove candidates that are equivalent under the cost model before starting.
Why it is faster: It changes the work from candidates times elements to elements plus candidates. For width-style costs the summary loses nothing, because the bit width of the OR equals the largest bit width in the group.
Applies elsewhere: Web / backend: Choosing a bit layout for packed identifiers from a sample. • Native / systems: Radix-sort pass skipping, frame-of-reference width choice. • Audio / DSP / graphics: Finding wasted low bits in lossless audio blocks. • Embedded: Detecting which GPIO or register bits ever change.
Watch out: With an escape mechanism for outliers the OR overestimates groups that hold a single large value. Check how often the estimate picks a different winner.
Seen in meshoptimizer: 62a3197e99 2024-12-18 Restricted the search to rotations 0 to 7, because a rotation by 8 only reorders bytes; 4x fewer candidates. • 60b730ff5b 2024-12-19 Replaced trial encoding of each rotation by an OR of 16 differences per group; 10x faster, and usually the same choice. The real cost also has outlier escapes, so there it is an estimate.

### meshopt-003 — Sort records along a space-filling curve before delta coding them
Lens: algorithms · Source: meshoptimizer
Principle: If record order carries no meaning, sort multi-dimensional records by an interleaved-bit (Morton) key. Neighbours in the stream then become neighbours in space, which makes deltas small in every coordinate and in attributes that vary smoothly.
Why it is faster: Delta coders pay for the distance between consecutive records. A space-filling order bounds that distance in all dimensions at once, and it also improves cache locality for any later spatial processing. The cost is one radix sort on an integer key.
Applies elsewhere: Web / backend: Map tiles, geo points, heat-map samples sent to a client. • Native / systems: Clustering keys for geospatial tables, LSM key design, particle simulation. • Audio / DSP / graphics: Point clouds, splats, light lists, 2-D parameter presets. • Embedded: Batching GPS or scan samples before upload.
Watch out: Any side table that refers to records by index needs the same permutation. Outliers squeeze the quantisation range and collapse the rest into a few keys.
Seen in meshoptimizer: 15670fe213 2019-08-05 Sorted point clouds spatially before encoding; on one scan, color went from 24.5 to 16.5 bits and positions from 48.0 to 20.1 bits. • f16333f87e 2025-04-12 Raised the key from 10 to 16 bits per axis because coarse buckets left dense data poorly ordered; about 50% more sort time. • 7165a255be 2026-10-12 Applied the same order to splat data as a safeguard against badly ordered input.

### meshopt-004 — Aggregate with the simplest statistic that gives the same decision
Lens: algorithms · Source: meshoptimizer
Principle: Check what the accumulated structure is finally used for. If picking the item nearest to the mean gives the same choice as minimising a full quadratic error, keep a sum and a weight and drop the matrix.
Why it is faster: For points, the summed squared distance to all members equals a constant plus the weight times the squared distance to their mean, so the minimiser is the same. The accumulator shrinks and each update takes a few additions, which matters when there is one accumulator per cell.
Applies elsewhere: Web / backend: Clustering map markers, representative sampling for charts. • Native / systems: Online clustering, sketch-style aggregates in a database. • Audio / DSP / graphics: Palette building, voice grouping, light clustering. • Embedded: Keep a running sum instead of a sample window.
Watch out: The identity holds for squared distance to points. It does not hold for plane distances, other norms or per-item weights that differ between build and query.
Seen in meshoptimizer: 3d0f1e2779 2020-04-27 Replaced a bounding sphere computed for every candidate by an incrementally updated average centre, which is close enough for the heuristic. • c59860b04a 2023-10-10 Swapped point quadrics for weighted averages in point cloud simplification; 7 floats per cell including color, against 11 before.

### meshopt-005 — Test a precomputed conservative bound before touching the members of a group
Lens: algorithms · Source: meshoptimizer · Also: Dragonfly
Principle: Summarise a group by a bound that guarantees the answer for all members, for instance a sphere of positions plus a cone of directions. Evaluate one inequality per group and process members only when the bound cannot decide. Replace expensive terms by cheap upper bounds that keep the test safe.
Why it is faster: One dot product and one length replace tens of per-member tests and all their memory traffic. Using sin(a + b) <= sin a + sin b removes trigonometry and an extra stored point, at the cost of slightly fewer rejections.
Applies elsewhere: Web / backend: Skip list sections or map tiles by their bounds before checking items. • Native / systems: Zone maps and min/max block statistics in databases. • Audio / DSP / graphics: Cluster culling, light culling, skipping silent voice groups by peak. • Embedded: Check a block maximum before scanning samples.
Watch out: The bound must be conservative after quantisation too; round the cutoff up. Loose bounds reject nothing and add work. For a list of rules, keep the smallest lower and the largest upper limit, and reset both when the last rule is removed.
Seen in meshoptimizer: 1b42caa3ce 2018-10-29 First version of a direction cone per triangle cluster for culling. • 28432f944a 2018-10-29 Made the test correct for perspective views by adding a cone apex. • 757267df47 2018-11-01 Tightened the cone axis with an approximate bounding sphere of the normals; for example 20% rejected clusters became 24%. • 86aef58617 2018-11-02 Replaced the apex by the bounding sphere using the sine inequality, so no apex has to be stored. • Also seen in Dragonfly (dragonfly-045): 5efc8f11d2 2024-10-06 The tracker of allocations compares the size with the common limits of all bands first. It draws a random number only for a size in the band, and none if every such allocation is tracked.

### meshopt-006 — Move entropy to the low bits before a cheap multiplicative hash
Lens: algorithms · Source: meshoptimizer
Principle: A hash that only multiplies and XORs keeps low zero bits low. Keys such as floats holding whole numbers, aligned addresses or shifted identifiers carry their information in the high bits. Fold those down first with a shift and XOR, and test the hash on such structured keys.
Why it is faster: A power-of-two table uses only the low bits of the hash. If these repeat, probing turns linear and the table becomes quadratic overall. One shift and XOR per word is far cheaper than switching to a full-strength hash.
Applies elsewhere: Web / backend: Hashing numeric tuples or tile coordinates into typed-array tables. • Native / systems: Pointer-keyed tables, partitioning by identifier. • Audio / DSP / graphics: Spatial hashing in physics, voxel lookup, noise functions. • Embedded: Small tables indexed by address or sensor id.
Watch out: Averages on random keys hide this problem. Log probe lengths or unique hash counts on real data, and beware of negative zero comparing equal but hashing differently. Measured for this catalogue on a Ryzen 9 7900X: on evenly random floats it ran at 0.64x to 0.92x of the unshifted hash; on small grids a full 64-bit mix was 1.8x to 2.6x faster.
Seen in meshoptimizer: 26e8b6e62c 2019-02-01 Replaced a longer integer hash with a short multiply-and-shift finaliser that was sufficient. • 761387ad49 2021-04-21 On an export with whole-number coordinates, unique hashes went from 205,457 to 2,525,626; a stronger hash gives 2,525,651. • 54702d7737 2024-06-15 Uses a plain multiply for index keys on purpose, so that sequential identifiers have few conflicts. • 907bbe4d43 2026-04-21 Uses the same spatial hash in the tangent generator and treats negative zero as zero.

### meshopt-007 — Compare hashes, and only look for duplicates that can exist
Lens: algorithms · Source: meshoptimizer
Principle: To remove duplicate large objects, compute a content hash per object once and compare hashes instead of bodies. Count how often each hash occurs and skip the search for objects whose hash is unique. If tiny differences do not matter, quantise before hashing.
Why it is faster: Pairwise comparison of bodies is quadratic and touches all data repeatedly. Hashing is one linear pass, and counting removes the pair loop entirely for the usual case without duplicates.
Applies elsewhere: Web / backend: Asset fingerprinting, response deduplication, ETags. • Native / systems: Block-level deduplication, build caches, object stores. • Audio / DSP / graphics: Sharing identical meshes, textures or sample files. • Embedded: Skip flash writes when the hash of a sector is unchanged.
Watch out: With a short hash or hostile input, confirm with a full compare. Hash every field that matters, including lengths and types.
Seen in meshoptimizer: 333947a75a 2018-11-12 Test helper compares meshes by an order-independent hash instead of sorting; 68.6 s down to 2.9 s in a debug build. • 406a4ade60 2024-10-04 Computes a 128-bit geometry hash per mesh; about 2% of processing time. • 31941ea546 2024-10-04 Merges meshes with equal hashes after checking a few other fields. • 5d90b592dc 2024-10-16 Counts occurrences of each hash and skips the quadratic search for unique ones. • 2aa5a0bde6 2026-02-26 Quantises texture coordinates to a 4x4 subpixel grid before hashing so that jitter does not defeat deduplication. • cda771c815 2026-02-26 Deduplicates rasterised results by content after the fact, catching equal outputs from different inputs.

### meshopt-009 — Clear and visit only the entries a small subset uses
Lens: algorithms · Source: meshoptimizer · Also: Box2D, Brotli, EnTT
Principle: When a call works on a small subset of a large indexed domain, replace whole-domain loops and clears with loops over the subset's indices. Compact the subset to a dense range if several passes follow. Choose the mode by comparing the subset size with the domain size.
Why it is faster: A clear or prefix sum over the full domain costs the same for ten items as for a million, and dominates when the call is repeated per subset. Untouched pages are also never committed.
Applies elsewhere: Web / backend: Resetting per-row flags after a partial update. • Native / systems: Visited arrays in graph queries, per-query scratch in an engine. • Audio / DSP / graphics: Clearing only dirty tiles, updating only active voices. • Embedded: Avoid full-buffer clears in a control loop.
Watch out: All reads must be covered by the cleared set, otherwise stale data leaks between calls. When the subset is nearly everything, the bulk clear is faster. If the touched entries are not known beforehand, append each id to a list when its flag is first set. Overwriting whole pages wins when the live entries fill a large share of the page volume.
Seen in meshoptimizer: 1af1bf87de 2024-06-13 Added a mode that remaps a small subset to a dense range before all passes; built for cases such as 500 triangles out of 800,000. • c6737f6c2f 2024-06-14 Used a bit set for the one array that had to be cleared, 8x cheaper; the clear could be 20% of the run time for small subsets. • 54702d7737 2024-06-15 Replaced a large uninitialised array by a small hash table for the remap, which avoids depending on cheap page allocation. • c623543fc4 2025-01-19 Fills adjacency offsets only for referenced vertices; clustering about 2x faster on 64-triangle subsets of a 1M-triangle mesh, hierarchy build about 25%. • 079e7c65b3 2025-01-20 Clears counts by index as well; a further small gain, larger when pages are fresh. • fb73a796e6 2025-09-12 Clears the last whole-domain array sparsely; about 10% faster in aggregate on hierarchical workloads. • 48aeb4884c 2025-09-17 Clears only the bit groups that are referenced, for meshes with around 90 million vertices. • Also seen in Box2D (box2d-024): 241aa82e4c 2026-05-23 Converted the hash set of moved proxies to bitsets and clears only the bits listed in the move array; the message gives the reason: "avoid a large per step memset in large world scenarios". • Also seen in Brotli (brotli-027): 3ccbf05 2016-06-13 Added initialisation that visits only the buckets of the given data when the input is small. • cdca91b 2017-03-06 Introduced `partial_prepare_threshold`; a comment states that partial preparation is about 100 times slower per bucket, which sets the threshold. • Also seen in EnTT (entt-034): bd00e797a9 2023-01-13 First step: clearing resets the sparse entries in one loop and empties the packed array once, instead of popping each element. • 011054e515 2026-02-20 Switched to whole-page fills. The code comment calls it suboptimal with few entities, but says it exploits the cache far more with many. • 9c5281c79a 2026-03-12 Fix: test that a page exists before filling it.

### meshopt-010 — Validate a slot against the data it points to and never clear the slot table
Lens: algorithms · Source: meshoptimizer
Principle: To find where a key was put in a short list, keep a direct-mapped array from key to position. Do not reset it between lists: treat an entry as valid only when it is below the current length and the list at that position really holds the key.
Why it is faster: The lookup becomes one load and two comparisons instead of a linear scan with an unpredictable exit. Stale entries fail the check, so the cost of clearing disappears.
Applies elsewhere: Web / backend: Merging counts per request over a fixed id space. • Native / systems: Sparse accumulators in sparse matrix products and group-by. • Audio / DSP / graphics: Mapping bones, materials or voices to compact slots per draw or block. • Embedded: Avoids clearing a table on every cycle.
Watch out: The slot array still needs one initial fill to avoid reading undefined memory. The key space must be small enough for a direct array. Measured for this catalogue on a Ryzen 9 7900X: with 1024 possible keys and 64 or more mostly distinct items per group it ran at 0.71x to 0.80x of a full clear.
Seen in meshoptimizer: 107108040d 2026-09-10 Applied it when merging neighbour lists per cluster; partitioning about 7-11% faster for moderate cluster sizes.

### meshopt-011 — Accumulate into a scratch array, then score and reset in the same second walk
Lens: algorithms · Source: meshoptimizer · Also: Eigen
Principle: To rate every neighbour by a total over many links, do not compute each total separately. Walk the links once and add into scratch[neighbour]. Walk them again to score each non-zero entry and set it back to zero.
Why it is faster: Computing totals per neighbour rescans the members each time, which is quadratic or cubic in group size. Accumulation is linear in the number of links, and resetting during the scoring walk avoids a clear.
Applies elsewhere: Web / backend: Recommendation scores from shared tags, related-item counts. • Native / systems: Community detection, sparse matrix rows, group-by over small key sets. • Audio / DSP / graphics: Summing light or bus contributions per target. • Embedded: Vote counting over sensor neighbours.
Watch out: The scratch must return to zero on every exit path, including early ones. It needs one entry per possible target and one copy per thread. Add private buffers in blocks, each thread one range of all buffers, one buffer after the other.
Seen in meshoptimizer: d77d7478ae 2026-06-24 Turned cubic merge scoring into a linear one; about 10% faster at group size 8, about 50% at 32 and about 200x at 1024. The total also comes out for free instead of being recomputed. • Also seen in Eigen (eigen-107): 76beb092c5 2026-06-06 Folds the clearing into the reduction with blocks of 512 rows. The comments explain the avoided pass and the strided access of the simple loop.

### meshopt-012 — Remove finished items from adjacency lists by swapping in the last one
Lens: algorithms · Source: meshoptimizer
Principle: In a greedy algorithm that emits each item once, delete an emitted item from every list that contains it: overwrite it with the last live entry and reduce the count. The count then also tells how much work is left at that node.
Why it is faster: Later scans never visit dead entries, so the "already done" test and its misprediction vanish and scan length falls as the algorithm advances. The live count replaces a second array.
Applies elsewhere: Web / backend: Dependency resolution where finished nodes leave their parents' lists. • Native / systems: Topological scheduling, set cover, elimination orders. • Audio / DSP / graphics: Active-voice lists, triangle ordering. • Embedded: Timer or task lists in fixed arrays.
Watch out: The order inside the list changes, so ties may resolve differently. Do not remove entries while another loop walks the same list.
Seen in meshoptimizer: 3aadcc043c 2017-08-12 Removed emitted triangles from the vertex lists; about 1.2x faster on most meshes and about 1.8x on one large model. • c5f6318fbe 2020-04-28 Did the same in the cluster builder and skipped candidates that cannot win; 1.5x faster together. • 2c24381273 2023-12-07 Reused the list length as the live counter and dropped the separate buffer. • bde7c19dd9 2025-01-18 Applied the same buffer removal to the cluster builder.

### meshopt-013 — Reset a cache or visited set by moving a counter
Lens: algorithms · Source: meshoptimizer
Principle: Store the time of the last insertion per key, and treat a key as present when the current time minus its stamp is small enough. Advancing the time by more than the window empties the structure at once.
Why it is faster: It turns a clear proportional to the key space into one addition, and it models a FIFO window with one subtraction per lookup and no queue or search.
Applies elsewhere: Web / backend: Per-render visited flags, request-scoped memo tables. • Native / systems: Graph traversal marks, query-scoped hash tables, TLB-style generations. • Audio / DSP / graphics: Voice or tile caches per frame. • Embedded: Debounce windows, duplicate-packet filters.
Watch out: Counter wraparound can revive very old stamps. Use a wide counter, refill on wrap, or accept false hits only where they are harmless.
Seen in meshoptimizer: a2bc5bed6a 2017-08-07 Overdraw clustering resets its simulated cache at each cluster start with one addition. • 0a32fd1f5c 2017-10-28 The cache analyser models flushes at batch boundaries by jumping the timestamp ahead. • 02c0a05135 2024-03-29 Small meshlet cache keeps 8-bit stamps and relies on wraparound; a rare false match only affects quality.

### meshopt-014 — Order by the exponent and top mantissa bits with one counting sort
Lens: algorithms · Source: meshoptimizer
Principle: For non-negative floats the bit pattern grows with the value. If a rough order is enough, use the exponent and the first few mantissa bits as an integer key and do a single counting sort that outputs indices. Clamp keys above a useful limit into the last bin.
Why it is faster: One histogram pass and one scatter pass replace n log n comparisons with unpredictable branches. The key gives constant relative precision over the complete range, and the histogram fits in the first-level cache or on the stack.
Applies elsewhere: Web / backend: Rough ranking of large result sets before exact sorting of the top slice. • Native / systems: Priority bucketing, scheduling by cost, histogram-based top-k. • Audio / DSP / graphics: Depth sorting of particles or draws, ordering partials by energy. • Embedded: Deterministic time sort with a fixed table.
Watch out: Negative values need a sign fix, and NaN lands in the last bin. Do not use it when ties or exact order affect correctness.
Seen in meshoptimizer: d9ca4edbe7 2018-04-20 Sorted clusters by an 11-bit quantised key instead of a comparison sort; about 100 ms down to about 4 ms. • 1e1b43aa8a 2018-05-08 Took 11 top bits of the float error as the key; simplification of one model went from 6.5 s to 3.6 s. • 9dddd2f866 2024-09-17 Moved to 12 bits for a better order and clamped the exponent range so that the histogram stays small; sometimes also needs fewer passes.

### meshopt-015 — Radix sort floats by flipping bits, and drop low bits to save a pass
Lens: algorithms · Source: meshoptimizer · Also: Folly, Polars
Principle: Map a float to an unsigned integer that sorts the same way: flip the sign bit of positive numbers and all bits of negative ones. If the consumer is approximate, ignore a few low mantissa bits so that the key divides into fewer or narrower digits.
Why it is faster: Radix passes do linear work without data-dependent branches. Dropping 2 of 32 bits allows three 10-bit passes with 1,024 counters each, which stay in the first-level cache, where 11-bit digits would need twice as many.
Applies elsewhere: Web / backend: Sorting large Float32Array columns by index. • Native / systems: Sorting numeric columns, building sorted runs. • Audio / DSP / graphics: Back-to-front transparency, sweep-and-prune broad phase. • Embedded: Bounded time, needs a second index buffer.
Watch out: NaN sorts to the ends, and -0 sorts before +0. For small arrays a comparison sort is faster, because the histograms have a fixed cost. Measured for this catalogue on a Ryzen 9 7900X: from 50000 items, radix sorting key and index together was 1.4x to 1.6x faster than reading keys through the index. Signed integers need only their sign bit flipped before the same passes. To treat -0 and +0 as equal, map one zero to the other first, because the integer keys keep them apart.
Seen in meshoptimizer: d30b20bd13 2025-04-14 Replaced comparison sorts of box centres on each axis by a 3-pass 10-bit radix sort on 30 bits; about 40% faster clustering together with a smaller box record. • Also seen in Folly (folly-005): e7e9aa788f 2025-05-29 Avoided its roughly 18 kB buffer for small arrays. • 46afdbec8f 2026-02-23 Added a stable radix sort for floating-point keys with alternating buffers and insertion sort below 16 elements. • Also seen in Polars (polars-060): 967e6a0625 2026-11-13 Selection maps values to unsigned integer keys that order like the column's total order; the sign of NaN is cleared so that NaN sorts above infinity. • 0840243fa4 2026-11-12 The parallel selection works on the same integer keys.

### meshopt-016 — Sort once per axis and split the sorted lists by a side flag
Lens: algorithms · Source: meshoptimizer
Principle: A recursive split that needs sorted order on several axes does not have to sort at each level. Sort indices once per axis. After choosing a split on one axis, flag each item as left or right and partition the other lists stably by the flag, which preserves their order.
Why it is faster: Sorting per node adds a log factor and unpredictable compares. A stable partition is one linear pass with a branch-free cursor update, and flags are small enough to stay in the cache.
Applies elsewhere: Web / backend: Treemap or tile builders over several sort orders. • Native / systems: Decision-tree training on presorted features, k-d tree and R-tree builds. • Audio / DSP / graphics: Bounding hierarchy construction for ray tracing. • Embedded: Rarely needed; helps with offline tools.
Watch out: Needs one index list per axis plus a temporary. With ties, both approaches give valid orders only if the sort is stable.
Seen in meshoptimizer: 1c71e00051 2025-04-12 Introduced the box-hierarchy cluster builder with this structure. • e702498d38 2025-06-04 Uses the same partition for spatial point clustering with aligned splits.

### meshopt-017 — Sweep once from both ends to get every split cost
Lens: algorithms · Source: meshoptimizer · Also: Embree
Principle: If the cost of cutting a sorted sequence depends on an aggregate of the left part and one of the right part, compute running aggregates from both ends in one loop and store them. Each cut is then evaluated in constant time.
Why it is faster: It replaces a quadratic recomputation by two running values. Processing one axis per loop keeps the accumulators in registers and halves or thirds the scratch memory.
Applies elsewhere: Web / backend: Best breakpoint in a time series, line-breaking costs. • Native / systems: Histogram bucketing, page split decisions, decision-tree splits. • Audio / DSP / graphics: Segmenting a signal by energy, hierarchy building. • Embedded: Change-point detection over a buffer.
Watch out: The aggregate must be mergeable, such as min, max, sum or union. The two arrays run in opposite directions, so check the index of the right part.
Seen in meshoptimizer: 1c71e00051 2025-04-12 Computes box areas from both directions before choosing the split. • 5a5a6e08d6 2025-04-14 Swapped the loops so each axis is swept on its own; better generated code and room for smaller scratch memory. • Also seen in Embree (embree-008): b5dcb1e424 2013-11-30 The first import (kernels/xeon/builders/heuristic_binning.cpp) finds the best split this way, for three axes at a time. • d8a2670c84 2015-09-29 Kept 16 bins inside vector registers and computed the running sums with vector prefix operations; c53d25f08e and cb4f32630b belong to the same work.

### meshopt-018 — Split by the mean and stop at small leaves instead of building a perfect tree
Lens: algorithms · Source: meshoptimizer
Principle: For a tree that is built once and queried a moderate number of times, choose the axis with the largest variance, partition around the mean, and stop at about eight items per leaf. Store nodes depth first, so that the left child follows its parent and only the right child needs an offset.
Why it is faster: Mean and variance come from one pass and partitioning is linear, while an exact median requires sorting or selection. Larger leaves remove most of the nodes and replace pointer chasing by a short scan of adjacent entries.
Applies elsewhere: Web / backend: Hit-testing indexes rebuilt per data load. • Native / systems: Nearest-neighbour preprocessing, bulk-loaded spatial indexes. • Audio / DSP / graphics: Photon maps, voxelisation, nearest-color search. • Embedded: Small static maps built at start-up.
Watch out: Skewed data can create long thin trees, so a depth limit is required. For very many queries a better-balanced tree repays its build cost.
Seen in meshoptimizer: e23ed382de 2021-01-11 Added a k-d tree to replace a brute-force nearest search. • 6c9e947011 2021-01-11 Partitioned at the middle of the box first and sorted only as a fallback; 1.3 s down to 0.8 s. • 3d2c32cc66 2021-01-12 Allowed several points per leaf; leaf size 8 doubled cluster build performance on one large scene. • 12550e2fc8 2021-01-12 Split at the average position, which needs fewer fallbacks; 25% faster end to end on the same scene. • 66f6e22d63 2021-01-12 Changed to a depth-first layout with an implicit left child. • 40a94b1731 2021-01-12 Chose the near child by arithmetic instead of a branch. • c9e1f2c4bc 2021-01-13 Selected the axis by variance computed online, which is less sensitive to outliers.

### meshopt-019 — Cap recursion depth and separate the termination rule from the balance heuristic
Lens: algorithms · Source: meshoptimizer · Also: Highway, Rayon
Principle: Give divide-and-conquer code an explicit depth limit with a correct, slower fallback. Keep "this split makes no progress" as a hard stop, and treat "this split is unbalanced" as a preference that applies only while the remaining size is small.
Why it is faster: Outliers, duplicates or NaN can make each split peel off a few items, which turns n log n into n squared and overflows the stack. Conversely, stopping at the first unbalanced split leaves a huge leaf that each query scans linearly.
Applies elsewhere: Web / backend: Recursive layout or JSON processing on user data. • Native / systems: Quicksort with fallback, parsers, R-tree splits. • Audio / DSP / graphics: Scene hierarchies with one far-away object. • Embedded: Hard stack limits make the cap mandatory.
Watch out: The fallback must accept any size. Test with all-equal, exponentially spaced and NaN inputs. Set the limit so high that honest input never reaches it, and test the fallback separately. Count only badly unbalanced splits, not every level, and allow about log2(n) of them, so deep but balanced recursion never triggers the fallback.
Seen in meshoptimizer: 0d41bb0b59 2025-04-15 Limited hierarchy depth to 50, where about 30 is the most seen in practice; protects against quadratic time and linear stack on invalid input. • 80a610855f 2025-10-30 Enforced a strict depth limit in the k-d tree as well. • a4cac8f9a1 2026-10-05 Kept splitting large unbalanced nodes, because one outlier could otherwise put almost everything in one leaf. • Also seen in Highway (highway-005): f1391b5747 2022-02-01 Ships the vector quicksort with a heapsort fallback. • 704ef25a87 2022-06-21 Switches the fallback to a linear-time bottom-up heap construction. • 44886ad426 2023-06-19 Its diff shows the limit: 50 levels, with a comment that computing the exact log2 would not help because the limit should never be reached. • Also seen in Rayon (rayon-012): a7c6f49 2017-06-22 Gave the parallel quicksort a limit on imbalanced partitions, a partition being bad when its smaller side is under an eighth of the length, and heapsort as the fallback. • 859ce3c 2022-06-24 Tuned that heapsort later.

### meshopt-020 — Guess by interpolation first and fall back to bisection
Lens: algorithms · Source: meshoptimizer · Also: Eigen
Principle: To find the parameter at which a monotone but expensive function crosses a target, use the values already measured at the bracket ends to interpolate the next probe. Clamp the probe strictly inside the bracket, and switch to plain bisection after a few probes to guarantee convergence.
Why it is faster: When each probe is a pass over all the data, the number of probes is the cost. Interpolation uses the measured values and typically lands close within a few steps, while bisection ignores them and always needs log2 of the range.
Applies elsewhere: Web / backend: Fit-to-size problems: font size, image quality for a byte budget. • Native / systems: Search in sorted pages with known end keys, rate limits, threshold tuning. • Audio / DSP / graphics: Encoder rate control, loudness targets, level-of-detail budgets. • Embedded: Calibration loops with slow measurements.
Watch out: Without the clamp a flat region can stall the search. Heavily skewed functions gain little, hence the probe limit. If the function is a pole plus a constant, fit a/x + b through the last two points instead of a line.
Seen in meshoptimizer: bab1395ddb 2019-01-31 Started with a plain binary search over grid resolution, ten steps per run. • ac6c1e3897 2019-02-08 Combined five interpolation passes with a bisection fallback. • 755e4594d6 2019-02-08 Clamped each guess inside the bracket and stopped on an exact hit. • de0f0cab17 2019-05-25 Fitted a three-point curve instead of a line; 2400 passes in 14 s down to 2000 passes in 13 s over a full model collection. • Also seen in Eigen (eigen-012): 16cbd3d72d 2013-08-27 Replaced bisection for the secular equation by a fit of the form `a / mu + b`, with bisection as the fallback, as the message says. • 3d056c4025 2026-09-14 Reduced unnecessary bisections. The comments name the cases that still bisect: flat fits and reciprocals that may overflow.

### meshopt-021 — Replace a priority queue by sorted passes with locks and an error limit
Lens: algorithms · Source: meshoptimizer
Principle: A greedy algorithm that always applies the cheapest operation can be run in passes: rank all candidates once, apply them in order, and skip any that touch something already changed in this pass. End the pass when costs climb well beyond what the goal should require, then rank again.
Why it is faster: A heap needs an update for all neighbours after each step, with random memory access. A pass is a linear scoring loop, a linear sort and a linear apply loop. Locks keep the costs used in a pass valid, since nothing ranked is modified twice.
Applies elsewhere: Web / backend: Merging nearby map markers or events into clusters. • Native / systems: Compaction picking, graph coarsening, rebalancing plans. • Audio / DSP / graphics: Mesh decimation, palette reduction, event thinning. • Embedded: Avoids dynamic heaps; works with fixed arrays.
Watch out: The factor on the limit controls quality against speed. Guard against passes that apply only a few operations, or the pass count explodes.
Seen in meshoptimizer: bb4192005d 2017-07-22 Limited the cost accepted in one pass relative to the goal, trading pass count against quality. • a83b71026e 2018-09-17 Tracked the exact number of removed triangles, which avoids small final passes. • 6fda9ea145 2019-03-16 Relaxed the early stop when a pass had made little progress, which had caused very many passes on odd inputs. • 3fb8dce5d8 2020-12-28 Moved the cost limit along when candidates turn out to be invalid; many fewer passes on some models. • 15b89b684b 2020-12-28 Validated each step against positions already changed in the pass, which removes the need to lock wider neighbourhoods. • 17e02c49d0 2024-09-16 Never stops at a cost lower than one already accepted; about 10% faster on one large model.

### meshopt-022 — Evaluate a symmetric candidate once and keep only the better direction
Lens: algorithms · Source: meshoptimizer
Principle: When a structure lists each pair from both sides, skip one side by an ordering rule on the ids. If both directions are possible outcomes, evaluate them together and store only the cheaper one.
Why it is faster: It halves the evaluations and, more importantly, the number of candidates to be stored and sorted afterwards. The order test is a single comparison.
Applies elsewhere: Web / backend: Similarity matrices, friend-pair suggestions. • Native / systems: Undirected graph algorithms, self joins with a < b. • Audio / DSP / graphics: Collision pairs, edge detection in meshes. • Embedded: Half matrices for pairwise distances.
Watch out: The rule needs both visits to exist; a one-sided entry would be lost. The project applies it only to edges classified as two-sided.
Seen in meshoptimizer: d58bf0fcb1 2017-06-19 Stored only the cheaper direction of each edge; large meshes about 2x faster. • 53a885dcb8 2018-08-30 Skipped the second visit of edges known to occur twice; five detail levels in 1.0 s instead of 1.5 s. • 2fb9f5be35 2024-11-06 Stopped evaluating the reverse direction for edges that can only go one way.

### meshopt-024 — Keep a small capped list of promising restart points
Lens: algorithms · Source: meshoptimizer
Principle: When a greedy process runs out of local candidates, a global search for the next start is expensive. Collect a few candidates as you go, drop those already used, and choose the best of what remains by the global criterion.
Why it is faster: The restart costs a scan of a fixed small list, whatever the input size. A capped list keeps the global direction nearly as good as a full search.
Applies elsewhere: Web / backend: Prefetch queues, "continue where you left off" suggestions. • Native / systems: Allocator hints for the next free region, crawl frontiers. • Audio / DSP / graphics: Region growing in images, voice allocation. • Embedded: Fixed-size candidate buffers.
Watch out: Quality depends on what is dropped at capacity. The fallback must exist, otherwise isolated items are never reached.
Seen in meshoptimizer: c07c8ad317 2025-03-07 Introduced a triangle seed list of limited size to steer where new clusters start. • 9a6a289b74 2025-03-07 Prunes used seeds and selects the next start by combined liveness and distance.

### meshopt-025 — Make hierarchy errors monotone so that every node can decide on its own
Lens: algorithms · Source: meshoptimizer
Principle: To choose a level of detail from a hierarchy, store in each node its own error and the error of its parent, and ensure that a parent error is never smaller than a child error. A node belongs to the cut exactly when its own error is acceptable and its parent's is not.
Why it is faster: The decision needs no traversal order, no communication and no neighbour state, so all nodes can be tested in parallel. A separate bounding tree that stores the largest error of each subtree lets whole regions be skipped.
Applies elsewhere: Web / backend: Zoom levels of map or timeline aggregates. • Native / systems: Multi-resolution rollups, LSM or sketch hierarchies. • Audio / DSP / graphics: Geometry and texture level selection on the GPU, waveform mipmaps. • Embedded: Selecting log resolution by age.
Watch out: If monotonicity is violated even by rounding, items appear twice or vanish. Compute the stored parent error once, and give all siblings the identical value.
Seen in meshoptimizer: 9366cd6cb7 2024-09-03 Started the demo of a hierarchical clustered level-of-detail pipeline. • 919042f8d2 2025-09-22 Rebuilt it as a reusable single-header library. • bfcd537c83 2026-05-29 Added a bounding hierarchy over cluster groups so that traversal stops where the stored bound is within the threshold. • 922318a049 2026-05-29 Showed that the hierarchical query selects the same clusters as the flat per-cluster test.

### meshopt-027 — Carry the overlapping half of a window code to the next step
Lens: algorithms · Source: meshoptimizer
Principle: If a table index is built from a neighbourhood that moves by one cell, half of its bits were already computed in the last step. Lay out the bits so that the old half can be reused by a shift, and read only the new cells.
Why it is faster: It halves the loads and comparisons per step and replaces nested offset loops by a fixed expression.
Applies elsewhere: Web / backend: Marching squares for contour maps. • Native / systems: Rolling hashes, n-gram codes, stencil codes. • Audio / DSP / graphics: Marching cubes, neighbourhood filters, binary image morphology. • Embedded: Touch-grid or low-resolution camera processing.
Watch out: The carried value must be recomputed at each row start, and may not be skipped when the loop body exits early with "continue".
Seen in meshoptimizer: 61a453340a 2026-07-21 Reads four cells per step rather than eight and reuses the previous slice; about 10% faster with Clang and about 20% with GCC.

### meshopt-028 — Do shared per-item work in its own pass, before the branchy consumer
Lens: algorithms · Source: meshoptimizer
Principle: If a consumer loop computes a derived value for an item each time the item is referenced, move the computation to a simple loop over all items first. Accept that some computed values are never used.
Why it is faster: Each item is computed once rather than once per reference, and the loop has predictable control flow and sequential access. The branchy consumer becomes smaller as well.
Applies elsewhere: Web / backend: Format or measure all distinct values before rendering rows. • Native / systems: Common-subexpression passes over dictionary values. • Audio / DSP / graphics: Vertex transforms before triangle processing, per-voice modulation before mixing. • Embedded: Sensor linearisation before the control logic.
Watch out: If only a small share of the items is referenced, the pass wastes work; use a lazily filled cache then. The function must be free of side effects.
Seen in meshoptimizer: 5fa4831687 2026-07-21 Solved each voxel position in a separate pass; about 5% faster with the solver off and 10-15% with it on. • 2cbd55b9ad 2026-07-22 Landed the same split with safeguards, noting that the redundant work for unused items is more than repaid.

### meshopt-029 — Flood fill by whole rows with a work list
Lens: algorithms · Source: meshoptimizer
Principle: Propagate a state through a grid row by row: sweep the row in both directions, then merge the row into its four neighbour rows, and queue a neighbour only if it changed. Detect change by accumulating XOR differences, not by a branch per cell.
Why it is faster: A per-cell queue does several random accesses and branches for each cell. The row merge is a linear loop that vectorises, and the work list handles only rows, so its overhead is small.
Applies elsewhere: Web / backend: Paint-bucket tools and connected regions on canvas. • Native / systems: Reachability over bitmaps, dataflow analysis with bit-vector rows. • Audio / DSP / graphics: Voxel solidification, image segmentation. • Embedded: Fills on small displays with one byte per row in the list.
Watch out: Spiral shapes can queue the same row many times. The grid border must be handled as fixed cells, or the sweeps read out of bounds.
Seen in meshoptimizer: afd153f191 2026-07-20 Added interior classification of a voxel grid with row sweeps and a list of pending rows. • d4c02e5c06 2026-07-20 Replaced the branch and flag by a select and an XOR mask; this fixed vectorisation with GCC and made the fill noticeably faster.

### meshopt-030 — Evaluate shared boundary samples once per parent
Lens: algorithms · Source: meshoptimizer
Principle: When a shape is split into parts that touch, sample points and edges on the shared boundaries are evaluated by both sides. Evaluate the last subdivision level as one unit: compute all distinct points and edges, then combine them for each part through small index tables.
Why it is faster: Sampling is the expensive step, and half or more of it lies on boundaries. Handling the last level together removes most duplicates without a cache or global bookkeeping.
Applies elsewhere: Web / backend: Adaptive curve or contour drawing. • Native / systems: Adaptive quadrature, tiled aggregation with shared borders. • Audio / DSP / graphics: Adaptive tessellation, signed-distance sampling, oversampled waveshaping. • Embedded: Re-use the last sample of one interval as the first of the next.
Watch out: If sampling depends on direction, results change slightly. Sharing across more levels gives smaller gains for more complexity.
Seen in meshoptimizer: 9f5f9cf51b 2026-02-25 First version passes corner samples down the recursion so that they are partly reused. • 843d510837 2026-03-06 Shares edge samples in the last level, 9 instead of 12; rasterisation about 15% faster.

### meshopt-031 — Decide per-stream settings from a sample of blocks
Lens: laziness · Source: meshoptimizer
Principle: A global choice such as a predictor or channel mode does not need every block. Evaluate the candidates on every k-th block and apply the winner to the entire stream.
Why it is faster: Analysis cost drops by the skip factor while the final encoding pass is unchanged. It relies on blocks having similar statistics; the result is always valid data and at worst slightly larger.
Applies elsewhere: Web / backend: Choosing image or text compression settings from sampled chunks. • Native / systems: Query-planner statistics, dictionary-versus-plain decisions in column files. • Audio / DSP / graphics: Selecting stereo mode or predictor family per file. • Embedded: Auto-ranging a sensor from sparse samples.
Watch out: Periodic data can line up with the skip distance. Keep a full-analysis mode to measure how much the sampling loses.
Seen in meshoptimizer: d5380d9aad 2024-12-19 Channel mode estimation looks at a subset of blocks; almost the same compression on a variety of files, with much higher throughput at levels 2 and 3.

### meshopt-032 — Mark exhausted tree branches so that later searches skip them
Lens: laziness · Source: meshoptimizer
Principle: If items in a static search tree are consumed over time, let the search itself notice a leaf whose items are all gone and mark it empty. A parent whose children are both empty is marked in turn on a later visit.
Why it is faster: Nearest-item searches otherwise keep descending into regions with nothing left, and the search radius cannot shrink there. Lazy marking costs one test per visited node and needs no parent links or rebalancing.
Applies elsewhere: Web / backend: Spatial index of map markers that get placed or hidden one by one. • Native / systems: Free-space trees, allocation bitmaps with summary levels. • Audio / DSP / graphics: Particle or photon gathering with consumed samples. • Embedded: Hierarchical ready lists in schedulers.
Watch out: Works only while items are never put back. The tree is modified by queries, so concurrent searches need care.
Seen in meshoptimizer: 374490a3d2 2025-08-28 Changed the leaf encoding so that a child count of zero can mean "empty". • ad11a2d75b 2025-08-28 Deactivated leaves and branches during nearest-neighbour search; 15-35% faster on meshes with many disconnected parts, neutral on others.

### meshopt-033 — Leave dead entries in a heap and discard them when they surface
Lens: laziness · Source: meshoptimizer
Principle: If items in a priority queue can become irrelevant, do not search for and remove them. Mark the item in its own record and test the mark, or a stored version number, when the entry is popped.
Why it is faster: Removing from the middle needs either a linear search or a position index that every heap swap must maintain. Lazy removal costs one extra pop for a dead entry, and a plain array heap replaces a node-based ordered map.
Applies elsewhere: Web / backend: Timer queues with cancellation, debounced jobs. • Native / systems: Shortest-path search, expiry queues, compaction schedulers. • Audio / DSP / graphics: Event schedulers with cancelled notes. • Embedded: Software timers.
Watch out: Dead entries occupy memory; rebuild the heap if cancellations dominate. The staleness test must also catch an item that was pushed again with another priority. Measured for this catalogue on a Ryzen 9 7900X: an indexed heap that updates entries in place was 1.3x to 1.8x faster when every step changes two neighbours.
Seen in meshoptimizer: 8b448b7261 2025-02-12 Replaced an ordered map of groups by an array heap and deferred removal of merged groups until they reach the top.

### meshopt-034 — Remove repeated references once, before the passes that follow
Lens: amortization · Source: meshoptimizer
Principle: If several passes walk a list with repeated entries and each filters or tolerates the repeats, make one compact list without duplicates first. Later passes lose their flag handling, and counts become exact.
Why it is faster: The filter is paid once instead of per pass, every later pass handles fewer elements, and simpler loops compile better. A small direct-mapped cache is enough when missing a few duplicates does no harm.
Applies elsewhere: Web / backend: Normalise id lists at the API boundary. • Native / systems: Distinct before join, batching of page reads. • Audio / DSP / graphics: Unique vertex or texture lists before upload. • Embedded: Coalesce repeated register writes.
Watch out: The caching variant is valid only for idempotent uses such as min and max, not for sums.
Seen in meshoptimizer: 1c293d7e03 2025-05-28 Copied cluster indices without duplicates into a new buffer, which made the adjacency build much faster. • 5582fc1b69 2025-05-28 Removed duplicate handling from that build and turned a group total into a constant-time count. • 94592fc07b 2025-06-02 Computed bounds from the unique list, which cuts the number of positions read dramatically. • a178a43003 2026-02-20 Filters repeated vertices with a 512-entry cache that may let a few through; bounds about 1.5x faster or more.

### meshopt-035 — Overlay two lookup tables where one has bytes the other never uses
Lens: lookup-tables · Source: meshoptimizer
Principle: When two tables share an index, look for entries whose contents do not matter or are always zero. If the live bytes of one fit into the dead bytes of the other, store both in one entry and recover the second with a shift.
Why it is faster: Halving the table halves the cache lines it occupies and removes a load per step. The extraction is one cheap shift, and it can be placed so that the latency-critical value is used directly without any extra step.
Applies elsewhere: Web / backend: Merging parallel typed arrays that share an index and have unused high bits. • Native / systems: Opcode dispatch tables, character class tables, page-table style metadata. • Audio / DSP / graphics: Wavetable or coefficient sets with unused padding. • Embedded: Flash-resident tables where every kilobyte counts.
Watch out: The claim that bytes are dead must hold for every entry; assert it when the table is built. The saving may not show in a microbenchmark that keeps the larger table cached.
Seen in meshoptimizer: 94149a6f1a 2026-01-06 Merged two 4 KB tables into one by storing six increment bytes in the six unused shuffle bytes; 8 KB down to 4 KB for under 5% measured cost on Zen 4.

### meshopt-036 — Put a heuristic in small tables and tune the entries offline
Lens: lookup-tables · Source: meshoptimizer
Principle: If a scoring formula has a few small integer inputs, evaluate it from tables and clamp rare large inputs to the last entry. Once it is a table the formula is no longer needed: let an optimiser search the entries against the real objective.
Why it is faster: Table loads replace powers and square roots in the innermost loop, and the tables occupy a few cache lines. Tuned entries can beat the closed form at no run-time cost.
Applies elsewhere: Web / backend: Ranking weights by bucketed features. • Native / systems: Cache admission scores, cost-model constants, allocator size classes. • Audio / DSP / graphics: Psychoacoustic or envelope tables. • Embedded: Tables in flash in place of a maths library.
Watch out: Tuning overfits to its test set; keep separate validation data. Record how the table was produced so that it can be regenerated.
Seen in meshoptimizer: bf7b5b3a9a 2017-08-05 Moved the valence score to a table, clamped at 31, to avoid a square root and to make the parameters tunable. • b08331afa4 2017-12-22 Added a tool that searches table values with a genetic algorithm against simulated hardware caches. • 5e751ba3fb 2019-06-18 Switched the tuner to differential evolution, which converged much faster. • 5c3cff18cc 2019-06-19 Shipped tables from about one day of tuning on 96 cores; results about 0.6% better across two GPU vendors.

### meshopt-038 — Partition with an unconditional swap and a conditional boundary
Lens: branching-fast-paths · Source: meshoptimizer
Principle: To split an array around a pivot, walk it once, swap the current element with the element at the boundary every time, and advance the boundary only when the element belongs to the left side. The loop invariant holds in both cases, so no branch on the data is needed.
Why it is faster: A good pivot makes the comparison a coin flip, which is the worst case for a branch predictor. The unconditional swap costs two loads and two stores but has no mispredictions, and the single forward scan is friendly to caches.
Applies elsewhere: Web / backend: Top-k or quickselect over scores in a typed array. • Native / systems: Quicksort and quickselect kernels, radix-tree or k-d tree builds. • Audio / DSP / graphics: Splitting draw calls, particles or voices around a threshold. • Embedded: Median filters over index arrays where mispredicts or jitter matter.
Watch out: Elements equal to the pivot all land on one side, so an input of identical keys produces an empty side; the caller needs a fallback for a degenerate split. Measured for this catalogue on a Ryzen 9 7900X: on already ordered keys it ran at 0.15x to 0.75x of a branching two-ended partition; with 5% on one side, 0.65x to 0.88x.
Seen in meshoptimizer: 8688bbfb8f 2021-01-13 Replaced the two-pointer partition used by the k-d tree build with a branchless single-direction version.

### meshopt-039 — Compare a pair of values as one double-width integer
Lens: branching-fast-paths · Source: meshoptimizer
Principle: When a search tests two fields for equality together, concatenate them into one wider integer and compare once. Build the search key outside the loop.
Why it is faster: A two-part test compiles to two branches, and the first one is unpredictable when one field matches often and the other rarely. One comparison leaves one branch that is nearly always not taken.
Applies elsewhere: Web / backend: Composite keys packed into one number when both parts are small. • Native / systems: Hash-table keys, (page, slot) or (term, index) comparisons. • Audio / DSP / graphics: Matching (note, channel) or (material, mesh) pairs. • Embedded: Two 16-bit fields in one 32-bit compare.
Watch out: If the pair was just written as two narrow values, one wide load can stall on store forwarding; the project assembles the key from two loads for that reason. Measured for this catalogue on a Ryzen 9 7900X: when the first value rarely matches, the branch predicts well and it gains nothing, 0.87x to 1.08x.
Seen in meshoptimizer: 6dcbfc523b 2026-10-04 Compared directed edges as 64-bit codes when looking for the next triangle; about 16% faster, on top of about 8% from skipping vertices with no work left. • a28f4ae11d 2026-10-05 Same change in the edge history lookup of the index encoder; 5-10% faster depending on the mesh.

### meshopt-040 — Merge switch cases into one data-driven path with a coarse fast path
Lens: branching-fast-paths · Source: meshoptimizer
Principle: If the cases of a hot switch differ only in constants (shift, mask, skip distance), load those constants from a small table and run one body for all cases. If some cases come in long runs, test for a run of several blocks first and handle it in bulk.
Why it is faster: The indirect jump of a switch mispredicts when block types alternate, which costs more than running a slightly more general body. The coarse test is one well-predicted branch per several blocks, so uniform data keeps its speed.
Applies elsewhere: Web / backend: Interpreters or validators over small opcodes in WebAssembly. • Native / systems: Block decoders in compressors and column stores, bytecode with uniform operations. • Audio / DSP / graphics: Oscillator or filter mode switches per voice expressed as coefficients. • Embedded: Predictable timing: every case takes the same path.
Watch out: Data whose cases are already predictable gets slower; benchmark long runs as well as mixed data.
Seen in meshoptimizer: ad0e66930c 2026-06-10 Merged the 8-bit case into the general vector routine by treating every value as an escape; 3-7% higher decode throughput. • 7a910342b8 2026-06-10 Computed edge-case skip distances with masked shifts instead of conditional moves; 1-2% extra. • c1671a124d 2026-06-10 Added a check for four consecutive zero groups because long runs decoded slower without branches. • d4837af0be 2026-06-18 Rewrote the SSSE3 decoder in the same branch-free style, since branch prediction was the bottleneck on real data. • 9198929609 2026-06-18 Extended the four-group fast path to raw groups and to the newer format.

### meshopt-042 — Reject candidates on the cheap part of a cost before computing the rest
Lens: branching-fast-paths · Source: meshoptimizer · Also: x264
Principle: When a cost is a sum of non-negative terms, compute the cheap ones first and skip the candidate as soon as they exceed the best total so far. For the expensive remainder, replace integer division by a repeated divisor with multiplication by a precomputed float reciprocal.
Why it is faster: Most candidates lose, so most of the expensive work disappears. Integer division is among the slowest scalar instructions, while a float multiply and a truncating conversion are pipelined.
Applies elsewhere: Web / backend: Search ranking: stop scoring when the upper bound cannot win. • Native / systems: Query plan costing, bin packing, scheduling heuristics. • Audio / DSP / graphics: Codebook search with partial distortion elimination. • Embedded: Avoid modulo on cores without a divide instruction.
Watch out: The later terms must not be negative. Adding max - 1 instead of max - 0.5 fails for some divisors, since the reciprocal may round down; verify the value range used.
Seen in meshoptimizer: f2905eaa42 2025-04-21 Skips the fill term of a split cost when the area term is already worse than the best, and computes the padding with float maths instead of integer modulo. • Also seen in x264 (x264-019): 77cc44feea 2013-10-24 Evaluated the chroma cost of combined prediction only if the luma cost was already better; about 100 cycles faster at the highest refinement levels.

### meshopt-043 — Compute the next input position on a separate short path
Lens: cpu-microopt · Source: meshoptimizer
Principle: In variable-length decoding the only value the next iteration needs is the new input position. Derive that number from the raw control bits with a few scalar operations, rather than waiting for the wide decode to produce it. The decodes of successive groups can then overlap.
Why it is faster: An out-of-order core is limited by the longest loop-carried dependency chain. Moving the full vector decode off that chain leaves only a load, a few shifts and a bit count on it. It adds instructions, so it hurts in-order cores and loops that are already throughput bound.
Applies elsewhere: Web / backend: WebAssembly decoders where the engine maps to an out-of-order host CPU. • Native / systems: Variable-length instruction or record scanning: find lengths first, process bodies independently. • Audio / DSP / graphics: Entropy-decoder bit-position updates kept apart from coefficient reconstruction. • Embedded: Useful on application-class cores; skip on in-order microcontrollers.
Watch out: The two paths compute the same count in different ways, so they must agree on every input, including the raw-copy width that has no escapes.
Seen in meshoptimizer: 26bc76ffc7 2022-09-05 Introduced the bypass for 64-bit targets: the escape count comes from 64-bit integer maths on the packed bits, so 16-byte groups overlap. • 44fc280392 2026-06-10 Generalised the bypass to 1, 2 and 4-bit groups with one shift formula and a popcount; 5-15% on Zen 4.

### meshopt-044 — Recompute the running total from raw inputs to break a prefix-sum chain
Lens: cpu-microopt · Source: meshoptimizer
Principle: In a blocked prefix sum every block waits for the last output of the previous block, which itself went through all the inner steps. Compute the next block's starting value directly as "old start plus the sum of this block's inputs". The inner prefix sums then hang off the main chain rather than sitting on it.
Why it is faster: The loop-carried path shrinks from the full prefix-sum latency per vector to one addition per block, so several blocks run at once on a wide core. The horizontal sum is extra work, so the change only pays when the core has execution units to spare.
Applies elsewhere: Web / backend: Rarely visible from script, but applies to WebAssembly SIMD kernels. • Native / systems: Delta-encoded column decoding, offset reconstruction, checksums with a running state. • Audio / DSP / graphics: Delta or DPCM sample decoding, integral images, cumulative envelopes. • Embedded: Only on wide out-of-order application cores; in-order cores lose.
Watch out: The project measured both a gain and a loss depending on the core. Benchmark per target and gate it. With floating point the regrouped sum rounds differently.
Seen in meshoptimizer: c9baf04bd6 2025-01-02 Decodes deltas in groups of four in parallel and completes the prefix sum with a few serial additions; about 20% end to end on an Apple M2. • 95f703898a 2025-01-03 Added the rebase step that recomputes the running value from the four input vectors. • 6498bc4781 2025-01-03 Restricted the rebase to Apple CPUs after measuring a net loss on Graviton2 and Zen 3.

### meshopt-047 — Hand per-lane odd jobs to the scalar units
Lens: cpu-microopt · Source: meshoptimizer
Principle: In a loop that saturates the vector units, move operations the vector set handles poorly (rotates, per-lane variable moves, scattered stores) to scalar code. Pass the lanes through a small stack buffer if extracting them directly is slow.
Why it is faster: Scalar and vector instructions run on different execution ports, so the scalar work overlaps with the next iteration's vector work and is nearly free. Emulating a rotate with vector shifts and ORs adds pressure to the ports that are already full.
Applies elsewhere: Web / backend: WebAssembly SIMD code with 64-bit lane extracts. • Native / systems: Hash kernels, bit-packed writers, gather and scatter emulation. • Audio / DSP / graphics: Table lookups inside an otherwise vectorised oscillator. • Embedded: Dual-issue cores that pair one integer and one SIMD instruction.
Watch out: Works only when the vector units are the bottleneck. Store then narrower reload is fine, but narrow stores followed by a wide reload stall.
Seen in meshoptimizer: 19367e6533 2020-02-16 Wrote rotated 64-bit values straight to the output rather than rebuilding a vector; WebAssembly throughput rose to 2.6 GB/s. • f8fe019b3b 2025-11-06 Went through an explicit stack store so the rotates stay scalar; about 25% faster on Apple M4. • e27b32c743 2025-11-06 Stopped the compiler from vectorising the same rotates; about 40% faster on Graviton 3.

### meshopt-049 — Count bytes above a threshold eight at a time in a plain integer
Lens: cpu-microopt · Source: meshoptimizer
Principle: To count how many bytes are at least t (for t up to 128), load eight bytes into a 64-bit integer, set the top bit of every byte, subtract t from all of them at once and see which top bits survive. A multiply then adds the eight flags together.
Why it is faster: The set top bit gives every byte something to borrow from, so no borrow crosses into its neighbour and eight comparisons take three operations. It behaves the same with every compiler, unlike a loop whose auto-vectorised form varies between them.
Applies elsewhere: Web / backend: Scanning for bytes above ASCII in BigInt-free languages with 64-bit integers, such as Go or Java. • Native / systems: Counting delimiters, control bytes or non-ASCII bytes without SIMD dispatch. • Audio / DSP / graphics: Counting clipped or non-silent 8-bit samples. • Embedded: The same trick works four bytes at a time on 32-bit cores.
Watch out: The multiply adds flags in one byte, so a sum may not exceed 255. For t above 128 the borrow argument breaks and the formula needs changing. Measured for this catalogue on a Ryzen 9 7900X: with 256-bit vectors available the compiler's plain byte loop was faster; this ran at 0.78x of it.
Seen in meshoptimizer: ebf641671e 2025-01-13 Checks a 16-byte group for zero with two 64-bit loads and an OR; 5-10% faster. • 155a6d5c0f 2026-10-05 Rewrote the comparison loop so that compilers vectorise it better; 25-35% faster encoding. • 9f2b6fe712 2026-10-06 Replaced it with 64-bit SWAR because the loop regressed on GCC; versus the main branch about 10-15% faster with GCC and about 70-75% faster with Clang.

### meshopt-050 — Gather one bit per byte with a single 64-bit multiply
Lens: cpu-microopt · Source: meshoptimizer · Also: Highway
Principle: When eight mask bytes are each 0x00 or 0xFF, one multiplication by a suitable constant can bring one bit of each byte into the top byte of the product. That gives an 8-bit mask on targets with no movemask instruction, or where it is slow.
Why it is faster: It replaces a chain of ANDs, shifts and horizontal adds by one multiply and one shift. The constant exploits the known redundancy of all-ones bytes, so the carries land correctly, and a solver can find it when it is hard to derive by hand.
Applies elsewhere: Web / backend: WebAssembly engines where the bitmask instruction is missing or slow. • Native / systems: ARM ports of SSE code that depends on movemask. • Audio / DSP / graphics: Turning per-lane comparison results into a table index for shuffles. • Embedded: Packing eight digital-input flag bytes into one register value.
Watch out: The constant is only valid for bytes that are all zeros or all ones; any other value gives garbage. Newer instruction sets have direct instructions, so measure first.
Seen in meshoptimizer: 199ef259ac 2019-11-06 Reworked the WebAssembly mask extraction to process both halves together with 64-bit folds; about 10-15% faster. • a53af0ea92 2021-03-29 Replaced the folds by a multiply whose constant was found with an SMT solver; about 5% faster. • 33c6f0e8cd 2022-08-07 Used the same constant on NEON instead of horizontal sums; about 2% on an M2. • Also seen in Highway (highway-055): 5d34ad68ef 2021-03-29 Replaces two shift-and-OR steps, an AND and a store of four words with two such multiplications for 16 lanes in WebAssembly.

### meshopt-051 — Spread bits with a few masked shifts instead of a loop per bit
Lens: cpu-microopt · Source: meshoptimizer · Also: Dragonfly
Principle: To insert gaps between the bits of an integer, repeatedly move the upper half of each bit group by a fixed distance and mask. Each step halves the group size, so k bits take about log2(k) steps.
Why it is faster: Work drops from one iteration per bit to a handful of shift, XOR and AND steps with no branches, and it vectorises trivially.
Applies elsewhere: Web / backend: Geohash or quadtree tile keys. • Native / systems: Z-order clustering keys, address swizzling, bitboard tricks. • Audio / DSP / graphics: Texture swizzling, voxel addressing, ordered dither patterns. • Embedded: Display controllers with interleaved bit-planes.
Watch out: The input must already fit the supported bit count; stray high bits corrupt the masks. Dedicated bit-deposit instructions can be faster where present. Measured for this catalogue on a Ryzen 9 7900X: a 1024-entry table was 1.3x to 2.7x faster for 10-bit inputs when the table stayed in cache. The steps in reverse order close gaps between fields, and one multiply-add does such a step for all pairs in a vector.
Seen in meshoptimizer: 07f9172a63 2019-08-05 Replaced one-bit-at-a-time splicing of the Morton key by masked shifts. • f16333f87e 2025-04-12 Widened the same scheme to 20 bits per axis in a 64-bit integer. • Also seen in Dragonfly (dragonfly-051): c18cb8208e 2022-12-18 Unpacks ASCII with vector operations in three mask-and-shift steps. • 69d9ef2c03 2022-12-18 Uses multiply-add instructions to join neighbouring fields in the packing. • d8318dc4b5 2026-08-28 Uses the bit extract and bit deposit instructions of x86-64 in the version for groups of 8 characters, if the build targets them.

### meshopt-052 — Work in unnormalised units so that slow operations do not wait for each other
Lens: cpu-microopt · Source: meshoptimizer
Principle: If a formula divides to normalise and then takes a square root of the normalised values, rearrange it to take the root in the original scale and apply one combined scale factor at the end. The division and the root then depend only on the inputs.
Why it is faster: Division and square root have long latencies. In sequence they add up; side by side they overlap in an out-of-order core at nearly the same instruction count.
Applies elsewhere: Web / backend: Numeric kernels in WebAssembly. • Native / systems: Statistics such as variance plus normalisation, geometry predicates. • Audio / DSP / graphics: Normalising vectors or RMS values where a gain is applied afterwards. • Embedded: Cores where divide and root are separate units; otherwise it still saves one scaling pass.
Watch out: Intermediate values grow with the input scale; check range and precision, especially with 16-bit floats. Clamp before the root as in the original.
Seen in meshoptimizer: c4613352f9 2025-10-09 Quaternion decoder computes w in unscaled space and applies normalisation and output range in one factor; about 15% faster on Zen 4 with Clang.

### meshopt-053 — Carry the scale factor inside the record
Lens: cpu-microopt · Source: meshoptimizer
Principle: If the result is normalised anyway, store what "one" means next to the quantised components and compute with raw integers. One decoder then handles any precision without parameters or tables.
Why it is faster: It removes a multiply per component and makes the bit depth a property of the data rather than of the code path, so there is no dispatch and constants cannot get out of step.
Applies elsewhere: Web / backend: Send integer coordinates plus an extent field instead of fixed-point conventions. • Native / systems: Decimal columns with a per-block scale, histogram counts plus total. • Audio / DSP / graphics: Block floating point samples; packed normals and tangents. • Embedded: Sensor frames that include the full-scale value.
Watch out: A zero or corrupt scale must not divide by zero. The extra component must have room for the value.
Seen in meshoptimizer: 4e3b487393 2020-02-17 Direction filter reads the encoded 1.0 from the third component, so the bit count can vary at no cost. • 47cfd301c2 2025-07-17 Color filter encodes the bit count through the highest set bit of alpha and derives the scale from it.

### meshopt-055 — Keep a linear transform in integers and apply one scale at the end
Lens: cpu-microopt · Source: meshoptimizer
Principle: If all inputs share one quantisation scale, do the additions and subtractions of the transform on raw integers and convert once per output. Let the encoder choose values for which the result is always in range, so that the decoder has no clamps.
Why it is faster: Conversions and multiplies move from every input to a single step, integer additions are cheap and exact, and the clamp instructions disappear from the reader. The range guarantee is checked once at write time.
Applies elsewhere: Web / backend: Canvas or image processing on typed arrays. • Native / systems: Fixed-point money or metric transforms with a final format step. • Audio / DSP / graphics: Mid/side decoding, YCgCo color, wavelet lifting steps. • Embedded: Processors without floating point.
Watch out: Untrusted input can break the range promise; make sure that a wrapped value is only a wrong color and never an out-of-bounds index.
Seen in meshoptimizer: bce3265bf9 2025-07-17 Moved color decoding to integer arithmetic with a single scale; the earlier version was about 10% slower than a more complex filter. The encoder uses a reversible transform with truncation so nothing overflows. • 275f2dcef1 2025-07-17 Vectorised the same integer structure for SSE2.

### meshopt-058 — Convert coordinates to fixed point once and interpolate in integers
Lens: cpu-microopt · Source: meshoptimizer
Principle: Split a coordinate into cell index and fraction with one float-to-integer conversion that keeps fraction bits. A shift gives the index, a mask gives the weight, and the blend uses integer multiplies. Convert to float once at the end.
Why it is faster: The float version converts to integer, back to float for the fraction, and then converts all the samples. Those conversions compete for few execution ports. The integer version needs one conversion per coordinate and balances the load between units.
Applies elsewhere: Web / backend: Canvas resampling, waveform overviews. • Native / systems: Table interpolation in simulation or pricing code. • Audio / DSP / graphics: Wavetable oscillators, variable delay lines, texture sampling. • Embedded: The usual approach where floating point is slow or missing.
Watch out: Eight fraction bits are visible in high-quality audio or deep color; use more bits if the product still fits the integer width. The neighbour index must be clamped at the end.
Seen in meshoptimizer: ed23742e6c 2026-03-26 Switched bilinear sampling to 16.8 fixed-point coordinates and integer blending; about 15% faster end to end on Zen 4 and closer to hardware sampling behaviour.

### meshopt-059 — Compute the next reciprocal while the current iteration uses the last one
Lens: cpu-microopt · Source: meshoptimizer
Principle: When a loop divides several values by the same slowly changing number, compute one reciprocal and multiply. Computing it at the end of the preceding iteration lets it overlap with other work, rather than being waited for.
Why it is faster: Three divisions become one division and three multiplies. The division has long latency, and moving it one iteration ahead takes it off the critical path.
Applies elsewhere: Web / backend: Streaming averages over several metrics. • Native / systems: Online statistics in query engines, k-means centroid updates. • Audio / DSP / graphics: Running loudness or per-channel normalisation. • Embedded: Divide units that take tens of cycles.
Watch out: Multiplying by a reciprocal rounds differently from dividing; do not use it where results must match bit for bit. Measured for this catalogue on a Ryzen 9 7900X: tied with computing one reciprocal at the start of each iteration, 0.96x to 1.05x.
Seen in meshoptimizer: 76ba1853ce 2021-01-14 Folded the divisions of a running mean and variance into one reciprocal computed at the end of the preceding iteration; the whole clustering step became 3-4% faster.

### meshopt-060 — Store only the unique half of a symmetric form and factor its evaluation
Lens: cpu-microopt · Source: meshoptimizer
Principle: A symmetric matrix has n(n+1)/2 distinct entries; store and add only those. Evaluate the quadratic form by grouping terms per variable so that every product is formed once.
Why it is faster: Fewer floats per element means fewer cache lines when accumulating millions of them, and factoring lowers the number of multiplies. For the 4x4 homogeneous case storage goes from 16 to 10 values.
Applies elsewhere: Web / backend: Covariance or distance matrices held in typed arrays. • Native / systems: Kalman filters, normal equations, pairwise distance caches. • Audio / DSP / graphics: Inertia tensors, ellipsoid tests, correlation matrices. • Embedded: State estimation with tight RAM.
Watch out: Rounding changes slightly: the project saw fewer exact zeros, which altered downstream heuristics on some large inputs.
Seen in meshoptimizer: 74f9c9ce64 2017-06-20 Reduced the error quadric from 16 to 10 floats, which also removes some operations when adding. • 7bc87fc170 2018-09-27 Regrouped the evaluation from about 31 to about 22 floating-point operations; roughly 3% on some meshes.

### meshopt-061 — Compute per-item factors once and run only the channels in use
Lens: cpu-microopt · Source: meshoptimizer
Principle: When the same geometric or statistical setup is applied to many channels, split the formula into a shared part per item and a small part per channel. Build a compact list of the channels that have an effect, and compute only those.
Why it is faster: The shared part contains most of the multiplies and the division; hoisting it turns a cost of items times channels times everything into a much smaller inner loop. Dropping inactive channels also shrinks the accumulated state and its cache footprint.
Applies elsewhere: Web / backend: Aggregating many metrics over the same rows; skip hidden chart series. • Native / systems: Multi-column aggregates, regression with shared design matrix. • Audio / DSP / graphics: One envelope or filter coefficient set applied to all channels. • Embedded: Sensor fusion where all axes share the same gains.
Watch out: Regrouped float maths rounds differently. Keep the mapping from compact to original channel numbers for output.
Seen in meshoptimizer: 0b2ad53f4e 2019-05-06 Precomputed the gradient factors of a triangle once and reused them for every attribute. • 1e141fa566 2024-07-12 Remapped attributes so that those with zero weight take neither memory nor time. • 5600d9dab0 2026-07-21 Skipped accumulating solver terms that cost about 7% of run time when the solver is off.

### meshopt-062 — Solve small symmetric systems by LDL factorisation instead of determinants
Lens: cpu-microopt · Source: meshoptimizer
Principle: For a small symmetric system, factor the matrix into a unit lower triangle and a diagonal, then substitute forward and back. Reject the system when a pivot is too small.
Why it is faster: The determinant method evaluates several 3x3 determinants with overlapping products. The factorisation reuses intermediate results, needs no square roots, and loses less precision since it avoids subtracting large products.
Applies elsewhere: Web / backend: Trend fitting and calibration in the browser. • Native / systems: Normal equations, Kalman gain computation. • Audio / DSP / graphics: Low-order linear prediction, least-squares filter design. • Embedded: 3-axis sensor calibration in single precision.
Watch out: Without pivoting this suits positive definite matrices; an indefinite one can hit a tiny pivot although it is solvable. The two methods reject singular inputs at different thresholds. Measured for this catalogue on a Ryzen 9 7900X: with 3 unknowns it ran at 0.72-0.74x of plain determinants without fused multiply-add and at 1.07-1.18x with it; computing the cofactors of the symmetric inverse once was faster in both (1.10-1.37x). With 4 unknowns it gave 3.5-4.9x.
Seen in meshoptimizer: a8777ca0cc 2025-07-26 Replaced the determinant-based quadric solve with an LDL decomposition, described as more efficient and more numerically stable.

### meshopt-063 — Add a combined contribution once when all parts go to the same bucket
Lens: cpu-microopt · Source: meshoptimizer
Principle: If an item contributes the same amount to several buckets, and those buckets are often identical, test for that case and add a pre-multiplied contribution one time.
Why it is faster: Each addition of a wide accumulator touches many floats. When reduction is strong, nearly all items hit the single-bucket case, so the added branch is well predicted.
Applies elsewhere: Web / backend: Batching counter increments that target the same key. • Native / systems: Histogram updates with repeated keys, grouped aggregation. • Audio / DSP / graphics: Splatting onto a coarse grid, summing identical voices with a gain. • Embedded: Combining repeated writes to one register or cell.
Watch out: If most items straddle buckets, the test only adds cost. Floating-point results differ slightly from repeated addition.
Seen in meshoptimizer: b4d4978685 2019-02-17 Scales a triangle contribution by 3 when all corners fall in one cell; saves 20 operations for most of them and makes 10x to 100x reductions 10-20% faster.

### meshopt-064 — Step linear inequalities by addition and test all signs with one OR
Lens: cpu-microopt · Source: meshoptimizer
Principle: A linear function over a grid changes by a constant per step. Evaluate it once at the corner and update by integer addition. To test that several such values are all non-negative, OR them and check the sign of the result.
Why it is faster: Two multiplications per inequality and cell become one addition, and three unpredictable branches become one. Integer arithmetic has no drift.
Applies elsewhere: Web / backend: Hit masks and polygon fills on canvas. • Native / systems: Range predicates on several integer columns. • Audio / DSP / graphics: Software rasterisers, occlusion buffers, region tests. • Embedded: Small-display graphics without a GPU.
Watch out: Choose the fixed-point precision so that no value overflows. Shared borders need a tie rule, usually an offset of one on some edges. Measured for this catalogue on a Ryzen 9 7900X: without wide vectors it gained 1.2x to 2.2x; testing four pixels per step was 1.9x to 2.6x faster again.
Seen in meshoptimizer: 92b07f5698 2017-05-18 Tests all three edge signs with one condition in a fixed-point triangle rasteriser.

### meshopt-069 — Turn off unrolling and automatic vectorisation for hand-tuned downloadable modules
Lens: compiler-build · Source: meshoptimizer
Principle: If the hot loops of a module are already written with explicit vector code, stop the compiler from unrolling and vectorising the remaining ones. Drop run-time parts that are not needed, such as a general heap.
Why it is faster: Automatic transformations enlarge cold loops without a visible speed gain. Smaller code downloads, compiles and starts faster and uses less instruction cache.
Applies elsewhere: Web / backend: WebAssembly codecs, audio worklets, shared libraries in a bundle. • Native / systems: Serverless cold starts, plug-ins, mobile binaries. • Audio / DSP / graphics: Small DSP kernels compiled to WebAssembly. • Embedded: Flash-limited firmware with a few tuned kernels.
Watch out: Check the speed of loops that relied on the compiler. Set the options per module, not for the complete program.
Seen in meshoptimizer: ca31df6c1a 2019-02-16 Dropped the heap implementation; the script fell from 8.4 KB to 6.7 KB after gzip, together with a newer toolchain. • c9fc5d39d6 2021-12-31 Disabled loop unrolling and the vectoriser to avoid their size penalty.

### meshopt-070 — Turn a control byte into a shuffle mask with a lookup table
Lens: simd · Source: meshoptimizer
Principle: When a control byte describes how variable-length data maps to fixed output lanes, precompute the byte permutation and the number of input bytes consumed for each possible value. Decoding becomes load, look up, shuffle and advance.
Why it is faster: One shuffle moves up to 16 bytes and replaces a chain of data-dependent branches and single-byte loads. The table lookup hits the first-level cache if the table is kept to a few kilobytes. The remaining serial work is adding the consumed length to the input pointer.
Applies elsewhere: Web / backend: Decoding varint-heavy payloads in a WebAssembly module. • Native / systems: Group-varint posting lists, UTF-8 to UTF-16 transcoding, CSV field splitting. • Audio / DSP / graphics: Unpacking mixed 16/24-bit samples or interleaved vertex formats. • Embedded: NEON-class cores only; on scalar cores keep the table for length and use shifts.
Watch out: The wide load reads past the last value, so the input needs readable padding. Build the table before any thread can use it, and keep it small enough to stay in the first-level cache.
Seen in meshoptimizer: 61df61da0f 2018-04-03 First table that maps an 8-bit mask to an 8-byte shuffle and a count, used to scatter escape bytes into a group. • bd3fcf89b0 2018-04-17 Reversed the bit order inside the tables so the runtime mask no longer needs reversing, and generated the tables at start-up. • 7048768745 2026-01-08 Decodes four vertex references of 0 to 4 bytes with one control-dependent shuffle; about 4.75 cycles per 4 integers on Zen 4, almost 4x faster than scalar.

### meshopt-071 — Get a mask popcount from a sum of absolute differences
Lens: simd · Source: meshoptimizer
Principle: A vector mask holds 0 or 255 per byte. Summing its bytes with the sum-of-absolute-differences operation gives 255 times the number of set lanes, and modulo 256 that equals minus the count. Subtracting the low byte therefore adds the popcount without leaving the vector unit.
Why it is faster: It avoids moving the mask to a scalar register, looking the count up in a table and broadcasting it back. Each transfer costs several cycles of latency and the table costs cache space.
Applies elsewhere: Web / backend: Compact SIMD filters inside WebAssembly or native add-ons. • Native / systems: Selection-vector offsets, match counting in byte scanners. • Audio / DSP / graphics: Counting lanes that crossed a threshold in meters or gates. • Embedded: Cores with an absolute-difference accumulate instruction.
Watch out: Relies on wraparound in 8-bit lanes and on the mask being exactly 0 or 255. Two accumulated groups must not exceed the width that is read back. Measured for this catalogue on a Ryzen 9 7900X: where a hardware population count is available it ties with extracting the mask and counting, 0.98x.
Seen in meshoptimizer: eef406f0d8 2026-06-18 Offset for the second half of a 16-byte expansion now comes from a sum of absolute differences on the mask rather than a table; about 2% on Zen 4.

### meshopt-072 — Hold the whole state machine in one register and step it by shuffle and add
Lens: simd · Source: meshoptimizer
Principle: If a small state machine only moves, copies and increments bytes of its state, put the entire state plus the next few input bytes in one vector register. Each opcode then becomes a constant shuffle followed by a constant add, both loaded from a table. Two opcodes compose into a single pair of constants, so the table can be indexed by opcode pairs.
Why it is faster: All data-dependent branches and memory round trips to a history buffer disappear; each step is a few single-cycle operations with a fixed latency. Indexing by pairs halves the number of steps. The price is a table that grows with the opcode space and must stay in the first-level cache.
Applies elsewhere: Web / backend: Small protocol or tokeniser state machines compiled to WebAssembly SIMD. • Native / systems: LZ or move-to-front style decoders with a short history, finite automata with small state. • Audio / DSP / graphics: Vertex, index or command-stream decoding; step sequencers with compact state. • Embedded: The same composition trick works with a 32-bit word and rotate/add tables.
Watch out: Works only when every transition is a permutation plus constants. Values that depend on data comparisons do not fit. Test each table entry against the scalar version exhaustively.
Seen in meshoptimizer: 5c09d97ec6 2026-01-05 Packed a triangle decoder (three-triangle history, next counter, extra bytes) into 16 bytes and decoded triangles in pairs; about 7x faster than the scalar loop, 3 to 3.5 billion triangles per second. • fa15db657f 2026-01-24 Decodes two pairs per iteration, which merges bounds checks and allows one 12-byte output step. • 2f9cb40a8a 2026-12-03 On AArch64, used a two-register table lookup so extra bytes are selected directly rather than patched in; 25-35% faster on Apple M4.

### meshopt-073 — Transpose in narrow strips that fit the register file
Lens: simd · Source: meshoptimizer
Principle: Converting between column streams and records is a transpose. Choose the strip width so that all inputs, outputs and temporaries fit in the available registers, even if the hardware could handle a wider one. Finish all per-element work while the data is in registers.
Why it is faster: A full 16x16 byte transpose needs more registers than small instruction sets have, so the compiler spills to memory. A 4-wide strip needs only a few, and also avoids a second pass to compact records whose size is not a multiple of the wide step.
Applies elsewhere: Web / backend: Row-to-column conversion of typed arrays for charts or Arrow-style buffers. • Native / systems: Columnar database scans and materialisation, matrix transposes in tiles. • Audio / DSP / graphics: Interleaving and deinterleaving many channels; vertex streams. • Embedded: Channel deinterleave on cores with 8 or 16 vector registers.
Watch out: Strided 4-byte writes behave badly on write-combined memory; there, stage in a small cached buffer and copy.
Seen in meshoptimizer: aaef3f369e 2018-04-10 Folded transpose, zigzag decode and delta fix-up into one pass; 2.12 to 2.54 GB/s together with loop unrolling. • 5a768bdf41 2018-04-16 Moved from 16-byte to 4-byte strips: 12-byte records went from 1.81 to 2.12 GB/s on x64, 1.16 to 1.51 on x86 and 0.27 to 0.38 on ARM; 16-byte records on x64 slipped from 2.57 to 2.40. • eca13a34d6 2024-12-18 Ran the zigzag decode after the transpose, where 16-bit values are whole; about 4% faster.

### meshopt-074 — Emulate a different shift per lane with a high-half multiply
Lens: simd · Source: meshoptimizer
Principle: When the instruction set shifts all lanes by one amount, multiply each lane by its own power of two and keep the upper half of the product. The result equals a right shift by the lane width minus the exponent.
Why it is faster: A 16-bit high multiply is one fully pipelined instruction. The alternatives are one shift per distinct amount followed by blends, or falling back to scalar code. The amounts become table data, so a single code path handles all field widths.
Applies elsewhere: Web / backend: WebAssembly SIMD, which has only uniform shifts. • Native / systems: Bit unpacking of integers on baseline x86. • Audio / DSP / graphics: Per-channel gain in powers of two; unpacking packed pixel formats. • Embedded: DSP cores with a fractional multiply but no per-lane shifter.
Watch out: Values are unsigned 16-bit; a shift of 0 would need the factor 65536, which does not fit. Newer instruction sets have real variable shifts.
Seen in meshoptimizer: d4837af0be 2026-06-18 Extracts 1, 2 and 4-bit fields into bytes with a shuffle and a high multiply driven by a per-width table. • ce2ae8b969 2026-06-18 Interleaved even and odd outputs so one shuffle feeds both multiplies. • f2c48a0ac8 2026-06-18 Used the high multiply for both halves and combined them with shift and OR, which saves a constant load.

### meshopt-075 — Fold a shift, mask or extension into the instruction next to it
Lens: simd · Source: meshoptimizer · Also: x264
Principle: Look for instructions that combine two adjacent steps: convert-with-scale, shift-with-insert, count leading zeros plus variable shift. Leave values in the high bits, or skip a mask, when the next step removes the difference anyway.
Why it is faster: Each removed instruction shortens the dependency chain and frees an execution slot. Sign extension by two shifts followed by a multiply becomes one shift and one scaled conversion, and packing with mask and OR becomes a single insert.
Applies elsewhere: Web / backend: WebAssembly engines fuse a few patterns; write shifts next to the use. • Native / systems: NEON ports of SSE code usually contain several of these. • Audio / DSP / graphics: Sample format conversion from packed 8, 16 or 24-bit integers to float. • Embedded: Bit-field insert and extract instructions on Cortex-M.
Watch out: Unused low bits must be zero or harmless, otherwise the combined form is not exact. Measure per architecture, because the profitable pattern differs.
Seen in meshoptimizer: 250c1c88de 2025-11-06 Used shift-left-insert to repack 8 and 16-bit fields; color decoding about 17% and direction decoding about 22% faster on Apple M4. • e8812ae963 2026-12-03 Dropped the right shift of a sign extension and folded it into fixed-point conversion; about 15% for one filter and about 5% for others on Apple M4. • 7502c44169 2026-12-03 Replaced a shift-and-OR chain that finds the highest set bit by count-leading-zeros and a variable shift; about 17-24% faster on Apple M4. • Also seen in x264 (x264-068): b35605ace3 2025-04-02 Merged a shift, subtract and add sequence into shift-and-accumulate in the half-pixel filter: 10222 to 9670 in the benchmark of the NEON version. • dc755eabb9 2023-03-01 Used a rounding shift instead of adding a constant in dequantisation: 1555 to 1489 on Cortex-A53 and 980 to 900 on Cortex-A72 for one of the functions. • fe9e4a7f39 2025-02-25 Used dot-product instructions for SAD and squared differences; 5% to 188% faster than the previous NEON code.

### meshopt-077 — Keep only indices in the hash table and compare through the source array
Lens: memory-layout · Source: meshoptimizer · Also: Polars
Principle: For deduplication or lookup of items that already live in an array, store just the 32-bit index in an open-addressing table and hash and compare the item it refers to. If another array already maps an index to its result, do not store that result either.
Why it is faster: Four-byte slots put 16 entries on a cache line, so probing stays local, and one flat allocation replaces per-node allocations. The comparison costs one extra indirection, but only on a hit or a true collision.
Applies elsewhere: Web / backend: Interning rows or vertices in typed arrays instead of a Map of strings. • Native / systems: Join and group-by hash tables over columnar rows, string interning. • Audio / DSP / graphics: Vertex welding, state-object caches, sample deduplication. • Embedded: Static symbol tables with 16-bit indices.
Watch out: Source items must not move or change while the table is in use. Always leave some slots empty, or a miss never ends. Measured for this catalogue on a Ryzen 9 7900X: with 12-byte keys, a million items and six repeats each, storing keys in the slots was 1.04x to 1.18x faster. Look for wide keys that pad the bucket: a 16-byte key plus 4-byte number takes 32 bytes; dense keys then speed up building and misses.
Seen in meshoptimizer: 43302e104b 2016-09-11 Replaced the standard hash map with a single-allocation custom table and a faster hash; about 3x faster. • b1ef1ce9c4 2017-06-20 Replaced a tree-based set of edges by a hash table; edge analysis went from 70 ms to 4 ms on a 29,000-triangle mesh. • b14c37f123 2017-07-13 Stored an index rather than a pointer, shrinking entries from 16 to 8 bytes; about 10% faster on a large mesh. • 7171f63ad2 2018-05-18 Dropped the value and kept a set of canonical indices, since the remap array holds the mapping already; 2x smaller table, about 10% faster. • 40fa619c0b 2019-02-10 Writes each triangle to the output first and stores its index in the table; a duplicate simply does not advance the output. Up to 15% faster. • d2811bc568 2021-01-25 Reserved about 20% free buckets so that a full power-of-two input cannot degrade probing. • Also seen in Polars (polars-079): 33e31e11ac 2026-11-16 128-bit group keys are kept in a dense array beside the table, because key plus 4-byte group index would be half padding; smaller keys stay inline. • 70c12bc39f 2026-09-30 For smaller keys the opposite holds: key and group moved into the table itself, replacing an index map with an extra hop.

### meshopt-078 — Build item lists per key with counting, a prefix sum and a single offsets array
Lens: memory-layout · Source: meshoptimizer · Also: libjpeg-turbo, mold, Eigen
Principle: To group items by key, count per key, turn the counts into start offsets, and scatter the items into one flat array. Allocate the offsets with one extra slot and count into position key + 1; after the scatter has advanced each start to its end, the array already holds the final ranges.
Why it is faster: Two linear passes and two allocations replace one growing container per key. All lists are contiguous, so later walks are sequential, and no separate count array has to be stored or cleared.
Applies elsewhere: Web / backend: Grouping rows by a small integer key with typed arrays. • Native / systems: Graph storage, inverted indexes, partition step of a radix join. • Audio / DSP / graphics: Vertex-to-triangle maps, per-tile light lists, per-bus voice lists. • Embedded: Two fixed buffers whose sizes are known in advance.
Watch out: The keys must be dense integers. If lists have to shrink later, a separate live count per key is needed again. It also replaces one scan of all items for every possible key. If the values already arrive grouped by owner, each owner needs only a start and a count.
Seen in meshoptimizer: ed4f04238f 2017-12-22 Dropped a temporary copy of the offsets by fixing up the shifted array afterwards. • 30ed56ca68 2023-06-15 Removed the count array by building in place in a shifted view; saves 4 bytes per vertex (about 2% of memory) and is slightly faster. • 462816fa21 2025-02-11 Rewrote a nested-container adjacency with offset arrays; about 10x faster build and about 25% off the end-to-end hierarchical build. • 2956599386 2026-04-21 Used the same single-array form in the tangent generator. • Also seen in libjpeg-turbo (jpegturbo-003): aadd60ae49 2022-05-25 Replaced a scan of all 256 symbols for each possible code length by per-length start positions when listing the symbols. Part of the change that made tiny images up to twice as fast. • Also seen in mold (mold-054): 9cb01c768e 2026-09-02 Replaced a vector per candidate by one values array with prefix-summed offsets, removing 840,000 heap allocations from the propagation loop. • 5af9cab92b 2026-09-02 Kept a start and count of unwind records in each subsection instead of rebuilding a hash map that took 17 ms; dead stripping went from 65 ms to 38 ms. • Also seen in Eigen (eigen-092): dc57ada95e 2026-11-16 Does this for the change of storage order and for building from triplets. The comments state what each entry holds before and after the placement. • Also seen in Eigen (eigen-097): cfca7f71fe 2008-10-18 Rewrote the change of storage order with two passes and a prefix sum. The message calls it much faster. • 87138075da 2012-01-28 Builds a sparse matrix from an unsorted list of triplets. The message states linear time and a constant number of allocations.

### meshopt-079 — Store the neighbour data the consumer reads, not a pointer back to it
Lens: memory-layout · Source: meshoptimizer · Also: Box2D
Principle: Look at what the hot traversal does with each adjacency entry. If it always follows an index to fetch and rotate a record, store the final values in the entry. If a separate lookup table answers a question the adjacency can answer, drop the table.
Why it is faster: Every indirection in a random-access walk is a potential cache miss, and rearranging the record adds branches. A slightly larger entry read sequentially is cheaper than a small one that leads elsewhere.
Applies elsewhere: Web / backend: Embed the display fields in a list response instead of only ids. • Native / systems: Covering indexes, denormalised edges in graph stores. • Audio / DSP / graphics: Skinning or cloth constraint lists with resolved indices. • Embedded: Pre-resolved pointers in state-transition tables.
Watch out: Copied values must be refreshed when the source changes. Bigger entries hurt workloads that do not use the additional fields.
Seen in meshoptimizer: 28e9e2d583 2018-05-29 Answered edge queries from the adjacency and removed the edge hash table; speed unchanged, with nicer memory access and less to build. • d71aa3e59b 2020-12-23 Stored which corner each entry refers to, which removed the rotation logic; 600 ms down to 540 ms. • 532b435524 2020-12-24 Stored both other vertices per entry, so the check no longer reads the index or remap arrays; about 13% faster overall, about 3% slower when the check is off. • Also seen in Box2D (box2d-052): d3af268fc9 2009-08-03 The cache comment in the island solver states the rule: bodies are not accessed during iteration, and read-only data such as mass is stored with the constraints. • ec0e21c8a3 2024-08-11 Joints and contacts copy masses into the constraint "to avoid cache misses during sub-stepping". • 103ce13cf9 2011-06-24 The other side of the balance: the velocity constraint was made smaller by moving fields that only position correction needs into a separate array.

### meshopt-080 — Use 8-bit wrapping counters for values that only steer a heuristic
Lens: memory-layout · Source: meshoptimizer
Principle: If a counter is nearly always small and influences only which candidate is tried first, store it in one byte and allow overflow. Correctness must not depend on the value.
Why it is faster: A four times smaller array means fewer cache misses during random access, and cheaper initialisation. In a short algorithm the clear and the misses are a large part of the total.
Applies elsewhere: Web / backend: Popularity hints in a Uint8Array. • Native / systems: Frequency sketches for cache admission, reference hints for page replacement. • Audio / DSP / graphics: Least-recently-used hints for voice stealing. • Embedded: Saves RAM directly.
Watch out: If the value ever becomes a bound, a size or a termination condition, wrapping turns into a bug. Saturating counters are safer at slightly higher cost.
Seen in meshoptimizer: 02c0a05135 2024-03-29 Uses the same reasoning for 8-bit cache timestamps in the meshlet optimiser. • c0c1074bda 2024-08-29 Changed vertex use counts to 8 bits because values above 255 are very rare and only affect ordering; about 10% faster.

### meshopt-081 — Copy the current digit to a small array before a pass with random access
Lens: memory-layout · Source: meshoptimizer
Principle: In an indirect radix sort each pass reads keys in the order of the previous pass, which is random. Before each pass, extract just the digit needed from the wide keys into a dense array of small integers in original order, then read from that.
Why it is faster: The extraction is a sequential pass that the prefetcher handles. The random reads then hit an array 4 times smaller than the 8-byte keys, so far more of it fits in the cache. The operation count is about the same.
Applies elsewhere: Web / backend: Sorting an index array by one field of large objects. • Native / systems: Late materialisation in sorts and joins. • Audio / DSP / graphics: Sorting draw keys, depth and material bits separately. • Embedded: Keep the small key array in fast internal RAM.
Watch out: For arrays that fit in the cache the additional pass is a small loss. Measured for this catalogue on a Ryzen 9 7900X: with 8-byte keys the gain was small even at two million items, 1.00x to 1.21x, and 0.91x to 1.33x at 2000.
Seen in meshoptimizer: ce273bc9c0 2025-06-05 Copied each axis into a separate 16-bit array before its passes; faster on larger arrays. • 41061f4d8c 2025-06-05 Rewrote the Morton sort into isolated 10-bit passes that each extract their digit; elements read at random shrink from 8 to 2 bytes.

### meshopt-083 — Represent mergeable groups as linked lists inside a fixed array
Lens: memory-layout · Source: meshoptimizer
Principle: If every item belongs to exactly one group and groups are only merged and walked, give each item a "next" index and each group a head. Merging appends one chain to the other, and no per-group container exists.
Why it is faster: It removes one growing allocation per group and the copying during merges. Memory is one or two integers per item, allocated once and known in advance.
Applies elsewhere: Web / backend: Grouping rows in place in an Int32Array. • Native / systems: Free lists, hash buckets by index, union of small sets. • Audio / DSP / graphics: Voice groups, islands in physics. • Embedded: Static memory only; no allocator needed.
Watch out: Walking a chain jumps around in memory; for large groups that are scanned often a contiguous array is better. Store the tail when groups can be long.
Seen in meshoptimizer: 438de0e4c0 2025-02-12 Stored partition groups as lists embedded in one array, which removed nested vectors and a separate membership array.

### meshopt-084 — Keep a one-byte grid that points into a compact record array
Lens: memory-layout · Source: meshoptimizer
Principle: When only few cells of a grid need a large record, store records only for occupied cells. Turn the occupancy bytes of each row into 1-based ordinals within the row, and keep one 32-bit base per row; base plus ordinal is the record index.
Why it is faster: Memory for records grows with the occupied cells and not with the volume. Because the ordinal is relative to the row it fits in one byte, so the same grid serves as occupancy map and index.
Applies elsewhere: Web / backend: Sparse tile or cell metadata in typed arrays. • Native / systems: Sparse matrix rows, rank structures over bitmaps. • Audio / DSP / graphics: Sparse voxel data, automation points per bar. • Embedded: Compact state for large, mostly idle grids.
Watch out: The one-byte ordinal limits the occupied cells per row; reserve codes for sentinels. Inserting a cell later renumbers its row.
Seen in meshoptimizer: f78cb463eb 2026-07-17 Replaced binary occupancy by row offsets so that voxel data is stored only for occupied cells. • 33ece834fe 2026-07-21 Rewrote the packing without branches by adding the occupancy to the counter; faster with GCC, similar with Clang.

### meshopt-085 — Use a spare bit of an existing array for temporary marks
Lens: memory-layout · Source: meshoptimizer
Principle: If an algorithm needs one or two flags per item for a short time, take unused bits of a per-item byte array that is already allocated. Split "test what earlier groups did" and "mark for this group" into two loops, so that no group number has to be stored.
Why it is faster: No additional array means no allocation, no page faults and no extra cache lines. Two bits replace a 32-bit owner index per item.
Applies elsewhere: Web / backend: Pack flags in one Uint8Array. • Native / systems: Mark bits in object headers, tag bits in pointers. • Audio / DSP / graphics: Per-vertex or per-voice flags. • Embedded: Standard practice where RAM is scarce.
Watch out: Document who owns each bit and clear it afterwards. Concurrent writers to different bits of the same byte still conflict.
Seen in meshoptimizer: 67e36bc2da 2025-09-26 Replaced a per-vertex group array by bit 7 of the lock flags; its overhead fell from about 12% to about 2% of a full build on platforms with allocator contention.

### meshopt-086 — Compute a cheap upper bound for output size and check capacity per batch
Lens: allocation · Source: meshoptimizer
Principle: Rather than allocate for the theoretical maximum, derive a tighter upper bound from counts that already exist. Pad it by the largest amount one input can emit, so that the overflow check runs once per input and not once per output.
Why it is faster: Less memory means fewer page faults and less cache pressure. A slightly loose bound that costs almost nothing beats an exact count that needs another full pass.
Applies elsewhere: Web / backend: Sizing a typed array before filling it from a parser. • Native / systems: Join output buffers, serialisation buffers. • Audio / DSP / graphics: Particle or draw-command buffers. • Embedded: Static worst-case analysis with a guard.
Watch out: The bound must hold for damaged or odd inputs also, or the guard silently drops results. Assert in tests that it is never hit.
Seen in meshoptimizer: 06a52ede41 2023-06-15 Bounded edge candidates from per-vertex counts; about 20% less total memory for about 0.1% time. The exact variant was 4-5x slower to compute.

### meshopt-088 — Remove per-group allocations by partitioning in place and reusing buffers
Lens: allocation · Source: meshoptimizer · Also: Polars
Principle: When a loop forms many small groups, reorder the item array so that each group is a contiguous range instead of building a list per group. Keep growing buffers outside the loop, and use a fixed stack buffer for the usual size with the heap as a fallback.
Why it is faster: Allocation cost and contention scale with the number of groups, and nested containers scatter the data. Contiguous ranges need only offsets and make merging trivial.
Applies elsewhere: Web / backend: Avoid arrays of arrays in hot code; use offsets into one typed array. • Native / systems: Batch processing per partition, small-vector types. • Audio / DSP / graphics: Meshlet, tile or bus processing loops. • Embedded: Static buffers with a known largest group.
Watch out: Large stack buffers can overflow small thread stacks. Reordering in place invalidates indices held elsewhere. It pays when many passes run per group; a single cheap total needs only hashing, and already ordered input needs no sort.
Seen in meshoptimizer: 5c02f5c77e 2026-09-14 Partitioned clusters in place so that groups are contiguous, without a vector per group. • 0c0f7547c2 2026-09-14 Put all cluster indices in one persistent buffer that is preallocated to an approximate size. • fa2941e577 2026-09-14 Used a 32 KB stack buffer and a 32-entry stack array with heap fallback, and reused an edge table between calls. • Also seen in Polars (polars-034): 57662834a8 2025-03-03 Dynamic and rolling group-bys row-encode the keys, sort the frame by them unless it is sorted already, and then work with `[start, length]` groups.

### meshopt-090 — Lend each thread one scratch block from an atomic bitmask
Lens: concurrency · Source: meshoptimizer · Also: OpenBLAS
Principle: Reserve a fixed number of equal blocks. The outermost temporary allocation of an operation takes a block by clearing one bit in an atomic word; nested allocations bump a pointer in it; the release of the last one sets the bit again. Prefer the block used last time, and fall back to the general allocator when none is free or a request is too large.
Why it is faster: One atomic operation per operation replaces many contended heap calls. Memory is bounded by the block count, not by the number of threads, and reuse of the same block keeps its pages and cache lines warm.
Applies elsewhere: Web / backend: Pools of reusable buffers for workers. • Native / systems: Scratch memory in job systems and query workers. • Audio / DSP / graphics: Worker-thread scratch for offline rendering or asset processing. • Embedded: A bitmask of fixed DMA buffers.
Watch out: Requires strict stack order per thread and release on the thread that allocated. Requests that do not fit go to the heap silently, so check sizes. With 4 or 8 threads and short jobs, trying the last block first was 10x to 39x as fast as a scan from the start. With one flag per block instead of a bitmask, the owner can release its block with a plain store in release order.
Seen in meshoptimizer: dea18610c6 2026-10-07 Added the block cache with up to 64 blocks, an affinity hint per thread and a heap fallback. • 83fc44c103 2026-10-07 Handled zero-sized requests, which would have returned a block twice. • 464a1cc925 2026-10-07 Used acquire on taking and release on returning a block, and dropped a redundant load in the retry loop. • c8ce581865 2026-10-07 Routed the pool memory and the fallback through user-supplied callbacks. • 61b97a6af1 2026-10-08 Wrote the bit search so that compilers recognise it as one instruction. • Also seen in OpenBLAS (openblas-064): 1427295fbd 2026-10-07 The buffer search starts at the slot that the calling thread used last. With 16 threads that call a small matrix-vector product, the message gives 1.4 million calls per second before the series and 39.9 after it; memory use does not change. • Also seen in OpenBLAS (openblas-074): 12b26eabf3 2026-10-07 The table lock is replaced by locks on single slots, and freeing takes no lock. With 16 threads the message gives 1.5 to 5.5 million calls per second. • 476a66ab44 2026-10-07 The lock of the slot is replaced by one compare-and-swap for the claim and a release store for the return; one thread goes from 7.1 to 8.0 million calls per second.

### meshopt-093 — Encode embedded binaries so that a later compressor still finds matches
Lens: io · Source: meshoptimizer
Principle: When binary data must be stored as text and is compressed in transport, avoid codings that spread bytes over unaligned bit groups. Map the most frequent byte values to one character each and use a two-character escape for the rest.
Why it is faster: Base64 packs three bytes in four characters, so the same byte sequence appears in several forms depending on its position, and match finders miss it. With whole-byte codes, equal input gives equal text, and most bytes need one character.
Applies elsewhere: Web / backend: Inlining WebAssembly, fonts or small images in scripts. • Native / systems: Embedding blobs in JSON or config that is stored compressed. • Audio / DSP / graphics: Shipping impulse data or presets in text bundles. • Embedded: Firmware images sent over text protocols.
Watch out: The table must match the data; recompute it when the content type changes. If the transport does not compress, Base64 has a guaranteed expansion bound and this code does not.
Seen in meshoptimizer: 9baa1a1e48 2019-11-06 Moved from Base64 to hexadecimal: 40% larger text, but about 30% smaller after deflate. • df03c2080e 2020-05-03 Replaced hexadecimal by the frequency-table code; text 41% smaller and 6% smaller again after gzip. About 93% of the bytes need one character.

### meshopt-094 — Compute every case and select, and decode in units of whole input bytes
Lens: gpu-rendering · Source: meshoptimizer
Principle: On wide parallel hardware, write a decoder so that every lane performs the same reads and arithmetic for every code, and choose results with selects. Read the maximum number of extra bytes unconditionally, derive the advance from code bits, and process as many items per iteration as one input byte describes.
Why it is faster: If lanes in a group take different branches, all of them wait for both paths. Selects cost a few operations but keep the group in step. Two items per code byte halve the reads of that byte.
Applies elsewhere: Web / backend: WebGPU compute shaders for unpacking geometry or tiles. • Native / systems: GPU decompression, SPMD kernels on wide vectors. • Audio / DSP / graphics: Mesh or animation decoding on the GPU. • Embedded: Constant-time decoders with predictable latency.
Watch out: Unconditional reads need padding after the stream, and the second item of an odd count must not be written. If a case is rare and costly, a branch may still win.
Seen in meshoptimizer: fb2ba85a11 2026-02-11 Removed all branches from a compute-shader triangle decoder, because restarts in different groups seldom line up; about 15% faster on NVIDIA. • 319b00720d 2026-02-11 Decoded two triangles per loop so that the code byte is read once; up to 10% more.

### meshopt-095 — Pack small groups at a fixed bit width and escape outliers with a sentinel
Lens: compression · Source: meshoptimizer
Principle: Split a byte stream into small fixed groups and give each group the narrowest width that suits most of its values. Reserve the all-ones code as a sentinel meaning "read the full byte from the side stream". A single outlier then costs one byte rather than widening the entire group.
Why it is faster: Fixed-width fields in fixed-size groups have known positions, so decoding needs no per-value length parsing and maps to shifts, masks and table lookups. The sentinel keeps the density close to variable-length coding while the unpredictable part is reduced to a side cursor.
Applies elsewhere: Web / backend: Compact wire format for metrics or time series deltas that are mostly tiny with rare spikes. • Native / systems: Column-store and posting-list blocks (patched frame-of-reference style). • Audio / DSP / graphics: Lossless audio residuals and geometry or animation deltas. • Embedded: Telemetry logging over a slow radio, decodable with shifts only.
Watch out: The packed size must count the escapes. If outliers are common the sentinel costs more than the next width, so choose the width by measured size and not by the typical value.
Seen in meshoptimizer: 904b22b97d 2018-01-30 Mapped signed deltas with zigzag so that small negative values also fit the narrow widths. • 658c20f020 2018-02-12 Encoded bytes in groups of 16 with a per-group width; one model went from 91.2 to 78.3 bits per vertex, another from 64.6 to 52.8. • f5431db46e 2018-03-05 Added the all-ones sentinel for outliers; 52.4 to 46.3, 78.1 to 71.0 and 81.0 to 68.1 bits per vertex on three models.

### meshopt-099 — Encode references against a short ring of recent items and an expected next value
Lens: compression · Source: meshoptimizer
Principle: If references mostly repeat something recent or continue an increasing sequence, spend a few bits on "next in sequence" or "k steps back in a small ring". Fall back to a delta from the last explicit value for everything else. Encoder and decoder update the same ring by the same rule.
Why it is faster: The common cases take a nibble instead of a full index, and the ring is a handful of entries that always sits in the first-level cache. The decoder does a masked array read with no search; only the encoder has to scan the ring.
Applies elsewhere: Web / backend: Compact encoding of graph edges, foreign keys or undo logs in a payload. • Native / systems: Reference streams in columnar formats, trace compression, posting lists with locality. • Audio / DSP / graphics: Index buffers, glyph runs, MIDI-like event streams. • Embedded: Event logs where the same few identifiers recur.
Watch out: Encoder and decoder must apply identical ring updates, including for escape paths. Data without locality grows by one code per item.
Seen in meshoptimizer: c14a8d6ccb 2017-09-11 Introduced the index codec: recent-edge and recent-vertex rings plus a next counter; 32-bit indices encoded in 3.4 to 4.1 bits on the listed models. • 08868b5388 2017-10-13 Reused impossible code combinations for common short cases; one model went from 4.0 to 2.7 bits per index. • 54b1df4cc2 2017-10-15 Mapped the most common pairs of ring positions through a 16-entry table; up to 1% smaller before zstd. • 39c49b3b4a 2017-10-24 Took explicit deltas from the last explicit index rather than from the next counter; 10.24 to 9.92 bits per triangle, 6.81 to 6.33 after zstd on one model. • 4dbd840de2 2020-01-05 Gave up the least useful ring slot for a "last minus one" code that suits strips.

### meshopt-100 — Shape the format around the decoder and drop features that cost it more than they save
Lens: compression · Source: meshoptimizer
Principle: Data is usually written once and read many times. Do reorderings, reversals and awkward packing on the write side so that the reader can use its fastest primitive unchanged, and remove a format feature when its size benefit does not pay for its decode cost.
Why it is faster: One extra step in the encoder runs once; the same step in the decoder runs for every reader inside its hottest loop. A single awkward case can also force a second code path or lookup table that competes for cache.
Applies elsewhere: Web / backend: Precompute sorted, indexed or pre-escaped payloads at build or write time. • Native / systems: Storage page layouts, on-disk indexes, wire formats read by many consumers. • Audio / DSP / graphics: Asset pipelines: cook textures, meshes and samples into the runtime layout. • Embedded: Prepare firmware assets on the host so the device only copies.
Watch out: Changing the format breaks stored data; version it. Measure whole-pipeline time too, since fewer bytes may win again on a slow link.
Seen in meshoptimizer: cf9efefc8e 2018-04-15 Removed a geometric predictor that usually saved about 4 bits per vertex but more than doubled decode time. • 726d2da111 2024-12-06 Removed 6-bit groups because values crossing byte boundaries were too expensive to decode with SIMD. • 856c432eb3 2024-12-06 Reversed the bits of 1-bit groups at encode time so that the decoder can use the same shuffle tables as the other widths.
