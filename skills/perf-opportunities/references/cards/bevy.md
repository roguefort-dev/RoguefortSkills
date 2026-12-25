# Bevy — technique cards (70)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### bevy-NNN " bevy.md

### bevy-002 — Remove many items starting from the end of the list
Lens: algorithms · Source: Bevy
Principle: When a whole ordered list is taken apart one item at a time, go backwards and search from the back. Each search hits at once and nothing has to be shifted.
Why it is faster: Removing the first item shifts all others, so emptying the list that way costs quadratic time. From the end, each removal is constant.
Applies elsewhere: Web / backend: Unregister listeners in reverse order of registration. • Native / systems: Close child handles from the last to the first. • Audio / DSP / graphics: Release voices from the end of the active list. • Embedded: Tear down drivers in the opposite order of start-up.
Watch out: The order in which callbacks run changes, which other code may rely on. A list with duplicates needs a rule for which copy goes.
Seen in Bevy: 2b760d979f 2026-03-10 Searches vector-backed relations from the end when an entity is removed. • af4681ccfc 2026-12-16 Despawns related entities in reverse order as well. The table in the message goes from 1.14x for 4 children to 140.60x for 20,000; hash set and tree set collections stay at about 1.0x.
Where it doesn't help: when the items leave in another order than the list's: see the path `remove-many-from-an-ordered-list`; it ran at 0.69-1.44x of searching from the front; one compacting pass with a hash set gave 5.9-107x at 4,096 items

### bevy-004 — Ask a small bit filter before comparing every pair
Lens: algorithms · Source: Bevy
Principle: To verify that N sets are disjoint, keep a small bit filter of everything seen. If no bit of the next set is in the filter, it cannot collide. Compare in detail only when the filter reports a possible hit.
Why it is faster: Valid input rarely collides, so the usual path needs one probe per element instead of a comparison with every earlier set. A false alarm only costs the detailed test.
Applies elsewhere: Web / backend: Check a batch of keys for duplicates before a detailed error report. • Native / systems: Test lock sets of transactions for overlap. • Audio / DSP / graphics: Find routing loops between plug-ins only when a filter bit repeats. • Embedded: Verify that pin assignments do not collide at start-up.
Watch out: For very few sets the nested loop wins, so keep it under a threshold. A filter that fills up reports a possible hit each time and the work becomes quadratic again. The hash functions in the snippet are simplified.
Seen in Bevy: 41f3ee7e47 2026-01-22 Checks component accesses against a bloom filter before the pairwise test, for more than 4 accesses. The benchmark in the message lists a 19.62% loss for 2 components and gains of 22.77% for 5, 33.95% for 10 and 92.24% for 32. • 7fecf1cd8b 2026-09-02 Uses a hash set instead of nested loops to find duplicates in a slice of entities.
Where it doesn't help: if the ids lie in a small known range, from about 32 sets on: see the path `sets-checked-for-overlap`; one exact bit for each id gave 6.23-1,966x, the filter at most 2.82-4.16x • for only a few sets, about 4: comparing every pair ran 1.67-2.33x faster • for so many ids that the filter fills up, such as 4,096 sets: it gained nothing, 0.99-1.11x

### bevy-005 — Start a conjunctive search from the rarest required key
Lens: algorithms · Source: Bevy
Principle: Keep an index from each key to the groups that contain it. To find groups with all required keys, scan only the shortest of these lists and test the others.
Why it is faster: The work depends on the rarest key and no longer on the number of all groups. Adding unrelated groups does not slow the search.
Applies elsewhere: Web / backend: Intersect posting lists beginning with the shortest. • Native / systems: Choose the most selective index for a filter with several conditions. • Audio / DSP / graphics: Find samples that carry all given tags. • Embedded: Look up devices by their rarest capability.
Watch out: The index must follow every added or removed group. A query without required keys has no list to start from and needs the full scan.
Seen in Bevy: ec4cf024f8 2024-08-05 Adds an index from component to archetypes and uses it when a query state is created or updated and when observer flags are set.
Where it doesn't help: when all wanted keys are common: see the path `groups-that-have-all-keys`; it gained only 1.75-2.6x, a bit set of groups for each key 22-51x

### bevy-007 — Find the topmost changed nodes and update only their subtrees
Lens: algorithms · Source: Bevy
Principle: When values flow from parents to children, a changed node matters only if none of its ancestors changed too. Walk up from each changed node, remember the verdict on the way, and start the update from the nodes that remain.
Why it is faster: Unchanged parts of the tree are never visited. The remembered verdicts stop later walks after a few steps, so shared ancestors are climbed only once. The chosen subtrees do not overlap and can be processed in parallel.
Applies elsewhere: Web / backend: Re-render only the topmost changed components. • Native / systems: Rebuild only the changed directories of a build tree. • Audio / DSP / graphics: Recompute group gains only under buses that changed. • Embedded: Refresh only the menu branches with new values.
Watch out: If most nodes change, the search is pure overhead; a switch or a threshold helps. Moving a node to another parent counts as a change of that node. Very deep trees need an explicit stack.
Seen in Bevy: 8130b229be 2025-03-29 Marks the ancestors of changed entities, so that propagation skips trees without a change. The message names the cost: slower when many entities are spawned or everything moves. (An earlier version of this was reverted.) • 811cbbdad7 2026-12-09 Detects the roots of dirty subtrees and processes them without overlap in a single system. For the bevy_city scene the message gives about 250 µs instead of about 300 µs plus about 3 ms. • d56d09db56 2026-12-01 Leaves entities without parent and children out of the marking; the mixed scene in the message goes from 1.469 to 0.514 ms. The filter was later taken over by the reworked system.
Where it doesn't help: when half or more of the nodes have changed: see the path `values-passed-down-a-tree`; computing all nodes ran 1.27-3.03x faster; switching to the full pass above a limit avoids that loss, 0.91-1.31x • if the tree can be stored in depth-first order: see the path `values-passed-down-a-tree`; sorted changes with index ranges ran 1.04-3.2x faster up to 0.1% changed, 1.25-1.72x at 5%

### bevy-009 — Bound a deforming object by its parts, not by its points
Lens: algorithms · Source: Bevy
Principle: If points are weighted averages of a few rigid parts, compute one box per part once. At run time transform the boxes and join them.
Why it is faster: The number of parts is far smaller than the number of points. A weighted average with non-negative weights that sum to 1 stays inside the joined boxes.
Applies elsewhere: Web / backend: Estimate a report total from per-partition min and max. • Native / systems: Bound a moving assembly by its rigid parts. • Audio / DSP / graphics: Bound the peak of a mix by the peaks of its stems and their gains. • Embedded: Limit the reach of an arm by its segments.
Watch out: The bound is loose. Deformations that do not follow the parts, such as morph targets or custom vertex code, break it.
Seen in Bevy: 9d2db8838f 2026-01-26 Adds an option that derives the box of a skinned mesh from per-joint boxes, so that skinned meshes can take part in frustum culling.

### bevy-017 — Solve the inside range per row when shapes get wider
Lens: algorithms · Source: Bevy
Principle: For a tiny triangle test each pixel of the bounding box. For a wider one compute from the edge equations where each row enters and leaves the triangle, and visit only that range.
Why it is faster: About half of the box is empty, and thin diagonal shapes are far worse. For boxes of a few pixels the divisions for the span cost more than they save.
Applies elsewhere: Web / backend: Compute the visible columns per row of a rotated grid. • Native / systems: Turn a polygon query into key ranges per row. • Audio / DSP / graphics: Compute start and end of a clipped ramp first. • Embedded: Draw a triangle as horizontal lines on a small display.
Watch out: Rounding of the division can move the border by one element with float coefficients; keep the test in the loop or use integers. Mixed sizes in one group of threads make both paths run.
Seen in Bevy: 6cc96f4c1f 2024-08-26 Contains both loops in the software rasteriser and takes the row version if any triangle in the subgroup is more than 4 pixels wide. It still tests each pixel within the row range.
Where it doesn't help: for tiny triangles, in boxes of about 4 pixels: testing eight pixels at once (ppsspp-239) was 2.1x as fast • for round triangles of 16 to 64 pixels with wide vector units: stepping the edges along each row and testing all pixels was up to 2.3x faster, and testing eight at once up to 2.9x

### bevy-019 — Test a wide hierarchy before single elements
Lens: algorithms · Source: Bevy
Principle: Store elements under nodes with up to eight children, each with a bounding volume. Test the children of a node together and go on only with those that pass.
Why it is faster: One failed test removes a whole branch. The width of eight keeps the tree flat and lets one wide instruction or thread group test all children.
Applies elsewhere: Web / backend: Hit-test a large canvas through a tree of boxes. • Native / systems: Skip blocks by min and max in an index. • Audio / DSP / graphics: Find the clips that overlap a time range. • Embedded: Check zones before single sensors.
Watch out: Moving elements need refitted bounds. For a few dozen elements the flat loop wins. On a GPU, the traversal needs one dispatch per level and a queue with enough room.
Seen in Bevy: 57e58ef997 2025-06-28 Culls meshlets through a hierarchy with eight children per node, by detail error, view frustum and occlusion; work goes through queues in GPU memory.
Where it doesn't help: when nearly all boxes are inside the view: see the path `boxes-in-the-world-in-a-view-volume`; testing 8 single boxes at once gave 5.46-9.3x, the hierarchy 4.03-6.2x

### bevy-020 — End weak work at random and raise the weight of the rest
Lens: algorithms · Source: Bevy · Also: Cycles
Principle: When the weight of a sum falls, continue only with probability p and divide the weight by p if you do. On average the result stays the same.
Why it is faster: Little time is spent on contributions that hardly count. A fixed cut-off would lose energy, whereas this rule has no systematic error.
Applies elsewhere: Web / backend: Shorten random walks in a recommendation graph. • Native / systems: Sample rare log events and scale their count. • Audio / DSP / graphics: Drop weak echoes at random in a stochastic reverb. • Embedded: Skip weak corrections at random in a Monte Carlo estimate.
Watch out: It adds noise; a lower limit for p keeps single samples from getting huge weights. Average many samples. Do not use it where a repeatable result is needed. It also fits one test per light: skip a costly visibility check with a chance that depends on the unshadowed contribution.
Seen in Bevy: 8b2aa005d8 2026-04-20 Ends specular light paths with a probability that follows the brightness of the remaining weight. • Also seen in Cycles (cycles-015): c8cbe6cdf6 2016-10-29 Before a shadow ray is traced, light samples with an expected contribution below a user-defined threshold are kept only with proportional probability. The message calls the result unbiased with a bit more noise. In the current source the threshold is ignored while the light tree, on by default, is in use. • 7cc7f76338 2018-02-20 Paths that scatter many times inside a volume are now ended at random by their throughput. The message gives up to 30% faster rendering for dense volumes with little additional noise.
Where it doesn't help: for a branching recursion whose late levels add little: see the path `late-small-terms-of-a-recursion`; for equal error it gave 0.08-5.08x, a cheap estimate behind the last level 9.00-298x • if each step has its own random value and the weight falls slowly: the scatter was 1.35 to 5.1 times that of full chains at equal cost • when a step costs little: the random test ate much of the gain, 0.61-5.24x

