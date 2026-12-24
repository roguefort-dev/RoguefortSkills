# Eigen — technique cards (49)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### eigen-NNN " eigen.md

### eigen-002 — Skip the preparation step when the data already sits in the nearest cache
Lens: algorithms · Source: Eigen · Also: OpenBLAS
Principle: Reordering the operands only pays when they would otherwise miss the cache. Measure the span of each operand, including the gaps of its stride. If all spans fit the first cache, run the kernel on the original memory.
Why it is faster: A small product reads each number only a few times, so the copy costs as much as the arithmetic. Without it there are no buffers to allocate and no second pass over the data.
Applies elsewhere: Web / backend: For ten rows, scan the array and do not build a hash table. • Native / systems: Sort short arrays by insertion, search short lists linearly, and leave the heavy method to long inputs. • Audio / DSP / graphics: Filter short signals directly in the time domain; use the transform only for long ones. • Embedded: Skip a DMA setup for a transfer of a few words.
Watch out: Both paths must agree on special values and on whether the old result is kept. Measure the limit on each processor family; the project uses different rules for x86 and AArch64.
Seen in Eigen: 94e1629a1b 2008-05-22 Small products of run-time size fall back to the ordinary product without blocking. • 22083dd393 2026-12-14 Added a kernel that reads float and double operands in place. A comment states the rule: each operand spans at most the first cache, so that no stride makes its columns evict each other. The changelog lists it for x86-64 and AArch64. • 3a3f21ac43 2026-12-15 Extended it to complex numbers. • Also seen in OpenBLAS (openblas-001): cdc668d82b 2018-12-13 A direct single-precision kernel for AVX-512 without copies, used for alpha 1 and beta 0; the limit is measured apart for one thread and for many threads. • 5dc7c3c8e5 2021-08-02 Gives each processor its own test function that decides when the small path is used, in place of one fixed limit. • 7a6fa699f2 2024-03-04 Small-matrix kernels for ARM with scalable vectors. • 5df59af80e 2026-10-01 The small kernels are not called when alpha is zero.
Where it doesn't help: for a single column: use `faiss-001` (Add a matrix-vector path for a batch of one); without fused multiply-add the packing product ran 1.89-2.94x faster than this; an own path for one column gave 9-28x • for 2 or 13 rows without fused multiply-add: the packing product ran 1.23-1.85x faster • from 128 rows on: it gained nothing over packing

### eigen-003 — Use each stored entry of a symmetric matrix for two results at once
Lens: algorithms · Source: Eigen · Also: OpenBLAS
Principle: An entry off the diagonal of a symmetric matrix belongs to two rows. In one pass over the stored half, add it to one output directly and collect the mirrored contribution in a running sum.
Why it is faster: Only half of the matrix is read from memory, and for large matrices that traffic is the limit. The amount of arithmetic stays the same.
Applies elsewhere: Web / backend: Compute per-user totals from a table of pairwise scores that stores each pair once. • Native / systems: Evaluate forces between pairs of particles once and apply them to both. • Audio / DSP / graphics: Apply a symmetric 2-D kernel or a covariance matrix with half the coefficient reads. • Embedded: Halves the flash or external RAM reads for a symmetric model matrix.
Watch out: The pass writes to scattered outputs, so threads need private output arrays. For small matrices that fit the cache a full matrix with plain rows can be faster.
Seen in Eigen: de014efdaf 2009-02-21 Added a product of a self-adjoint matrix and a vector as a separate routine. • 713c92140c 2009-07-23 Improved it so that the message calls it faster and ready for use. • 9b196f6575 2026-09-12 The 1-norm of a self-adjoint matrix is computed the same way, two columns at a time in one pass, which according to the comment halves the traffic on the sums. • Also seen in OpenBLAS (openblas-007): d711906e3e 2025-04-11 Kernels for symmetric matrix-vector products on 64-bit ARM: four columns are loaded once, and each loaded vector goes into both the output update and four dot products.

### eigen-004 — Compute one half of a symmetric result with rectangles and small diagonal squares
Lens: algorithms · Source: Eigen · Also: OpenBLAS, NumPy
Principle: When the result is symmetric, only one half is needed. Cut it into full rectangles, which the general kernel handles, and small squares on the diagonal, which go through a tiny buffer from which only the wanted half is copied.
Why it is faster: Almost half of the work disappears. Because the general kernel writes only to full tiles, it needs no test in its inner loop. The wasted work is limited to the small squares.
Applies elsewhere: Web / backend: Compute pairwise similarities for blocks i >= j only, and mirror them on read. • Native / systems: Use it for covariance matrices, Gram matrices and collision tests between all pairs. • Audio / DSP / graphics: Compute autocorrelation matrices for linear prediction by halves. • Embedded: Saves nearly half the multiplications of a Kalman covariance update.
Watch out: The other half holds old values, so readers must know this. The square size should match the tile of the kernel.
Seen in Eigen: a81388fae9 2009-07-23 Added the rank-k update. A tile that crosses the diagonal is computed into a temporary block, and then only its triangle is copied. • e2e4ebc936 2026-12-18 Lets the kernel overwrite that temporary block instead of clearing it first, where that pays. • Also seen in OpenBLAS (openblas-022): 342bbc3871 2011-01-24 Present at the start: the kernel for symmetric updates calls the product kernel for the parts beside the diagonal and uses a buffer on the stack for the tiles on it. • 7e876d53bd 2026-09-25 A product that writes one triangle used one matrix-vector product per column; it now runs the blocked driver with this kernel. For n = 1600 and k = 128 the message gives 18.7 to 5.14 ms on one thread. • Also seen in NumPy (numpy-048): 4942750478 2015-02-25 The matrix used to find the nodes of Gauss-Legendre integration is symmetric, so its eigenvalues now come from the routine for symmetric matrices. • fee3ccbe8c 2016-01-03 Added a helper that calls the BLAS routine for a matrix times its own transpose, which fills one triangle, and then copies it to the other. • 924e08f8ea 2016-01-03 dot uses the helper when both operands are the same memory with one of them transposed.
Where it doesn't help: for very small matrices, 8 rows of 8: the full product ran 1.32-1.54x faster; computing the diagonal tiles pair by pair avoids the loss • for squaring numbers of 256 or more words: use `golang-018` (Multiply large numbers by three products of half the size); multiplying by halves gave 3.20-5.58x over every pair twice, this 1.07-1.99x

### eigen-005 — Add long inputs as a tree of blocks to gain accuracy without slowing down
Lens: algorithms · Source: Eigen · Also: NumPy
Principle: Split the range in halves until a block is small, sum that block with the fast loop, and add the partial sums on the way back. The leaf must be long enough that the calls do not matter.
Why it is faster: Each value takes part in about log n additions instead of n, so the rounding error grows much more slowly. The hot loop is unchanged, and the accuracy is almost free. It avoids the extra operations of compensated sums.
Applies elsewhere: Web / backend: Add up millions of small amounts in floating point without drift. • Native / systems: Split parallel reductions the same way, so that serial and parallel results are close. • Audio / DSP / graphics: Accumulate long-term loudness or image means in single precision. • Embedded: Allows 32-bit floats where a plain long sum would need doubles.
Watch out: The result depends on the leaf size. Exact types such as integers gain nothing from it. The project enables it only for operations that are not exactly associative.
Seen in Eigen: 1d75fab368 2021-10-02 Added tree reduction for sums and means of tensors on top of a loop with four accumulators. The comment states that each input takes part in only O(log n) additions. • Also seen in NumPy (numpy-049): 1e624fa134 2013-09-04 Introduced this summation for sums of floating-point values, with any step between the elements; the message states an average error of O(log n) instead of O(n) at the speed of the old sum. • f57b255e3e 2013-10-15 Replaced it by a simple recursion with an unrolled base case of 128 values: "still about a third faster than before". The block size is the same today.
Where it doesn't help: for long lists where the size of the rounding error is no concern: use `liquiddsp-058` (Unroll SIMD reductions with independent accumulators and dispatch on length); four vectors of running sums are simpler and about as fast; the tree ran at 0.77-1.10x of them • for prefix sums: use `meshopt-044` (Recompute the running total from raw inputs to break a prefix-sum chain); starting again from the inputs gave 3.62-5.31x over a running sum in double precision, the tree 0.65-1.33x • for 50 or 200 terms whose number is known in advance: use `redis-116` (Break long dependency chains into independent streams); four sums side by side gave 2.20-4.45x over one chain, the tree 0.61-1.50x

### eigen-006 — Simplify a permutation of axes before choosing a loop
Lens: algorithms · Source: Eigen · Also: NumPy
Principle: Remove axes of length one and join neighbouring axes that stay neighbours. Many complicated permutations then reduce to a plain copy or a 2-D transposition.
Why it is faster: Fewer axes mean fewer index calculations per item and longer inner loops. The simple cases have fast tiled code, which now serves many more inputs.
Applies elsewhere: Web / backend: Flatten nested groupings whose inner level has a single member. • Native / systems: Join contiguous dimensions in array copies and turn them into one `memcpy`. • Audio / DSP / graphics: Treat packed colour channels as one element when an image is rotated. • Embedded: Describe a transfer with the fewest dimensions so that a 2-D DMA can do it.
Watch out: Strides must be checked too if the arrays have gaps: axes are joinable only when the memory is contiguous. Empty axes need an early exit. For several operands an axis pair may be joined only if the steps fit in every one, repeated operands with step 0 included.
Seen in Eigen: 8434785b81 2026-12-21 Drops axes of size one, joins consecutive axes and reduces the rest to a tiled 2-D transposition with optional outer loops, as its comments describe. • Also seen in NumPy (numpy-067): 64cad9d6d4 2010-12-07 Added the joining of axes to the new iterator, as the last step of its construction and only when the caller does not ask for the position along each axis. • 9cdb2ead98 2010-12-07 Corrected it on the same day: each axis is now compared with the axis that has already been joined, not with its original neighbour. The current source still has this step.
Where it doesn't help: when all axes are reversed, so that nothing merges: it ties with one loop for each axis • for large arrays in which two pairs of axes change places: merging alone is not enough; adding square tiles was 2.5-4.8x faster • when adding grids whose axes leave nothing to join: it ran at 0.67-1.25x of the plain loops

