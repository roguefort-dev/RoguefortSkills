# Skia — technique cards (33)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### skia-NNN " skia.md

### skia-001 — Walk a convex shape with one left edge and one right edge
Lens: algorithms · Source: Skia
Principle: A general filler keeps a sorted list of all edges that cross the current row and pairs them up. When the shape is known to be convex, each row crosses exactly one left and one right edge, so the list, the sort and the pairing can go.
Why it is faster: The per-row work becomes two additions and one span instead of a scan and re-sort of an active list. The price is a second filler and the need for a trustworthy convexity flag.
Applies elsewhere: Web / backend: Clip a date range or map viewport against a convex region with two moving borders instead of a general polygon test per row. • Native / systems: In collision or visibility code keep a convex flag on hulls and give them the two-chain walk. • Audio / DSP / graphics: Rasterise circles, rounded boxes and triangles with a left and a right stepper. • Embedded: Small display drivers can fill convex icons with no edge list in RAM.
Watch out: The flag must be right after transforms and clipping: rounding can make a nearly flat convex outline slightly concave. Stepping x by repeated addition gathers rounding error in floating point; use fixed point or restart per edge.
Seen in Skia: a6c7c4803e 2011-10-28 Enabled the convex special case in the scan converter; the message gives about 10% faster for modest ovals and rounded rectangles.

### skia-002 — Join or cancel vertical edges as they are added
Lens: algorithms · Source: Skia
Principle: Clipping and axis-aligned outlines produce many vertical edges on the same x that touch or overlap. Compare each new vertical edge with the last one and extend, shorten or cancel it before it enters the list.
Why it is faster: Every later step (sort, active list, row loop) costs time per edge, so a cheap comparison at build time removes work from all of them. Edges with opposite direction and equal extent cancel completely.
Applies elsewhere: Web / backend: Merge adjacent time ranges with equal state while building a timeline, before sorting or sending it. • Native / systems: Coalesce adjacent free extents or dirty ranges at insert time. • Audio / DSP / graphics: Join touching clip-rectangle borders before building the scan list. • Embedded: Join adjacent flash-erase or DMA ranges as they are queued.
Watch out: The snippet handles touching edges of equal direction and exact cancellation; the project also handles partial overlap of opposite edges. Merging is only valid for edges that carry no other state, such as remaining curve segments. Measured for this catalogue on a Ryzen 9 7900X: with nothing to merge it gave 0.96-1.06x against all edges for each row; a list of live edges (kafka-011) gave 1.13-2.94x there, and both together won
Seen in Skia: afd25f703d 2016-01-30 Added combining of adjoining or overlapping vertical edges in the edge builder: the last edge is extended, shortened or removed. The message says paths outside clips, and sometimes inside, turn into several adjacent or overlapping vertical edges. • 91f36e3262 2022-07-14 Restricted the combining: vertical line edges that came from a curve are never combined, which fixed an assert.

### skia-003 — Drop items that lie wholly past the side that cannot affect the result
Lens: algorithms · Source: Skia
Principle: In a left-to-right sweep, an item to the right of the visible area can never change a visible pixel, because state only flows from left to right. Items to the left still matter, so only one side may be dropped, and it can be done when the list is built.
Why it is faster: The dropped items are never sorted, stepped or compared. One range test per item replaces work on every row it spans.
Applies elsewhere: Web / backend: When replaying a log up to time T, skip events after T at load time but keep all earlier ones. • Native / systems: A sweep over intervals can drop those that start after the query end before sorting. • Audio / DSP / graphics: Drop notes or automation points after the render window; keep earlier ones that set state. • Embedded: Skip display-list entries past the panel edge before they reach the line buffer.
Watch out: It fails for modes in which the far side does matter, such as inverse fills or a walker that needs a closing right edge (the two-edge convex walker). Pass the permission to drop as an explicit flag. Measured for this catalogue on a Ryzen 9 7900X: alone it gave 1.03-2.66x; a list of live edges (kafka-011) gave 1.13-3.52x, and the two add up
Seen in Skia: 31223e0cb7 2015-02-09 Edges wholly to the right of the clip are culled while the edge list is built, controlled by a flag that says whether the right side may be dropped.

### skia-006 — Give rectangles their own entry point through every layer
Lens: algorithms · Source: Skia
Principle: When an inner layer only accepts single rows, a caller that knows it has a rectangle must split it and the next layer must find the repetition again. Add a rectangle call and let each layer handle the uniform middle in one step.
Why it is faster: In an oversampled or run-length representation all middle rows of a rectangle are identical. One row can be computed and repeated by count, which turns work per sub-row into work per rectangle.
Applies elsewhere: Web / backend: Offer a range or bulk call next to the per-row call in a data-access API, down to the storage layer. • Native / systems: Provide fill_range on containers, bitmaps and page tables instead of a loop over set(i). • Audio / DSP / graphics: Carry solid rectangles as rectangles through clip, mask and blend stages. • Embedded: Use the window command of a display controller to send one colour for a whole block.
Watch out: Partial first and last rows need the same rounding as the row path, or seams show. Each new entry point needs a default that falls back to rows, so that layers without a special version still work. Measured for this catalogue on a Ryzen 9 7900X: at 3 x 3 pixels, adding each quarter row won or tied, 2.59-3.27x against 2.69-3.00x; on larger boxes treat only the ends pixel by pixel
Seen in Skia: 967a35d8c5 2011-10-31 Gave the supersampler its own rectangle step: 10% faster antialiased round-rect drawing and 2x faster building of round-rect clips by the message. • 9154eb08ec 2011-10-31 Added a rectangle step to the antialiased clip builder; setting a 640x480 rectangle became 15x faster by the message. • 49eac192fa 2011-12-27 Added an entry point for a rectangle with partly covered left and right columns, so that large clips are not built a quarter scan line at a time: 2x for path clips and 10x or more for rectangle clips by the message.

