# mold — technique cards (45)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### mold-NNN " mold.md

### mold-001 — Estimate the number of distinct keys with a small sketch before sizing a table
Lens: algorithms · Source: mold
Principle: When input has many duplicates, the number of occurrences is a poor size for a hash table. Run a HyperLogLog sketch over the hashes you compute anyway and allocate for the estimated distinct count plus slack.
Why it is faster: The sketch is a couple of kilobytes and costs a count-leading-zeros and a maximum per key. A table sized by distinct keys touches fewer pages and cache lines than one sized by occurrences, and it never has to grow and rehash in the middle of a parallel phase.
Applies elsewhere: Web / backend: Pick partition counts or preallocate group-by tables from a sketch of the key column. • Native / systems: Size interning tables, Bloom filters and join tables without a counting pass. • Audio / DSP / graphics: Estimate unique colours or vertices before choosing an index width or palette path. • Embedded: Use fewer registers, such as 64, to decide whether deduplication is worth its RAM.
Watch out: The estimate has an error of a few percent, so keep a margin and handle overflow. Hashes with weak high or low bits break the estimate, because the two ends of the word are used for different purposes. Measured for this catalogue on a Ryzen 9 7900X: without duplicates it tied at 0.95x to 1.01x of a table sized by occurrences; with 8 or more copies per key it gained 1.5x to 2.9x.
Seen in mold: 41b2fa7375 2021-07-12 Added the estimator so the fixed-size string map could be allocated once; the input had 70 million strings and 2 million distinct ones. • 06893555e7 2026-10-03 Sized symbol table shards by the estimate instead of by occurrences, which were about three times higher; peak memory of a Chrome debug link fell from 26.76 to 25.91 GB. • 743e318fc3 2026-10-11 Reused the estimate for literal deduplication, aiming at two-thirds occupancy.

### mold-002 — Elect the representative of each group while counting the groups
Lens: algorithms · Source: mold
Principle: If one pass over a table counts distinct keys and a later pass finds the lowest-numbered member of each key, do both in the first pass. The slot is already in cache when the count is updated, so keeping a minimum there costs little.
Why it is faster: It removes the construction, probing and destruction of a second map. The final grouping becomes one lookup per item.
Applies elsewhere: Web / backend: Compute a count and a first-seen row in the same aggregation. • Native / systems: Useful in deduplication, partition refinement and connected components. • Audio / DSP / graphics: Keep the bounding box while counting label pixels. • Embedded: Track a minimum timestamp in the same slot as an event counter.
Watch out: If only the last round needs the leaders, earlier rounds pay for them without benefit. Measure both sides, as the commit did.
Seen in mold: b922536782 2026-07-14 Added a leader pointer to each slot of the counting table; grouping went from 0.23 s to 0.01 s, the loop became 0.11 s slower, and the whole pass went from 0.89 s to 0.79 s. • 72a9021baf 2026-09-02 Used the table to replace both the counting sort and the grouping sort in the second linker.

### mold-003 — Hash the content once, then iterate only over fixed-size digests
Lens: algorithms · Source: mold · Also: .NET
Principle: Partition refinement asks which nodes of a graph are equal together with everything they reference. Give each node a digest of its own content, then repeatedly combine it with the previous digests of its neighbours until the number of distinct digests stops growing. Do not read the content again after the first step.
Why it is faster: The content may be kilobytes per node, but each round then reads only 8 or 16 bytes per node and per edge. All nodes of a round are independent, so rounds run in parallel, and cycles need no special case.
Applies elsewhere: Web / backend: Find duplicate subtrees in dependency graphs or component trees. • Native / systems: Use it for code folding, automaton minimisation and build-graph hashing. • Audio / DSP / graphics: Detect identical material or node graphs in a scene. • Embedded: Fold identical state tables at build time to save flash.
Watch out: The result relies on digests not colliding, so use enough bits and a keyed or strong hash. Too few rounds merge nodes that differ deeper in the graph. Everything the final comparison looks at belongs in the digest, or unequal items crowd into one bucket.
Seen in mold: dd218b9194 2026-09-02 Mixed a base digest with neighbour digests instead of rehashing bytes; the rounds went from 61 ms to 9 ms for 58,000 candidates and the whole pass from 87 ms to 42 ms. • 9cb01c768e 2026-09-02 Widened the digest to 128 bits so equal digests could be folded without comparing bytes again, replacing a verification step that took 307 ms. • 5e72d88940 2024-08-24 The design notes report this approach as five times faster than another linker for Chromium, 1 s instead of 5 s. • Also seen in .NET (dotnet-044): 336855aa02 2025-07-01 Merging identical method bodies in the ahead-of-time compiler runs in several rounds, as long as each finds more, and also compares the constant data of the methods. • a33eebbe8e 2026-11-16 Recognises that two methods are equal if both were replaced by the same third one. The output of one test program shrank by 5 %, the managed code of the compiler itself by 0.4 % in its default mode. • 0ab835c0b2 2020-05-11 Stores identical debug records once. In the combined image of the framework 70 % of them were duplicates, and the image became 5 % smaller. • 3d8d29731b 2021-01-31 Did the same for entries of the unwind and collector tables: 2.4 MB less for the framework. • Also seen in .NET (dotnet-045): 42118298a2 2026-10-18 The search for identical method bodies did not hash the addresses to which a body refers. Each asynchronous method has copies of the same helper code that differ only there. With them in the hash, a test with 8000 such methods took 16 s instead of 271 s to publish, and an app with about 12,000 took 247-252 s instead of about 1200 s. The object files are identical.

### mold-005 — Partition large arrays stably with flags and a prefix sum
Lens: algorithms · Source: mold
Principle: To move matching elements to the front while keeping relative order, evaluate the predicate for all elements in parallel, prefix-sum the number of matches per block, and scatter. Use the ordinary sequential algorithm for small arrays.
Why it is faster: The predicate often follows a pointer and dominates the cost, and it now runs on all cores. After the block sums are known, every element has a fixed destination, so blocks write without coordination.
Applies elsewhere: Web / backend: Split a large result set into hits and misses without losing the ranking. • Native / systems: Use it in quicksort-like algorithms and generational collectors. • Audio / DSP / graphics: Separate opaque from transparent draws in parallel while keeping order. • Embedded: The flag-and-offset scheme maps well to a two-core DSP.
Watch out: It needs a second buffer of the same size. For cheap predicates the sequential version is limited by memory anyway. Measured for this catalogue on a Ryzen 9 7900X: on one thread, a branchless serial split with a side buffer was 1.0x to 2.2x faster; on 20,000 items, 12 threads ran at 0.7x to 3.3x.
Seen in mold: 8566358143 2026-09-07 Added the helper with 16,384-element blocks and used it for local/global and import/export splits of dynamic symbols. • 4037f207fe 2026-09-09 Ported it to the Rust linker, with a sequential path for small ranges.

### mold-006 — Compute aligned offsets in groups when the running sum is not associative
Lens: algorithms · Source: mold
Principle: Laying out items with different alignments is a sequential recurrence, and padding depends on the exact start. Split the items into groups, compute each group size from offset zero together with its largest alignment, place the groups serially, then add the group start to every item.
Why it is faster: The group start is a multiple of the group's largest alignment, so the padding computed from zero stays right. The serial part shrinks from millions of items to a few hundred groups.
Applies elsewhere: Web / backend: Lay out binary response records in parallel before writing them. • Native / systems: Use it for heap compaction, section layout and column buffers. • Audio / DSP / graphics: Assign suballocation offsets for thousands of GPU buffers. • Embedded: Rarely needed at run time, but handy in image-building tools.
Watch out: Offsets can differ from the serial layout by a little padding between groups. Group boundaries must not depend on the thread count, or output will not be reproducible.
Seen in mold: 7a8c14a634 2022-01-16 Replaced a library parallel scan, whose function was not associative with alignment, by groups with size, alignment and offset. • b8914d0a94 2025-02-07 Kept the running offset in a local variable so that groups do not write to a shared line in the inner loop.

