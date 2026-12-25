# OpenCV — technique cards (21)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### opencv-NNN " opencv.md

### opencv-001 — Shuffle the input of an incremental algorithm that repairs its answer
Lens: algorithms · Source: OpenCV
Principle: Some algorithms add one element at a time and redo a lot of work whenever the new element does not fit the current answer. Their good average holds only for random order. Real input is often sorted or traced along a curve, which can be the worst case, so shuffle a copy first.
Why it is faster: In random order the chance that element number i breaks the answer falls like 1/i, so expensive repairs become rare and the expected total is linear. In sorted order every element can break it, and the repairs add up to a quadratic or cubic cost. The shuffle itself is one cheap pass.
Applies elsewhere: Web / backend: Insert keys into an unbalanced search tree in random order. • Native / systems: Randomized geometry code: hulls, triangulations and small linear programs. • Audio / DSP / graphics: Bounding spheres for meshes, whose vertices are stored along strips. • Embedded: Shuffle a small index table instead of the records if memory is tight.
Watch out: Results with ties or rounding can depend on the order. Use a seeded generator if runs must be repeatable, and do not shuffle if the algorithm profits from sorted input.
Seen in OpenCV: fe160f3eed 2026-03-04 Added a random shuffle of a copy of the points before the incremental search for the smallest enclosing circle. The message says that points as they come from the contour finder triggered the cubic worst case: 5088 contour points went from 3.93 to 0.033 ms (119 times), random points from 0.051 to 0.049 ms. The shuffle uses its own generator, seeded from the number of points and the first and last point, so equal input always gives the same order.
Where it doesn't help: for a smallest enclosing circle, or another answer that a few farthest items decide: adding the farthest item again and again, without a shuffle, ran 1.33-6.21x faster • for items that are in no special order already, or only about ten items: leaving the given order alone ran 1.08-2.47x faster

### opencv-004 — Find near neighbors with a grid or tree instead of testing all pairs
Lens: algorithms · Source: OpenCV
Principle: To ask whether any accepted point lies within a distance d, put the accepted points into a grid of square cells with side d. All candidates are then in the cell of the new point or in one of its eight neighbors. If the distances vary a lot, a spatial tree does the same job.
Why it is faster: Testing against all points makes the whole loop quadratic. In the grid the distance rule itself limits how many accepted points fit into one cell, so each query costs a constant and the total is linear.
Applies elsewhere: Web / backend: Collapse map markers that would overlap on the screen. • Native / systems: Merge vertices of a mesh that lie closer than a tolerance. • Audio / DSP / graphics: Blue-noise sampling and particle collision tests. • Embedded: A fixed grid in static memory is enough for a few hundred obstacles.
Watch out: The cell must not be smaller than the search radius, or neighbors further away are missed. An array of cells wastes memory when the points are spread very widely; take a hash map of cells then, which was 1.6 to 6.4 times slower in a bounded area.
Seen in OpenCV: 127d6649a1 2010-05-11 The first import already contains this grid in goodFeaturesToTrack (modules/imgproc/src/featureselect.cpp): the cell size is the rounded minimum distance and only the 3x3 cells around a corner are searched. The older loop over all accepted corners is still there as a comment. • b1b59c87b9 2023-12-11 Replaced the test of all pairs of chessboard quads by a radius search in a kd-tree. For one large image the message gives about 770 seconds in total before, of which about 620 were spent on neighbors, and about 155 to 160 seconds after, with 5 to 10 for neighbors.
Where it doesn't help: if few points are kept, about 70 spread over the whole area: comparing with 16 kept points at a time in vector lanes ran 2.90-3.15x faster than the grid • for about 30 points in all: comparing with every kept point ran 1.08-1.16x faster