### eigen-007 — Combine several reflections into one block update
Lens: algorithms · Source: Eigen
Principle: A product of reflections can be written as the identity minus one product of three matrices, with a small triangle in the middle. Build the triangle from the vectors, then apply all reflections with matrix products.
Why it is faster: Each reflection alone reads the target twice with matrix-vector work. The block form reads it about twice for the whole group, and these reads belong to matrix products that use the cache well.
Applies elsewhere: Web / backend: Merge a series of small edits to a document into one combined change before applying it. • Native / systems: Compose transforms before applying them to many points. • Audio / DSP / graphics: Combine several linear filters or colour transforms into one. • Embedded: Fewer passes over external memory is the main gain.
Watch out: The order of the reflections decides whether the triangle is lower or upper. The triangle costs extra work, so narrow targets are better served one reflection at a time.
Seen in Eigen: 22d07ec2e3 2010-06-17 Added blocking to the QR decomposition with this kind of block update. • 8846aa6d1b 2014-09-04 Applies stored sequences of reflectors by blocks. The comments show how the triangular factor is built. • 3ce1165d98 2026-12-14 Chooses by problem size whether blocks are used. The comment weighs the cost of the triangular factor against the passes over the target.
Where it doesn't help: for one column: it ran at 0.34-1.1x of one reflection after another • for about 8 columns or fewer than 16 reflections: 8 columns ran at 0.56-1.8x, 8 reflections in 32 rows at 0.6-1.6x

### eigen-008 — Merge several updates of one matrix into a single pass
Lens: algorithms · Source: Eigen · Also: OpenBLAS, Stockfish, Csound
Principle: Several updates that touch the same items can share one loop. Combine the factors that depend only on the column first, so that each item needs one addition of two products.
Why it is faster: The matrix is loaded and stored once instead of three times. Combining the factors first also removes multiplications from the inner loop.
Applies elsewhere: Web / backend: Apply all field changes of a record in one write. • Native / systems: Fuse loops over the same array when the later ones need only the same item. • Audio / DSP / graphics: Apply gain, offset and matrix to pixels in one pass. • Embedded: Fewer load and store cycles also save energy.
Watch out: A step may use only values that the same pass has not yet changed. Many merged streams can exceed the registers. A sum of scaled columns is such a case: add four columns per pass, so that the output is loaded and stored once for four.
Seen in Eigen: f7001a24dc 2026-07-05 Fuses the update for a 2 by 2 pivot. The comment says that this halves the operations and touches the trailing triangle once instead of three times. • Also seen in OpenBLAS (openblas-028): 7b1ec93c47 2026-09-18 The matrix-vector product for RISC-V takes four columns per pass, so the output is loaded and stored once per block of columns. • 6a23c36313 2026-06-02 Handles two columns at once; the message gives up to 1.5 times. • cb66aca707 2025-10-22 The rank-one update for scalable vectors walks three columns together and shares the load of the vector. • Also seen in Stockfish (stockfish-087): c17a657b04 2023-09-30 Adds a direct path for updating a single state with a small fixed number of changed pieces, without the tile loop that is used for the general case. • a129c0695b 2024-04-28 Applies one removal and one addition together in the cache refresh. • e608eab8dd 2024-05-12 Joins this pairing with writing cache and result in the same pass; the message describes it as a combination of two speedups that were too small to pass alone. • Also seen in Csound (csound-054): 4a707c81b9 2021-07-11 Summed an array of audio signals four at a time. • ba16b7555a 2021-07-14 Did the same for the opcode that adds its arguments, but added the first input twice. • b579528f52 2022-04-15 Corrected that by starting from a cleared output.

### eigen-009 — Accumulate many small rotations and apply them as one product
Lens: algorithms · Source: Eigen
Principle: A sweep produces rotations of row pairs. Compute them on a small copy, multiply them into a small matrix, and apply this matrix to the full rows once.
Why it is faster: A rotation of two rows in column storage touches a new cache line per item for little arithmetic. One matrix product handles all rows of the group while each column segment is in the cache.
Applies elsewhere: Web / backend: Merge many small permutations or key renames into one mapping before rewriting data. • Native / systems: Compose plane rotations, swaps or permutations and apply them once. • Audio / DSP / graphics: Multiply colour matrices or bone transforms before touching pixels or vertices. • Embedded: Compose sensor orientation steps before rotating the buffer.
Watch out: The product does more arithmetic than the single rotations, so it pays only for large rows. The small copy must include every entry that the choice of later rotations depends on.
Seen in Eigen: a31de4778d 2026-02-25 Collects 32 left rotations per block in the singular value sweep. The comment derives the threshold from the second cache: blocks pay once the size exceeds the square root of a quarter of its bytes, which is where a square matrix of 4-byte numbers stops fitting.
Where it doesn't help: with only as many rotations as rows: it ran at 0.2-1.5x of applying them directly • for only 64 columns: it ran at 0.6-1.3x of applying the rotations directly

### eigen-010 — Solve small diagonal triangles and leave the rest to products
Lens: algorithms · Source: Eigen · Also: OpenBLAS
Principle: Cut a triangular solve into blocks. Solve the small triangle on the diagonal, then subtract the effect of these results from all remaining rows as a plain product.
Why it is faster: Only the small triangles have the slow chain of dependent steps. Nearly all of the arithmetic moves to a product, which runs in vectors and in blocks.
Applies elsewhere: Web / backend: Process dependent jobs in small groups and run the independent rest in bulk. • Native / systems: Use it for substitution, for prefix-dependent tables and for band solvers. • Audio / DSP / graphics: Apply long recursive filters as short recursions plus block convolutions. • Embedded: Even blocks of four rows allow unrolled multiply-accumulate loops.
Watch out: The block should fit the first cache. For very small systems the plain loops are best. A zero on the diagonal must be handled before.
Seen in Eigen: e77ccf2928 2008-07-26 Rewrote the solver so that it uses the fast matrix-vector product; the message says up to 6 times faster. • f4112dcff3 2009-07-25 Did the same for many right-hand sides with the packed matrix kernel; the message calls it very fast for lower triangles. • Also seen in OpenBLAS (openblas-006): 342bbc3871 2011-01-24 Present at the start: the triangular solve for one vector works in groups of a fixed number of rows, with vector operations inside the triangle and a matrix-vector product for the rest.
Where it doesn't help: for one right side and up to 16 unknowns: the plain loop ran 1.20-2.63x faster • for one right side of any size: it was at most 1.2x faster than a row-by-row solve with sums in lanes

### eigen-011 — Cut a chain where the connection is too small to matter
Lens: algorithms · Source: Eigen
Principle: If the entry that links two parts is negligible against the size of the whole problem, set it to zero. The parts are then independent and can be solved alone.
Why it is faster: The cost grows faster than the length, so several short problems are cheaper than one long. Very small parts may even have a direct solution. The error stays within what rounding causes anyway.
Applies elsewhere: Web / backend: Partition a graph of accounts into components before a costly analysis. • Native / systems: Decompose constraint systems and physics islands into independent groups. • Audio / DSP / graphics: Process regions between silent gaps separately and in parallel. • Embedded: Smaller parts need smaller buffers.
Watch out: Measure "negligible" against the whole problem, not against the local part. High relative accuracy of tiny results is lost. Keep the vectors of each part separate; one joint matrix lost most of the gain.
Seen in Eigen: 083d44a902 2026-08-20 Splits bidiagonal matrices at negligible entries before the divide-and-conquer. The comment gives the threshold relative to the largest entry of the whole matrix and says that it costs one pass. • 403be74861 2013-08-20 First removes entries that need no further work from the combined problem, then computes the decomposition of this problem directly instead of with a general method.
Where it doesn't help: when no link is negligible: it ties, 0.9-1.1x • for small problems of 32 unknowns: it gives at most 1.2x • if the vectors of all parts are kept in one matrix: most of the gain is lost, 1.9-5.5x instead of 5.2-12x

### eigen-013 — Reduce a tall matrix to a small square one before iterating
Lens: algorithms · Source: Eigen
Principle: An iterative method on a tall matrix touches all rows in every sweep. First split the matrix into an orthogonal factor and a small triangle. Iterate on the triangle and apply the long factor once at the end.
Why it is faster: The iterations cost depends on the number of columns only. The long dimension is handled twice, with fast blocked kernels.
Applies elsewhere: Web / backend: Aggregate raw events to a compact summary before running an iterative model on it. • Native / systems: Use it for least squares, principal components and low-rank updates with many rows. • Audio / DSP / graphics: Compute a small covariance or triangle for many pixels, then iterate on it. • Embedded: Accumulate the triangle row by row, so that the samples need not be stored.
Watch out: For nearly square inputs the extra factorization costs more than it saves. Forming the product of the matrix with itself instead is faster but squares the condition number.
Seen in Eigen: e6b77bcc6b 2009-09-02 Computes a QR decomposition first in the Jacobi SVD and iterates on the square part. • 05a31315bb 2026-12-12 Lets the rotations act on the leading square block only and applies the reflectors once at the end. The changelog gives 1.1 to 3.7 times at an aspect ratio of 32.
Where it doesn't help: for a matrix that is nearly square: it gave 0.6-1.2x, so test the shape first • for tall matrices if a squared error is acceptable: working on the product of the matrix with itself was faster, up to 11x