### mold-007 — Keep pieces in key order so their concatenation needs no sort
Lens: algorithms · Source: mold
Principle: If each producer emits its part in ascending order and the producers cover disjoint ascending ranges, process them in parallel and join the parts in range order. The whole is then sorted without sorting it.
Why it is faster: Sorting costs n log n comparisons and moves all data several times. Ordering a few dozen producers costs almost nothing. Avoiding a shared, lock-protected output keeps the order that already exists.
Applies elsewhere: Web / backend: Merge results of time-partitioned queries by partition order. • Native / systems: Range-partitioned builds can write sorted runs directly. • Audio / DSP / graphics: Rasterise tiles independently and emit them in scan order. • Embedded: Append logs of consecutive time slots without re-sorting.
Watch out: Add an assertion that neighbours are ordered, as the code did. One producer with overlapping ranges silently breaks the property.
Seen in mold: 07a480c43c 2022-02-05 Dropped a sort of packed relocations because each shard was in order; linking Chrome with that option became about 1% faster. • c30224584a 2026-08-02 Visited chunks in address order so that a million offsets never needed one large sort, in a function that runs several times per link.

### mold-008 — Get a deterministic order by sorting only the runs of occupied slots
Lens: algorithms · Source: mold
Principle: With linear probing, which buckets are occupied does not depend on insertion order; only the arrangement inside a run of neighbouring occupied buckets does. Walk the table in order and sort each run. This gives a reproducible sequence without a global sort.
Why it is faster: Runs are a few entries long at moderate load, so the sorting is nearly linear and stays in cache. Entries come out in table order, which also gives good locality to later passes over the table.
Applies elsewhere: Web / backend: Export a cache or index reproducibly for diffing or signing. • Native / systems: Useful for deterministic compilers, archives and snapshots. • Audio / DSP / graphics: Give deduplicated vertices a stable order at bake time. • Embedded: Produce identical images from identical inputs without a big sort.
Watch out: It holds for linear probing without deletions and for a fixed table size. The size must therefore come from a deterministic estimate, not from thread timing. Measured for this catalogue on a Ryzen 9 7900X: at 92% load, sorting the runs by name was 2.3x to 3.4x slower than a global radix sort by hash; sorting the runs by hash tied or won.
Seen in mold: 6fa742be67 2023-10-21 Emitted merged strings in this order for better data locality; the message says the linker became slightly faster.

### mold-013 — Use an unstable sort when the keys are unique
Lens: algorithms · Source: mold · Also: .NET
Principle: Stability only matters when equal elements exist. If the comparison is a total order over distinct items, choose the unstable variant. It gives the same result with less memory.
Why it is faster: A stable parallel sort merges through a second buffer, which doubles the memory traffic and adds page faults. In-place partitioning avoids both.
Applies elsewhere: Web / backend: Sort by primary key without asking for stability. • Native / systems: Check default sorts in the standard library; many are stable. • Audio / DSP / graphics: Sort particles by a unique packed key in place. • Embedded: Avoid the merge buffer on devices with little RAM.
Watch out: If duplicates can appear, the output may vary between runs. Add the original index as a tie-breaker in that case. Measured for this catalogue on a Ryzen 9 7900X: on data made of 8 sorted runs, the stable library sort was up to 2.0x faster from 100,000 items; in random order unstable won 1.0x to 1.5x.
Seen in mold: c590bc9351 2026-09-02 Switched two parallel symbol sorts to the unstable version; one went from about 67 ms to about 43 ms. • 4ef13c9609 2026-07-15 Replaced a stable sort whose ordering was already total by a plain sort. • Also seen in .NET (dotnet-023): f156fb9dcf 2022-10-10 Sorted primitive types other than floating point directly in the ordering operators when the default comparison is used. • 63e937953a 2022-07-07 Before that, used the buffered elements themselves as the key array when elements are ordered by themselves, which saves one array.

### mold-015 — Remove duplicates before sorting, not after
Lens: algorithms · Source: mold · Also: Velox, .NET
Principle: If a list consists of many copies of few values, put references into a hash set first, then clone and sort only the distinct ones. The result is the same as sorting everything and dropping neighbours that are equal.
Why it is faster: The sort then handles hundreds of items instead of tens of thousands, and copies of duplicates are never allocated. Hashing each item once is linear.
Applies elsewhere: Web / backend: Deduplicate tags or recipients before ordering them. • Native / systems: Applies to include paths, dependency lists and warnings. • Audio / DSP / graphics: Reduce the set of materials before sorting by state. • Embedded: Collapse repeated events before building the ordered log.
Watch out: When most items are distinct the set only adds cost. The iteration order of the set is arbitrary, so the final sort needs a total order. Measured for this catalogue on a Ryzen 9 7900X: with all items distinct it ran at 0.59x to 0.82x; sorting references and cloning only the distinct ones still gained 1.1x to 1.6x there.
Seen in mold: 6bed379f9b 2026-10-02 Collected linker options of all objects in a hash set of references before sorting; the old order had cost about 15 ms of a serial step. • Also seen in Velox (velox-014): 0005a75554 2023-07-03 map_agg had stored all keys and checked for duplicates only at the end; now duplicate keys are not stored. • Also seen in .NET (dotnet-042): f540517cb0 2026-09-01 The name table of object files used a sorted set for all names that are reserved. Now the dictionary of offsets, which is needed anyway, finds duplicates, and a temporary list is sorted once before writing. The output stays the same.

### mold-017 — Build a trie from a sorted list by splitting it, not by inserting
Lens: algorithms · Source: mold
Principle: For sorted names, a node covers a contiguous slice. Split the slice where the next byte changes; the common prefix of a group is the common prefix of its first and last name. Recurse into each group, in parallel if it is large.
Why it is faster: Insertion walks from the root for each name and keeps splitting edges. Splitting visits each region of the list once, allocates only final nodes, and gives independent subproblems at every branch.
Applies elsewhere: Web / backend: Build routing tables or autocomplete tries from a sorted dictionary. • Native / systems: Useful for export tables, prefix compression and B-tree bulk loading. • Audio / DSP / graphics: Construct bounding hierarchies top-down from sorted Morton codes. • Embedded: Generate compact command tries at build time.
Watch out: It needs sorted, unique input. Very small groups should not become tasks, so set a minimum fan-out or size.
Seen in mold: fdc8839486 2026-09-02 Replaced sorted insertion by recursion over the slice; serial construction on a 74 MB link went from 6.4 ms to 1.6 ms. • 03054bd911 2026-12-19 Placed nodes in post-order as they are finished, removing a sort and numbering passes; encoding went from 20 ms to 12 ms.

### mold-018 — Compute subtree sizes first, then flatten a tree in parallel
Lens: algorithms · Source: mold
Principle: Writing a tree in pre-order looks sequential. If each node knows the number of nodes or bytes in its subtree, the position of every child follows from its parent and its earlier siblings. Two passes, sizes upward and positions downward, both parallelise.
Why it is faster: Subtrees write to disjoint ranges of one preallocated array, so nothing is appended or copied. The index of a node equals its slot, so no separate numbering pass is needed.
Applies elsewhere: Web / backend: Render large nested documents in parallel by precomputing sizes. • Native / systems: Use it for syntax trees, serialised trees and directory snapshots. • Audio / DSP / graphics: Flatten acceleration structures for the GPU. • Embedded: Size nested messages first to encode them without copying.
Watch out: Spawn tasks only at nodes with several children or large subtrees. If an encoded size depends on offsets, as with variable-length integers, a fixpoint is needed before writing.
Seen in mold: d9893a93a8 2026-09-03 Flattened a trie of 373,000 nodes with two parallel passes; the serial walk had cost about 8 ms, and one link got about 5 ms faster. • febb3b5e7f 2026-09-02 Wrote each encoded node into its own precomputed range; emission went from about 13.5 ms to about 3 ms.