### opencv-009 — Replace a search over all sources by the lower envelope of their cost curves
Lens: algorithms · Source: OpenCV
Principle: To find for each position the cheapest source, where the cost is a squared distance plus a start value, treat each source as a parabola. Walk once from left to right and keep only the parabolas that are lowest somewhere. A second walk reads off the answer.
Why it is faster: Two such parabolas cross exactly once, so a new one can only remove others from the end of the list. Each source enters and leaves the list at most once, which makes the pass linear instead of quadratic. Distances in two dimensions split into a pass over columns and a pass over rows.
Applies elsewhere: Web / backend: Nearest warehouse or server along a line with different base costs. • Native / systems: Signed distance fields for fonts and collision maps. • Audio / DSP / graphics: Smooth a pitch or gain curve with a squared jump penalty. • Embedded: Clearance maps for small robots, one row at a time.
Watch out: The crossing needs a division; use a reciprocal table for integer distances. Very large placeholder values lose precision in 32-bit floats. The method works for squared distance, not for every cost function.
Seen in OpenCV: 127d6649a1 2010-05-11 The exact distance transform of the first import (modules/imgproc/src/distransform.cpp) does a pass over the columns and then builds this envelope for each row, with tables for the squares and for the reciprocals that the crossing points need. The method is still in current code.
Where it doesn't help: if a tenth or more of the cells are sources: a search outwards from each cell that stops when it cannot win any more ran 1.38-2.22x faster

### opencv-013 — Label blocks of cells that must belong together anyway
Lens: algorithms · Source: OpenCV
Principle: With eight-way connections, all set cells inside a 2x2 block always belong to the same group. Give one label to each block instead of one to each cell. The first pass then makes a quarter of the decisions, and the second pass writes the final label of the block to its set cells.
Why it is faster: The costly part of labeling is the chain of tests against earlier neighbors and the joining of labels. Per block there are at most four earlier neighbor blocks to look at, for four cells at once. The label table is also up to four times shorter.
Applies elsewhere: Web / backend: Group seats or storage slots by blocks that are always reserved together. • Native / systems: Union-find over pages instead of over bytes. • Audio / DSP / graphics: Region detection on large masks. • Embedded: Shorter label tables for touch or thermal sensors.
Watch out: It works only for eight-way connections: with four-way connections two diagonal cells of a block may be separate. Odd sizes need care at the last row and column.
Seen in OpenCV: 5ddd25313f 2016-08-26 Added labeling with 2x2 blocks and decision trees for eight-way connections as an alternative to the older scan by cells.
Where it doesn't help: for round spots and thin strokes, where the set cells of a row lie in long runs: use `libvips-010` (Flood fill by whole runs, not by single pixels); labels for whole runs ran 1.16-1.77x faster

### opencv-014 — Eliminate independent unknowns first and solve a small system for the shared ones
Lens: algorithms · Source: OpenCV
Principle: Large least-squares problems often have a few shared unknowns and many groups of private ones that do not touch each other. Solve each private group on its own in terms of the shared ones. What remains is a small system, the Schur complement, and afterwards each group follows directly.
Why it is faster: A general solver treats the matrix as full, and its cost grows with the cube of all unknowns. With elimination the cost grows linearly with the number of groups, and the memory does too, because the zeros between groups are never stored. The groups can also be processed in parallel.
Applies elsewhere: Web / backend: Fit a global trend with separate offsets per customer. • Native / systems: Bundle adjustment, and physics solvers with a few shared bodies. • Audio / DSP / graphics: Fit common filter parameters with a separate gain per recording. • Embedded: Calibrate many sensor nodes against one shared clock.
Watch out: The private blocks must be invertible and well scaled, otherwise add damping. If private groups are linked to each other, they have to be merged into larger groups.
Seen in OpenCV: 7e5463b34f 2026-03-26 Changed camera calibration, where a few camera parameters are shared and each view has its own pose, to this elimination, and accumulates the equations of the views in parallel. The message states a change from O(n^3) to O(n) without changing outputs; its measurements are only given as pictures.

