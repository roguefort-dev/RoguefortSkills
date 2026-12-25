# libvips — technique cards (36)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### libvips-NNN " libvips.md

### libvips-002 — Build all smaller levels while the base level streams past
Lens: algorithms · Source: libvips · Also: FLAC
Principle: Each level keeps a pair of rows. When both are filled, average them into one row of the next level, which does the same. The base image is read once, from top to bottom.
Why it is faster: Making each level from the base reads the base again and again. Here every level is made from the one above, so all levels together cost about a third of the base. Each keeps only a few rows, and those are still in the cache when they are averaged.
Applies elsewhere: Web / backend: Roll minutes up into hours and days while events arrive. • Native / systems: Build min and max summaries of all block sizes during one scan. • Audio / DSP / graphics: Compute waveform peaks for all zoom levels in one read. • Embedded: Keep multi-rate averages of a sensor with one pair of values per level.
Watch out: Integer averages round once per level, so results differ from one large average. Odd sizes need a rule for the last row and column. The snippet drops an unpaired row. Measured for this catalogue on a Ryzen 9 7900X: making each level from the stored level above tied up to 1920 x 1088 (0.93 to 1.23x of this) and was 1.19 to 1.32x slower at 8192 x 8192
Seen in libvips: 5494f610e2 2007-08-29 The TIFF pyramid writer of the first import already shrinks finished strips into the layer below. • be5052d0c3 2015-02-13 Wrote the base layer straight to the output and appended the smaller layers, instead of copying the base from a temporary file. The ChangeLog calls the rewritten writer about 3 - 4x faster at making pyramids. • 187a12987a 2015-02-14 Added one fast shrink by two for all pyramid writers. • e375f0ec66 2015-02-14 Used it in the deep zoom writer. • Also seen in FLAC (flac-003): d4e0ddbdca 2001-04-18 Summed the residual magnitudes only for the highest partition order and built the sums of each lower order by adding neighbours; the orders are then evaluated from fine to coarse. • 1109e7f808 2007-01-24 Removed the older path without precomputed sums and the separate array of magnitudes it needed.

### libvips-004 — Compute which grid cells a tile touches instead of testing them all
Lens: algorithms · Source: libvips
Principle: In a regular grid the first and last cell under a rectangle follow from a division. Loop over that small block of cells, and create the state of a cell when it is first touched.
Why it is faster: Testing every cell makes the cost of each tile grow with the grid, although a tile touches a few cells. Setting up all cells in every thread is worse still. The division costs the same for ten cells and for a million.
Applies elsewhere: Web / backend: Compute the page numbers for a scroll position instead of testing every row. • Native / systems: Find the blocks of a fixed-size chunked file by division. • Audio / DSP / graphics: Compute the beats under a time range from the tempo. • Embedded: Find the touched key from the coordinates.
Watch out: It needs cells of equal size and spacing. Cells smaller than their slot still need a test against their real bounds.
Seen in libvips: feae09e9cd 2022-12-29 Computed the inputs a request touches from the cell size, and made input regions on demand. Before, each thread made a region on every input at the start, which was very expensive for large arrays.

### libvips-005 — Track the rectangle of real content instead of testing pixels
Lens: algorithms · Source: libvips
Principle: If you added the empty border yourself, you know where the content is. Carry that rectangle along, scale it with every level, and test tiles against it.
Why it is faster: Testing the pixels of a tile means computing them first. The rectangle answers with four comparisons and no pixels at all. Rounding outwards at each level keeps it safe.
Applies elsewhere: Web / backend: Keep the range of rows that hold data and skip requests outside it. • Native / systems: Keep the used part of a sparse buffer as a range. • Audio / DSP / graphics: Track the first and last sounding sample of a padded clip. • Embedded: Keep a dirty rectangle for the display.
Watch out: Tiles inside the rectangle that happen to be blank are still written; combine it with a pixel test if that matters. Empty content needs a rectangle that overlaps nothing. Measured for this catalogue on a Ryzen 9 7900X: if blank tiles are scattered or absent it gained nothing (0.94 to 1.06x); a test of each tile found those
Seen in libvips: b20a9f78dd 2013-06-19 Tracked the rectangle of real pixels through the pyramid for centred output. Before, it tested tiles pixel by pixel and started a group of threads for each tile.

### libvips-006 — Slide a histogram along the row instead of sorting each window
Lens: algorithms · Source: libvips
Principle: For medians and other rank filters on 8-bit data, keep a histogram of the window. Moving one pixel removes one column and adds one. The wanted rank is then found by adding up bins.
Why it is faster: Sorting a window costs more than its area for each pixel. The update touches two columns only, so the cost grows with the height of the window, plus a scan of at most 256 bins. For small windows that scan costs more than a sort, so use a limit.
Applies elsewhere: Web / backend: Keep a moving percentile of response times with buckets. • Native / systems: Compute sliding quantiles over small integers. • Audio / DSP / graphics: Run a median filter over quantised pitch values. • Embedded: Remove spikes from 8-bit sensor data with a wide median.
Watch out: It fits data with few distinct values; 16-bit data needs coarser levels of bins. Choose the switch point by measurement. Measured for this catalogue on a Ryzen 9 7900X: at 3 x 3 it gained only 1.08 to 1.78x over a sort; adding up coarse bins first was another 1.16 to 2.77x faster in every case
Seen in libvips: 5494f610e2 2007-08-29 In the first import, im_lhisteq.c slides a histogram for local equalisation. • fa3c92c19b 2017-01-22 Added a limit on contrast to the local equalisation that uses the sliding histogram. • 3cd774a10c 2021-01-12 Added a histogram path to the rank filter for 8-bit images: around 10x faster for 20x20 windows and the same speed for 3x3.

