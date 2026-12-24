# Jolt Physics — technique cards (37)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### jolt-NNN " jolt.md

### jolt-001 — Exploit that links point backwards to label and group everything in linear passes
Lens: algorithms · Source: Jolt Physics
Principle: If every element links to an element with a lower or equal index, one forward pass gives each its final group. A counting sort then lays the groups out contiguously.
Why it is faster: By the time an element is visited, its parent already has its final label, so no chain is followed. Counting sort needs two linear passes instead of a comparison sort and leaves each group in one contiguous range.
Applies elsewhere: Web / backend: Group events by session once each points at an earlier event. • Native / systems: CSR graph construction and bucket partitioning. • Audio / DSP / graphics: Second pass of image component labelling. • Embedded: Group samples by channel with fixed memory.
Watch out: The one-pass labelling is wrong if any link points forward; run it only after the linking phase has ended.
Seen in Jolt Physics: 686ab6ab 2021-08-12 IslandBuilder.cpp flattens the lowest-index links in one forward loop and then writes bodies, constraints and contacts into contiguous arrays per island, with one end offset per island.

### jolt-002 — Leave out links through nodes that cannot carry influence
Lens: algorithms · Source: Jolt Physics
Principle: When work is partitioned by connectivity, connect two items only if one can really affect the other. A shared node that never changes should not merge the groups on either side.
Why it is faster: Smaller groups run in parallel and can be skipped individually. One popular read-only node otherwise joins everything into a single group that has to be processed as a whole.
Applies elsewhere: Web / backend: Do not group transactions by a read-only reference row. • Native / systems: Build systems: a constant header should not serialise targets. • Audio / DSP / graphics: Do not merge tracks because they share a static sample. • Embedded: Tasks that read the same constant table remain independent.
Watch out: Check that the node really is read-only in this phase; anything that writes to it, such as accumulating forces, brings the dependency back.
Seen in Jolt Physics: 1dd6b2fa 2026-04-10 Kinematic bodies no longer join the island of the bodies they touch, because a constraint cannot change their velocity. The commit says the larger islands had hurt performance.

### jolt-004 — Visit the nearest subtree first and check it again when it comes off the stack
Lens: algorithms · Source: Jolt Physics · Also: Box2D, Embree, Cycles
Principle: In a closest-hit query, sort the children so that the nearest is processed next. Store the entry distance with each stacked node and compare it with the current best again when popping.
Why it is faster: A good hit found early shrinks the search radius and rejects most of the remaining nodes. The second check catches nodes that were pushed before the best distance improved and costs one comparison.
Applies elsewhere: Web / backend: Top-k and nearest neighbour search in tree indexes. • Native / systems: Branch and bound with a best-first child order. • Audio / DSP / graphics: Ray tracing and picking. • Embedded: Nearest waypoint lookup in a small spatial tree.
Watch out: Sorting is wasted on queries that need all hits or any hit; use plain compaction there. Measured for this catalogue on a Ryzen 9 7900X: in sparse scenes it tied or lost at 500 items (0.84-1.01x) and gained 1.2-1.6x on larger trees; the recheck after popping added almost nothing over nearest-first order alone. With a last-in, first-out stack, pushing the nearer child last is all the ordering needed, and distances need not be stored.
Seen in Jolt Physics: 686ab6ab 2021-08-12 The ray cast walk in QuadTree.cpp keeps a fraction stack beside the node stack and sorts four children in descending order with a small sorting network. • 7f45ffbe 2021-11-06 A sphere cast used 1 as its limit; it now uses the current early-out fraction of the collector and processes fewer hits. • Also seen in Box2D (box2d-006): a7123be5f7 2024-10-06 Orders the two children by distance to the ray origin and tightens the segment box whenever the callback returns a shorter fraction, in the commit titled "optimized ray and shape cast : 2x faster". • 9082072976 2026-09-12 The rebuilt ray cast keeps both ideas: the nearer child is pushed last and the ray box shrinks on a hit. Ray casts are reported 30% faster in some tests. • Also seen in Embree (embree-001): b5dcb1e424 2013-11-30 The first import (kernels/xeon/bvh4/bvh4_intersector1.cpp) keeps the entry distance in each stack item and skips a popped node that lies beyond the current hit. • c1ba58bacf 2014-06-17 Changed which of the top stack items is taken first, so that the best result shrinks sooner; the message calls the gain for hair significant. • 487e8aacdd 2017-05-07 Removed the distance from the stack of the coherent stream path, where it was never read. • Also seen in Cycles (cycles-001): 9ff3e22087 2014-12-25 Stack items of the four-wide tree search got the distance of the node, and nodes farther than the current hit are skipped after the pop. The message says speed came close to that of the earlier binary tree again. The traversal code was removed on 2020-06-10.

### jolt-005 — Split a decoded leaf once more at query time
Lens: algorithms · Source: Jolt Physics
Principle: When a leaf holds many items, compute bounds for a few sub-blocks of the decoded leaf and skip those outside the query. No extra level has to be stored.
Why it is faster: Bounds are simple min and max operations over data that is already in cache, while each item test is costly. One extra split rejects items in groups and keeps the stored index small.
Applies elsewhere: Web / backend: Skip sub-ranges of a decompressed column page by min and max. • Native / systems: B-tree or BVH leaves with expensive comparisons. • Audio / DSP / graphics: Split a tile in four before exact coverage tests. • Embedded: Keep flash indexes coarse and refine in RAM.
Watch out: With cheap item tests or tiny leaves the bounds cost more than they save. Measured for this catalogue on a Ryzen 9 7900X: with cheap item tests four sub-blocks mostly lost, 0.3-0.85x against testing every item; with tests of about 12 ns, spatially ordered leaves gained 2.2-3.6x and shuffled ones nothing
Seen in Jolt Physics: 2aa3b443 2021-11-07 Height field leaf blocks are divided into a 2x2 grid at run time and only overlapping parts are visited. About 10% faster than testing all triangles.

### jolt-006 — Apply an aggregate effect once at an average point instead of once per sample
Lens: algorithms · Source: Jolt Physics
Principle: If several samples describe one contact, zone or cluster, compute a secondary effect once for their centre. Keep the per-sample treatment for the part that needs it.
Why it is faster: Work and stored state for the secondary effect stop scaling with the number of samples. The result is an approximation that also treats all samples alike.
Applies elsewhere: Web / backend: Bill or rate-limit per batch and not per row. • Native / systems: Far-field approximations in particle codes. • Audio / DSP / graphics: One reverb send per group of voices. • Embedded: Average a sensor cluster before running the model.
Watch out: Check conserved quantities; the first version needed a fix because the shared midpoint added spurious rotation.
Seen in Jolt Physics: 0f58921e 2026-05-31 The new friction model applies friction at the average contact point with an angular part. It ran 15% faster and used 40% less memory in the Pyramid test, and no longer favours the first contact point. • 1b19b330 2026-10-11 Corrected the lever arms afterwards by averaging the points on each body separately.

