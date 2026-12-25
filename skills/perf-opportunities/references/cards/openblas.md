# OpenBLAS — technique cards (19)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### openblas-NNN " openblas.md

### openblas-003 — Build a complex product from three real products
Lens: algorithms · Source: OpenBLAS
Principle: A product of two complex blocks needs four real products in the direct form. Form the sums of real and imaginary parts first, and three products are enough. Use it when a product is much more costly than an addition.
Why it is faster: For large matrices a product grows with the cube of the size and an addition with the square. One product in four is saved for a few extra additions, and these can be done while packing. The kernel for real data is reused.
Applies elsewhere: Web / backend: Rare in web code, but the same trade works for any costly remote call that can be derived from two others. • Native / systems: Multiplication of large integers and polynomials uses the same step. • Audio / DSP / graphics: Frequency-domain filters with matrix coefficients can save a quarter of the multiplications. • Embedded: Useful on cores where a multiplication takes many more cycles than an addition.
Watch out: The imaginary part comes from a difference of larger numbers, so its relative error can be larger. Offer it as a separate choice when accuracy matters. Measured for this catalogue on a Ryzen 9 7900X: for 8 rows it ran at 1.04x to 1.26x, and one product on whole pairs was faster (1.9x to 2.1x); forming the sums while packing was mostly best
Seen in OpenBLAS: 342bbc3871 2011-01-24 Present at the start: a separate driver packs the real part, the imaginary part and their sum in three passes and runs a real kernel on each. • 7aae4a62e7 2014-09-20 Connects these routines to the public interface and to the table that is chosen at run time.

### openblas-004 — Start each tile where its first nonzero step begins
Lens: algorithms · Source: OpenBLAS
Principle: In a product with a triangular matrix, a tile of rows has only zeros up to a known step. Compute that step from the position of the tile and start the loop there.
Why it is faster: Multiplying by zero takes as long as any other multiplication. The bound comes from one subtraction per tile, so no item has to be tested.
Applies elsewhere: Web / backend: Skip partitions whose range cannot match a filter before reading them. • Native / systems: Band, block and sparse formats give loop bounds that avoid tests on items. • Audio / DSP / graphics: Skip the silent start of a voice or the empty rows of a sprite. • Embedded: Store the first and last used index of each table row and loop only between them.
Watch out: If the other operand holds infinity or NaN, zero times that value is NaN in the full loop and nothing in the short one. The items in the skipped part must really be zero and not old data. Measured for this catalogue on a Ryzen 9 7900X: for triangles of 4 or 12 rows it ran at 0.29x to 1.99x of a plain loop; one kernel call per row was mostly faster there
Seen in OpenBLAS: 9694c36647 2026-10-22 In the block on the diagonal, the kernel leaves out the tile steps that are zero; the message gives about 4% in single and 12% in double precision at n = 256.

### openblas-005 — Split a factorization in halves until the leaf is tiny
Lens: algorithms · Source: OpenBLAS
Principle: Factor the first part, update the rest with it, then factor the rest in the same way. Apply the rule to each part again until it is small enough for simple code. Most of the work then lands in large block updates.
Why it is faster: Simple column code works on data that no longer fits the cache. In the recursive form nearly all operations are block products, which run close to peak speed. The small leaf still fits L1.
Applies elsewhere: Web / backend: Merge results of partitions pairwise, so most of the work is in few large merges. • Native / systems: Sorting, matrix inversion and tree building gain from the same halving. • Audio / DSP / graphics: Recursive transforms fit every cache level without a tuned size. • Embedded: Watch the stack: the depth is the logarithm of the size, so it stays small.
Watch out: Below the leaf size the calls cost more than they save. A leaf limit that is too small is a common reason for slow small inputs. Measured for this catalogue on a Ryzen 9 7900X: with 4 or 12 rows it ran at 0.71x to 0.96x of a plain column loop; leaves of 32 rows cost 1.12x to 1.38x up to 200
Seen in OpenBLAS: 342bbc3871 2011-01-24 Present at the start: the LU and Cholesky drivers call themselves on each panel and go to the simple version when the panel is a few kernel widths wide. • 9b7b5f7fdc 2017-06-28 Adds ReLAPACK, a set of recursive versions of LAPACK routines. • 31e086d6a6 2017-07-13 ReLAPACK is no longer built by default.