### bevy-021 — March in coarse steps, then refine the crossing by bisection
Lens: algorithms · Source: Bevy
Principle: Move along the ray in few large steps until the sign of the distance changes. Then halve the interval a few times, and finish with one secant step.
Why it is faster: Each halving doubles the precision. Eight coarse and five fine steps locate a crossing as well as 256 small steps.
Applies elsewhere: Web / backend: Find the scroll position where a header starts to overlap. • Native / systems: Find the first bad commit after coarse sampling. • Audio / DSP / graphics: Locate a zero crossing in an envelope. • Embedded: Find a trip point with a coarse and a fine sweep.
Watch out: Thin objects between two coarse steps are missed; a random offset per pixel turns this into noise. If there are several crossings within a step, any of them may be found.
Seen in Bevy: f398674e51 2024-05-27 Ports a ray march for screen space reflections with a jittered linear phase, a bisection phase and an optional secant step.
Where it doesn't help: for scenes with thin obstacles: see the path `first-crossing-on-a-ray`; 32 coarse steps missed them on 20-21% of the rays; a pyramid was wrong on at most 1%, at 1.09-4.3x over small equal steps

### bevy-022 — Resolve a tree bottom-up with a counter per parent
Lens: algorithms · Source: Bevy
Principle: To build parents from finished children, note the parent of each node and how many children are open. Start with the leaves. Each finished node lowers its parent's counter, and a parent with zero open children joins the queue.
Why it is faster: Searching the whole list for the next node without open children makes the work quadratic. With the counters each node and each edge is handled once.
Applies elsewhere: Web / backend: Compute sizes of nested folders from a flat list. • Native / systems: Order build steps by their dependencies. • Audio / DSP / graphics: Order the nodes of an effect graph. • Embedded: Resolve a device tree from a flat table.
Watch out: A cycle leaves its nodes unprocessed, so compare the number of results with the number of nodes. For nodes with several parents store a list of parents.
Seen in Bevy: f512c853d7 2021-11-25 Replaces repeated scans of all scene nodes by an array of parents, a set of open children per node and a queue of finished ones. The message reports 40 s before and 200 ms after for loading one file. Later versions of the loader no longer contain this function.
Where it doesn't help: for flat trees: repeated passes over all nodes ran 1.12-1.30x faster • if the tree keeps its shape, so that nodes can be stored in order: see the path `parents-made-from-children`; one sweep over nodes stored in order ran 2.6-7.7x faster than the queue

### bevy-023 — Give each output its own list of the graph nodes it needs
Lens: algorithms · Source: Bevy
Principle: If many outputs evaluate one shared graph and each needs only a few sources, compute the relevant nodes per output once. A subset of a children-first order is again in children-first order, so one pass is enough.
Why it is faster: Evaluating the whole graph for each output costs outputs times nodes. With the lists, every output visits only sources that affect it and the nodes on the way to the root.
Applies elsewhere: Web / backend: Recompute only the formulas a visible cell depends on. • Native / systems: Prune a plan to the operators that feed the wanted columns. • Audio / DSP / graphics: Run only the effects connected to an active output. • Embedded: Evaluate only control blocks that drive an enabled output.
Watch out: The lists need memory for each output and must be rebuilt after a change of the graph. Outputs with equal lists can share one. Measured for this catalogue on a Ryzen 9 7900X: in trees where an output has 1 or 3 sources, pushing the values upwards from the sources was 1.4-2.6x faster than ready lists, and making the list for each evaluation was 2.7-4.9x slower than that.
Seen in Bevy: e978b8230c 2026-08-19 Builds a subgraph of the animation blend graph for each animated target when the graph or a clip changes. The message calls it a trade of memory for time, and names a worst case of quadratic work before. • 104207f4e6 2026-12-09 Corrects how masks apply to nodes with several parents and also leaves masked clips out of the subgraphs. The message reports about 4.5 to 3.9 ms per frame in a benchmark; results change for such graphs because the old ones were wrong.
Where it doesn't help: when each output uses about half of a large graph: the plain loop over all nodes ran 3.33-4.76x faster, because it is vectorised

### bevy-024 — Find neighbours through a map from shared key to owners
Lens: algorithms · Source: Bevy · Also: Faust
Principle: To find which groups touch, do not compare every pair of groups. Put each edge or key into a map with the groups that contain it, and then pair up only the groups in the same entry.
Why it is faster: An edge normally belongs to one or two groups, so the pairs per entry are few. The work grows with the number of keys and not with the square of the number of groups.
Applies elsewhere: Web / backend: Find documents that share tags. • Native / systems: Find duplicate candidates by a common key. • Audio / DSP / graphics: Find tracks that share a sample. • Embedded: Find nets that share a pin.
Watch out: A key that belongs to very many groups brings the quadratic cost back. Treat such keys separately or leave them out.
Seen in Bevy: 001cc147c6 2024-06-18 Finds connected clusters of a mesh through a map from edge to clusters. The message reports about 4.2 to about 1.7 s for processing one mesh in release mode; one calculation was moved out of a loop in the same commit. The lists are sorted so that the output does not depend on the order of the hash table. • Also seen in Faust (faust-007): f83e0b6761 2026-10-18 The refinement of a candidate divisor was computed again for every pair of terms, although it depends only on the divisor. It is now remembered by divisor. A sum with one squared term and 300 products went from 1.87 to 0.65 s, and a chain of 1000 inputs from 30 to 8.4 s; the main development line needed 8.8 s for that chain. • a14ac87460 2026-12-07 The common factor of a sum was searched by comparing every pair of terms, and again for each partial sum, so a filter with n taps cost n to the third power. The pairs now come from an index of the terms by factor, visited in the original order so that the choice is the same. A filter with 1500 taps compiles in 1.5 s instead of 21 s.
Where it doesn't help: for few groups, about 30: see the path `common-keys-of-groups`; two maps ran at 0.44-1.54x of comparing every pair; placing the owners by counting gave 4.92-25x • for many groups, such as 10,000: see the path `common-keys-of-groups`; lists built by counting ran 7.3-29x faster than the maps

### bevy-025 — Renumber a small subset before running an algorithm on it
Lens: algorithms · Source: Bevy
Principle: An algorithm that prepares arrays for all vertices is wasteful if it runs on many small parts of a large mesh. Give the vertices of the part new numbers from zero, work on arrays of that size, and translate the result back.
Why it is faster: The preparation was proportional to the whole data set for each part. After renumbering it is proportional to the part, and the working arrays fit in cache.
Applies elsewhere: Web / backend: Lay out only the visible part of a large graph with local indices. • Native / systems: Run a join on a small key range with dense local ids. • Audio / DSP / graphics: Process only the active channels with compact indices. • Embedded: Solve only the active part of a network with small arrays.
Watch out: The map lookups cost more than they save once the subset holds a large part of the whole. Values that depend on the overall extent, such as relative errors, change their meaning.
Seen in Bevy: 4cd188568a 2024-06-26 Switches the mesh simplification library to its sparse mode, which optimises for a subset that uses only part of the vertices. The message reports about 1.65 to about 0.45 s for one mesh in optimised builds. The renumbering itself is inside the library, and the error measure was changed to absolute units to keep the selection consistent.
Where it doesn't help: for parts above about a tenth of the mesh: arrays for the whole mesh ran 4.6-25x faster • for many parts one after the other: keeping and clearing the map instead of making a new one was 1.32-2.03x faster

### bevy-026 — Compare the generation first and leave before any other work
Lens: laziness · Source: Bevy
Principle: A cached view over growing data keeps the generation it was built for. Compare it as the first statement of the update, before anything that depends on the size of the data.
Why it is faster: In a steady state each call finds nothing new. Work placed ahead of the test is then paid every time, and it may grow with the program even when the view does not.
Applies elsewhere: Web / backend: Compare the ETag before parsing the request body. • Native / systems: Check the epoch before taking a lock to refresh. • Audio / DSP / graphics: Skip coefficient updates when the parameter version is unchanged. • Embedded: Test the data-ready flag before setting up a transfer.
Watch out: The generation must change for every relevant change. A wrapped counter can look unchanged after a long pause.
Seen in Bevy: 5cd16ac8fa 2026-12-15 Moves the generation check of a query state ahead of a test whose cost grows with the number of registered components. The message measures 1.3% shorter frames in one game (0.035 of 2.7 ms). • 9c2591103f 2026-08-10 Returns early from bundle and component registration when the id is already known, before the registration helpers are built.
Where it doesn't help: over a prepared query that already compares sizes first: it gained only 0.97-1.5x

### bevy-027 — Keep the newest change stamp of a block to skip the block
Lens: laziness · Source: Bevy
Principle: Besides a stamp per element, store the newest stamp of the whole block. A reader that asks for changes since its last run can leave out blocks whose newest stamp is older.
Why it is faster: With few changes nearly all blocks are rejected by one comparison instead of one per element. The price is an extra write whenever an element changes.
Applies elsewhere: Web / backend: Store the last modified time per partition for incremental exports. • Native / systems: Keep a max version per page for replication scans. • Audio / DSP / graphics: Track one dirty stamp per mixer bus. • Embedded: Keep a "something changed" flag per register bank.
Watch out: The summary may be too new but never too old. With concurrent writers a plain store can move it backwards and hide a change. Data where every block changes each round pays only the cost.
Seen in Bevy: 4dc818e5d9 2026-08-13 Adds an optional summary tick per table column. The message gives the price for components that opt in: 1.75x slower sequential and 1.14x slower parallel updates in a benchmark that writes all of them. • 7756db4a5b 2026-09-28 Uses it to skip whole tables in filters for changed and added components of dense queries, and writes the shared tick only when it is older. • b79264c7ed 2026-12-09 Makes the summary move forward only, treats a summary newer than the reader as a possible change, and extends the skip to queries that are not dense.
Where it doesn't help: when everything changed, or the writes are spread over all blocks: it tied with looking at every stamp, 0.79-1.60x • for very few changes, such as 0.05% of a million: see the path `changes-since-the-last-look`; bits for changed elements gave 52.3-449x, stamps for blocks 3.36-226x • when two readers each need marks of their own: see the path `changes-wanted-by-two-scans`; two bits in one byte gave 0.88-2.95x over two maps, times and block stamps 0.54-2.85x

### bevy-030 — Separate a field that always changes from one that rarely does
Lens: laziness · Source: Bevy
Principle: Change tracking works per record. If one field of a record is rewritten each round, the record always looks changed. Put that field in a record of its own.
Why it is faster: Readers of the slow field can then trust the change signal and skip unchanged elements. The write of the fast field also touches less memory.
Applies elsewhere: Web / backend: Move last_seen out of the user row, so caches of the profile stay valid. • Native / systems: Keep a heartbeat outside the replicated config record. • Audio / DSP / graphics: Separate the playhead from the track settings in the UI state. • Embedded: Hold a counter outside the block that is mirrored to flash.
Watch out: Code that needs both parts now reads two records. Two records can also get out of step if only one of them is created or removed.
Seen in Bevy: 02b520b4e8 2023-09-01 Splits the computed visibility into an inherited part and a per-view part. The message explains that the per-view part triggered change detection every frame and so hid changes of the other one.
Where it doesn't help: for very many elements of which a fifth changes at random, such as 20% of a million: it gained nothing, 0.76-1.07x, because the jump is hard to predict