### jolt-008 — Fill the histograms for all candidate keys in one pass over the data
Lens: algorithms · Source: Jolt Physics
Principle: If the same elements are binned once per key, turn the loops around: go over the elements once and update the bins of every key.
Why it is faster: Each element is loaded and prepared once instead of once per key, and the per-key arithmetic can use one vector register. The bins take more memory but remain small next to the data.
Applies elsewhere: Web / backend: Compute several group-by aggregates in one scan. • Native / systems: Collect all radix sort histograms in a single pass. • Audio / DSP / graphics: Channel histograms per pixel. • Embedded: Several statistics while streaming a log from flash.
Watch out: With many keys the bins may outgrow the first-level cache, and separate passes win again. Measured for this catalogue on a Ryzen 9 7900X: with 16384 counters per histogram one pass gained only 1.03-1.13x, and three-axis box binning 1.07-1.21x; four 256-counter histograms gained 1.3-1.8x
Seen in Jolt Physics: 354f149a 2024-11-09 The triangle splitter now loops once over all triangles rather than once per dimension.

### jolt-009 — Divide points spatially until all-pairs comparison is cheap
Lens: algorithms · Source: Jolt Physics
Principle: To merge points within a distance, split the set recursively and copy points near the split into both halves. Compare all pairs only in small sets.
Why it is faster: All-pairs work grows with the square of the set size, so many small sets cost far less than one big one. Duplicating points close to the split ensures that every close pair meets in at least one half.
Applies elsewhere: Web / backend: Near-duplicate detection with overlapping blocks. • Native / systems: Collision and clustering on point sets. • Audio / DSP / graphics: Merge nearby peaks or feature points. • Embedded: Group nearby detections with a small fixed set size.
Watch out: If most points lie within the radius of the split, the halves do not shrink; without the fallback the recursion would not end. Measured for this catalogue on a Ryzen 9 7900X: at 50 points it ran 0.93-1.17x as fast as testing all pairs, and with all points in one clump inside the radius only 0.15-0.29x
Seen in Jolt Physics: 9d63f5a2 2023-10-03 Vertex welding in Indexify went from O(N^2) to O(N log N) in the common case.

### jolt-010 — Offer a faster, lower-quality build for indexes used briefly
Lens: algorithms · Source: Jolt Physics
Principle: Index construction can trade build time against query speed. Expose the choice, because only the caller knows how many queries will follow.
Why it is faster: A median or mean split needs one simple pass per level, while a cost-based split evaluates many candidates. For data that is replaced soon, the saved build time is more than the queries lose.
Applies elsewhere: Web / backend: Compression level per asset: fast for previews, slow for releases. • Native / systems: Tiered compilation and index building. • Audio / DSP / graphics: Draft and final render modes. • Embedded: Quick calibration in the field, full one at the factory.
Watch out: Keep the default on the side that suits most users, and measure both build and query time.
Seen in Jolt Physics: 94d88064 2025-01-24 Added a build quality option for meshes: favouring build speed saves about 25% of the build time, and turning off active edge calculation saves about 40%. • 354f149a 2024-11-09 The high-quality splitter was made faster separately.

### jolt-013 — Clean up finished entries only when an allocation finds the pool empty
Lens: laziness · Source: Jolt Physics · Also: Wasmtime
Principle: If finished objects hold pool slots, postpone their cleanup until an allocation actually fails. This suits pools sized so that running out is rare.
Why it is faster: The regular path does no reclamation work at all. The cost moves to the rare allocation that finds nothing free, which then pays for a larger sweep.
Applies elsewhere: Web / backend: Evict expired sessions when the table is full instead of on every request. • Native / systems: Reclaim completed I/O descriptors when submission finds no free slot. • Audio / DSP / graphics: Recycle finished voices when a new note finds none available. • Embedded: Compact a log only when an append does not fit.
Watch out: Objects with visible side effects on destruction (files, locks, references) must not be held this long. Measured for this catalogue on a Ryzen 9 7900X: with a fifth of the slots turning over per step and only 10% spare slots, it tied with cleaning up every step (1.01-1.04x) Also flush when the queue reaches a set length, so that one call cleans many slots and waiting memory stays bounded.
Seen in Jolt Physics: 78f09c1c 2026-11-20 Moved the freeing of finished jobs from WaitForJobs, where it was paid on every simulation step, to AllocateJob, where it runs only if no job is free. • Also seen in Wasmtime (wasmtime-022): e1f8b9b74b 2024-05-14 Added the queue to the pooling allocator, with the retry. The default batch size is 1, which means no batching. The message notes about 39,000 instead of 35,000 requests per second even so, and says that this could not be explained. • ab310fd2f2 2026-07-06 A Linux call that takes a list of ranges can do the flush. It is used only for batches larger than 1, so not by default.

### jolt-015 — Stop processing a whole group once every member has settled
Lens: laziness · Source: Jolt Physics · Also: Box2D
Principle: Track whether each item stayed within a tolerance for some time, and take the group out of the active set when all its connected members have. Wake it when something active touches it.
Why it is faster: Settled items cost nothing, so the work follows activity and not the total count. The decision is made per connected group because one moving member would disturb the others.
Applies elsewhere: Web / backend: Stop polling groups of clients that show no change. • Native / systems: Iterative solvers: freeze converged blocks. • Audio / DSP / graphics: Skip silent buses or static layers. • Embedded: Let a sensor cluster sleep until one of them triggers.
Watch out: Every way to modify an item has to wake its group; a missed one leaves it frozen. Log why each group wakes, because triggers that cannot change its state, such as an expired candidate pair, cost time unnoticed.
Seen in Jolt Physics: 686ab6ab 2021-08-12 Body.cpp tests three points of each body against small spheres, and PhysicsSystem.cpp puts an island to sleep when all its bodies can sleep. • 59d529fe 2023-02-21 Deactivation was batched per job afterwards. • Also seen in Box2D (box2d-018): ec0e21c8a3 2024-08-11 Whole islands go to sleep once each body has been still long enough, and one restless body keeps its island awake. • 90973da6d4 2012-04-04 Moving sensors no longer wake the bodies they pass. • 913a40a271 2020-04-05 Removed the wake-up that happened when a new candidate pair was created, before any touch. • 6bb9415494 2020-07-16 Static bodies are never marked awake.