### openblas-010 — Collect row swaps and apply them to finished columns in one pass
Lens: laziness · Source: OpenBLAS
Principle: Finished columns are not read again by the main algorithm. Keep only the list of swaps while it runs, and apply all swaps to each finished column at the end.
Why it is faster: Swapping at once visits all finished columns after each step and loads their lines again and again. In the final pass each block of columns is loaded once and gets all its swaps while it is in cache.
Applies elsewhere: Web / backend: Collect moves in a list and send one reorder update to the client. • Native / systems: Log renames and apply them once when the index is written. • Audio / DSP / graphics: Gather edits to a timeline and apply them once per track. • Embedded: Collect changes to a flash page and write the page once.
Watch out: Code that looks at the finished part before the last pass sees the old order. If the run can stop early, the pending swaps must still be applied. Measured for this catalogue on a Ryzen 9 7900X: swaps applied one after the other tied up to 256 rows (0.92x to 1.10x); all swaps joined into one list of moves were mostly faster (0.99x to 2.19x)
Seen in OpenBLAS: 342bbc3871 2011-01-24 Present at the start: the LU driver exchanges rows in the columns to the right during the factorization and handles the columns to the left in a last loop.

### openblas-017 — Pack once when both operands are the same data in the same layout
Lens: caching · Source: OpenBLAS
Principle: If an operation combines a block with itself, compare the two layouts that the kernel expects. When they are equal, pack once and pass the same buffer for both sides.
Why it is faster: The second copy would read the source again and fill the cache with the same values twice. One buffer halves the packing work and leaves more cache for the rest.
Applies elsewhere: Web / backend: Self-joins can share one hash table or one sorted run. • Native / systems: Correlation and distance matrices of a set with itself need one prepared copy. • Audio / DSP / graphics: Autocorrelation needs one forward transform, not two. • Embedded: Share one table in RAM when both inputs of a filter are the same signal.
Watch out: Sharing depends on equal layouts, not only equal data. When one side changes its format, the reuse silently gives wrong results, so tie the test to the layout constants. Measured for this catalogue on a Ryzen 9 7900X: packing once instead of twice gained 1.03-1.52x up to 64 rows and next to nothing from 200 rows (0.93-1.11x). In a native build a tile of two vectors ran 1.08-1.62x as fast as one of one vector there. With a few rows of 256 numbers or more it was mostly faster not to pack at all
Seen in OpenBLAS: 342bbc3871 2011-01-24 Present at the start: the driver for a matrix times its own transpose uses one packed buffer for both sides when the kernel is as wide as it is high. • 51249382ba 2026-12-15 A build whose copies for general products use another layout got wrong results from such reuse; this commit is one of three that repack only where the layouts differ.

### openblas-020 — Apply the output factor once, then only add
Lens: branching-fast-paths · Source: OpenBLAS
Principle: For a blocked update of the form c = beta * c + alpha * sum, scale the output in a first pass and let every block only add. Treat a factor of 0 as "write zeros" and a factor of 1 as "do nothing", and stop early if nothing will be added.
Why it is faster: The kernel needs only one form and no test for the first block. Writing zeros skips the read of the output, and a zero alpha skips all the copying. The scaling pass reads and writes the output one extra time, which is small when each output gets many additions.
Applies elsewhere: Web / backend: Clear or load the running total once, then let each partition only add to it. • Native / systems: Split "set" and "add" kernels by a flag that is tested once per call, not per item. • Audio / DSP / graphics: Clear the mix bus once, then every voice adds; skip voices with zero gain. • Embedded: Test the special factors once and keep the inner loop to a plain multiply-add.
Watch out: For tiny jobs the extra pass costs more than it saves, and a kernel that writes the output directly can win. Decide what NaN and infinity should do for factors of zero, and use the same rule on all paths. Measured for this catalogue on a Ryzen 9 7900X: with 4 lists of 256,000 items it was 1.71-2.75x as fast as one combined loop; four lists per pass gave 2.62-3.88x, with or without blocks of 1024 items
Seen in OpenBLAS: 342bbc3871 2011-01-24 Present at the start: the driver scales the output first when beta is not one, returns if the inner size or alpha is zero, and all kernels only add; the scaling routine has its own loop that writes zeros. • 32bec8afbb 2018-10-06 Adds a scaling routine for double precision made for AVX-512. • 0b613b3854 2026-10-01 The path for small matrices is skipped when alpha is zero, so that NaN in an input that must not be read cannot reach the output.