### eigen-014 — Decide on a random projection, then work on the full data
Lens: algorithms · Source: Eigen
Principle: Pivoting needs the current norms of all columns, which forces an update after each choice. Multiply the matrix by a small random matrix from the left. Choose a whole group of columns on this sketch, then factor the group in a block.
Why it is faster: The sketch has only as many rows as a block. All decisions of the block happen on this small matrix, and the full matrix receives only blocked updates.
Applies elsewhere: Web / backend: Estimate the most frequent keys on a sample, then count only those exactly. • Native / systems: Choose split points for a parallel sort from a sample. • Audio / DSP / graphics: Pick a palette or key frames on a reduced image. • Embedded: Decide on a decimated signal which windows deserve full processing.
Watch out: The choice differs from the exact one and depends on the random numbers, so fix the seed for repeatable results. Very small problems do not repay the sketch, as the project's comment says too.
Seen in Eigen: 1815c98004 2026-05-11 Added a randomized QR with column pivoting. The comments describe the Gaussian sketch, the choice of pivots on it, and its cheap update from block to block.
Where it doesn't help: for up to 400 rows, or many more rows than columns: use `eigen-031` (Update a norm by the part that was removed, and recompute when precision is lost); correcting only the norms gave 1.4-3.1x over a full update, the sketch 0.8-2.0x

### eigen-015 — Reorder a chain of products so that the slow step stays small
Lens: algorithms · Source: Eigen · Also: Mesa, NumPy
Principle: Matrix products can be grouped in any way. If the chain contains a slow kind of operation, group it with the smallest operands. Leave the wide operand for one plain product at the end.
Why it is faster: A triangular solve runs well below the speed of a product. With the other grouping it handles a small square instead of a wide block, and no wide temporary is needed.
Applies elsewhere: Web / backend: Filter and aggregate before a join, not after it. • Native / systems: Choose the order of matrix chains by cost, and apply matrices to vectors from the right. • Audio / DSP / graphics: Combine small colour matrices before applying them to an image. • Embedded: Combine constants at build time and leave one multiplication at run time.
Watch out: Rounding differs between groupings. A badly conditioned small factor makes the explicit combined matrix less accurate. If a product of matrices is applied to one vector only, multiply from the vector's side; for many vectors, combine the matrices once. Estimate the multiplications of each grouping from the sizes at run time, and keep the chosen plan for repeated shapes.
Seen in Eigen: b0d40c93fc 2026-08-18 Regrouped the sketch update of the randomized QR. The comment says that the solve stays at the block size and that wide solves run well below the rate of products. • Also seen in Mesa (mesa-068): 2c38f891ad 2015-03-27 The shading language compiler rewrites matrix * matrix * vector into this order. The message gives 80 scalar multiplications against 32 for the typical case, and instruction counts of -27.74% (Haswell) and -47.27% (Broadwell) in the affected shaders of its collection. • Also seen in NumPy (numpy-001): 4c788f4e7f 2016-09-09 einsum gained an option that searches for a good order of pairwise contractions, exhaustively or with a greedy rule. • e3b5e88ae6 2017-07-18 With the ordering option on, einsum hands suitable pairs to BLAS. The message says the option is now the default, but the function itself kept it off until a commit of 2017-12-22. • 7204258b7d 2018-08-12 Set the default back to off, because the planning slowed down small inputs. The option is still there.
Where it doesn't help: when the wide operand has fewer columns than the matrices have rows, such as 8: the order as written ran 1.67-5x faster • for about 64 columns: it ran at 0.4-1.3x of the order as written

### eigen-017 — Exploit a diagonal plus low-rank structure in products and solves
Lens: algorithms · Source: Eigen
Principle: A matrix that is a diagonal plus a product of two thin matrices need not be formed. Products use the parts directly. A solve needs only a small dense system of the size of the thin side.
Why it is faster: Storage and products become linear in the size. A solve costs n times k squared instead of n cubed.
Applies elsewhere: Web / backend: Update a recommendation model with a few new users without a full refit. • Native / systems: Update an inverse after changing a few rows, or solve regularized least squares. • Audio / DSP / graphics: Remove a few interfering directions from sensor array data. • Embedded: Kalman updates with few measurements use the same identity.
Watch out: All diagonal entries must be non-zero, and tiny ones harm the accuracy. If k is near n, the dense method is better.
Seen in Eigen: a9d2551b58 2026-09-07 Added an operator for this structure with a solver of this kind. The comments state the linear cost of a copy and a product and guard the formula against overflow.
Where it doesn't help: with as many columns in the thin parts as unknowns: it tied or lost, 0.7-1.1x; with half as many it still gave about 3x

### eigen-018 — Apply a Kronecker product one factor at a time
Lens: algorithms · Source: Eigen
Principle: A Kronecker product of two matrices acts on a vector that can be read as a small matrix. Multiply this matrix by one factor along the rows and by the other along the columns. Never build the large product.
Why it is faster: For factors of size m and n the cost falls from m²n² to mn(m+n). The storage falls from m²n² to m²+n².
Applies elsewhere: Web / backend: Apply independent factors per dimension of a data cube in turn. • Native / systems: Use it for grid operators in several dimensions and for covariance models. • Audio / DSP / graphics: Separable filters and 2-D transforms are this idea. • Embedded: Two short passes need far less coefficient memory.
Watch out: The structure must hold exactly. Check which factor belongs to the fast index, since the order is easily confused.
Seen in Eigen: 919847505f 2026-08-16 Added an operator that keeps the two factors. The comment says that products, solves and decompositions all go through the factors.
Where it doesn't help: for factors of up to 4 x 4 when the full matrix can be kept: the kept matrix was up to 2.17x faster

### eigen-019 — Compute common sub-determinants once
Lens: algorithms · Source: Eigen
Principle: The cofactors of a small matrix share many 2 by 2 determinants. Compute these six first and combine them to the larger ones.
Why it is faster: Expanding each cofactor alone repeats the same products. Sharing reduces the multiplications for a 4 by 4 determinant and gives groups of equal operations that suit vector units.
Applies elsewhere: Web / backend: Compute shared sub-expressions of a formula once per record. • Native / systems: Use it for plane equations, orientation tests and small inverses. • Audio / DSP / graphics: Invert transform matrices in graphics this way. • Embedded: Saves multiplications where they are slow.
Watch out: Sums of products cancel for nearly singular matrices; use pivoting where accuracy matters. Check the signs with random matrices.
Seen in Eigen: 2a86f052a5 2008-04-14 Special code for small determinants; the message says only 30 multiplications for size 4. • 796db94e6e 2019-02-18 A new form with six shared 2 by 2 determinants; the message calls it slightly faster and friendly to vector units. • d5d5417062 2010-01-19 Added vector code for the inverse of 4 by 4 matrices.
Where it doesn't help: for 4 equations with a symmetric positive definite matrix: use `meshopt-062` (Solve small symmetric systems by LDL factorisation instead of determinants); a triangle and a diagonal gave 3.5-4.9x over plain determinants, this 2.7-3.7x

### eigen-020 — Sum sparse rows in a dense scratch row with a list of touched places
Lens: algorithms · Source: Eigen · Also: Velox, Go
Principle: Adding many sparse rows by merging walks the growing result again and again. Keep a dense array of sums, a flag per place, and a list of the places that were touched. Read the result from the list and reset only these flags.
Why it is faster: Each term costs one step, whatever the size of the result. Clearing costs only as much as was used, not the full width.
Applies elsewhere: Web / backend: Merge scores of documents from several index lists. • Native / systems: Use it for sparse products, set unions and counting of neighbours. • Audio / DSP / graphics: Accumulate sparse coefficients of blocks before writing them. • Embedded: A bit field for the flags saves RAM.
Watch out: The scratch arrays need the full width, once per thread. If an error leaves the loop early, the flags must still be reset. Terms that cancel remain as stored zeros. Any reusable structure with many parts can be cleared this way; a part that is listed twice does no harm.
Seen in Eigen: aec3d90ca6 2014-08-29 The product of sparse matrices works with flags, values and a list of places. This change moved all three to the stack for small sizes, and message and subject name small products as the goal. • Also seen in Velox (velox-072): c2366f3001 2026-09-16 The planner for bit-field splits counts values of candidate segments of up to 16 bits in a table of 256 KB. On one production stream some 70 % of encoding was this planning, and 41 % of it went into the hash map that is replaced. Wider segments keep the map. • Also seen in Go (golang-027): c6e66d13c4 2026-08-04 Records the sub-maps written since the last clearing in a compiler structure that is cleared once per block; compile times of three generated parsers fall by 49.2% to 70.6%, while the standard library does not change measurably.
Where it doesn't help: for rows with few products: sorting the row was as fast or faster; this ran at 0.88-1.22x of it

