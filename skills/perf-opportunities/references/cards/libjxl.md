# libjxl — technique cards (30)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### libjxl-NNN " libjxl.md

### libjxl-001 — Count down a run instead of replaying it as copies
Lens: algorithms · Source: libjxl
Principle: If a stream uses its general copy command only to repeat the last value, decode it with a value and a counter. The general window of past output is then not needed.
Why it is faster: The general path writes every symbol to a window, and reads it back with two masked positions for each repeated item. A run needs one decrement and one compare, and its value stays in a register.
Applies elsewhere: Web / backend: Decoding run length encoded columns. • Native / systems: Decompressors that find a distance of one. • Audio / DSP / graphics: Stretches of silence or flat colour. • Embedded: Fonts and icons stored as runs.
Watch out: Check the condition for the whole stream, not for the current part, since a run can cross from one part to the next. Fall back to the general decoder when any other distance is possible. Measured for this catalogue on a Ryzen 9 7900X: with runs of 1 to 4 it gained only 1.05-1.10x over the window, and writing whole runs at once was 1.74-6.2x as fast with long runs
Seen in libjxl: 4f50797091 2022-02-01 Added a path for streams made by the fast lossless encoder: prefix codes, run length only copies and the gradient predictor. It keeps a run counter and the repeated residual. • 978bf09267 2026-06-10 Corrected the condition for that path: all leaves of the global tree must allow it, because the run state is shared between channels.

### libjxl-007 — Drop collision handling when a collision may mean giving up
Lens: algorithms · Source: libjxl
Principle: To find out whether data has few distinct values, use a direct mapped table without probing. If two different values fall on the same slot, report failure. The feature is optional, so a false failure costs only a missed chance.
Why it is faster: Without chains or probes, each item is one multiplication, one load, one compare and one store, and eight items can be handled side by side. The collision results are joined with an OR and tested once per batch.
Applies elsewhere: Web / backend: Deciding whether to dictionary encode a column chunk. • Native / systems: Fast duplicate or cardinality checks before a slower path. • Audio / DSP / graphics: Finding out whether a texture tile fits in a palette. • Embedded: A small table with a fixed limit and no allocation.
Watch out: The number of false failures rises with the square of the number of distinct values, so the table must be much larger than the limit. One value has to stand for an empty slot and needs its own handling. Do not use this where a wrong no is an error. Measured for this catalogue on a Ryzen 9 7900X: on pictures of 16,384 pixels it gave up 20.6 percent of those with 200 colours, and without lanes a mark for each possible colour was 1.22-1.95x as fast on large pictures
Seen in libjxl: aa16521154 2022-01-21 Added palette detection to the fast lossless encoder with a table of 65536 slots, a multiplicative hash and a limit of 512 colours. The same slots later map a pixel to its palette index. • bd4085b5ca 2023-06-02 Extended the palette to RGB images. The detection loop handles 8 pixels per turn, and all collisions are joined in one flag.

### libjxl-008 — Limit a falloff to the distance where it can still be seen
Lens: algorithms · Source: libjxl
Principle: A Gaussian or similar spot never reaches zero, but past some distance it is smaller than the precision of the result. Solve the formula for that distance once per spot and visit only the cells inside.
Why it is faster: Work drops from the full image per spot to a small box. The limit follows from the brightest colour and the wanted error, so weak or narrow spots get small boxes without a tuning table.
Applies elsewhere: Web / backend: Time decay in ranking: ignore events older than a computed age. • Native / systems: Particle and force simulations with a cutoff radius. • Audio / DSP / graphics: Light sources, blurs, brushes and reverb tails. • Embedded: Skipping sensor corrections that are smaller than one step.
Watch out: The errors of many overlapping spots add up, so choose the limit for the sum. A hard cut can show as an edge in smooth areas. Weights that are not larger than the limit need their own case, because the logarithm turns negative. Measured for this catalogue on a Ryzen 9 7900X: no gain (0.75-1.02x) for spots wider than the row; a short polynomial in lanes alone gained 6.50-53.6x, and both together were best for narrow spots
Seen in libjxl: 9d03bfe811 2021-08-31 Spline drawing got a list of segments per row that is made once, each with its reach and its constant factors, and vector code for the pixels. A comment says that a limit for an error of 1e-3 is about 30% faster than 1e-5. The message lists steps from 0.22 over 1.21 and 1.47 to 2.91 MP/s for one file. • 21168c4cfa 2026-06-22 Made the sorting of the segments linear and skips spans that lie outside the image.