### openblas-023 — Copy the whole block and repair the few special items afterwards
Lens: branching-fast-paths · Source: OpenBLAS
Principle: When only a few items of a block need special values, copy the block without any tests. Then overwrite the special ones in a short second loop.
Why it is faster: A test per item stops the copy from using full vectors. A plain copy moves whole lines, and the repair touches only one item or one half of a small tile.
Applies elsewhere: Web / backend: Serialise a row with the fast path and then patch the one masked field. • Native / systems: Fill a table with its default value in bulk, then write the exceptions. • Audio / DSP / graphics: Copy a scan line and then draw the few pixels of the cursor over it. • Embedded: Copy a template packet and patch the length and checksum.
Watch out: The copy reads items that the caller may have left uninitialised or used for other data. That is harmless only if they are overwritten before use. Measured for this catalogue on a Ryzen 9 7900X: against cutting each column at the diagonal it gave 0.64x to 1.91x if half of the block became zero, and 0.55x to 1.10x for blocks of 4 or 8
Seen in OpenBLAS: 3943c75490 2026-10-21 The triangular packing for an ARM matrix unit copies the diagonal block whole and then sets the zero side and the diagonal, without a test per item.

### openblas-039 — Sum short runs in float and add the runs in double
Lens: cpu-microopt · Source: OpenBLAS
Principle: A long sum in single precision loses digits. Sum runs of a few dozen items in single precision with the fast kernel, and add each run to a double total.
Why it is faster: Converting every item to double halves the vector width and adds a conversion for each input. The error of a short run stays small, and only one conversion per run is needed.
Applies elsewhere: Web / backend: Sum page totals in a fast type and add them in an exact one. • Native / systems: Use small counters in the inner loop and widen them before they overflow. • Audio / DSP / graphics: Loudness over an hour: float per block, double for the total. • Embedded: Cores with only a single-precision unit can keep the rare double additions in software.
Watch out: Each product is still rounded to float, so this is not a true double result. Choose the run length from the error you can accept. Measured for this catalogue on a Ryzen 9 7900X: natively four vectors of 64-bit sums were about as fast from 65,536 items and far more exact; runs of 128 were faster than runs of 32
Seen in OpenBLAS: 8ac87c1cb6 2017-10-16 The dot product of floats with a double result reuses the single-precision kernel for its whole vector part. • 5e3e91d0fc 2017-10-22 Splits that work into runs of 32 floats, each added to a double, to limit the loss of precision.

### openblas-042 — Widen a truncated float by placing its bits in the high half
Lens: cpu-microopt · Source: OpenBLAS
Principle: If a narrow format is just the upper half of a wide one, do not decode it. Put the 16 bits into the top of a 32-bit word and read that word as a float.
Why it is faster: Decoding sign, exponent and fraction takes a dozen steps and branches for special values. A shift gives the exact value for all inputs, including infinity and NaN. In vector code it is one interleave with zeros.
Applies elsewhere: Web / backend: Pick storage formats that a typed array can reinterpret without decoding. • Native / systems: Truncated keys and timestamps can be widened by a shift in the same way. • Audio / DSP / graphics: Widen 16-bit samples to 32-bit by placing them in the high half. • Embedded: No float unit is needed to convert, only a shift.
Watch out: This works only if both formats have the same exponent field. The other 16-bit float format has a smaller exponent and needs a real conversion. Measured for this catalogue on a Ryzen 9 7900X: whole copies gained 1.1x to 4.6x natively; widening in the register inside the loop, without a buffer, gave 5.9x to 18.9x
Seen in OpenBLAS: 0256b035ac 2026-11-03 The generic product for 16-bit floats goes back to writing the high half of each value directly in place of a conversion call per item, to recover lost speed.

