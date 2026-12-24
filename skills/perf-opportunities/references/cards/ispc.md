# ispc — technique cards (22)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### ispc-NNN " ispc.md

### ispc-001 — Give each lane its own histogram and its own part of the input
Lens: algorithms · Source: ispc
Principle: Lanes that count into one table collide. Let every lane walk its own stretch of the input and count into its own table; prefix sums over all tables then give each lane its own output positions.
Why it is faster: No conflict handling is needed in the inner loop, neither for counting nor for writing. The stretches are in order, so a radix sort stays stable. The price is a larger table and random access for each lane.
Applies elsewhere: Web / backend: Count in several workers with private tables, then merge. • Native / systems: Parallel radix sort and hash partitioning. • Audio / DSP / graphics: Image histograms with several tables to avoid stalls on repeated values. • Embedded: Two tables on a dual-core part.
Watch out: The tables take lanes × tasks × 256 entries; for short inputs, clearing and summing them costs more than the sort. Reads and writes per lane are gathers and scatters. Measured for this catalogue on a Ryzen 9 7900X: on one thread it ran at 0.16-1.34x of a plain pass; it paid with threads as lanes, 2.41-4.70x for 8 million keys on 8 threads
Seen in ispc: f2452f040d 2013-06-24 First version of the radix sort example: tasks and the lanes in each task have their own 256-entry histograms and their own part of the input; prefix sums over all of them give the output positions.

### ispc-003 — Continue after a change instead of starting the scan again
Lens: algorithms · Source: ispc
Principle: A rewrite of one item rarely affects items already passed. Step the iterator forward before the current item is changed, then carry on, and run the whole pass again only if later results need it.
Why it is faster: Restarting from the beginning after each change makes a list with many changes quadratic. A single forward pass is linear, however many items change.
Applies elsewhere: Web / backend: DOM or text clean-up that rescans after each fix. • Native / systems: Peephole optimisers, garbage collection of lists, rule engines. • Audio / DSP / graphics: Merging adjacent clips on a timeline. • Embedded: Coalescing free blocks in one sweep.
Watch out: If a rewrite can enable another one further back, use a worklist with the affected items, or repeat the full pass until nothing changes. A rewrite that deletes the next item needs care with the iterator. Measured for this catalogue on a Ryzen 9 7900X: with 300 instructions and few changes, repeated passes ran at 0.63-1.38x of restarting; a worklist was 1.06-12.5x faster than repeated passes
Seen in ispc: 08f306c62c 2023-03-07 Removes the restart after each successful rewrite from several optimisation passes; the iterator now moves on before an instruction is processed. • 82fb3335b9 2023-03-07 Does the same in the pass that improves memory operations. • 9163406244 2023-03-07 Does the same in the pass that merges gathers, and skips an instruction that was already handled as part of a group. The titles speak of reduced complexity; no timings are stated.

### ispc-005 — Build a short list per tile before the work per element
Lens: algorithms · Source: ispc
Principle: If each element of a grid has to consider many objects but few reach any given tile, test the objects against the whole tile once and let its elements walk only the short list.
Why it is faster: The cost per element falls from all objects to the few near its tile. The test against the tile’s bounds is done once for hundreds of elements, runs well on many objects at a time, and can end early when a first cheap condition excludes all of them.
Applies elsewhere: Web / backend: Map labels or hit testing with a grid of candidates. • Native / systems: Spatial joins, block range indexes, rule matching with a prefilter per batch. • Audio / DSP / graphics: Tiled lighting, collision broad phase, notes active in a block. • Embedded: Zones for sensors before the exact check.
Watch out: The bounds must never exclude an object that matters. Tiles with a wide range of values keep long lists, and very small tiles spend more on the lists than they save.
Seen in ispc: f8f25a11b6 2011-09-30 Deferred shading example: computes the depth range of each tile, tests all lights against the bounds of the tile in vector form with an early exit after the depth test, packs the hits into a list, and shades the pixels with this list. A second path refines tiles step by step and passes the lists on to four sub-tiles.