### skia-007 — Write sorted input straight into the result instead of merging pieces
Lens: algorithms · Source: Skia
Principle: Adding n pieces one at a time with a general union costs a pass over the growing result for each piece. If the pieces arrive sorted and disjoint, the result can be written front to back in one pass.
Why it is faster: The general union is linear in the size so far, which gives n² in total. A direct builder only appends, so the total is linear and one buffer is enough.
Applies elsewhere: Web / backend: Build a merged list of permissions, ranges or segments from an ordered query in one pass. • Native / systems: Bulk-load a sorted map or B-tree from ordered keys instead of inserting them one by one. • Audio / DSP / graphics: Build a run-length mask directly from ordered spans. • Embedded: Turn an ordered list of sector writes into extents in one pass, in a fixed buffer.
Watch out: The order is a precondition: check it in debug builds. Input that overlaps still needs the general union.
Seen in Skia: a069c8ff9a 2011-11-28 Builds an antialiased clip from a region by writing its runs directly from the sorted rectangles; the message says n^2 to n.

### skia-009 — Recognise a simple shape before converting it to the general form
Lens: algorithms · Source: Skia · Also: Mesa
Principle: The outline of a rectangle is the area between two rectangles. Compute both directly instead of building a general outline, stroking it and filling the resulting path.
Why it is faster: The general path needs allocation, joins, an edge list and a fill that finds the four bars again. The direct form is a handful of additions and four fills.
Applies elsewhere: Web / backend: Answer a plain equality query straight from the index instead of the full planner. • Native / systems: Special-case axis-aligned boxes before general polygon clipping. • Audio / DSP / graphics: Draw borders, focus rings and selection frames as bars. • Embedded: Send four window fills to the display instead of a path render.
Watch out: Check every attribute that changes the meaning: join type, dash, rotation, line width of zero. Slightly different pixels can break reference images. A copy without scaling and two triangles that make an upright rectangle are frequent simple cases inside a general drawing routine.
Seen in Skia: 7ff678bc16 2011-04-04 Draws stroked rectangles directly when the join is a miter that a right angle does not cut off. • 5bff8d2030 2011-04-04 Added a switch to turn the new antialiased version off; the message calls it 8x faster and says the pixels differ slightly and are more correct. • Also seen in Mesa (mesa-018): 5a1d3bcf26 2021-05-07 llvmpipe gets a second rasteriser that goes line by line, finds rectangles made of triangles and copies at 1:1, and generates shader code with 8-bit integers in place of floating point. The message gives 2x to 3x for two-dimensional work such as desktops. Later commits correct details, for example ec5abcdd4ec for certain triangle lists.

### skia-011 — Limit the number of grid cells, not only their size
Lens: algorithms · Source: Skia
Principle: A uniform grid with fixed cell size grows with the area it covers, so large surfaces make every query touch more cells. Put an upper bound on the cell count and let cells grow instead.
Why it is faster: Work per item is the number of cells it touches. With a cap that number stops growing with resolution. Coarser cells give a few more false overlaps, which are safe but may cost some batching.
Applies elsewhere: Web / backend: Limit the number of time buckets in a dashboard query and widen the buckets for long ranges. • Native / systems: Cap broad-phase or spatial-hash dimensions and derive the cell size from the world size. • Audio / DSP / graphics: Limit tile counts for light culling or damage tracking on large screens. • Embedded: Fix the grid size at compile time so RAM is constant for every panel size.
Watch out: Too coarse a grid makes everything overlap. Measure both the tracking cost and the quality of the result, here the number of batches. Measured for this catalogue on a Ryzen 9 7900X: with 600 long segments the grid gave 0.17-0.21x against all pairs; sorting by start (duckdb-013) gave 1.71-1.76x there
Seen in Skia: 62fc1374cc 2023-11-06 Added an upper bound to the grid that tracks draw bounds. In an emulated high-dpi setup the message gives 4x less CPU overhead for the bounds manager; draw batches in one scene rose from 660 to 710, with net times still 5-15% better.

### skia-012 — Shrink the data before a very wide filter
Lens: algorithms · Source: Skia
Principle: A wide low-pass filter removes all fine detail, so full resolution is wasted on it. Halve the input until the filter is small, run it there, and scale the result up.
Why it is faster: Halving in two dimensions leaves a quarter of the pixels and half the window. The cost then depends on a bounded window instead of the requested one.
Applies elsewhere: Web / backend: Compute long-window trends from hourly totals instead of raw events. • Native / systems: Use multigrid or mipmaps for wide-area averages. • Audio / DSP / graphics: Decimate before a low-frequency filter and interpolate afterwards. • Embedded: Run a slow control loop on decimated sensor data.
Watch out: Prefilter before each halving, or detail turns into false low frequencies. Animated radii can show a jump at the switch point, so make both sides match closely there. Measured for this catalogue on a Ryzen 9 7900X: at sigma 60 and 250 it gave 3.33-34.0x, three running sums (kfr-004) 2.27-30.2x, but with errors of 1.95-4.92 against 0.72-0.93 of 255
Seen in Skia: 69a53db434 2024-06-12 Blurs in the shared filter code call a rescale step when the blur algorithm cannot handle the sigma; staged behind flags at first. • 5384edf478 2024-08-01 CPU blur engine with a maximum sigma of 135 so that larger blurs are rescaled. A code comment says rescaling a few times is about 6-7x faster on large blurs than evaluating the original window. It relands bbcb651ebe.

### skia-013 — Evaluate the inner sum once per column and reuse it
Lens: algorithms · Source: Skia
Principle: A 2D weighted sum with a separable kernel can be split into a value per column and a sum over columns. If the output slides along one axis, the column values are the same for every output.
Why it is faster: Without the table each output repeats the inner evaluation for the whole window. With it the cost falls from outputs times window evaluations to one evaluation per column plus cheap sums.
Applies elsewhere: Web / backend: Aggregate per day once, then build all rolling windows from the daily values. • Native / systems: Use it for summed tables and separable stencils. • Audio / DSP / graphics: Radial blur profiles, soft shadows and spectrogram smoothing fit well. • Embedded: Compute column sums of a small sensor matrix once and slide the window over them.
Watch out: It is only valid if the inner value does not depend on the output position.
Seen in Skia: 82ad93c356 2016-05-20 Evaluates the vertical kernel of the circle blur profile once per column into an array, then applies the horizontal kernel to that array.