### libjxl-009 — Find the items that cover a row with an interval tree
Lens: algorithms · Source: libjxl
Principle: Each item covers a range of rows. Put the items that cross a middle row into a node, sorted by start and by end, and the others into two subtrees. A query walks down one path and stops in each list at the first miss.
Why it is faster: Testing every item for every row costs the product of both counts. The tree visits a number of nodes that grows with the logarithm of the item count and otherwise touches only items that are reported.
Applies elsewhere: Web / backend: Finding bookings or validity periods that contain a time. • Native / systems: Sweep queries over time spans or genome ranges. • Audio / DSP / graphics: Clips on a timeline, sprites on a scanline. • Embedded: For very few items the plain loop is best.
Watch out: If the rows are visited strictly in order, a list of active items with sorted start and end events is simpler still. The tree is built once and does not suit items that change often. Report order matters when items overlap. Measured for this catalogue on a Ryzen 9 7900X: if half of the items are long it had 0.66-1.18x of testing them all; a list stored for each row was 6.22-38.1x as fast where its memory is acceptable
Seen in libjxl: 88507d1234 2022-08-04 The decoder looks up the patches that touch a row this way. The result is sorted at the end, because patches with blend modes other than addition depend on their order.

### libjxl-010 — Limit the total amount of work and not each part
Lens: algorithms · Source: libjxl
Principle: Untrusted input with nested counts needs a limit on the sum. If the outer and the inner count are both allowed to reach the limit on their own, the work can reach the square of it.
Why it is faster: A running total costs one addition for each part and is checked before the work is done. Time and memory then have a bound that does not depend on how the input spreads its counts.
Applies elsewhere: Web / backend: Limits on nested queries, batch requests or archive contents. • Native / systems: Bounds for parsers fed with untrusted files. • Audio / DSP / graphics: Total number of notes or particles instead of a number per layer. • Embedded: Fixed memory budgets shared by several lists.
Watch out: Subtract from the remaining budget as in the snippet, since adding first can overflow. Choose the limit so that valid files stay valid. Nested levels deeper than two need the same total.
Seen in libjxl: 688f915ae9 2021-08-23 The decoder checked the number of distinct patches and the number of positions of each one against the same constant. The message notes that this makes the real bound 1<<48. The positions of all patches are now added up and compared with the limit.

### libjxl-011 — Start with the smallest blocks and merge while it pays
Lens: algorithms · Source: libjxl
Principle: To choose block sizes, find the best choice for the smallest blocks first. Then test each larger block against the sum of the best results inside it, and keep the larger one only if it costs less.
Why it is faster: A search from the top that stops at the first split without a gain can miss good small blocks further down. From the bottom, each size is tried once per place, and every decision compares with the best known alternative.
Applies elsewhere: Web / backend: Merging adjacent segments, pages or ranges by cost. • Native / systems: Clustering and adaptive meshes. • Audio / DSP / graphics: Choosing window lengths in transform codecs. • Embedded: Joining flash writes to larger blocks.
Watch out: The cost of all sizes is computed everywhere, so a cheap estimate or an early exit for clear cases is still useful. Costs must be additive to be compared this way. In two dimensions blocks of different shapes can overlap, which needs extra rules. Measured for this catalogue on a Ryzen 9 7900X: pricing all sizes ran at 0.10-0.86x of greedy halving from the top, whose output was up to 55 percent larger; a shortest path gave the same sizes at 0.58-0.99x of its speed
Seen in libjxl: 32594679ed 2021-06-18 Turned the search for transform sizes round: first the best 8x8 transform, then larger ones by joining. This is mainly a quality change: the message gives 1.5 to 1.7% improvement at distances 0.8 to 1 and 3 to 3.5% at 3 to 8. • a8740af7f8 2021-06-29 Removed the older decision tree that a fast setting still used. The message reports better quality for the size and says that it encodes faster.

### libjxl-014 — Sweep a threshold by moving counts from one side to the other
Lens: algorithms · Source: libjxl
Principle: To find the best split value, count per value once. Then go through the values in order, move the counts of each one from the right side to the left side, and evaluate the cost of both sides.
Why it is faster: Counting both sides again for each candidate costs the number of samples each time. Moving costs only the number of symbols per value, and every sample is counted once. Values that do not occur are skipped.
Applies elsewhere: Web / backend: Finding a cut-off for alerts or price classes. • Native / systems: Decision tree training on binned features. • Audio / DSP / graphics: Threshold search for image binarisation. • Embedded: Small tables of counts in calibration code.
Watch out: The values must be mapped to small class numbers first. The clearing of the count table can dominate for small sample sets, so clear only the used entries. Floating point costs can be updated with drift, integer counts cannot. Measured for this catalogue on a Ryzen 9 7900X: with only 60 samples, moving sorted samples one by one ran at 0.94-1.64x of its speed, and pricing only the changed counts at 1.08-1.63x, so take one of these there
Seen in libjxl: f84edfb254 2020-04-20 The tree learner in `jxl/modular/encoding/ma.cpp` works this way. It keeps the first and the last value that occurs, counts how often each value is used, and updates two histograms while it moves along.