### ispc-006 — Ship the standard library compiled and load only what is used
Lens: caching · Source: ispc · Also: CPython
Principle: If every run parses and processes the same large library text, do it once when the product is built. At run time load the result and take only the functions the program refers to.
Why it is faster: For small programs the library was most of the work. The precompiled form skips parsing and type checking, and linking on demand keeps unused functions out of all later passes.
Applies elsewhere: Web / backend: Precompiled templates, bytecode caches, start-up snapshots. • Native / systems: Precompiled headers and modules, prepared statements. • Audio / DSP / graphics: Shader caches and precompiled kernels. • Embedded: Tables generated at build time instead of at boot.
Watch out: Reading the prebuilt file has a cost of its own, which can dominate for small files loaded from inside a large binary. Rebuild the file when the library or the format changes. Measured for this catalogue on a Ryzen 9 7900X: when a tenth of the library was named, it was only 1.03-1.11x faster than loading the whole compiled library. Linked into the executable as constant data they need no search, no file access and no test of times.
Seen in ispc: 3e03dffa8b 2024-07-16 Precompiles the standard library to bitcode for each target and links it on demand. docs/design/TargetRedesign.md gives the reduction of compile time on Linux as 0.7 to 75.6%, median 31.3%. For Windows builds with embedded resources its table also has a loss of 5.5%. The release notes say 5 to 60%, most for small programs. • 41d3f1e6f1 2026-12-09 Loads target bitcode lazily, so that only the bodies of linked functions are read. • Also seen in CPython (cpython-040): 28b7c05131 2013-03-21 The module with the build settings no longer parses two large files when it is loaded; a module with the finished values is written during the build. The start became 20 % faster. • Also seen in CPython (cpython-178): cbeb819710 2021-09-15 Some modules needed at start are built in as data; the message gives about 15 % for the start with all of its modules built in. At that time the option was still switched off by default. • 1cbaa505d0 2021-11-10 In a second step, these modules became complete objects in the program that need not be decoded; 10 % or more for an empty program on Unix-like systems. • 15d4c9fabc 2023-09-08 The second step was switched off again in 2023. Its remaining parts were cleared away later.

### ispc-008 — Rotate and shift lanes with one shuffle whose pattern comes from a table
Lens: lookup-tables · Source: ispc
Principle: A shuffle with run-time indexes can do any rotation. Keep the index vectors for all rotation amounts in a small table, or compute them, and use a single shuffle.
Why it is faster: The general way stores the vector twice into memory and reads it back at an offset, which stalls because the load spans two recent stores, or moves lane by lane. A table load and one shuffle have a fixed short cost and stay in registers.
Applies elsewhere: Web / backend: WebAssembly SIMD swizzle with a table of masks for unaligned tails. • Native / systems: Byte shuffles for parsers and decoders with tables indexed by a mask. • Audio / DSP / graphics: Circular delay lines held in registers. • Embedded: Table lookup instructions of NEON and Helium.
Watch out: Tables occupy cache and must be loaded. Where the vector is wider than the shuffle of the machine, the gain disappears; the commits leave some widths on the generic code. A rotation by a constant needs no table. Measured for this catalogue on a Ryzen 9 7900X: computing the pattern (0.88-1.09x of the table) or loading a window from one short row (0.99-1.10x) was as fast
Seen in ispc: 590da0adf7 2025-06-18 AVX-512: implements the library rotation by a shuffle, with a table of index vectors for each rotation amount. The message says that most targets and types win 20 to 90%, and that the others use the previous generic code. • 8846ac1d0d 2025-06-26 Does the same for shifting across lanes: a shuffle and then a select that puts zero into lanes whose source lies outside the vector.