### eigen-021 — Sort the touched places or scan all flags, whichever is cheaper
Lens: algorithms · Source: Eigen
Principle: The touched places come in random order. Sorting costs m log m steps for m places, a scan over all flags costs one step per possible place. Compare the two estimates and take the cheaper way.
Why it is faster: Sorting is best for very sparse results and scanning for denser ones. The difference can be large in both directions, and the decision costs a few instructions per row.
Applies elsewhere: Web / backend: Choose between an index and a full scan by the expected number of hits. • Native / systems: Choose between a bit map and a list for sets, per block. • Audio / DSP / graphics: Choose between a list of dirty tiles and a scan of all tiles. • Embedded: A scan of a bit field by words is very cheap on small cores.
Watch out: The cost factor must be measured. The flags must be set for all touched places. The rule in the example is simpler than the project's, which has a separate limit for fewer than 200 entries.
Seen in Eigen: aec3d90ca6 2014-08-29 Corrected the constant for small results in this choice; its comment derives the limit of one eleventh of the rows from the logarithm of 200 and a factor of 1.39.
Where it doesn't help: if the touched places are always sorted anyway: it stayed within 0.88-1.22x of that; the gain is only over scanning all flags each time

### eigen-022 — Order the unknowns so that elimination creates few new entries
Lens: algorithms · Source: Eigen
Principle: Eliminating an unknown links all its neighbours with each other. Handle the unknown with the fewest neighbours first, update the graph, and repeat.
Why it is faster: New entries cost memory and work in all later steps. A good order can change the cost by orders of magnitude and does not change the solution.
Applies elsewhere: Web / backend: Choose the order of joins so that intermediate results stay small. • Native / systems: Use it for constraint solving, tensor contraction and register colouring. • Audio / DSP / graphics: Eliminate points before cameras in reconstruction from images. • Embedded: Compute the order offline for a fixed structure.
Watch out: The greedy order is a heuristic and not always the best. The simple version shown is slow itself; practical ones use compressed graphs and approximate counts. Pivoting for stability limits the freedom. Keep the order when the structure repeats.
Seen in Eigen: 15e8ad686c 2010-11-04 Added a minimum-degree ordering for the sparse Cholesky decomposition. • 773804691a 2012-07-13 The sparse LU with grouped columns also starts with a permutation that reduces fill, as the message says.
Where it doesn't help: when the order is worked out anew in each call, on chains, bands and small grids: the given order ran 1.52-7.69x faster; keep the new order while the structure repeats

### eigen-023 — Shorten paths in a tree while you walk them
Lens: algorithms · Source: Eigen · Also: Go
Principle: The analysis climbs from many nodes to their current root. Store a second pointer that may skip levels. While climbing, set it on each visited node to the newest root, so that the next climb is short.
Why it is faster: Without shortcuts the same long chains are climbed again for each entry. With them the total time is almost linear in the number of entries.
Applies elsewhere: Web / backend: Resolve chains of redirects or aliases and store the final target. • Native / systems: Use it for connected components, type unification and lock hierarchies. • Audio / DSP / graphics: Label connected regions in images with merged labels. • Embedded: Works with two small index arrays.
Watch out: The shortcut array destroys the real parents, so keep both. Concurrent use needs atomic updates. The version in the example is a common form of the algorithm, not the project's text.
Seen in Eigen: a056b93114 2025-01-28 Rewrote the analysis for sparse Cholesky with a union-find structure and full path compression, and counts the entries per column without building the factor. • Also seen in Go (golang-031): d610d304f8 2016-04-27 Reorders the removal of copies in the compiler, so that a chain of copies is resolved without quadratic work; 10,000 copies go from 269 to 6.4 ms, 100,000 from 31.3 to 0.10 s.
Where it doesn't help: when the tree is a plain chain: the walk without shortcuts ran 1.11-1.43x faster

### eigen-024 — Find the affected columns first, then compute only with them
Lens: algorithms · Source: Eigen
Principle: With a sparse right side most of the solution is zero. The entries that can become non-zero are the ones reachable in the graph of the matrix. Find them with a depth-first search and process them in reverse order of completion.
Why it is faster: The simple loop looks at every column, even if only three matter. With the search, the time depends on the reached part and its arithmetic, not on the size of the matrix.
Applies elsewhere: Web / backend: Recompute only the cells or views that depend on a change. • Native / systems: Incremental builds and dirty marking in dependency graphs work this way. • Audio / DSP / graphics: Update only the scene nodes under a moved parent. • Embedded: Handle an event by touching only the tasks that it wakes.
Watch out: If most of the columns are reached, the plain loop is faster. Deep graphs need an explicit stack instead of recursion.
Seen in Eigen: 70034bc005 2026-07-07 Added this solve; the comment states a cost of the reached set plus the arithmetic, independent of the dimension. • 4f0593b27e 2026-09-03 Reads a set that is in descending order from its end instead of reversing it first.
Where it doesn't help: when most columns are reached: a pass over all columns ran 2.22-6.25x faster • for only 1,000 columns with 20 non-zero items on the right side: a pass over all columns ran 1.43x faster

### eigen-025 — Rewrite an expression into the forms that the best kernel supports
Lens: algorithms · Source: Eigen
Principle: The fast product kernel adds to or subtracts from its target. An expression such as a minus a product can be split: copy the first part to the target, then subtract the product in place.
Why it is faster: Without the split the product goes to a temporary, and a second pass combines it. With it, the copy is the only additional work.
Applies elsewhere: Web / backend: Turn "compute, then merge" into an insert-or-update that the database does natively. • Native / systems: Match patterns such as scaled addition in a formula and call the tuned routine. • Audio / DSP / graphics: Express blends in the form that the hardware blender supports. • Embedded: Fit formulas to the multiply-accumulate unit.
Watch out: The target must not be an operand of the product. If the first part is the target itself, skip the copy.
Seen in Eigen: 504a4404f1 2016-08-23 Splits differences with a product this way. The subject shows the rewriting rule; sums were handled so before.
Where it doesn't help: from about 200 rows on, if the temporary matrix is kept between calls: it gained only 1.0-1.1x

### eigen-027 — Compute just the diagonal when only the diagonal of a product is read
Lens: laziness · Source: Eigen
Principle: If the caller reads only a few entries of a large result, evaluate these entries from the formula. It needs a formula per entry and operands that are cheap to read.
Why it is faster: The diagonal of an n by n product takes n dot products and not n times n. No n by n buffer is needed.
Applies elsewhere: Web / backend: Fetch only the requested columns, and compute derived fields when they are read. • Native / systems: Return a view object from an expensive operation and let the reader decide what to evaluate. • Audio / DSP / graphics: Compute only the needed frequency bins with a Goertzel filter instead of a full transform. • Embedded: Update only the variances of an estimator when the covariances are not needed in this step.
Watch out: If many entries are read, the full product with its blocking is much faster than entry-by-entry evaluation. Operands that are themselves expressions must be evaluated first, or they are computed again for every entry.
Seen in Eigen: 9ce1212d7c 2010-02-09 First solution for the diagonal of a product, at the cost of extra copies of the operands. • 0ca67afe6a 2010-02-10 Replaced it: the diagonal of a product object returns a lazy product that computes each entry on request, without a full temporary.
Where it doesn't help: when a quarter or more of the entries is read: computing the whole product ran 1.11-2.5x faster

### eigen-028 — Postpone wide updates and refresh only the column that is needed next
Lens: laziness · Source: Eigen
Principle: The next step often needs just one up-to-date column, not the whole matrix. Record each update as a pair of vectors. Apply the recorded ones to the next column, and apply all of them to the matrix at the end of the block.
Why it is faster: The full update touches all of the memory at every step. The recorded form touches one column per step and the whole only once, with a matrix product.
Applies elsewhere: Web / backend: Keep a log of changes and apply it to a record when it is read; merge the log in the background. • Native / systems: Use it for lazy propagation in segment trees and for copy-on-write structures. • Audio / DSP / graphics: Keep a list of pending layer changes and compose them only for visible tiles. • Embedded: Log changes in RAM and rewrite the flash page once.
Watch out: Any read of the matrix must include the pending updates, also inside products. The list must stay short, because each refresh costs its length.
Seen in Eigen: 62ac66afa2 2026-04-26 Reduces symmetric matrices to tridiagonal form in panels. The comments describe the update of one column, the corrected product with the old matrix, and the deferred rank-2k update.
Where it doesn't help: for small matrices, such as 32 updates of 64 rows: applying each update at once ran 1.85-2.22x faster; gains start near 400 rows • for only 16 rows: applying each update at once ran 1.11-1.25x faster

### eigen-030 — Decide by cost whether to store an operand or compute it again
Lens: laziness · Source: Eigen
Principle: Lazy evaluation repeats the work for each read. Compare two costs: reads times the price of computing, against computing once plus writing and reading. Store the operand if that is cheaper.
Why it is faster: Cheap operands stay in the loop and need no memory. Costly ones, such as products, are computed once instead of once for each column.
Applies elsewhere: Web / backend: Materialize a subquery only if it is read more than once. • Native / systems: Use it for memoization, derived columns and views over views. • Audio / DSP / graphics: Render a layer to a texture if many frames or draws use it. • Embedded: Compare table memory with the time of recomputation.
Watch out: The operand must give the same value at each read. Wrong cost numbers lead to wrong choices, so test the typical cases.
Seen in Eigen: ee63e15e2c 2007-09-29 Matrix products are evaluated immediately from here on; the lazy form got its own name. • d1a29d6319 2008-04-03 Uses the new costs in products to decide when an operand is stored first. • 311c5b87a3 2012-04-06 Repeated expressions decide by the same rule. • bffdc491b3 2013-08-11 Corrected the cost of partial reductions. The message says that expressions which repeat them became faster.
Where it doesn't help: for a cheap operand such as one addition on 100,000 items, read 2 or 4 times: storing it in blocks of 256 was up to 1.7x faster than either choice