### jolt-016 — End an iterative solve when a pass changes nothing, and set the pass count per group
Lens: laziness · Source: Jolt Physics · Also: astc-encoder
Principle: Let every step report whether it applied a correction and leave the loop after a pass without any. Allow hard groups to ask for more passes rather than raising the count for all.
Why it is faster: The fixed iteration count is sized for the worst case, while many groups converge at once. The check is one OR per step. Per-group counts spend effort only where it is needed.
Applies elsewhere: Web / backend: Fixed-point rule evaluation that ends when no rule fires. • Native / systems: Data-flow analysis and iterative solvers. • Audio / DSP / graphics: Relaxation filters per tile. • Embedded: Bounded control loops with an early exit.
Watch out: Do not write changed or solve(c) with short-circuit evaluation: it would skip the remaining constraints.
Seen in Jolt Physics: 686ab6ab 2021-08-12 The velocity and position loops in PhysicsSystem.cpp stop as soon as no constraint applied an impulse. • 0771808a 2023-12-08 Constraints and bodies can override the number of solver steps; the island uses the maximum of its members. • Also seen in astc-encoder (astcenc-020): 7f772fc30d 2026-11-13 Leaves the refinement loop after the first pass when the realigned weights did not change, because scoring them again would give the same result.

### jolt-017 — Sample an expensive query every few steps and extrapolate in between
Lens: laziness · Source: Jolt Physics
Principle: Keep the last full result as a simple local model, such as a plane, and evaluate that on the steps in between. Use a longer interval for objects that matter less.
Why it is faster: The query cost is divided by the interval, while the prediction takes a few multiplications. Spreading the items over different steps keeps the load per step even.
Applies elsewhere: Web / backend: Refresh a costly score occasionally and adjust it with cheap deltas. • Native / systems: Level of detail for simulation and AI. • Audio / DSP / graphics: Control-rate updates with interpolation at audio rate. • Embedded: Slow accurate sensor combined with a fast approximate one.
Watch out: Prediction misses sudden changes, such as an edge or gap, until the next real query.
Seen in Jolt Physics: 3ed31e98 2023-12-22 Vehicle wheels can run less than one collision test per simulation step, with separate settings for active and inactive vehicles. In between, the contact is predicted by assuming that the ground is an infinite plane.

### jolt-020 — Loosen an index in place now and rebuild the changed parts in the background
Lens: amortization · Source: Jolt Physics
Principle: On a change, make the smallest edit that keeps queries correct, even if the index becomes less selective. Mark the path as changed and later rebuild only marked parts while readers use the old version.
Why it is faster: Updates cost a walk to the root and no restructuring, and the rebuild cost is shared by all changes in the interval. Unmarked subtrees move over as a whole. Queries visit some extra nodes until the rebuild.
Applies elsewhere: Web / backend: Search or geo indexes: append deltas and merge in the background. • Native / systems: Spatial trees, range indexes and LSM-like structures. • Audio / DSP / graphics: Scene graphs with moving objects. • Embedded: Update a lookup table in place and compact it when idle.
Watch out: Quality drops between rebuilds, so bound the interval. Subtrees that are never marked keep their old layout until a full rebuild.
Seen in Jolt Physics: 686ab6ab 2021-08-12 QuadTree.cpp in the initial import widens bounds when bodies move, marks nodes as changed and builds a new tree next to the old one. The root index is flipped and the old nodes are discarded a step later. • 24ea3a5c 2022-02-13 An explicit optimize call rebuilds everything, including the parts that are not marked.

### jolt-021 — Build a subtree for a batch and attach it with one link
Lens: amortization · Source: Jolt Physics
Principle: When many items arrive together, build a balanced subtree from them off to the side and insert its root as a single node. Do the build before taking any lock on the main tree.
Why it is faster: Building from a full set is cheaper per item and gives a better tree than single inserts. The shared tree is touched once, so readers and other writers hardly notice.
Applies elsewhere: Web / backend: Bulk load sorted runs into an index. • Native / systems: Concurrent trees and route tables. • Audio / DSP / graphics: Attach a prepared scene chunk at once. • Embedded: Prepare a configuration tree and switch one pointer.
Watch out: Many small batches produce a deep, unbalanced top. The stack-full warning in the project advises batch adding or optimising for that reason.
Seen in Jolt Physics: 686ab6ab 2021-08-12 QuadTree.cpp splits adding bodies into AddBodiesPrepare, which builds the subtree, and AddBodiesFinalize, which puts it under the root or creates a new root. • 24ea3a5c 2022-02-13 Creating a whole scene now adds its bodies as a batch.

### jolt-024 — Reuse last step’s result for a pair, validate cheapest test first, and cache negatives too
Lens: caching · Source: Jolt Physics · Also: Box2D
Principle: Store the result of an expensive pairwise computation with the relative inputs it was computed from. Next time compare the inputs within a tolerance, starting with the cheapest and most selective test, and reuse the result, including the result nothing found.
Why it is faster: In slowly changing data most pairs keep their relation, so a lookup and a few multiplications replace the full computation. Entries for empty results matter because pairs that are near but not touching are common and just as costly to test.
Applies elsewhere: Web / backend: Cache similarity or permission checks between two entities with version numbers. • Native / systems: Incremental layout, collision and visibility. • Audio / DSP / graphics: Reuse motion vectors or masking results when blocks barely changed. • Embedded: Skip recalculating a fused estimate while inputs are within noise.
Watch out: Copy the original reference state forward and not the current one, or small changes add up unnoticed. On a hit, keep the structure of the stored result and correct its linear part from the current inputs.
Seen in Jolt Physics: 686ab6ab 2021-08-12 ContactConstraintManager.cpp keeps two caches keyed by body pair and swaps them each step. A body pair is stored before its collision test, so pairs without contacts are cached as well. • 377931cd 2022-01-07 Tests the position difference before computing the relative rotation. Together with cheaper free list indexing, ConvexVsMesh became 5% faster. • Also seen in Box2D (box2d-026): 04b0e92e9b 2026-03-22 Contact recycling: "performance lift is around 25% on benchmarks". Uses a 5 cm limit on translation plus rotation at the outer radius, with a tighter one for pairs that do not touch. • 241aa82e4c 2026-05-23 Added a cosine limit for the angle between the poses and an option per body to switch recycling off. • 617d32ab02 2026-08-20 Fast bodies no longer recycle, since errors matter more for them.