### ispc-018 — Let a float subtraction normalise small half-precision numbers
Lens: cpu-microopt · Source: ispc
Principle: To widen a 16-bit float, shift its bits and correct the exponent. For subnormal inputs, set the exponent one too high and subtract that power of two as a float: the hardware shifts the fraction for you.
Why it is faster: The alternative counts leading zeros and shifts by a different amount per value, which is slow in vector code. One subtraction and two selects treat all cases alike.
Applies elsewhere: Web / backend: Decoding half-float columns or model weights without hardware support. • Native / systems: Vertex, image and tensor formats on older instruction sets. • Audio / DSP / graphics: HDR textures, G-buffers. • Embedded: Cores with a float unit but no half conversion.
Watch out: The trick needs a full float unit that adds and subtracts exactly here, which holds for all operands used. Where the processor has a conversion instruction, use that instead. Measured for this catalogue on a Ryzen 9 7900X: the conversion instruction was 3.27-3.81x faster; one number at a time, a table of 65,536 entries was 1.42-5.62x faster
Seen in ispc: 10c5ba140c 2012-03-21 Replaces the library conversion from half to float by this method, credited to @rygorous, and switches the deferred shading example to it. The title says “much more efficient”; the faster variant used there before did not handle subnormals. • 1867b5b317 2012-01-24 Uses the conversion instructions of AVX2-class targets where they exist.

### ispc-019 — Narrow to half precision with one multiplication by a power of two
Lens: cpu-microopt · Source: ispc
Principle: Multiplying by a small power of two moves the exponent into the target range, and for tiny values the multiplication itself does the shift into subnormals. Round by an addition, clamp, then shift the bits into place.
Why it is faster: Normal and subnormal results share one path, without variable shifts or branches. Only infinity and NaN are chosen by a select.
Applies elsewhere: Web / backend: Compact storage of embeddings and sensor data. • Native / systems: Image and tensor writers on machines without the conversion instruction. • Audio / DSP / graphics: Writing HDR render targets. • Embedded: Sending measurements at 16 bits over a slow link.
Watch out: The rounding step in the snippet is a generic form, not the one of the library code. Subnormal results are rounded twice and can differ by one unit from exact rounding. It also fails if the processor flushes subnormals to zero, since tiny results pass through them. Measured for this catalogue on a Ryzen 9 7900X: the conversion instruction was 2.33-9.77x faster where the processor has it
Seen in ispc: 3bb2dee275 2012-03-22 Replaces the library conversion from float to half by a branch-free version from @rygorous. • 7e18f0e247 2012-03-23 Does the clamp with a float minimum, because SSE2 has no minimum for signed 32-bit integers; a comment counts 23 instructions against 21 for the version with intrinsics.

### ispc-025 — Detect an overflowing product from its halves instead of dividing
Lens: cpu-microopt · Source: ispc
Principle: A saturating 64-bit multiplication does not need the test a > MAX / b. If both upper halves are non-zero the product is too large; otherwise at most one cross product decides.
Why it is faster: A 64-bit division costs tens of cycles and has no vector form. Splitting into 32-bit halves needs only multiplications, shifts and compares.
Applies elsewhere: Web / backend: Money and quota calculations in 64 bits. • Native / systems: Size calculations before an allocation; compilers offer an overflow flag for scalars. • Audio / DSP / graphics: Fixed-point gain with saturation. • Embedded: 32-bit cores without a wide divide.
Watch out: If the hardware gives the upper half of the product or an overflow flag, that is simpler still. The snippet is the unsigned core; the signed version needs different limits for each sign. Measured for this catalogue on a Ryzen 9 7900X: one product at a time it ran at 0.17-1.05x of a division and mostly lost to the overflow flag; use it in vector lanes
Seen in ispc: c2e05e2231 2014-02-28 Replaces the division in the signed 64-bit saturating multiplication by work on 32-bit halves of the absolute values, then clamps and applies the sign.