### mold-019 — Reuse an object you already have as the identity of a second one
Lens: algorithms · Source: mold
Principle: Before adding a second table, check whether its keys nearly always exist in a table you have. A field that is unused during a phase can then hold the temporary data, as long as it is restored afterwards.
Why it is faster: It saves the hashing, insertion and memory of a full second map. The needed object is often referenced by the current record already, so finding it takes no lookup.
Applies elsewhere: Web / backend: Use the primary row for a lock or marker in place of a second keyed store. • Native / systems: Intrusive marks in compilers and allocators avoid side tables. • Audio / DSP / graphics: Tag nodes with a pass number in a spare field. • Embedded: Overlay phase-local variables in one memory block.
Watch out: A borrowed field is a hidden contract: assert that it is free at entry and reset at exit. The fallback for keys without an existing object must be correct as well.
Seen in mold: d9137264f6 2026-07-24 Used the existing symbol as identity for 14.8 million group signatures; a Chromium debug link went from 2.310 s to 2.250 s and peak memory fell by 383 MB. • 594b03674d 2026-07-25 Then merged parsing and selection of the groups into one traversal, saving 1.3% of user time.

### mold-020 — Hash large data as a tree of blocks
Lens: algorithms · Source: mold
Principle: Split the data into fixed-size blocks, hash them in parallel and hash the concatenated block digests. The result does not depend on the number of threads. It differs from the plain hash of the same data, so the scheme must be yours to define.
Why it is faster: A sequential hash is bound to one core, while block hashes are independent. The second level is tiny. Small blocks also let other work, such as writing or unmapping, be interleaved per block.
Applies elsewhere: Web / backend: Compute content hashes of large uploads by part. • Native / systems: Fits build ids, deduplicating storage and signature schemes. • Audio / DSP / graphics: Fingerprint large assets on all cores. • Embedded: Verify firmware by block, so one bad block is found early.
Watch out: Fix the block size in the format, because it changes the digest. Include the length or use a proper tree mode if attackers can choose the data.
Seen in mold: 5e72d88940 2024-08-24 The design notes describe the two-level tree: SHA-1 at about 2 GiB/s per core becomes 60 to 70 ms for 2 GiB on 16 cores. • 7f7a744ebb 2023-08-16 Moved from SHA-256 to BLAKE3 for the block hashes. • 45615c9d81 2022-05-29 Started write-back of each block while hashing, which gained about 130 ms per GiB. • 207f231c41 2026-09-03 Derived the file identity from the page hashes already computed for a signature and rehashed only the header pages, on a 403 MB output.

### mold-024 — Assume the worst for unknown positions to avoid iterating to a fixed point
Lens: algorithms · Source: mold
Principle: When inserting something moves everything after it, layout seems to need repetition until nothing changes. Instead, move forward once in batches, treat every target that has no position yet as out of reach, and insert helpers right after the batch. Remove the unnecessary ones when all positions are known.
Why it is faster: A fixed-point loop scans all references in each round. The forward pass scans each once, and inside a batch the scan is parallel, because positions no longer change. The price is some helpers that prove superfluous.
Applies elsewhere: Web / backend: Paginate long documents in one pass with a reserved footer height. • Native / systems: Typical for branch islands, jump sizing and section layout. • Audio / DSP / graphics: Reserve the largest glyph or tile size during streaming layout. • Embedded: Reserve long-jump slots when flash banks are filled in order.
Watch out: The batch plus its helpers must stay within reach in the worst case, so assert that limit. Shrinking must never increase a distance beyond the reach.
Seen in mold: 74124636dc 2022-10-22 Refined the forward scheme so that it creates fewer thunks. • a43f3953f0 2025-03-19 Assumed distant sections unreachable first and dropped the redundant thunk entries later. • fded2d8a77 2025-05-04 Moved the removal behind the computation of section addresses, which also made it correct. • 5beb02714c 2026-06-06 Tied the reserved helper space to the batch size for each target. • 4338c3d6c8 2026-09-03 In the second linker, dropped the trimming pass on ARM64: it cost 5% of link time to save 119 KB of a 160 MB file.

### mold-026 — Do the expensive work ahead in parallel, and keep the serial loop for its semantics
Lens: laziness · Source: mold
Principle: Some loops must run in order because later steps depend on earlier decisions. Predict what the loop will need, compute those results in parallel into a cache, then run the unchanged loop, which now finds everything ready. A wrong prediction costs only wasted work.
Why it is faster: The serial part shrinks to lookups and decisions. Correctness does not depend on the prediction, since the loop falls back to computing on a miss.
Applies elsewhere: Web / backend: Prefetch the records a sequential workflow will probably touch. • Native / systems: Module loaders, package resolvers and interpreters can warm caches this way. • Audio / DSP / graphics: Compile likely shaders on worker threads before the render loop asks. • Embedded: Start sensor conversions early and let the ordered loop collect results.
Watch out: The prediction must have no visible side effects such as warnings or access logs. The cache must be safe for concurrent fills.
Seen in mold: 00be3dd589 2026-09-02 Parsed library stubs on all cores before the serial loop and memoised them by address; together with borrowed strings, one link went from 370 ms to 317 ms. • c2cd75f290 2026-10-02 Added a quiet search that finds auto-linked libraries first; about 20 ms of parsing left the serial step. • 9b17ca8c83 2026-10-02 Repeated the waves until no unparsed dependency was left, saving about 4 ms. • 431bf6927e 2026-10-03 Moved more of the per-library work into the ahead-of-time step. • 279f6b332e 2020-12-21 An early version preloaded object files before the ordered parse.

### mold-027 — Test the group header instead of every member
Lens: laziness · Source: mold · Also: Valkey, SVT-AV1
Principle: If a property is the same for all members of a group, check it once at the group and visit only the members of matching groups. A recorded split point between two kinds of members works the same way.
Why it is faster: Millions of name or flag tests become thousands. The members of non-matching groups are never loaded, so their cache misses disappear as well.
Applies elsewhere: Web / backend: Skip whole partitions or row groups by their metadata. • Native / systems: Zone maps and section headers are the same idea. • Audio / DSP / graphics: Cull a cluster before testing its triangles. • Embedded: Check the block header before parsing its records.
Watch out: Members must be stored contiguously per group, or an index is needed. If most groups match, there is no gain. If only the number of members is wanted, add the stored group size and visit no member at all. If the settings guarantee that all members agree, read any one member; no group header has to be stored.
Seen in mold: 32c58abf49 2026-10-03 Found 2,000 list subsections through section headers instead of testing 1.46 million subsections; the pass went from 12 ms to 4 ms on one thread. • 3d377a784b 2026-10-03 Applied the same index to selector and class references; about 20 ms became about 10 ms on one thread. • ac110785f0 2026-09-03 Recorded where external symbols start, so each pass walks only the half it needs; the measured change was within noise. • Also seen in Valkey (valkey-013): b65beca836 2025-06-25 CLUSTER INFO counts assigned, failing and healthy slots in the loop over the nodes that already existed, and drops the loop over all slots. • Also seen in SVT-AV1 (svtav1-021): 43ece23c40 2026-10-30 Reads one instead of four block records per 8×8 unit when no block is narrower or shorter than 8 samples; an odd size at the picture edge keeps the four-way test. The message gives 0.9979 times the instructions on an Apple M1.