### bevy-031 — Copy a value to its history only if the history is older
Lens: laziness · Source: Bevy · Also: TrueAudio Next
Principle: Keeping last round's value next to the current one normally means copying everything each round. Compare change stamps and copy only where the value is newer than its copy.
Why it is faster: Static elements cost one comparison of two stamps. No large value is read, compared or written.
Applies elsewhere: Web / backend: Snapshot only rows whose version is newer than the snapshot. • Native / systems: Copy only dirty pages to the shadow buffer. • Audio / DSP / graphics: Store the previous parameter value only after a change, for ramps. • Embedded: Mirror only changed registers to the backup copy.
Watch out: One more round is needed after the last change, so that the history catches up; the stamp comparison does this as long as the copy happens before new writes. Equal stamps in the same round must not count as up to date. With V versions used in turn an object has to be copied V - 1 times after a change; 3.42-25.0x for one change among 16 or more objects, and a bit for each object gave 247-268x at 1,024 objects.
Seen in Bevy: fda988950d 2026-02-24 Copies the current transform to the previous transform only if its change tick is newer. The message reports 615 to 58.0 µs in many_cubes. • Also seen in TrueAudio Next (tan-005): dd656c58c6 2019-12-16 `ConvolutionImpl.h` and `ConvolutionImpl.cpp` hold three versions of the response set. `Negate` lists the channels without a new response and stops listing a channel after `N_FILTER_STATES - 1` copies in a row; a new response resets the count. The update runs on its own thread and the index is switched when processing starts to fade.
Where it doesn't help: when half or more of the values change: copying everything ran 1.10-1.52x faster • for large tables with about 10% changed, such as 500,000 values: see the path `history-of-changing-values`; copying everything ran 1.54-1.69x faster; bits for the changed values gave 1.13-4.68x • for few changes, up to 1%: see the path `history-of-changing-values`; stamps gave 1.39-4.2x, bits 8.8-36.6x at 1%

### bevy-033 — Switch to the full pass when too much has changed
Lens: laziness · Source: Bevy
Principle: Incremental updates pay for bookkeeping per change. Count the changes, stop counting at a limit such as a quarter of all elements, and run the plain full pass if the limit is reached.
Why it is faster: The worst case of the incremental path is slower than doing everything. The switch keeps its gain for calm rounds and bounds the loss for busy ones to the short count.
Applies elsewhere: Web / backend: Rebuild an index after a bulk import. • Native / systems: Copy the entire file when a delta would be large. • Audio / DSP / graphics: Recompute the whole filter bank if many bands moved. • Embedded: Redraw the full screen when most regions are dirty.
Watch out: Near the threshold the path can alternate every round. The best value depends on element size and hardware, so make it adjustable. Measured for this catalogue on a Ryzen 9 7900X, matrices of 48 bytes: patching cost as much as the full pass only when about nine tenths of the objects changed, came or went; a limit of a quarter was 1.3-2.8x slower than patching at 30%
Seen in Bevy: 8976a45199 2025-02-17 Updates only changed skins, but extracts all joints once more than 25% have changed. Per the message, the unconditional change test made extraction 3.4 times slower in many_foxes; with the switch a regression of about 10 to 25% remains there, while a static scene goes from 1.79 ms to near zero. • de3df29ab1 2026-07-08 Uploads the whole buffer instead of single elements when more than 15% of them are dirty.
Where it doesn't help: once half or more of the elements change every time: it only avoids a loss: 0.91-1.31x of the plain full pass

### bevy-041 — Pack many small uploads into one buffer with aligned ranges
Lens: amortization · Source: Bevy
Principle: Append all small blocks to one array, with each start rounded up to the required alignment, and upload once. Users get offset and length.
Why it is faster: Each upload has a fixed price for staging memory, validation and tracking. One large transfer pays it once.
Applies elsewhere: Web / backend: Bundle small files into one request. • Native / systems: Pack small objects into one storage segment. • Audio / DSP / graphics: Keep many short samples in one allocation. • Embedded: Collect log records to one flash page.
Watch out: Zero-sized ranges may be forbidden by the interface. If one block changes, all are uploaded again unless updates by range are possible.
Seen in Bevy: 06a4b17bfa 2026-12-22 Packs the inputs of many batch sets into three reusable buffers per view and phase and binds aligned ranges. The message states frame time reductions of up to 20 to 30% on browser WebGPU and up to 10% elsewhere.
Where it doesn't help: for large changed blocks that lie in runs: it gave no gain over joining each run into one upload, 821 against 916 us in a model with assumed costs

### bevy-044 — Remember where a change of shape leads
Lens: caching · Source: Bevy
Principle: Objects with the same set of fields share a layout. Adding a given group of fields to a given layout always leads to the same new layout, so store this edge after the first time.
Why it is faster: Finding the target layout means merging, sorting and hashing id lists. The edge turns this into one lookup by group id, while the number of distinct edges stays small.
Applies elsewhere: Web / backend: Cache the state that follows a given event in a workflow engine. • Native / systems: Memoise the merged schema for a pair of schema ids. • Audio / DSP / graphics: Remember the next filter topology for a mode switch. • Embedded: Store the next state per input in a table instead of deriving it.
Watch out: If layouts can be deleted, all edges to them must go too. A program that creates many unique combinations grows the graph without benefit.
Seen in Bevy: 3a2a68852c 2021-03-05 The second version of the ECS stores the archetype that results from adding or removing a bundle as an edge of the archetype graph.

### bevy-045 — Keep a prepared query and add only what is new
Lens: caching · Source: Bevy
Principle: Preparing a query means matching it against every group that exists. Store the result where the caller lives, and on the next use look only at groups created since.
Why it is faster: A fresh preparation costs time in proportion to all groups, also the empty ones. Reuse costs one comparison.
Applies elsewhere: Web / backend: Hold prepared statements per connection. • Native / systems: Keep compiled regular expressions outside the function. • Audio / DSP / graphics: Keep an FFT plan for the life of the plug-in. • Embedded: Resolve driver handles once at start-up.
Watch out: A cache with one entry per query type grows if types are generated freely. If groups can be deleted, stored positions become stale.
Seen in Bevy: 17de04c9f4 2026-12-19 Stores the query state of the despawn-all command in the world. • aa5a3e3134 2026-12-17 Takes the query of a per-frame screenshot system as a system parameter, whose state persists. • 325a57fe30 2026-12-16 Adds the benchmark: with 1, 1,000 and 4,000 archetypes a fresh query takes 403 ns, 6.49 µs and 25.3 µs, a reused one 135 to 139 ns.
Where it doesn't help: with up to about 2,000 groups, if new groups arrive before each query: see the path `groups-that-have-all-keys`; starting from the rarest key gave 43-57.6x at 100 groups, the kept result 1.25-2.1x

### bevy-050 — Cache by position in a flat hash table with a check value
Lens: caching · Source: Bevy
Principle: Quantise position and direction to a cell, hash it to an index and store a second hash as check value. Try a few further positions on a collision, then give up.
Why it is faster: No tree and no pointers are needed, and memory is fixed. A lookup costs at most a few reads, and many threads can insert with a compare-and-swap on the check value.
Applies elsewhere: Web / backend: Cache map labels per tile and zoom. • Native / systems: Cache geocoding results by rounded coordinates. • Audio / DSP / graphics: Cache filter designs by rounded parameters. • Embedded: Cache calibration by rounded temperature.
Watch out: Two cells with the same check value and index are confused; the chance is small but not zero. Freeing an entry can break a probe chain, which here only creates a duplicate. In parallel, a second reader may see an entry before its value is written.
Seen in Bevy: 3f14e34860 2025-08-09 Adds such a cache for indirect light: cell size grows with distance from the camera, a cell lives 30 frames without a query, and a search tries three positions. There a new cell returns black until the next update pass fills it, and a failed search returns black as well.
Where it doesn't help: on a single thread: with 4 places for each cell of a round the flat table ran at 0.09-0.86x of a growing map with a fast hash, with 16 places at 0.67-1.07x; it won with 4 threads, where it needs no lock

### bevy-051 — Keep the result of each subtree with the input it was computed for
Lens: caching · Source: Bevy · Also: Git
Principle: A recursive layout or measuring pass can store its output in every node together with the constraint it received. A change clears the entries from the node up to the root. A clean subtree that gets the same constraint returns at once.
Why it is faster: Most rounds change a few leaves. Only the path from those leaves to the root is computed again, and all siblings answer from their stored result.
Applies elsewhere: Web / backend: Cache the measured size of components per available width. • Native / systems: Cache subtotals of a report tree per filter. • Audio / DSP / graphics: Cache the latency of each branch of a processing graph per sample rate. • Embedded: Redraw only the menu branch whose entry changed.
Watch out: Every input must either be part of the comparison or clear the entries, including added and removed children. A full rebuild pays for the bookkeeping without a gain.
Seen in Bevy: 2e26874eb1 2026-10-14 Recomputes UI layout only for nodes marked dirty: a system marks a changed node and its ancestors, and each node keeps its cached layout results. The message reports about 75% improvement for static layouts and about 10% regression on full updates. • Also seen in Git (git-100): 25e65b6dd5 2021-05-20 Reuses renames from one commit to the next: 11.4 to 10.1 s in the test with 26,000 renames, and no gain in the two other tests. The benefit needs a caller that does not write the files after each step. • 8b09a900a1 2021-07-16 Restarts a merge once the renames are known, so that a cheap rule for whole folders can be used: 1.56 to 1.08 s and 480 to 364 ms; the test without many renames stayed the same.
Where it doesn't help: when all nodes or the outer width change: it gained nothing, 0.86-1.10x • from about 10% changed nodes on: see the path `heights-of-a-tree-measured-again`; keeping only each node's own height and summing in one pass gave 5.88-10.2x against 3.0-5.0x

### bevy-054 — Index the value directly when it is no larger than the index
Lens: lookup-tables · Source: Bevy
Principle: A sparse set maps an id to a dense position and then to the value. If the value has the size of that position, store it in the sparse array and drop the second step.
Why it is faster: One load replaces two dependent loads, and the dense arrays for values and ids vanish. For values as small as an index the direct table also takes less memory.
Applies elsewhere: Web / backend: Map small numeric ids to a port number in a flat array. • Native / systems: Keep file descriptor to connection index as one table. • Audio / DSP / graphics: Map MIDI notes to voices with 128 entries. • Embedded: Map interrupt numbers to handler indices directly.
Watch out: Iterating over present entries has to visit the holes. With few entries spread over a huge id range the direct table wastes memory.
Seen in Bevy: 6a5ef7388f 2026-04-08 Changes the map from resource id to entity from a sparse set to a sparse array, because an entity is as large as an index on 64-bit systems. The message names the cost: listing all resources now scans all ids.

### bevy-055 — Precompute integrals over the few variables they depend on
Lens: lookup-tables · Source: Bevy
Principle: Look for the smallest set of variables that decide an integral, for example height and angle in a round atmosphere. Store it in a small table and read it with interpolation.
Why it is faster: An inner loop per sample becomes one read. Smooth functions need only small tables, and they are recomputed only when their parameters change.
Applies elsewhere: Web / backend: Precompute easing curves as tables. • Native / systems: Precompute distribution functions for scoring. • Audio / DSP / graphics: Tabulate a nonlinear stage by input and drive. • Embedded: Tabulate sensor linearisation by code and temperature.
Watch out: Place more table points where the function bends, such as the horizon. Map 0 and 1 to the centres of the first and last texel, or interpolation at the edges is wrong.
Seen in Bevy: 81a25bb0c7 2025-01-23 Adds an atmosphere after a published paper, with small tables for transmittance and multiple scattering and per-view tables for sky colour and haze.