### libvips-008 — Merge several close pairs after each full comparison
Lens: algorithms · Source: libvips
Principle: Clustering by joining the closest pair compares all pairs before each join. Collect the best few pairs in one scan and join them all, leaving out those whose members were already joined.
Why it is faster: The scan is quadratic and dominates. Using one scan for ten joins divides the number of scans by up to ten. The later pairs of a batch may no longer be the closest, so the result can be slightly worse.
Applies elsewhere: Web / backend: Merge near-duplicate records in batches between two comparisons. • Native / systems: Collapse several edges of a mesh for each update of the priority list. • Audio / DSP / graphics: Merge similar grains or palette colours in groups. • Embedded: Reduce a list of zones offline with a small batch size.
Watch out: Compare quality with the one-at-a-time version. A pair must not use an item that was changed in the same batch. Measured for this catalogue on a Ryzen 9 7900X: from 768 items on, storing the nearest of each item was 1.8 to 5.8x faster at equal error; brotli-013 was 1.6 to 6.1x faster at up to 2.1x the error
Seen in libvips: c605153852 2011-06-10 Joined the lines of an approximate filter in batches of the ten closest pairs. A comment warns that higher values are faster but can raise the average error.

### libvips-010 — Flood fill by whole runs, not by single pixels
Lens: algorithms · Source: libvips
Principle: From a start pixel, widen left and right to the border and fill the run at once. Then look at the lines above and below that run and note one start point for each open stretch.
Why it is faster: A fill by pixels puts every pixel on a list and tests each several times. Runs follow the memory order, so the inner loop is a plain scan. The list holds a few entries for each line.
Applies elsewhere: Web / backend: Mark connected areas in a grid view by row ranges. • Native / systems: Label components with runs and join them between lines. • Audio / DSP / graphics: Select a region of a spectrogram by runs of bins. • Embedded: Fill a shape on a display with horizontal block writes.
Watch out: The filled mark must make a pixel count as closed, or the loop never ends. "Open" must be false outside the image. The "before" side is the usual plain form. Measured for this catalogue on a Ryzen 9 7900X: in noise it ran at 0.84 to 1.05x of the fill by pixels; in open fields meshopt-029 was 1.3 to 2.2x faster
Seen in libvips: cb888b9765 2009-12-27 Rewrote the flood fill with scan lines, kept in blocks of 1000 that are read and written in turn. The ChangeLog says typically 4x faster. • 3d959dbe3b 2009-12-30 Added more speedups, among them a shorter test for each pixel.

### libvips-015 — Carry a finished analysis along with the data
Lens: laziness · Source: libvips · Also: SVT-AV1
Principle: If an input already contains the result of an expensive analysis, such as a colour table, keep it as metadata. The output stage uses it and analyses only when it is missing or when asked to.
Why it is faster: Finding a good colour table means a histogram and clustering for each frame. The author of the input has already paid for that. Passing it on also avoids the comparison that decides whether two frames may share a table.
Applies elsewhere: Web / backend: Pass on the dimensions or hash that an upstream service already computed. • Native / systems: Keep sort order and statistics with a table when it is copied. • Audio / DSP / graphics: Carry loudness and key data with a track rather than measuring it again. • Embedded: Store the calibration result with the raw data.
Watch out: The stored result is valid only if the data was not changed in between. Drop it after an edit, or let the user force a new analysis.
Seen in libvips: f26f0b09b8 2022-05-23 Kept the palette of a GIF as metadata and reused it when saving, unless a new analysis is asked for. • 557fc76634 2022-11-07 Used one global palette also when the allowed error between palettes is so high that a frame would never get its own. • Also seen in SVT-AV1 (svtav1-040): 6404a1bc8e 2026-06-19 Writes the list of blocks to filter straight into a store per 64×64 region during the filter search and reuses it when the filter is applied. If the search did not run, or with larger superblocks, the list is made as before.

### libvips-016 — Look at the selector first and compute only the input it picks
Lens: laziness · Source: libvips
Principle: When a mask chooses between two inputs, compute the mask for the area first. If it is uniform there, prepare just the chosen input and pass it through. Only mixed areas need both.
Why it is faster: Masks are mostly large plain areas with thin borders. For those tiles half of the upstream work disappears, and so does the selection for each pixel. The scan of the mask stops at the first value that differs.
Applies elsewhere: Web / backend: Evaluate a feature flag before fetching the data of both variants. • Native / systems: Check a block's validity bitmap before decoding either column. • Audio / DSP / graphics: Read the crossfade curve first and skip the silent source. • Embedded: Test the overlay mask of a line before reading the overlay from memory.
Watch out: If the inputs share a source that is read in order, skipping one may change the order of reads. For masks that are mixed everywhere, the scan is wasted, though short. The "before" side is the usual plain form. Measured for this catalogue on a Ryzen 9 7900X: with mixed tiles everywhere it gained nothing (1.00-1.01x); the same choice made for each line instead of each tile was 1.15-1.47x as fast as this
Seen in libvips: 5494f610e2 2007-08-29 In the first import, im_ifthenelse.c and im_blend.c compute the condition first and ask only one input when the condition is uniform in the area.

### libvips-017 — Do not encode and store tiles that are blank
Lens: laziness · Source: libvips
Principle: Compare each output tile with the background before it is encoded. If all values lie within a small tolerance, skip it, and let the reader show a default tile.
Why it is faster: The test stops at the first pixel that differs, so tiles with content cost very little. Blank tiles save the encoder, the file and its directory entry. In scans and maps a large part can be blank.
Applies elsewhere: Web / backend: Do not store cache entries for empty results; use one shared marker. • Native / systems: Write zero blocks as holes in a sparse file. • Audio / DSP / graphics: Mark silent blocks with a flag instead of encoding them. • Embedded: Send only the display tiles that are not plain background.
Watch out: The reader must know what a missing tile means. A tolerance drops faint content, so the output differs by design. The "before" side is the state without the option. Measured for this catalogue on a Ryzen 9 7900X: without blank tiles it tied (0.97 to 1.01x); a test for each line of a tile, inside the encoder, was 1.09 to 1.45x faster with blanks
Seen in libvips: bf65adc92b 2015-11-24 Skipped tiles equal to the background when writing map tiles. • 8a31df3214 2016-04-26 Allowed a difference of up to 5, because noise and compression artefacts defeat an exact test. • 51dbf607dd 2018-12-19 Made it an option for all layouts.

