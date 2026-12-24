# webgl-noise — technique cards (13)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### wgn-NNN " wgn.md

### wgn-001 — Hash integer lattice points with a permutation polynomial instead of a lookup table
Lens: algorithms · Source: webgl-noise
Principle: A quadratic (a*x + b)*x modulo a suitable m visits every residue once, so it acts as a shuffled table that needs no storage. Nest it once per coordinate to hash a point of any dimension. It suits code where memory reads are dear and only a short period and moderate randomness are needed.
Why it is faster: Each hash becomes a few multiplications and one modulo, which run in every parallel lane without texture or array reads and without uploading a table. The cost is a short period (289 here) and weaker randomness than a good mixing hash.
Applies elsewhere: Web / backend: Deterministic per-key jitter or shard shuffles in small scripts without shipping a table. • Native / systems: SIMD kernels, where gathering from a table costs more than two multiplications per lane. • Audio / DSP / graphics: Procedural textures, dithering and grain in shaders that have no spare texture binding. • Embedded: Parts with little RAM or slow flash can compute the shuffle instead of storing 256 or 512 bytes.
Watch out: The polynomial must really be a permutation for the chosen modulus, and the largest intermediate value must stay exact in the number format. Inspect the output visually: the project later changed the constant b from 1 to 10 because it gave much better randomness.
Seen in webgl-noise: 126ff00 2011-02-23 Imported array-free and texture-free 2D, 3D and 4D simplex noise, all hashed with (34x + 1)x mod 289. • d448a18 2011-04-01 Classic gradient noise in 2D and 3D added on the same hash, so neither family needs a table. • c2e657b 2011-04-03 The README text rewritten here says the functions are self contained and that their performance scales well with massive parallelism.

### wgn-002 — Search fewer neighbour cells and limit the jitter so errors become rare
Lens: algorithms · Source: webgl-noise
Principle: Nearest-point searches on a jittered grid normally visit a full 3x3 or 3x3x3 block. If only the closest point matters and occasional errors are acceptable, visit just the 2x2 or 2x2x2 cells nearest to the query and reduce the jitter to keep points near their cell centres.
Why it is faster: In 2D it is 4 candidates instead of 9, in 3D 8 instead of 27, and 4 candidates fit exactly in one 4-lane vector. The price is visible artefacts and an unreliable second-nearest distance.
Applies elsewhere: Web / backend: Approximate nearest-marker lookup while a map is being dragged, exact lookup when it stops. • Native / systems: Coarse broad-phase queries on uniform grids where a rare miss only lowers quality. • Audio / DSP / graphics: Stone, water and cell patterns at small screen size or at high octaves. • Embedded: Nearest-landmark checks with a hard time limit.
Watch out: Do not use it where a wrong neighbour is a correctness bug. Keep the exact version available and compare images at the chosen jitter.
Seen in webgl-noise: 49c55dc 2016-05-10 Uploaded both variants. The source comments say the 2x2 window speeds things up at the expense of strong pattern artefacts, that the second distance is often wrong, and that jitter 1.0 makes the first wrong more often.

### wgn-003 — Return the analytic derivative with the value instead of sampling again
Lens: algorithms · Source: webgl-noise
Principle: If a function is a sum of polynomial weights times linear terms, its gradient uses the same weights, offsets and directions. Compute both in one pass and offer a value-only variant for callers that do not need it.
Why it is faster: Finite differences need two to four further full evaluations, each repeating the hash and corner setup. The analytic form adds some multiplications on intermediates that already exist, and it has no step-size error.
Applies elsewhere: Web / backend: Slope shading of procedural terrain in map viewers. • Native / systems: Optimisers and solvers: return value and gradient together so shared terms are not recomputed. • Audio / DSP / graphics: Bump mapping, flow noise, and signed distance fields that need normals. • Embedded: Kalman or calibration code evaluating a model and its Jacobian.
Watch out: Any later warp, clamp or remap needs the chain rule applied to the returned gradient. Check it against finite differences in a test.
Seen in webgl-noise: 4e6d073 2015-01-04 Added a 3D simplex variant that also outputs the gradient. • 2805c00 2016-05-10 Added tiling 2D simplex noise with analytic derivatives, with separate variants whose documentation says skipping the partial derivatives makes them faster.