### bevy-056 — Give each target an id from its path and loop over targets
Lens: lookup-tables · Source: Bevy
Principle: If data refers to objects by a path of names, compute a hash of the path once at load time and store it with the object. At run time walk the flat list of objects and look up the data by id.
Why it is faster: Following names through a tree compares strings at every level and visits nodes in an order that is hard to split. A flat loop has one lookup per object and runs in parallel without extra care.
Applies elsewhere: Web / backend: Bind template slots to nodes once instead of querying by selector. • Native / systems: Replace attribute names by numbers when a plan is prepared. • Audio / DSP / graphics: Bind automation curves to parameter ids at load. • Embedded: Replace topic strings by ids at registration.
Watch out: The id is only as stable as the names, so a renamed node loses its data. Use a hash wide enough that collisions are out of the question, or check for them while loading.
Seen in Bevy: 5f1dd3918b 2024-02-19 Splits animation into a step that advances the players and a step that evaluates all bones in parallel. Each bone carries an id that the loader derives from its full path of names, in place of a walk through the tree by name. • 8d19045d2f 2023-01-04 An earlier step: animates independent players in parallel and caches the resolved paths. The message reports 7.49 to 6.5 ms per frame in a scene with many animated characters.
Where it doesn't help: when only about a tenth of the nodes have curves: it gave 1.65-9.7x, since it visits every node; keeping the place of the curve beside the node gave 26-164x

### bevy-058 — Test once per block whether the indirection is the identity
Lens: branching-fast-paths · Source: Bevy
Principle: Elements reached through an index list may turn out to be the whole array. If list and array have the same length and the list has no duplicates, order does not matter, and a straight walk over the array gives the same set.
Why it is faster: The straight walk drops one load per element and gives the prefetcher a sequential pattern. The test costs one comparison per block.
Applies elsewhere: Web / backend: Skip the id filter when a query matches all rows of a partition. • Native / systems: Drop the selection vector when all rows passed. • Audio / DSP / graphics: Process all channels in memory order when none is muted. • Embedded: Poll all sensors in address order when all are enabled.
Watch out: Equal length is a proof only if rows are distinct and valid. Callers that depend on the listed order must keep the indirect path.
Seen in Bevy: 8235daaea0 2024-08-03 Iterates over a table directly when an archetype holds all of its entities. The message reports a nearly 2x win in specific scenarios. • 739007f148 2024-09-04 Extends this to parallel iteration; the message states 3.5x for its hybrid parallel case.
Where it doesn't help: for tables of very few rows, about 4: it ran at 0.67-1.17x of following the list • for rows of 64 bytes, except a million in mixed order: it ranged from 0.44x to 2x • when a tenth of the rows is missing from the list: it gained little, 0.88-1.61x

### bevy-061 — Dispatch on the input length and decode fixed-size arrays
Lens: branching-fast-paths · Source: Bevy
Principle: A short text with a few legal lengths, such as a hex colour, is best matched by length first. Each case then handles a fixed number of characters without a general decoder or a buffer.
Why it is faster: With the length known, the loop can be unrolled and bounds checks vanish. Digits become values by simple range tests, and nothing is allocated.
Applies elsewhere: Web / backend: Parse CSS colours in a style engine. • Native / systems: Parse dates and identifiers of fixed length. • Audio / DSP / graphics: Parse note names of two or three characters. • Embedded: Parse fixed-length commands of a modem.
Watch out: Compare the length in the unit you index by, since bytes and characters differ. Test for bad digits before the result is used.
Seen in Bevy: 1cc663f290 2023-01-17 Matches the bytes of a hex colour by length and decodes a fixed-size array in a function that can also run at compile time, in place of a library call. The message reports 14 to 4 ns per colour.
Where it doesn't help: if the existing digit loop already works without building a new text: it was no faster, 6.1-8.72x against 6.8-9.2x; only digits from a table of 256 were, 14.8-19.2x

### bevy-063 — Hash dense ids with one multiplication that fills the bits the table reads
Lens: cpu-microopt · Source: Bevy · Also: Wasmtime
Principle: Ids handed out in sequence need little mixing. Multiply by a constant whose low half is 1: the low bits stay the id itself, and the high bits receive a well-mixed product. Check which bits the hash table reads.
Why it is faster: The bucket comes from the low bits, so neighbouring ids land in neighbouring buckets and share cache lines. Tables with tag bytes take the tag from the top bits. If those bits barely change, all tags match and each probe compares full keys.
Applies elsewhere: Web / backend: Key a map by sequential user ids without a strong hash. • Native / systems: Use a multiplicative hash for handles and test it on each word size. • Audio / DSP / graphics: Look up note ids in a small open-addressing table. • Embedded: Replace a CRC with one multiplication on a core that has a fast multiplier.
Watch out: Such a hash gives no protection against chosen keys. Multiples of a large power of two in the id still collide in the low bits. After changing the table library, check again which bits it uses. Repeat a 32-bit hash in the upper half of a 64-bit one if the table takes its tags from the top bits.
Seen in Bevy: a902ea6f85 2023-11-28 Reduces the entity hash to one 64-bit multiplication that keeps nearby ids together and changes the top 7 bits. • 827a9aef83 2026-12-08 Mixes high bits into the tag position on 32-bit targets. The message reports 1.4x for hits, 4.2x for misses and 1.8x for building a map on wasm32; 64-bit targets keep the same hash. • Also seen in Wasmtime (wasmtime-007): 9b997f9b8f 2026-12-04 A map in Cranelift gave 32-bit hashes, extended with zeros, to a table that takes its tags from the top 7 bits. The hash is now repeated in the upper half, and resizing uses the stored hash instead of computing it again.
Where it doesn't help: for lookups that often miss among dense ids, such as 50,000: see the path `table-of-ids-or-hashes`; the library hash ran 7.14-9.09x faster; folding high bits down before the multiply gave 1.66-2.27x over it • for keys that are multiples of a large power of two, such as 65,536: see the path `table-of-ids-or-hashes`; it ran at 0.06-0.44x of the library hash, folding high bits down at 2.08-5.7x

### bevy-064 — Compare wrapping stamps by age, with a rare sweep that caps the age
Lens: cpu-microopt · Source: Bevy
Principle: A 32-bit counter saves half the space of a 64-bit one but wraps. Compare ages relative to the current time with wrapping subtraction, and sweep all stamps now and then to clamp the very old ones.
Why it is faster: The sweep is needed so rarely that its cost vanishes, while every scan reads half the bytes. The comparison needs two subtractions and no special case for the wrap.
Applies elsewhere: Web / backend: Use 32-bit versions in a compact cache with a periodic clean-up. • Native / systems: Handle transaction ids that wrap, with a freeze of old rows. • Audio / DSP / graphics: Compare sample counters that wrap during a long session. • Embedded: Compare millisecond ticks across the wrap by subtraction.
Watch out: If the sweep is delayed too long, an old stamp looks new. Every place that stores a stamp must take part in the sweep, including saved "last run" values.
Seen in Bevy: 6121e5f933 2021-03-19 Replaces change flags by 32-bit ticks that each system compares with its own last run. • fca1c861d2 2022-05-09 Defines the constants: a scan every 518,400,000 ticks and a maximum age of the largest 32-bit value minus (twice this number, minus 1), so that all changes expire at the same age. • fced5fac27 2026-12-15 Drops one of the two clamps in the comparison because the other one is sufficient.
Where it doesn't help: when all elements changed, in a small table of about 4,096: it gained nothing, 0.92x at worst

### bevy-066 — Offer a version without the transform for identity callers
Lens: cpu-microopt · Source: Bevy · Also: OpenCV
Principle: If many callers pass the identity transform, add a function that leaves the transform out. What remains of the formula is often much shorter.
Why it is faster: Multiplying by ones and zeros costs as much as any other product, and a compiler cannot drop it when the matrix is a run-time value.
Applies elsewhere: Web / backend: Skip the locale layer for plain ASCII input. • Native / systems: Use memcpy if source and target format are equal. • Audio / DSP / graphics: Provide a unity-gain mix loop. • Embedded: Skip calibration when offset is 0 and gain is 1.
Watch out: Do not select the version by comparing the matrix in every call; the caller must know. Two versions have to be tested against each other when one of them changes. Keep the side effects of the step that is left out, such as rounding, clamping or a change of type.
Seen in Bevy: 80e17cce42 2025-12-08 Adds identity versions of the half-space and frustum tests. The message reports 16 to 20% for containment and 38 to 39% for intersection. • Also seen in OpenCV (opencv-032): 8a24d41b54 2025-03-03 Removing the lens distortion of points multiplied each point with an identity matrix and divided by the third coordinate, even if the caller gave neither a rotation nor a new camera matrix. Both lens models now skip this in that case. No times are given.

### bevy-067 — Transform one corner and add edge vectors for the other seven
Lens: cpu-microopt · Source: Bevy
Principle: A linear transform of a box corner is the transformed first corner plus a selection of three transformed edges. Compute these four vectors once and form the corners by additions.
Why it is faster: Eight matrix products become the cost of about two, plus a few additions.
Applies elsewhere: Web / backend: Transform the corners of a rotated rectangle for hit tests. • Native / systems: Evaluate a linear model on all corners of a range. • Audio / DSP / graphics: Compute gains at all corners of a parameter cell. • Embedded: Transform the work area of an arm.
Watch out: The additions are exact only up to float rounding, so corners differ in the last bits. The division by w must come after the additions. The products with zeros in the edge vectors can be left out: each edge is a scaled column of the matrix.
Seen in Bevy: 57e58ef997 2025-06-28 Projects node boxes for the occlusion test from edge vectors in clip space, following a published article.

### bevy-069 — Invert a rotation by transposing it
Lens: cpu-microopt · Source: Bevy
Principle: The inverse of a rotation matrix is its transpose. With a translation t, the inverse translation is −Rᵀt. If you built the matrix from known parts, build the inverse from the same parts.
Why it is faster: A general 4×4 inverse takes many products and a division by the determinant, and it loses precision.
Applies elsewhere: Web / backend: Compute a view matrix from a camera pose. • Native / systems: Undo an orthogonal feature transform by its transpose. • Audio / DSP / graphics: Undo an orthogonal mix matrix by its transpose. • Embedded: Convert between sensor and body frame.
Watch out: With scale the transpose is wrong; for uniform scale s divide by s². Accumulated rounding makes a rotation slightly non-orthogonal.
Seen in Bevy: 0202dd9d1c 2025-08-01 Replaces the inverse of the light rotation for shadow maps by the transpose. • 47db72890c 2025-08-05 Builds the inverse cascade transform from its parts instead of inverting numerically; the message names precision as the reason.
Where it doesn't help: for matrices whose rotation has drifted through rounding, by about 0.001: the inverse was off by 0.2, against 0.00001 with the general formula • if the general formula already uses the known last row: it tied, 0.98-1.19x

### bevy-070 — Build a basis around a unit vector without roots or branches
Lens: cpu-microopt · Source: Bevy · Also: Cycles
Principle: Two vectors perpendicular to a unit vector can be written directly with one division. Take the sign of z as a factor, so the denominator never comes near 0.
Why it is faster: The usual way chooses a helper axis, computes two cross products and normalises. The closed form has no case distinction and no normalisation.
Applies elsewhere: Web / backend: Orient decals along a surface normal. • Native / systems: Build a plane basis for projecting points. • Audio / DSP / graphics: Pan a source around an axis. • Embedded: Align a tool to a surface normal.
Watch out: The basis jumps where z changes its sign, so do not use it for smooth animation. Sender and receiver of values in this basis have to use the same function. The input must have length 1.
Seen in Bevy: 1ba9b40235 2025-07-20 Collects several copies of this construction in one function for CPU and shaders and fixes the handling of negative zero. • Also seen in Cycles (cycles-046): 9056d818a1 2023-05-19 Replaced the version with cross product and normalisation by this published formula (Duff et al., 2017). The commit has no message body and so no measurement.
Where it doesn't help: for very many directions, about a million, in a build with AVX-512, where the memory limits: 1.03x; in a plain build it kept 2.0x