### opencv-015 — Count raw values first and map them to bins afterwards
Lens: algorithms · Source: OpenCV
Principle: To count small integers in arbitrary bins, do not search the bin for each item. Count how often each raw value occurs, then go through the possible values once and add each count to its bin.
Why it is faster: Finding the bin may need a multiplication, range tests or a search in a list of limits. This work is now done 256 times instead of once per item, and the hot loop is a single increment without tests. Values outside of all bins need no branch in the loop either.
Applies elsewhere: Web / backend: Count requests per raw status code, then sum up the classes 2xx to 5xx. • Native / systems: Aggregate dictionary codes of a column first, then decode the keys. • Audio / DSP / graphics: Level statistics of samples: count codes, then convert to decibels. • Embedded: Count events per raw code in the interrupt and group them in the main loop.
Watch out: It needs a small value range. For few items the pass over all 256 values costs more than it saves.
Seen in OpenCV: 127d6649a1 2010-05-11 The one-dimensional 8-bit histogram of the first import (modules/imgproc/src/histogram.cpp) counts all 256 values and then adds them to the bins through a table that marks values outside the range. Current code still does this.
Where it doesn't help: for long runs of one byte: use `haproxy-097` (Classify bytes with small lookup tables, and keep the tables small); a table from byte to bin with four tables of counters ran 1.17-1.40x faster than one table of raw counts

### opencv-018 — Fuse the row and column pass of a very small filter
Lens: algorithms · Source: OpenCV
Principle: A separable filter is normally run in two passes with intermediate rows between them. For kernels of 3 or 5 taps the passes can be joined: go down a narrow strip of columns and keep the last row sums in registers.
Why it is faster: The intermediate rows are written once and read back several times, which is a large part of the work when the arithmetic is only a few additions. In the fused loop these values never leave the registers. The number of additions per pixel stays the same.
Applies elsewhere: Web / backend: Aggregations over a small window of time and group in one scan. • Native / systems: Stencils in simulations, erosion and dilation with small elements. • Audio / DSP / graphics: Blur and sharpen passes on the CPU for previews. • Embedded: Filters on devices without memory for intermediate rows.
Watch out: For larger kernels the running sum of the two-pass form wins. Going down columns of a wide image misses the cache, so work in bands. The output may not overlap the input, and float results depend on the order of the additions.
Seen in OpenCV: 19c41c2936 2025-10-06 Box filters of float and double images with kernels up to 5x5 run the row and column step in one pass without temporary storage. • a03b821bba 2026-11-27 Box filters of 3x3 and 5x5 for 8-, 16- and 32-bit integers run in one pass down the columns, in bands of rows of about 256 KB because wide rows thrash the cache otherwise; large images are split into bands for several threads. Float and double images keep the one-pass filter from 2025, which adds up in double; the separate fused loops for floats of the 4.x version were left out in this port. A comment in the code keeps the two-pass way for 8- and 16-bit sums on ARM, where it was faster on an Apple M5.
Where it doesn't help: for sums of 3 x 3 bytes, or of floats in pictures larger than the cache: use `libvips-059` (Put the loop over filter taps outside and a block of pixels inside); sums of all columns, made anew for each row, and then sums along the row ran 1.33-4.64x faster for bytes and 1.14-1.66x for floats

### opencv-019 — Remove fixed unknowns from a system instead of zeroing them
Lens: algorithms · Source: OpenCV
Principle: If some unknowns of a linear system are fixed or have no equation, do not set their rows and columns to zero. Copy the other rows and columns into a smaller system, solve that, and put the results back in their places.
Why it is faster: The work of a solver grows with the third power of the size, so a smaller system pays off quickly. Zero rows also make the matrix singular, which forces the use of a slow and robust method. The smaller system can use a plain elimination.
Applies elsewhere: Web / backend: Pricing or planning models with some values set by the user. • Native / systems: Physics solvers: leave out sleeping or static bodies. • Audio / DSP / graphics: Fitting a filter with some coefficients held constant. • Embedded: Calibration in which only one or two parameters are open.
Watch out: If the rest is badly conditioned, the simple solver fails where the robust one gave a usable answer, so check its result. An empty system must be handled. If the set of fixed unknowns changes in every step, the copying has to be repeated.
Seen in OpenCV: 22b64e2c28 2015-11-21 The least-squares solver for calibration removes the rows and columns of fixed parameters. The matrix is no longer singular, so LU decomposition replaces a singular value decomposition. The message reports that the unit tests of calibration run 3 to 10 times as fast. The buffers of the small system are kept between steps. • ab86f15ba0 2018-12-14 When brightness is balanced between pictures of a panorama, pictures that overlap no other one are left out of the equations, and the sums over the common area are skipped for pairs without overlap.