### openblas-050 — Load a group once and rotate it instead of spreading each value
Lens: simd · Source: OpenBLAS
Principle: To multiply all pairs of two short vectors, load both once and rotate one of them between the multiplications. The sums come out along diagonals and are put in order after the loop.
Why it is faster: Spreading each value needs one load per value. With rotation there is one load per group, and the shuffles run on another port. The final reordering happens once for the whole loop.
Applies elsewhere: Web / backend: Compare all pairs of two small key groups with one load each, as in block joins. • Native / systems: Set intersection and string search use the same rotation of a loaded block. • Audio / DSP / graphics: Small matrix transforms of vertices can rotate one operand. • Embedded: Useful where loads are slow and register moves are cheap.
Watch out: It trades load ports for shuffle ports. If the processor spreads a value from memory without using the shuffle port, the plain form can be faster, as the second commit shows. Measured for this catalogue on a Ryzen 9 7900X: natively it ran at 0.77x to 1.02x of spreading each value; only the baseline build gained, 1.10x to 1.19x from 32 steps
Seen in OpenBLAS: 963e750948 2026-12-09 A small-matrix kernel for AMD Zen loads four values with one 128-bit broadcast and permutes them in the register, which needs a quarter of the loads of that operand. • 20c5d668fe 2018-10-06 The opposite choice in a 4 by 4 AVX-512 kernel: the permutes and the final blends are removed and each value is spread from memory. The title says it is simpler and faster.

### openblas-055 — Mirror the stored half while packing, so the general kernel can be used
Lens: memory-layout · Source: OpenBLAS
Principle: If only half of a symmetric table is stored, let the packing step fetch the missing items from their mirror position. The kernel then sees a full block and needs no special case.
Why it is faster: The choice between an item and its mirror is made once per copied item, outside the hot kernel. One tuned kernel serves the general and the symmetric case, and no full copy of the table is needed.
Applies elsewhere: Web / backend: Expand a half-stored distance or permission table while loading the block that a query needs. • Native / systems: Resolve sparse, triangular or compressed forms in the copy step and keep one dense kernel. • Audio / DSP / graphics: Unfold the symmetric half of a filter kernel or spectrum while filling the work buffer. • Embedded: Store half of a calibration table in flash and mirror it during the copy to RAM.
Watch out: A test per item can be moved out by splitting each run at the diagonal. For complex Hermitian data the mirrored item must also be conjugated. Measured for this catalogue on a Ryzen 9 7900X: with 16 rows, storing both halves was 3.4x to 4.7x as fast; a test per item gave up most of the gain, so cut each run at the diagonal
Seen in OpenBLAS: 342bbc3871 2011-01-24 Present at the start: the symmetric product uses special copy routines that walk along a row up to the diagonal and along a column after it, and then runs the general product kernel.

### openblas-056 — Read a few columns at a time when merging many streams
Lens: memory-layout · Source: OpenBLAS
Principle: When many source streams are merged into one buffer, do not advance all of them together. Fill the target in several passes, each with a small group of streams.
Why it is faster: The hardware prefetcher follows a limited number of streams, and each extra pointer needs a register and an address calculation. With four streams per pass all of them stay tracked. The target is passed over more often, but it is small enough to stay in cache.
Applies elsewhere: Web / backend: Merge many sorted files in groups instead of all in one pass. • Native / systems: Split a loop over a structure of many arrays into two loops over fewer arrays. • Audio / DSP / graphics: Interleave a many-channel recording in groups of a few channels. • Embedded: With few address registers, two short loops can beat one loop that reloads pointers.
Watch out: If the target does not fit the cache, the extra passes cost more than they save. Limit the length of each pass so that it stays in L1 or L2. Measured for this catalogue on a Ryzen 9 7900X: with columns that do not collide in the cache it gave 1.06x to 2.08x, and transposing four rows at a time in registers was mostly better (1.23x to 6.58x)
Seen in OpenBLAS: 10d52646e2 2021-10-17 The packing of 16 columns for a tile unit handles four columns, returns to the start of the output block, and goes on with the next four. The title gives the reason: avoid handling too many pointers at a time.