### bevy-071 — Replace acos by a short formula when small errors are fine
Lens: cpu-microopt · Source: Bevy
Principle: For x ≥ 0 use acos(x) ≈ (π/2 − 0.156583·x)·√(1 − x), and π minus this for negative x.
Why it is faster: The exact function takes many instructions on hardware without a unit for it. This version has one multiply-add, one root and a selection.
Applies elsewhere: Web / backend: Speed up angle maths in fragment shaders. • Native / systems: Rank by angle where small errors do not matter. • Audio / DSP / graphics: Compute pan angles per sample. • Embedded: Compute angles on a controller without a trigonometric unit.
Watch out: The square root here is exact; with an approximate root as well, the error grows. Clamp x, since rounding may put it slightly over 1 and give NaN.
Seen in Bevy: af9c945f40 2023-06-18 Uses this formula in screen space ambient occlusion, together with an approximate square root on the bits of the float.
Where it doesn't help: when an error of 0.009 radian is too large: see the path `angle-from-a-cosine`; a fitted square with a root had an error of 0.000014; this was 1.63-1.87x faster in a base build but only 1.01-1.29x native • when the angle is only compared with a limit: see the path `angle-below-a-limit`; comparing cosines without any arc cosine ran 3.1-5.4x faster

### bevy-079 — Give the caller whole column slices instead of single records
Lens: simd · Source: Bevy
Principle: When data is stored in columns, let callers receive a slice per column and block. They run their own tight loop, and bookkeeping such as change stamps is done for the slice at once.
Why it is faster: A per-record interface builds a small object for each element and marks each write separately. With slices the inner loop has only arithmetic on contiguous arrays, which vectorises.
Applies elsewhere: Web / backend: Return columns from an analytics API and aggregate in typed arrays. • Native / systems: Offer a span-based visitor next to the row callback. • Audio / DSP / graphics: Process planar channels as slices. • Embedded: Fill a whole DMA buffer per call instead of per sample.
Watch out: Marking the whole slice as changed is a false report for loops that write a few rows, so offer a per-row path too. Build for the wider vector units, or select at run time, to see the full gain.
Seen in Bevy: b842bcb923 2026-02-03 Adds contiguous iteration that yields a slice per table. In the simple benchmark of the message the time is 4.88 instead of 5.58 µs by default, and 1.87 instead of 5.51 µs when built for AVX2. • 46a01dcbc9 2026-12-03 Marks only the touched row when such a slice is written by index. Before, each index marked the entire batch; the indexed benchmark went from 12.808 ms to 256.1 µs.
Where it doesn't help: if the loop over single records is already inlined, as for position plus velocity: it tied, 0.75-1.14x

### bevy-080 — Reset a column in bulk without per-element change tracking
Lens: simd · Source: Bevy
Principle: A pass that sets every element to its default before the real computation is no change that anyone should react to. Write the plain column and leave the stamps alone.
Why it is faster: Without the stamp write and the tracking object the loop is a fill of a byte array, which the compiler turns into a vectorised memset.
Applies elsewhere: Web / backend: Clear a typed array with fill and without setters. • Native / systems: Zero a bitmap with memset and skip the audit hook. • Audio / DSP / graphics: Clear the mix bus at the start of the block. • Embedded: Reset a table by DMA fill.
Watch out: If someone does watch the value, the change becomes invisible. Compare old and new state at the end of the computation if a correct change signal is needed.
Seen in Bevy: 24030d2a0c 2024-03-30 Resets the per-view visibility through an internal loop that bypasses change detection. The message reports 281 to 18.4 µs in many_cubes.

### bevy-081 — Move a record straight from its old slot to its new one
Lens: memory-layout · Source: Bevy
Principle: When a value of unknown type moves between two containers, give the removal routine the destination pointer. The bytes then go to their final place at once and the hole is filled in the same step. Source and destination must not overlap.
Why it is faster: Going through a scratch slot writes every byte twice and touches a third cache line. With the target known, one copy moves the value and one copy closes the gap, and the scratch allocation of each column disappears.
Applies elsewhere: Web / backend: Move a row between two in-memory partitions without building a temporary object. • Native / systems: Hand the caller's output slot to a type-erased pop. • Audio / DSP / graphics: Move a voice state from the active pool to the release pool in one copy. • Embedded: Take a message from a mailbox directly into the task's buffer.
Watch out: The caller must reserve the destination slot first, and must not run code that can fail between the copy and the length update, or the value exists twice.
Seen in Bevy: 9eb69282ef 2022-06-27 Adds a swap-remove that writes the removed component directly to a given pointer and uses it when an entity moves to another table. • 9f51651eac 2022-11-16 Removes the scratch allocation of each type-erased vector: a removed element is swapped with the last one in place and a pointer to the tail is returned.

### bevy-082 — Store length and capacity once for arrays that grow together
Lens: memory-layout · Source: Bevy
Principle: Columns of one table always have the same length. Keep one length and one capacity for the table and let each column be a bare pointer, so growth is decided once per row.
Why it is faster: With an independent vector per column, every added row repeats the same capacity test for each column. One shared test replaces N branches, and each column drops two redundant words.
Applies elsewhere: Web / backend: Keep a column-oriented result buffer with one row count. • Native / systems: Allocate all columns of a table from one growth decision. • Audio / DSP / graphics: Hold particle attributes as bare pointers under one count. • Embedded: Keep parallel ring buffers behind one head and one tail.
Watch out: If an allocation fails or panics half way, some columns have grown and others have not. Update the shared capacity last and decide what happens to the partial state. Allocators may round up differently, so do not take the capacity of one column as that of all.
Seen in Bevy: 9bda913e36 2024-09-16 Table columns lose their own length and capacity; the message explains that one check at table level saves N branches per allocation. • 0639b5cbf2 2025-10-06 Uses the same thin column types for resources and sparse sets.

### bevy-083 — Split metadata that is written alone from metadata that is seldom read
Lens: memory-layout · Source: Bevy
Principle: Two stamps stored side by side travel through the cache together. If most loops touch only one of them, give each its own array.
Why it is faster: A loop that writes only the "changed" stamp loads twice the bytes it needs when the "added" stamp sits next to it. A dense array of one stamp also becomes a plain fill that a compiler can vectorise.
Applies elsewhere: Web / backend: Separate "last seen" from "created at" when only the first is updated per request. • Native / systems: Split hot and cold header fields of a page table. • Audio / DSP / graphics: Keep the gain ramp away from preset data in a voice array. • Embedded: Place flags polled by an interrupt in their own array.
Watch out: Code that always needs both values now touches two cache lines and two pointers. Check the access pattern of the common loops before splitting.
Seen in Bevy: 55ca7fc88e 2022-11-21 Stores the "added" and "changed" ticks of a component in two vectors; the message says that this was confirmed to let dense for-each queries vectorise where possible.
Where it doesn't help: for a small changing record stored with a large body in files: see the path `stored-reply-that-is-checked-again`; a file of its own ran at 0.45-0.81x of writing both again; the record at the end of the file gave 1.00-1.92x • when all elements changed, or few did in a base build: it gained little or lost, 0.97-1.47x and from 0.77x

### bevy-084 — Keep the final address in the first table you must read anyway
Lens: memory-layout · Source: Bevy · Also: Vectorscan
Principle: If every lookup follows id to group to row to data, copy the end of that chain into the id table. Whoever moves a record updates the copy.
Why it is faster: Each hop is a dependent load that cannot start before the previous one ends. Storing table and row next to the group leaves two hops, the location and the data.
Applies elsewhere: Web / backend: Store the shard and offset in the session record rather than a tenant id that must be resolved. • Native / systems: Cache the physical block next to the logical id. • Audio / DSP / graphics: Keep the buffer pointer of a voice in the note table. • Embedded: Put the register address in the pin descriptor.
Watch out: Every move now has one more place to update, including the record that fills the gap of a removed one. Keep the update in one function.
Seen in Bevy: a5b1c46d5b 2023-01-02 Adds table id and table row to the entity location. The message counts four random fetches before and two after, and expects the entry to shrink from 24 to 20 bytes because the indices become 32-bit. • Also seen in Vectorscan (vectorscan-098): 8754cbbd24 2016-07-14 The table for anchored literals returns program offsets, which "removes the need to look up the program offset in a table". • 76f72b6ab4 2017-01-30 Uses program offsets as ids in the literal matchers.
Where it doesn't help: if the user of the id can store the row position itself: see the path `record-of-an-id`; a stored index gave 1.99-6.56x, the final address in the id table 1.50-2.05x

### bevy-090 — Write results into one list per class of consumer
Lens: memory-layout · Source: Bevy
Principle: If several consumers each scan a common result list and drop what is not theirs, sort at the source: append each element to the list of its class.
Why it is faster: Each consumer reads only elements it needs. The class test happens once per element instead of once per element and consumer.
Applies elsewhere: Web / backend: Route events to one topic per consumer group. • Native / systems: Keep separate free lists by object type. • Audio / DSP / graphics: Split active voices by engine type. • Embedded: Keep one queue per message type.
Watch out: An element that belongs to several classes must be added to each. Many nearly empty classes waste memory.
Seen in Bevy: 5caf085dac 2024-04-11 Divides the list of visible entities by class (2D meshes, 3D meshes, lights, UI), so that queueing code no longer examines irrelevant ones. The message reports many_foxes at 20.70 instead of 24.06 ms per frame.

### bevy-091 — Keep "was true last time" as a bit in the element
Lens: memory-layout · Source: Bevy
Principle: To find elements that were visible and no longer are, store two bits per element: now and before. At the start of a round shift "now" into "before".
Why it is faster: A hash set of last round's elements must be cleared, filled and searched, with random accesses. Two bits in the element are updated in one linear pass.
Applies elsewhere: Web / backend: Keep a "present in last sync" bit in the row. • Native / systems: Use an accessed bit and an old bit for page ageing. • Audio / DSP / graphics: Detect released keys from two bit masks. • Embedded: Debounce buttons with the last state as a bit.
Watch out: The linear pass touches all elements, so for a few visible elements among millions the set is faster.
Seen in Bevy: e4eb916464 2026-01-01 Replaces a set of previously visible entities by a bit in the visibility component.
Where it doesn't help: when few of the items are visible, about 1%: see the path `what-came-and-what-left`; two hash sets ran 2.04-8.33x faster; a set in chunks gave 2.6-30x over those

### bevy-093 — Do not store parts of a matrix that are always the same
Lens: memory-layout · Source: Bevy
Principle: The last row of an affine 4×4 matrix is always 0 0 0 1. Store the other three rows as three 4-vectors, and a normal matrix as nine numbers. Rebuild the rest in the reader.
Why it is faster: A quarter of the data disappears from memory, bus and cache. Stored by rows, a point transform needs just three dot products.
Applies elsewhere: Web / backend: Send 12 numbers per instance to WebGL. • Native / systems: Store covariance matrices as a triangle. • Audio / DSP / graphics: Store linear-phase filters as half of their coefficients. • Embedded: Store calibration matrices as 3×4.
Watch out: Projection matrices have a different last row. Uniform buffers align a 3-vector to 16 bytes, so columns of three numbers save nothing; use rows of four.
Seen in Bevy: 0a11af9375 2023-08-15 Stores two transforms as 3×4 and the normal matrix as 3×3, which shrinks the per-mesh record from 208 to 144 bytes. The message reports about 14% less frame time. • 4fdea02087 2023-09-02 Sends an affine transform, colour and texture rectangle per sprite instance instead of four vertices.
Where it doesn't help: for about 1,000 matrices, which fit in cache: it tied with keeping all 16 numbers and leaving the last row unused, 1.34-1.43x against 1.33-1.43x