### opencv-026 — Recompute how many trials are still needed after each better result
Lens: laziness · Source: OpenCV
Principle: Random search needs enough trials to find a good sample with a wanted probability. The number depends on the share of good data, which nobody knows in advance. Start with the safe maximum and lower the limit whenever a better result shows that the data is cleaner than assumed.
Why it is faster: With a share w of good elements and m elements per sample, one trial succeeds with probability w to the power m. About log(1-p) / log(1-w^m) trials reach the confidence p. For clean data this is a handful, while the fixed maximum may be thousands.
Applies elsewhere: Web / backend: A/B tests and load tests that stop as soon as the wanted certainty is reached. • Native / systems: Randomized search for a hash seed or a layout. • Audio / DSP / graphics: Progressive rendering: stop sampling a pixel when its error estimate is small enough. • Embedded: Repeat a noisy measurement only until the spread is known to be small.
Watch out: The formula assumes that one clean sample gives a good model. With noisy data allow some extra trials. Results depend on the random order, so fix the seed for tests. Measured for this catalogue on a Ryzen 9 7900X: the best trial of all can be missed: the line that was found held 0.3 to 0.8% fewer points than the best of 2,000 trials
Seen in OpenCV: 127d6649a1 2010-05-11 The first import contains this rule in the robust model fitting code (modules/calib3d/src/modelest.cpp): after each better model the number of iterations is updated from the measured share of outliers. Current code still calls the same function.

### opencv-039 — Cache the blocks that overlapping windows have in common
Lens: caching · Source: OpenCV
Principle: A window that slides over data is often described by features of smaller blocks inside it. Neighboring windows contain mostly the same blocks. Compute each block once, on first use, and keep the results of the last rows of blocks in a ring buffer.
Why it is faster: With a window of 7x15 blocks that moves by one block, each block belongs to about a hundred windows. The cache turns a hundred computations into one plus cheap copies. A ring that holds as many rows as the window is high is enough, so memory does not grow with the input.
Applies elsewhere: Web / backend: Rolling reports: keep daily aggregates and combine them for each seven-day window. • Native / systems: Rolling hashes and content fingerprints over overlapping ranges. • Audio / DSP / graphics: Spectrogram features for overlapping analysis windows. • Embedded: Keep per-second sums and form each minute value from sixty of them.
Watch out: Windows and blocks must lie on a common grid; choose the steps accordingly. If windows run on several threads, each needs its own ring, and the start of each part has to be computed again.
Seen in OpenCV: 127d6649a1 2010-05-11 The pedestrian detector of the first import (modules/objdetect/src/hog.cpp) keeps block histograms in a ring of rows with a flag per block. The grid of the cache is the greatest common divisor of the window step and the block step. The detector has since moved out of the main repository. • aa5ea340f7 2024-03-22 Moved the HOG detector to the extra modules repository.
Where it doesn't help: if the blocks themselves are made of smaller cells on the same grid: computing the cells first and joining four for each block ran 1.20-3.17x faster • if the windows are so far apart that they share no block: the ring gained nothing, 1.00-1.01x

