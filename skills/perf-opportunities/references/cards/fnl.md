# FastNoiseLite — technique cards (9)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### fnl-NNN " fnl.md

### fnl-001 — Replace chained random-table reads by one multiply-and-mix hash
Lens: algorithms · Source: FastNoiseLite
Principle: A seeded hash of integer coordinates can come from combining pre-multiplied coordinates and applying a multiplication, rather than from nested reads of a shuffled byte table. It fits when only a well-mixed number is required, not a specific sequence.
Why it is faster: Nested table reads depend on each other, so their latencies add up once per dimension, and each seed needs its own table. Xor and multiply have a short dependency chain and no memory footprint.
Applies elsewhere: Web / backend: Deterministic pseudo-random values per tile or per user without storing state. • Native / systems: Procedural world generation across threads, with nothing to share but the seed. • Audio / DSP / graphics: Noise and grain in shaders and synthesis. • Embedded: Saves the 256 to 512 bytes of RAM a shuffled table would need.
Watch out: Weak hashes show up as visible lines or repeated patterns, so test the low bits as well as the high ones. If nearby table reads all hit the first-level cache the table may be as fast; measure.
Seen in FastNoiseLite: 4d36f87 2017-02-03 "Faster and improved value hashes": the value hash went from a shift, two added constants, masking and an offset to a cubed xor of multiplied coordinates. • f4499ab 2020-07-22 The rewritten C# library hashes with pre-multiplied coordinates and a seed, without a table built per seed. • 82da829 2020-07-28 One shared hash function now serves both value and gradient lookups: xor the coordinates, then one multiplication.

### fnl-004 — Apply linear coordinate transforms once, before the loop that rescales the input
Lens: amortization · Source: FastNoiseLite
Principle: A skew or rotation is linear, so transforming and then scaling equals scaling and then transforming. If a loop evaluates the same function at scaled versions of one point, transform the point once outside.
Why it is faster: With n octaves, n transforms become one. Each octave starts from coordinates already in the lattice's own space.
Applies elsewhere: Web / backend: Project a coordinate once, then derive all zoom levels by scaling. • Native / systems: Multi-resolution searches that start from a transformed query. • Audio / DSP / graphics: Fractal noise, triplanar mapping and mip selection. • Embedded: Rotate a sensor vector once before several scaled comparisons.
Watch out: A translation or per-octave offset does not commute with scaling, so transform that offset too. The inner function now expects transformed input; make that clear in its name. Measured for this catalogue on a Ryzen 9 7900X: 1.07-1.12x for simplex noise in two dimensions with 3 to 8 octaves, 1.03-1.06x for turned gradient noise in three, nothing with one octave.
Seen in FastNoiseLite: f236e91 2020-08-05 "Fractal OpenSimplex2 optimize": skew and rotation moved out of the single-octave functions into one coordinate transform that runs before the fractal loop.

### fnl-005 — Branch once on the region and evaluate only the neighbours that region needs
Lens: branching-fast-paths · Source: FastNoiseLite
Principle: When the region a sample falls in decides which neighbours matter, test the region first and write each case with its own constant offsets. Prefer nested tests over arithmetic that computes a generic offset from masks, if measurement supports it on the target.
Why it is faster: In each case the offsets are compile-time constants, so the mask arithmetic, variable offsets and extra multiplications disappear. The trade is a data-dependent branch.
Applies elsewhere: Web / backend: Specialised code paths per message type instead of one generic path driven by flags. • Native / systems: Interpolation and rasteriser kernels with a few geometric cases, in scalar code. • Audio / DSP / graphics: Tetrahedral interpolation and simplex traversal on the CPU. • Embedded: In-order cores with short pipelines, where a branch is cheap.
Watch out: This is a scalar CPU result. In SIMD or on a GPU the lanes diverge and mask arithmetic may win; random inputs also cause mispredictions. Benchmark both forms.
Seen in FastNoiseLite: 5ce8e9d 2020-08-17 The middle corner of 2D simplex noise moved from mask arithmetic to two explicit cases with constant offsets. • 5620641 2020-09-10 The same for the smoother variant. The source comment says "Nested conditionals were faster than compact bit logic/arithmetic."