### libjxl-017 — Record covered ranges as a difference array
Lens: algorithms · Source: libjxl
Principle: To count how often each position is covered by ranges, add 1 at the start of a range and subtract 1 at its end. A running sum over the array gives the counts for all positions.
Why it is faster: Each range costs two array updates whatever its length. A sorted map of start and end points has the same idea, but every update walks a tree and allocates. The final sum is a simple pass.
Applies elsewhere: Web / backend: Occupancy of rooms or servers over time. • Native / systems: Range updates before a prefix sum. • Audio / DSP / graphics: Counting overlapping notes or clips. • Embedded: Coverage of flash pages by writes.
Watch out: The array has one entry more than there are positions. It suits ranges over a limited set of positions; for huge sparse ranges the sorted points are better. Signed counters are needed. Measured for this catalogue on a Ryzen 9 7900X: with few ranges over many positions sorted ends were far faster: 10 ranges over 100,000 positions ran at 0.012-0.020x of an ordered map walked by entries
Seen in libjxl: a01bd5e02b 2025-07-15 The decoder fuzzer checks that each pixel of a row is delivered the right number of times. The map for each row became an array of differences and the single lock became one for each row. The subject says 4x faster with the address sanitizer for specific cases.

### libjxl-018 — Learn from the counter whether a key is new
Lens: algorithms · Source: libjxl
Principle: A map that counts keys already knows which keys are new: the counter is 1 after the first increment. A separate set for that question is a second lookup of the same key.
Why it is faster: Each lookup hashes or walks a tree and probably misses the cache. Using the reference that the first lookup returned makes the second one free.
Applies elsewhere: Web / backend: Group-by with first-seen order. • Native / systems: Deduplicating events while counting them. • Audio / DSP / graphics: Counting colours or vertices. • Embedded: One table with a counter field and not two tables.
Watch out: It holds only if every key passes through the counter and counts are never reset in between. If the set later has a different content than the map, both are needed. Measured for this catalogue on a Ryzen 9 7900X: a plain array of counts was 2.85-4.18x as fast for keys from a small range
Seen in libjxl: 0c65c1906b 2026-11-14 The palette search of the encoder kept a set of colours and a map of their frequency. In lossless mode it now takes the answer from the count, which the subject describes as one lookup less per pixel. The lossy mode still uses the set.

### libjxl-020 — Ask whether a whole region decodes to one value, then fill it
Lens: laziness · Source: libjxl
Principle: Some coded regions can only produce one value, because the code in use has a single symbol. Ask the decoder that question before the loop and fill the region when the answer is yes.
Why it is faster: The fill touches no table, no reader and no predictor, and runs at the speed of memory. The question costs a few compares per region, so regions with real content hardly notice it.
Applies elsewhere: Web / backend: Serving a column chunk whose statistics say that all values are equal. • Native / systems: Decoders with per block code tables, and copying of zero pages. • Audio / DSP / graphics: Silent channels, empty alpha planes and flat tiles. • Embedded: Clearing display areas that the encoder marked as flat.
Watch out: All side effects of the skipped reads must be repeated, such as counters, copy windows and decoder states. The check must cover every way in which a symbol can still take bits. Measured for this catalogue on a Ryzen 9 7900X: no gain (1.00-1.02x) if no region has a single value
Seen in libjxl: daa8633a82 2021-03-23 Brought in `IsSingleValueAndAdvance` in `lib/jxl/dec_ans.h`: it looks at the current alias table row, answers yes only when the symbol has the full frequency and needs no extra bits, and also moves the copy window forward by the number of skipped symbols. The function answers no for prefix codes.

### libjxl-026 — Cut a decision tree down by what is known for the whole block
Lens: amortization · Source: libjxl
Principle: Some inputs of a decision tree are fixed for a row or block, such as the channel or the row number. Resolve these tests once, keep only the reachable part, and use the smaller tree for each item.
Why it is faster: Every resolved test is removed from all items of the block. The smaller tree is shallower, may fit in the cache, and often shrinks to a form with its own fast path, for example a single leaf.
Applies elsewhere: Web / backend: Access rules: resolve the parts that depend only on the user, then test each record. • Native / systems: Packet filters specialised per interface. • Audio / DSP / graphics: Shader variants for a material, with fixed options removed. • Embedded: Configuration checks resolved at start-up.
Watch out: Cutting costs time in proportion to the tree, so a large tree with short rows can lose. Cut in two steps when some facts are fixed for the block and others only for the row. The recursion depth needs a limit for untrusted trees. Measured for this catalogue on a Ryzen 9 7900X: cutting for each row lost with rows of 64 on large trees or without fixed tests: 0.36-0.96x
Seen in libjxl: 0a46d01c6d 2020-07-13 Brought in `FilterTree` in `jxl/modular/encoding/encoding.cc`, which resolves the tests on static properties and writes the rest as a flat list of nodes. • daa8633a82 2021-03-23 Used the outcome of the filter to choose special decoders, for example when only the gradient property is left in the tree.