### jolt-026 — Find the lowest free slot with a bit scan and claim it with an atomic OR
Lens: branching-fast-paths · Source: Jolt Physics
Principle: Keep slot occupancy in one machine word. Count the trailing ones to find the first free slot and set its bit atomically; the old value tells whether you won it.
Why it is faster: One instruction replaces a loop with an unpredictable exit. A failed claim returns the current mask, so the retry needs no extra read.
Applies elsewhere: Web / backend: Small pools of connections or workers per process. • Native / systems: Thread slots, hazard pointers and small id allocators. • Audio / DSP / graphics: Voice allocation for up to 64 voices. • Embedded: Interrupt or DMA channel allocation in one register.
Watch out: Bit-scan instructions differ for a zero input; check whether yours returns the word size or is undefined. Measured for this catalogue on a Ryzen 9 7900X: tied with a linear search when 10% of slots were used, or with four slots at 95%; 12 threads on one word ran about 0.75x as fast
Seen in Jolt Physics: d8fae1a9 2024-11-30 Replaced the loop over job indices by a count of trailing zeros on the inverted mask with fetch_or, and removed a needless yield. About 1% in the Pyramid test.

### jolt-027 — Take the precise path only for items that exceed a safe limit
Lens: branching-fast-paths · Source: Jolt Physics · Also: Box2D
Principle: Derive a bound under which the simple method cannot fail badly, and test each item against it. Collect the few that exceed the limit and process them in a separate pass.
Why it is faster: One squared comparison per item decides, and nearly all items stay on the simple path. The separate list lets the costly pass run in parallel and be skipped entirely when empty.
Applies elsewhere: Web / backend: Deep inspection only for requests that exceed a risk score. • Native / systems: Arbitrary precision only when the double result is near a boundary. • Audio / DSP / graphics: Oversample only where a signal nears clipping. • Embedded: Switch to a high sample rate only during fast motion.
Watch out: The bound must hold for the worst item. The project states that a shape without inner radius cannot use this method. The bound must include rotation: add angular speed times the outer radius to the linear speed.
Seen in Jolt Physics: 686ab6ab 2021-08-12 PhysicsSystem.cpp makes a continuous collision body only when the movement in a step exceeds a fraction of the inner radius of the shape; other bodies move directly. • Also seen in Box2D (box2d-017): ec0e21c8a3 2024-08-11 Continuous collision runs only if the movement in the step exceeds a fraction of the body's minimum extent. • 2c939c287b 2024-12-02 Reorganised the handling of these fast bodies, "cutting the cost of continuous in half". • 617d32ab02 2026-08-20 Made the safety factor adjustable.

### jolt-033 — Subtract a local origin in double precision and continue in single precision
Lens: cpu-microopt · Source: Jolt Physics · Also: Box2D
Principle: Store positions with high precision, but compute with differences to a nearby reference point. The differences are small, so single precision keeps their relevant digits.
Why it is faster: Single precision doubles the number of lanes per vector register and halves memory traffic. Only the subtraction at the start and the addition at the end use doubles.
Applies elsewhere: Web / backend: Map servers: tile-relative coordinates. • Native / systems: Simulation and robotics far from the origin. • Audio / DSP / graphics: Camera-relative rendering. • Embedded: Fixed-point offsets from a local reference.
Watch out: Subtract before converting. Converting both values first loses the digits you want to keep. Measured for this catalogue on a Ryzen 9 7900X: a simple loop over points gained only 1.04-1.24x over computing entirely in double precision
Seen in Jolt Physics: a2c1c220 2022-12-04 Introduced double precision positions with a base offset for queries. The documentation says that an implementation entirely in doubles ran more than 2 times slower, while this one was 10-20% slower than floats; the current text gives 5-10%. • 1b19b330 2026-10-11 Contact handling converts to floats sooner, which gave about 2%. • Also seen in Box2D (box2d-040): 95aaff8147 2026-06-15 Optional double-precision world positions with single-precision relative mathematics; the message gives an overhead of only around 3%. Box corners are rounded outwards. • ec0e21c8a3 2024-08-11 Substeps already accumulated movement as a difference to the position at the start of the step to reduce round-off error far from the origin.

### jolt-035 — Convert an operator to its fast form when applying it more than once
Lens: cpu-microopt · Source: Jolt Physics · Also: Embree, OpenBLAS
Principle: A compact representation, such as a quaternion, can cost more per application than an expanded one. Convert once outside the loop; for the reverse direction use a direct inverse formula.
Why it is faster: The conversion costs about as much as one or two applications and is then shared by all vectors. The inverse of a rotation matrix is its transpose, so rotating back needs no further conversion.
Applies elsewhere: Web / backend: Compile a filter or template once, then run it per row. • Native / systems: Prepared statements and compiled patterns. • Audio / DSP / graphics: Convert filter parameters to coefficients once per block. • Embedded: Turn calibration data into a matrix at start-up.
Watch out: For one or two uses the conversion may not pay; find the break-even point. Measured for this catalogue on a Ryzen 9 7900X: for one vector per rotation the matrix ran 0.79-0.84x as fast as the quaternion, and for four 0.67-0.94x; 1000 vectors gained 1.5-1.8x. Slopes and inverse edge lengths of a shape that is cut at many positions are another such prepared form. For a list of 16-bit floats, converting once paid from the second use: 1.42x to 1.63x with two uses, 1.79x to 2.43x with four.
Seen in Jolt Physics: 7457d6b2 2022-01-08 The sleep test rotated two vectors by the same quaternion; it now converts the quaternion to a matrix once, which the commit calls cheaper. • 15e41af1 2023-09-27 Uses a 3x3 instead of a 4x4 multiplication where the translation is not needed. • 7038776e 2025-06-06 Replaced conjugating and then rotating by a direct inverse rotation. • Also seen in Embree (embree-041): 600698dc34 2016-10-25 Introduced splitter objects for triangles and quads that do their pre-calculation once; the message says a copy of the code for binning was no longer necessary. • 2f367c3006 2016-09-14 Used the same splitting code in the binning and the partition step. • Also seen in OpenBLAS (openblas-019): 0acb60aab3 2026-02-13 The product for 16-bit floats on RISC-V converts one packed panel to 32-bit floats once per panel, as an option at compile time. • 1cc377ef61 2026-02-13 The conversion is done only if there are at least 4 rows to use it. • 4121a22c02 2026-02-12 A later form of the kernel allocates a panel buffer and converts each panel once.