### bevy-098 — Store unit vectors as two small numbers with the octahedral map
Lens: memory-layout · Source: Bevy · Also: Cycles
Principle: Project the unit vector onto an octahedron, unfold it to a square and store the two coordinates with 12 or 16 bits each. Spare bits can hold flags.
Why it is faster: Three floats take 12 bytes, this form 3 or 4. The error is spread almost evenly over the sphere, and decoding needs only a few operations and one normalisation.
Applies elsewhere: Web / backend: Shrink normals in downloaded meshes. • Native / systems: Store directions in telemetry in 4 bytes. • Audio / DSP / graphics: Store source directions of an ambisonic scene. • Embedded: Send an orientation axis over a slow bus.
Watch out: An error of the encoding shows in sharp reflections; 12 bits may not be enough there. Interpolate after decoding, never between encoded values.
Seen in Bevy: a15d152635 2023-10-12 Packs normals with 12 bits per coordinate and 8 flag bits into 32 bits for deferred rendering. • 7517c61ecd 2026-06-02 Offers compressed vertex data as an option, with normals and tangents stored this way in 16 bits per coordinate. • Also seen in Cycles (cycles-070): 2c62c712e5 2026-02-02 Vertex normals are stored in 32 bits with this mapping, and three of them are decoded together with vector instructions on the CPU. The message names less memory as the aim and says that the overall effect on speed seems minimal.
Where it doesn't help: when the vectors are packed or read often on a processor and memory is no problem: plain floats were read 5.56-11.1x faster, even with 4 million vectors; the gain is 4 instead of 12 bytes

### bevy-099 — Pack three non-negative values with a common exponent
Lens: memory-layout · Source: Bevy
Principle: Take the exponent of the largest of three values and store all of them as 9-bit fractions of that power of two. With the 5-bit exponent this fits into 32 bits.
Why it is faster: Colours with a large brightness range need 12 bytes as floats. The eye does not notice small errors in components that are far weaker than the largest one.
Applies elsewhere: Web / backend: Store HDR light maps for WebGL in 32 bits. • Native / systems: Store related measurements with one exponent. • Audio / DSP / graphics: Use block floating point for spectra. • Embedded: Store three sensor axes with one range.
Watch out: Negative values are lost. Adding packed values is impossible, and blending needs hardware support for the format.
Seen in Bevy: a15d152635 2023-10-12 Adds this format to the shader library for the emissive colour in the deferred buffer. • 2e730b0762 2025-07-21 Stores the radiance of presampled lights in it.
Where it doesn't help: when the values are packed or read often on a processor and memory is no problem: plain floats were read 2.5-9.09x faster, even with 4 million colours; the gain is 4 instead of 12 bytes

### bevy-100 — Merge equal records and refer to them by index
Lens: memory-layout · Source: Bevy · Also: Cycles
Principle: Hash the bytes of each record. The first occurrence goes into the output list, and every later equal one only adds the index of the first.
Why it is faster: Generated meshes repeat each corner for every triangle around it. An index is much smaller than a vertex with position, normal and coordinates, so the data shrinks.
Applies elsewhere: Web / backend: Send repeated styles once and refer to them by number. • Native / systems: Dictionary-encode repeated values of a column. • Audio / DSP / graphics: Store identical sample blocks once. • Embedded: Share identical glyph bitmaps in flash.
Watch out: Records that differ only in rounding, or in the sign of zero, stay separate when bytes are compared. If hardly any records repeat, the index list makes the data larger.
Seen in Bevy: b86b99cd68 2026-02-04 Adds a mesh operation that hashes and compares all attribute bytes of a vertex, keeps the first of equal ones and creates the index list. The message presents it for meshes generated by programs, where start-up time may matter less than the amount of data. • Also seen in Cycles (cycles-071): 2d056188b9 2021-02-23 Hair curves store the start index and the shader number of each curve only once if their structure stays constant over time. • af8956f288 2021-03-24 The cache for animation files stores data apart from the time information and reuses the last entry when the keys of the file library are equal. The message says this can reduce memory drastically, at the cost of more processing where the topology may change.
Where it doesn't help: when nearly all records differ: the data grew by 6%, and plain storing ran 6.67-25x faster than the hash map • if equal records mostly lie side by side in large areas: see the path `equal-records-stored-once`; comparing with only the left and upper neighbour ran 1.76-8.0x faster and stored as little

### bevy-102 — Keep messages for two rounds by swapping two buffers
Lens: allocation · Source: Bevy
Principle: If each reader looks at least once per round, a message may be dropped after two rounds. Write into one buffer, and at the end of a round swap the pair and clear the older one without freeing it.
Why it is faster: No message is copied or tracked individually. Clearing keeps the capacity, so after a few rounds no memory is allocated.
Applies elsewhere: Web / backend: Rotate two maps for a cache with coarse expiry. • Native / systems: Recycle memory with two epochs. • Audio / DSP / graphics: Pass control events between threads with a front and a back list. • Embedded: Alternate two receive buffers between interrupt and main loop.
Watch out: A reader that skips more than one round loses messages. The buffers keep the size of the largest burst.
Seen in Bevy: 29d4faa077 2021-09-22 Clears the event buffers instead of replacing them by new vectors at each update. • ae9775c83b 2024-04-13 Updates by swapping the two vectors and clearing one. • 9481a2c8a7 2023-02-03 Lets a reader skip all pending events by setting its cursor, without iterating.

### bevy-104 — Place many objects in a few large buffers
Lens: allocation · Source: Bevy
Principle: Give each object a range in a shared buffer and keep the buffer bound. Objects over a limit get a buffer of their own. Start small and grow by a factor.
Why it is faster: Switching buffers costs validation and synchronisation, and it prevents merging draws. With a shared buffer the only difference between two objects is an offset.
Applies elsewhere: Web / backend: Use one vertex buffer for all sprites. • Native / systems: Store many small values in one file with offsets. • Audio / DSP / graphics: Keep all wavetables in one array. • Embedded: Keep all fonts in one flash region with an index.
Watch out: Freed ranges fragment the buffer; cap the slab size. All objects in a slab need a compatible element layout and alignment.
Seen in Bevy: bc34216929 2024-07-16 Packs vertex and index arrays into growable slabs with an offset allocator and gives large meshes a slab of their own. For the scene in the message, frame time drops from 8.74 to 5.53 ms.
Where it doesn't help: when objects are drawn in any order from many buffers: almost no buffer change was saved, 19,830 of 20,000 left with buffers of 1 MB; draw buffer by buffer or use one large buffer

### bevy-105 — Hand out offsets from the full range and grow only the storage
Lens: allocation · Source: Bevy
Principle: Let the allocator work on the maximum size from the start, and enlarge the real buffer when an offset lies beyond its end. Growth is then a plain copy of the used part.
Why it is faster: Offsets never change, so nobody has to be told about growth. Nothing is inserted again. If several requests grow the buffer in one round, one copy is enough.
Applies elsewhere: Web / backend: Reserve a large virtual range for a WebAssembly heap. • Native / systems: Reserve address space and commit pages on demand. • Audio / DSP / graphics: Keep handles to samples valid while a pool grows. • Embedded: Assign fixed logical addresses and add memory banks later.
Watch out: It works only if the allocator prefers low offsets; otherwise the first request may demand the full size. The buffer itself still changes, so references to the old one must be renewed.
Seen in Bevy: ce433955e6 2025-02-11 Lets the offset allocator manage the full 512 MiB of a mesh slab, while the buffer behind it grows from 1 MiB as needed. The message presents this as the way to keep the offsets of retained data valid.
Where it doesn't help: if the offsets may change: placing everything again ran 1.39-1.64x faster, since the copy includes the gaps, even with four records for each object that were corrected at each growth

### bevy-107 — Bind a tiny placeholder while a feature is unused
Lens: allocation · Source: Bevy
Principle: If a program requires a resource even when a feature is off, allocate it in the smallest legal size. Allocate the real size when the first user appears.
Why it is faster: The interface stays the same and needs no second program variant. The memory for the full size is not occupied.
Applies elsewhere: Web / backend: Use a 1×1 texture until an image has loaded. • Native / systems: Start tables with one shared empty segment. • Audio / DSP / graphics: Use a one-sample delay line while the effect is off. • Embedded: Bind a dummy buffer to an unused DMA channel.
Watch out: The first use then pays for the allocation in the middle of operation. Code that derives scale factors from the size must handle the placeholder.
Seen in Bevy: d126db0d30 2026-09-20 Allocates 1×1 shadow maps while no light casts shadows; the message puts the full default sizes at 24 MB and 16 MB.

### bevy-110 — Share one list as a stack between all levels of a recursion
Lens: allocation · Source: Bevy
Principle: Instead of a new temporary list per call, append this level's entries to one shared list, remember where they start, and cut the list back at the end.
Why it is faster: After the first run the list has its full capacity and no level allocates. The entries of all active levels lie next to each other.
Applies elsewhere: Web / backend: Collect sorted children during a tree walk. • Native / systems: Hold candidate moves of all depths of a search in one array. • Audio / DSP / graphics: Hold temporary voices of nested groups in one array. • Embedded: Replace per-level buffers in a recursive parser by one fixed array.
Watch out: Do not hold references into the list across the recursive call. Cut the list back on every exit, also on an early one.
Seen in Bevy: 793c91c2c8 2026-09-08 Uses one vector as such a stack when the drawing order of UI nodes is computed, in place of a pool of vectors. • 535250c088 2024-03-12 The earlier step: takes the buffers of each nesting level from a pool that lives as long as the system.
Where it doesn't help: for large families that are sorted, about 200 children each: it gained only 1.07-1.89x, because sorting dominates • for flattening small nested lists whose size can be counted first: see the path `nested-lists-into-one-list`; writing into one output of the final size gave 4.13-16.6x for 30 numbers, the shared list 1.28-5.46x • for a graph whose lists of children already exist: see the path `depth-first-order-of-a-graph`; keeping only the position in each list gave 1.00-4.83x and a small stack, copying the children to one list 0.82-3.57x

### bevy-113 — Let nested constructors write into the memory of the outer object
Lens: allocation · Source: Bevy
Principle: When objects are built generically from a type description, pass a destination address down. Allocate once for the outermost object, and let each inner constructor write its fields at the right offset.
Why it is faster: Returning every part in its own box costs an allocation, a copy and a release per field and per level. With a destination there is one allocation and each value is written once.
Applies elsewhere: Web / backend: Decode nested records directly into one typed array. • Native / systems: Decode a row into the page buffer without temporary tuples. • Audio / DSP / graphics: Build an effect chain state in one block of memory. • Embedded: Decode nested protocol fields into the static message structure.
Watch out: If a constructor fails halfway, only the fields written so far may be destroyed. The destination must have the size and alignment of the type and must not count as valid before the end.
Seen in Bevy: a190269f2e 2026-11-18 Adds a function that initialises a structure at a given pointer, and makes the allocating version a wrapper that allocates once and calls it. • 152f242561 2026-12-04 Does the same for enum variants. The message names the case of an enum that is boxed only to be moved into another structure and freed.
Where it doesn't help: if the description stays the same for many values: flattening it once to a list of field offsets ran 1.24-2.1x faster