### libvips-019 — Ask the stage before you for a block of lines, not for single lines
Lens: amortization · Source: libvips
Principle: A stage that reads its input line by line should request several lines at once, up to a bounded block. This matters when an earlier stage needs extra lines around each request.
Why it is faster: Every request carries a fixed cost: the margin for a filter window, or a whole tile for a rotation. For single lines that margin is computed again and again. A block shares it, at the price of a slightly larger buffer.
Applies elsewhere: Web / backend: Fetch rows from a service in pages rather than one call for each row. • Native / systems: Read several records through a layer that decompresses whole blocks. • Audio / DSP / graphics: Pull 64 samples at a time from a resampler that needs history around each call. • Embedded: Read a burst of sensor values, since each bus transaction has a fixed header.
Watch out: Large blocks raise memory use and can break the forward order of a sequential source shared by several threads. Keep an upper bound.
Seen in libvips: da53d0e12b 2023-08-13 Made the vertical and horizontal box shrink fetch larger chunks, because single lines caused severe overcomputation after coordinate transforms. • ec0b7fa62f 2025-05-10 Let the vertical shrink work on up to 16 lines at a time, with bounded memory.

### libvips-020 — Compute everything in one run and cut it into pages as it arrives
Lens: amortization · Source: libvips
Principle: If an output has many pages or frames, do not start the pipeline once for each. Run it once from top to bottom and split the stream of lines at the page borders inside the write callback.
Why it is faster: Each run has a start and an end: threads, caches and buffers are set up, and at the end workers wait for the last tile. For small pages this is most of the time. A single run stays busy across borders and reads the input in order.
Applies elsewhere: Web / backend: Stream one query and split it into files, instead of one query for each file. • Native / systems: Run one scan and cut its output into partitions. • Audio / DSP / graphics: Render a whole album in one pass and split at the track marks. • Embedded: Log in one continuous transfer and mark records inside it.
Watch out: A block can end inside a page and can hold several pages, so test the border for each line. An error now affects all pages that follow.
Seen in libvips: f41c1439c9 2019-02-17 Changed the ImageMagick saver to one pass that cuts blocks into pages in the write callback. • 2d9c50735f 2022-09-08 Collected WebP frames from one pass in the same way. The ChangeLog speaks of better speed and efficiency for animated WebP.

### libvips-022 — Answer a request from any cached area that encloses it
Lens: caching · Source: libvips
Principle: When cached results cover ranges or rectangles, a lookup should not ask for an equal key. Look for an entry that contains the request and return a part of it.
Why it is faster: Pipelines ask for nearly the same area again and again: once with a margin, once without. With equal keys all of these miss. The containment test is a few comparisons over a short list of recent entries, far less than computing the area again.
Applies elsewhere: Web / backend: Serve last week from a cached month. • Native / systems: Answer a small read from a larger cached extent. • Audio / DSP / graphics: Cut a short window from a longer cached spectrum or waveform. • Embedded: Take one register value from a block that was just read.
Watch out: Limit the list, because the search is linear. Returning a view keeps the whole larger entry alive. The "before" side is the usual plain form. Measured for this catalogue on a Ryzen 9 7900X: alone it gained nothing when areas were asked for from small to large (0.98 to 1.03x); together with libvips-077 it was 2.34 to 3.36x faster
Seen in libvips: 5494f610e2 2007-08-29 In the first import, the buffer lookup in buffer.c walks the finished buffers of an image and takes one whose rectangle includes the request.

### libvips-023 — Skip forward by reading small chunks into the cache
Lens: caching · Source: libvips
Principle: When a thread asks a forward-only source for something ahead of the read position, read the lines between in chunks of fixed height and let the cache keep them. Do not wait for others to get there, and do not read the gap in one piece.
Why it is faster: Waiting for the thread that should read the gap can deadlock or end in timeouts. Reading ahead turns the gap into cached lines which that thread then finds. With a fixed chunk height, memory does not grow with the size of the gap.
Applies elsewhere: Web / backend: Skip to a byte offset of a stream with a small buffer instead of loading all before it. • Native / systems: Seek in a pipe or a compressed stream by reading fixed blocks. • Audio / DSP / graphics: Skip to a time stamp by decoding packet after packet into the same frame. • Embedded: Discard unread FIFO data in blocks of the FIFO size.
Watch out: If threads can fall further behind than the cache reaches, their lines are gone. Bound that distance or size the cache for it.
Seen in libvips: 73f8263286 2012-07-14 Allowed forward jumps in sequential sources by reading and throwing away what lies between. • 4bb3eba029 2012-08-24 Read ahead into the cache instead of stalling the thread. • 12c0e62f73 2024-04-18 Read the gap in chunks, because a long skip in a very large image could allocate without limit. • 848df24c23 2024-04-19 Chose the tile height of the source as chunk height.

### libvips-028 — On a cache hit, refresh the entries the result depends on as well
Lens: caching · Source: libvips
Principle: If cached results are built from other cached results, a hit on one is also a use of its inputs. Give them all the new time stamp.
Why it is faster: Otherwise only the last step looks fresh. The expensive loaded file behind it ages while it is in use, is dropped, and the next different operation on it must load it again. The walk covers a few links and is far cheaper than that.
Applies elsewhere: Web / backend: Refresh the cached user record when a page fragment made from it is served. • Native / systems: Refresh a base layer when an object derived from it is requested. • Audio / DSP / graphics: Keep a decoded clip fresh while its waveform or effects are used. • Embedded: Mark the parent font as used when a cached glyph is drawn.
Watch out: Advance the clock once for each hit, before the walk. The input graph must have no cycles for the order to make sense, though the test above also stops on them.
Seen in libvips: dc21cfb06f 2025-01-26 Made a hit update the time stamps of all upstream operations. Before, the source image could be forced out by the operations performed on it, although it was still in use.