### opencv-050 — Replace a two-dimensional table by one row and a cyclic index
Lens: lookup-tables · Source: OpenCV
Principle: If a table entry depends only on (i * k) modulo n, all rows contain the same n values in another order. Store one row. While going through k, add i to the index and subtract n when it gets too large.
Why it is faster: Memory falls from n squared to n entries, so the table fits into the cache and is quick to build. The index step costs one addition and one conditional subtraction, with no multiplication and no division.
Applies elsewhere: Web / backend: Rotating schedules or shard maps that repeat with an offset. • Native / systems: Circular patterns and rotated kernels in graphics. • Audio / DSP / graphics: Direct transforms of prime length and oscillator banks. • Embedded: Sine tables in small memory, read with a phase step.
Watch out: The entries are no longer in reading order, which prevents simple vector loads. If the full table fits into the cache and is used very often, it can be faster.
Seen in OpenCV: a30d2be6ea 2026-11-17 The general step for large odd factors of the Fourier transform used tables with a quarter of r squared entries for the factor r. It now uses r entries with a cyclic index. For 4093 points in double precision the highest memory use of the process fell from 72.6 to 7.7 MB.
Where it doesn't help: without adding equal inputs from both ends first: use `kfr-057` (Compute only the wanted frequency bins with a two-term recurrence); two terms for each output, with as little memory, ran 1.49-3.55x faster • if the full table of n x n entries can be kept, up to 8 MB in the test: with both ends of the input added first, the full table ran 1.13-3.23x faster than one row

### opencv-063 — Compute the score directly instead of testing and scoring
Lens: branching-fast-paths · Source: OpenCV
Principle: If each candidate is first tested against a limit and hits then get a score, look for a formula that gives the score without the test. Compare the score with the limit afterwards. The score must be the largest limit at which the test still succeeds.
Why it is faster: The test and the search for the score do much of the same work twice, and the search repeats the test. A score made of minimum and maximum has no branches, so many neighboring candidates are computed at once and the hits are collected in one step.
Applies elsewhere: Web / backend: Ranking with a cutoff: compute the rank value and filter afterwards. • Native / systems: Collision tests that return the depth instead of a yes or no that is followed by a depth search. • Audio / DSP / graphics: Voice detection: one level measure instead of a gate and a meter. • Embedded: Sensor alarms that also report how far the limit was exceeded.
Watch out: If nearly all candidates fail, a cheap rejection before the score is still worth it. The full score costs more than the test for a single candidate, so the gain depends on vector registers or on many hits.
Seen in OpenCV: da11697f8c 2026-05-15 Replaced the corner detector for RISC-V. The old one counted the arc bit by bit and called a separate score function; the new one computes the score of several pixels from minimum and maximum over all arcs, compares it with the threshold and writes the positions of all hits with one instruction. On a Muse Pi v3.0: 23.06 to 7.99, 7.31 to 1.80, 20.10 to 7.75 and 76.94 to 19.06 ms for the detector and 64.46 to 25.43 ms for a feature extractor that uses it. A quick rejection test still runs in front of the score.
Where it doesn't help: if whole blocks of candidates fail a cheap test, as in flat or drawn pictures: use `ffmpeg-086` (Clamp with min/max and saturating instructions instead of compares and widening); a quick test of the block in bytes before the scores ran 1.59-14.0x faster

### opencv-066 — Compute the addresses for a small block first, then fetch the data
Lens: cpu-microopt · Source: OpenCV
Principle: If each output value needs a calculated position and then a read from that position, split the loop. First compute the positions for a block that fits into the first cache level, then read and combine the data for the whole block.
Why it is faster: The address part is pure arithmetic on neighboring values and can use vector instructions. The fetch part is one small loop per interpolation method, which leaves the registers free. A mixed loop would need one variant for each pair of transform and method. The block size keeps the positions in the cache.
Applies elsewhere: Web / backend: Compute hash slots for a batch of keys, then probe the table. • Native / systems: Batch the index calculation for scattered reads and add prefetches in between. • Audio / DSP / graphics: Wavetable oscillators: phases for a block, then the lookups. • Embedded: Prepare a DMA list of addresses, then start the transfer.
Watch out: The buffer is extra memory traffic, so a trivial address calculation gains nothing. If the block is larger than the cache level, the second loop reloads all positions. Measured for this catalogue on a Ryzen 9 7900X: most gain in vector lanes, with the weights taken from a table of rounded fractions: 3.74-5.17x over one loop in a build with AVX-512
Seen in OpenCV: 127d6649a1 2010-05-11 The remapping and warping functions of the first import (modules/imgproc/src/imgwarp.cpp) work in blocks of at most 2^14 positions and up to 128 rows for general maps. One step fills a buffer of integer positions and weight indices, a second step calls the function for the interpolation kind. Current code still has this block size in one path.