### libjxl-028 — Remember dependencies so that a jump decodes only what it needs
Lens: caching · Source: libjxl
Principle: While going through a sequence for the first time, record for each entry which earlier entries it uses. To jump to an entry later, walk these links backwards and process only the marked entries.
Why it is faster: Most of the cost of a jump is work on entries whose results are thrown away. The record costs a few bytes for each entry and the walk is trivial next to a decode.
Applies elsewhere: Web / backend: Rebuilding only the build targets or views that a page needs. • Native / systems: Replaying only the events that affect one entity. • Audio / DSP / graphics: Seeking in animations or edit histories. • Embedded: Skipping log entries during recovery.
Watch out: If entries can depend on something that is not recorded, the record must be cautious and assume a link. When playback goes on after the target, later entries may need more than the target did. Measured for this catalogue on a Ryzen 9 7900X: no gain (0.69-1.09x) if each entry builds on the one before; starting at the last full entry is as good where those are frequent
Seen in libjxl: bb5657aff8 2021-06-17 The decoder keeps, for each frame of an animation, the storage slots that it reads and writes. After a rewind it uses them to skip frames that the wanted frame and the later ones do not depend on.

### libjxl-030 — Resolve special codes into a table once per setup
Lens: lookup-tables · Source: libjxl
Principle: Short codes often stand for values that depend on a setting, such as distances that depend on the row width. Work out all of them when the setting is known and look them up later. Read the table for every code and pick with a select, so that the kind of code needs no jump.
Why it is faster: A formula with two table reads, a multiplication and a clamp becomes one load. The table has a small fixed size, so building it pays off after some hundred to a thousand uses.
Applies elsewhere: Web / backend: Resolving symbolic names in a query plan to column positions once. • Native / systems: Resolving relative offsets of an instruction set when code is loaded. • Audio / DSP / graphics: Neighbour offsets for a filter, computed once for the row stride. • Embedded: Register addresses derived from a base that is set at start-up.
Watch out: The table must be rebuilt when the setting changes. If a stream makes only a few copies, building the table can cost more than it saves. Measured for this catalogue on a Ryzen 9 7900X: it paid only from about 1000 copies on (0.88-2.09x); with 100 copies it ran at 0.41-0.72x and with 10 at 0.084-0.16x of working out each code
Seen in libjxl: bf10dc87f9 2020-08-03 Brought in the reader for coded distances in `jxl/dec_ans.h`: the constructor fills `special_distances_` from the image width, and each copy command only indexes it.

### libjxl-032 — Clamp a value to a small range and look up its class
Lens: lookup-tables · Source: libjxl
Principle: If a chain of thresholds on one number decides the outcome, every number past the outer thresholds has the same outcome. Clamp the number to the span of the thresholds and read the outcome from a table.
Why it is faster: A tree or a list of thresholds needs one test per level, with unpredictable branches or many compares. The table needs a clamp and one load, whatever the number of thresholds.
Applies elsewhere: Web / backend: Price bands, age groups or latency buckets. • Native / systems: Character classes and size classes of allocators. • Audio / DSP / graphics: Quantisers and compressor curves. • Embedded: Temperature ranges from an ADC value.
Watch out: All thresholds must lie inside the table, or both ends give wrong answers. A large table that is used rarely costs more in cache misses than a few compares. Build it only when enough items will use it. Measured for this catalogue on a Ryzen 9 7900X: with few thresholds a sum of compares in lanes was 1.35-1.73x as fast, and a table made for each row of 64 ran at 0.24-0.58x
Seen in libjxl: daa8633a82 2021-03-23 Brought in `TreeToLookupTable` in the lossless decoder: a decision tree that tests only the gradient or only the error of the weighted predictor becomes tables for context, offset and multiplier, indexed by the clamped property. It returns false when the tree does not fit the table. • cdb6a667c7 2024-06-06 Raised the limit so that the fixed trees of two fast effort levels still use the table for images of more than 10 bits, and made the table smaller. • 51242ddcee 2026-11-09 In the cost estimate for the weighted predictor, a loop over 33 cutoffs became a table of 1001 entries. The message says that a fuzzing case is 20% faster and still runs into its time limit.

### libjxl-037 — Store two candidates in one table row and pick with a mask
Lens: branching-fast-paths · Source: libjxl
Principle: When a lookup ends in a choice between two results, put both results in the same small row, together with the XOR of the two values. A compare turned into a mask then picks the right one without a branch.
Why it is faster: The choice in an entropy decoder is close to random, so a branch is often mispredicted. The masked form has a fixed cost. Storing the XOR of the two frequencies needs one AND and one XOR for the pick, and the row fits in a single 8 byte load.
Applies elsewhere: Web / backend: Weighted random choice between servers with an alias table. • Native / systems: Entropy decoders and samplers from a fixed distribution. • Audio / DSP / graphics: Picking a random grain or note by weight. • Embedded: Constant time decoding on cores with a short pipeline.
Watch out: A compiler may turn the select back into a branch, so look at the generated code. When one side is chosen nearly always, a predicted branch can be cheaper, because it breaks the data dependency. Measured for this catalogue on a Ryzen 9 7900X: alone it was 1.26-1.40x faster with many rare symbols, where both candidates come about equally often, and brought nothing (0.96-1.05x) where most picks go the same way; with four decoder states in turn it reached 1.95-3.55x, and with one class and four states ready entries were 1.38-1.44x as fast
Seen in libjxl: ff09371267 2019-12-27 The alias table for the ANS decoder in the import (`jxl/ans_common.h`) packs cutoff, right value, first frequency, offset and `freq1_xor_freq0` into 8 bytes, reads them with one load and selects with a conditional move. The comments there list the forms that were tried and why this one was kept.