### ispc-032 — Resolve missing parts from the specific module, then from its parent
Lens: compiler-build · Source: ispc
Principle: Variants of a module mostly share their content. Store in each variant only what differs and name a parent; at link time go up the chain until nothing is missing.
Why it is faster: The shared parts exist once, on disk, in caches and in the build. A program that finds everything in the first module never opens the others.
Applies elsewhere: Web / backend: Locale files that fall back from region to language to default. • Native / systems: Kernels for instruction sets with a generic fallback, layered configuration. • Audio / DSP / graphics: Shader permutations that share common stages. • Embedded: Board support packages with a common base.
Watch out: A specific part that calls a generic one must get the most specific version of it. Decide what counts as missing carefully: parts that are needed only in a later step must be linked too. Measured for this catalogue on a Ryzen 9 7900X: loading took longer, 0.32-0.71x of the speed of a complete module, because the whole chain of parents is read; it saves storage
Seen in ispc: 6e3fda54aa 2025-01-14 Links the module of the requested target first and continues with more generic targets while used functions are unresolved. At that commit only four NEON targets had a parent. • a157db3eb2 2025-11-12 Builds the standard library once per family of targets with the same width instead of once per target. docs/design/TargetRedesign.md gives 334 MB before and 250 MB after for these files; the release notes give about 30% for the whole binary. • 3bb6587c5a 2025-12-02 Extends the families to the NEON targets, which saves 12 files.

### ispc-033 — Remove what nothing reaches before the expensive passes
Lens: compiler-build · Source: ispc
Principle: Everything removed at the start is work saved in each later step. Mark from the real roots what is reachable, including helpers a later step may need, and drop the rest first.
Why it is faster: The cost of a pipeline is about its input size times the number of steps. Marking is one linear walk. Counting uses is not enough, since unused things that use each other keep each other alive.
Applies elsewhere: Web / backend: Tree shaking before minification. • Native / systems: Query planners that drop unused columns first, link-time section removal. • Audio / DSP / graphics: Render graph passes whose output nobody reads. • Embedded: Section garbage collection in the linker.
Watch out: Things reached only by name, by a later step or from outside must be listed as roots, or they disappear. Measured for this catalogue on a Ryzen 9 7900X: with every part reached it gained nothing, 0.91-1.14x
Seen in ispc: ee7e367981 2012-05-05 Runs global dead code removal early and lists the helper functions that later passes need, so that these stay. The message gives 15 to 20% less compile time for simple programs and about 2% for a very large one. • 5993554237 2026-12-09 Computes liveness from the real roots. Before, groups of helpers were kept by uses from other kept helpers, and an empty kernel carried up to 175 function bodies through the pipeline.

### ispc-037 — When lanes only leave a loop, clear them straight from the live mask
Lens: simd · Source: ispc
Principle: A general “break” for lanes keeps extra masks of who left and merges them later. If the condition does nothing else than leave the loop, the live mask can simply lose those lanes.
Why it is faster: The bookkeeping of a second mask, its merge and the tests around an otherwise empty block all go away. What remains is one and-not per iteration, which is also easy for the compiler to keep in a register.
Applies elsewhere: Web / backend: Batched retries: remove finished items from the active set at once instead of marking and sweeping. • Native / systems: Lockstep searches over many keys, batched hash probes. • Audio / DSP / graphics: Fractals, ray marching, iterative solvers per pixel. • Embedded: Polling several channels until each is ready.
Watch out: Only valid if nothing else happens in the leaving branch. A loop that stops early once no lane is live still needs its own test. Measured for this catalogue on a Ryzen 9 7900X: it gained 1.01-1.10x where all lanes left soon and 0.96-1.07x otherwise
Seen in ispc: f06caabb07 2012-06-06 Special case for a per-lane `if` whose body is a single `break`: the execution mask is updated directly. The message gives Mandelbrot at 7.1x on AVX against 5.8x before, and notes that it is not clear why the general path does not produce equivalent code.