### wgn-004 — Rank a few values by counting pairwise comparisons instead of sorting them
Lens: branching-fast-paths · Source: webgl-noise · Also: FastNoiseLite
Principle: For a handful of items, item k's rank is the number of others it exceeds. Compute each pair's comparison as 0 or 1, add it to one item and its complement to the other. No data moves and no branch is taken.
Why it is faster: Sorting plus searching for each original position is a chain of dependent min/max steps and equality tests. The comparisons here are independent of each other and fit in one or two vector operations.
Applies elsewhere: Web / backend: Choosing the top one or two of a few scores in a hot scoring function. • Native / systems: SIMD ranking of small groups, for example channel order in colour conversion. • Audio / DSP / graphics: Simplex traversal, tetrahedral colour-table interpolation and median-like selection. • Embedded: Constant-time ordering where execution must not depend on the data.
Watch out: The number of comparisons grows quadratically, so use it only for about four items. Ties must be resolved the same way for both sides of a pair, which using the complement guarantees.
Seen in webgl-noise: 8849f11 2011-03-25 Added contributed rank sorting for the 4D simplex traversal order, disabled at first because of wrong output on one vendor's hardware. • 2acfd12 2011-03-25 Fixed that problem and put the ranking behind the benchmark's build switch. • Also seen in FastNoiseLite (fnl-007): fb17200 2018-03-05 Added a ranked version of 4D simplex noise as a test; the commit says it "appears to be faster than the lookup table". • 500daa9 2018-03-05 Replaced the table and removed it; the message reports "roughly 3000 microsecond speed up per value in testing".

### wgn-005 — Get the opposite mask and the sign from values already computed
Lens: branching-fast-paths · Source: webgl-noise
Principle: Two complementary conditions need one comparison: the other mask is one minus the first. For numbers known to lie in [-1, 1), floor(x) is -1 for negatives and 0 otherwise, so 2*floor(x)+1 is the sign without a comparison or a select.
Why it is faster: It removes comparisons and boolean-to-number conversions, which some targets expand into selects, and leaves plain arithmetic that vectorises.
Applies elsewhere: Web / backend: Building include and exclude masks over typed arrays in a single pass. • Native / systems: Partition steps that need both the "goes left" and "goes right" masks. • Audio / DSP / graphics: Quadrant or face selection in cube mapping and noise. • Embedded: Branch-free sign logic in motor control with normalised inputs.
Watch out: The complement treats not-a-number inputs differently from a second comparison. The floor trick gives wrong values at exactly 1.0 or beyond. This is a shader idiom: on a CPU it was never faster in our benchmark.
Seen in webgl-noise: 171b666 2011-03-20 "Small good optimizations in 2D & 3D": complement masks and floor-based signs replaced paired comparisons. • fa6321b 2011-03-26 In a commit described as cleanup and slight speedup, the product of two 0/1 masks became a minimum, matching the maximum used for the other corner.

### wgn-006 — Find the two smallest values with lane-wise min and max instead of a sort
Lens: branching-fast-paths · Source: webgl-noise
Principle: To extract the smallest and second-smallest of several vectors, take lane-wise minima and maxima to discard values that cannot be either, then finish with a few swaps within the last vector. Keep the losers of each step until they are ruled out as runner-up.
Why it is faster: Each min or max removes several candidates in one instruction without data-dependent branches. A full ordering is never computed.
Applies elsewhere: Web / backend: Best and runner-up scores over typed arrays in WebAssembly SIMD. • Native / systems: Margin computation in classifiers and ratio tests in feature matching. • Audio / DSP / graphics: Cell borders from the difference between nearest and second-nearest distance. • Embedded: Fixed-time selection of the two strongest channels.
Watch out: Discarding a candidate too early only shows up as a wrong second value. Test with random permutations of distinct numbers and with ties.
Seen in webgl-noise: 49c55dc 2016-05-10 The 3x3 and 2x2 cellular functions select the two nearest squared distances this way, with comments tracking which vector may still hold a candidate.

### wgn-007 — Replace modulo by a constant with a reciprocal multiply, a floor and a subtraction
Lens: cpu-microopt · Source: webgl-noise · Also: .NET, NumPy
Principle: For a fixed divisor m, x mod m equals x - floor(x * (1/m)) * m. Store 1/m as a constant so that no division remains. It needs a number format precise enough for the quotient to floor correctly.
Why it is faster: A general modulo contains a division, which is slower than a multiplication on most hardware and is not always simplified by the compiler. The rewrite has two multiplications, a floor and a subtraction, all of which run per lane.
Applies elsewhere: Web / backend: Hot numeric loops in JavaScript that wrap indices or angles by a constant. • Native / systems: Vector code, where hardware offers packed multiply and floor but no packed modulo. • Audio / DSP / graphics: Phase wrapping in oscillators and tiling of texture coordinates. • Embedded: Cores with hardware multiply but software division.
Watch out: Rounding of the reciprocal can make an exact multiple of m return m or a tiny negative value instead of 0. Test every multiple of m in the input range on the lowest precision you support. When the quotient is needed as well, x - q * b gives the remainder without another division, a merge many compilers do themselves. If only the question matters whether the division was exact, compare the product with the dividend.
Seen in webgl-noise: 7acfc61 2011-08-13 "Hand optimized the mod() operations for additional speedup": the built-in modulo in the 2D, 3D and 4D simplex functions became an explicit reciprocal form. • e29258a 2011-08-03 Divisions by 41, 7 and 6 in the classic noise functions became multiplications by constant reciprocals. • 49c55dc 2016-05-10 The cellular noise files use the same form for modulo 7 as well as modulo 289. • Also seen in .NET (dotnet-121): 00b9c8d7ba 2016-11-15 Changed the quotient-and-remainder helper to this form, with a comment to return to the plain operators once the compiler merges them. • 5892ef2a55 2022-10-11 Used the merged form with a divisor of 100 in number formatting. • Also seen in NumPy (numpy-052): 90e6cf529e 2020-11-11 The rounding step of floor division by one repeated divisor multiplied the quotient back instead of taking a remainder. The condition on the signs was changed again within two weeks.