### libvips-033 — Read an expensive function from a table and interpolate
Lens: lookup-tables · Source: libvips · Also: SVT-AV1, SuperCollider, Cycles
Principle: If the argument lies in a known range, store the function at evenly spaced points. At run time take the two neighbours and mix them by the fraction.
Why it is faster: A cube root or a power takes many times longer than two loads, a multiplication and an addition. Interpolation makes the error fall with the square of the step, so a moderate table is precise. A very large table would lose its gain to cache misses.
Applies elsewhere: Web / backend: Precompute an easing curve. • Native / systems: Tabulate logarithms for a scoring loop. • Audio / DSP / graphics: Read sines, windows and waveshapers from tables. • Embedded: Linearise a sensor with a small table in flash.
Watch out: Check the error where the function is steep; near zero a root needs a finer step or a separate formula. The last point needs its own entry or a clamp. Measured for this catalogue on a Ryzen 9 7900X: near zero a root was far off with even steps; interpolating 8 to 16-bit input was 6.5 to 9x slower than a full ready table
Seen in libvips: 5494f610e2 2007-08-29 In the first import, im_XYZ2Lab.c reads the cube root from a table of 100,000 entries with interpolation. The ChangeLog says 5x faster. • 63a06e5f81 2012-11-01 Used one table for all colour channels, with more points from float to integer and fewer the other way. • Also seen in SVT-AV1 (svtav1-046): 796bc3132d 2021-08-25 Computes log(1 + x) for the noise level with 32 entries per unit and linear interpolation, and a straight line for large inputs. • Also seen in SuperCollider (supercollider-040): 5616d53aca 2010-06-03 Functions get a method that returns a sampled version of themselves: by default 80 points between 0 and 1, read with linear interpolation, and with the argument limited to the range. • Also seen in Cycles (cycles-035): 2ef535b597 2014-06-20 Sampling of a rough reflection model uses a precomputed table, because the direct method disturbed the even distribution of the random numbers. The price in the message is 1 MB of memory and 0.03 s start-up time on a quad-core CPU. • 022a6a0cf7 2015-04-05 Went back to a calculation on GPUs only, since reading texture memory was dearer there: about 2% faster for the BMW scene on a GTX 560 Ti. The table stayed on the CPU until January 2023. Then it was deleted because the two methods gave quite different results, and all devices now use a refined form of the calculation.

### libvips-034 — Use the exponent and top bits of a float as the table index
Lens: lookup-tables · Source: libvips · Also: ispc, Mesa
Principle: For a function over many orders of magnitude, take the index straight from the bits of the number. Each power of two then gets the same number of segments. Within a segment use a short polynomial.
Why it is faster: Even steps waste entries on large values and lack them near zero. The bit pattern gives a logarithmic scale for one shift. A parabola in each segment reaches high precision with few entries, and replaces a power function.
Applies elsewhere: Web / backend: Bucket latencies by the top bits of the number for a histogram with constant relative error. • Native / systems: Do the same for size classes in an allocator. • Audio / DSP / graphics: Convert gain to decibels from exponent and mantissa. • Embedded: Compute a fast logarithm from the count of leading zeros plus a table.
Watch out: Handle zero, negative values, NaN and values outside the range before the lookup. A kink in the function should fall on a border between segments. The layout in the snippet was written for this catalogue. Measured for this catalogue on a Ryzen 9 7900X: a table with even steps (libvips-033) was 1.03 to 1.4x faster where its error, up to 1% and more near zero, is acceptable. Straight pieces instead of parabolas are faster still: 104 pieces between 2^-13 and 1 leave about one byte in thirty off by one. For a gain that rises without limit towards zero, it was the fastest of three tables: as fast as even steps or up to 2.3x faster.
Seen in libvips: 80c58d1484 2026-12-19 Replaced the transfer curves for high dynamic range output with such tables: 64 segments for each power of two from 2^-48 to 2^8, with a parabola in each. • Also seen in ispc (ispc-009): 0c5d7ff8f2 2012-04-27 Adds this conversion from float to 8-bit sRGB from @rygorous: 104 entries that each hold a start value and a slope in one 32-bit word. The comment states a maximum error of 0.544403 for the whole function, compared with 0.5 for exact rounding. • Also seen in Mesa (mesa-048): e3b5e2db1b 2013-08-06 Adds a table with linear interpolation for the conversion from linear values to 8-bit sRGB, with the table made by a generator script. The message says it should be much faster and seems to work in softpipe.

### libvips-036 — Look up an angle from a few top bits of both coordinates
Lens: lookup-tables · Source: libvips
Principle: When only a rough direction is needed, keep the top four bits of each signed component and join them to one 8-bit index. A table of 256 entries then holds the angle.
Why it is faster: An arc tangent takes dozens of cycles and works on floats. The table fits in four cache lines and needs only shifts and one load. It suits steps that round the angle to a few directions anyway.
Applies elsewhere: Web / backend: Quantise swipe directions with a small table. • Native / systems: Join two small enumerations into one index instead of nested switches. • Audio / DSP / graphics: Look up the pan law for two coarse coordinates. • Embedded: Get the sector of a two-axis joystick from a table.
Watch out: Small gradients become very coarse, and those between 0 and 15 in both axes all give the same angle. Rounding down also shifts the angle a little. The two sides agree exactly only on multiples of 16. Measured for this catalogue on a Ryzen 9 7900X: with 8-bit parts a table of all pairs (ffmpeg-070) mostly tied and is exact; in the native build a polynomial (volk-050) was 1.03 to 1.21x faster and exact
Seen in libvips: ae82877e66 2018-03-14 Tried a table for the angle in the Canny edge detector, with 4 bits of precision for each axis.

### libvips-039 — Test for opaque and empty pixels before undoing premultiplication
Lens: branching-fast-paths · Source: libvips
Principle: If alpha is 255 the colour is already right, and if it is 0 there is no colour. Only the pixels in between need the division.
Why it is faster: In most images nearly all pixels are one or the other. The branch is easy to predict because such pixels come in long runs. It replaces three multiplications and three divisions.
Applies elsewhere: Web / backend: Skip decoding steps for strings without escape characters. • Native / systems: Treat a scale factor of one as a plain copy. • Audio / DSP / graphics: Skip the gain stage at unity gain. • Embedded: Copy opaque sprite pixels and blend only the edges.
Watch out: In vector code a mask or a reciprocal table can beat the branch. Images with noise in alpha make the branch hard to predict. Measured for this catalogue on a Ryzen 9 7900X: tested pixel by pixel it gained nothing on noise and lost to highway-048 everywhere; testing 16 pixels at once, with highway-048 for mixed blocks, was 3.0 to 8.4x faster
Seen in libvips: 3f6f3bd3c1 2015-01-27 Added the path for opaque pixels to the slide reader, which avoids multiply and divide.