### ispc-038 — Skip the blend for values that lanes switched off outside cannot see
Lens: simd · Source: ispc
Principle: A masked write must keep the old value of inactive lanes only if someone can still read it. For a variable born inside the region, the lanes that were already off on entry never matter.
Why it is faster: Keep two masks: lanes off since entry and lanes off through control flow inside. While the inner mask is full, a local assignment is a plain move. That saves the blend and also the dependency on the old value, so more code can be simplified.
Applies elsewhere: Web / backend: Build a new row freely in a local buffer and check permission or validity only at the final write. • Native / systems: Masked AVX-512 or SVE code: use unmasked operations for temporaries, a masked one for the result. • Audio / DSP / graphics: Shader temporaries inside a conditional block. • Embedded: Work on a private copy, guard only the commit.
Watch out: Operations that can fault, or that produce slow values in inactive lanes such as subnormals, may still need the mask. After a conditional inside the region the inner mask is no longer full. Measured for this catalogue on a Ryzen 9 7900X: with few items in the costly steps it ran at 0.87-1.24x of the version with all blends
Seen in ispc: a89e26d725 2011-10-10 Keeps the mask passed into a function apart from the internal mask that only follows control flow inside it. Assignments to variables declared in the function use the internal mask, so they become moves instead of blends whenever that mask is full, even if the caller’s mask was not. Globals, statics and reference parameters still use the full mask.

### ispc-039 — Use load, blend, store instead of a masked store where the whole vector is yours
Lens: simd · Source: ispc
Principle: A partial write can be done as a full read, a select and a full write if all lanes of the location are private and valid memory. Then the compiler can keep the variable in a register.
Why it is faster: A masked store is an opaque memory write, slow or emulated element by element on some processors, and it forces the variable to live in memory. Load, select and store are ordinary operations that the optimiser can remove completely for a local variable.
Applies elsewhere: Web / backend: Update a whole small record at once instead of field by field behind conditions. • Native / systems: Vector code on machines with no or slow masked stores. • Audio / DSP / graphics: Per-lane accumulators in ray or pixel loops. • Embedded: Read-modify-write of a whole word instead of several byte writes.
Watch out: Never do this on memory that another thread may write, or that may end inside the vector: the inactive lanes are really written back. Measured for this catalogue on a Ryzen 9 7900X: in a native build it only tied with a masked store on a long array, 0.89-0.98x; the gain is in reading the same vector back soon
Seen in ispc: c86128e8ee 2011-09-07 AVX: goes back to a blend instead of a masked store when possible. The masked store calls kept values out of registers, which led to a lot of unnecessary stack traffic. • 3bf3ac7922 2012-01-17 Limits this to stack-allocated per-lane variables. Before, the blend read past the end of an array in the last partial iteration. • 1502593050 2026-01-08 Brings back the extension to members of structures, which had been reverted. The release notes give up to 53% improvement for it on targets without hardware masked stores, such as NEON and SSE4. • dbdc693011 2026-01-16 Follow-up fix that prevents blend stores larger than the destination.

### ispc-042 — Fill the lanes from a small square tile instead of a long row
Lens: simd · Source: ispc
Principle: The lanes of one vector should do the same thing. Neighbours in a compact block of a grid are closer together than a row of the same count, so they agree more often on branches and memory.
Why it is faster: Sixteen points as 4×4 span three steps in each direction, as a row they span fifteen. Conditions that follow the data split fewer groups, and lookups touch fewer different cache lines. In return, reads and writes along the row are no longer one contiguous access.
Applies elsewhere: Web / backend: Map tiles and image processing in workers: square jobs instead of long strips. • Native / systems: Matrix and grid codes, spatial joins over cells. • Audio / DSP / graphics: Ray tracing packets, rasterisers, noise functions. • Embedded: Image sensors processed in blocks that match a small cache.
Watch out: For work without branches and lookups the row order is better, because it loads and stores whole vectors. The order of processing changes, so the body must not depend on it. Measured for this catalogue on a Ryzen 9 7900X: over rows it gained only 1.00-1.10x, and ran at 0.88-0.91x where all points left soon
Seen in ispc: 8bc7367109 2011-11-30 Introduces `foreach_tiled` next to `foreach`. The performance guide says that a gang of 16 walks a 2D range in 4×4 tiles, and that the ray tracer example is 20% faster with it than with `foreach`, because the rays of a group visit more coherent regions of the scene.