### skia-016 — Use a cheaper test that may say no too often
Lens: algorithms · Source: Skia · Also: Oxc
Principle: If the answer only permits an optimisation, an occasional false "no" costs a little time but never correctness. Replace the exact test by a quick conservative one.
Why it is faster: The exact test has to handle every form of input. The conservative one is a short loop over raw points and stops at the first counterexample.
Applies elsewhere: Web / backend: Decide cacheability by a simple rule and treat doubtful cases as not cacheable. • Native / systems: Use Bloom filters or min and max values that only rule things out. • Audio / DSP / graphics: Quick occlusion and overlap tests on bounding boxes work this way. • Embedded: A coarse sensor check can decide whether the precise one must run.
Watch out: Write down which direction of error is safe. A later caller that needs the exact answer must not use this function. Measured for this catalogue on a Ryzen 9 7900X: an answer kept in the object when it is made (sqlite-082) gave 4.90-159x on boxes against 1.52-3.89x; use the quick test where no field can be kept. A block may be tested with neighbouring bytes if a false alarm only leads to the slow path.
Seen in Skia: 0ce48858c9 2021-01-27 Replaced the axis-aligned test used by the path transform by a loop over the raw points. The message says it can give false negatives for several contours, and that together with a sibling change transforms became about 2x faster. • Also seen in Oxc (oxc-073): 420193a58d 2026-12-16 Searches a string in the middle of the source in blocks of 16 bytes and lets the last block read past its end. On files that need the test the message reports 8.2 and 11.8% less decoding time; the other five files were 0.2 to 2.8% slower. Strings outside the source keep the byte loop, because their neighbours are arbitrary data.

### skia-017 — Track the dense low ids in a bit array before the hash table
Lens: algorithms · Source: Skia
Principle: Ids often cluster in a small low range. Answer membership for that range from a small array of bits and use the hash table only for the others.
Why it is faster: A bit test needs no hashing and no probing, and 512 flags fit in one 64-byte cache line.
Applies elsewhere: Web / backend: Track low status codes, tenant ids or enum values in a bitmap next to a Set. • Native / systems: Keep the first 1024 file descriptors or small integers in a bit array. • Audio / DSP / graphics: Mark used MIDI notes, tiles or glyphs this way. • Embedded: Use a bitmap for low addresses on a bus and a list for the rest.
Watch out: Both stores must be cleared together. If ids do not cluster, the extra branch is pure cost. Measured for this catalogue on a Ryzen 9 7900X: with ids up to 65,000 or 32 bits it gave 0.68-1.08x against the plain table; bits for the whole range (duckdb-001) gave 0.81-4.95x up to 65,000
Seen in Skia: 57643aa1c2 2019-10-29 Checks glyph ids under 128, with 4 bits of subpixel position each, in a bit vector before the hash table. One recording benchmark went from 143 to 118 ms; the message says CJK text is unchanged.

### skia-019 — Let the first pass record where the second pass must look
Lens: algorithms · Source: Skia
Principle: Some algorithms find a value in a first pass and then act on all places that hold it. Remember the first and last such place during the first pass and limit the second one to that range.
Why it is faster: Two extra assignments in the first pass can shorten the second pass a lot. How much depends on where the matches lie.
Applies elsewhere: Web / backend: Remember the first and last changed row while validating, and save only that range. • Native / systems: Track the lowest and highest dirty index in a bitmap before the write-back scan. • Audio / DSP / graphics: Keep the changed rectangle while drawing and upload only that. • Embedded: Record the first and last sensor over the limit and poll only between them.
Watch out: With matches at both ends the range is the whole list. Reset the range when a new best value is found. Measured for this catalogue on a Ryzen 9 7900X: when all lists are equal it gave 0.42-1.00x; cursors in sorted order (clickhouse-009) won with many rarely equal lists, a bit set of the matches with often equal ones
Seen in Skia: 1aa5129680 2013-04-05 Tracks during the first pass over the tile lists which range the second pass has to visit; the message says it is data dependent and approaches 2x in practice.

### skia-028 — Emit simple steps and let the consumer combine them
Lens: algorithms · Source: Skia
Principle: If the output format can apply an operation repeatedly, write each operand as its own step instead of computing the combined operand first.
Why it is faster: Combining arbitrary shapes needs an expensive geometric operation for each pair. The consumer intersects clips anyway, so several simple ones cost it little.
Applies elsewhere: Web / backend: Send several filters to the database instead of merging them in the client. • Native / systems: Pass a chain of predicates or an I/O vector instead of joining them first. • Audio / DSP / graphics: Emit nested groups, clips or effect chains if the renderer supports them. • Embedded: Let the peripheral apply two masks in sequence.
Watch out: Output may grow, and a long chain moves the cost to every reader. Operations such as union cannot be written this way. Measured for this catalogue on a Ryzen 9 7900X: the output was 78.9-25560 bytes against 38.1-3514 and was read at 0.03-0.48x of the speed; joining upright boxes first was faster and smaller for boxes
Seen in Skia: 5c83ae81aa 2019-04-04 The PDF writer emits a series of clips for stacks that contain only intersections and differences, and uses path operations only for the operands that need it; the test file of the bug report became 200x faster by the message.