### libvips-043 — Choose the shape of a work unit by how the operation reads
Lens: cpu-microopt · Source: libvips
Principle: Let each operation say which shapes of area it can deliver cheaply. Use wide, thin strips for operations that work pixel by pixel, taller strips where neighbours in y are needed, and small squares where coordinates are turned. The strictest wish in a pipeline wins.
Why it is faster: Rows are contiguous in memory, so strips give long inner loops and match how files are read. A rotation asked for a strip needs a column of the input, and with it nearly the whole image. A window operation computes its overlap again for each thin strip.
Applies elsewhere: Web / backend: Page an export by rows for a list and by blocks for a map. • Native / systems: Tile a matrix job by rows for scaling and by squares for a transpose. • Audio / DSP / graphics: Process scanlines for colour changes and tiles for a warp. • Embedded: Send whole lines to a display after a colour change, and blocks after a rotation.
Watch out: A header pass and a data pass must report the same shape. A small tile shape also makes more pieces, so per-piece overhead must be low. The sizes here are examples. Measured for this catalogue on a Ryzen 9 7900X: at 4096 x 4096, squares copied through a small buffer (fftw-029) were 2.1 to 9.9x faster than plain squares; small images were often faster line by line with typed copies
Seen in libvips: 5494f610e2 2007-08-29 Demand hints were present in the first import: im_demand_hint.c defines them and threadgroup.c turns them into tile sizes. • 8e7d7063b2 2011-11-05 Lowered the small square tile from 512 to 128, since 512 was too large for large images. • c54bfddfee 2011-12-10 Corrected the hint of the slide reader and added a tile cache. Timings in the TODO file: 15m27.8s before the cache, when every tile was decoded four times, and 9m4.3s with it. • 6bc564a1e1 2018-12-07 Asked for small tiles in composite, so that each request touches few of the images on top. • dfdf899c92 2020-06-06 Used thin strips for the vertical reduce.

### libvips-049 — Get the four bilinear weights from one product
Lens: cpu-microopt · Source: libvips
Principle: The weights of the four corners are products of x, y and their complements. Compute x * y once, and get the other three by subtraction.
Why it is faster: Four products and two complements become one product and a few subtractions. This runs once per pixel before the loop over the channels. It can also replace a large table of weights.
Applies elsewhere: Web / backend: Share products when blending four map tiles by position. • Native / systems: Do the same for the eight weights of a trilinear lookup. • Audio / DSP / graphics: Use it for two-dimensional wavetable positions. • Embedded: Save three multiplications on a core with a slow multiplier.
Watch out: If the products are shifted down before the subtraction, the weights round differently from four separate products, though they still add up to one. For 8-bit data a table was faster in one measurement of the project, so test both. The snippet keeps full products; the project uses two products and shifts them. Float versions differ in the last bit. Measured for this catalogue on a Ryzen 9 7900X: it ran at 0.84 to 1.11x of four products, so no gain to count on; a table (snes9x-093) was mostly faster with one channel or 5-bit positions
Seen in libvips: 5494f610e2 2007-08-29 In the first import, im_affine.c looks the weights up in a table with two indexes. • dfd97464b0 2011-01-07 Recorded timings in the TODO file. Float image: 5.2 s with tables, 4.2 s with computed weights. 8-bit image: 3.7 s with tables, 4.2 s with computed fixed-point weights. • 220e2a02eb 2011-01-12 Got two of the four float weights by subtraction, one operation fewer. • da402cee23 2019-05-14 Used the same scheme in the fixed-point version.

### libvips-050 — Multiply 8-bit colour by alpha with integers only
Lens: cpu-microopt · Source: libvips · Also: Skia
Principle: Dividing by 255 with rounding can be done with two shifts and two additions. This keeps a premultiply step in integers instead of going to floating point and back.
Why it is faster: A round trip through floats quadruples the data size and adds two conversions for each value. The integer form stays in 16 bits, so vector code handles many values at once. If the next stage takes 8 bits, no conversion stage is left.
Applies elsewhere: Web / backend: Blend canvas pixels with integer arithmetic. • Native / systems: Scale any 8-bit fraction this way. • Audio / DSP / graphics: Apply an 8-bit volume to samples with one multiplication and shifts. • Embedded: Blend sprites without a divider or floating-point unit.
Watch out: The formula in the snippet is a common exact one, not the one in the project, which can differ by one step. Stored 8-bit premultiplied colour loses precision at low alpha, so keep more bits if the image is processed further. Measured for this catalogue on a Ryzen 9 7900X: in the baseline build a multiplication and a shift (dolphin-248) was 1.05 to 1.30x faster; in the native build this was 1.32 to 1.46x faster. In 16-bit lanes, ((x + 128) * 257) >> 16 is exact as well and needs only one high multiply.
Seen in libvips: 6fcce4c1c2 2026-06-13 Kept 8-bit thumbnails in integers during premultiplication. The message gives 170 ms to 160 ms for 4000 to 500 pixels. • 2aa86844b4 2026-11-19 Added a fast path for 8-bit RGBA that scales alpha to 0..256 with a shift and needs no table. • Also seen in Skia (skia-070): cbf4fba439 2015-11-17 Uses ((x+128)*257)>>16 with the SSE multiply-high instruction; the message gives 7-25% on every transfer mode that divides by 255, with no pixel changes expected. • 9d344069c5 2015-12-07 Writes the same exact result on NEON in two instructions instead of three; the message expects 5-10% on several transfer modes.

### libvips-051 — Use the sum of absolute values where only a rough magnitude is needed
Lens: cpu-microopt · Source: libvips
Principle: The length of a gradient needs two squares and a root. For display or a threshold, the sum of absolute values often serves as well.
Why it is faster: Square roots have long latency and need floating point. Absolute value and addition work directly on 8-bit data with many lanes. If a limit is compared, comparing squares avoids the root and stays exact.
Applies elsewhere: Web / backend: Compare squared distances when you sort by nearness. • Native / systems: Use the block distance as a first test in a neighbour search. • Audio / DSP / graphics: Estimate the magnitude of a complex bin without a root for a level meter. • Embedded: Estimate vector length in motor control without a square root.
Watch out: The result favours diagonals. Do not mix it with exact magnitudes under the same limit.
Seen in libvips: bf70c49fa5 2018-02-27 Added an 8-bit path to the Sobel filter: integer convolutions with an offset of 128, then the sum of both absolute values.