### jolt-042 — Fill the last group with items that can never match
Lens: simd · Source: Jolt Physics · Also: Box2D, Embree, BoringSSL
Principle: Store items in groups of the vector width and complete the last group with neutral entries. The processing loop then needs no remainder code.
Why it is faster: Every iteration runs the same full-width path. No scalar tail has to be written, and there is no branch on the number of valid lanes. A few bytes are wasted.
Applies elsewhere: Web / backend: Pad batches with neutral rows for vectorised filters. • Native / systems: Tree nodes with a fixed number of children. • Audio / DSP / graphics: Filter taps padded with zeros. • Embedded: Fixed-size records with a dummy at the end.
Watch out: Verify that the filler is neutral for every query type. The project notes that a very large query box could still touch padding nodes, and checks for it. Measured for this catalogue on a Ryzen 9 7900X: against a scalar tail it gained 1.1-1.2x on lists up to 32 items and mostly tied at 2000; masking the last group's result was about as fast. Clear only the final block before filling, since every other block is overwritten completely. For ranges use plus infinity as low end and minus infinity as high end; a finished query can get a limit of minus infinity.
Seen in Jolt Physics: 686ab6ab 2021-08-12 The triangle codec stores triangles in blocks of four and pads with degenerate triangles that repeat one vertex. The node codec marks unused children with an extreme box. • Also seen in Box2D (box2d-048): ec0e21c8a3 2024-08-11 Contacts of a colour are packed into wide constraints of one SIMD width, stored contiguously and solved in blocks. • 8c65dcb91a 2026-04-30 Clears only the tail wide slot rather than the whole array, as part of a release reporting up to 20% gain in stacking scenes. • Also seen in Embree (embree-047): 1a2ab38adc 2019-08-16 Removed the valid mask from the point-query test, since the test itself already rejects empty children. • d7ce521c89 2017-10-01 Set the far limit of finished rays to minus infinity so that node tests ignore them: about 5%. • ce3451d1c6 2014-09-17 Ordered the operands of minimum and maximum so that empty boxes holding NaN never count as hit. • Also seen in BoringSSL (boringssl-079): 885a63fb74 2019-01-09 The bit-sliced counter mode used a table-based routine for fewer than 128 bytes; now it always runs whole groups, first of all to remove a timing leak. On an old x86-64 (Penryn) all but tiny inputs became faster, on a Cortex-A53 16-byte seals fell from 298665 to 131322 per second. The bit-sliced code for x86-64 was removed in March 2019.

### jolt-043 — Replace high-latency convenience instructions by short sequences
Lens: simd · Source: Jolt Physics · Also: .NET, BoringSSL
Principle: A single instruction for a dot product or horizontal add may take longer than a multiply, two shuffles and two adds. Look up latencies and measure where results feed the next step.
Why it is faster: In dependent chains the latency counts and not the number of instructions. Simple operations also run on more execution ports. If the unused lane is ignored, no masking is needed.
Applies elsewhere: Web / backend: Vector similarity: keep sums vertical until the end. • Native / systems: Check string and gather instructions the same way. • Audio / DSP / graphics: Reduce once per block and not per sample. • Embedded: Compare DSP macro instructions with single ones.
Watch out: Latencies differ between processor generations, so measure on the machines you target. Measured for this catalogue on a Ryzen 9 7900X: on a Zen 4 processor a chain of dependent dot products gained only 1.01-1.06x; independent ones gained 1.8-2.7x
Seen in Jolt Physics: 6c02c874 2026-03-14 Avoided the x86 dot product instruction because of its high latency: 4-9% faster in the Pyramid test, depending on thread count and platform, with hardly any change in ConvexVsMesh. • 575444d7 2026-05-17 A common sum function leaves out a blend instruction in non-deterministic builds; a few percent. • 244f890a 2026-03-20 Quaternion multiplication now uses only vertical operations, with fewer instructions in total. • Also seen in .NET (dotnet-172): 52516e3dd3 2026-04-01 The compiler produces multiply, permute and add instead of the dot product instruction when AVX is available. In the message, a dot product benchmark falls from 1.708 to 1.295 ns. • Also seen in BoringSSL (boringssl-048): 02514002fd 2017-11-22 Replaces the loop instruction by dec and jnz in the word-by-word addition and subtraction for x86-64. Additions rose from 39.9 to 64.0 million calls per second and subtractions from 38.6 to 81.8 million.

### jolt-045 — Move the selected lanes to the front with a few conditional shifts
Lens: simd · Source: Jolt Physics
Principle: To keep only lanes with a true flag, go from the last lane to the first and shift the later lanes down wherever a flag is false. The count of true flags tells how many are valid.
Why it is faster: A sorting network on flags does more work than needed, and a loop over lanes has unpredictable branches. Three selects handle four lanes and also keep their order.
Applies elsewhere: Web / backend: Filter columns into a dense selection vector. • Native / systems: Tree walks that push only matching children. • Audio / DSP / graphics: Stream compaction for culling. • Embedded: Pack valid samples from a scan group.
Watch out: The store writes past the valid entries, so leave room at the end of the target. Measured for this catalogue on a Ryzen 9 7900X: where a byte shuffle exists, a 16-entry shuffle table was 1.4-2x faster; at 3% kept in a small array it only tied or lost to branches (0.80-1.00x)
Seen in Jolt Physics: 0e3f28e6 2022-02-05 Replaced the four-lane sorting network that packed hits in the tree walks by this method, described in the commit as faster.

### jolt-049 — Store bounds in a smaller format, rounded outwards
Lens: memory-layout · Source: Jolt Physics · Also: Tantivy, Embree
Principle: Bounds used for rejection may be larger than the data but never smaller. Convert minima by rounding down and maxima by rounding up, and a low-precision format stays correct.
Why it is faster: Half the bytes per bound means more nodes per cache line and fewer misses while walking a tree. The slightly larger boxes cause a few extra visits, which the exact test on the leaf removes.
Applies elsewhere: Web / backend: Zone maps and min/max statistics with truncated strings or numbers. • Native / systems: BVH and R-tree nodes. • Audio / DSP / graphics: Coarse depth or hit-test pyramids. • Embedded: Range tables with 8-bit limits in flash.
Watch out: Default conversion rounds to nearest and would cut off valid data. Test the direction for negative numbers as well. Reserve the largest code for "no bound known", so that one byte is enough even if a few bounds are very large. For leaves of long, slanted items, turn the frame as well, because fitted axes give tighter boxes and fewer exact tests. With a start and step in each node, 8 bits suffice at any depth; that saves memory, but tests ran slower than with 16 bits.
Seen in Jolt Physics: 686ab6ab 2021-08-12 NodeCodecQuadTreeHalfFloat.h stores the boxes of four children as 16-bit floats with directed rounding, so a node with its four child references takes 64 bytes. HalfFloat.h implements rounding towards negative and positive infinity. • Also seen in Tantivy (tantivy-067): 09ab4df1fe 2020-12-09 Encoded the largest term frequency of each block in a single byte in the skip data. The largest code stands for an unbounded frequency, and the score bound is computed from it. • Also seen in Embree (embree-058): fa0a83b7c1 2016-04-26 Added 64-bit child pointers to the 8-bit quantized nodes and switched them on. • 2d75b7c20e 2016-09-07 Rearranged the node so that the child pointers come first. • fb8766e7e2 2017-05-09 Made the integer type for the bounds easy to exchange. The changelog for 2.10.0 gives 56–62% of the uncompressed size at a cost of about 10% in speed. • 139bb9b894 2017-03-02 Lowered the alignment to 16 bytes, which makes the 8-wide version a little smaller. • Also seen in Embree (embree-059): 5ee9d990d2 2018-02-05 Stored the axes of curve boxes as 8-bit and the bounds as 16-bit numbers. • ffc93c511a 2018-02-06 Compressed the layout further, and 128a90ef65 did so again for the array form. • 00f0d5c45b 2018-02-12 Kept only the best of the tested layouts, with a quantized frame for each curve. The changelog for 3.1.0 gives up to 2× less memory for curves.