### ispc-043 — Run the body once per distinct value, with all lanes that share it
Lens: simd · Source: ispc
Principle: When lanes carry a key such as a function, a material or a table, take the key of one lane, find all lanes with the same key, and do the work for them together with a single scalar key.
Why it is faster: Inside the body the key is the same everywhere, so a call is one direct call, a table access one scalar load and a broadcast, and a branch on it a real branch. The number of rounds is the number of different keys, not of lanes.
Applies elsewhere: Web / backend: Group a batch of requests by tenant or prepared statement before running them. • Native / systems: Indirect calls from vector code, virtual dispatch over mixed object arrays. • Audio / DSP / graphics: Shading by material, voices by instrument. • Embedded: Handling queued messages by type.
Watch out: With all keys different, this is a loop over lanes with extra compares. Keys that are not equal to themselves, such as NaN, would never leave the list. Measured for this catalogue on a Ryzen 9 7900X: with eight kinds at random it ran at 0.49-0.91x of the order of arrival; sorting by kind first was usually faster if answers may wait
Seen in ispc: 3bc66136b2 2012-06-20 Adds `foreach_unique`: the body runs once per distinct value of an expression, with the lanes that have that value switched on and the value available as a scalar. • eb27a58feb 2022-04-05 Gets the value of the chosen lane by a load and an extract.

### ispc-047 — Merge scattered reads into a few wide loads and shuffles
Lens: simd · Source: ispc
Principle: If the offsets of several indexed reads are known relative to one base, sort them, cover them with as few wide loads as possible, and pick the elements out of the registers.
Why it is faster: Loads are limited per cycle and per element reads waste most of each cache line access. Records with several fields give the best case: reading x, y and z for all lanes touches one dense block, which a few loads cover completely.
Applies elsewhere: Web / backend: Combine many small range requests to a file or object store into few larger ones. • Native / systems: Page readers that merge near offsets, vectored reads. • Audio / DSP / graphics: Reading four neighbours for bilinear filtering with one load. • Embedded: Burst reads from external memory.
Watch out: A wide load reads the gaps between the elements too. The width must not run over the end of the object: a block that is only partly used near its end may reach an unmapped page, so limit gaps and unused tails. The snippet does not check this.
Seen in ispc: 73bf552cd6 2012-02-10 Breaks gathers into 1, 2, 4 or 8-wide loads followed by shuffles, and also plans the reads of several gathers together if no write lies between them, which helps with records stored one after the other. At that commit only for gathers of 32-bit elements with all lanes on. • 3faea6a883 2026-12-04 Later fix of the sign extension of offsets in this pass.

### ispc-048 — Check at run time whether all lanes want the same elements
Lens: simd · Source: ispc
Principle: If the lanes often read the same place and many reads depend on one index, one equality test can replace all those gathers by scalar loads. Give the test up once it has failed.
Why it is faster: Eight gathers of eight lanes are 64 loads; with one common index they are 8 loads and broadcasts. Coherence usually only decreases over the life of a group, so a remembered failure avoids paying for the test again.
Applies elsewhere: Web / backend: A batch of requests that all ask for the same key: fetch once. • Native / systems: Hash probes from sorted or clustered input. • Audio / DSP / graphics: Low-resolution volumes or textures magnified on screen. • Embedded: Several channels sharing one calibration entry.
Watch out: The history shows both outcomes: the gain depended on the data, and on another vector width the path was a loss. Keep it only with measurements on your data. Measured for this catalogue on a Ryzen 9 7900X: with rays in different cells it gained nothing, 0.94-1.11x; testing at every step beat giving up after a failure by 1.14-1.46x
Seen in ispc: d7662b3eb9 2011-08-17 Volume rendering example: tests whether all lanes sample the same voxel and then does 8 scalar loads instead of gathers; after the first failure the test is not repeated. The message gives about 10% with the low-resolution data set and basically no difference with the high-resolution one. • 0b2febcec0 2011-12-09 Removes this path again and switches the example to AVX; the message says that both changes gave a performance benefit.