### wgn-008 — Reduce the input range once at the entrance and drop the guards inside the hot helper
Lens: cpu-microopt · Source: webgl-noise
Principle: When a helper is called several times in a chain, establish its precondition a single time before the chain and prove that each step preserves it. The repeated wraps and roundings inside can then go. It needs a bound on every intermediate value.
Why it is faster: The chain runs once per dimension and per corner, so each guard inside is multiplied by the number of calls. Moving the wrap outward leaves one wrap per coordinate, and exact integer inputs make the extra floor redundant.
Applies elsewhere: Web / backend: Validate and normalise a request once at the edge instead of in each inner function. • Native / systems: Mask an index once before a chain of table steps, or canonicalise a big-number limb once per round. • Audio / DSP / graphics: Wrap a phase or tile coordinate once per sample before a cascade of lookups. • Embedded: Saturate a sensor reading at acquisition, so the filter chain can use plain arithmetic.
Watch out: The bound must hold for the sums between calls too, not just for the first input. Keep the guard in debug builds as an assertion.
Seen in webgl-noise: ef0b586 2011-04-07 Removed the floor from the permutation in all six noise functions, and in 3D and 4D classic noise moved the input wrap from inside the permutation to one wrap of each lattice coordinate.

### wgn-009 — Compute directions from the hash by folding a grid onto a simple solid, not from a table
Lens: cpu-microopt · Source: webgl-noise
Principle: To pick one of many well-spread directions, read the hash as grid coordinates on a line, square or cube, and fold that grid onto a diamond, octahedron or its higher analogue. Folding needs only absolute values, comparisons and additions.
Why it is faster: The direction is derived with cheap lane-parallel arithmetic, so there is no table read and no sine or cosine. The vectors are not unit length, which leaves a small correction for later.
Applies elsewhere: Web / backend: Placing procedural avatars or scatter points without a trigonometric call per item. • Native / systems: Octahedral encoding of normals and directions in compact vertex or probe formats. • Audio / DSP / graphics: Gradient noise, random hemisphere directions and cheap panning laws. • Embedded: Microcontrollers without a floating point trigonometry unit.
Watch out: Directions are not perfectly even, so check for visible bias along the axes. Choose grid sizes whose product is close to a multiple of the hash range, or some directions appear more often. On a CPU a gradient table was 4 to 5 times faster in our benchmark, so use this where table reads are expensive or impossible.
Seen in webgl-noise: 126ff00 2011-02-23 Gradients are points on a line, square or cube mapped to a diamond, an octahedron and a 4D cross polytope. A sine and cosine version exists behind a switch. • 06f51bb 2011-03-24 "Slight optimization": the fold in 2D was reduced from a sign, a floor and a multiply-add to one rounding and one subtraction.

### wgn-010 — Use a first-order fit of the inverse square root when the length range is known
Lens: cpu-microopt · Source: webgl-noise · Also: Bevy
Principle: If the squared length of a vector is known to lie in a narrow band, 1/sqrt(r) can be replaced with a straight line c0 - c1*r fitted there. It is only for places where a small length error is acceptable.
Why it is faster: One multiplication and one subtraction replace a square root and a division, and several lengths can be processed in one vector operation.
Applies elsewhere: Web / backend: Renormalising nearly-unit vectors in animation or physics running in a browser. • Native / systems: Keeping quaternions and rotation matrices normalised after small incremental updates. • Audio / DSP / graphics: Correcting interpolated normals, or the slow amplitude drift of a rotating-phasor oscillator. • Embedded: Attitude filters that renormalise at every step on a core without a square root.
Watch out: The error grows quickly outside the fitted band. Derive the coefficients from the real minimum and maximum of r, and confirm that no input can leave them. For a vector that has only drifted from length 1, 0.5 * (3 - r) is such a line and squares the small error.
Seen in webgl-noise: 126ff00 2011-02-23 Introduced the linear fit for gradient normalisation. • 7acfc61 2011-08-13 The inlined 2D form is documented in the source as an approximation of multiplying by the exact inverse square root. • Also seen in Bevy (bevy-068): 420f7f72dc 2024-07-22 Adds this to the direction and 2D rotation types, with a test that applies 50 slightly wrong rotations.