### eigen-031 — Update a norm by the part that was removed, and recompute when precision is lost
Lens: amortization · Source: Eigen
Principle: When one item leaves a vector, its norm changes by a known amount. Apply this correction in constant time. Track how much of the original has been cancelled, and compute the norm afresh when too few digits remain.
Why it is faster: Recomputing all norms at each step costs as much as the main work. The correction costs a few operations per column, and the check keeps the result reliable.
Applies elsewhere: Web / backend: Maintain a running total under deletions, and rebuild it now and then. • Native / systems: Use it for sliding variance, rolling hashes of floats and incremental distances. • Audio / DSP / graphics: Maintain the energy of a sliding window and refresh it at intervals. • Embedded: A sliding average with floats needs the same periodic refresh.
Watch out: Subtracting nearly equal numbers destroys the digits, so the test is not optional. The limit in the test should depend on the precision of the type.
Seen in Eigen: acce4dd050 2016-01-28 Moved the pivoted QR to a stable form of the correction with a test for recomputation. The message explains that the older formula could choose wrong pivots and report a wrong rank.
Where it doesn't help: for very small matrices, 8 columns of 8: computing the norms anew ran 2.5-3.33x faster; 8 columns of 80 gave 0.7-1.2x • for choosing pivots in a large matrix, 2,000 x 2,000: use `eigen-014` (Decide on a random projection, then work on the full data); choosing on a random sketch gave 2.3-3.6x over a full update, this 2.1-2.8x

### eigen-032 — Notice when the prepared inner block never changes and keep it
Lens: caching · Source: Eigen
Principle: Nested block loops prepare one side again for every outer step. If the inner side consists of a single block, the buffer still holds the right content. Test this before the loops and prepare it only in the first outer step.
Why it is faster: Preparing a block costs a pass over memory. In the case of a single inner block all passes but the first write what is already there. One flag computed in advance removes them.
Applies elsewhere: Web / backend: Keep a compiled filter or a sorted lookup list between batches when only the batch changes. • Native / systems: Skip a repeated upload or state setup when the bound buffer is the same as in the previous step. • Audio / DSP / graphics: Reuse the transformed impulse response for all signal blocks when it has one partition. • Embedded: Do not reload a coefficient bank into the accelerator if the last job left it there.
Watch out: The test must cover all loops that change the content of the buffer. A later change of the block sizes can break it silently.
Seen in Eigen: bcf9bb5c1f 2015-02-26 Added the flag: only the rows are blocked, the depth and the columns fit in one block, so the right side is packed in the first pass only.
Where it doesn't help: when each block already has many rows, such as 96: it gained only 1.0-1.06x; with 12 or 24 rows it gave 1.1-1.4x

### eigen-035 — Separate the analysis of the structure from the work on the values
Lens: caching · Source: Eigen · Also: .NET
Principle: Many computations depend partly on structure and partly on values. If the structure stays the same over many calls, analyse it once and reuse the plan. Offer both steps as separate functions.
Why it is faster: The analysis finds an order, sizes and dependencies, which can take a large part of the time. In simulations and Newton iterations only the values change.
Applies elsewhere: Web / backend: Compile a query or a template once and run it with many parameters. • Native / systems: Reuse plans for communication, memory layout and task graphs. • Audio / DSP / graphics: Plan a filter graph once per configuration, not per block. • Embedded: Compute schedules at start or at build time.
Watch out: The caller must know when the structure has changed; check at least the sizes. The plan may be poor if it was made without regard to the values, for example for pivoting.
Seen in Eigen: eb168ef8ed 2012-02-27 Gave the iterative solvers and preconditioners separate functions for analysis and for factorization. • 15e8ad686c 2010-11-04 Added a built-in sparse Cholesky decomposition with an ordering routine in front of it. • 70f9119a43 2026-07-06 Circulant operators keep the transform of their column for all later products. • Also seen in .NET (dotnet-078): effc9e5d92 2024-03-21 Stores the offset of each column with the metadata tables of mono. According to the message the summing loop took around 1 % of processor time in some WebAssembly start-up profiles, and the offsets need 9 bytes per table. • 3a9085e005 2020-06-05 Calls from the interpreter to compiled code keep the calling convention in a structure, so that most of the type processing at the time of the call is gone. • 46fa28fd94 2023-12-05 Computes the data for native calls ahead in the WebAssembly interpreter and avoids allocations at each call.
Where it doesn't help: when the numeric work dominates: it saved little, 1.0-1.4x; the larger gain is that a costly ordering is paid for once

### eigen-043 — End the factorization as soon as the remaining part is noise
Lens: branching-fast-paths · Source: Eigen
Principle: With full pivoting, the largest remaining entry bounds everything that is left. If it is negligible against the first pivot, the rank is known and the remaining steps can be skipped.
Why it is faster: Data of low rank finish after as many steps as their rank. The pivot search has found the largest entry already, so the test costs one comparison.
Applies elsewhere: Web / backend: Stop paging through ranked results when the best remaining score cannot matter. • Native / systems: Stop an iterative refinement or a greedy selection when the gain is under the tolerance. • Audio / DSP / graphics: Stop decoding coefficients when the rest is under the quantization step. • Embedded: Ends early on easy inputs and saves energy.
Watch out: The threshold is a decision about accuracy, so make it adjustable. The later code must fill the skipped outputs, such as permutations.
Seen in Eigen: b05c5dd1be 2009-01-26 Computes the rank during the LU decomposition and stops early. The message calls it a big optimization when the rank is low.
Where it doesn't help: when the matrix has full rank: it ties, 0.9-1.3x

### eigen-048 — Give unused cache space to more rows when the inner dimension is short
Lens: cpu-microopt · Source: Eigen
Principle: Cache blocks are sized for a long inner dimension. When it is short, the same strip fills only a corner of the cache. Compute how many tiles of the other operand fit in the room left and loop over them inside.
Why it is faster: The strip that was just loaded is reused by several tiles before the loop moves on, so it is read from the first cache and not from the second. Nothing is copied; only the loop order and one bound change.
Applies elsewhere: Web / backend: When rows are narrow, process more rows per batch so that the lookup table in cache is reused. • Native / systems: Derive batch counts from bytes, not from a fixed number of items. • Audio / DSP / graphics: With a short filter, process more channels or lines per pass over the coefficients. • Embedded: Fill the whole scratch memory with as many short lines as fit, not with one.
Watch out: The right budget depends on the machine: the project later relaxed it on x86. Guard against a zero or negative room.
Seen in Eigen: 58740ce4c6 2015-03-06 Replaced a switch between two loop orders at a depth of 48 by a computed number of rows per panel, so that a small depth still fills the 32 KB first cache. • 2517fb8d27 2026-04-18 Uses a fraction of the second cache as the budget on modern x86. A comment explains that the first-to-second-level traffic is cheap there and more passes cost loop overhead.
Where it doesn't help: for very wide products, 6,000 columns: the usual height ran 1.11-2.5x faster • from an inner dimension of 16 on: it changed nothing

### eigen-054 — Use plain narrow stores when the next instructions load the data again
Lens: cpu-microopt · Source: Eigen
Principle: A result that is reloaded immediately is served from the store queue. Some kinds of stores, masked ones above all, cannot be served from there. Write a short tail item by item in that case.
Why it is faster: A failed forward costs the time until the store has reached the cache, more than a few plain stores. The narrow stores look slower but let the following code run on.
Applies elsewhere: Web / backend: Seldom visible in managed languages, but it explains slow small struct copies in profiles. • Native / systems: Avoid writing two halves and reading the whole, for example in unions and small vectors. • Audio / DSP / graphics: Keep small matrices in registers between steps instead of passing them through memory. • Embedded: Applies to application cores with store queues; simple cores do not forward and do not need it.
Watch out: This is a property of the processor, so measure it. For large outputs the masked store remains better. The example computes the same values either way; only the timing differs.
Seen in Eigen: 303c4c54db 2026-08-19 Small fixed-size assignments write their last items as scalars. The comment says that on AVX a masked store forwards poorly to the packet loads that follow. • e3755c9c78 2026-10-04 Extended the rule to blocks bounded to a few packets, such as the column steps of a 4 by 4 Cholesky factorization. • e2e4ebc936 2026-12-18 Creates a zero in a register, because one compiler wrote it as two halves to the stack and read it back as a whole, which cannot be forwarded either.
Where it doesn't help: when one wide load reads all lanes back at once: use `simdjson-050` (Make loads match the width of the stores that fed them); plain stores tie with a masked store, 0.94-1.06x; joining the lanes in a register was 1.7-8.7x faster • when the result is not read again soon: masked, plain and joined stores tie with 512-bit vector instructions

### eigen-061 — Merge the values themselves when the question is whether any is non-zero
Lens: cpu-microopt · Source: Eigen
Principle: The OR of integers is zero only if all of them are zero. So merge the raw values and compare the merged value once, instead of comparing each and merging the results.
Why it is faster: One operation per item disappears. The comparison moves out of the loop to the exit test.
Applies elsewhere: Web / backend: Merge the error codes of a batch with OR and look at the total once. • Native / systems: Compare two buffers by merging the XOR of their words. This is also the base of constant-time comparison. • Audio / DSP / graphics: Test whether a coefficient block is all zero before an inverse transform. • Embedded: Collect status registers with OR and branch once.
Watch out: It answers only whether something is non-zero, not where or how many. Minus zero in floats has a bit set.
Seen in Eigen: f3ec3aac5b 2026-10-17 Uses it for the test for any non-zero integer, with one comparison per block. The comment explains why floats keep a comparison per packet: their merged bits can form a signaling NaN. • d2f662a804 2026-10-06 Reduces an integer vector on ARM by testing whether any bit is set, instead of a horizontal sum.
Where it doesn't help: when whole blocks are tested before each exit: it ties with one comparison for each vector, 0.86-1.24x; without an exit it gave up to 1.44x