### skia-030 — Decide which steps are needed from the inside out
Lens: laziness · Source: Skia
Principle: A conversion is often a sandwich: decode, change, encode. If the inner change is an identity, the outer decode and encode cancel too. Decide the inner step first and build the outer ones only if they have work to enclose.
Why it is faster: Building the outer steps first and cancelling them later pays for their set-up, including inversions and allocations, even when nothing is left at the end.
Applies elsewhere: Web / backend: Skip decompress and recompress when a proxy will not change the body. • Native / systems: Skip deserialise and serialise when no field is edited. • Audio / DSP / graphics: Avoid a transform to the frequency domain and back when the filter is flat. • Embedded: Leave a peripheral asleep if the job turns out to be empty.
Watch out: "Identity" needs a definition that survives rounding: curves given as numbers may differ in the last bit although they mean the same. Measured for this catalogue on a Ryzen 9 7900X: one early test for nothing to do (ppsspp-086) tied or won, 3.51-10.2x against 3.10-10.3x, unless only the inner step cancels
Seen in Skia: 9f4284a320 2026-12-19 Builds the colour conversion steps from the inside out and adds outer steps only when the inner ones need them. The rows in the message range from 1.2x (one plain gamut change) to 54.5x (an alpha-only change in an HLG space, 365.6 to 6.7 ns); part of the gain comes from removing a heap allocation.

### skia-039 — Compute a minimal version and stretch its constant middle
Lens: caching · Source: Skia
Principle: Blurs, borders and shadows of a box depend on its size only through a constant middle part. Render the smallest box that has all corners and one middle pixel, then place the corners and repeat the middle.
Why it is faster: The expensive filter runs on an area set by the blur radius, not by the object. The small result also serves as a cache entry for every size with the same corners.
Applies elsewhere: Web / backend: Use border-image or a small sliced asset for shadows instead of a live blur on large elements. • Native / systems: Cache a template response and fill the variable middle. • Audio / DSP / graphics: Stretch the steady part of a windowed or looped sound and compute only attack and release. • Embedded: Store small corner bitmaps in flash and repeat the edge pixels.
Watch out: It needs a box at least as large as the affected corner zones; smaller ones take the full path. Rotation, perspective or non-uniform content breaks the constant middle. Measured for this catalogue on a Ryzen 9 7900X: for a box not wider than its corners it gave 3.07-3.99x, where one profile for each axis gave 6.17-11.5x
Seen in Skia: 3d8bf232bd 2014-04-28 Fast path for blurred round rects: a small nine-patch is blurred on the CPU and stretched over the final geometry on the GPU. • ff5d7b5c72 2024-12-18 Removed the CPU path that bypassed the nine-patch. The message says Chromium saw blurred axis-aligned round rects improve by up to 90% after it stopped using that path.

### skia-043 — Keep the limits in the space where the test is done
Lens: caching · Source: Skia
Principle: A visibility test needs the item and the window in one coordinate system. Keep the window ready in device space and map each item forward, instead of mapping the window back whenever the transform changes.
Why it is faster: The window changes rarely, but the transform changes often, and each change would need a new inverse. Mapping one box forward with scale and translate takes four multiplies and adds.
Applies elsewhere: Web / backend: Convert a user time zone range to UTC once and compare rows directly. • Native / systems: Precompute limits in raw units, so that each raw value is compared without conversion. • Audio / DSP / graphics: Convert a threshold in decibels to linear gain once. • Embedded: Compare raw ADC counts with a limit that was converted at start-up.
Watch out: Mapping a box through a rotation makes it larger, so the test becomes more careful than needed. If many items are tested per transform, one inverse for all of them is cheaper. Measured for this catalogue on a Ryzen 9 7900X: with 256 curves for each matrix, mapping the window back once was faster, 11.7-19.3x against 7.62-15.6x
Seen in Skia: fbfa258027 2016-08-12 Keeps the clip bounds in device space and maps the item forward in the quick reject, with a stored flag for scale and translate matrices; NaN and intersection are tested together. • 9ec377e999 2021-05-06 Simplified it later to one path for all matrices. The message reports no significant change for most test pages, 10% better on one, 10-20% worse on one path benchmark, perspective rectangles 1.5-2x faster and the isolated quick-reject benchmark about 2x slower.

### skia-046 — Do not cache items that are too large to be reused
Lens: caching · Source: Skia · Also: Caffeine
Principle: A cache pays off for small results that recur. Set a size limit, and compute items over it directly in the form that does not need the cache.
Why it is faster: One large item can push out hundreds of small ones and is rarely asked for twice. The memory it would take grows with the square of the text size, while drawing its outline costs about the same as before.
Applies elsewhere: Web / backend: Stream large responses past the object cache. • Native / systems: Bypass the buffer pool for big sequential reads. • Audio / DSP / graphics: Draw very large text and icons as vectors and not from an atlas. • Embedded: Read big assets directly from flash and cache only small records.
Watch out: Both ways of drawing should look alike around the limit, or a zoom shows a jump. Tie the limit to the cache size. Measured for this catalogue on a Ryzen 9 7900X: if the same few large items come back it gave only 0.11-0.27x, because each one is made again. Without the test, making room for an item larger than the whole cache evicts all the others first.
Seen in Skia: ed43dffbf1 2013-06-04 Added a size limit for the glyph cache; larger text is drawn as paths. • Also seen in Caffeine (caffeine-028): b0cd1a5583 2016-03-19 Evicts a candidate at once if its weight exceeds the maximum. The message says this avoids flushing the probation part, though the small window is probably still flushed. • 25b7d17b1a 2022-08-06 Also handles an entry that is heavier than the window: it goes to the end where it is examined next, so the rest of the window stays. The message gives -2% to +4% hit rate over weighted traces and calls that noise.