### ispc-050 — Build a wide shuffle from permutes of both halves and a select
Lens: simd · Source: ispc
Principle: If the machine permutes only half of the vector at once, permute both source halves with the same indexes and select per lane by the top index bit.
Why it is faster: Two permutes and one select per output half replace an extract and an insert for every lane. The permute instruction looks only at the low index bits, so the indexes need no preparation, and the compare for the select is one more instruction.
Applies elsewhere: Web / backend: 32-entry byte tables from two 16-entry swizzles. • Native / systems: Table lookups larger than one register in AVX2 and NEON. • Audio / DSP / graphics: Wavetables of 16 or 32 points held in registers. • Embedded: Combining two small table instructions.
Watch out: The cost grows with the number of source pieces; from about four pieces on, a store and a gather can win. Fixed patterns usually have a cheaper special sequence. Measured for this catalogue on a Ryzen 9 7900X: zeroing indexes outside each piece and joining with OR ran at 0.68-1.13x of its speed; from 64 bytes the AVX-512 byte permutation was up to 2.4x faster
Seen in ispc: fa549ddea1 2026-04-09 Does this for 32-bit shuffles of 16 lanes on AVX2, and builds the shuffle of two vectors from two single ones and a select. The title says “massively speed-up”; the message gives no figure. • b8eb4f3f44 2025-06-07 AVX-512: picks a suitable permute instruction for each element type and width instead of extracting and inserting. For 32 and 64 lanes of wide elements it goes through memory with a gather.

### ispc-051 — Test whether all lanes are equal by comparing them with one lane
Lens: simd · Source: ispc
Principle: All values are equal exactly if each equals one chosen value. Take the first active lane, broadcast it, compare once, and treat inactive lanes as equal.
Why it is faster: A loop over lanes has a data-dependent number of steps and moves each value out of the vector. The broadcast form is one extract, one compare and one mask test for any width.
Applies elsewhere: Web / backend: Detecting a constant column block before encoding it. • Native / systems: Run-length and constant-page detection, memory filled with one value. • Audio / DSP / graphics: Flat blocks in image compression, silence with an offset. • Embedded: Checking that redundant sensors agree.
Watch out: NaN is not equal to itself. For two or four 64-bit lanes scalar compares may still be best, as the older commit found. Measured for this catalogue on a Ryzen 9 7900X: for 8 numbers, XOR with one lane, a mask and a single zero test was 1.42-1.63x faster; for blocks of 256 and more, four vectors for each exit was 1.13-2.28x faster; on random blocks it ran at 0.63-1.08x of a plain loop
Seen in ispc: 8c534d4d74 2011-08-10 Adds the library function that tests whether a value is the same in all active lanes. • 87cf05e0d2 2011-08-14 For 64-bit elements on the targets of that time, compares extracted lanes as scalars; the message says nearly 2x better than the rotation and vector compare used for 32-bit elements. • e0151a42f3 2025-07-10 Rewrites the generic version: broadcast of the first active lane, one vector compare, and inactive lanes accepted through the inverted mask. The release notes list this function among those with up to 90% speedup on AVX-512.