### libjxl-047 — Decide a clamp from the inputs so that the sum may wrap
Lens: cpu-microopt · Source: libjxl
Principle: The clamped gradient is `a + b - c`, limited to the range between `a` and `b`. It leaves that range exactly when `c` lies outside it. So compare `c` with the smaller and the larger input, and use the sum only when it cannot be out of range.
Why it is faster: The plain sum needs one or two bits more than the inputs, which would force wider lanes and halve the number per vector. With the compare on the inputs, a wrapped sum is never selected, so the inputs may use the full lane.
Applies elsewhere: Web / backend: Median of three style limits on packed integers. • Native / systems: Predictors in image and table compressors. • Audio / DSP / graphics: Saturation decisions in 16-bit sample code. • Embedded: Avoiding 32-bit arithmetic on 16-bit cores.
Watch out: The method depends on this formula, so prove the condition again for other expressions. Wrapping must be defined: use unsigned types where signed overflow is undefined. The residual that is computed afterwards has its own range. Measured for this catalogue on a Ryzen 9 7900X: left to the compiler it ran at 0.73-2.59x with AVX-512 enabled; lanes of 16 bits written out reached 1.27-7.51x
Seen in libjxl: f413c429cf 2022-01-11 The row processor of the fast lossless encoder computes the gradient in unsigned 16-bit arithmetic and picks between it, the smaller and the larger neighbour by comparing the top left pixel with both.

### libjxl-055 — Drop build targets that rarely help
Lens: compiler-build · Source: libjxl
Principle: Every vector target compiles the hot code once more. Keep those that serve many computers with a clear gain, leave rare steps in between out, and make very large ones an option.
Why it is faster: Fewer targets mean a smaller file, a shorter build and fewer versions to test. A processor with an omitted level simply takes the next lower one.
Applies elsewhere: Web / backend: Fewer image variants in container builds. • Native / systems: Limiting GPU or CPU variants of a package. • Audio / DSP / graphics: Smaller plugin downloads. • Embedded: One build for each core family in use.
Watch out: Check with data which computers your users have. A user with a special machine should be able to turn the option on. Keep the omitted targets in a test build, or they will stop compiling.
Seen in libjxl: beb3dae3fb 2023-07-03 Default builds leave out SSSE3, with the comment that processors which have it but not SSE4 are rare. AVX-512 targets became build options, described as faster on processors that support them but with a larger binary.

### libjxl-057 — Link small tools to the shared library
Lens: compiler-build · Source: libjxl
Principle: Programs and plugins that use only the public interface of a library can load the installed shared version. Link statically only if internal functions are needed or the program has to work alone.
Why it is faster: Each static copy carries its own version of the same code. With a shared library the pages are in memory once for all programs, and downloads are smaller.
Applies elsewhere: Web / backend: Shared base layers for container images. • Native / systems: Command line tools around one engine. • Audio / DSP / graphics: Plugin bundles with a common core. • Embedded: Shared code in ROM on larger systems.
Watch out: The program now depends on a compatible version being installed, so check the interface version. Calls across the library border cannot be inlined, therefore keep the interface coarse.
Seen in libjxl: 3246b05941 2021-09-10 The GIMP plugin was linked against the shared library after it had moved to the public interface. The message gives 3.9 MB before and 49 KB after, both stripped.

### libjxl-058 — Build only what a slow check needs
Lens: compiler-build · Source: libjxl
Principle: Builds with sanitizers or other instruments take several times longer. Turn off tests, examples and install steps of bundled libraries there, because their own projects test them.
Why it is faster: The time of a check is the sum of all targets, and nobody looks at most of them. Faster checks are run more often and hold up fewer changes.
Applies elsewhere: Web / backend: Service builds that compile unused modules. • Native / systems: Large numeric dependencies. • Audio / DSP / graphics: Plugin builds for one format while testing. • Embedded: Firmware checks without demo programs.
Watch out: One normal build should still compile everything. If you changed the bundled library yourself, keep its tests.
Seen in libjxl: 06e4affa1b 2021-12-24 Left out tests, examples and installation of the bundled vector library in two sanitizer builds. The message gives 25 to 18 minutes for the address and 31 to 19 minutes for the memory sanitizer.