### skia-049 — Mark objects that will be used only once
Lens: caching · Source: Skia
Principle: A cache keyed by object identity gains nothing from temporary objects; it only fills up. Let the code that makes a temporary object mark it, and choose a strategy without identity caching for it.
Why it is faster: Creating keys, entries and uploads for things that never return is pure cost, and it pushes out entries that would have been used.
Applies elsewhere: Web / backend: Send no-store for responses that are built for one request. • Native / systems: Give one-shot prepared statements or regular expressions a path without a cache. • Audio / DSP / graphics: Mark streaming textures and generated paths as dynamic. • Embedded: Do not write one-time messages to the flash cache.
Watch out: A wrong mark on a long-lived object means it is rebuilt in every frame. The mark belongs where the lifetime is known. Measured for this catalogue on a Ryzen 9 7900X: keeping an item only at the second request (rocksdb-096) needs no mark and tied, 1.92-3.01x against 1.82-2.96x
Seen in Skia: 806236e797 2015-05-21 Marks paths that the GPU code creates for complex rectangles and round rectangles as volatile, so that they go to a cache by content. Listed page times on one path-rendering configuration fell to between 0.77x and 0.89x; the message says plain GPU and multisampled modes did not change.

### skia-056 — Keep a bitmap of values for which the expensive rule never applies
Lens: lookup-tables · Source: Skia
Principle: A complicated rule engine often has a large set of inputs for which the answer is trivial. Put that set in a compile-time bitmap and call the engine only when a value outside it is involved.
Why it is faster: One bit per value makes 65,536 values fit in 8 KB. Two bit tests replace a library call for nearly all input.
Applies elsewhere: Web / backend: Skip HTML escaping or normalisation when all bytes are in a safe set. • Native / systems: Use a 256-bit set of ordinary characters in a lexer or JSON string scan. • Audio / DSP / graphics: Mark note numbers or colours that need no special handling. • Embedded: A 32-byte table for bytes fits even small flash parts.
Watch out: Prove the property for all pairs, not for single values, and pin it with a test, since rule tables change with library versions. Measured for this catalogue on a Ryzen 9 7900X: on English a range test for 8 units at once gave 12.6-22.4x against 5.57-7.16x; for marks, Korean and pictures it gave only 0.92-2.25x
Seen in Skia: 47aeb3118f 2026-11-30 Skips the system call that finds the end of a grapheme cluster, about 40 ns each, when the current and the next unit are both in a set of 40497 units held in an 8 KB bitmap. Tests check ordered pairs of the set against the system.

### skia-057 — Transpose a sparse table and store few-valued rows with 2-bit codes
Lens: lookup-tables · Source: Skia
Principle: State tables are full of zeros and repeats. Look at the table by the other axis: if most of those rows have at most three different values besides zero, store two bits per cell and the three values once.
Why it is faster: The table shrinks several times, so it leaves more room in the cache and in the binary. A lookup adds one indirection and a few shifts.
Applies elsewhere: Web / backend: Compress routing or permission matrices for the browser this way. • Native / systems: Use it for lexer, parser and Unicode property tables. • Audio / DSP / graphics: Use it for tile maps and pattern tables with few distinct values per row. • Embedded: Flash size often matters more than two extra shifts.
Watch out: It makes each lookup slightly longer, so check a hot loop before and after. Generate the packed table with a tool and test every cell. Measured for this catalogue on a Ryzen 9 7900X: it needs a fifth of the bytes, but gave 0.42-0.58x of the speed of the plain table; shared blocks (harfbuzz-081) tied in speed and need 7% more room
Seen in Skia: 97d9e47e8f 2021-10-20 Transposed the transition matrix of the shader lexer and stores most slices as 2-bit codes for zero and up to three values: about 55K to about 10K by the message. Slices with many values stay plain 16-bit arrays.

### skia-058 — Snap almost-full and almost-empty values to the fast case
Lens: branching-fast-paths · Source: Skia
Principle: If later code has shortcuts for exactly 0 and exactly full, values a few steps away from them miss the shortcut for a difference nobody can see. Round them to the extreme first.
Why it is faster: Rounding noise turns long uniform runs into blends with weight 254 or 1. After snapping, the empty ones are skipped and the full ones become plain copies.
Applies elsewhere: Web / backend: Treat an opacity of 0.996 or more as opaque so a layer needs no compositing. • Native / systems: Snap weights near 0 or 1 in animation blending and skip the second pose. • Audio / DSP / graphics: Bypass a gain stage or mixer channel when the gain is within a fraction of a decibel of 0 dB or silence. • Embedded: Skip a PWM or DAC update when the change is under one visible step.
Watch out: Snapping adds up when partial results are accumulated in the same place many times. Keep the band small and apply it only at the last step. Measured for this catalogue on a Ryzen 9 7900X: it gains with costly blends; with cheap ones, a test for exactly 0 and 255 (libvips-039) was as fast on most rows; the error reached 28.0-33.0 steps
Seen in Skia: 7795822807 2016-10-04 The analytic antialiasing code snaps coverage over 247 to 255 and under 8 to 0 before it hands runs to the real blitter; a code comment says full and empty are much faster to draw. Reverted the same day for a build problem. • 38911a7cb5 2016-10-04 The landing that stayed, with the same snapping.

### skia-060 — Check a batch for NaN and infinity with one accumulated product
Lens: branching-fast-paths · Source: Skia
Principle: Zero times a finite number is zero; zero times infinity or NaN is NaN. Multiply an accumulator that starts at zero by every value and test it once at the end.
Why it is faster: The loop has no branch and one multiply per value, so it can be merged with the loop that computes the bounds and can be vectorised. A test per value would need a comparison and a branch each.
Applies elsewhere: Web / backend: Validate numeric arrays from JSON or a typed array in the same loop that sums them. • Native / systems: Check a batch of measurements before a solver step with one test. • Audio / DSP / graphics: Detect a filter blow-up per audio block instead of per sample. • Embedded: On chips with an FPU read a sticky exception flag or this product once per block.
Watch out: Compilers may remove it under fast-math options, which assume there are no NaNs. The result says that something was wrong, not which value. Measured for this catalogue on a Ryzen 9 7900X: with a bad number near the start it gave 0.39-1.06x against a test for each number; with 8 numbers 0.74-1.19x
Seen in Skia: 30d90ebe7c 2012-05-15 Uses x*0 instead of x!=x to detect non-finite values, since it also catches infinities, and the message says it is faster in the bounds code. • 7b463acd46 2012-05-16 Sped up the finite test of a rectangle by almost 2x with the same idea. • 27623b1101 2025-08-04 Replaced the hand-written vector bounds loop by a plain loop that keeps two such accumulators; the message says it can be 6x faster on an M1 for large counts.