### bevy-115 — Let the worker that finishes a job run the scheduler
Lens: concurrency · Source: Bevy
Principle: Do not wake a coordinator thread for each finished job. The worker pushes the result to a queue and tries to take the scheduler lock. If another worker holds it, that worker will see the entry, because it checks the queue again after unlocking.
Why it is faster: Waking a thread costs a context switch before the next job can start. The finishing worker is already running and its cache holds the scheduler state.
Applies elsewhere: Web / backend: Let the request that completes a batch start the next one. • Native / systems: Use a combining lock for a shared data structure. • Audio / DSP / graphics: Have the last finished voice group start the mix-down. • Embedded: Let the interrupt that ends a transfer queue the next one.
Watch out: Checking the queue before releasing the lock loses jobs: a push can fall between the check and the unlock. The scheduler code now runs on any thread and must not depend on thread-local state.
Seen in Bevy: c4caebb528 2024-02-25 Runs the schedule executor at the end of each system task under a try-lock, instead of in a task of its own. The author writes that the effect was not measured.
Where it doesn't help: for jobs of 2 microseconds and more: it gained nothing, 0.94-1.09x • for tiny jobs whose conflicts are known in advance: see the path `jobs-with-conflicts-in-threads`; an order fixed beforehand gave 1.90-2.9x with jobs of 0.2 microseconds, this 1.15-2.6x

### bevy-120 — Share inner tree nodes through a queue and sweep the leaves flat
Lens: concurrency · Source: Bevy · Also: uv
Principle: Workers take chunks of nodes from a queue and put the children that have children themselves back. Leaves are skipped and handled at the end in one flat parallel pass over leaf storage.
Why it is faster: A task per tree is unbalanced if one tree is large. With a shared queue, any worker can continue any branch. Leaves are usually the majority, and a flat pass visits them in storage order.
Applies elsewhere: Web / backend: Crawl a site with one shared frontier queue. • Native / systems: Copy a directory tree: directories through a queue, files in bulk. • Audio / DSP / graphics: Evaluate a scene graph with a shared work list and flat leaf arrays. • Embedded: Split a large tree into slices a cooperative scheduler can share.
Watch out: Finding the end needs a count of nodes in flight: an empty queue does not mean that nobody will push. Push chunks, since single nodes make the queue the bottleneck.
Seen in Bevy: eaeba0866d 2022-11-21 Propagates transforms in parallel, one task per root, and updates entities without a hierarchy in a flat loop. • dba1f7a7b6 2025-02-23 Shares inner nodes between workers through channels and computes the leaves in a second, wide pass; the message states 3 to 10x. The separate leaf pass was dropped by a later change. • Also seen in uv (uv-087): 6de869cc88 2025-12-11 The command that prints the size of the cache walks it with several threads, by default one per available processor. The message shows 1.059 s before and 413.8 ms after, while user CPU time rose from 0.171 to 5.789 s; the new program was a debug build.
Where it doesn't help: for long chains and for many equal trees: one task for each tree ran 1.05-2.94x faster • if the tree can be stored level by level: see the path `one-large-tree-on-threads`; splitting each stored level between the threads gave 1.21-3.7x, the queue 0.34-2.21x

### bevy-124 — Read shared state once before the loop
Lens: concurrency · Source: Bevy
Principle: If a helper reads an atomic counter and validates its state on each call, split it: do both once before the loop and pass the value to an unchecked inner function.
Why it is faster: An atomic read-modify-write keeps the cache line exclusive and costs many cycles. Within the loop the value would not change in a useful way.
Applies elsewhere: Web / backend: Read a layout property once before the loop. • Native / systems: Load the configuration pointer once per request. • Audio / DSP / graphics: Read parameters once per block. • Embedded: Read a volatile register once and keep a copy.
Watch out: It is wrong if the loop itself changes the state or if distinct values are needed. A long loop may work with an old value.
Seen in Bevy: 88b353c4b1 2023-01-18 Moves the update of cached archetypes before the draw loop and reads the change tick instead of incrementing it per draw; the message reports 340.39 to 333.32 µs, about 2%.

### bevy-127 — Work out job conflicts once and test one bit set at run time
Lens: scheduling · Source: Bevy
Principle: If the resources a job may touch are known in advance, compare all pairs when the schedule is built and store a conflict bit set per job. At run time a job may start if this set and the set of running jobs do not intersect.
Why it is faster: Comparing resource sets for each start is slow and must be repeated whenever a job ends. The intersection of two small bit sets takes a few word operations, and nothing has to be updated per resource.
Applies elsewhere: Web / backend: Precompute which batch jobs may overlap. • Native / systems: Build a conflict matrix for transactions with declared tables. • Audio / DSP / graphics: Decide at graph build time which nodes can run in parallel. • Embedded: Derive which tasks share a bus and check one mask.
Watch out: Static conflicts are coarser: two jobs that touch the same kind of data but never the same items can no longer overlap. The matrix grows with the square of the number of jobs. Measured for this catalogue on a Ryzen 9 7900X: with 4,000 kinds of data and few used by each job, comparing bit sets ran at 0.28-0.58x of comparing the short lists.
Seen in Bevy: 55bb59b844 2025-05-05 Computes the conflicts between systems, and between conditions and systems, when the executor is initialised, and only performs bit tests while it runs.
Where it doesn't help: for jobs of 2 microseconds and more: it gained nothing, 0.98-1.10x

### bevy-128 — Merge barriers that have the same depth in the job graph
Lens: scheduling · Source: Bevy · Also: Mesa, ggml Vulkan
Principle: If some edges of a job graph need a barrier, give each job a depth equal to the largest number of barriers on any path to it. All edges between the same pair of depths can share one barrier.
Why it is faster: Each barrier runs alone and stops parallel work. The number of barriers falls from the number of edges that need one to the length of the longest chain.
Applies elsewhere: Web / backend: Group cache invalidations of a build graph into stages. • Native / systems: Merge memory barriers of a render graph by level. • Audio / DSP / graphics: Synchronise parallel audio branches once per stage. • Embedded: Combine bus turnarounds of a transfer list.
Watch out: Merging moves a barrier later for some jobs, or makes an unrelated job wait. Edges that do not need the effect should be able to say so. The jobs themselves are sorted, so chains listed one after another run side by side; write after read and write after write count as edges.
Seen in Bevy: 6b84ba97a3 2023-12-14 Inserts points that apply deferred commands automatically and shares them between systems at the same number of sync points from the start. • 7f14581495 2025-02-24 Reuses sync points that were added by hand for the same distance. • Also seen in Mesa (mesa-166): 8cd61d1248 2021-03-19 radeonsi gathers all metadata clears of a call and executes them together. The message describes 16 synchronised clears for 8 render targets, of whose waits 15 were useless. • 9913e040d9 2026-11-04 RADV executes the fast clears of all ranges first and then the slow ones of the rest, so that waiting is needed only between the two groups. • Also seen in ggml Vulkan (ggmlvk-041): e68aa10d8f 2025-09-08 Sorts the nodes of a graph greedily into groups that do not depend on each other, looking up to 20 nodes ahead and keeping patterns together that can be fused. At first only for graphs with few rows. • eec1e33a9e 2025-11-26 Removes that restriction, so that prompt processing uses the reordering as well. The deleted comment had said that reordering slowed large batches down, probably through cache contention; the commit gives neither an explanation nor figures. • 6eb7081860 2025-12-21 Keeps chains of additions together, because the reordering had pulled them apart and prevented their fusion. • b387ddfd84 2026-08-28 Fixes missing dependencies between two views of the same memory; the reordered graph had silently produced wrong tokens.
Where it doesn't help: on a graphics processor, if independent jobs of 1 MB already stand side by side in the list: use `ggmlvk-056` (Put a barrier only where memory ranges really collide); barriers only on real overlap keep the order and ran level, sorting by depth 1.01x faster

### bevy-130 — Check for your own result before you help with other work
Lens: scheduling · Source: Bevy
Principle: A thread that waits for its tasks can execute other queued tasks in the meantime. Test on each turn first whether the own tasks are done, and take foreign work only if they are not.
Why it is faster: A foreign task may be long and cannot be interrupted. Picking one up after the own work has finished delays the caller by the length of that task.
Applies elsewhere: Web / backend: Await the own response before draining a shared job queue. • Native / systems: Check the join counter before stealing. • Audio / DSP / graphics: Do not pick up background analysis while the callback only waits for its voices. • Embedded: Test the completion flag before running idle work.
Watch out: This does not limit a foreign task that started just before the own ones finished. For hard deadlines, wait only on tasks of the same group.
Seen in Bevy: 831ecf030c 2025-02-25 Swaps the order in the wait loop of a task scope so that completion is polled first. The message describes render tasks that ran inside the main schedule and more than doubled the time of one system.
Where it doesn't help: when the foreign tasks in the queue are long: it shortened the wait by at most 9% in a model; taking only the thread's own tasks waited up to 224 times shorter

### bevy-135 — Compile in the background and skip users until it is ready
Lens: scheduling · Source: Bevy
Principle: Put the state "being created" into the cache. The first request starts a background task; users get nothing until it is done and leave out their work for this round.
Why it is faster: A slow compilation no longer stops the loop. Several can run at the same time on other cores.
Applies elsewhere: Web / backend: Compile shaders with the parallel compile extension. • Native / systems: Build an index online while queries use the old plan. • Audio / DSP / graphics: Compute an impulse response in the background and swap it in. • Embedded: Prepare a display screen while the old one is shown.
Watch out: Objects appear late. Steps without which the frame is useless need a blocking path. An error has to be stored too, or the task starts again in each round.
Seen in Bevy: 9f7e61b819 2024-02-05 Compiles render pipelines in tasks on a pool for background work; nodes return early while their pipeline is not ready. For the final copy to the screen the code waits on purpose.
Where it doesn't help: when an item may not be missing while its program is compiled: see the path `slow-work-beside-a-loop`; it left out 3,921 item-rounds in a model; drawing with a general program meanwhile left out none, with a longest round of 11 instead of 8 ms

### bevy-139 — Carry a mode flag per item instead of switching state
Lens: gpu-rendering · Source: Bevy
Principle: If items that need no texture stand between textured ones, leave the texture bound. A flag in the item tells the program to ignore it.
Why it is faster: A batch ends only when a really different texture appears. A test in the shader is far cheaper than a new draw call.
Applies elsewhere: Web / backend: Use one uniform flag in a canvas shader for plain shapes. • Native / systems: Send mixed records in one message with a type field. • Audio / DSP / graphics: Run bypassed voices with gain 1 in the same loop. • Embedded: Combine command types in one frame with a tag byte.
Watch out: The texture is still sampled if the shader does not branch, and derivatives must be valid in the branch. Each flag makes the shader longer for all pixels.
Seen in Bevy: c39e02cefb 2023-06-22 Adds a mode to the UI vertices, so that plain quads join the batch of a textured one.
Where it doesn't help: when the items use several pictures in any order: see the path `draws-broken-by-a-mode`; it left 50,103 draw calls with 4 pictures; binding 8 pictures at once left 1