### libjxl-060 — Join variable length codes pairwise in lanes before writing
Lens: simd · Source: libjxl
Principle: Compute the bits and the length of each code in its own lane. Then join lanes two by two: shift the upper partner by the length of the lower one, OR the bits and add the lengths. Repeat until one lane holds a full machine word.
Why it is faster: Writing codes one at a time is a serial chain, because each position depends on all earlier lengths. Pairwise joining does the same work in a few steps with all lanes busy, and leaves one buffer update for four or eight codes.
Applies elsewhere: Web / backend: Packing varints or delta coded columns in batches. • Native / systems: Huffman and range coders with separate code and length tables. • Audio / DSP / graphics: Writing Rice coded residuals. • Embedded: A scalar join of two codes per write already saves half of the buffer updates.
Watch out: The total length must fit in the final lane in the worst case, so the code lengths need a limit. Per lane variable shifts are needed, and older instruction sets have them only as multiplications by a power of two. A shift by the full lane width must not occur or must be defined.
Seen in libjxl: f413c429cf 2022-01-11 `EncodeChunk` in the first fast lossless encoder joins 16-bit lanes to 32 bits and, for AVX2, to 64 bits, and then writes the four results with scalar code. Comments say that vector code for this last part was slower, and that on NEON the step to 64 bits was not faster.

### libjxl-062 — Keep a small float table in registers as byte planes
Lens: simd · Source: libjxl
Principle: Eight floats are 32 bytes. Store their low halves and their high halves in two 16-byte registers, turn each lane's index into byte positions, and rebuild the float from two shuffles.
Why it is faster: Reading a table with one index per lane needs a gather or one scalar load per lane. Two shuffles and an OR serve all lanes at once and never touch memory. Interpolation then needs only a second index and a multiply-add.
Applies elsewhere: Web / backend: Rate or weight tables with a handful of entries in a scoring loop. • Native / systems: Piecewise linear curves in numeric kernels. • Audio / DSP / graphics: Noise, gain and tone curves with few points. • Embedded: Coefficients for a small state machine on cores with byte shuffles.
Watch out: The table must be tiny. More than two registers need extra shuffles and selects, and a gather or a plain load may then win. Clamp the index first, because a shuffle wraps or returns zero for positions outside the register. The byte order of the lanes matters. Measured for this catalogue on a Ryzen 9 7900X: with AVX2 a single permute of eight floats was 1.17-1.92x as fast, so it is for machines with byte shuffles only
Seen in libjxl: 89889a1fb5 2021-07-12 Rewrote the noise strength lookup in vectors: the 8 points are split into two 16-byte tables, and byte positions are made by multiplying the index with `0x0202` and adding `0x0100`. Decode speed in the message rises in all five rows, for example from 26.594 to 37.234 and from 28.236 to 40.498 MP/s. It also reports output changes of about 1e-9.

### libjxl-063 — Look for runs only in steps of a whole chunk
Lens: simd · Source: libjxl
Principle: A run length coder does not need the exact start of every run. Test a full vector of items against the last value: if all are equal the run grows by the chunk size, otherwise the run ends and the chunk is coded item by item.
Why it is faster: Item-wise run detection is a chain of unpredictable branches. With chunks there is one compare and one branch for 16 items, and the coder for normal chunks can assume that all its items are plain symbols.
Applies elsewhere: Web / backend: Skipping equal blocks in a diff or a sparse file. • Native / systems: Fast compression levels and columnar encoders. • Audio / DSP / graphics: Detecting silence in blocks. • Embedded: Screen updates that skip unchanged blocks.
Watch out: Short runs inside a chunk are missed, so the output is larger for data with many of them. The end of the data needs padding or a separate path. The format must be able to express the chosen run lengths. Measured for this catalogue on a Ryzen 9 7900X: on text-like data the output had 4.4 times as many tokens; on flat rows of 65,536 a mask of changes was 1.54-1.91x as fast
Seen in libjxl: f413c429cf 2022-01-11 The fast lossless encoder works in chunks of 16 pixels. A run goes on only when all 16 residuals equal the last one, and run lengths are therefore multiples of 16 in this version. • a5417e07f1 2023-01-01 Allowed run lengths that are not a multiple of 16, together with a cache for the codes of short runs.

### libjxl-069 — Make the mirrored neighbours of the last vector with a shuffle
Lens: simd · Source: libjxl
Principle: The right neighbours of the last vector lie partly outside the row, where a mirror rule applies. All the values they need are already in that vector, so a permutation of its lanes gives them.
Why it is faster: A scalar loop for the last vector can take as long as many full vectors, which hurts for narrow tiles. A permutation takes one instruction and keeps the last vector in the same code path as the others.
Applies elsewhere: Web / backend: Moving averages over fixed size blocks with a defined end rule. • Native / systems: Stencils on small tiles. • Audio / DSP / graphics: Convolutions with mirrored or repeated edges. • Embedded: Needs a core with lane permutes, otherwise pad the row in memory.
Watch out: The radius must be smaller than the number of lanes. Rows that do not fill whole vectors need another permutation for each rest or a padded row. The mirror rule, with or without repeating the edge, changes the lane numbers. Measured for this catalogue on a Ryzen 9 7900X: from 256 values on, computing only the three values at each end one by one took 1.02-1.11x of the time
Seen in libjxl: ff09371267 2019-12-27 The separable 5x5 convolution in the import (`jxl/convolve.h`) gets the neighbours of the last vector by table lookups on its lanes. Versions for the size of the rest are made by a template parameter. • 1b3ce3ab93 2024-12-20 Computes the lane numbers for the mirror at run time with vector operations, once before the rows are processed.