### mold-028 — Decode compact data while using it, without storing the expanded form
Lens: laziness · Source: mold · Also: Velox
Principle: If encoded input is consumed once and in order, combine decoding and processing in one loop. Keep the encoded bytes and decode again if a second pass needs them. Materialise only what is used several times or at random.
Why it is faster: The expanded form can be many times larger, and it has to be allocated, faulted in, written and read back from memory. A streaming loop keeps the current element in registers.
Applies elsewhere: Web / backend: Process JSON lines or CSV rows as they are parsed. • Native / systems: Works for relocations, varint lists and compressed postings. • Audio / DSP / graphics: Decode audio blocks into the mixer instead of whole files. • Embedded: Often the only choice when the expanded data exceeds RAM.
Watch out: Errors surface in the middle of processing, after some items took effect. The per-item callback must be inlined, or the call overhead eats the gain. Measured for this catalogue on a Ryzen 9 7900X: with six passes over the same data it gained only 1.1x to 1.2x over expanding once, against 2.0x to 3.0x for a single pass. For run-length data a sum over a run is one multiplication, so the decoder never has to expand it.
Seen in mold: fb80d619ae 2026-07-24 Applied 93.8 million debug relocations straight from their compact form; a Chromium debug link went from 2.215 s to 2.115 s and used 2.32 GiB less. • fd9252ad5b 2026-12-19 Decoded 11 million optimisation hints on demand; peak memory went from 6,668 to 5,965 MiB. • 9144b3a556 2026-09-30 Stored one small plan per symbol and expanded it to four 48-byte entries while writing; the plans had taken over 400 MB. • Also seen in Velox (velox-034): f2d5cd398e 2022-03-11 Aggregates such as sum and min are pushed into the scan, so values go to the accumulators while they are loaded. This commit fixes two checks that had prevented it for aggregates after the first one and behind simple projections, and adds a counter to prove that it happens.

### mold-030 — Decide which items survive before building their objects
Lens: laziness · Source: mold
Principle: If a large share of the input will be discarded, run the decision on raw identifiers first and construct full objects only for the survivors. Decompression and decoding can wait in the same way. The decision must not need the objects.
Why it is faster: Objects that are never built cost no allocation, no initialisation and no page faults. All later passes have fewer elements to skip.
Applies elsewhere: Web / backend: Filter and page by id first, then load full rows. • Native / systems: Applies to deduplication, joins and package resolution. • Audio / DSP / graphics: Cull before computing skinning or decoding textures. • Embedded: Check the address filter before copying a frame.
Watch out: Errors in discarded items are no longer reported. Reading the raw data twice only pays if many items are dropped.
Seen in mold: 7813baa40f 2026-07-25 Chose the winning section groups before creating sections; a Chromium debug link went from 2.77 s to 2.61 s and peak memory from 33.2 to 30.9 GiB. • 434a0d7499 2026-09-09 Decompressed only the first bytes of a debug section when just its header was needed. • fa1db07ec8 2023-01-13 Set the liveness of string fragments on insertion, which removed a separate pass.

### mold-031 — Collect only what the size calculation needs and compute the rest on output
Lens: laziness · Source: mold
Principle: Layout phases often need the count or the sort keys of records, not their contents. Collect just the keys, fix the sizes, and compute the contents when the record is written to its place.
Why it is faster: The intermediate array shrinks from whole records to small keys, so it moves faster and sorts faster. The contents are produced once, in the parallel output phase, straight into the destination.
Applies elsewhere: Web / backend: Fetch ids and sort keys first and hydrate rows for the visible page. • Native / systems: Typical in linkers, serialisers and table writers. • Audio / DSP / graphics: Sort keys for draws, and build the commands when recording. • Embedded: Compute the frame length first, then stream the fields.
Watch out: The second computation must see the same inputs. If making a record is expensive and needed early as well, keep it.
Seen in mold: 3ff882b02c 2026-08-01 Collected offsets, not full relocation records; a Firefox release link went from 0.4725 s to 0.3968 s and a Chromium link got 1.78% faster. • 53ebcd80d8 2024-04-26 Kept only offsets of string fragments instead of string views, saving about 1 GiB. • 9144b3a556 2026-09-30 Planned with one small entry per symbol and expanded it while writing.

### mold-035 — Share one helper between all users in a window
Lens: amortization · Source: mold
Principle: If many users near each other need the same intermediate, create it once per window and let all of them refer to it. Store its address with the target, not with each user. Users then look it up through the target.
Why it is faster: The number of helpers falls from one per user to one per target and window. The per-user storage disappears, so the pass writes far less memory.
Applies elsewhere: Web / backend: Share one connection or batch per time window among requests. • Native / systems: Applies to literal pools, trampolines and relay buffers. • Audio / DSP / graphics: Share one intermediate render target among nearby effects. • Embedded: Place one literal pool per function group within load range.
Watch out: The window id must be unique over the whole run. A concurrent version needs a test-and-set on the target.
Seen in mold: 9fc0ace817 2025-01-02 Kept thunk addresses in the symbols, not one reference per relocation; linking clang-19 for ARM64 became about 7% faster. • 2f876fc539 2026-09-03 Ported that to the Mach-O linker, where the reference had taken 4 bytes on about 12 million records. • 4cce716e72 2026-07-28 Found the window limits by binary search, 2.01 s to 1.95 s for a link.

### mold-037 — Recompute only what a late change affects
Lens: amortization · Source: mold
Principle: When a late discovery invalidates a few results, do not restart the whole phase. If items are independent, redo just those, and propagate from the changed ones only. A later full pass can still serve as a check.
Why it is faster: The work becomes proportional to the change. A restart repeats the same millions of lookups to get the same answers.
Applies elsewhere: Web / backend: Invalidate single cache entries on an update, not the whole cache. • Native / systems: Common in incremental compilers and constraint solvers. • Audio / DSP / graphics: Update only the bounds above a moved object. • Embedded: Recompute only the table row that a setting changes.
Watch out: Hidden dependencies between items make partial recomputation wrong. Compare with a full run in tests.
Seen in mold: 97f9e8e416 2026-08-23 Resolved again only the symbols that hit an invalid library definition, three in Chromium; the pass went from 143 ms to 115 ms.

### mold-046 — Order output records by how the consumer will look them up
Lens: cpu-microopt · Source: mold · Also: Tantivy
Principle: The producer can often choose the order of a table freely. Put entries that refer to the same object next to each other, and put those of the simplest kind first. The consumer can then reuse its last lookup or run a tight loop.
Why it is faster: Each change of object costs the consumer a lookup with cache misses. Adjacent references to one object need a single lookup and share its cache lines.
Applies elsewhere: Web / backend: Sort bulk updates by primary key before sending them. • Native / systems: Useful for relocation tables, bulk loads and replay logs. • Audio / DSP / graphics: Sort draw commands by pipeline and material. • Embedded: Order configuration writes by device to avoid bus switches.
Watch out: The sort is worth it if the output is read more often than written. Some consumers define a meaning for the order.
Seen in mold: 2cb2723914 2021-03-17 Sorted dynamic relocations, with the remark that the dynamic linker works better with sorted ones. • 73f32940ab 2022-12-08 Prepared a table grouped by hash bucket, as the loader needs it. • Also seen in Tantivy (tantivy-081): d523543dc7 2021-05-17 Added sorting of an index by a column, with mappings between old and new ids. • 384f31d350 2026-06-22 Brought the feature back for a database that has to check each hit against its visibility map. Checking in the order of row locations is more cache friendly, and the message reports up to 80% speed-up for certain queries.

### mold-047 — Unroll a multiply-and-add hash with precomputed powers
Lens: cpu-microopt · Source: mold
Principle: The hash h = h * 33 + c is a polynomial, so four steps can be folded into one: multiply h by 33 to the fourth power and add the four characters with their own powers. The result is identical in wrapping integer arithmetic. It applies to any linear recurrence with a constant factor.
Why it is faster: The simple loop is a dependency chain with one multiply-add per byte, so the core cannot overlap iterations. The folded form has one chained multiplication per four bytes, and the character terms are computed in parallel.
Applies elsewhere: Web / backend: Speed up string hashes that a protocol or stored data has fixed. • Native / systems: Works for Rabin fingerprints, checksums and number parsing. • Audio / DSP / graphics: The same trick unrolls one-pole filters, though floating-point rounding then changes. • Embedded: Useful on cores with a fast multiplier and slow branches.
Watch out: Exact equality needs modular integer arithmetic. For short strings the set-up can cost more than it saves. Measured for this catalogue on a Ryzen 9 7900X: up to 40 bytes it ran at 0.97x to 1.10x; from 1000 bytes, eight interleaved lanes were 1.2x to 2.5x faster than this.
Seen in mold: 046a644906 2026-09-07 Processed four bytes per step in the hash that a dynamic symbol table format prescribes.