### bevy-141 — Upload only changed elements and scatter them on the device
Lens: gpu-rendering · Source: Bevy
Principle: Pack changed elements tightly into a small staging buffer with a list of their target positions. A short compute pass writes them to their places in the big buffer.
Why it is faster: Bus traffic follows the number of changes, not the size of the buffer. One dispatch replaces many small copies.
Applies elsewhere: Web / backend: Send changed cells with their positions to a worker. • Native / systems: Replicate changed pages with their numbers. • Audio / DSP / graphics: Send only moved parameters with their ids to the audio thread. • Embedded: Send changed pixels with addresses to a display.
Watch out: The full buffer must be uploaded first and after each growth. Positions must be unique within a pass, or the result depends on thread order. With many changes a full copy is cheaper.
Seen in Bevy: c84564a8dc 2026-03-15 Adds sparse buffers that scatter changed elements with a compute shader if few have changed. The message reports 12.4 to 0.876 ms for a million cubes. • 38d9988cc1 2026-07-21 Puts the scatter work into the normal command stream, because a submit of its own cost more than it gained.
Where it doesn't help: when everything changes: it sent 63% more than the whole table, because each entry carries its place • for only a few changed blocks, about 3: see the path `uploads-of-changed-blocks`; it took 23 microseconds in a model, one call for each block 4.6 and one packed buffer 1.6

### bevy-144 — Draw what was visible last time first, then test the rest against it
Lens: gpu-rendering · Source: Bevy
Principle: Test all objects against the depth pyramid of the last frame and draw the survivors. Build a new pyramid from them and test only the rejected objects against it; draw those that pass.
Why it is faster: Objects visible in the last frame are nearly always good occluders for this one, and no occluder has to be chosen by hand. The second test corrects wrong rejections, so nothing is missing.
Applies elsewhere: Web / backend: Render last visible rows first, then check others. • Native / systems: Probe the partition that matched last time first. • Audio / DSP / graphics: Process the last loudest voices first and use them as masking threshold. • Embedded: Check the sensors that fired last first.
Watch out: The test must be conservative: use the farthest depth in a region and the nearest point of the object. After a camera cut the first pass draws too much or too little, and the second pass has to do the work.
Seen in Bevy: dda97880c4 2025-01-26 Adds this two-phase scheme as an experimental option for standard meshes; rejected instances go to a queue for the late pass.
Where it doesn't help: on a single processor thread: drawing every box ran 1.96-14.3x faster than building and testing the pyramids • after sudden camera jumps: it drew 142 of 362 boxes; the largest tenth as occluders with one test drew 101

### bevy-145 — Count the work groups while filling the queue
Lens: gpu-rendering · Source: Bevy
Principle: If a later stage works in groups of 64, raise its group count whenever a claimed queue position is a multiple of 64. At the end the count equals the rounded-up quotient.
Why it is faster: No extra pass is needed that divides the final length. The next stage can be started directly with an argument buffer.
Applies elsewhere: Web / backend: Start a worker for every nth queued item. • Native / systems: Allocate a new page when a slot index starts one. • Audio / DSP / graphics: Request a new block when the write position crosses its start. • Embedded: Trigger DMA at each full half of a buffer.
Watch out: The last group is partly filled, so the consumer has to compare its index with the item count. Queue overflow must be handled separately.
Seen in Bevy: dda97880c4 2025-01-26 Raises the dispatch size of the late pass for every 64th queued item; the shader skips threads past the real item count. • 57e58ef997 2025-06-28 Does so for the queues of the hierarchy traversal with 16 nodes per group.
Where it doesn't help: when many threads fill the queue at once: the filling took equally long; claiming 64 places at a time ran 1.92-114x faster

### bevy-147 — Compute a prefix sum in blocks: local scan, block scan, fan out
Lens: gpu-rendering · Source: Bevy · Also: Cycles, ggml Vulkan
Principle: Scan each block on its own, scan the block totals, and add the total of all earlier blocks to every element. All three steps are parallel.
Why it is faster: A running sum looks sequential but needs only two levels for blocks of 256 and up to 65,536 elements. This makes compact allocation possible on the device.
Applies elsewhere: Web / backend: Compute text offsets in parallel workers. • Native / systems: Compute output positions of a parallel filter. • Audio / DSP / graphics: Pack variable-length frames of many channels. • Embedded: Split a long running sum over two cores.
Watch out: The data is read and written twice, so on one core the plain loop is faster. Watch for overflow of the sum with large counts. On a graphics processor add up the blocks first and scan last, so that each output is written once: 1.53-1.55x on an RX 6800 XT; up to some thousand blocks each group can add the totals before it, without a pass for them: 1.78-2.03x together.
Seen in Bevy: e50bf096d9 2026-07-06 Allocates output ranges for all meshes with three such shaders and blocks of 256, instead of a loop on the CPU. • 3f14e34860 2025-08-09 Finds the active cells of a cache with this scheme in blocks of 1,024. • Also seen in Cycles (cycles-077): 32ed93b011 2026-09-16 Replaced a prefix sum that ran in a single thread of the launched block, on devices other than Metal: each thread first sums its own part of the counters, the part sums are then added up to give each part its start value, and each thread finally does the prefix sum of its part. The message says it removes the slowdown seen when the following commit raises the number of states. • Also seen in ggml Vulkan (ggmlvk-009): 18ddaea2ae 2026-01-02 Adds the two-pass form for a small number of long rows and keeps the form with one workgroup per row for the rest. That one now handles several elements per thread. The message gives no figures.
Where it doesn't help: for short lists, about 4,096 counts: one loop on one thread ran 1.04-4.17x faster • for very long lists, about 16 million counts, where memory limits: see the path `running-sum-on-threads`; it tied at 0.78-1.01x; an extra pass only for parts that ran early gave 1.03-1.45x

### bevy-149 — Resolve depth and identity with a single atomic maximum
Lens: gpu-rendering · Source: Bevy · Also: OpenCV
Principle: Put the depth in the upper 32 bits and the id in the lower 32 bits of a word. An atomic maximum per pixel then keeps the nearest surface together with its id.
Why it is faster: Two separate values would need a lock or a retry loop to stay consistent. One atomic operation does the comparison and the write.
Applies elsewhere: Web / backend: Keep the newest value with a time stamp in the high bits. • Native / systems: Track the maximum and its row id in one word. • Audio / DSP / graphics: Store peak level and channel in one atomic. • Embedded: Keep the highest priority and task id in one register.
Watch out: It needs 64-bit atomics on the device, or fewer bits for both parts. Negative floats do not sort by their bits. Equal depths are decided by the id.
Seen in Bevy: 6cc96f4c1f 2024-08-26 Uses a 64-bit buffer with depth in the high half and cluster and triangle id in the low half for the compute rasteriser of meshlets. • Also seen in OpenCV (opencv-131): ab0def4854 2026-04-18 Added a kernel that does a nearest neighbor search with cross-check in one pass, with a 64-bit atomic minimum over distance bits and query index. On an RTX 5060 Ti the message gives 1.65 to 1.97 times the speed of the two-pass GPU version and 3.49 to 7.33 times that of the CPU. Devices without 64-bit atomics use the two passes.
Where it doesn't help: when many points hit each pixel, about 200: see the path `nearest-surface-for-each-pixel`; reading the pixel before the atomic maximum gave 4.4-110x over a lock, the maximum alone 1.80-11.6x • with few points a pixel, about 8: in some cases a lock for each 16 pixels ran 1.33x faster

### bevy-153 — Draw random samples once into tiles and let neighbours share a tile
Lens: gpu-rendering · Source: Bevy
Principle: Before the main pass, choose for example 128 tiles of 1,024 random lights and store all their data packed. Each block of pixels picks one tile and draws its samples only from it.
Why it is faster: Random picks from a large list miss the cache on each access. Within a tile all pixels of a block read the same small region.
Applies elsewhere: Web / backend: Preselect a pool of random recommendations per time slice. • Native / systems: Sample training rows from shuffled blocks. • Audio / DSP / graphics: Prepare a table of grains and draw from it. • Embedded: Fill a noise table and read at random offsets.
Watch out: Neighbouring pixels become correlated, which shows as blocks unless later stages mix them. Tiles must be drawn anew each frame.
Seen in Bevy: 2e730b0762 2025-07-21 Adds light tiles from a published paper to the experimental ray-traced lighting: 128 blocks with 1,024 samples; each group of pixels uses one block for its 32 initial samples.
Where it doesn't help: for short lists, about 1,000 records: picking from the whole list ran 1.03-1.33x faster • when neighbouring pixels are averaged afterwards: shared tiles needed about twice the picks for equal noise, which uses up much of the 3.2-5.2x gain at 4 million records

### bevy-158 — Read slow system statistics on a background task
Lens: observability · Source: Bevy
Principle: If a measurement needs slow system calls, start it as a background task and publish the last finished value. The main loop only picks results up.
Why it is faster: The loop no longer waits for the operating system. A statistic that is a few rounds old is as useful as a new one.
Applies elsewhere: Web / backend: Refresh quota data in the background and serve the cached value. • Native / systems: Sample /proc in one thread for all consumers. • Audio / DSP / graphics: Read CPU load outside the audio callback. • Embedded: Start a slow sensor conversion and read it in a later cycle.
Watch out: Do not start a second reading while one is running. Show the age of the value if someone could mistake it for a current one.
Seen in Bevy: f187d9c5fc 2024-06-10 Reads CPU and memory statistics in separate tasks, because reading them had slowed the update loop severely. • 3507b21dce 2023-06-05 Collects measurements in a deferred buffer so that systems that write diagnostics can run in parallel.

### bevy-162 — Age the allocator before a benchmark
Lens: observability · Source: Bevy
Principle: A fresh program hands out slots in ascending order, which is the best case for caches. Before measuring, allocate the expected number of slots and free them in a random but repeatable order.
Why it is faster: In a running program the free list is mixed. A benchmark on a fresh one hides cache misses and does not exercise the reuse path at all.
Applies elsewhere: Web / backend: Measure a list view after many inserts and removals. • Native / systems: Measure an index after random deletes, not after a bulk load. • Audio / DSP / graphics: Measure voice allocation after a long session of notes. • Embedded: Measure a heap after hours of simulated use.
Watch out: Numbers from before and after such a change of the benchmark cannot be compared. Keep the fresh variant as well if the start of the program matters.
Seen in Bevy: cf8f9beea7 2026-01-22 Adds a builder for benchmark worlds that allocates the expected entities and frees them in a random, deterministic order. It also uses the highest index once so that the location table has its full size. The message calls the linear order unrealistic and extremely cache friendly.

### bevy-163 — Measure at powers of ten instead of many close sizes
Lens: observability · Source: Bevy
Principle: A suite that checks for regressions needs three or four sizes per case, spread by a constant factor. Leave dense series of sizes for the study of one function.
Why it is faster: Neighbouring sizes behave almost alike and add time but no information. A suite that takes less time is run more often.
Applies elsewhere: Web / backend: Test a page with ten, a hundred and a thousand rows. • Native / systems: Test a query with row counts that grow tenfold. • Audio / DSP / graphics: Test buffer sizes 32, 256 and 2,048. • Embedded: Test message sizes of 1, 10 and 100 bytes.
Watch out: Steps in the cost, for example where data leaves a cache level or a list grows, can fall between the sizes. Add a size on each side of known limits.
Seen in Bevy: 49f1827633 2025-05-06 Reduces the sizes of the entity component benchmarks to a few, with powers of ten where they fit. The message gives 394 to 238 benchmarks and 46.2 to 32.8 minutes, and accepts the loss of some coverage.
Where it doesn't help: near sizes at which data leaves a cache: it hid a step: sizes guessed from their neighbours were wrong by up to 39-238%