### fnl-010 — Turn a sign test into a +1/-1 factor and a mask with integer conversion
Lens: branching-fast-paths · Source: FastNoiseLite
Principle: For a fraction with a known small range, truncating a shifted value to an integer gives 0 or -1. Or-ing with 1 makes a sign factor of +1 or -1, and and-ing with a constant selects the constant or zero.
Why it is faster: One conversion provides direction, absolute value and conditional stepping. Three unpredictable branches per sample, one per axis, are avoided.
Applies elsewhere: Web / backend: Integer tricks in asm.js-style or WebAssembly kernels. • Native / systems: Grid traversal steps and mirrored indexing. • Audio / DSP / graphics: Octant selection in lighting, noise and ray traversal. • Embedded: Direction handling for stepper motors without unpredictable timing.
Watch out: It needs truncation toward zero, two's complement and an arithmetic right shift. Values exactly at the range limits deserve a test. In our CPU benchmark it only won (1.7 times) when the branch was mispredicted, and otherwise ran at 0.5 to 1.1 times the speed of the plain form.
Seen in FastNoiseLite: 5eb6a15 2020-07-29 The rotated-cube 3D noise introduced here derives per-axis signs, absolute offsets and conditional prime steps this way. • c76f9f7 2020-08-03 The smoother variant builds all of its corner selections from such masks.

### fnl-011 — Multiply the grid index by the hash constant once, then step by adding the constant
Lens: cpu-microopt · Source: FastNoiseLite
Principle: A coordinate hash usually multiplies each integer coordinate by a large odd constant. Because (i+1)*P = i*P + P also holds in wrapping arithmetic, multiply only the first index and add P for each neighbour. It works for any linear per-coordinate mixing step.
Why it is faster: A 3x3x3 search needs three multiplications in total rather than three per cell. The hash itself is left with xors and one final multiplication.
Applies elsewhere: Web / backend: Spatial hash lookups in browser games: precompute the base cell and add constants for its neighbours. • Native / systems: Hash grids for collision or point clouds, and strided address computation in general. • Audio / DSP / graphics: Cellular, value and gradient noise at many octaves. • Embedded: Cores with a slow multiplier, where addresses and hashes step by a constant.
Watch out: It relies on wrapping integer overflow. In languages where overflow is undefined or numbers are floating point, use unsigned or explicit wrapping operations. In our CPU benchmark it tied with multiplying each time.
Seen in FastNoiseLite: 67c56ca 2020-07-24 "Reduce multiplies for cellular": the 2D and 3D cell searches carry pre-multiplied coordinates and add the prime at each step. • 5eb6a15 2020-07-29 The value noise code multiplies the base corner once and gets the opposite corner by adding the prime.

### fnl-012 — Slice several independent choices out of one hash
Lens: cpu-microopt · Source: FastNoiseLite · Also: Dragonfly, NumPy, OpenCV
Principle: A 32-bit hash holds more randomness than one small table index uses. When a site needs two or three random choices, take disjoint bit fields of one hash instead of hashing again. The fields must not overlap and should come from well-mixed bits.
Why it is faster: Each further choice costs a shift and a mask in place of a full hash with a second seed.
Applies elsewhere: Web / backend: Bloom filters and sharded caches: shard, bucket and fingerprint from one digest. • Native / systems: Hash tables that use low bits for the slot and high bits for a tag byte. • Audio / DSP / graphics: Particle position, colour and size from one random number. • Embedded: One random draw serving several small decisions.
Watch out: With a multiply-only hash the lowest bits are the weakest. Shift or fold the high bits down first if the fields look correlated. A generator can keep the unused bits of its last word; save them with its state, or sequences cannot be repeated.
Seen in FastNoiseLite: 1e2fce0 2020-07-27 The domain warp helper takes the gradient index and the output direction index from different bits of the same hash. • Also seen in Dragonfly (dragonfly-050): c82146f00f 2025-07-14 For a small count, random removal from a set picks random members directly. • fa0f64f10e 2025-11-11 Replaced the random source for the choice of a chain with a cheaper generator. • f8eca6d0b0 2026-08-22 Uses one random word for the bucket and for the entry when it picks a random member. • Also seen in NumPy (numpy-018): f03bfaeca4 2007-04-02 The integer range function takes a single 32-bit draw if the range fits, which saves one evaluation of the generator on 64-bit machines and gives the same results as on 32-bit ones. • 6a61be6b67 2015-12-30 randint with small types cuts each 32-bit draw into pieces: 32 booleans, four 8-bit or two 16-bit numbers. The current source still buffers the draws in this way. • Also seen in OpenCV (opencv-135): 127d6649a1 2010-05-11 The random fill for integer ranges (modules/core/src/rand.cpp of the first import) checks whether all range masks are at most 255. In that case one generator step delivers four values by shifts of 8 bits. Current code still has this path.