### opencv-075 — Shift by the nearest power of two and put the correction into the table
Lens: cpu-microopt · Source: OpenCV
Principle: A value that is only used as a table index does not need an exact average. Shift the sum to divide by a power of two instead of by the true count, and build the table for the scaled index. The scale factor is then paid once, when the table is filled.
Why it is faster: An integer division takes many more cycles than a shift and most vector units have no instruction for it. The table absorbs the difference between the true count and the power of two, so nothing is left to correct in the inner loop.
Applies elsewhere: Web / backend: Map request sizes to buckets with a shift and a table of bucket data. • Native / systems: Look up a cost by scaled distance in a hot loop. • Audio / DSP / graphics: Convert a sum over 48 samples to a gain through a table indexed by the sum shifted by 6. • Embedded: On cores without a divider this replaces a slow library call.
Watch out: Neighboring averages can share an entry, so the function must be smooth. If the count is a power of two already, the plain shift is exact and no scaling is needed.
Seen in OpenCV: 1f42de39a3 2012-08-19 The non-local means filter, added by this commit, uses a shift to the next power of two instead of a division by the patch size. The weight table is indexed by this almost-average and its entries are computed with the matching factor.
Where it doesn't help: compiled with AVX-512 allowed: an exact product with a reciprocal in 64 bits was as fast, 0.98-1.03x, and has no error

### opencv-076 — Compute in small tiles with local coordinates and move the result afterwards
Lens: cpu-microopt · Source: OpenCV
Principle: Sums of powers of the coordinates need very large numbers if they are taken over a whole image. Divide the input into small tiles, count the coordinates from the corner of each tile, and shift each tile result to its real position with a few multiplications at the end.
Why it is faster: Inside a tile of 32 cells all products fit into 32-bit or even 16-bit integers, so the loop uses cheap integer arithmetic and more values per vector register. The conversion to the global position, which needs wide numbers, happens once per tile instead of once per cell.
Applies elsewhere: Web / backend: Statistics of time stamps: subtract the start of each block and correct at the end. • Native / systems: Center of mass and inertia of voxel chunks. • Audio / DSP / graphics: Weighted sums over sample positions, such as an energy centroid. • Embedded: Fits a regression over long logs into 32-bit accumulators.
Watch out: Check the largest possible sum for the tile size and the value range. With floating-point input the result may differ in the last digits from the direct form, usually for the better.
Seen in OpenCV: 127d6649a1 2010-05-11 Image moments up to third order are computed in tiles of 32x32 cells with integer sums for 8-bit images and then moved to image coordinates (modules/imgproc/src/moments.cpp of the first import). Current code still uses such tiles.
Where it doesn't help: compiled with AVX-512 allowed: one sum for each row in 64 bits ran 1.71-3.40x faster than tiles or pieces in 32 bits • for rows of about 100 items or fewer: the row sums in 64 bits ran 1.03-1.53x faster in a plain x86-64 build