### mold-048 — Choose a checksum in advance and append bytes that make it true
Lens: cpu-microopt · Source: mold
Principle: A CRC is linear, so four extra bytes can steer it to any wanted value. If file A must contain the CRC of file B, pick the value first, finish A, and append the matching four bytes to B later. This breaks the dependency between the two.
Why it is faster: Without it, A cannot be completed before B has been written and read through. With it, both can be produced independently, and B can be written in the background.
Applies elsewhere: Web / backend: Precompute references between generated files that check each other. • Native / systems: Used for split debug files and firmware containers. • Audio / DSP / graphics: Stamp streamed asset files with an identifier chosen up front. • Embedded: Force an image to a fixed CRC so the boot loader needs no table.
Watch out: It only works because a CRC gives no security. A value that must detect tampering needs a cryptographic hash.
Seen in mold: 596ffa959a 2024-06-28 Stored a predetermined CRC in the main file and adjusted the separate debug file to match it.

### mold-053 — Store the parts of a hash slot together, padded to a power of two
Lens: memory-layout · Source: mold · Also: Stockfish
Principle: Parallel arrays for key, length and value cost several cache misses per lookup. Put them in one record whose size and alignment are a power of two no larger than a cache line, so a slot never straddles two lines.
Why it is faster: One lookup touches one line instead of three. Because no slot spans a boundary, a write to a slot dirties exactly one line, which reduces interference between threads that insert nearby.
Applies elsewhere: Web / backend: Lay out in-process cache entries so that metadata and pointer share a line. • Native / systems: Use it for hash tables, ring-buffer slots and lock words with their data. • Audio / DSP / graphics: Pack particle fields that are read together into 32-byte records. • Embedded: Align DMA descriptors to the cache-line size.
Watch out: If probes usually fail, a dense array of tags beats whole records. Padding can also waste memory when the value is a few bytes over a power of two. Measured for this catalogue on a Ryzen 9 7900X: for absent keys, three parallel arrays were 1.0x to 1.9x faster; slots of 24 bytes without padding were up to 1.3x faster than padded ones.
Seen in mold: 1a13c5076e 2023-09-06 Merged three arrays of the concurrent map into one array of 32-byte-aligned entries to avoid false sharing on multicore machines. • efbba44cdc 2026-07-28 Shrank the stored value from 24 to 16 bytes, which halved each bucket from 64 to 32 bytes; peak memory of a Chromium debug link fell by 62 MB. • Also seen in Stockfish (stockfish-103): 659990b43f 2017-06-06 Gathers mask, multiplier, table pointer and shift of each square in one struct instead of four arrays. • 2f6142cb9b 2011-06-04 Puts mask, multiplier, table offset and shift of each square into one struct; before, a lookup read four arrays. The title names the shared cache line as the aim.

### mold-058 — Keep a mostly empty table as 4-byte handles into dense pools
Lens: memory-layout · Source: mold
Principle: When a file format defines many slots but few of them hold an object, store a small integer per slot and put the objects in dense pools. Reserve zero for "none", and use a high bit to tell two kinds of object apart.
Why it is faster: The slot table shrinks to half or a quarter, and iteration over real objects uses the pool and skips empty slots entirely. Pool elements are contiguous and have stable indices.
Applies elsewhere: Web / backend: Store sparse optional columns as handles into a side table. • Native / systems: Good for object tables, page directories and descriptor maps. • Audio / DSP / graphics: Give each entity a small component index, not a pointer per component type. • Embedded: Use 8-bit handles into a message pool.
Watch out: Removing an object leaves a hole in the pool, so mark it dead or keep the slot check. Slot order and pool order must agree if order matters.
Seen in mold: fc7cbd5dad 2026-07-25 Chromium has 41.96 million section slots but only 5.86 million regular sections; 32-bit values reduced peak memory by 534 MiB and system time by 2.9%.

### mold-059 — Cache string lengths in one byte, with a logarithmic lower bound for long ones
Lens: memory-layout · Source: mold
Principle: Short strings are the common case. Store their exact length in one byte. For longer strings, store a code for a power-of-two lower bound and find the terminator by scanning from there. Strings must be zero-terminated in their backing storage.
Why it is faster: It avoids both a 16-byte view per string and a scan of the whole string on each use. For long strings only the part after the lower bound is scanned.
Applies elsewhere: Web / backend: Keep a length class next to keys that point into a mapped file. • Native / systems: Fits symbol names, paths and any table of offsets into a string pool. • Audio / DSP / graphics: The same coding works for run lengths with rare long runs. • Embedded: One byte per string constant is affordable in RAM.
Watch out: Strings without a terminator, such as substrings, need a copy when they are long. Very long strings still scan a large part. Measured for this catalogue on a Ryzen 9 7900X: for names of 300 bytes or more, a stored 32-bit length was 48x to 311x faster, and in sequential order even a plain scan won by up to 1.7x.
Seen in mold: 7887246f23 2026-07-24 Replaced 16-byte views by one byte for 37.8 million input symbols; peak memory of a Chromium debug link fell by 629 MB. • a222bda697 2026-07-24 Used the code in the symbol record, 56 to 48 bytes, saving another 184 MB; median link time went from 2.355 s to 2.340 s. • 5f272c4184 2026-05-19 Its predecessor had stored full string views to avoid repeated scans for the terminator. • f1b4be87f6 2026-05-18 Caching section-name lengths made Clang debug links about 1.3% faster.

### mold-060 — Store the rare exceptions, not a slot per element
Lens: memory-layout · Source: mold
Principle: If only a few elements of a huge array need extra data, keep a sorted list of those elements or attach the data to the shared target. Do not allocate a parallel array in which most entries are empty.
Why it is faster: A parallel array costs memory, page faults and cache traffic in proportion to all elements. The sparse list is proportional to the exceptions. A pass in ascending order follows it with one cursor.
Applies elsewhere: Web / backend: Keep per-row overrides in a side table keyed by row. • Native / systems: Fits line tables, patches, exceptions and tombstones. • Audio / DSP / graphics: Store sparse automation points or corrections, not a value per sample. • Embedded: Keep a short list of deviations from a default table in flash.
Watch out: Random access needs a binary search. When the share of exceptions grows, the dense array wins again. Measured for this catalogue on a Ryzen 9 7900X: a sequential walk ran at 0.04x to 0.36x of a dense array, and random lookups by binary search at 0.02x to 0.62x; it saves only memory.
Seen in mold: 3234d88600 2025-01-04 Stored only the places where bytes are removed, not 4 bytes per relocation; linking clang-19 for RISC-V became about 4% faster. • 9fc0ace817 2025-01-02 Attached thunk addresses to symbols in place of a 4-byte reference per relocation; linking clang-19 for ARM64 became about 7% faster.

### mold-062 — Copy the attributes a serial loop needs into a dense array first
Lens: memory-layout · Source: mold
Principle: If a loop that cannot be parallel reads two or three small fields through pointers, collect those fields into a compact array with a parallel pass. Run the serial loop over that array, then publish the results in parallel.
Why it is faster: The cache misses move into the parallel part, where many cores share them. The serial loop reads a few bytes per element in sequence, which the prefetcher handles.
Applies elsewhere: Web / backend: Fetch needed columns in bulk before an ordered calculation. • Native / systems: Fits layout loops, schedulers and simulation steps. • Audio / DSP / graphics: Extract positions into arrays before a sequential solver. • Embedded: Copy fields from slow external RAM into fast internal RAM.
Watch out: The loop must not change the gathered fields through another path. For short lists the extra passes cost more than they save. Measured for this catalogue on a Ryzen 9 7900X: up to 20,000 items or in sequential order it ran at 0.19x to 0.77x; prefetching 24 items ahead gained 1.3x to 1.7x on larger random lists.
Seen in mold: 6a44075396 2026-10-03 Read sizes and alignments into an array before laying out sections with thunks; on an ARM64 Chrome release link two passes went from 34 to 27 ms and from 25 to 15 ms, on a debug link from 87 to 81 ms and from 72 to 50 ms.