### skia-071 — Accept one step of error if the end points stay exact
Lens: cpu-microopt · Source: Skia · Also: Go
Principle: When a small error is allowed, replace the divisor by the nearest power of two and choose the rounding constant so that the important values, zero and full scale, still come out exactly.
Why it is faster: (v + 255) >> 8 is a single add-and-narrow instruction on some vector units, half the work of the exact form. Keeping 0 and full scale exact avoids visible faults such as a white that is never quite white.
Applies elsewhere: Web / backend: Compute rough percentages or bucket numbers with a shift when the ends must be exact. • Native / systems: Use a power-of-two scale for load factors and weights. • Audio / DSP / graphics: Use the cheap form for intermediate layers and the exact one for the last write. • Embedded: Scale an ADC reading by a duty cycle on an 8-bit core with one multiply and a byte move.
Watch out: Errors add up over many layers, and mixing exact and approximate paths makes platforms differ. Never use it where results are compared bit by bit. Measured for this catalogue on a Ryzen 9 7900X: the error reaches 1 step for one layer and 2.00-10.0 after ten; exact lanes gave 0.93-2.66x against 1.19-3.27x. For weighted sums, scale the weights so that they add up to 65,536; full scale then stays exact.
Seen in Skia: 21befdcf5e 2017-08-29 Uses (v+255)/256 on NEON instead of the exact division; the message says this halves the divide step, or takes a third off a full multiply and divide. • Also seen in Go (golang-105): 584e3ea258 2016-10-20 Replaces the division by 1,000 in the conversion to grey by this shift, mainly to get the same result as another function of the package. It calls the shift "presumably faster" and says that the results differ slightly.

### skia-072 — Factor out shared weights so each multiply is done once
Lens: cpu-microopt · Source: Skia · Also: SPIRV-Tools
Principle: A bilinear mix written as four weighted corners multiplies the same row weights several times. Group the terms, mix by difference, and apply the common weight once at the end.
Why it is faster: L * (16 - w) + R * w equals 16 * L + (R - L) * w, and the first term is a shift. Fewer multiplies also mean fewer registers that hold weights.
Applies elsewhere: Web / backend: Rewrite weighted sums in reports as base plus difference times share. • Native / systems: Use Horner form or shared subexpressions in polynomial and matrix code. • Audio / DSP / graphics: Interpolate wavetables and images by difference; the slope can also be cached. • Embedded: On cores with a slow multiplier use shift plus one multiply for each mix.
Watch out: The difference is signed and needs one more bit than the samples. In floating point the two forms round differently, and base plus difference may miss the end value exactly. Measured for this catalogue on a Ryzen 9 7900X: with 3 channels it gave 0.89-1.7x against four products; without the differences, mixing along and then down gave 0.84-1.14x. It saves work only if neither product is needed elsewhere; otherwise the products stay and the sum is extra.
Seen in Skia: 19ae4aa4da 2019-09-25 Moved the multiply by the y weights after the sum of the left and right pixels, which removes one multiply per pixel from the SSE2 filter. • 1cb574390e 2019-09-25 Removed another one; the message says it is still not as fast as the SSSE3 path. • Also seen in SPIRV-Tools (spirv-038): 5ea7099374 2019-10-28 Added the rule for integers and floating point, together with (a - b) + b = a. It applies only if the addition is the sole user of both products; the message says that otherwise size and speed get worse. • 8a67272ca6 2025-11-28 Extended it to a subtraction of two products with a shared factor.

### skia-073 — Compute floor by converting to integer and back
Lens: cpu-microopt · Source: Skia · Also: Faust, Csound
Principle: If the values fit in an integer, truncate by conversion, convert back and subtract one where the result came out too large. This replaces a slow or missing rounding instruction.
Why it is faster: The two conversions, one compare and one subtract are cheap vector instructions on every baseline instruction set, while a library floor is a call per value.
Applies elsewhere: Web / backend: Use v | 0 with a correction for grid cells in hot script code. • Native / systems: Baseline SSE2 builds have no rounding instruction, so this form vectorises there. • Audio / DSP / graphics: Split texture or wavetable positions into index and fraction this way. • Embedded: Soft-float targets save a library call per value.
Watch out: Outside the integer range the result is garbage, and negative zero is lost. Use the dedicated instruction if the build may assume it. Measured for this catalogue on a Ryzen 9 7900X: with SSE4.1 or newer enabled it gave 0.56-1.25x against the library floor; use the rounding instruction (ffmpeg-136) there
Seen in Skia: e5fe9a42d4 2016-02-10 Vector floor through an int32 round trip; about 25% faster on x86 and ARMv7 by the message. • Also seen in Faust (faust-047): 3907d82d7a 2026-10-15 Under the option for approximate mathematics, floor and ceil are written with an integer conversion and a correction, and only when the proved range of the argument fits 32 bits. The form is exact, so 98 test programs gave identical outputs with and without it. The option is off by default. • Also seen in Csound (csound-042): 34d18a5c5e 2005-02-24 Replaced the library function in table opcodes with a macro that converts positive values directly and subtracts 0.99999999 from negative ones first. • cd26fd8436 2005-02-24 Moved that constant closer to one and used the macro in the table-writing opcodes too. In today's source that name stands for the library function again.