### opencv-077 — Find the direction sector by comparing products, without an angle
Lens: cpu-microopt · Source: OpenCV
Principle: To decide in which sector a vector points, the angle itself is not needed. The border of a sector is a line with a known slope. Multiply one coordinate by that slope and compare with the other. A fixed-point slope keeps everything in integers.
Why it is faster: An arctangent and a division cost tens of cycles. A multiplication and one or two comparisons do the same decision, are easy to vectorize and work with integers. The sign of the product of both coordinates tells the two diagonals apart.
Applies elsewhere: Web / backend: Point-in-sector tests for map tiles and radar plots. • Native / systems: Joystick or gesture directions, line classification. • Audio / DSP / graphics: Phase quadrant and sector decisions for I/Q samples. • Embedded: Motor commutation: find the sector from two currents without trigonometry.
Watch out: Check the largest product for overflow. Vectors that lie exactly on a border may go to the other side than with the floating-point version. The fixed-point slope is slightly wrong for very long vectors. Measured for this catalogue on a Ryzen 9 7900X: the smaller size against a share of the larger one, in 16 bits, ran 2.47-2.82x faster than two comparisons with slopes in 32 bits, with the same sectors
Seen in OpenCV: 127d6649a1 2010-05-11 The edge detector of the first import (modules/imgproc/src/canny.cpp) finds the direction of each gradient with a fixed-point tangent of 22.5 degrees and derives the second limit by adding a shifted value. The scalar code still does this.

### opencv-079 — Compute the powers of each input once and share them between all terms
Lens: cpu-microopt · Source: OpenCV
Principle: A polynomial in several variables has many terms made from the same few powers. Compute x, x*x and so on once per input by repeated multiplication, and form each term as a product of stored powers. Add up all terms for one item before going on to the next.
Why it is faster: A general power function works with logarithms and exponentials and costs tens of cycles, even for the exponent 0 or 1. With shared powers each term costs two multiplications. One pass per item instead of one pass per term also reads the input only once.
Applies elsewhere: Web / backend: Feature expansion for regression models. • Native / systems: Lens distortion and color correction polynomials. • Audio / DSP / graphics: Waveshapers with several harmonics from Chebyshev recurrences. • Embedded: Sensor compensation with first and second order terms.
Watch out: Repeated multiplication and the power function differ in the last digits. For high orders use a scheme that needs fewer steps, and check the range of the powers.
Seen in OpenCV: 326de109df 2026-12-09 Reworked the color-to-gray conversion that keeps contrast: powers of each color channel up to the second order are built by multiplication instead of calls of the power function. The terms are summed per pixel in one pass, and a loop that read a matrix column by column was replaced by a transposition.
Where it doesn't help: for sums over all pixels of a picture, where y stays the same along a row: four sums for each row in 64 bits, multiplied by the powers of y afterwards, ran 2.54-12.9x faster

### opencv-091 — Add up tiny windows directly instead of keeping a running sum
Lens: simd · Source: OpenCV
Principle: A running sum needs only two operations per item, but each result depends on the one before. For windows of three or five items, add the items directly. This takes a little more arithmetic, but all results are independent.
Why it is faster: The chain of a running sum allows one result per latency of an addition and cannot be vectorized. Independent sums fill whole vector registers, so 8 or 16 results are finished together. The larger count of additions does not matter until the window gets long.
Applies elsewhere: Web / backend: Three-day averages in a column engine. • Native / systems: Small blur and gradient kernels. • Audio / DSP / graphics: Short averaging filters over blocks of samples. • Embedded: On simple cores without vector units the running sum stays better.
Watch out: The break-even point depends on the vector width and the data type, so measure it. Direct sums of floats also avoid the drift of the running sum, so results may differ slightly.
Seen in OpenCV: a9ab869800 2016-09-09 Gave the box filter separate row loops for windows of 3 and 5 that add the values directly; larger windows keep the running sum. The title names 3x3 and 5x5 as the cases that gained most, without figures.
Where it doesn't help: for windows of 5 x 5: use `libvips-059` (Put the loop over filter taps outside and a block of pixels inside); sums of the columns first, then sums along the row, ran 2.47-3.80x faster • for windows of 3 x 3 bytes in a plain x86-64 build: use `libvips-059` (Put the loop over filter taps outside and a block of pixels inside); sums of the columns first, then sums along the row, ran 1.40-1.54x faster