### openblas-057 — Apply pending swaps while the data is being copied
Lens: memory-layout · Source: OpenBLAS
Principle: If rows must be exchanged and then copied to a work buffer, do both in one pass. Read each item from its final source position, write it to the buffer, and fill the hole with the displaced item.
Why it is faster: Two passes load and store the same lines twice. In the combined pass the item goes straight to the buffer. The places that will be overwritten later need no store at all.
Applies elsewhere: Web / backend: Sort and filter while writing the response instead of changing the list first. • Native / systems: Apply a permutation during a copy that has to happen anyway. • Audio / DSP / graphics: Reorder channels while copying from the device buffer. • Embedded: Swap bytes during the copy from the receive buffer, not in a second pass.
Watch out: Until the caller writes the results back, the first rows of the source hold old values. Any code that reads them in between gets wrong data. Measured for this catalogue on a Ryzen 9 7900X: when the pivots lay anywhere in 512 or 4096 rows it ran at 0.78x to 1.12x of swapping first and copying afterwards
Seen in OpenBLAS: 342bbc3871 2011-01-24 Present at the start: LU factorization has a routine that exchanges rows and writes the packed block in the same loop, used for kernels up to 8 columns wide.

### openblas-058 — Build a strip of results in a dense buffer, then add it to the spread-out output
Lens: memory-layout · Source: OpenBLAS
Principle: If the output lies in memory with gaps, compute a strip of it in a small dense buffer. Add the finished strip to the real output once.
Why it is faster: Writing to strided memory in the inner loop rules out vector stores and touches one line per item each time. The buffer is dense and stays in L1. The slow scattered access happens once per item and not once per column.
Applies elsewhere: Web / backend: Aggregate in a local array and write the totals to the shared map at the end. • Native / systems: Use it for fields inside large structs: compute in a flat array, then scatter. • Audio / DSP / graphics: Render a mono block and add it to one channel of an interleaved buffer afterwards. • Embedded: Collect values in RAM before writing them to spaced device registers.
Watch out: If the output overlaps an input, the delayed writes change the result. For dense outputs the buffer is an extra copy without use. Measured for this catalogue on a Ryzen 9 7900X: with gaps and a single column it ran at 0.54x to 1.37x; the gain needs several columns, and four columns per pass were better than one
Seen in OpenBLAS: 3c5732615d 2014-07-17 The matrix-vector kernel for Bulldozer copies the input vector to a dense buffer, sums a block of rows in a second buffer and then adds that buffer to the output with its stride. • c8a4a56177 2014-07-18 The same kernel is extended to blocks of 64 rows.

### openblas-062 — Measure several addresses for a hot buffer and keep the best
Lens: memory-layout · Source: OpenBLAS
Principle: For a buffer that must fill most of a physically indexed cache, map more memory than needed. Time a walk over the pages from several start addresses, keep the fastest one and give the rest back.
Why it is faster: With small pages the system picks physical addresses at random. Some choices put too many pages into the same cache sets, and then a block that should fit L2 does not. The test finds a start with fewer conflicts. It runs once.
Applies elsewhere: Web / backend: Test a few regions or replicas at start and keep the fastest for the session. • Native / systems: Benchmarks and long-running numeric code gain from stable physical placement. • Audio / DSP / graphics: Tables of a software synthesiser that fill L2 can be placed this way. • Embedded: With known physical addresses, compute the cache set and place the buffer directly.
Watch out: The measurement takes time at start and can be wrong on a busy machine. Large pages solve the same problem more simply where they are available. Measured for this catalogue on a Ryzen 9 7900X: buffers up to half of the cache size gained mostly nothing (0.96x to 1.23x), those near its size 0.98x to 1.31x
Seen in OpenBLAS: 342bbc3871 2011-01-24 Present at the start: the memory code for Linux can map twice the buffer size, follow a chain of pointers with one stop per page from each possible start, keep the start with the lowest time and unmap the rest.

### openblas-073 — Stop a running job with one compare-and-swap on its number
Lens: concurrency · Source: OpenBLAS
Principle: Each job gets a new even number in a slot. A canceller reads the number and sets its lowest bit only if the slot still holds it. The job looks at the bit after each block of work.
Why it is faster: No object must be created, registered or freed, and a late request can never hit the next job. The test per block is one load of a line that rarely changes, so the kernel is not slowed down.
Applies elsewhere: Web / backend: Give each search request a number and drop work for old numbers. • Native / systems: Long sorts, scans and compactions can test such a slot once per chunk. • Audio / DSP / graphics: Stop a preview render as soon as a parameter changes. • Embedded: A flag with a sequence number stops a long flash operation safely.
Watch out: The output is half-finished after a cancel and must be thrown away. All threads of the job must still reach their meeting points, or the others wait for ever. Measured for this catalogue on a Ryzen 9 7900X: with one block of 8 ns the job ran at 0.81x to 0.85x of one that cannot be stopped; from 10 blocks the cost was at most 3%
Seen in OpenBLAS: 7a07c8e1f4 2026-07-19 Adds this protocol to the matrix product drivers, with one slot per thread and a test per block. All synchronisation points are still passed after a cancel, so other threads do not hang.