### ispc-052 — Add up bytes with the instruction for sums of absolute differences
Lens: simd · Source: ispc
Principle: The absolute difference to zero is the value itself. So the instruction that sums absolute byte differences adds eight unsigned bytes into a wide lane without overflow.
Why it is faster: Adding bytes the plain way first widens them, which doubles or quadruples the number of vectors, and then reduces in several steps. Here one instruction does the widening and most of the reduction.
Applies elsewhere: Web / backend: Relaxed or pairwise-add WebAssembly SIMD instructions for the same purpose. • Native / systems: Vectorised popcount, checksums, counting matches by summing −1 masks. • Audio / DSP / graphics: Image brightness, box filters on 8-bit samples. • Embedded: Dual or quad accumulate instructions of a DSP.
Watch out: Signed bytes must be shifted to unsigned first and the offset taken off at the end. Measured for this catalogue on a Ryzen 9 7900X: for 100 bytes it tied with 16-bit sums widened at the end, 0.97-1.11x
Seen in ispc: b6df447b55 2013-07-25 Adds the sum over lanes for 8 and 16-bit values; the 8-bit one uses the x86 sum of absolute differences against zero where available. • b74ee9c4c9 2021-04-14 Uses the across-lane reduction instructions of 64-bit Arm for sums, minima and maxima.

### ispc-056 — Replace a table by a short polynomial when every lane needs its own entry
Lens: simd · Source: ispc
Principle: A table lookup per lane is a gather, or a series of single loads. A polynomial of moderate degree uses only multiplications and additions, which run on all lanes at once.
Why it is faster: The arithmetic keeps the whole vector busy with cheap operations and needs no cache. One extra compare and select covers the piece of the range that has a different formula.
Applies elsewhere: Web / backend: WebAssembly SIMD, which has no gather. • Native / systems: Unit conversions and curves in vector engines. • Audio / DSP / graphics: Gamma, waveshapers, window functions. • Embedded: Trade table flash for a few multiplications on a core with a float unit.
Watch out: The result is an approximation; check that a round trip still returns the same byte. For one value at a time the table usually wins. The snippet uses the coefficients published in the library. Measured for this catalogue on a Ryzen 9 7900X: one value at a time it ran at 0.33-0.41x of the table; use it in vector lanes, where it was 2.24-2.71x faster than gathers
Seen in ispc: 1f8ac39a97 2025-07-06 Adds the conversion from 8-bit sRGB to float with a degree-5 polynomial and a select for the linear part. The comment gives a relative error of 5e-4, says that a 1 KB table is generally slower on AVX2 and AVX-512 targets, and that a table may be faster on SSE and NEON with a warm cache.

### ispc-072 — Turn a bit gather with a constant mask into a few shifts
Lens: compression · Source: ispc
Principle: Collecting the bits under a mask can be done in log₂(width) steps, each moving some bits by a power of two. All step masks depend only on the mask, so with a constant mask they are constants.
Why it is faster: What remains per value is a shift, an or and an and per step, and steps that move nothing vanish. This also works on every lane of a vector, where a bit gather instruction for scalars would need lanes to be taken out one by one.
Applies elsewhere: Web / backend: Morton keys for tiles, unpacking flags in JavaScript. • Native / systems: Z-order indexes, bitboards, instruction decoding. • Audio / DSP / graphics: Swizzled texture addresses. • Embedded: Rearranging port pins to a contiguous value.
Watch out: For masks known only at run time, computing the step masks costs far more than the steps; use the instruction there. The snippet is the finished result for one mask, not the general method. Measured for this catalogue on a Ryzen 9 7900X: for one number at a time the bit extract instruction was 3.17-6.08x faster where the processor has it
Seen in ispc: 9c706b8911 2026-10-08 Adds the bit deposit and extract functions to the library. • 95818d92c5 2026-10-08 Adds versions for constant masks after the compress and expand methods in Hacker’s Delight, written out in log₂(width) steps so that everything derived from the mask folds away. Where a step allows it, it reduces to one shift, one or and one and, as in hand-written Morton decoding.