### opencv-119 — Solve stripes on their own, then join only along the borders
Lens: concurrency · Source: OpenCV
Principle: Finding groups of connected cells looks serial, because a group can wind through the whole grid. Label each stripe independently with label numbers from its own range. Then compare only the rows on both sides of each border and unite the labels that touch.
Why it is faster: The large part, which visits every cell, runs in parallel without shared writes. The serial part touches one row per border, whatever the height of the stripes. A union-find table, where each label points to a smaller equivalent one, makes joining two groups a constant-time step.
Applies elsewhere: Web / backend: Find duplicate clusters per shard, then compare only keys that occur in two shards. • Native / systems: Parallel spanning forests and equivalence classes in a compiler. • Audio / DSP / graphics: Label touching shapes per tile and join at tile edges. • Embedded: Process a sensor image as it arrives in bands and join band by band.
Watch out: Many thin stripes make the serial border pass dominate. The label numbers differ from those of a serial scan unless a last pass renumbers them.
Seen in OpenCV: 0bc9a0db18 2016-11-22 Added parallel versions of the connected component labelers: stripes of the image get labels from separate ranges, and a merge step then joins the labels along the stripe borders.

### opencv-121 — Split a parallel sum into a fixed number of parts
Lens: concurrency · Source: OpenCV
Principle: If many threads add to one large result, cut the work into a number of parts that does not depend on the number of threads. Each part has its own private sum, and one thread adds the parts in a fixed order at the end. The cost of adding must be small compared with the work.
Why it is faster: No lock is taken for each item, so threads no longer wait for each other. Because the parts and their order are fixed, floating-point rounding is the same with 1 or 32 threads. The price is memory for all private sums and a short serial step at the end.
Applies elsewhere: Web / backend: Totals in reports that must not change when the server gets more cores. • Native / systems: Building normal equations, histograms or gradients from many records. • Audio / DSP / graphics: Mixing many voices into a few buses that are added in a fixed order. • Embedded: Two cores that each fill their own accumulator, joined at a barrier.
Watch out: The fixed number limits how many threads can help. Large private results cost memory and time to clear and add, so limit their total size. Put parts of different threads on different cache lines. The result differs in the last bits from a plain serial sum.
Seen in OpenCV: 7510afe588 2026-10-12 The solver for camera calibration added the contribution of each image to shared matrices under a mutex. Now the images go into at most 16 parts with their own matrices, which are added one after the other; the number of parts is also limited so that all of them stay within 256 MB. Median of 5 runs of the calibration test: 838.8 to 578.4 ms with 32 threads, 1233.8 to 1214.6 ms with one. The results are now bit-identical for every number of threads.
Where it doesn't help: for about 4,000 numbers on 4 or 6 threads: a part for each thread was as fast or up to 1.18x faster, but its last bits change with the number of threads

### opencv-137 — Store three-valued patterns as two bit masks
Lens: compression · Source: OpenCV
Principle: A pattern cell may be 0, 1 or "unknown". Keep one bit string for the value and one for "known". The number of mismatches with a candidate is then the bit count of (value XOR candidate) AND known, for all cells at once.
Why it is faster: A small grid of cells fits into one or two machine words. Comparing with a dictionary entry takes three instructions instead of a loop with two tests per cell. That matters because each pattern is compared with every entry in up to four rotations.
Applies elsewhere: Web / backend: Match rows against filters with wildcards. • Native / systems: Ternary rules in packet classifiers and instruction decoders. • Audio / DSP / graphics: Rhythm or key patterns with "do not care" steps. • Embedded: Compare port states with a mask in one operation.
Watch out: More than 64 cells need several words. Keep the bit order the same on both sides, also after a rotation of the pattern.
Seen in OpenCV: fa55ed2837 2026-06-11 Changed the identification of square markers to two bit masks, one for cells that are not black and one for cells that are not white. They are combined with the packed bits of each dictionary entry, and the errors are counted with a bit distance function. The title calls it the fix of a speed regression.
Where it doesn't help: in a plain x86-64 build without the count instruction: cells as bytes in 16 lanes ran 1.27x faster with 50 entries and as fast with 1,000