### skia-077 — Use the simple closed form when the matrix class is known
Lens: cpu-microopt · Source: Skia
Principle: Most matrices in practice are translations or scale plus translation. Classify once, then invert, multiply or map with the short formula of that class.
Why it is faster: A general 4x4 inverse needs dozens of multiplies, while scale plus translation needs three reciprocals. Taking each reciprocal once also halves the number of slow divisions.
Applies elsewhere: Web / backend: Skip the full expression evaluator for formulas of the form a * x + b. • Native / systems: Keep diagonal and banded matrices in their own types. • Audio / DSP / graphics: Most 2D UI and sprite transforms are scale plus translation; give them a separate path. • Embedded: Three reciprocals instead of six divisions matter on cores with slow division.
Watch out: The class must be updated after each change of a matrix element. Zero scales need a test before the reciprocal. Measured for this catalogue on a Ryzen 9 7900X: on turns, leaving out the bottom row (filament-025) won, 2.48-3.01x against 0.81-1.51x; reading back a matrix just written cost the whole gain, 0.79-1.24x
Seen in Skia: 2b16570bda 2013-01-17 Fast paths for simple matrix types in multiplication; about 2x in the benchmark by the message. • b6823c19b6 2013-08-22 The inverse of a 4x4 scale and translate matrix uses 3 divisions instead of 6, and affine matrices skip the perspective terms. • 47df89ebfd 2016-06-30 Added a rectangle map for scale and translate matrices with one 4-lane multiply and add followed by min and max.

### skia-081 — Remove empty brackets and one-item layers from a recorded list
Lens: compiler-build · Source: Skia
Principle: A recorded command list can be improved once and is then played many times. Look for short patterns: a save and restore with no drawing in between, or a layer that holds a single draw whose alpha can take over the alpha of the layer.
Why it is faster: A temporary layer costs an allocation, a clear and a blend of the whole area. Folding it into the draw removes all three on each playback.
Applies elsewhere: Web / backend: Drop update pairs that cancel in an event log before it is replayed. • Native / systems: Run a peephole pass over bytecode or a job graph that is executed many times. • Audio / DSP / graphics: Remove effects at neutral settings and groups with one track. • Embedded: Merge successive register writes in a stored initialisation script.
Watch out: Folding is only right for a simple blend mode, no filter on the layer and a draw that does not overlap itself. Transparent text with overlapping glyphs changes its look. Measured for this catalogue on a Ryzen 9 7900X: where only empty brackets are found, removing just those (flycast-119) or doing saves at the first draw is as fast; layers with soft draws gave 0.97-1.02x
Seen in Skia: ffacd3c56d 2012-08-30 Removes save and restore pairs that contain no draw calls while a picture is recorded. • f5bf3cf025 2014-05-07 Folds a layer that contains a single draw into that draw; the message names several web pages where the pattern occurs.

### skia-082 — Judge inlining by body size times number of calls
Lens: compiler-build · Source: Skia · Also: Wasmtime
Principle: Copying a function body into its callers costs the size of the body for every call. Multiply both numbers for the size test, always inline a function with a single call, and keep to a total budget. Work from the callees up, so that each size includes the bodies already copied in.
Why it is faster: Small bodies called from many places can still blow up the program, which slows down the later stages and the instruction cache. Sizes that include the bodies already copied in also stop chains of functions that double at every level.
Applies elsewhere: Web / backend: Decide between inlining data in a response and linking to it by size times number of uses. • Native / systems: Use the same rule for templates, macros and unrolling. • Audio / DSP / graphics: Bake an effect into a texture only if the area times the number of uses is small. • Embedded: In flash-limited builds restrict inlining to single-call functions.
Watch out: With the original sizes, a chain in which each function calls the next one twice still doubles at every level. The limit needs measuring on real programs. Measured for this catalogue on a Ryzen 9 7900X: with the original sizes in place of updated ones, chains of doubling calls still grew 314x and more; with updated sizes they stayed at 1.68-1.69x. Generated code for nested types can spend the budget in a fixed order and then call one shared function per type.
Seen in Skia: 031a76756e 2020-11-13 Stops the inliner after 2500 inlined statements in a program, to avoid running out of memory on unusual input. • 9b9415e0f1 2020-11-23 Multiplies the size of a function by its number of calls when it judges the inlining cost; no visible change in the benchmark by the message. • Also seen in Wasmtime (wasmtime-055): 99c6d7c083 2022-08-31 The generator for connecting code between components spends budget for each layer of a type and moves the rest into separate functions, which are shared. The message describes two earlier rules that could still produce very large functions for small inputs.

### skia-100 — Count the nodes of a bulk-built tree and allocate them together
Lens: allocation · Source: Skia
Principle: When a tree is built once from a full list, its shape follows from the number of items. Compute the node count first, allocate one array, and fill it level by level without rebalancing.
Why it is faster: One allocation replaces hundreds, neighbours in the tree are neighbours in memory, and all code for insertion and splitting disappears. If the input already comes in a useful order, sorting can be left out as well.
Applies elsewhere: Web / backend: Load a static search index or menu tree into flat arrays. • Native / systems: Build BVHs, B-trees and heaps bottom-up from a known list. • Audio / DSP / graphics: Spatial indexes for a frame that is rebuilt each time are the direct case. • Embedded: A tree computed on the host can be stored in flash as one array.
Watch out: Without sorting, query quality depends on the input order. The structure cannot take single inserts later. Measured for this catalogue on a Ryzen 9 7900X: queries were 0.66-1.64x as fast as with an object for each node, a growing arena 0.87-1.87x; for many queries sort the boxes first (duckdb-019)
Seen in Skia: 8c902126a9 2013-08-30 Stopped sorting draw commands before the R-tree bulk load; the message gives a 17% recording speedup and argues that callers already deliver a reasonable order. • a06a953121 2014-11-18 Counts the nodes and allocates them together, and removes code that bulk loading does not use. The rows in the message range from 0.85x to 1x of the old recording time, about 5% better by its own summary.