### eigen-062 — Protect a norm from overflow with one scale per block
Lens: cpu-microopt · Source: Eigen
Principle: Squares of large or tiny numbers leave the number range. Find the largest value of a block, and if it exceeds the current scale, rescale the partial sum. Then add the squares of the scaled block.
Why it is faster: A safe formula per item is a chain of slow steps with a root in each. Here both passes over a block are plain loops that vectorize, and the block still sits in cache for the second pass.
Applies elsewhere: Web / backend: Normalize embedding vectors with unknown magnitude safely. • Native / systems: Use it for the length of long vectors and for residual norms in solvers. • Audio / DSP / graphics: Compute the level of a signal with a huge dynamic range in single precision. • Embedded: Block floating point is the same idea in fixed point: one shift per block.
Watch out: If the block maximum is subnormal, its reciprocal may overflow. Infinity and NaN need a separate test. Two passes cost more than one, so a plain sum with a range check at the end can be faster when bad values are rare.
Seen in Eigen: 32b08ac971 2009-07-17 Replaced a reduction by `hypot` with this method in blocks of 4,096 items. • 92e373e6f5 2024-08-14 Sped it up with blocks of fixed size. • f2d3ea030b 2026-09-12 Changed the scale to a power of two, so that scaling does not round.
Where it doesn't help: while the data fit the cache: use `eigen-063` (Scale by a power of two instead of by the exact maximum); finding the largest value first and scaling by a power of two is simpler and up to 1.49x faster than blocks of 256 • for a product of many factors that range from 1e-290 to 1e290: use `sleef-027` (Keep the exponent as a separate whole number during a long calculation); a check after each block fails there; keeping the exponent apart at each step gave 4.72-6.09x over logarithms

### eigen-063 — Scale by a power of two instead of by the exact maximum
Lens: cpu-microopt · Source: Eigen
Principle: To bring data near one, only the exponent matters. Use the power of two at or under the maximum. Multiplying by it or its reciprocal changes the exponent and keeps all digits.
Why it is faster: Exact scaling allows a multiplication by the reciprocal instead of a division per item. Without rounding, scaling back restores the original numbers.
Applies elsewhere: Web / backend: Normalize measurements before a sum without adding rounding noise. • Native / systems: Balance matrices and polynomials with powers of two. • Audio / DSP / graphics: Use a block exponent for spectra or HDR tiles. • Embedded: The scale is a shift count, which costs nothing in fixed point.
Watch out: The scaled maximum lies between 1 and 2 and not exactly at 1, so later limits must allow for this. Values that fall below the normal range still lose digits.
Seen in Eigen: f2d3ea030b 2026-09-12 Scales norms and singular value decompositions by powers of two. The comments treat the edges: reciprocals that overflow and processors that flush tiny numbers.
Where it doesn't help: when compared with multiplying by the reciprocal of the maximum: it is as fast, not faster; its benefit is an exact result • for lists of about 16 items: it gave 0.69-1.54x of a plain division

### eigen-064 — Multiply by a huge power of two in balanced factors
Lens: cpu-microopt · Source: Eigen · Also: SLEEF
Principle: The factor 2^e may be out of range although the product is not. Split the exponent into four parts, three of them equal. Multiply the value by one part first, and form the square of the part at the same time.
Why it is faster: Balanced factors avoid tests for overflow and subnormal results. The tree of multiplications is three steps deep instead of four and uses the same number of operations.
Applies elsewhere: Web / backend: Rarely needed directly, but useful in number parsers and decimal conversion. • Native / systems: Use it at the end of exponentials, powers and unit scaling over wide ranges. • Audio / DSP / graphics: Apply gains given as large shifts to floating-point samples. • Embedded: In fixed point, split a large shift into two shifts smaller than the word width.
Watch out: Very small results may round twice. Clamp the exponent first. In the example its limit keeps the square of the equal parts finite, because zero times infinity gives NaN. If value and result are both ordinary numbers, adding e to the exponent field is enough and saves the multiplications.
Seen in Eigen: 5226566a14 2024-04-12 Regrouped the three equal factors, so that the square is formed in parallel. • fddb6dcd3d 2026-05-10 Applied the same tree to all versions. The comment shows why the value must meet the small part first: the remainder factor can be larger than one and could overflow. • Also seen in SLEEF (sleef-028): 68f98df799 2017-03-15 Adds both short forms next to the general one with five multiplications: two factors at the end of the exponential functions, and the addition to the exponent bits in the logarithms, where the result is known to be ordinary. In double precision; single precision followed on 2017-04-22.
Where it doesn't help: for 64-bit floats with exponents up to 2044: two factors of half the exponent were faster in most cases, 1.0-2.0x against 0.9-1.6x over four multiplications • when value and result are normal numbers: use `ffmpeg-120` (Construct 2^n for integer n by writing the exponent field); adding to the exponent bits gave 1.0-51x over four multiplications, this 0.9-1.6x

### eigen-065 — Keep the lost digits of a critical product in a second variable
Lens: cpu-microopt · Source: Eigen · Also: Csound, SLEEF
Principle: A power is computed as 2 to the product of exponent and logarithm. A small error in that product becomes a large relative error of the result. A fused multiply-add gives the exact error of a product, so carry it along as a low part.
Why it is faster: A few extra operations in the critical places replace a wider number type for the whole function. The vector keeps its full number of lanes.
Applies elsewhere: Web / backend: Keep cent fractions of a running total in a second variable. • Native / systems: Use it for time stamps as a pair of coarse and fine values, and for geometric predicates. • Audio / DSP / graphics: Carry the phase of an oscillator in two parts for long runs. • Embedded: Emulate 64-bit floats with two 32-bit floats where only the latter are in hardware.
Watch out: Compilers with relaxed math options may delete the error terms. Without a fused instruction a longer splitting method is needed. The product must not overflow. A running sum can do this too: three more operations find the lost part, which corrects the next input. Quotients and roots can check their result the same way: multiply back and subtract inside one fused step.
Seen in Eigen: be0574e215 2021-02-17 New power function with pairs of numbers for the logarithm and the product. The message states 1.4 units in the last place for float and 10 times the speed of the standard function with AVX-512. • 7c67dc67ae 2022-08-17 Divides such pairs with a better method, for an 11 to 15% faster power of doubles. • 6bcd941ee3 2023-02-21 Computes the error with one fused multiply-subtract instead of a negation and an addition; the message reports about 1%. • Also seen in Csound (csound-040): f12dca19f2 2026-11-18 Used compensated sums for the sliding Fourier transform, to prevent drift. • 52488fc9e1 2026-11-26 Kept the intermediate values in registers on RISC-V with a compiler barrier for rounding; volatile variables had forced each of them through memory. • b4e5d84975 2026-12-04 Replaced software double arithmetic in several signal paths of single-precision builds, using a stored correction for smoothers. • 4ae7c8967a 2026-12-05 Kept the state of an integrator as a value and a tail. • a1fcbdd2fa 2026-12-05 Removed double precision from the run-time part of the Savitzky-Golay smoothing filter. • Also seen in SLEEF (sleef-013): 87a08c9805 2016-04-24 Present in the first public commit: products, squares, reciprocals and divisions of pairs exist in a fused version and in one with split factors, chosen by the instruction set. • 554aaf84d3 2025-04-05 Gives the SSE2 target, which has no such instruction, a version of the operation in software, so that the same formulas can be used there. • 38196d9dd6 2025-04-07 Removes the extra builds without fused multiply-add for AVX-512, ARM, SVE and other targets; the split products stay in the source for targets without it.
Where it doesn't help: without fused multiply-add: use `highway-054` (Evaluate narrow-format functions in the next wider format and round once); computing the product in 64 bits was 1.1-1.2x faster • if an error of 44-48 units instead of 2 is acceptable: dropping the lost digits was up to 1.8x faster • for exact 64-bit products in a build without the fused instruction: the library call made splitting both factors 1.64-1.92x faster

### eigen-076 — Pad small triangles with zeros so that one rectangular kernel serves all
Lens: simd · Source: Eigen
Principle: Cut a triangular operand into narrow panels. Copy the small triangle at the top of each panel into a buffer whose other half is zero, and run the ordinary rectangular kernel on it. The rest of the panel is already a rectangle.
Why it is faster: A loop with a different length for each row defeats vectorization and tiling. Multiplying a few zeros costs less than the special cases, and there is only one kernel to tune.
Applies elsewhere: Web / backend: Pad ragged rows to a common width inside a batch and use one tensor operation. • Native / systems: Round irregular regions up to whole tiles with neutral elements for the operation. • Audio / DSP / graphics: Pad a causal filter's start with zeros instead of a special loop for the first samples. • Embedded: A buffer of one tile is enough, so the cost in RAM is small.
Watch out: Zero times infinity or NaN is NaN, so the padding changes results when the other operand is not finite. The neutral element depends on the operation: for a maximum it is minus infinity, not zero.
Seen in Eigen: f95b77be62 2009-07-27 The triangular product packs a micro block while filling the opposite part with zeros, through an extra copy to a small buffer, as its comment explains. • 6efa8cd44e 2026-10-31 Walks horizontal panels instead of vertical ones. Each output panel is then updated once and not about half as many times as there are panels, with the same packed data and arithmetic.
Where it doesn't help: for triangles of 4 to 12 rows: it ran at 0.09-1.5x of a plain loop; one kernel call for each row gave 0.7-2.4x • from 60 rows on: use `openblas-004` (Start each tile where its first nonzero step begins); starting each tile at its first nonzero step, without added zeros, ran at 0.97-1.52x of this