### openblas-076 — Prepare the next serial step while others finish the current one
Lens: scheduling · Source: OpenBLAS
Principle: In a loop of "serial step, then parallel update", the next serial step needs only a small part of the update. Do that part first and run the serial step at once, while the other threads finish the rest.
Why it is faster: Otherwise all threads wait during each serial step, and this limits the speed-up. With one step of look-ahead the serial work overlaps the parallel work. The order of dependent operations stays the same.
Applies elsewhere: Web / backend: Fetch and parse the next page while the current one is still rendering. • Native / systems: Build the next work list or index block in parallel with the end of the current pass. • Audio / DSP / graphics: Decode the next frame on one core while the others filter the current one. • Embedded: Fill the second buffer while the first is on its way through DMA.
Watch out: The early thread needs a share of the right size. If the next panel takes longer than the rest of the update, the others wait again.
Seen in OpenBLAS: 342bbc3871 2011-01-24 Present at the start: in the parallel LU driver the calling thread updates and factors the next panel while the queued threads update the remaining columns.

### openblas-078 — Split the work in two dimensions so that the pieces are nearly square
Lens: scheduling · Source: OpenBLAS
Principle: For a two-dimensional job, arrange the threads as a grid. Among all pairs of factors, choose the one that makes the sum of the two side lengths of a piece smallest.
Why it is faster: Each thread must read the input rows and columns that belong to its piece, so the side lengths measure the data traffic. Long thin strips have long sides. A grid can also use many threads when one dimension is short.
Applies elsewhere: Web / backend: Shard by two keys when one of them has few values. • Native / systems: Stencil codes, joins and distance tables all gain from square pieces. • Audio / DSP / graphics: Give threads square tiles of an image, not long rows. • Embedded: Two cores rarely need this; use it for grids of small processors.
Watch out: A thread count that is a prime number allows only strips. Very small pieces need a minimum size, or the kernel runs on partial tiles. Measured for this catalogue on a Ryzen 9 7900X: strips of columns came close for square products (from 384 rows with 256 steps on the grid was 0.96-1.21x as fast; with less work the order changed between runs); for long shapes it chooses strips anyway
Seen in OpenBLAS: 860dcfc703 2017-10-03 Uses a two-dimensional split for small products, so that all cores can work when one of the outer dimensions is small. • 51ab1903e7 2024-04-18 Halves the threads along one side and doubles them along the other while this sum gets smaller; the comment derives the cost from the sides of a piece. • 2351a98005 2025-05-21 Changes the search so that all divisors of the thread count along one side are tried. • 80d3c2ad95 2025-03-11 Splits the columns first among the groups of threads and then inside each group, against load imbalance.

### openblas-085 — Answer "one thread" when asked from inside a parallel job
Lens: scheduling · Source: OpenBLAS
Principle: Mark each thread while it runs a part of a parallel job. If code in that part asks how many threads it may use, answer one.
Why it is faster: Nested splitting creates more parts than cores and pays the start cost again. With a fixed pool it can even stop everything, because all workers wait for workers. The mark costs one thread-local read.
Applies elsewhere: Web / backend: Do not fan out again inside a handler that already runs in a fan-out. • Native / systems: Parallel sort and reduce functions should ask if they run in a worker. • Audio / DSP / graphics: Plug-ins called from render threads should not start their own threads. • Embedded: A task on the second core must not wait for the second core.
Watch out: If the outer job has few parts and the inner work is large, cores stay idle. A pool with work stealing can handle nesting and does not need the rule. Measured for this catalogue on a Ryzen 9 7900X: with only 2 or 4 outer parts and 30,000 or more items each, one team that takes all small parts was 1.1-3.8x as fast
Seen in OpenBLAS: 15e494a7d4 2026-11-16 Vector kernels that split long inputs were called from inside jobs of threaded matrix routines; once all workers were busy, the inner call spun for ever while it held the queue lock. The available count is now 1 inside a job.