### libvips-059 — Put the loop over filter taps outside and a block of pixels inside
Lens: simd · Source: libvips
Principle: A vertical filter can finish one pixel after the other, or add one tap to a whole block of pixels at a time. Choose the second, with a block of some dozens of values that fits in registers or the first-level cache.
Why it is faster: Neighbouring pixels lie side by side in memory, so the inner loop becomes a multiply-add over contiguous arrays, which compilers turn into vector code. The sums of the pixels do not depend on each other. Each pixel still adds its taps in the same order, so float results stay identical.
Applies elsewhere: Web / backend: Combine typed arrays column by column in a numeric loop. • Native / systems: Swap loops in a matrix-vector product stored by rows. • Audio / DSP / graphics: Mix many tracks by adding one track at a time to a short block. • Embedded: Use the vector unit of the core on a line buffer in blocks.
Watch out: Without the block, long rows push the sums out of the cache. Mixed types in the inner loop can stop the compiler from vectorising; look at its report. Measured for this catalogue on a Ryzen 9 7900X: with 4 or 7 taps, or in rows of 250 pixels, pairs of lines (ffmpeg-176) were 1.31-1.92x as fast; with 16 taps in long rows they ran at 0.57-0.70x in the plain build and at 1.23-1.57x in the native one
Seen in libvips: 84c3d08ab3 2026-07-08 Changed the float path of the vertical reduce to blocks of 32, with a note that results are identical. • 7ac5d0eaf2 2026-07-09 Extended this to all formats, with a last step for rounding and clipping. The ChangeLog says up to ~3x faster.

### libvips-060 — Use narrow integer weights only if a test shows they are accurate enough
Lens: simd · Source: libvips
Principle: Vector code is fastest with 8 or 16-bit weights, but some masks do not survive the rounding. Convert the weights at the start and compare the result for a flat test input with the exact sum. Fall back to the wide path when they differ too much.
Why it is faster: Narrow values double or quadruple the number of lanes and allow cheap multiply-add instructions. The test runs once per filter, so it costs nothing per pixel. Users get speed where it is safe and precision elsewhere.
Applies elsewhere: Web / backend: Use 32-bit integers in a hot path after checking that all inputs fit. • Native / systems: Choose 32-bit instead of 64-bit offsets after testing the maximum. • Audio / DSP / graphics: Run a filter in 16 bits when its quantised response is within limits. • Embedded: Pick the 8-bit version of a small network layer only if the error is small.
Watch out: A flat input finds errors in the sum of the weights, not every single rounding error; weights that cancel out can still be off elsewhere. The limits must also rule out overflow of the narrow sum. The snippet uses a scale of 64 as an example. Measured for this catalogue on a Ryzen 9 7900X: 1.53-2.31x as fast as wide weights with taps outside (libvips-059), but 0.61-0.73x with 16 taps in long rows in the plain build and 1.28-1.54x there in the native one; pairs of lines (ffmpeg-176), which are exact, ran at 0.79-1.02x of this; results were off by up to 5 steps
Seen in libvips: 05156edd15 2016-03-18 Added a vector path for the vertical reduce; the message notes that some banding is still visible. • b32cb5ec4d 2023-09-26 The present form of the 8-bit convolution: it builds small integer weights, compares both sums for an input of 128, and falls back if the integer path is too inaccurate. The limit in the source is 2.

### libvips-061 — Turn the loop over channels into one flat loop when all constants are equal
Lens: simd · Source: libvips
Principle: If the same scale and offset apply to every channel, the channel structure does not matter. Run a single loop over width times channels with two scalars.
Why it is faster: The flat loop has no inner loop and no indexed constants. It is the simplest form for a compiler to vectorise. The test for equal constants is made once when the operation is set up.
Applies elsewhere: Web / backend: Handle a uniform discount on all rows without a lookup. • Native / systems: Treat an array of equal strides as contiguous and copy in one call. • Audio / DSP / graphics: Apply one gain to interleaved samples without splitting channels. • Embedded: Use one block instruction when all channels share the scale.
Watch out: Rows must be contiguous over all channels. The number of channels of the result must still follow the length of the vectors. Measured for this catalogue on a Ryzen 9 7900X: with one channel, fixed counts (soundtouch-004) tied, and ran at 0.72x in runs of 16 in a native build
Seen in libvips: 1cffe216f5 2013-11-30 Brought back the path with a single constant, which is faster with gcc 4.8. • 8a9903a783 2025-10-26 Tested for equal constants without changing the number of channels, which repaired a regression.

### libvips-064 — Keep a short list for each class next to the large common table
Lens: memory-layout · Source: libvips
Principle: A global hash of all properties is right for finding one of them. For visiting all properties of one class, keep a small ordered list with that class. A subclass starts from a copy of its parent's list.
Why it is faster: Walking the global table visits every property in the program and filters by a name lookup. The cost grows with the number of classes, though each has only a few properties. Building and comparing objects does this walk constantly.
Applies elsewhere: Web / backend: Keep the validators of each model in its own array. • Native / systems: Keep a list of fields for each struct type in a reflection system. • Audio / DSP / graphics: Give each plug-in its own parameter list besides the global registry. • Embedded: Group device registers by driver rather than scanning one table.
Watch out: Copy the parent's list before you add to it, or the parent changes too. Properties added to the parent later do not reach the copies.
Seen in libvips: 2cf57c123d 2012-06-01 Added a sorted list of arguments to each class, cloned from the parent when the first new argument is added. The ChangeLog calls the argument walk much faster.

### libvips-067 — Close each input as soon as the scan has passed it
Lens: allocation · Source: libvips
Principle: When an output is made from top to bottom from many inputs, each input is needed for a short stretch only. Once the position is safely below it, close its file and free its buffers.
Why it is faster: Without this, a join of a thousand images holds a thousand decoders and caches at the end. Released early, the peak depends on how many inputs overlap one position. Fewer pages in use also means less time in the allocator and the kernel.
Applies elsewhere: Web / backend: Close each part file of a merged download when its last byte has been sent. • Native / systems: In a k-way merge, close every run at its end. • Audio / DSP / graphics: Free the decoder of a clip when the playhead has left it. • Embedded: Release each sprite after the last display line that shows it.
Watch out: Only for scans that never go back. Keep a margin, because other threads may still work a row or two behind. Closing early is a hint: whoever asks again must get an error or a reopened file.
Seen in libvips: a20cd4cdc1 2021-09-06 Made the array join release inputs once they are passed, which lowers the number of open files. • f8c2a36746 2021-09-06 Extended this; the message says it saves many GB of memory. • 778ff7fce5 2021-11-04 Widened the margin from 256 to 512 lines for loaders with large output caches. • 6f081de0a0 2021-11-05 Did the same for insert. With 1000 images the message gives 5456256 KB and 4.34 s before, 2475324 KB and 3.38 s after.