### eigen-080 — Find the maximum with vectors and locate its position only once
Lens: simd · Source: Eigen · Also: OpenBLAS, SVT-AV1
Principle: To find the index of the largest item, compare whole vectors with the best value so far and note only which block improved it. After the loop, search that one block for the position.
Why it is faster: Updates of the index inside vectors need extra lanes and conversions. New maxima become rare after the first items, so the test is almost always false and well predicted.
Applies elsewhere: Web / backend: Find the slowest request in a log batch: compare blocks, then locate it. • Native / systems: Use it for pivot search, arg-min over costs and nearest neighbour over distances. • Audio / DSP / graphics: Find the peak of a spectrum or a correlation. • Embedded: With a DSP maximum instruction, search for the position afterwards.
Watch out: On sorted ascending input every block improves the result, so the test does not help. Ties and NaN need a clear rule; here the first of equal values wins and NaN is excluded.
Seen in Eigen: d0b490ee09 2025-06-06 Added a common search for the largest or smallest coefficient. It stores the start of the improving packet and scans this packet after the loop. • Also seen in OpenBLAS (openblas-008): f63deae9de 2017-02-07 The kernel for ThunderX2 takes the maximum of blocks of 64 floats, remembers the block of the best value and scans that block for the position. • Also seen in SVT-AV1 (svtav1-087): 63a832a920 2026-10-30 Replaces 40 scalar tests and updates by one vector minimum per block and a lookup of the first position. The message gives 0.9948 times the cycles on an Apple M1. • 4c8a11b740 2026-10-30 Registers a kernel that reduces the 8×8 results with a tree of error and index pairs and the 16×16 results with one vector minimum, and keeps the lowest index on ties.
Where it doesn't help: for values that mostly rise, so that nearly every block improves the best: use `cmsisdsp-030` (Vectorize argmax with per-lane running extrema and index vectors); a position for each lane gave 5.2-5.9x and natively 10-11x over a plain loop, this 4.2-4.8x and 6.4-7.4x

### eigen-082 — Treat arrays of booleans as byte lanes
Lens: simd · Source: Eigen
Principle: If every flag is a byte with the value 0 or 1, then logical operations on flags are bitwise operations on whole registers. Process 16 or more flags per step.
Why it is faster: The scalar loop loads, tests and stores one flag at a time, often with a branch for the short-circuit rule. The register version has no branch and handles a full vector per instruction.
Applies elsewhere: Web / backend: Combine filter results of a column scan as byte or bit masks. • Native / systems: Store masks as bytes when they are combined with byte data, and as bits when space matters. • Audio / DSP / graphics: Combine stencil or coverage masks per row. • Embedded: Combine four flags at once in a 32-bit word.
Watch out: Bytes other than 0 and 1 break the logic, so normalize data from outside. Bitwise operations evaluate both sides, so the right side must be free of side effects.
Seen in Eigen: 2f6ddaa25c 2020-04-20 Added vector types for booleans. The message reports up to 25 times the speed for boolean operations on tensors, with 2.80 µs falling to 0.11 µs for the conjunction of two 64 by 64 tensors.
Where it doesn't help: when the compiler vectorises a plain loop with & instead of &&: it gave the same speed; with 256-bit vectors even && ties • for joining several conditions with missing values: use `duckdb-101` (Use the full machine word: bit-parallel logic over 64 elements at a time); bitmaps joined a word at a time gave 29-438x over row by row, byte flags 1.1-29x

### eigen-089 — Factor a narrow panel first and update the rest once per panel
Lens: memory-layout · Source: Eigen
Principle: Many factorizations finish one column and then correct everything to the right of it. Collect a group of columns instead: factor this panel alone, then apply its whole effect to the rest as one matrix product.
Why it is faster: Column by column, the whole remaining matrix streams from memory for each column. With panels it streams once per block of columns, and the update is a matrix product, the best tuned kernel there is.
Applies elsewhere: Web / backend: Process a batch of updates against a large table in one scan instead of one scan per update. • Native / systems: Use it for elimination, shortest paths in tiles, and dynamic programming over large tables. • Audio / DSP / graphics: Solve the normal equations of large filters or bundle adjustment in panels. • Embedded: Fit the panel in fast on-chip memory and stream the rest by DMA.
Watch out: Small problems are faster without blocks, so keep a plain loop for them. Pivoting needs the panel's columns up to date before each choice.
Seen in Eigen: 4bec101470 2009-08-04 Added a recursive blocked LU over an unblocked one; the message says high speedup. • 84f74213a0 2026-10-23 Blocks the pivoted LDLT factorization from about three panel widths on. Its comment derives the panel width from the two rates of work. • bc99fddc61 2026-10-04 Keeps the plain Cholesky loop up to 48 columns. The comment explains that it strides through memory along rows, so larger sizes use blocks of at least 16 columns.
Where it doesn't help: for up to 200 rows: it only ties with row-by-row products; with 12 rows those ran 1.25x faster • from 32 rows on: use `openblas-005` (Split a factorization in halves until the leaf is tiny); splitting in halves down to 8 rows ran 1.01-1.45x faster than panels of 48

### eigen-094 — Store neighbouring columns with equal structure as one dense block
Lens: memory-layout · Source: Eigen
Principle: Factors of sparse matrices often have runs of columns with the same rows. Store the list of rows once and the values as a dense block. Compute with dense kernels and use the list only to gather or scatter.
Why it is faster: Indirect access per value prevents vector code and doubles the memory traffic. Inside the block there are no indices, so the dense kernels apply.
Applies elsewhere: Web / backend: Store rows with the same set of fields as one table with a header. • Native / systems: Group graph nodes with equal neighbour lists. • Audio / DSP / graphics: Store skinning weights in groups with the same bones. • Embedded: One index list for several channels saves RAM.
Watch out: Groups of one or two columns have more overhead than gain, so handle them separately. Merging nearly equal columns adds zeros but makes larger blocks.
Seen in Eigen: 773804691a 2012-07-13 First working sparse LU with such groups of columns, as the message says. • fea4220f37 2012-10-30 Added a special product kernel for the blocks and pads their columns, so that all of them are aligned. • 8f6d5eacb4 2012-07-29 Added a direct version for updates from a single column, the smallest case.
Where it doesn't help: when groups have only one or two equal columns: it ran at 0.66-1.04x of the plain sparse product

### eigen-095 — Trade memory for a simpler access pattern in a loop that runs often
Lens: memory-layout · Source: Eigen
Principle: Storing half of a symmetric matrix saves memory, but each entry then also writes to a distant place. If the product runs many times, store both halves by rows. Each row then produces only its own result.
Why it is faster: Scattered writes prevent vector code and simple threading, and they cause extra cache misses. The full form reads twice as many entries, but as a clean stream.
Applies elsewhere: Web / backend: Store a relation in both directions if both are read often. • Native / systems: Keep forward and backward adjacency of a graph. • Audio / DSP / graphics: Store precomputed mirrored coefficients if memory allows. • Embedded: Often not affordable in RAM; decide by the number of repetitions.
Watch out: Both halves must be changed together. If memory bandwidth is the limit, half storage can win on a single core.
Seen in Eigen: 7f824dd613 2015-06-25 The conjugate gradient solver treats a complete symmetric matrix stored by columns as one stored by rows, to use the faster product. • 53b930887d 2015-06-26 Runs the row product in several threads; the message reports a significant speedup of the solver.
Where it doesn't help: with one thread: use `eigen-003` (Use each stored entry of a symmetric matrix for two results at once); using each stored entry for both halves was up to 2.5x faster from 100 rows on; the gain here needs threads • when packing matrices from 512 rows on: mirroring the stored half during the packing was faster

### eigen-098 — Keep a gap at the end of each row of a packed table
Lens: allocation · Source: Eigen
Principle: In a fully packed table, one insertion shifts everything behind it. Give each row some spare room and store how much is used. Insertions then fill the gap, and only a full row forces a move.
Why it is faster: The cost of a move is spread over many insertions. Reading stays nearly as fast, because each row is still contiguous.
Applies elsewhere: Web / backend: Leave free space in pages or segments of a log-structured index. • Native / systems: Use it for adjacency lists that grow and for gap buffers in editors. • Audio / DSP / graphics: Give each tile or voice a reserve in a shared pool. • Embedded: Fixed reserves per queue avoid dynamic memory.
Watch out: Readers must use the count of used items and not the next start. Pack the table when the insertions are done. The example shows only appending in order.
Seen in Eigen: 7706bafcfd 2011-09-08 Added room per inner vector and a separate count of used entries to the main sparse matrix class. • 178858f1bd 2009-01-19 Added a separate matrix class with one growing vector per row or column, made for fast assembly as the message says.
Where it doesn't help: from 20,000 rows on: a list for each row ran 1.49-6.67x faster, unless rows start with room for twice the average • when all items are known beforehand: use `meshopt-078` (Build item lists per key with counting, a prefix sum and a single offsets array); counting them first was fastest everywhere, 1.6-12x over a list for each row