### jolt-050 — Store references as small offsets from a base per block
Lens: memory-layout · Source: Jolt Physics
Principle: If the items of a block refer to things that lie close together, store one full base per block and a byte per reference. Start a new copy of a target when it falls out of reach.
Why it is faster: References shrink from 32 to 8 bits and decoding adds one base. Referenced data also ends up close to its users. Some targets are stored twice.
Applies elsewhere: Web / backend: Delta-coded postings lists and compact JSON tables. • Native / systems: Compressed graphs, meshes and bytecode. • Audio / DSP / graphics: Index buffers split into small vertex windows. • Embedded: Relative pointers in flash tables.
Watch out: Order the items for locality first; with random order most targets are duplicated. Measured for this catalogue on a Ryzen 9 7900X: while data fitted in cache, reading was 0.9-1.2x as fast as 32-bit indices; with shuffled items targets were stored 3.5-4 times and total memory grew by up to 1.5x
Seen in Jolt Physics: 686ab6ab 2021-08-12 TriangleCodecIndexed8BitPackSOA4Flags.h packs four triangles with flags in 16 bytes: 8-bit vertex indices relative to a start vertex per block, chosen so that even unshared vertices fit. Vertices themselves use 21 bits per component. • dfec0f22 2022-05-06 Later replaced the hash map from source vertex to written vertex by a plain array, as part of a change that made building from indexed triangles about 30% faster.

### jolt-052 — Work in tiles with a small overlap to cap temporary memory
Lens: memory-layout · Source: Jolt Physics · Also: astc-encoder, libjxl
Principle: If a pass needs intermediate values for the whole input but uses only near neighbours, process tiles and compute the intermediate values for the tile plus its border.
Why it is faster: The temporary buffer has a fixed size that fits a cache and a preallocated scratch area. Border values are computed twice, a share that falls with the tile size.
Applies elsewhere: Web / backend: Process exports in pages with one row of overlap. • Native / systems: Blocked matrix and stencil code. • Audio / DSP / graphics: Tiled image filters. • Embedded: Line buffers instead of full frames.
Watch out: The border must be as wide as the reach of the neighbour access, on every side that is read. Measured for this catalogue on a Ryzen 9 7900X: on a 100x100 grid, 64x64 tiles ran 0.37-0.79x as fast as the full buffer and larger grids gained 1.1-1.3x; keeping only the previous row was faster at every size. Pad the row length of the temporary tile if it is a large power of two, or its columns share a few cache sets. The border must cover the summed reach of all steps in the chain; then tiles are independent and leave no visible seams.
Seen in Jolt Physics: 5bd04af8 2025-02-07 Active edge calculation for height fields works in blocks and uses at most 64K of temporary memory, at the price of duplicating a few calculations. • Also seen in astc-encoder (astcenc-083): 5d00dcd2b0 2026-11-17 Filters in tiles of up to 256 by 256 texels, rounded to whole blocks, with buffers that a worker allocates at its first tile. Each buffer has 128 extra entries beyond the tile size. • Also seen in libjxl (libjxl-019): f344098274 2024-01-11 The streaming encoder computed the adaptive quantisation of each tile without its surroundings. It now takes border pixels into account, and the message says that both modes give the same map. • 7b1d243ac9 2024-01-12 Added a setting that turns off the decisions based on the full image, so that tests can compare the streaming and the normal mode.

### jolt-053 — Keep the free list in the empty slots and mark it with the low pointer bit
Lens: memory-layout · Source: Jolt Physics · Also: EnTT
Principle: An array of aligned pointers has spare low bits. Store the index of the next free slot in an empty entry, shifted left by one with the lowest bit set.
Why it is faster: No separate free list or occupancy array is needed. Finding a free slot takes constant time, and a scan recognises empty slots from the word it has loaded anyway.
Applies elsewhere: Web / backend: Handle tables in native add-ons. • Native / systems: Object tables and entity stores. • Audio / DSP / graphics: Voice or texture handle pools. • Embedded: Static object tables without extra RAM.
Watch out: Every access must test the bit before using the pointer. Handles need a generation number to detect reuse. Measured for this catalogue on a Ryzen 9 7900X: bursts of 100 removals and inserts ran 0.74-0.81x as fast as a separate index stack, and a baseline-build scan testing the bit 0.25-0.33x as fast as a null test
Seen in Jolt Physics: 686ab6ab 2021-08-12 BodyManager.h stores the list of freed body ids in the body pointer array this way. A sequence number per slot becomes part of the body id, so an old id does not match a new body. • Also seen in EnTT (entt-060): 936db30e58 2018-02-20 "Fewer allocations, faster destroy": the vector of available entities disappeared. Its place was taken by a `next` index and links stored in the index bits of the dead entities, whose version bits stay in the same word. • d49e7ba4b2 2021-06-21 The packed array uses the same scheme for holes: a deleted position stores the previous list head next to the tombstone mark.

### jolt-056 — Run the encoder once without output to learn the exact size
Lens: allocation · Source: Jolt Physics · Also: astc-encoder
Principle: Let a first pass follow the same decisions as the encoder but only add up sizes. Then allocate the exact size once and write.
Why it is faster: A growing buffer copies its contents several times and briefly needs old and new memory at once. A pessimistic estimate wastes memory. The dry run reads the input twice but writes nothing.
Applies elsewhere: Web / backend: Compute Content-Length and serialise into one buffer. • Native / systems: Compilers and archive writers. • Audio / DSP / graphics: Lay out glyph or vertex buffers. • Embedded: Size a message before requesting a DMA buffer.
Watch out: Both passes must stay in step. Share the size logic and assert that the results agree. Measured for this catalogue on a Ryzen 9 7900X: for cheap varint encoding it ran 0.68-1.24x as fast as writing directly into a growing buffer from 5000 items up; allocating the upper bound was as fast or faster. The counting pass can also hand out the final indices, so that the second pass only fills them in.
Seen in Jolt Physics: c738b349 2024-11-25 The estimate for mesh trees was sometimes 4 times too high and led to out-of-memory problems. A loop that mimics the construction loop now computes the size first, along with the maximum queue sizes. • Also seen in astc-encoder (astcenc-084): d17e6b69e1 2026-11-30 Allocates grid and partition tables in two passes. The message gives 14.2 MB of tables for release 5.7, 5.8 MB for the main branch before the change, and 1.6 MB (6x6 -medium) or 2.0 MB (6x6 -thorough) after it, with a small speed gain from better locality and some repeated work at start-up.