### wgn-011 — Apply a scale factor to the scalar result instead of to every vector component
Lens: cpu-microopt · Source: webgl-noise · Also: Eigen
Principle: Dot products are linear, so dot(s*g, d) equals s*dot(g, d). If a vector is only scaled in order to be dotted, postpone the scale until after the dot product, or fold it into another scalar weight that is applied anyway.
Why it is faster: Scaling a k-component vector takes k multiplications and scaling the result takes one. If a weight is already multiplied in later, the scale can join it.
Applies elsewhere: Web / backend: Cosine similarity: keep raw vectors and divide the final dot product by stored norms. • Native / systems: Matrix-vector products with a common row scale, and lighting sums with an intensity factor. • Audio / DSP / graphics: Filter gain applied once to the output instead of to every coefficient or tap. • Embedded: Fixed-point filters gain precision as well, since rounding by the scale happens once.
Watch out: Keep factor and vector paired when factors are computed in a different lane order from the results: the 2D function lists its corners in one order for the norms and in another for the products. In low precision, check that the unscaled dot product cannot overflow. Pass the product of both factors and the sign flags to the kernel; make no scaled copies.
Seen in webgl-noise: dcedd50 2011-03-21 2D simplex noise folded the normalisation into the falloff weight, so gradients are no longer scaled one at a time. • 11e46d7 2024-11-07 4D classic noise: "eliminated 48 unnecessary multiplications", which the commit calls "quite the speedup". • c50cf96 2024-11-07 The same change in 3D classic noise removed 16 multiplications. • 733691a 2024-11-07 The same change in 2D classic noise removed 4 multiplications. • Also seen in Eigen (eigen-059): 92a35c93b2 2009-07-07 Extended the products to add a scaled product of two matrices, with conjugation as a compile-time flag of the kernel. • 13b2dafb50 2009-07-07 The product recognizes conjugated operands. The message reports about 3 times the speed for a complex adjoint times a matrix. • afbd73b5cd 2009-08-11 A scalar times a product becomes a scaled product object, so that the factor reaches the kernel.

### wgn-012 — Write derived constants as literals when the compiler may not fold them
Lens: compiler-build · Source: webgl-noise
Principle: Expressions such as -1 + 2*C or 1/41 inside a hot function are free only if the compiler folds them. For code compiled by many unknown compilers, store the derived values as literals, packed in one constant vector and selected by lane.
Why it is faster: It ensures the arithmetic is gone in every implementation, and one packed vector takes a single constant slot. The formula stays in a comment.
Applies elsewhere: Web / backend: Shaders and scripts shipped as source to unknown browsers and drivers. • Native / systems: Header-only libraries that must be fast in low-optimisation builds as well. • Audio / DSP / graphics: Filter coefficients that depend only on fixed design parameters. • Embedded: Avoiding run-time software floating point on weak toolchains.
Watch out: A mistyped digit is hard to notice. Note the formula next to the literal and verify the value in a unit test.
Seen in webgl-noise: df3050b 2011-04-09 Introduced two extra constants in 2D simplex noise in order "to not depend on constant folding", also turning a division by 41 into a multiplication.

### wgn-013 — Evaluate all neighbours of a sample together, one neighbour per vector lane
Lens: simd · Source: webgl-noise
Principle: When a sample combines a fixed handful of neighbours through identical arithmetic, put neighbour k in lane k and run the arithmetic once. Offsets between neighbours become constant or masked vectors. The neighbour count should fit the vector width.
Why it is faster: Three or four scalar evaluations become one vector evaluation, and partial results that depend on only some coordinates are shared. In a cube, the hash of x and y serves both z layers.
Applies elsewhere: Web / backend: WebGL or WebGPU fragment code, and WebAssembly SIMD for map or terrain tiles. • Native / systems: Trilinear interpolation, collision checks against a fixed neighbour set and small convolution stencils. • Audio / DSP / graphics: Noise, texture filtering and wavetable interpolation across four taps. • Embedded: DSP instructions that process two 16-bit values fit pairs of neighbours.
Watch out: Horizontal sums and lane rearrangements can eat the gain. Hardware that runs scalar lanes internally only profits from the shared subexpressions, not from the packing.
Seen in webgl-noise: 126ff00 2011-02-23 The first import already hashes the three or four outer corners of a simplex in one vector expression. • d448a18 2011-04-01 Classic 3D noise computes the x/y hash once as a 4-vector and extends it to both z layers. • 171b666 2011-03-20 Two corner offsets of 2D noise were packed into one 4-vector, so the subtraction is done once.