### libvips-071 — Use the ready pieces, compute one missing piece, then look again
Lens: concurrency · Source: libvips
Principle: A request that needs several cache entries should not take them in fixed order. Copy all that are ready, compute one that nobody works on, and look at the list again. Sleep only when every remaining piece is in other hands.
Why it is faster: In fixed order a thread sleeps on the first busy piece although others could be computed. Two threads that want the same set then follow each other. Looking again after each piece lets them split the set without a plan.
Applies elsewhere: Web / backend: When a page needs ten cached fragments, build a missing one while another request builds the rest. • Native / systems: Let two linkers that need the same object files each compile different ones. • Audio / DSP / graphics: Fill a viewport from tiles in whatever order they become ready. • Embedded: Load a free flash sector while the other core still loads the one before it.
Watch out: Pieces must be independent of each other, and their order of use must not matter. Refer to all entries first, so that none is evicted before you reach it. The "before" side is the usual plain form. Measured for this catalogue on a Ryzen 9 7900X: with one thread it tied with computing under the lock (1.00-1.01x). If threads wanted the same tiles, it was 1.40-2.62x faster than waiting for each tile in turn. If they wanted different tiles, it tied with that when a tile took 50 us, and was 1.16-2.40x faster when a tile took 2 us
Seen in libvips: 199c182103 2012-10-08 The threaded tile cache refers to all tiles of a request, pastes the finished ones, computes the first pending one unlocked, starts over, and waits only when none is pending.

### libvips-073 — Grow and shrink a pool by how many workers are blocked
Lens: scheduling · Source: libvips · Also: .NET
Principle: Start a pipeline with part of the possible workers and look at it now and then. If several workers are waiting for something, retire one; if almost none are, add one. The workers must report when they block.
Why it is faster: Pipelines differ in how much parallelism they can use, and a fixed size fits only some of them. Workers that mostly wait still cost memory, cache space and lock traffic. The number of blocked threads shows this directly, without timing anything.
Applies elsewhere: Web / backend: Shrink a worker pool when most workers wait for the same database lock. • Native / systems: Let a compression pipeline drop threads once the reader has become the limit. • Audio / DSP / graphics: Use fewer render threads when they queue up behind one slow decoder. • Embedded: Park a second worker task when it mostly waits for the bus.
Watch out: Keep a gap between the two limits or the size swings. Count the requests to leave; one flag loses requests. The limits come from the project; measure them for your load. The two sides give different sizes by design.
Seen in libvips: 976db37f84 2022-10-26 Introduced a pool that sizes itself from the number of blocked threads. The message says the improvement is not great, and adds a hint with which a pipeline can ask for a concurrency. • 27229aabf9 2024-09-20 Turned the count of workers asked to exit into a flag. • c9d16c8735 2024-11-30 Turned the flag back into a count, because the change was a regression: several requests may be open at once. • Also seen in .NET (dotnet-244): f6f7d89b99 2023-05-23 First version of a collector that changes its number of heaps at run time. It tries to keep the measured overhead of lock contention and pauses at 5 % or below, and reduces the count only if the overhead is under 1 % and a clear saving of memory is estimated. A median of three filters the input. • e4e95deafc 2023-08-31 Replaced the way the idle threads are held back, because a thread that woke up late could make all others wait for it. • bb82d64781 2024-06-13 Turned the mode on by default in 2024. The setting is still on in the source at the end of 2026.

### libvips-075 — Run small low-priority jobs beside the main queue, not in it
Lens: scheduling · Source: libvips
Principle: When one shared worker group serves jobs of very different size, take the small single-threaded ones out. Give each its own thread and keep the shared group for the job in the foreground.
Why it is faster: A priority queue only helps between jobs. A thumbnail that has started keeps the whole group busy while it can use just one thread, and the visible window waits. Beside the queue it uses one core and blocks nobody.
Applies elsewhere: Web / backend: Do not send tiny maintenance jobs through the queue of large interactive reports. • Native / systems: Index small files on a side thread while the main pool opens the current document. • Audio / DSP / graphics: Draw waveform previews outside the pool that renders the visible track. • Embedded: Give the slow logging job its own low-priority task instead of a slot in the control loop.
Watch out: Many small jobs at once start many threads, so bound their number. Jobs may now finish in another order.
Seen in libvips: 881c4ca61c 2025-03-26 Gave low-priority screen renders private pools, so slow thumbnails no longer hold up foreground updates.

### libvips-076 — Do not let fast workers run more than one row ahead
Lens: scheduling · Source: libvips
Principle: When pieces are handed out in order over a source that only moves forward, limit how far the workers can spread. Start a new row only when the row before the last one is finished.
Why it is faster: One slow worker would otherwise force the source to keep every line back to its position. With a fixed spread, a cache of two rows always covers all workers, so nothing is read or computed twice. Fast workers wait a little at the row border.
Applies elsewhere: Web / backend: Let parallel parsers of one upload stream run at most two chunks ahead. • Native / systems: Bound the reorder window of a parallel decompressor. • Audio / DSP / graphics: Keep tile workers of a forward-only video decoder within two macroblock rows. • Embedded: Limit two cores to neighbouring blocks of one ring buffer.
Watch out: Rows need enough tiles for all workers, or the wait becomes the normal case. A worker that fails must still lower the count, or everybody hangs. The "before" side is the usual form without a limit. Measured for this catalogue on a Ryzen 9 7900X: it was never faster than the free hand-out (0.36 to 1.01x of it); it buys memory: 2 rows kept instead of up to 64
Seen in libvips: 01eed391ab 2018-01-31 Made the general sink keep two areas and block the start of a new one until no worker is active in the previous one, which protects sequential sources.