### libjxl-076 — Change one shared state on the way down and undo it on return
Lens: memory-layout · Source: libjxl
Principle: A tree walk that passes a set of limits to each child does not need a copy per node. Only one entry changes per step, so save that entry, change it in the shared set, visit the child, and put the old value back.
Why it is faster: Copying costs the size of the whole set at each node, and storing a set per node multiplies it by the size of the tree. Undoing needs one saved value for each level of the current path.
Applies elsewhere: Web / backend: Permission or scope checks in nested documents. • Native / systems: Backtracking search in puzzles and planners. • Audio / DSP / graphics: Scene graph traversal with one matrix stack. • Embedded: Parsers with a fixed stack.
Watch out: Every way out of the function must restore the state, also errors. Threads cannot share the set, so each branch given to another thread needs a copy. For deep trees use an explicit stack with a limit. Measured for this catalogue on a Ryzen 9 7900X: in deep and thin trees a log of changes with its own stack was as fast (0.90-1.00x)
Seen in libjxl: 5db4559b20 2026-06-17 The check of a modular tree stored the ranges of all properties for every node. It now has one set of ranges and a stack of work items with the saved limits. The message explains that the size of the tree is no longer a factor in the memory. The stack is limited to 2048 entries.

### libjxl-093 — Do the step that enlarges the data last
Lens: scheduling · Source: libjxl
Principle: If independent steps can run in any order and one of them makes the data larger, run it after the others. For scaling up in two directions, scale the columns while the rows are still short.
Why it is faster: Every step before the enlargement handles fewer values and smaller buffers. Doubling the rows first on half width lines takes half of the work and half of the memory of the other order.
Applies elsewhere: Web / backend: Filter and aggregate before joining or unnesting. • Native / systems: Decompress after selecting, not before. • Audio / DSP / graphics: Mix in mono before spreading to many channels. • Embedded: Process packed samples before widening them.
Watch out: The steps must give the same result in either order. Rounding in between can break that for integers, so check against the old output. The last step now writes to final output rows, which must be wide enough. Measured for this catalogue on a Ryzen 9 7900X: row by row it ran at 1.05-1.68x of widening all rows first, but at 0.78-0.82x of widening row by row straight into the output (dav1d-061) for 64 x 64, and at 0.94-1.00x for larger pictures
Seen in libjxl: be83e194cf 2023-05-22 The jpegli decoder scaled chroma horizontally before vertically and kept full width rows in its buffers. The order was turned round and the buffers now have the width of the chroma plane. For the 2x2 sampled test image the memory table shows the decoder peak going from 894104 to 777368 bytes. jpegli left the repository in 852c44e806.

### libjxl-096 — Replace a statistic of the whole input by a constant to allow streaming
Lens: scheduling · Source: libjxl
Principle: A formula that uses the maximum or the mean of all data forces a full pass before the first output. Often a constant chosen from many typical inputs works as well, and then each part can be finished on its own.
Why it is faster: Without the global value there is no reason to keep the data, and no wait between two phases. Parts can also be processed in parallel or in any order.
Applies elsewhere: Web / backend: Fixed histogram ranges and not ranges from the data. • Native / systems: Normalising with constants from a training set. • Audio / DSP / graphics: Fixed gain or a running estimate in place of peak normalisation. • Embedded: Calibration values from production tests.
Watch out: Unusual inputs far from the typical range can get visibly worse, so test the extremes and clamp. A running maximum of the data seen so far is a middle way, but makes the result depend on order. Measured for this catalogue on a Ryzen 9 7900X: keeping the row strengths of the first pass was as fast (0.98-1.03x) and exact; the constant was off by 0.98-3.59 percent on typical input, far more on unusual input
Seen in libjxl: 44ef700115 2023-03-02 To write the headers with the first rows, the jpegli encoder dropped the maximum of the quantisation field from its table calculation and changed the constants. The message calls the effect on size and quality neutral; the total size in it goes from 3450590 to 3447144 bytes. • 0b9798631c 2023-03-03 The field is then compared with a fixed value and not with its maximum. The results change slightly: 3447144 to 3448922 bytes, and encoding goes from 31.597 to 30.989 MP/s in this step. jpegli left the repository in 852c44e806.