### mold-064 — Give each thread a private block of a shared arena
Lens: allocation · Source: mold · Also: Jolt Physics, Embree
Principle: Take blocks of tens of kilobytes from the shared arena with one atomic add, and serve small allocations from the current thread's block without synchronisation. Large requests go directly to the arena. Pools per owner, such as one per file, work the same way.
Why it is faster: An allocation becomes an addition and a comparison on thread-local variables. The shared pointer is touched once per block, and objects made by one thread lie next to each other.
Applies elsewhere: Web / backend: Allocate request-scoped objects from a per-worker arena. • Native / systems: The core of most thread-caching allocators. • Audio / DSP / graphics: Use frame arenas per job thread. • Embedded: Give each task its own pool to avoid disabling interrupts.
Watch out: Objects are freed only with the arena. Many threads with mostly empty blocks waste memory. Check the arena limit in the slow path. Measured for this catalogue on a Ryzen 9 7900X: on one thread with 3 million allocations it gained only 1.15x to 1.25x over the shared atomic add; with several threads it gained 9x to 35x. If the next block directly follows the current one, extend the current block instead of dropping its rest.
Seen in mold: 5ef9acad1f 2026-08-14 Added 64 KiB thread-local blocks to the arena, with requests above a quarter of a block going to the shared pointer. • 1c11d94c02 2026-07-19 Allocated sections from a pool per file; the allocation count fell to a quarter and the constructor left the profile, though total time did not change. • Also seen in Jolt Physics (jolt-054): 3fbc1039 2021-12-24 Introduced per-thread allocator contexts for the contact cache so that the shared write offset is bumped per block, and contiguous blocks are merged. Object counts became assert-only. • Also seen in Embree (embree-063): fee41b22d8 2014-10-24 Added 4 KB blocks for each thread to the shared allocator, with large requests going past them. • 1a0afa2122 2014-10-24 Put the block header inside the block itself. • dca61e1991 2017-03-29 Shared one thread-local allocator among the structures being built.

### mold-075 — Resolve races with an atomic minimum over a total rank
Lens: concurrency · Source: mold
Principle: When several candidates compete for one owner, give each candidate a unique rank and let threads race with an atomic minimum. The winner is the same for every interleaving, so a sequential "first one wins" rule becomes a parallel pass. A second pass lets the unique owner write the other fields without locks.
Why it is faster: The race needs no ordering between inputs, so all inputs can be scanned at once. After the first pass most attempts fail on a plain load, because the current minimum is already lower. The claim pass has one writer per slot.
Applies elsewhere: Web / backend: Pick a deterministic winner among replicas or shards that report at the same time. • Native / systems: Use it for symbol resolution, deduplication leaders and earliest-timestamp selection. • Audio / DSP / graphics: Depth testing is the same pattern; an atomic minimum of depth and id gives a visibility buffer. • Embedded: Arbitrate between cores by a fixed priority with one atomic word.
Watch out: Ranks must be unique, or ties will be decided by timing. Fields other than the rank must be written only after the race has ended. Measured for this catalogue on a Ryzen 9 7900X: with 20,000 definitions it ran at 0.31x to 0.76x of the serial loop, and on one thread at 0.58x to 0.88x for every size.
Seen in mold: dca18cad13 2020-10-23 Selected COMDAT owners in parallel by the group record; the step went from 75 ms to 37 ms. • 7dd685ca14 2026-09-02 Raced combined class-and-priority ranks into an array and let the winners write symbol fields without locks; resolution of 2,800 objects went from 50 ms to 28 ms. • d9137264f6 2026-07-24 Recorded the lowest file priority directly in the signature symbol. • 743e318fc3 2026-10-11 Let copies of a literal compete by alignment and input order, so the output did not change.

### mold-078 — Confine probing to one shard so later passes can split the table freely
Lens: concurrency · Source: mold
Principle: Divide an open-addressing table into equal regions and wrap linear probing inside a region. Afterwards each region is a closed unit, and a parallel pass can process regions independently. Choose more regions than threads.
Why it is faster: A cluster that crosses a boundary would force neighbouring tasks to coordinate. With closed regions, gathering, sorting and offset assignment run without locks. The number of regions caps the parallelism of those passes.
Applies elsewhere: Web / backend: Snapshot or expire regions of an in-memory cache in parallel. • Native / systems: Use it for parallel resizing, iteration and checkpointing of tables. • Audio / DSP / graphics: Split a spatial hash into blocks that jobs can own. • Embedded: Sweep a table one region per tick to bound latency.
Watch out: Small regions fill up earlier, so the minimum table size must grow with the number of regions. Changing the region count changes the output order. Measured for this catalogue on a Ryzen 9 7900X: filling ran at 0.79x to 1.26x of free probing; with a million or more distinct keys, binning by shard first was 1.4x to 3.6x faster.
Seen in mold: d8ad600b6a 2021-07-14 Sharded the string map this way to assign offsets in parallel; clang-13 link time went from about 2.5 s to about 2.35 s. • ad038099a0 2026-08-02 Raised the shard count from 16 to 64, since 16 shards limited the pass to 16 threads.

### mold-082 — Traverse graphs with work stealing, and recurse a few levels before creating a task
Lens: scheduling · Source: mold
Principle: For parallel reachability, do not synchronise after every frontier. Let each worker follow edges itself for a fixed small depth and hand deeper nodes to the scheduler, singly or in batches. A visited bit makes sure each node is expanded once.
Why it is faster: Level-by-level rounds pay a barrier per level, and long chains have many levels with little work. Task creation also has a cost, so inline recursion amortises it over several nodes. The final visited set does not depend on the visiting order.
Applies elsewhere: Web / backend: Crawl dependency or link graphs with a task queue plus a small inline depth. • Native / systems: Garbage collectors, build systems and directory walks have the same shape. • Audio / DSP / graphics: Traverse scene graphs or acceleration structures with short inline stacks. • Embedded: Bound the recursion depth explicitly to protect small stacks.
Watch out: Mark a node before enqueuing it, or it will be expanded twice. The predecessor tree is not deterministic, so use a serial walk when paths must be reported.
Seen in mold: 9c496e7ef9 2021-01-25 Recursed up to three levels before adding work to the scheduler during section garbage collection. • 238d70cd7e 2026-09-02 Replaced frontier rounds by work stealing with batches of 16; marking a 193 MB debug link went from 1.1 s to 77 ms. • 25de6ce140 2026-09-02 The round-based version it replaced had taken 43 ms to 30 ms on a wide, shallow graph. • a1bb46d2c3 2026-09-30 Noted that recursing halfway through a node's edge list cost about 4% more CPU, because the list was evicted before the loop came back.

### mold-084 — Loop over unique entities, not over every reference to them
Lens: scheduling · Source: mold
Principle: If a property belongs to a symbol, a user or a texture, compute it by walking the table of those entities. Walking all containers and skipping references that are not the owner does more reads and ties the task size to the container size.
Why it is faster: Each entity is visited once, and no ownership check fails. The shards of a hash table are about equally large, so the work is balanced even when containers differ greatly in size.
Applies elsewhere: Web / backend: Update per-user state from the user table instead of scanning every event. • Native / systems: Useful for symbol passes, reference counting and cache sweeps. • Audio / DSP / graphics: Update each shared material once per frame, not once per mesh that uses it. • Embedded: Walk the list of active sensors rather than every message that names one.
Watch out: Hash-table order has poor locality with per-container data. In the measured case CPU time rose slightly while wall time fell.
Seen in mold: 34a2edb995 2026-07-31 Applied version scripts by iterating the 64 symbol-table shards; the pass went from 0.699 s to 0.503 s and a TensorFlow debug link from 3.800 s to 3.626 s, with 5% more CPU time in the pass.