### jolt-062 — Use the old value of an atomic flag update to pick the one thread that does the work
Lens: concurrency · Source: Jolt Physics · Also: Caffeine
Principle: When many threads may mark the same item, set the flag with an atomic OR and look at the value it returns. Only the thread that changed the bit from 0 to 1 performs the follow-up step.
Why it is faster: All later callers skip the lock and the list entirely. The flag update itself makes the decision, so no lock is needed to check for duplicates.
Applies elsewhere: Web / backend: Deduplicate cache invalidations raised by many handlers. • Native / systems: Dirty-page and dirty-object lists. • Audio / DSP / graphics: Mark a tile dirty once however many brushes touch it. • Embedded: Interrupt handlers that schedule a deferred task only on the first event.
Watch out: A caller that returns early knows only that the item is marked, not that it is already in the list; consumers must run after all markers are done. Measured for this catalogue on a Ryzen 9 7900X: when most marks were new, one thread ran 0.92-1.10x as fast as the plain lock, and eight threads on 1000 items also tied. The claim can use the timestamp's lowest bit, so one load tells whether work is due and free; storing the new time clears it.
Seen in Jolt Physics: 44ea7aa2 2022-01-29 Uses the value returned by fetch_or so that only the first thread to invalidate a body takes the lock and adds it to the list. • 653dd65b 2022-01-28 Made the flag atomics relaxed and checks the flag before taking the lock. • Also seen in Caffeine (caffeine-069): 53547ee6c5 2015-02-27 First changes the write time with a compare-and-set so that only one reader starts the reload. • b5dbe2d913 2021-07-13 Uses the lowest bit as a soft lock, which shifts the time by one nanosecond. Readers no longer block on the map of running reloads. • 45fdb397da 2026-03-29 Fixes a function that reports the age and had not removed the bit.

### jolt-065 — Update a shared minimum or maximum only when the value improves it
Lens: concurrency · Source: Jolt Physics
Principle: Read the shared extreme first and attempt a compare-and-swap only if the new value is better. Return whether anything changed so that the caller can stop propagating.
Why it is faster: After the first few updates most values do not improve the extreme, and a plain read lets all cores share the line. When a level of a tree did not change, no ancestor can change either, so the upward walk ends early.
Applies elsewhere: Web / backend: Track a global high-water mark or latest timestamp. • Native / systems: Shared best-so-far bounds in parallel search. • Audio / DSP / graphics: Peak meters written by several threads. • Embedded: Record worst-case latency from several tasks.
Watch out: The early stop needs the containment invariant to hold at all times: another thread that widened a child must still finish its own walk before anyone relies on the ancestors. Measured for this catalogue on a Ryzen 9 7900X: when every update widened all levels, one thread only tied with locks (0.98-1.14x); the gain came from early stops and from several threads
Seen in Jolt Physics: 686ab6ab 2021-08-12 AtomicMin and AtomicMax in Atomics.h return whether they changed the value. QuadTree.cpp uses them to widen node bounds from many threads and stops at the first parent that did not change. • 305fba2a 2022-05-07 The first read became relaxed.

### jolt-066 — Order the writes so that a half-written record looks empty
Lens: concurrency · Source: Jolt Physics
Principle: If readers test several fields of a record without a lock, choose an encoding in which one field alone makes the record fail the test. Write that field last when filling and first when clearing.
Why it is faster: Readers need no lock, sequence counter or retry; a record in transition is just not matched. The writer pays only for ordered stores.
Applies elsewhere: Web / backend: Publish a cache entry by writing its key or version last. • Native / systems: Slots in lock-free tables and shared memory rings. • Audio / DSP / graphics: Region lists read by the audio thread while the UI edits them. • Embedded: Descriptor rings: set the ownership bit last.
Watch out: A slot that is cleared and refilled while a reader is between its two loads can give a mixed answer, so delay reuse until readers have finished.
Seen in Jolt Physics: 686ab6ab 2021-08-12 In QuadTree.cpp the maximum of a child box is written before the minimum and the X minimum comes last. Invalidating starts with the X minimum, so a concurrent query never accepts a half-valid box.

### jolt-067 — Merge sets from many threads by linking the higher root to the lower one
Lens: concurrency · Source: Jolt Physics
Principle: Represent sets as parent links in an atomic array and always link the larger root index below the smaller. A compare-and-swap that expects the root to point at itself is the only synchronisation needed.
Why it is faster: Threads working on different sets never touch the same entry. The fixed direction makes cycles impossible and retries continue from where the search stopped. Shortening only the two input links keeps chains short at little cost.
Applies elsewhere: Web / backend: Group related records or accounts in a parallel batch job. • Native / systems: Parallel connected components and Kruskal-style merging. • Audio / DSP / graphics: Parallel labelling of connected pixels. • Embedded: Group touching cells on a multi-core sensor hub.
Watch out: Without union by rank, unlucky orders give long chains. The result is stable only after all unions have finished. Measured for this catalogue on a Ryzen 9 7900X: with one thread it ran 0.16-1.1x as fast as a serial union-find, and sparse links over 50000 items stayed slower with 4-8 threads; a million items gained 1.5-2.5x
Seen in Jolt Physics: 686ab6ab 2021-08-12 IslandBuilder.cpp links bodies this way from parallel collision jobs, and shortens the paths of the two bodies that were passed in with AtomicMin.