### libvips-077 — Ask for the largest of several overlapping areas first
Lens: scheduling · Source: libvips
Principle: If several inputs come from the same source with different margins, prepare the one with the widest margin first. The others then find their pixels in the buffer it left behind. This needs a cache that can answer a request from a larger area.
Why it is faster: In the wrong order the small area is computed first and is useless for the large one, so the source runs twice. Sorting costs almost nothing, since the margins are known when the pipeline is built.
Applies elsewhere: Web / backend: Fetch the longest date range first and cut the shorter ones from it. • Native / systems: Read the widest byte range of overlapping requests first. • Audio / DSP / graphics: Run the filter with the longest history first, so shorter ones find their samples cached. • Embedded: Read the widest register block once and take the small fields from it.
Watch out: The result must not depend on the order. Without a cache that accepts enclosing areas nothing is gained. Measured for this catalogue on a Ryzen 9 7900X: without a cache that accepts enclosing areas (libvips-022) it gained almost nothing (0.99 to 1.29x); at small steps ffmpeg-057 was mostly faster, up to 2.9x
Seen in libvips: 5494f610e2 2007-08-29 In the first import, the changelog in im_sharpen.c tells of convolving first to help region sharing. • 3d216da8c9 2017-01-12 Recorded for each input the summed margins to every shared source, and prepared the inputs in falling order of that score. • 6b325145e4 2017-01-12 Used the hints and the ordered prepare throughout the library.

### libvips-079 — Map a file window with a wide margin around the request
Lens: io · Source: libvips
Principle: When a file is seen through a movable memory window, map much more than the current request on both sides. Address space is cheap on 64-bit systems, and unread pages cost no memory.
Why it is faster: Moving the window means two system calls and page faults for data that was mapped a moment ago. Threads that read scattered places move it back and forth all the time. With a wide margin nearly all requests fall inside the window.
Applies elsewhere: Web / backend: Keep a large range of a remote file cached around the current read position. • Native / systems: Map whole index segments of a database instead of single pages. • Audio / DSP / graphics: Map long stretches of a sample library, since voices jump between notes. • Embedded: Set the bank register for a large external window and move it rarely.
Watch out: On 32-bit systems address space runs out, so use a smaller margin there. If the file shrinks while it is mapped, access fails with a signal.
Seen in libvips: 3894464e42 2009-12-10 Gave windows a minimum margin of 10 MB in bytes, in addition to a margin in scan lines. • 3ebc6d947f 2009-12-10 Used windows for all files instead of switching by file size. • 01fe54ad83 2025-07-11 Made windows much larger: up to 10 GB on 64-bit and 10 MB on 32-bit systems. Scattered reads had forced the window to scroll. The message says that interactive applications can improve by several 100 times.

### libvips-084 — Approximate a large filter by a few boxes with running sums
Lens: signal-processing · Source: libvips
Principle: Cut the shape of a filter kernel into horizontal layers. Each layer is one or more boxes, and the sum over a box can slide. A handful of layers comes close to a smooth kernel of any width.
Why it is faster: A direct filter multiplies once for every coefficient. Here each box costs one addition, one subtraction and one multiplication per output, however wide it is. The price is an error that shrinks with the number of layers.
Applies elsewhere: Web / backend: Smooth long time series for a chart with three box passes. • Native / systems: Blur large masks at a cost that does not depend on the radius. • Audio / DSP / graphics: Approximate a long smoothing window with a few moving sums. • Embedded: Build a low-pass filter from integer running sums without multiplications.
Watch out: Use integers, or rounding errors build up in the sums. Compare the result with the exact filter for your kernel. Narrow kernels are faster with the direct loop. The "before" side is the exact filter. Measured for this catalogue on a Ryzen 9 7900X: it reached 0.14 to 0.38x of a direct filter with 9 or 33 taps, 0.34 to 1.20x with 129; on long input exact liquiddsp-007 was 1.4 to 2.2x faster
Seen in libvips: 45b582678f 2011-06-01 Added an approximate convolution for one-dimensional kernels with a running sum for every line. • 0aa9f81c30 2011-06-06 Extended the idea to two dimensions. • 953a315755 2011-06-09 Used running sums for the vertical pass too. The TODO file changes from 11m58.8s to 5m3.4s. • 7cd49e53b2 2016-07-10 Turned the version for one axis into its present class and began the same for two dimensions.

### libvips-086 — Shrink by a whole factor with boxes, then finish with the good filter
Lens: signal-processing · Source: libvips
Principle: For a strong reduction, average whole blocks first until a factor of about two or three is left. Then run the high-quality kernel on this small image.
Why it is faster: The support of a good kernel grows with the factor, so its cost for each output pixel does too. A box average costs one addition for each input value. The kernel afterwards has few taps and works on a small image, and it still removes most artefacts of the box.
Applies elsewhere: Web / backend: Roll up by minutes first, then smooth the curve for the chart. • Native / systems: Sum blocks of samples before an expensive estimator. • Audio / DSP / graphics: Decimate with a cheap CIC filter and clean up with a short FIR. • Embedded: Let the ADC average in hardware and filter at the low rate.
Watch out: Box averages let some aliasing through, so do not use them for the full factor. Handle leftover columns when the size is not a multiple of the block. The tolerance depends on the image content; the check uses smooth signals. Measured for this catalogue on a Ryzen 9 7900X: it was 1.46-2.19x faster than the good filter alone with both passes split at factors of 4 and 5.3, and 5.36-10.7x at factors of 16, with a loop of its own for each block size
Seen in libvips: 894ed1cb13 2022-05-07 Added an option for the share left to the kernel; the message speaks of leaving only the final 200% to it. The documentation of the option says that a bigger gap comes closer to fair resampling and a smaller one is faster.

### libvips-089 — Count only the fast cores when choosing the default thread number
Lens: platform · Source: libvips
Principle: On processors with two kinds of cores, ask the system for the number of fast ones and use that as the default. Fall back to the full count when the system cannot tell.
Why it is faster: Work that ends with a common wait is as slow as its slowest worker. Slow cores hold tiles that everyone then waits for, and extra threads need extra buffers. The slow cores stay free for the rest of the system.
Applies elsewhere: Web / backend: Size the worker pool of a desktop app by fast cores. • Native / systems: Do the same in compilers and archivers that split work evenly. • Audio / DSP / graphics: Run the audio graph on fast cores only, since one late node delays the buffer. • Embedded: On big.LITTLE boards, start one compute task for each big core.
Watch out: This is a default, so let the user override it. With fine-grained hand-out, slow cores can still help; measure both.
Seen in libvips: 8f55a44fcd 2026-04-17 Made the number of performance cores the default thread count on Apple Silicon.