### mold-088 — Serialise memory-hungry processes with a system-wide lock
Lens: scheduling · Source: mold
Principle: A build system starts jobs by core count and knows nothing about their memory use. Let the heavy tool take an advisory file lock at startup and wait if another instance holds it. The kernel releases the lock when the process dies.
Why it is faster: Several large processes that together exceed physical memory make the machine swap, which is far slower than running them one after another. A process that already uses all cores also gains little from running beside its twin.
Applies elsewhere: Web / backend: Limit concurrent report generators or image conversions on one host. • Native / systems: Good for linkers, LTO back ends and test runners with large footprints. • Audio / DSP / graphics: Keep two offline renders or model loads from sharing one GPU memory. • Embedded: Serialise jobs that need the same large scratch buffer.
Watch out: Take the lock before allocating much memory. If the lock cannot be created, continue without it instead of failing.
Seen in mold: 36fc065548 2023-03-17 Added an environment variable that makes the linker wait for a per-user lock file before it starts. • 8ab361da56 2026-09-01 Ported the gate, placing the lock file in the user's runtime directory.

### mold-089 — Move everything order-independent out of the serial loop
Lens: scheduling · Source: mold · Also: esbuild, Valkey, Apache Arrow, V8
Principle: A loop that must be serial usually carries work that does not need to be. Split it into a parallel part that computes pure values, a serial part that only applies the dependent step, and a parallel part that finishes independent results.
Why it is faster: By Amdahl's law the serial section bounds the speedup. Hashing, filtering, sorting of independent lists and searching are pure and can leave it. What remains is often a few instructions per item.
Applies elsewhere: Web / backend: Parse and validate records in parallel, then apply them in log order. • Native / systems: Works for hash-chain building, layout loops and register allocation. • Audio / DSP / graphics: Compute transforms in parallel and submit draws in order. • Embedded: Precompute samples in the background and keep the interrupt handler minimal.
Watch out: The pure part must not read state that the serial part changes. The temporary array costs memory and one more pass. A change to another item can be recorded as a flag or request in the own record and applied in the serial part.
Seen in mold: 73f32940ab 2022-12-08 Hashed names in parallel before linking the chains of two symbol hash tables. • 474d4ce4df 2026-07-28 Deferred sorting of thunk entries until all thunks were placed, then sorted them concurrently; the phase went from 0.116 s to 0.095 s. • dfb03f26f8 2026-07-28 Filtered and resized thunks concurrently, 0.080 s to 0.073 s. • e3e64867ed 2026-09-02 Scanned for candidates in parallel and kept only the ordered merge serial; one pass went from 135 ms to 57 ms. • Also seen in esbuild (esbuild-053): 2574283ead 2020-08-09 The export creation step runs in parallel per file. A mutation of the shared runtime file is replaced by a flag that the following serial step reads. • Also seen in Valkey (valkey-114): 3789b29e92 2025-06-04 Moves the slot calculation, cross-slot detection and argument count check to the I/O threads. Results travel in the client's slot field and read flags, and transactions store the slot of each queued command. • Also seen in Apache Arrow (arrow-143): 3b61349b3c 2019-01-09 Did this for the conversion of tables to R, where objects can not be allocated in parallel. The message explains why starting each column at once is better than allocating all first. • ab5f66a2e9 2016-12-28 Converts table columns to pandas with several threads. For 1 GB of numbers the message gives 498 ms with one thread and 151 ms with four. • 5f56450f5a 2022-05-17 Loads the children of nested columns in parallel in the Go reader. The message reports a read of more than 600 columns that took just over an hour before and about 11 minutes after. • Also seen in V8 (v8-184): 739f6d2b1f 2024-06-26 Weak links to dead objects are sorted into simple and special ones while marking. The simple ones are cleared by a parallel job, which shortens the pause. Its option was on by default. • e5aac2a6d4 2024-07-10 A parallel job sorts out the special ones whose target is alive, so the main thread sees only those that must be cleared. • b1ea3fc1db 2025-02-24 Handles to objects of the embedding program are freed in parallel by block, and what is left to do for a block follows afterwards. TodoMVC-jQuery took 0.1% to 1.3% less time. Off by default at first, on by default four days later in afc66ac24c.

### mold-090 — Overwrite the existing output file instead of creating a new one
Lens: io · Source: mold
Principle: If the previous output still exists, open it, set the new size and write into it. Its pages are already in the page cache and its blocks are allocated. Work under a temporary name and rename at the end, so an interrupted run leaves no broken file under the final name.
Why it is faster: A new file makes the file system allocate and account for each page on first write. Those costs are largely serial inside the kernel and do not shrink with more threads.
Applies elsewhere: Web / backend: Rewrite cache files in place under a lock if readers can tolerate it. • Native / systems: Good for build artefacts and database rebuilds. • Audio / DSP / graphics: Reuse capture and bake files of the same size. • Embedded: Overwrite preallocated files on flash file systems with costly allocation.
Watch out: Hard links to the old file see the new contents, and a crash destroys the old version. Stale bytes survive in every gap that is not written.
Seen in mold: 94b582eb91 2020-11-09 Switched to reusing an existing file after an experiment with preallocation. • 8a41551562 2020-12-24 Renamed the old file to a temporary name, wrote into it and renamed it back. • fe209f3f4c 2022-01-18 Added the fallback to a fresh file and noted that writing to a file in the buffer cache is much faster. • 5e72d88940 2024-08-24 The design notes give the gain as 300 ms for a 2 GiB output. • 1a012dda4d 2024-12-24 Checked the kernel version, because newer kernels allow writing to a running executable.

### mold-091 — Move the deletion of a large old file off the critical path
Lens: io · Source: mold
Principle: Unlinking a big file makes the file system free all its blocks and cached pages. Open the file first and then unlink it: the name disappears at once, and the space is released only when the descriptor is closed, in the background or at process exit.
Why it is faster: The time to free is proportional to file size and is spent inside the system call. Holding a descriptor postpones it to a moment nobody waits for.
Applies elsewhere: Web / backend: Rotate logs and drop old snapshots this way. • Native / systems: Useful for build outputs, database segments and temporary files. • Audio / DSP / graphics: Replace large captures without a pause. • Embedded: Truncate old files in small steps from an idle task.
Watch out: The space stays in use until the close, so a nearly full disk may not fit both files. The descriptor must not leak into long-lived children.
Seen in mold: e75d206cb9 2020-10-24 Unlinked the old output and closed its descriptor on a background thread. • 262bf67b20 2022-12-17 Kept the old file open across the unlink, so that its blocks are not released synchronously.

### mold-094 — Compare one final parallel write with writing ranges in the background
Lens: io · Source: mold
Principle: Writing finished ranges while others are still being computed looks like free overlap, but it competes for memory bandwidth and kernel locks. Building the output in anonymous memory and writing it at the end is the simple alternative. Measure both at small and large sizes.
Why it is faster: Writers that run beside computing threads take cores and bandwidth from them, and the kernel handles concurrent writes to one file with shared locks. Which effect wins depends on output size and storage.
Applies elsewhere: Web / backend: Compare streaming a generated file with writing it once at the end. • Native / systems: Relevant for archivers, linkers and database dumps. • Audio / DSP / graphics: Try writing rendered frames in batches rather than per tile. • Embedded: Batch flash writes instead of mixing them with computation.
Watch out: A final write needs the whole output in memory. The choice should be measured again after changes to either phase.
Seen in mold: 001ab16553 2026-09-03 Wrote ranges in the background as soon as they were final, to hide a write phase of about 70 ms in a 773 ms link. • eae1e0f045 2026-12-21 Returned to a single final write; the copy phase of a Chromium debug link went from 5.7 s to 4.8 s, while a small release link got about 60 ms slower.