### libjxl-103 — Number the parts and write them in the order they are ready
Lens: io · Source: libjxl
Principle: If the container allows numbered parts, write each finished part at once with its number. Readers that need the original order sort by number. The table that must come first logically can be written last.
Why it is faster: The writer neither waits for a slow early part nor keeps later ones in memory, and it does not have to seek back to fill in sizes. So it works on a pipe.
Applies elsewhere: Web / backend: Multipart uploads with part numbers. • Native / systems: Result files from many workers. • Audio / DSP / graphics: Packets with sequence numbers. • Embedded: Log pages with a sequence number in flash.
Watch out: Readers that stream need the parts in order and must now buffer or seek. Every number has to occur exactly once, and a missing part must be detected. The numbers cost a few bytes for each part. Measured for this catalogue on a Ryzen 9 7900X: with parts of 16 KB it was no faster than writing in order through a ring (1.00x), only the waiting parts are saved; with parts of 100 bytes it was 2.2-2.3x faster; a reader that restores the order pays for it
Seen in libjxl: 10bafccd23 2026-06-11 Added an output mode in which the encoder writes the groups in numbered boxes of the container as they are encoded. The table of contents follows with a lower number, so that a decoder handles it first.

### libjxl-110 — Append one bit stream to another by whole shifted words
Lens: compression · Source: libjxl
Principle: To put a finished stream after another one that ends in the middle of a byte, read whole words and shift each by the fixed bit offset. Take the bits that fall out of a word from memory again for the next one, or carry them along.
Why it is faster: The offset is the same for the whole copy, so a word needs one or two loads, two shifts, an OR and one store. When the bits are read again, no step depends on the one before. Writing the stream again byte by byte through the bit writer does the same buffer work for each byte.
Applies elsewhere: Web / backend: Joining bit packed blocks made by several workers. • Native / systems: Encoders that code blocks in parallel. • Audio / DSP / graphics: Joining side information and payload of a frame. • Embedded: Shifting a bitmap to a pixel offset.
Watch out: With an offset of zero the shift by the full word size is undefined in many languages, so use a plain copy there. The tail that does not fill a word needs its own code. The snippet uses 32-bit words. Measured for this catalogue on a Ryzen 9 7900X: from 300 bytes to 4 KB lanes ran at 0.93-1.33x of it; with 40 bytes at 1.01-1.07x if they take both neighbours from registers, else at 0.42-0.45x; carrying the rest in a register instead was equal with 40 bytes and 1.5-2.2x slower from 300 bytes to 4 KB
Seen in libjxl: f413c429cf 2022-01-11 `AppendWriter` in the first fast lossless encoder joins the separately written channels of a group: a plain copy when the target is at a byte border, otherwise 8 bytes at a time with the carried bits, and byte writes for the end.

### libjxl-112 — Give every independent part its own statistics
Lens: compression · Source: libjxl
Principle: When data is written in parts, build the code for each part from that part only. No shared code has to be known in advance, and local statistics often describe the data better.
Why it is faster: Parts can be coded as soon as they are complete and in any order. If their contents differ, separate codes are shorter than one that fits the average, as long as the parts are large compared with a code table.
Applies elsewhere: Web / backend: Dictionaries for each row group of a columnar file. • Native / systems: Parallel compression in independent blocks. • Audio / DSP / graphics: Codes per frame or per tile. • Embedded: Independent log blocks that survive the loss of others.
Watch out: Every part carries its own table, which costs space for small parts. Building many codes takes encoder time, as the table shows. Similar parts can share a code by a reference to an earlier one. Measured for this catalogue on a Ryzen 9 7900X: no smaller output if the content is alike everywhere, and no gain in speed over one code for all (0.75-1.14x)
Seen in libjxl: 2dd577786d 2024-01-17 In streaming mode every modular stream got its own tree and codes. In the first table of the message the total falls from 23085552 to 22541227 bytes and decoding goes from 23.922 to 24.903 MP/s, while encoding gets slower, from 4.354 to 3.800 MP/s.

### libjxl-115 — Blur with a recursive filter whose cost does not grow with the radius
Lens: signal-processing · Source: libjxl
Principle: A bell shaped kernel can be written as a sum of a few cosines cut off at a point where they are zero. The convolution with one such cosine follows a recurrence with two earlier outputs and two inputs.
Why it is faster: Direct convolution takes one multiplication for each tap. The recurrence takes the same few operations per sample for any radius. Several cosines are independent and share the inputs, so they can run side by side.
Applies elsewhere: Web / backend: Smoothing long time series with any window length. • Native / systems: Background estimation in image analysis. • Audio / DSP / graphics: Blur, glow and envelope smoothing with large radii. • Embedded: Long smoothing filters without a long coefficient table.
Watch out: Rounding errors stay in the recurrence, since its poles lie on the unit circle, so long rows need doubles or a restart now and then. For a radius of a few samples direct convolution is faster. The borders have to be handled by the caller. Measured for this catalogue on a Ryzen 9 7900X: with 9 taps it ran at 0.52-0.63x of the plain loop and with 33 at 0.74-1.30x; it pays for long filters
Seen in libjxl: 50bbf27d90 2020-06-10 Brought in `jxl/gauss_blur.cc` with a Gaussian made of three cosine terms. The coefficients are solved once per sigma. In the row version four outputs are made at a time by expanding the recurrence, with a note that going further might cost precision; columns are filtered in vectors.