### jolt-073 — Split conflicting updates into parallel groups with one bitmask per resource
Lens: scheduling · Source: Jolt Physics · Also: Box2D
Principle: Give each update that writes two resources the lowest group not yet used by either of them. Updates in one group share no resource and can run in parallel without locks.
Why it is faster: Assignment is one bit scan and two ORs per update, in linear time. Within a group there is no synchronisation; the cost is one barrier per group. An overflow group, run on one thread, bounds the number of barriers.
Applies elsewhere: Web / backend: Schedule transfers between accounts without row locks. • Native / systems: Mesh processing, sparse solvers and graph updates. • Audio / DSP / graphics: Cloth and particle constraints. • Embedded: Plan bus transactions that share devices.
Watch out: Valid only if the final result may depend on order, as in iterative solvers. Merge tiny groups into the sequential one, or the barriers cost more than they save. Measured for this catalogue on a Ryzen 9 7900X: on a grid of 1104 constraints eight threads were slower than four, and 20 solver rounds reduced the error far less than the sequential order did. Keep the groups between steps: assign an update when it is created, and clear its bits when it is removed.
Seen in Jolt Physics: 71e7988e 2023-03-07 Added the large island splitter, which assigns contacts and constraints to at most 32 splits with a mask per body. Scenes with large piles of overlapping bodies became 2-4 times faster. • Also seen in Box2D (box2d-064): ec0e21c8a3 2024-08-11 Introduced the constraint graph: first-fit colouring with one body bitset per colour, an overflow set for what does not fit, and contacts of one colour solved in SIMD groups on several threads. • fb8b81f03f 2025-07-11 Limits constraints between two dynamic bodies to the lower colours and assigns static ones from the end, so constraints against static bodies get their preferred place in the solving order. • af12713103 2025-08-15 Kinematic bodies are read-only for the solver and no longer take part in colouring, which removes false conflicts on big moving platforms.

### jolt-074 — Cut a connected problem into dense clusters and leave only the border sequential
Lens: scheduling · Source: Jolt Physics
Principle: Grow fixed-size clusters by adding the vertex with the most links into the current cluster. Constraints inside one cluster run in parallel with other clusters; those that cross a border go to a final sequential group.
Why it is faster: Clusters share no vertices, so all of them can run at the same time with one barrier. Dense clusters leave few border constraints and touch little memory each. The grouping is computed once and reused for every step.
Applies elsewhere: Web / backend: Partition a social or dependency graph across workers. • Native / systems: Domain decomposition in simulation and sparse solvers. • Audio / DSP / graphics: Cloth, hair and mesh smoothing. • Embedded: Split a sensor network model over two cores.
Watch out: The solving order affects convergence and stability, so test the quality of the result and not only the speed. Measured for this catalogue on a Ryzen 9 7900X: with 9-13% border constraints eight threads gained only 1.9-5.3x, and at 1104 constraints they were no faster than four
Seen in Jolt Physics: 22739d90 2024-04-07 A better algorithm for splitting soft body constraints into parallel groups made the simulation 10-20% faster, and allowed multithreading of long range attachment, bend and volume constraints. • ac993e4e 2025-05-11 Refined the order inside the groups for rods, since long strands did not interleave properly and became unstable.

### jolt-079 — Simulate a few guide elements and derive the visible ones from them
Lens: gpu-rendering · Source: Jolt Physics
Principle: Run the expensive model on a sparse set and compute the dense output as a weighted blend of a few guides. Calculate the weights once when the asset is built.
Why it is faster: Simulation cost depends on the number of guides, while each visible element needs only a few reads and multiplications in a parallel pass without dependencies.
Applies elsewhere: Web / backend: Compute exact values for sample points and interpolate the rest. • Native / systems: Coarse grids for physics with fine output. • Audio / DSP / graphics: Hair, grass, cloth and crowds. • Embedded: Interpolate between a few computed set points.
Watch out: Details smaller than the spacing of the guides, such as single collisions, are lost.
Seen in Jolt Physics: 4a708eea 2026-01-09 The GPU hair system distinguishes simulated guide hairs and rendered follow hairs, whose vertices are skinned to simulated vertices in HairCalculateRenderPositions.h.

### jolt-080 — Replace pairwise interactions by averages in a grid, added up in fixed point
Lens: gpu-rendering · Source: Jolt Physics
Principle: Let every element add its quantity and weight to the surrounding grid cells and read back the local average. Use integer atomics with scaled values if floating point atomics are not available.
Why it is faster: Two linear passes replace a quadratic number of pairs. Integer addition gives the same sum in any order, so the result does not depend on thread timing.
Applies elsewhere: Web / backend: Heat maps and density estimates. • Native / systems: Particle-mesh methods and crowd simulation. • Audio / DSP / graphics: Smoke, hair and screen-space effects. • Embedded: Occupancy grids on small robots.
Watch out: Choose the scale so that the largest sum fits in the integer; too small a scale rounds light contributions to zero.
Seen in Jolt Physics: 4a708eea 2026-01-09 Hair against hair collision accumulates velocity and density in a grid and uses the average velocity to drive the hairs. HairGridAccumulate.hlsl adds values scaled by 1024 with integer atomics.

### jolt-081 — Do not store address bits that are always zero
Lens: compression · Source: Jolt Physics
Principle: Offsets of aligned objects have low bits that are always zero. Shift them out before packing and shift back on use. Size the field by the largest address that occurs, not by the total size.
Why it is faster: Every dropped bit doubles the addressable range or frees space for a flag, so one word can carry what needed two. The shift is often free as part of the address calculation.
Applies elsewhere: Web / backend: Compact ids for aligned file blocks. • Native / systems: Compressed object pointers in runtimes. • Audio / DSP / graphics: Packed references in GPU buffers. • Embedded: Word addresses instead of byte addresses in small tables.
Watch out: Check the range when writing. Silent overflow gives a valid-looking reference to the wrong place.
Seen in Jolt Physics: c738b349 2024-11-25 Dropped the two lowest bits of vertex offsets, and sized the triangle identifiers by the highest block address instead of the total size, which often saves a bit. Meshes can now have up to 110 million triangles in the large mesh test, where more than 60 million failed before. An unchecked overflow became an error. • 686ab6ab 2021-08-12 The node codec already stored node offsets without their insignificant bits.

### jolt-082 — Drop the largest component of a unit vector and rebuild it from the others
Lens: compression · Source: Jolt Physics
Principle: The squares of a unit vector sum to one, so one component follows from the rest. Leave out the largest, store its position and sign, and quantise the others over their smaller range.
Why it is faster: A unit vector fits in 32 bits instead of 96, and a quaternion in 32 instead of 128. Leaving out the largest component keeps the square root well conditioned and limits the others to plus or minus 0.7071.
Applies elsewhere: Web / backend: Compact orientation data in telemetry or multiplayer messages. • Native / systems: Animation and pose storage. • Audio / DSP / graphics: Normals and rotations in GPU buffers. • Embedded: Send IMU orientation over a slow link.
Watch out: For quaternions the sign can be dropped, since q and -q mean the same rotation; for directions it cannot. Measured for this catalogue on a Ryzen 9 7900X: at 31 bits an octahedral code had the same error and encoded 2.3-5x faster than a branching version; decoding cost 3-14 times a plain copy of the vector
Seen in Jolt Physics: 094e3b31 2025-07-22 Added packing of unit vectors and quaternions into 32 bits. The comments give a precision of around 10^-4 for vectors and 0.5 degree for quaternions. • 4a708eea 2026-01-09 The GPU hair shaders decompress quaternions for each strand vertex.