### mold-096 — Recognise the same file by device and inode before parsing it
Lens: io · Source: mold
Principle: The same file is often reached through several paths and links. Compare the device and inode numbers, which the size query returns anyway, before reading or parsing. Resolve canonical paths only when a name is really needed, and per directory, not per file.
Why it is faster: Resolving a path costs a system call per component. An inode pair is 16 bytes and comes with a call that is made in any case.
Applies elsewhere: Web / backend: Detect duplicate uploads or templates by file identity first. • Native / systems: Include guards, module loaders and backup tools do this. • Audio / DSP / graphics: Avoid loading one texture twice through different links. • Embedded: Use the directory-entry address as file identity on simple file systems.
Watch out: Inode numbers can be reused after deletion and are unreliable on some network file systems. Files must not change during the run.
Seen in mold: 13197b28ad 2026-10-03 Deduplicated libraries by device and inode, removing 9.6 ms of a 24 ms step. • 1035783645 2026-10-03 Resolved real paths only when they could matter, saving 2.3 ms of a 15 ms step. • 1ec54c576f 2026-10-02 Resolved each directory once and reused the result for its files, saving about 7 ms.

### mold-097 — Encode clustered positions as a base plus bitmaps
Lens: compression · Source: mold
Principle: Sorted, aligned positions that come in dense runs need far less than one word each. Write one position in full, then words whose bits say which of the following slots are present. The lowest bit tells an address from a bitmap, since aligned addresses are even.
Why it is faster: One 64-bit word describes up to 63 positions. A smaller table means less I/O and fewer page faults, and decoding is a loop over set bits.
Applies elsewhere: Web / backend: Store sets of active row ids in blocks of bitmaps. • Native / systems: Used for relocation tables, garbage-collector maps and postings. • Audio / DSP / graphics: Encode sparse updates of a tile map or parameter bank. • Embedded: Describe the words of an image that need relocation at boot.
Watch out: Isolated positions cost a full word each and gain nothing. Unaligned positions need a separate list. Measured for this catalogue on a Ryzen 9 7900X: isolated positions still cost 8 bytes, against 2 as variable-length differences; decoding clusters of about six ran at 0.32x to 0.84x of plain words.
Seen in mold: bd6afa1b23 2022-01-14 Emitted relative relocations in this packed form; the message puts the result at typically less than a tenth of the regular table. • 07a480c43c 2022-02-05 Sped up building it by relying on input that is already sorted.

### mold-098 — Give the shortest codes to the most frequent entries
Lens: compression · Source: mold
Principle: In a format with variable-length integers, the numbering of a table is free to choose. Count the references and number the entries by falling frequency, so the most used ones fit in one byte.
Why it is faster: References are far more numerous than table entries, so one byte saved per reference adds up. Less data also means less to copy, compress and load.
Applies elsewhere: Web / backend: Number the fields of a message schema by frequency. • Native / systems: Useful for bytecode, dictionaries and debug formats. • Audio / DSP / graphics: Order palette or material indices by use before entropy coding. • Embedded: Give frequent telegram types the one-byte ids.
Watch out: It needs a counting pass before output. With fewer than 128 kinds every order gives one byte, so there is nothing to gain.
Seen in mold: 45fcff9055 2026-12-20 Gave one-byte codes to the most common declaration types per unit, saving 62.4 MB for ClickHouse and 47.0 MB for TensorFlow. • 0370e7f1b3 2022-01-08 A related choice of a shorter encoding: jump table entries of 8 instead of 16 bytes when lazy binding is off.

### mold-101 — Finish the work in a child process and let the parent exit at once
Lens: platform · Source: mold
Principle: A process that has mapped gigabytes needs a long time to die, because the kernel must tear down its mappings. Fork at startup, work in the child, and let the parent wait on a pipe. When the output is complete, the child sends one byte and the parent exits with success while the child is still being cleaned up.
Why it is faster: The caller waits only for the parent, which owns almost no memory. The teardown still costs the same CPU time, but it no longer sits on the critical path of the build.
Applies elsewhere: Web / backend: Acknowledge a job when its result is durable, and clean up afterwards. • Native / systems: Suited to compilers, linkers and other short commands with large mappings. • Audio / DSP / graphics: Let an exporter report success before it frees its scene. • Embedded: Send the response first and release buffers after it.
Watch out: Resource limits and memory accounting see a process that outlives its command, so a following job may compete with it. Offer a switch to turn it off, and fork before threads exist.
Seen in mold: f5ea9cc9b6 2020-12-19 Introduced the child process and the pipe notification. • 4f46edac0c 2021-01-09 Moved the logic into its own file with a clean interface. • 5e72d88940 2024-08-24 The design notes say that exiting takes a few hundred milliseconds for a large mapped output. • a5b00341ac 2026-09-02 Ported it to the Mach-O linker, hiding about 100 ms.

### mold-102 — Give input pages back in parallel before the process ends
Lens: platform · Source: mold
Principle: Unmapping at process exit runs on one thread. If the teardown time matters, tell the kernel from many threads that the mapped file pages are no longer needed. The same can be done shard by shard as a pass finishes with them.
Why it is faster: Dropping the page-table entries for gigabytes is work proportional to the number of pages. Issued from many threads over separate ranges it runs concurrently, and it can overlap the last computing pass.
Applies elsewhere: Web / backend: Release large file mappings from a worker before finishing a batch job. • Native / systems: Use it in tools that map many inputs and must exit quickly. • Audio / DSP / graphics: Drop decoded source assets while the last stage runs. • Embedded: Not applicable without virtual memory.
Watch out: On private writable or anonymous memory this advice destroys the data. Later accesses to a file mapping simply fault again, which is slow but correct.
Seen in mold: 0086e97e8d 2026-07-09 Dropped all input mappings from worker threads; linking a Chromium debug build without the child process went from about 4.55 s to 4.05 s. • 2e6f38a0d9 2021-04-26 Unmapped each output shard right after hashing it, which saved about 30 ms for a 2 GiB output. • 641e7c2b05 2024-03-09 Changed that to advice without unmapping, which was slightly faster.

### mold-104 — Compare variants in rotating order and reject disturbed samples
Lens: observability · Source: mold · Also: ispc, Stockfish
Principle: Small improvements vanish in noise if one version is measured after the other. Warm up, alternate the variants in changing order, compare medians, and record the load of the machine. Throw away samples during which something else was running.
Why it is faster: Clock speed, page-cache state and background jobs drift over minutes. Interleaving spreads the drift over all variants, so changes of about one percent can be trusted.
Applies elsewhere: Web / backend: Use the same scheme for load tests of two builds. • Native / systems: Record user and system time as well, not only wall time. • Audio / DSP / graphics: Alternate A and B on the same frame sequence. • Embedded: Fix the clock and log the temperature next to the timing.
Watch out: Use the same criterion for rejecting samples in all variants. A better median on one machine may not hold for other core counts. Use several processes for each build too, since memory placement stays fixed within a process and can favour one build in all repetitions.
Seen in mold: 9c7f14afdf 2026-09-09 Documented this protocol; one comparison accepted 189 samples and rejected 55 because more than one other core was busy. • 5cdc761746 2022-10-22 Printed the bytes occupied by thunks among the built-in statistics, so that the effect of a change can be read off directly. • 594b03674d 2026-07-25 Reported medians of ten interleaved runs for wall, user and system time, which made a change of 0.3% visible. • Also seen in ispc (ispc-075): e64b6e4ce2 2026-10-22 The comparison script runs three processes per build by default, alternating between the builds, and keeps for each case the median of the fastest process. The message says that repetitions in one process agree to about 0.1%, while timings can shift between processes. • a0116926c5 2026-10-22 Builds each benchmark once per target. Before, a binary for several targets had dispatched at run time, so only the best instruction set was measured. • Also seen in Stockfish (stockfish-143): cb4ac4221e 2014-04-27 Changes an "if" to "else if", gains almost 3% in the benchmark, and notes that the gain vanishes in another test. • 88fe5abc36 2026-12-12 Gives a table with several compilers and processors for one change; it contains gains and losses. • bc079c46a9 2026-07-06 Handles a regression of one compiler version by rewriting a condition: +1.69% there, and +0.31% without certainty for another compiler.