### skia-119 — Align to what the hardware needs, not to a multiple of the item size
Lens: gpu-rendering · Source: Skia · Also: libjxl
Principle: If blocks are bound by byte offset, only the hardware alignment matters. Rounding offsets to a common multiple of alignment and item size is needed only when blocks are addressed by index.
Why it is faster: The least common multiple of 144 and 256 is 2304, so a 2 KiB buffer would hold a single block of 144 bytes. With the plain alignment it holds eight, which means fewer buffers, maps and bindings.
Applies elsewhere: Web / backend: Pad records to the page or sector only where direct I/O asks for it. • Native / systems: Check allocator size classes for accidental over-alignment. • Audio / DSP / graphics: Pack uniform and vertex blocks by the reported device limit. • Embedded: Place DMA buffers on the cache-line size and not on the buffer size.
Watch out: The least common multiple is right for buffers indexed by element. Keep room at the end if the shader may read a full block past the offset. Measured for this catalogue on a Ryzen 9 7900X: with sizes that divide the alignment, such as 64, 128 and 256, both forms need the same room at an alignment of 256. Rounding the item count to the alignment wastes up to the item size times as much memory for each row.
Seen in Skia: 1ae4b12f3c 2026-12-17 Aligns dynamic uniform blocks to the hardware minimum instead of the least common multiple with the block size. The message lists 126 to 14 KiB for 32 blocks of 144 to 240 bytes at 256-byte alignment, and 3x and 2.1x less memory in two other cases; storage buffers keep the stride-aligned path. • Also seen in libjxl (libjxl-078): bd0e30d27f 2023-05-22 The row buffers of jpegli rounded the number of items to the vector alignment, also for blocks of coefficients that are aligned by their size. In the memory table, the smallest test image falls from 243923 to 211923 bytes for the decoder, and another from 918424 to 894104. jpegli left the repository in 852c44e806.

### skia-120 — Let one batch refer to several sources
Lens: gpu-rendering · Source: Skia · Also: Bevy
Principle: If batches break only because a bound resource changes, bind a small set of resources and store in each item which one it uses.
Why it is faster: A draw call has a high fixed cost, and an extra index per vertex is cheap. Batches now end when the set is full, not at each change.
Applies elsewhere: Web / backend: Send one request for several resource types with a type field instead of one per type. • Native / systems: Merge queries that differ in one parameter with an IN list. • Audio / DSP / graphics: Use texture arrays, bindless tables or an atlas index in sprite batches. • Embedded: Put several device ids in one bus frame if the protocol allows it.
Watch out: Reading from a chosen slot can cost more in the shader, so limit the set per device. Draw order inside a batch must stay the same. Measured for this catalogue on a Ryzen 9 7900X: by a model with assumed costs it loses with few large draws and with a single picture; sorting where nothing overlaps (melonds-135) wins with 12 pictures side by side. With all resources in one global array that stays bound, a change of material no longer ends a batch at all.
Seen in Skia: 2e50d0f5f9 2017-09-07 Let one image operation use several textures. The message gives 50% on a Pixel XL for many small images and a little more on a workstation. Reverted the same day. • 336ce7babc 2017-09-08 Brought it back the next day. • Also seen in Bevy (bevy-142): 5adf831b42 2024-12-03 Adds a bindless mode in which materials share arrays of resources; the message reports a mean speedup of 1.47 for its test scene. • 28441337bb 2025-02-20 Uses one global array per resource type with shared entries. • 3188e5af61 2024-12-10 Packs all joint matrices into one storage buffer and stores an index per mesh: 15.470 to 11.935 ms per frame in many_foxes. • 107cc2539f 2026-02-28 Does this for morph targets: 5.55 to 2.80 ms per frame in the example.

### skia-122 — Write relative and rounded numbers in text formats
Lens: compression · Source: Skia
Principle: In JSON or similar formats the length of each number matters. Subtract the smallest time stamp, limit the digits to what is useful, map long ids to small ones and leave out fields that nobody reads.
Why it is faster: Every character is formatted, stored, sent and parsed again. In a list of many small records the numbers are most of the text.
Applies elsewhere: Web / backend: Round coordinates and time stamps in API responses and drop default fields. • Native / systems: Log offsets from a start time that is written once. • Audio / DSP / graphics: Limit SVG path data and animation keys to the digits that can be seen. • Embedded: Send deltas in telemetry over slow links.
Watch out: Write the base value once if absolute times are needed later. Rounding must keep the order of events. Measured for this catalogue on a Ryzen 9 7900X: a binary record (nats-047) needed 7.57-7.60 bytes against 50.5-54.3 and was faster to write and read, if the reader can be changed
Seen in Skia: b6f8212bff 2017-08-16 Made trace files smaller by offsetting time stamps (7.3 MB), limiting digits (10.7 MB), shortening thread ids (7.2 MB) and leaving out categories (25.7 MB); a 306 MB file became 255.3 MB and could then be loaded.

### skia-123 — Write a ring buffer twice so windows are contiguous
Lens: signal-processing · Source: Skia
Principle: Store each new sample at position p and at p + size. Any window of the last size samples can then be read as one straight run, with no wrap test and no modulo.
Why it is faster: The convolution loop reads size values per output and writes one, so one extra write is cheaper than an index wrap for each read. Straight memory also allows vector loads.
Applies elsewhere: Web / backend: Keep the last N log lines or metrics this way so a snapshot is one slice. • Native / systems: The same effect without a second write comes from mapping one page range twice. • Audio / DSP / graphics: FIR filters, delay lines and sliding FFT windows are the usual use. • Embedded: It suits small windows on chips where a modulo is a library call and RAM allows twice the size.
Watch out: It doubles the memory, so keep it for windows that fit the first cache level. An empty kernel must be excluded. Measured for this catalogue on a Ryzen 9 7900X: two straight parts, without a second copy, were as fast: written twice gave 0.83-1.33x of their speed
Seen in Skia: b61d889694 2026-12-15 Doubled the source buffer of the CPU Gaussian pass for small sigmas and removed 5 to 15 integer divisions per output pixel. The message gives 2.28x to 2.41x on the blur benchmark and 471.1 to 367.1 ms on an animated scene, with unchanged output.