### fnl-013 — Compute the next point's falloff from the previous one with a linear correction
Lens: cpu-microopt · Source: FastNoiseLite
Principle: For squared distances, |p - c|^2 = |p|^2 - 2*p.c + |c|^2. When the next centre differs by a known constant vector, its falloff equals the previous falloff plus a linear term. Compute that first, and compute the actual offset vector only if the falloff is positive.
Why it is faster: Two or three squarings per neighbour become one multiplication or two additions. Rejected neighbours never pay for their offset coordinates.
Applies elsewhere: Web / backend: Nearest-marker scans along a row of evenly spaced points. • Native / systems: Lattice searches, grid distance transforms and circle rasterisation. • Audio / DSP / graphics: Radial falloffs, metaballs and splatting along a scanline. • Embedded: Stepping a squared distance in integers without a multiplier.
Watch out: Long incremental chains accumulate rounding error. Restart from a direct evaluation at each new sample.
Seen in FastNoiseLite: 5ce8e9d 2020-08-17 "More Simplex / OpenSimplex2 2D optimizations": the far corner's falloff became one multiply and one add on values already present. • 211129b 2020-08-18 The 3D neighbour's falloff is computed directly from the first one, before any neighbour coordinates are made. • e9930cb 2020-08-20 Reduced that further to two additions of an absolute offset, with the subtraction of 1 done only on the taken path.

### fnl-014 — Mark tiny hot helpers for inlining and heavy bodies for full optimisation
Lens: compiler-build · Source: FastNoiseLite
Principle: In a runtime that compiles on the fly, hints tell the compiler to inline small leaf functions and to skip the quick low-quality tier for long numeric ones. Use them where the default heuristics misjudge.
Why it is faster: Inlining removes call overhead for helpers used dozens of times per sample and lets constants propagate. Requesting full optimisation keeps a large function from running long in unoptimised form.
Applies elsewhere: Web / backend: Hot helpers in managed back ends; verify with the runtime's disassembly output. • Native / systems: Force-inline attributes for small functions that cross heuristics limits. • Audio / DSP / graphics: Audio callbacks in managed plug-ins, where the first calls must already be fast. • Embedded: Placing and inlining critical routines in fast memory.
Watch out: Forced inlining into large callers can increase code size and register spills. Skipping the quick tier can also skip profile-guided improvements, so measure after warm-up.
Seen in FastNoiseLite: a25fc2e 2020-07-30 Added method implementation options to the C# version, defined as numeric constants for inlining and for aggressive optimisation. • 30c23da 2020-07-31 Extended the optimisation attribute to the domain warp functions.

### fnl-015 — Store small vector tables as flat number arrays indexed by a masked hash
Lens: memory-layout · Source: FastNoiseLite
Principle: Keep a table of 2- or 3-component vectors as one flat array with the row size rounded up to a power of two. Then a masked hash is directly the offset of a row, and components follow by setting low bits. The number of rows must be a power of two.
Why it is faster: The index needs a mask only, without scaling by a row size of three and without constructing or copying a record in managed languages. A row's components sit next to each other. One padding slot per 3-vector is the price.
Applies elsewhere: Web / backend: Typed arrays in JavaScript in place of arrays of small objects. • Native / systems: Tables of coefficients or quaternions in managed runtimes and in C. • Audio / DSP / graphics: Gradient, kernel and palette tables. • Embedded: Constant tables in flash addressed with an or instead of a multiply-add.
Watch out: A runtime with bounds checks still checks each component. The masked bits must be well mixed, or some rows are never chosen.
Seen in FastNoiseLite: f1dd196 2020-07-24 "Changed to float arrays for lookups": gradient and random-vector tables went from arrays of records to flat float arrays with masked offsets.