### eigen-114 — Prepare common data in parts and start with your own part
Lens: concurrency · Source: Eigen · Also: OpenBLAS
Principle: If all threads need the same prepared data, let each prepare one part in a shared buffer. Each thread then begins with its own part and takes the parts of the others in turn.
Why it is faster: The preparation is done once instead of once per thread. By the time a thread needs the parts of others, they are usually ready, so little time is lost waiting.
Applies elsewhere: Web / backend: Let workers build parts of a common index and publish them. • Native / systems: Use it for the build side of a parallel hash join. • Audio / DSP / graphics: Threads decode different tiles that all of them read later. • Embedded: Two cores can each prepare half of a table.
Watch out: Publish each part with release and read the flag with acquire order. The buffer may be reused only after all threads have finished with it. With one flag per owner and reader, which the reader clears, a buffer can be used again without a meeting of all threads.
Seen in Eigen: 6924bf2e99 2010-02-26 Restructures the parallel matrix product around one shared packed block to which each thread contributes. A sketch that is still disabled in this commit starts with the thread's own part and then goes on to the others. • 97605c7b27 2016-05-13 The later tensor version weighs packing in parallel against packing in sequence, and its comments discuss parallelism and locality. • Also seen in OpenBLAS (openblas-068): 342bbc3871 2011-01-24 Present at the start: each thread packs its share of the second operand and puts the address in one flag per reader, spaced by a cache line; readers spin on the flag and clear it after the last use. • 97ce6bbce2 2020-02-29 Puts the memory barriers in the right places: after the wait loops, before a buffer is published and before a flag is cleared. • Also seen in OpenBLAS (openblas-069): 342bbc3871 2011-01-24 Present at the start: after packing its own part, a thread goes through the parts of the others beginning with its neighbour and wraps round at the last one.
Where it doesn't help: for small shared data or many rows for each thread: it gave only 0.77-1.9x over each thread preparing everything

### eigen-116 — Keep data per thread in a small insert-only hash table
Lens: concurrency · Source: Eigen · Also: SLEEF
Principle: Use the thread's identity as the key in a table with more slots than threads. A thread looks for its own key, and inserts it with one atomic operation if it is missing. Entries are never removed.
Why it is faster: Only the thread itself ever inserts its key, so a missing key cannot appear at the same moment. Lookups need no lock and mostly hit at the first slot.
Applies elsewhere: Web / backend: Useful in runtimes where a request has an identity but no storage. • Native / systems: Keep statistics or scratch buffers per object and per thread. • Audio / DSP / graphics: Give each render worker its own command buffer per frame. • Embedded: Index by core or task number if these are small.
Watch out: The identity of a finished thread may be given to a new one, as the project's comment warns. Provide a path for a full table. Kept inside the object that uses them, the buffers are freed together with it, unlike thread-local variables.
Seen in Eigen: e3dec4dcc1 2019-09-09 Added such a container that does not need thread-local storage of the system. The comments give the argument for the simple insertion and use a lock only when the table is full. • Also seen in SLEEF (sleef-040): 0c063a8f0e 2025-10-04 Replaces buffers allocated in advance for a fixed number of threads by a map with thread identifiers, filled on demand under a mutex, so that one plan can be used from several threads at once.
Where it doesn't help: when tasks run in a pool that knows its workers: use `highway-105` (Pass the worker index as an argument rather than reading thread-local storage); passing on the number of the worker was mostly 1-3x faster still, and so was a thread-local variable

### eigen-119 — Split work by items and not by rows
Lens: scheduling · Source: Eigen · Also: OpenBLAS
Principle: Rows can have very different lengths. The array of row starts is already a running total of the work. Search in it for equal shares and cut the rows there.
Why it is faster: The slowest thread decides the total time. A binary search per thread gives nearly equal shares at no extra memory.
Applies elsewhere: Web / backend: Split a large export by bytes and not by the number of customers. • Native / systems: Split a graph by edges or a join by the size of its key groups. • Audio / DSP / graphics: Split image rows by the number of coded bits. • Embedded: Divide jobs between two cores by measured cost.
Watch out: One huge row cannot be cut this way. Rows may also cost something themselves, so add a constant per row if many are empty. If the rows grow evenly, as in a triangle, a square root gives the borders without a table of row starts.
Seen in Eigen: 76beb092c5 2026-06-06 Threads get parts with about equal numbers of entries for row and column storage. The comments call it a balanced partition by entries that uses the array of starts. • 53b930887d 2015-06-26 The step before it: equal numbers of rows per thread, only above 20,000 entries, a limit that the comment says was found on Poisson problems. • Also seen in OpenBLAS (openblas-079): 342bbc3871 2011-01-24 Present at the start: the splitters for symmetric updates and symmetric matrix-vector products compute the width of each range with a square root and round it to the kernel width. • 7e876d53bd 2026-09-25 The driver for products that write one triangle uses column ranges of equal area.
Where it doesn't help: when all rows have the same length: it ties with equal numbers of rows • when rows grow evenly, as in a triangle: borders from a square root need no table of row starts and ran at 0.92-1.15x of it

### eigen-122 — Distribute the remainder instead of leaving it to the last thread
Lens: scheduling · Source: Eigen · Also: Mesa
Principle: If the items do not divide evenly, give one extra unit to each of the first parts. Cut in units that suit the kernel.
Why it is faster: All threads wait for the slowest. The simple rule can load the last thread with nearly twice the usual share when parts are small.
Applies elsewhere: Web / backend: Split a list of users evenly over workers. • Native / systems: Use it for static schedules, radix sort chunks and shards. • Audio / DSP / graphics: Divide image rows between threads. • Embedded: Split a job between two cores without a queue.
Watch out: Even counts help only if the items cost about the same. If other code relies on the borders, compute them with the same function everywhere.
Seen in Eigen: 92b359b678 2026-08-24 Splits matrix products this way with small units. The comment reports a loss of 3.5 to 4.5% at high thread counts for units as wide as the kernel's panel. • Also seen in Mesa (mesa-136): 9392bd89e9 2021-10-06 The compute thread pool of llvmpipe changes to this scheme. The message says the remainder could hold up one thread and that the ncnn benchmarks returned to their former level.
Where it doesn't help: from about 2,000 items on: it made no difference, 0.96-1.08x • when items differ widely in cost: use `highway-100` (Give each worker its own task range and let idle workers claim from the others); own ranges with stealing in chunks of 256 ran at 0.9-5.94x of one even share for each thread • when rows differ much in length: use `eigen-119` (Split work by items and not by rows); cutting by running totals gave 6.4-7.4x over equal numbers of rows

### eigen-123 — Count matching lanes with a mask and a population count
Lens: compression · Source: Eigen
Principle: Compare all lanes at once, move one bit per lane to an integer, and count its bits. For floats stored in 16 bits, adding a value to itself drops the sign bit, so both zeros are recognized by an integer comparison.
Why it is faster: Compare, move and count are three cheap instructions per vector. The alternative is to widen each half, compare twice and add up lanes.
Applies elsewhere: Web / backend: Count matching rows of a column block for a filter before allocating the output. • Native / systems: Use the same mask to iterate over matches by clearing the lowest bit. • Audio / DSP / graphics: Count clipped samples or covered pixels per block. • Embedded: Works on packed bytes in a 32-bit word with a count instruction or a small table.
Watch out: Byte masks give several bits per wider lane, so divide the count. In formats with other NaN rules check which values count as non-zero.
Seen in Eigen: 7096130abb 2026-12-21 Counts non-zero lanes with a comparison, a mask and a population count. The comment gives the trick with `a + a` for 16-bit formats.
Where it doesn't help: when the compiler can vectorise a plain loop with the same whole-number test: that loop was up to 2.3x faster • without 256-bit vectors: use `highway-073` (Count matches in narrow lanes and widen only just before they can overflow); counting lanes in place gave 9-37x over widening, this 3.6-13x

### eigen-125 — Compare packed floats through their bit patterns
Lens: compression · Source: Eigen · Also: SLEEF
Principle: Floats are stored as sign and magnitude, and larger magnitudes have larger bit patterns. Turn the pattern into a signed integer and compare integers. Test separately that neither value is NaN.
Why it is faster: Hardware without arithmetic for 16-bit floats must widen both operands, compare and narrow the result. Integer comparison works on the original lanes and handles twice as many per vector.
Applies elsewhere: Web / backend: Sort float keys by a byte-comparable form in an index. • Native / systems: Radix-sort floats after the same transformation. • Audio / DSP / graphics: Compare depth values or half-float pixels without decoding. • Embedded: Compare soft floats without calling the emulation library.
Watch out: Both zeros must compare equal, which the negation handles. Every comparison with NaN must be false. Order all kinds of NaN separately if a total order is wanted. This also serves 128-bit floats that the hardware cannot compare; for sorting, make the keys once.
Seen in Eigen: bcce88c99e 2025-06-17 Compares half floats as integers instead of converting them. The comment gives the conversion from sign and magnitude and the combined NaN test by a maximum. • 4593434cfb 2026-12-22 Extended it to both 16-bit formats on AVX and AVX-512. • Also seen in SLEEF (sleef-030): 7784b689d7 2019-03-04 Introduces this conversion for quadruple numbers: negative values are inverted except for the sign, one is added across both 64-bit halves, and all comparison functions then compare the halves as integers. Nan is tested separately.
Where it doesn't help: for 16-bit floats on a processor with the F16C instruction: use `ffmpeg-296` (Use a compiler-native type only when the target executes it in hardware); widening to 32 bits gave 3.7-8.0x, this 3.0-6.4x • for testing that six floats are all finite: use `snes9x-006` (Use non-short-circuit boolean operators on cheap conditions); joining six plain tests without a jump was up to 5x faster • for searching among 128-bit floats: it tied with comparing by cases of the signs, 0.93-1.01x
