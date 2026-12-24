# Filament — technique cards (97)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### filament-NNN " filament.md

### filament-001 — Transform a bounding box by its centre and absolute matrix, not its corners
Lens: algorithms · Source: Filament
Principle: The axis-aligned box around a transformed box follows from interval arithmetic: transform the centre normally, and multiply the half extent by the matrix with absolute entries. No corner needs to be visited.
Why it is faster: Eight point transforms with minimum and maximum tracking become two matrix-vector products with no comparisons. The data dependence is short and the code vectorises over many boxes.
Applies elsewhere: Web / backend: Bounding rectangles of rotated elements in editors and maps. • Native / systems: Interval bounds of any affine function of independent ranges. • Audio / DSP / graphics: Scene graphs, shadow fitting and hierarchy refitting. • Embedded: Worst-case error bounds through a calibration matrix.
Watch out: It holds for affine transforms only; a perspective projection needs the corners. An empty box needs a separate check.
Seen in Filament: fa108d6a6 2019-10-30 Replaced the transformation of eight corners with Arvo's method, which takes the minimum and maximum per matrix element. • f79c4c608 2023-02-15 Uses this form in shadow fitting, and visits the scene once instead of once plus once per cascade.

### filament-002 — Partition by category when only the grouping matters
Lens: algorithms · Source: Filament
Principle: If items must merely form contiguous groups, such as visible, both and shadow-only, apply a linear partition once per boundary. A comparison sort does more ordering than anyone reads.
Why it is faster: Each partition is one pass with at most n swaps, so k groups cost O(k n) instead of O(n log n), and it streams through memory. Later passes then iterate dense ranges without testing flags.
Applies elsewhere: Web / backend: Split rows into active, archived and hidden groups before rendering lists. • Native / systems: Separate live and dead entries in compaction, or split keys around pivots. • Audio / DSP / graphics: Order draws into opaque, masked and blended ranges. • Embedded: Group pending messages by priority class in place.
Watch out: Standard partitions are not stable. With many categories a counting sort is better.
Seen in Filament: b3d758f3b 2018-08-03 filament/src/View.cpp in the initial import orders renderables with three partitions into camera-only, both, and shadow-caster-only ranges. • 1dfc7fd5a 2018-12-10 Documents the choice as three O(N) passes instead of an O(N log N) sort of the whole structure of arrays, and runs light culling in parallel with it.

### filament-003 — Encode the whole ordering in one 64-bit integer, including float bits
Lens: algorithms · Source: Filament
Principle: Pack priority, pass, distance and state identifiers into bit fields from most to least significant. The bit pattern of a non-negative float sorts like an unsigned integer, so depth can go straight into the key, and truncated depth forms logarithmic buckets.
Why it is faster: A comparison is one integer compare without branches or pointer chasing, and equal state ends up adjacent, which cuts state changes later. Bucketed depth keeps most of the front-to-back benefit while material changes still group within a bucket.
Applies elsewhere: Web / backend: Composite sort keys in key-value stores and spreadsheet grids. • Native / systems: Radix sort of records after packing their columns into one key. • Audio / DSP / graphics: Draw call sorting, transparency ordering and event queues by timestamp. • Embedded: Interrupt or message priorities packed into one comparable word.
Watch out: Negative floats order in reverse, and -0.0 and NaN need care. Assert that each field fits, or a large identifier corrupts the priority.
Seen in Filament: b3d758f3b 2018-08-03 filament/src/RenderPass.cpp in the initial import builds 64-bit command keys. It negates the distance so the float bits order as wanted, and for opaque draws keeps only the top 10 bits, giving buckets by powers of two with 4 linear steps each, then sorts by material.

### filament-004 — Keep a bitset of members per cell instead of a list of cells per member
Lens: algorithms · Source: Filament
Principle: When a many-to-many relation is built by one side and consumed by the other, store it in the consumer's orientation as a fixed-size bitset. Insertion sets a bit; the consumer walks the set bits in order.
Why it is faster: The table size is cells times maximum members over 8, independent of how many relations exist, and it replaces worst-case lists. Whole sets can be merged, compared or counted with a few word operations, and results from threads combine with OR.
Applies elsewhere: Web / backend: Permission checks: a bitmask of roles per resource. • Native / systems: Bitmap indexes, and register interference sets. • Audio / DSP / graphics: Clustered lighting, decal assignment and voice-to-bus routing. • Embedded: Subscriber masks per event identifier.
Watch out: With thousands of members and sparse relations the bitsets are mostly zero, and lists become smaller again.
Seen in Filament: 7b7bd85de 2018-08-10 Light clustering now holds a bitfield of lights per cell instead of a cell list per light, going from 2 MiB to 256 KiB, or from 16 MiB to 1 MiB for 1024 lights, with better vectorisation. • c91d2aedd 2018-08-10 Splits lights into 8 groups of 32 that jobs write into separate buffers, so there is no false sharing, and merges them afterwards.

### filament-005 — Reduce a shape test by one dimension per nested loop
Lens: algorithms · Source: Filament · Also: Bevy
Principle: To rasterise a sphere into a grid, intersect it with the current slice and row and carry the smaller circle inwards. In the innermost loop only the two ends of a span remain to be found, and everything between them is inside.
Why it is faster: The outer loops reject whole slices and rows with one subtraction, and the inner loop becomes a fill instead of a test per cell. Cost follows the surface of the shape rather than its bounding volume.
Applies elsewhere: Web / backend: Radius searches on a tile map: compute the column span per row. • Native / systems: Range queries over sorted composite keys, narrowing one column at a time. • Audio / DSP / graphics: Light clustering, brush stamping and voxelisation. • Embedded: Filling circles on a display row by row.
Watch out: It works for convex shapes. Keep the comparison (strict or not) identical at every level, or cells on the border differ.
Seen in Filament: b3d758f3b 2018-08-03 filament/src/Froxel.cpp in the initial import reduces the light sphere against depth planes, then row planes, then finds the first and last column. The point-light fill between them is vectorised by the compiler, according to its comment. • 2a2c339cf 2020-04-22 Derives the plane equations of the grid from the transposed projection times clip-space planes instead of projecting two points back and taking a cross product. • Also seen in Bevy (bevy-010): c2a9d5843d 2022-04-15 Assigns lights to view clusters by refining the light sphere per depth slice and per row, and removes the box test per cluster. The message credits a published talk and reports a median of 1.51 instead of 1.71 ms. • 786654307d 2022-02-28 Computes row and column offsets of the cluster index outside the inner loops and collects visible lights without a hash set.

### filament-006 — Fold a mirror or flip into the next stage's lookup
Lens: algorithms · Source: Filament
Principle: A pass that only rearranges data can be absorbed by the stage that reads it, by applying the same rearrangement to the read coordinates. The intermediate image is never produced.
Why it is faster: One complete read and write of the image and its allocation disappear. The replacement is a sign or a multiplication per lookup, often merged with existing coordinate maths. The access order changes, which can matter for caches.
Applies elsewhere: Web / backend: Reverse a list with an index or a CSS transform instead of copying it. • Native / systems: Lazy transposes and strided views in array libraries. • Audio / DSP / graphics: Flip texture coordinates in place of the image; read audio backwards by stride. • Embedded: Use the scan direction bit of the display controller.
Watch out: Combine offsets carefully at borders. If many consumers read the mirrored data, one physical pass can be cheaper.
Seen in Filament: 8b1d4ee06 2019-06-25 Replaced the separate mirroring of the environment cube map with a mirror vector applied to directions in the prefilter, removing a temporary cube map.

### filament-007 — Add planes from the volume’s silhouette to reject more objects
Lens: algorithms · Source: Filament
Principle: An object matters for shadows if it can cast into the visible region. Extrude the view volume along the light direction and test against its faces and silhouette edges, not only against a loose box.
Why it is faster: A few more plane tests per object remove draws that cannot contribute. Draw cost is much higher than plane cost, and tests are vectorized.
Applies elsewhere: Web / backend: Tighter query bounds before expensive joins. • Native / systems: Bounding-volume choices in collision detection. • Audio / DSP / graphics: Shadow casters, reflection culling, audio occlusion. • Embedded: Reject work before it reaches a slow bus.
Watch out: A plane with the wrong orientation drops visible shadows. Test with random objects against a brute-force reference.
Seen in Filament: f2c9f8574 2026-11-16 Culls shadow casters with up to 12 planes. • c382c0a9c 2021-11-01 Tightens near and far for spotlight shadows further, which gives a better use of depth range.

### filament-010 — Mark derived values dirty and recompute them once, top-down
Lens: laziness · Source: Filament
Principle: Updating descendants on each write repeats work when several ancestors change. Only record the change; on the first read, sweep nodes in parent-before-child order. Ignore writes that do not change the value.
Why it is faster: Each node is computed at most once per batch, in linear memory order. Identical writes stop before they spread.
Applies elsewhere: Web / backend: Batched reactive updates and virtual DOM flushes. • Native / systems: Build systems and spreadsheet recalculation. • Audio / DSP / graphics: Scene graphs, parameter smoothing trees. • Embedded: Recompute display state only before a refresh.
Watch out: A read between every write brings back the sweep cost each time. The lazy flush makes a getter mutate state: mind threads.
Seen in Filament: e04f5da55 2026-09-25 Lazy world transforms with an early exit for identical input (4.37x and 5.33x), and a top-down hierarchy pass (5.97x and 5.59x).

### filament-011 — Keep a view of the packed data and decode only what is requested
Lens: laziness · Source: Filament
Principle: Large packages usually hold many variants, and a run uses a few. Validate the container once, keep slices into the original bytes, and decode an entry when it is asked for.
Why it is faster: It removes the decoded copy of everything unused. Read-only sections of the executable can be referenced in place without heap memory.
Applies elsewhere: Web / backend: Lazy JSON parsing and lazily loaded chunks. • Native / systems: Memory-mapped files with offset tables. • Audio / DSP / graphics: Sample libraries, texture atlases. • Embedded: Execute or read in place from flash.
Watch out: The source must outlive the views and have the right alignment. Repeated requests decode again: cache if they are common.
Seen in Filament: c6f99bd21 2026-11-09 Keeps zero-copy slices and decodes SPIR-V on demand: about 170 KiB saved for text dictionaries and 1.0 to 1.5 MiB per material on Vulkan and WebGPU; built-in packages are referenced in place, saving about 0.8 to 2.5 MiB per engine. • 95f846f18 2026-11-06 Creates the default colour-grading table at first use, and drops permanent shader scratch buffers of 100 to 300 KiB.

### filament-012 — Put preparation inside the pass so that culling removes it too
Lens: laziness · Source: Filament
Principle: A frame graph drops passes whose output nobody reads. Work done before the pass is declared still runs. Move it into the execution callback.
Why it is faster: Command generation and sorting for an unused pass vanish together with its GPU work.
Applies elsewhere: Web / backend: Resolve data in the component that renders it. • Native / systems: Lazy streams and deferred task graphs. • Audio / DSP / graphics: Render graphs, inactive effect chains. • Embedded: Read a sensor only if a consumer is registered.
Watch out: Captured data must still be alive and unchanged at execution time.
Seen in Filament: 0fb04c576 2022-01-14 Generates and sorts the depth-prepass commands inside the frame-graph pass, so they are skipped when no effect uses the result.

### filament-013 — Restore a good memory order in small steps
Lens: amortization · Source: Filament
Principle: Hierarchies stay fast to walk if parents precede children in memory. Keep a cursor and make a bounded number of swaps per frame toward that order, not a full re-sort.
Why it is faster: Linear traversal hits the cache and the prefetcher. A bounded step makes the cost invisible, and an already ordered array needs none.
Applies elsewhere: Web / backend: Incremental index maintenance during idle time. • Native / systems: Online compaction in storage engines. • Audio / DSP / graphics: Scene graphs, particle pools. • Embedded: Background wear-levelling moves.
Watch out: Code must not hold raw indices over a swap. Changes that arrive faster than the budget mean the order never settles.
Seen in Filament: 55df990fc 2026-09-29 Amortized breadth-first defragmentation of the transform hierarchy: 2.21x and 1.72x in hierarchy updates, 64 swaps in 10.3 and 6.1 µs.

### filament-014 — Hash and compare a compact key with no hidden bytes
Lens: caching · Source: Filament · Also: Mesa
Principle: Define a separate key struct for a state cache that contains only the fields that vary, packed to the smallest types, with no padding. It can then be hashed and compared as raw words.
Why it is faster: API structures carry type tags, pointers and unused fields, so hashing them reads more memory and may follow pointers. Padding bytes are uninitialised, which makes equal states hash differently and causes silent cache misses that each create an expensive object.
Applies elsewhere: Web / backend: Build cache keys from the few parameters that affect the response, in a fixed order. • Native / systems: Plan caches, memoisation tables and interning. • Audio / DSP / graphics: Pipeline, sampler and render-pass caches; glyph caches keyed by font and size. • Embedded: Compact message identifiers compared as one word.
Watch out: A new state field that is not added to the key returns the wrong object. Keep the size assertion and review both together.
Seen in Filament: 28e414c9a 2021-06-02 Uses its own compact state key instead of Vulkan structures, which contain structure types and chain pointers. • 29c036d82 2021-06-01 Packs the key so that no uninitialised padding is hashed. • 5b9351354 2019-07-23 Asserts the exact size of the Metal state keys, to guarantee that the compiler inserts no hidden padding. • 2d6b43827 2018-12-12 For names known in the source, computes the string hash at compile time. • Also seen in Mesa (mesa-056): 8b328443e3 2024-07-01 The hash of a shader instruction called the hash function once for the operator, once for the flags, once for the size and so on. The commit copies these fields into a small byte array and hashes it in one call. The message gives -8.69745% time for the pass that finds duplicates. • d00a43f682 2022-12-18 The compiler for Apple graphics hardware hashes larger blocks of an instruction at a time; before, it called the hash function many times, often for a single bit. The message says the pass is now cheaper than instruction selection.

### filament-015 — Cache driver objects and evict by age, with a size limit as backstop
Lens: caching · Source: Filament
Principle: Keep expensive objects after release and reuse them on an exact description match. Drop entries unused for a fixed number of frames, at most one per frame, and evict the least recently used ones when a memory limit is reached.
Why it is faster: Frames repeat, so the working set of temporary objects stabilises within a few frames and creation stops. Removing one entry per frame spreads destruction cost. The size limit covers bursts in which the age rule alone lets the cache grow without bound.
Applies elsewhere: Web / backend: Connection and prepared-statement pools with idle timeout and maximum size. • Native / systems: Buffer pools in databases and build artefact caches. • Audio / DSP / graphics: Render targets, pipeline objects and decoded sample caches. • Embedded: Reuse of a few socket or packet buffers with a timeout.
Watch out: Objects still used by the GPU must not be destroyed; make the age at least the number of frames in flight.
Seen in Filament: c65239aec 2019-08-08 Texture cache for the frame graph that evicts entries older than 30 allocations; it becomes stable in under half a second. • 5b0e01329 2020-08-19 Caches Vulkan image views, which reduces creation and destruction of render passes and framebuffers. Entries expire after three frames, matching triple buffering. • 229f1f6d9 2021-01-19 Added the size limit: with the age rule alone the cache could grow without bound, so it is now purged in least-recently-used order each frame when over the limit.

### filament-018 — Recycle large resources and trim the pool a little at a time
Lens: caching · Source: Filament
Principle: Keep released textures and staging blocks for reuse, accept a somewhat larger one, and prefer the most recently released. Evict one item per frame past a soft limit and everything past a hard age.
Why it is faster: Reuse avoids allocation and page clearing. Gradual eviction avoids both the hitch of mass deletion and the memory kept by a pool that never shrinks.
Applies elsewhere: Web / backend: Connection pools with idle timeouts. • Native / systems: Slab caches with a high-water trim. • Audio / DSP / graphics: Render-target pools, sample buffers. • Embedded: Bounded pools give predictable memory use.
Watch out: Recycled memory keeps old content: clear it if a consumer can see it. The reuse factor bounds the waste, so keep it small.
Seen in Filament: 43a00f0e2 2026-06-08 Returns discarded frame-history textures to the cache they came from; they used to be destroyed at once. • 84768b931 2026-11-06 Adds a soft trickle plus hard-age eviction to a cache that previously held on to 10 to more than 60 MiB. • e99101295 2026-12-08 Large staging blocks get dedicated allocations, are reused within a factor of two, and newest first; the message reports 957 to 829 MiB and 797 to 669 MiB.

### filament-020 — Store cached data relative to an origin so that moving the viewer does not invalidate it
Lens: caching · Source: Filament
Principle: If results are kept in camera space, every camera move changes everything. Keep them in a space where a translation is one separate offset, and update only the objects that changed.
Why it is faster: A still scene with a moving camera costs almost nothing per frame, as the offset is applied once, not per object.
Applies elsewhere: Web / backend: Scroll containers with a transform; do not reposition rows. • Native / systems: Relative pointers and base-plus-offset encodings. • Audio / DSP / graphics: Large-world rendering, listener-relative audio. • Embedded: Rolling buffers with a moving base index.
Watch out: Precision falls as the camera leaves the origin: move the origin now and then, and accept one full rebuild.
Seen in Filament: 1e1eca195 2026-10-20 Adds an incremental per-view scene cache that stays valid when the camera translates.

### filament-021 — Bake a chain of colour operations into one 3D table
Lens: lookup-tables · Source: Filament
Principle: When an output depends only on three input components, evaluate the full chain on a coarse lattice and look results up with trilinear filtering. Any number of adjustments then costs the same as one.
Why it is faster: Dozens of instructions, including powers and matrix products, become one filtered fetch of a table that fits in cache. A logarithmic input curve spreads precision over the dynamic range. The table is built only when the settings change.
Applies elsewhere: Web / backend: Precomputed matrices for pricing or scoring that depend on two or three bucketed inputs. • Native / systems: Replace an expensive smooth function of two or three variables in a simulation. • Audio / DSP / graphics: Colour grading, camera profiles, gamut mapping and waveshapers. • Embedded: Sensor linearisation with a small table and interpolation.
Watch out: Sharp features between lattice points are smoothed and can produce banding. Choose the input encoding carefully and add dithering for 8-bit output.
Seen in Filament: 62a591bc7 2020-05-19 Tone mapping reads a 3D lookup table with linear filtering; the same table later carried the whole colour-grading chain. • d15a90685 2020-07-28 When building the table, converts it to a compact 10-bit format inside the existing per-slice jobs with an 8-wide vectorised loop.

### filament-022 — Precompute per-axis terms before filling a multi-dimensional table
Lens: lookup-tables · Source: Filament · Also: Vectorscan
Principle: In a grid over (r, g, b), each input coordinate takes only N values. Compute everything that depends on one axis in N-entry arrays, and combine linear transforms by adding three precomputed columns.
Why it is faster: Transcendental calls fall from 3·N³ to N. The matrix product in the inner loop becomes two vector additions.
Applies elsewhere: Web / backend: Precompute row and column factors of pivot tables. • Native / systems: Separable kernels and outer products. • Audio / DSP / graphics: Colour tables, window functions, mel filter banks. • Embedded: Precompute once in RAM and avoid repeated soft-float calls.
Watch out: It is valid only up to the first step that mixes channels in a non-linear way. Rounding order changes results in the last bit.
Seen in Filament: fabec83ae 2026-05-11 Precomputes log decoding, exposure and colour-space columns per axis: about 2 ms or 36% less for the default table, and 3 to 4.3 ms less for 1D tables. • 31adb1213 2021-07-12 Moves the white-balance adaptation out of the per-entry loop. • Also seen in Vectorscan (vectorscan-064): 164e5a929f 2017-08-09 Moved the score of the bucket assignment into a class with a table for counts under 100, a table for the lengths and a hash map for other counts; a comment in the code names the power function as the expensive part.

### filament-023 — Write every candidate and cancel the unwanted ones through their sort key
Lens: branching-fast-paths · Source: Filament
Principle: In a loop that emits a variable number of items that will be sorted anyway, always write the item and force its key to the maximum when it should not exist. After the sort, all cancelled entries lie past the first maximum key and are ignored.
Why it is faster: The unpredictable branch becomes a conditional select, and the output position no longer depends on data, so iterations and threads become independent. The cost is storing and sorting the cancelled items.
Applies elsewhere: Web / backend: Build result arrays with placeholders and drop the tail after sorting. • Native / systems: Parallel filters whose output is sorted later: no shared counter is needed. • Audio / DSP / graphics: Command generation, particle emission and voice allocation. • Embedded: Fixed-size event tables where invalid entries carry the latest possible time.
Watch out: If most items are cancelled, sorting them costs more than the branch. No real key may equal the maximum. In our CPU benchmark it ranged from 0.16 to 1.23 times the speed of the branch, depending on how many items were cancelled.
Seen in Filament: b3d758f3b 2018-08-03 filament/src/RenderPass.cpp in the initial import writes colour and depth commands unconditionally and ORs all ones into the key of commands that must not run. The execution loop stops at the sentinel, and comments mark both loops as hot and branch-free.

### filament-024 — Collapse a chain of per-item formulas into one multiply-add
Lens: cpu-microopt · Source: Filament · Also: Embree
Principle: Write out the whole path from raw input to final quantity. If intermediate steps are linear, or a reciprocal cancels against another reciprocal, everything that does not depend on the item becomes two constants computed once.
Why it is faster: Per-item divisions, a range conversion and an inverse projection disappear, leaving one fused operation. Constants can be derived in high precision on the CPU, so the short form is often more accurate in 16-bit shader arithmetic too.
Applies elsewhere: Web / backend: Unit, currency and tax conversions applied to every row: combine them into one factor and one offset per batch. • Native / systems: Sensor calibration and coordinate conversion pipelines. • Audio / DSP / graphics: Depth of field, fog, gain staging and colour matrices followed by exposure. • Embedded: Fold ADC offset, gain and unit scaling into a single fixed-point multiply-add.
Watch out: Combining constants of very different size can lose precision to cancellation. Recompute them whenever any of the source parameters changes.
Seen in Filament: 7445d8020 2021-03-08 Rewrote the circle of confusion as C0 * depth + C1 for any perspective projection, taking the depth-buffer value directly without linearising it. • b3d758f3b 2018-08-03 filament/src/Froxel.cpp in the initial import folds the projection and slice distribution into four parameters, so the shader finds its depth slice with log2(z * p0 + p1) * p2 + p3. • Also seen in Embree (embree-036): b5dcb1e424 2013-11-30 The first import (kernels/xeon/bvh4/bvh4_intersector1.cpp) uses this form for AVX2 and the two-step form on older processors. • 2a75ecaa03 2021-10-14 Improved the reciprocal, because this form with the stored product needs an accurate inverse to pass the tests. • 18eeda2e1a 2022-06-13 Used fused multiply-add on NEON.

### filament-025 — Skip matrix terms that are known to be zero or one
Lens: cpu-microopt · Source: Filament
Principle: Projection, affine and scale matrices have fixed zero and one entries. When only some output components are needed, write out just the terms that can be non-zero instead of calling the general product.
Why it is faster: A general 4x4 by vector product is 16 multiplies; a perspective w and z take one or two. The compiler cannot do this for you, because a matrix that arrives as data has unknown contents.
Applies elsewhere: Web / backend: 2D canvas code: keep translate-and-scale transforms apart from general ones. • Native / systems: Robotics and physics code with rigid transforms: use the transpose as the inverse of the rotation. • Audio / DSP / graphics: Screen-space effects that project many samples per pixel. • Embedded: Kalman filters with sparse transition matrices on microcontrollers.
Watch out: Off-centre, jittered or orthographic projections fill in other entries. Guard the shortcut with an assertion or a separate variant.
Seen in Filament: cdb0f20c6 2020-09-25 Uses the known layout of the projection matrix in contact-shadow and occlusion code, computing w from two matrix entries. • 8b3caeffb 2020-09-30 Went further for perspective cameras: w is simply the negated view-space z. • b3d758f3b 2018-08-03 shaders/src/common_math.fs in the initial import multiplies a point by a 4x4 matrix as three scaled columns plus the fourth, because the point has w = 1. • b3d758f3b 2018-08-03 common_math.fs has a dedicated matrix times point helper; Fresnel uses pow5 as x²·x²·x, and a scalar grazing term, f + f0·(f90 − f), where the maximum is grey. • d49441487 2026-10-15 Removes a redundant clamp, avoids one dot product and stops computing fields that the material does not use.

### filament-026 — Shorten a general formula to the inputs that can actually occur
Lens: cpu-microopt · Source: Filament · Also: Csound
Principle: Library-grade formulas handle signs, limits and parameters that a call site may never use. Substitute the known values, drop range fix-ups outside the real domain and factor the remaining polynomial.
Why it is faster: Each removed term saves an instruction executed for millions of pixels and may free a register. The compiler cannot make these cuts, because it does not know that a cosine is already clamped or that a parameter is always one.
Applies elsewhere: Web / backend: Date and number parsers for one known format instead of the general one. • Native / systems: Specialised comparators and hash functions for fixed-size keys. • Audio / DSP / graphics: Shading models, easing curves, window functions and companding. • Embedded: Fixed-range sine and square root in interrupt handlers.
Watch out: Record the assumed domain beside the function and assert it in debug builds, since a later caller with a wider range gets silently wrong values. For angles within a quarter of pi, short series replace the library sine and cosine; call the library for anything outside.
Seen in Filament: c1793b09b 2018-09-14 Specialised the Schlick reflectance for a grazing value of 1. • b29311f23 2020-04-15 Added an arc cosine for inputs in 0..1 that skips the sign fix-up; its comment lists a maximum absolute error of 9.0e-3. • 06eca637b 2020-03-31 Factored a smoothstep into x*x*(3-2x) form to save a multiply. • 4f58be1ef 2020-08-13 Used exp2 in place of exp where the base could be folded into the constant. • Also seen in Csound (csound-039): a9d35da5a6 2026-11-23 Evaluated sine and cosine of a reduced filter angle with single-precision multiply-adds. The source comment gives 2e-9 for the sine and 2e-10 for the cosine as limits of the first omitted terms; angles outside the interval still use the library.

### filament-027 — Combine scalar factors before multiplying them into a vector
Lens: cpu-microopt · Source: Filament · Also: NumPy
Principle: Multiplication order matters for cost when the operands have different widths. Reduce all scalars to one number first and multiply the wide operand once at the end.
Why it is faster: A product of a vector and two scalars takes six multiplies from left to right for three components, but four when the scalars are combined first. Compilers may not reorder floating-point expressions unless they are allowed to change rounding.
Applies elsewhere: Web / backend: Combine percentage factors before applying them to every cell of a row. • Native / systems: Order matrix-chain products by size, and multiply matrix by vector before matrix by matrix. • Audio / DSP / graphics: Lighting equations, and gain staging of multi-channel audio. • Embedded: Combine gains before scaling a sample block.
Watch out: The intermediate product may overflow or underflow in 16-bit floats when factors are extreme, as exposure and light intensity often are.
Seen in Filament: 34dcc90ac 2020-02-11 Regrouped the scalar factors in the shading code with parentheses so the vector is multiplied only once. • Also seen in NumPy (numpy-046): cd21217321 2015-10-05 The covariance function replaced the division of the n by n result by one division and a multiplication with the reciprocal; the title says about 10 % for large arrays. • a7e6113cb9 2024-11-24 In the evaluation of Legendre series the factors (nd - 1)/nd and (2*nd - 1)/nd were bracketed, which merges two scalar multiplications over the grid into one; the message gives about 30 % less run time on large grids.

### filament-028 — Approximate powers and trigonometry with float bits and short polynomials
Lens: cpu-microopt · Source: Filament
Principle: When a small error is acceptable, use the exponent field of a float as a rough logarithm, or fit a parabola with one correction term. Split off exact integer powers first, so the approximation covers only the small remaining exponent.
Why it is faster: The approximation needs a few adds and multiplies without tables, branches or calls, so it vectorises. Library versions handle all special cases and round almost perfectly, at tens to hundreds of cycles.
Applies elsewhere: Web / backend: Particle and animation easing in script, using typed-array views for the bits. • Native / systems: Approximate logarithms for histogram buckets and rate estimators. • Audio / DSP / graphics: Gamma for previews, oscillators, and loudness meters. • Embedded: Parts without a floating-point unit benefit most from bit-level logarithms.
Watch out: Never use it for final colour encoding or accumulated phase without checking the error. Zero, negative and huge inputs behave differently from the library.
Seen in Filament: d1b19efa5 2018-11-19 Added a fast power function and a 2.2 gamma from x squared times an approximate x^0.2. The message says it is about 100x faster than the standard function, which it puts at about 1000 cycles. • b3d758f3b 2018-08-03 libs/math/include/math/fast.h in the initial import has a vectorisable cosine at about 8 cycles against 66 on ARM, and a log2 from the exponent field with a quadratic fit.

### filament-029 — Replace general bilinear sampling by an average when positions are fixed
Lens: cpu-microopt · Source: Filament
Principle: When every sample falls exactly between four pixels, as when halving an image, all bilinear weights are one quarter. Use integer positions and a plain average instead of the general sampler.
Why it is faster: It saves the conversion between float and integer, the floor, the fraction and four weight products per pixel. The loop has fixed strides and vectorises well.
Applies elsewhere: Web / backend: Halve images for retina or preview sizes with a dedicated loop. • Native / systems: Integer-ratio resamplers beside the general one. • Audio / DSP / graphics: Mip chains, video chroma subsampling and 2x oversampling. • Embedded: Thumbnail generation on cameras in integer arithmetic.
Watch out: The shortcut is only valid at that exact ratio and alignment; odd sizes need the general path for the last row and column.
Seen in Filament: bc0147592 2019-06-24 Mip generation uses a dedicated centre sampler that averages four texels. Together with running small jobs on one thread this doubled performance for small cube maps such as 16x16. • a5addd225 2019-06-25 The same library moved from double to float once it was used at run time, without a noticeable quality change.

### filament-030 — Compare angles through squared dot products and identities, not inverse trigonometry
Lens: cpu-microopt · Source: Filament · Also: Jolt Physics
Principle: A threshold on an angle can be tested on its sine or cosine directly, and squaring both sides removes the vector normalization. When both an angle and its sine are needed, derive one algebraically: sin(acos x) = sqrt(1 − x²).
Why it is faster: It removes an inverse trigonometric call, a square root and a division per test. The threshold is squared once outside the loop.
Applies elsewhere: Web / backend: Geofencing and field-of-view filters on many points. • Native / systems: Collision cones, visibility tests, clustering by cosine distance. • Audio / DSP / graphics: Spotlight cones, horizon tests, directional microphones. • Embedded: Heading checks on sensor vectors without a trigonometry library.
Watch out: Squaring loses the sign, so test it separately. In 91b98964c the same shortcut was applied to a scaled angle, sin(a·acos x), where it does not hold; the current source is back to the trigonometric form there. Likewise tan(asin s) is s / sqrt((1 - s) * (1 + s)), a form that keeps digits when s is near one.
Seen in Filament: 73f1ddfeb 2020-09-20 The ambient-occlusion horizon test becomes vn² < vv·sin², with sin² computed on the CPU. • 92b2dd835 2020-03-29 Cone comparisons take the maximum of the cosines in place of the minimum of the angles, and 2π factors that cancel between two functions are removed. • 91b98964c 2025-04-22 Quaternion slerp gets sin(acos(x)) as sqrt(1−x²). • 73f1ddfeb 2020-09-20 Discards occlusion samples close to the horizon by comparing the squared height with the squared length times the squared sine of the minimum angle. • b3d758f3b 2018-08-03 filament/src/Froxel.cpp in the initial import tests spheres against cones with precomputed squared cosine and inverse sine of the cone, and tests the sign last to avoid a branch. • Also seen in Jolt Physics (jolt-039): 56d45090 2026-11-21 The tapered capsule replaced tan(asin(x)) by x / sqrt(1 - x^2), and the assert now excludes -1 and 1.

### filament-033 — Move rare paths out of line and stop unrolling loops that do not matter
Lens: compiler-build · Source: Filament · Also: libdeflate, Bevy
Principle: Mark initialisation, error reporting and slow paths as separate non-inlined functions, and disable unrolling and vectorisation for loops with few iterations. Let hot functions inline only what they need.
Why it is faster: Compilers optimise all code as if it were hot. Outlining keeps the frequent path short, so it fits fewer cache lines and inlines cheaply into callers. Unrolling a loop that runs eight times at startup only adds bytes to load and map.
Applies elsewhere: Web / backend: Split rarely used features into lazily loaded bundles. • Native / systems: Outline error formatting and logging in all inlined accessors. • Audio / DSP / graphics: Keep device setup and format conversion out of the render loop. • Embedded: Fit the hot loop into tightly coupled memory by moving the rest to flash.
Watch out: A call in a path that is hot after all costs more than it saves. Confirm with a profile, or use profile-guided layout. Pass only numbers or pointers to the cold function, or the caller still does the work of preparing the message.
Seen in Filament: 189b528b3 2021-05-25 Handle allocation selects its pool at compile time from the constant size, and its logging path was moved out of line. • 815fb36b9 2018-11-14 Disabled unrolling for loops whose expansion cost code size without benefit; one loop alone had generated more than 1 KB. • 2529a34c3 2018-12-10 Marked cold functions as never inlined. • bd30abb16 2020-07-29 Factored a repeated sequence of render setup calls into one function to reduce code size. • Also seen in libdeflate (libdeflate-055): 122434c863 2026-11-27 Kept a cost-table helper with five call sites out of line: 54312 to 50792 bytes for x86-64 with clang, with speed unchanged within about 0.2%. • 03e9acfc3a 2026-11-27 Merged three inlined copies of an initialiser into one call after the switch, saving another 736 bytes there. • a8d5e3c817 2026-11-29 Moved three cold helpers out of line. On Zen 5 with gcc -O2, levels 5 to 9 took 0.4 to 2.7% less time and level 1 took 1.6% more; with clang -O2, levels 1 to 7 took 1.0 to 2.4% more. Code size fell by 1.2 to 9.2 KB. • Also seen in libdeflate (libdeflate-056): 37c9b7c378 2026-11-22 Added a compiler-independent macro for the hint. • bcc10a488f 2026-11-22 Applied it to the byte-wise refill used only near the end of input, saving about 1600 bytes with clang and 816 with gcc -O3 on x86-64. Builds in which that loop is the main path stay unrolled. • 0f98f6fcdc 2026-11-22 Applied it to a table initialisation and a rare rebasing loop. • 0ec1560112 2026-11-28 Applied it to a tail loop of at most three rounds, for 80 bytes less and 0.01 to 0.02% fewer instructions on 4 KiB inputs. • Also seen in Bevy (bevy-078): e60249e59d 2023-09-21 Moves the panic of two checks that run at the start of queries and system calls into cold functions that are never inlined. The message gives smaller outer functions and a better normal path as the aim.

### filament-034 — Forward typed functions to one implementation per size
Lens: compiler-build · Source: Filament · Also: Polars, Apache Arrow
Principle: Functions that only copy bytes behave the same for all types of equal size. Keep the typed interface as a thin wrapper that forwards to a single out-of-line function selected by size and layout.
Why it is faster: Dozens of near-identical instantiations collapse to a few, saving binary size and instruction cache. The wrapper compiles to a tail call. Types that need conversion keep their own version.
Applies elsewhere: Web / backend: Reuse one generic serialiser instead of generating one per message type. • Native / systems: Type-erased cores under generic containers. • Audio / DSP / graphics: Uniform setters, buffer converters and sample format writers. • Embedded: Register accessors grouped by width.
Watch out: Padding, alignment and types that need conversion break the equivalence. List the permitted types explicitly. Make the width a compile-time constant, so that each copy is one load and store, not a call with a variable length.
Seen in Filament: d74037827 2021-03-04 Material parameter setters are generated per size, so for example four floats and four integers share code, and the typed versions reach it through a tail call. • 3bd066f99 2020-12-06 Reduced the number of non-inlined matrix function instantiations by using matching element types; this matters mostly for non-optimised builds. • Also seen in Polars (polars-067): 8dd179fbf5 2024-03-06 Filter kernels are dispatched by element size and alignment, casting to unsigned integers of 1, 2, 4 or 8 bytes. • 9e9462d3c3 2026-10-12 Fixed-length decimals decode straight to 128-bit integers with a function instantiated for each byte width from 1 to 16. • Also seen in Apache Arrow (arrow-091): c07486c29f 2020-06-11 Rewrote "take" on this idea. After the bounds check, signed indices also run through the code for unsigned ones. The message gives 5.9 MB down to 495 KB for the object file, more than 300 registered kernels down to 13, and gains of about 2-3 times for primitive types, for which the use of bit block counts is named too. • 32601307a0 2020-06-23 Generated a single hash kernel for each physical representation. • bd42052b0b 2020-06-17 Reused comparison kernels between types with the same integer representation, and served "less" by "greater" with swapped arguments: 654 KB, down from 1257 KB. • 4f89097765 2024-06-10 Extended the shared gather loop to any fixed width, known at compile time or only at run time.

### filament-035 — Put a hot loop in a function whose parameters promise no overlap
Lens: compiler-build · Source: Filament
Principle: Compilers often honour no-alias promises only on function parameters. Move the loop to a small function that receives raw arrays declared as non-overlapping, copy member values to locals, and pass small values by value.
Why it is faster: Without the promise each store may change any later load, so values are reloaded and vectorisation is blocked or guarded by run-time checks. With it the compiler keeps values in registers and emits plain vector loops.
Applies elsewhere: Web / backend: In script engines, copy object fields to local variables before the loop. • Native / systems: Numeric kernels in C, C++ and Rust, where slices give the same guarantee. • Audio / DSP / graphics: Mixers, particle updates and colour conversion loops. • Embedded: Drivers that write to buffers while reading configuration structures.
Watch out: A false promise is undefined behaviour, for example with in-place processing. Check vectorisation reports instead of assuming success.
Seen in Filament: c0a3fc51a 2018-08-22 Moved light loops into a separate function so that the no-overlap qualifier is honoured and the loops vectorise. • c9fcedb40 2019-10-15 Passes small matrices by value to exclude aliasing, and writes a fresh result in scalar multiplication to save writes. • 2bdf4c791 2018-08-15 Uses raw pointers instead of iterators with checks inside hot loops. • b3d758f3b 2018-08-03 filament/src/View.cpp in the initial import notes on the visibility loop that the qualifier only seems to work on function parameters, and that without it the loop is not vectorised.

### filament-036 — Cull with columns of data, a sign mask and a count rounded up to the vector width
Lens: simd · Source: Filament
Principle: Store centres and half sizes as separate arrays and test every item against all planes with no early exit, combining sign bits into a mask. Allocate capacity in multiples of the vector width and process the padding too, so no tail loop is needed.
Why it is faster: An early exit costs mispredictions and blocks vectorisation. The branch-free form does more arithmetic but handles 4 to 16 items per step with predictable loads. Writing into padding is safe because the capacity guarantees that the slots exist.
Applies elsewhere: Web / backend: Filter typed arrays of map markers against the viewport without objects. • Native / systems: Column-store predicate evaluation producing selection masks. • Audio / DSP / graphics: Frustum, cone and shadow-caster culling, and particle bounds. • Embedded: Threshold checks over batches of sensor channels.
Watch out: Later stages must ignore the results past the real count. If nearly all items fail the first plane and the set is small, the early exit can still win.
Seen in Filament: b3d758f3b 2018-08-03 filament/src/Culler.cpp in the initial import processes multiples of 8 items with sign bits combined across six planes. • c0a3fc51a 2018-08-22 Rounded another light loop up to a multiple of 4, used ternaries in place of library min and max, and dropped a special-case start, so that the compiler vectorised it. • 2b68665cd 2021-02-17 Restates that the visibility-mask loop relies on array capacity in multiples of 16. • 5205faa1c 2026-08-11 Culls from structure-of-arrays data with NEON. • 05a619844 2025-08-24 Rounds entry counts to multiples of 16, so the froxel loops vectorize without a remainder.

### filament-038 — Ship compact seed data and expand it into the fast form at startup
Lens: memory-layout · Source: Filament · Also: dav1d, astc-encoder, SVT-AV1, .NET
Principle: Store the smallest representation that determines a table, and derive the convenient runtime format once at load. The binary stays small while the inner loop still gets precomputed values.
Why it is faster: Download size and mapped pages follow the seed, not the expanded table. The expansion is a short loop at startup that runs once, and it removes the per-use derivation, which would be the other way to save the space.
Applies elsewhere: Web / backend: Generate icon sets, colour ramps or search tables from a small seed in the client. • Native / systems: CRC, sine and Unicode property tables generated at startup from compact ranges. • Audio / DSP / graphics: Noise textures, sampling patterns, windows and wavetables. • Embedded: Expand tables from flash to RAM only while a feature is active.
Watch out: Startup work adds up across many tables, so build rarely used ones on first use. Check that all platforms compute identical values if results must match. Differences together with counts of skipped entries suit tables whose neighbours are nearly equal.
Seen in Filament: fb6c9f8b7 2019-11-16 Stores a 16x16 blue-noise pattern as 256 bytes and expands it at startup to a half-float texture with the cosine, sine and radius jitter; the comment gives 256 bytes against 3 KiB in the binary. • Also seen in dav1d (dav1d-017): ceeb535d94 2024-01-03 Derives quantiser matrices at run time by transposing and subsampling others: about 50 kB of data became about 35 kB. • 83ec5b689a 2023-05-12 Makes the generated tables global, so they are built once and shared by all instances. • d437510e9d 2023-07-06 Removes redundant sign variants of the wedge tables, about 50 kB. • 9b12dacff0 2023-05-12 Removes duplicated and constant tables, about 3 kB. • Also seen in astc-encoder (astcenc-080): cbb6d7dcc9 2020-01-13 Stores the tables that rank the block modes as packed differences and unpacks the one that is needed. The message gives about 128 KB less binary size for no performance loss. • Also seen in SVT-AV1 (svtav1-048): 22bdd605ed 2026-07-27 Computes the positions of the transform blocks at start and removes a constant table of about 17 KB, in the low-delay build only. • ec62557624 2026-07-27 Generates further tables in the same way. • Also seen in .NET (dotnet-260): 4a223c9d50 2022-11-18 The ahead-of-time compiler stores pointer-rich structures such as type tables in "dehydrated" form and rebuilds them at start. The message gives a relocation cost of 2 bytes on Windows and 24 bytes on Linux per pointer, a program size smaller by more than 7 % and more than 30 % respectively, and a rebuilding speed of 2.2 GB/s on the author's machine. Since July 2025 it is off by default on Windows, except when optimising for size, because working set and start-up are better without it.

### filament-039 — Reuse the record of the left or upper neighbour when the content is equal
Lens: memory-layout · Source: Filament · Also: mold, VictoriaMetrics
Principle: Neighbouring cells of a spatial grid often hold the same set. Before emitting a new record, compare with the previous cell and then with the one above, and point to the existing record on a match.
Why it is faster: Two fixed-size comparisons replace a hash table and catch most duplicates, because spatial coherence puts them next to each other. Less output means less to upload and more cache hits for the reader.
Applies elsewhere: Web / backend: Merge equal adjacent cells and styles in exported tables. • Native / systems: Run-length and copy-above modes in bitmap indexes and image formats. • Audio / DSP / graphics: Light lists per tile, palette rows and tile maps. • Embedded: Delta records that repeat the previous configuration block.
Watch out: It misses duplicates that lie further apart. Entries that share a record must be treated as read-only. In a one-dimensional stream, compare each new block with the last handful of stored ones.
Seen in Filament: b3d758f3b 2018-08-03 filament/src/Froxel.cpp in the initial import reuses one record for a run of consecutive cells with equal light sets. • c8c61fdb8 2018-08-20 Compares with the left neighbour first and then the one above, which saves 10 to 30% of the record space, and treats empty cells before everything else. • Also seen in mold (mold-099): 772848c286 2026-12-20 Let identical location and range lists share bytes by comparing with the last four stored; ClickHouse debug sections shrank by 165.2 MB. • 3ad3a700a6 2026-12-20 Shared string offset tables between compilation units, which saved 105.8 MB for ClickHouse and 166.1 MB for TensorFlow. • Also seen in VictoriaMetrics (victoriametrics-107): 9d8fdff6c5 2020-09-09 The block writer reuses the previous time stamp block when the encoded bytes are identical. The message names series such as histograms from one target as the typical case and adds counters for blocks and bytes saved.

### filament-040 — Keep one list with a type field when the consumer treats all types alike
Lens: memory-layout · Source: Filament
Principle: If two item kinds share most of their processing, store them in one array with a small type field instead of two arrays with two counts. The type-specific part becomes a condition inside a common loop.
Why it is faster: One count and offset per cell instead of two shrinks the index, and the consumer needs one loop with a single setup. On a GPU this also shortens the shader and avoids divergence between groups that are in different loops.
Applies elsewhere: Web / backend: One activity feed table with a kind column rather than a union of several tables. • Native / systems: Tagged unions processed in batches instead of parallel vectors per class. • Audio / DSP / graphics: Light, particle and decal lists; notes and controllers in one event list. • Embedded: One message queue with a type byte rather than one queue per type.
Watch out: When types share little work, sorted or separate lists predict better. Check the size of the largest type.
Seen in Filament: 043cdcfcf 2020-04-23 Merged the point and spot light counts into one and moved the type to the light data, which frees 8 bits per cell and simplifies both the CPU and shader loops.

### filament-041 — Map a ring buffer twice in a row so records never split at the end
Lens: memory-layout · Source: Filament
Principle: Reserve twice the address range and map the same physical pages in both halves. A record that runs past the end continues at the beginning without special handling, so every reservation is contiguous.
Why it is faster: The wrap test disappears from the write path, and no space is wasted by skipping to the start. Only the head needs a correction after each batch. It costs address space and depends on page-granular sizes and operating-system support.
Applies elsewhere: Web / backend: Not available in browsers; native addons and servers can use it for log rings. • Native / systems: Stream parsers that need contiguous tokens from a socket ring. • Audio / DSP / graphics: Audio delay lines read as one contiguous block, and command buffers. • Embedded: Parts with a memory-management unit; others can copy a small overlap region instead.
Watch out: A batch may never exceed the capacity, or it overwrites itself. Setup is slow and fragile, so create such buffers once.
Seen in Filament: b3d758f3b 2018-08-03 filament/src/driver/CircularBuffer.cpp in the initial import maps shared memory twice in a row plus a guard page, and falls back to a plain double-size buffer when that is impossible.

### filament-042 — Store bones as rotation, translation and scale instead of matrices
Lens: memory-layout · Source: Filament
Principle: A rigid transform with scale has at most ten degrees of freedom. Keeping a quaternion, a translation and scales takes fewer slots than position and normal matrices, and the shader applies them directly.
Why it is faster: More transforms fit in the size-limited constant buffer, and uploads shrink. The rotation of a vector by a quaternion is two cross products, comparable to a matrix product plus the fetches it saves. General shear cannot be expressed.
Applies elsewhere: Web / backend: Send component transforms in collaborative editors; they are smaller and merge better. • Native / systems: Physics and animation state, where components also interpolate correctly. • Audio / DSP / graphics: Skinning palettes, instancing and camera paths. • Embedded: Robot joint states on small links.
Watch out: Concatenated non-uniform scales produce shear and will be silently wrong. Decompose with a check and warn.
Seen in Filament: b374340eb 2018-10-12 Bones shrank from 96 to 64 bytes, so 256 bones fit in a 16 KiB uniform buffer. Skewed transforms are no longer allowed.

### filament-043 — Copy uncached device memory in bulk before reading elements
Lens: memory-layout · Source: Filament
Principle: Memory mapped for GPU writes is often uncached on the CPU. Copy it with one large sequential copy to normal memory, then convert from the copy.
Why it is faster: Each small load from uncached memory is a separate bus transaction. A bulk copy uses the widest loads, and the per-element work then hits the cache.
Applies elsewhere: Web / backend: Read a remote object once, not field by field. • Native / systems: Pull data over PCIe in blocks before parsing. • Audio / DSP / graphics: Screenshots, GPU compute results, capture cards. • Embedded: Copy from flash or peripheral RAM to fast RAM first.
Watch out: On cached or coherent memory the extra copy is a small loss. Ask for cached host memory when the driver offers it.
Seen in Filament: bdd01e825 2026-08-27 Pixel readback bounces through a cached copy: a 1024x1024 half-float image goes “from ~190 ms to the cost of a 2 MB memcpy” on a PowerVR GE9215.

### filament-044 — Build the payload inside the queue record
Lens: memory-layout · Source: Filament
Principle: Reserve space in the job or command record and construct the data there. Copy the few fields needed for execution rather than a pointer to a larger object.
Why it is faster: It avoids one allocation and one cache miss per item. Commands are read in order, so the prefetcher covers inline data. A size known at compile time makes advancing free.
Applies elsewhere: Web / backend: Embed small child objects in the parent document. • Native / systems: Intrusive containers and small-buffer callables. • Audio / DSP / graphics: Draw command streams, event queues to the audio thread. • Embedded: Fixed-size mailbox records without a heap.
Watch out: Larger records lower the number per cache line when only keys are scanned, for example in a sort: keep the key separate or first.
Seen in Filament: be4f287b0 2024-07-24 Constructs job data in place in the job’s own storage. • e4442a5eb 2024-04-22 Stores all draw data in the render command, to avoid a dereference while executing. • 7628fe2cf 2026-05-07 Knows command sizes at compile time. • b29432e33 2018-10-09 Uniform data is allocated in the command stream through a generic buffer descriptor, which the message says saves synchronisation points. • b70702740 2018-10-22 Builds the light data directly in the command stream to avoid a copy. • 95a268655 2018-10-09 Does the same for the per-object data and grows the target buffer by a factor of 4/3 from a minimum size. • 4d9788ffb 2018-12-07 Sends the exact size needed for bone data instead of the maximum of 256 bones, so less is updated and copied.

### filament-048 — Use a container that cannot grow when the size is known at creation
Lens: allocation · Source: Filament · Also: Stockfish
Principle: Many arrays receive their final size before the first insertion. A container that allocates once and omits the growth path is smaller, and it turns a wrong size estimate into an assertion instead of a silent reallocation. For a few items, a plain inline array is enough.
Why it is faster: The growth code of a general vector is inlined at every insertion and bloats the instruction cache. Without it, an append is a store and an increment. The object also loses its third pointer.
Applies elsewhere: Web / backend: Preallocate typed arrays when the result count is in the header. • Native / systems: Descriptor lists, argument vectors and per-node child arrays. • Audio / DSP / graphics: Voice lists, attachment lists and vertex attribute tables. • Embedded: Static arrays with a count, as heap growth is often forbidden.
Watch out: An undersized capacity becomes a crash or a dropped item. Decide which one, and test the limit.
Seen in Filament: 6a2c944bb 2021-02-26 Added a fixed-capacity vector of 16 bytes instead of 24, without a growth path and with less generated code. • d079df9ce 2021-05-26 Adopted it more widely. • 75aaa3d9a 2018-11-19 Replaced a double-ended queue holding a handful of elements with an array, which eliminates a lot of code. • 9f1cadf77 2019-08-09 Uses a linear search in a vector rather than a multimap for a small texture cache. • Also seen in Stockfish (stockfish-112): 11ab4cde07 2025-10-09 Replaces the growing list of a stack by an array and measures +0.45% ± 0.10.

### filament-049 — Give each resource kind its own memory pool to avoid interaction checks
Lens: allocation · Source: Filament
Principle: If mixing two kinds of allocation in one block forces extra alignment or conflict checks, allocate them from separate large blocks. The checks become unnecessary because the conflict cannot occur.
Why it is faster: Placement in mixed blocks may scan neighbours for each request, which grows with the number of allocations. In homogeneous pools the search stays short. The price is some unused memory in each pool.
Applies elsewhere: Web / backend: Separate caches for small and large values to avoid eviction conflicts. • Native / systems: Segregated heaps for pointer-free data that the collector need not scan. • Audio / DSP / graphics: Split pools for vertex data, textures and staging memory. • Embedded: Separate fixed-block pools for network and sensor buffers.
Watch out: A pool sized for a large device wastes memory on a small one. Check that no other resource kind can end up in the pool.
Seen in Filament: acfae2882 2021-06-11 Dedicated Vulkan pools of 128 MB blocks for buffers, ignoring the buffer-image granularity: a car model on a Mali device loads in 3 s instead of 30 s. Single buffer creations differed by up to two orders of magnitude.

### filament-050 — Share one maximal placeholder instead of allocating one per object
Lens: allocation · Source: Filament
Principle: When many objects need the same dummy content, such as zeros for a missing attribute, compute the largest size required and bind one shared buffer to all of them.
Why it is faster: Memory and upload volume drop from the sum of all sizes to the maximum. The number of driver allocations, often the slow part, drops to one. It is only valid while nobody writes to the shared data.
Applies elsewhere: Web / backend: One default avatar or empty-state object referenced everywhere. • Native / systems: Shared zero page, and immutable empty collections. • Audio / DSP / graphics: Default white texture, flat normal map, silent audio buffer. • Embedded: One constant zero block in flash as the source for all padding transfers.
Watch out: One accidental write corrupts every user, so keep the buffer read-only. Compute the maximum before the first binding.
Seen in Filament: 4aef84342 2021-06-10 The model loader shares one dummy buffer with the largest needed size; loading a car model on a Mali device went from 85 s to 35 s.

### filament-051 — Pass an offset pointer when taking a slice, not the whole string
Lens: allocation · Source: Filament · Also: Oxc
Principle: Some constructors first convert the complete source into a temporary object and then cut out the slice. In a loop over lines this copies the entire remaining text for each line. Build the slice from a start pointer and a length.
Why it is faster: The total copying falls from quadratic in the text length to linear. The two calls look nearly the same, so the defect shows up only with large inputs.
Applies elsewhere: Web / backend: Avoid re-encoding or splitting a full body per field; use views and offsets. • Native / systems: String views, spans and slices in parsers and tokenisers. • Audio / DSP / graphics: Read chunks of a sample file through an offset, not by loading it for each chunk. • Embedded: Parse in place with pointer and length on small heaps.
Watch out: A view must not outlive the source. Look for the same pattern in helper functions that accept whole strings. Test the last part against the node itself first, because most nodes fail there.
Seen in Filament: 820f551ee 2020-06-30 A string constructor taking position and length from a C string first built a string of the complete shader text for each line; passing the advanced pointer with the length removed that. • Also seen in Oxc (oxc-105): f43a92f247 2026-11-16 Compiles selectors into functions that read the list of ancestors by index. The message gives 59% less time for matching, 1 instead of 55 garbage collections, and 17% less time for a full run. Selectors without ancestors do not change.

### filament-055 — Give parallel writers their output slots with a prefix sum
Lens: concurrency · Source: Filament · Also: mold, Embree
Principle: When each input produces a known number of outputs, a running sum of the counts gives the exact position of each input's results. Workers can then fill one shared array with no lock, atomic counter or later merge.
Why it is faster: The scan is a cheap serial pass over small integers, and it replaces contention on a shared cursor. The output order is deterministic and the total size is known before allocation.
Applies elsewhere: Web / backend: Assemble a large response from parts rendered in parallel at known positions. • Native / systems: Parallel compaction, sparse matrix construction and radix sort. • Audio / DSP / graphics: Command buffers, instance data and GPU compute append without atomics. • Embedded: Lay out variable-length records for a scatter-gather DMA transfer.
Watch out: Counts must not change between the scan and the fill. Give jobs large enough ranges that they do not share cache lines at the borders. If counts are unknown, run a counting pass with the same test first, or keep its results as a bitmap.
Seen in Filament: b3d758f3b 2018-08-03 filament/src/RenderPass.cpp in the initial import stores summed primitive counts beside the renderables, sizes the command buffer from the last sum and lets jobs write at their own offset. • Also seen in mold (mold-004): 68fceadb7d 2026-08-23 Replaced 147,000 vectors holding 1.1 million relocations; the serial flattening had cost about 10 ms. • 19ae69dd61 2026-08-01 Had each producer report its exact count and write into its slice; a Firefox release link went from 0.483 s to 0.473 s. • 21042fa988 2026-08-23 Flattened per-file member lists into prefix-summed ranges, replacing a serial copy of about 10 ms. • a0d65078e0 2026-09-02 Wrote 3 million debug entries into prefix-summed ranges; the step went from 54 ms to 23 ms. • 3bb56a5d22 2026-09-02 Moved staged objects into arena ranges in parallel; integration went from 31 ms to 16 ms. • bfc1daf49c 2026-12-19 Reserved the full symbol array and filled 1.27 million entries in parallel, 101 ms to 27 ms. • Also seen in Embree (embree-074): d765d08617 2019-10-24 Replaced the shared atomic allocation of split triangles by a parallel prefix sum: "huge speedup as was primary bottleneck on large systems". • 5ca01d9d31 2015-10-06 Counts pairs of triangles in a first pass and places them by prefix sum in a second one.

### filament-058 — Spawn only one half when splitting a range and keep working on the other
Lens: concurrency · Source: Filament · Also: Rayon, Eigen
Principle: Recursive range splitting usually creates two child jobs and leaves the parent idle. Spawn a job for one half and loop on the other in the current job until the remainder reaches the grain.
Why it is faster: About half of the job objects, copies of captured state and queue operations disappear, and the current thread keeps its warm cache. The pieces remain the same, so load balancing is unaffected.
Applies elsewhere: Web / backend: Split a large asynchronous task by continuing with part of it instead of queueing everything. • Native / systems: Parallel quicksort: spawn the smaller side, loop on the larger. • Audio / DSP / graphics: Tile renderers and block-based encoders. • Embedded: Bounded stack use in recursive algorithms on small systems.
Watch out: The spawned half must be stealable immediately, and the parent must still count it before it is considered finished. Afterwards the caller can pop the queued half back if nobody stole it and call it directly, without completion flag or wait.
Seen in Filament: 5e2f73c74 2021-06-04 The parallel loop reuses the current job for the right half and spawns only the left one, halving the copies of the functor. • 665703dbd 2019-07-08 Creates linear jobs in reverse memory order, because the owner takes them last-in first-out, and runs the last piece inline. • Also seen in Rayon (rayon-059): b37d03a 2015-12-05 Built the first shared deque for join: the worker pushes the second closure, runs the first, then pops the second back and executes it directly if it was not stolen. • c69944a 2016-11-29 Restructured join around the same shape: push the right half, run the left half, then look at what is popped to see whether it is the right half. • Also seen in Eigen (eigen-108): 32df1b1046 2016-11-14 Schedules only one of the two recursive calls. The message says that this saves up to 50% of the overhead in scheduling. • 4a6ac97d13 2025-01-24 Added a parallel loop in the fork-join style, following a paper that its comment cites.

### filament-060 — Run other queued jobs while waiting for a job to finish
Lens: concurrency · Source: Filament · Also: Jolt Physics, Rayon, Box2D, ClickHouse, Lucene, ispc, Velox
Principle: A thread that waits for a group of jobs should take and execute pending jobs, and go to sleep only when no work is left. The waiting thread then acts as one more worker.
Why it is faster: Blocking wastes a core that is awake with warm caches, and it can deadlock pools in which jobs wait for other jobs. Working instead shortens the critical path. The waiter may, however, pick up a long unrelated job and return late.
Applies elsewhere: Web / backend: Drain other ready tasks in an event loop while a promise is pending. • Native / systems: Fork-join frameworks and parallel build systems. • Audio / DSP / graphics: The main thread joins culling and animation jobs at frame boundaries. • Embedded: Cooperative schedulers that run background tasks inside a delay.
Watch out: Do not hold locks while waiting this way, since the stolen job may need them. Limit nesting to protect the stack. Restrict helping to tasks of the awaited group, so that an unrelated long task cannot delay the return. Do not bind the coordinator role to one worker: whichever thread starts first can claim it with one compare-and-swap. Keep one of N tasks for the caller from the start: submit N - 1, and wait for all even if its own task fails. If the awaited task has not started, claim exactly that task with a flag and run it, not just any task.
Seen in Filament: 2df639133 2019-07-01 wait() processes jobs until the target finishes, then sleeps only if nothing is available. • cfb9c0322 2018-12-14 Keeps stealing while the system still has active jobs instead of sleeping after one failed attempt. • 902e7021f 2019-06-20 The image-based-lighting library uses the caller's job system instead of starting its own, so one pool serves both. • Also seen in Jolt Physics (jolt-071): 686ab6ab 2021-08-12 The barrier in JobSystemThreadPool.cpp of the initial import scans its jobs and executes the ones that are ready on the waiting thread, and sleeps on a semaphore only when nothing can be run. • Also seen in Rayon (rayon-060): 5ec3d60 2015-12-07 Changed join to steal other jobs while a stolen half is running elsewhere, where the thread used to block. • 36577d6 2017-09-25 Applied it across pools: a worker that hands work to another pool keeps processing its own pool and is woken when the result arrives, which also removed inter-pool deadlocks. • 9fa93e0 2023-02-26 Exposed the same step to users as yield_now and yield_local, so a long-running job can volunteer time to pending jobs. • Also seen in Box2D (box2d-072): 8c65dcb91a 2026-04-30 Workers race for the orchestrator slot, so a stalled worker 0 can no longer hold up the solver. The message calls this prevention of a theoretical deadlock. • ddfd9df727 2026-04-21 The built-in scheduler lets the main thread execute available tasks while it waits for the one it needs. • Also seen in ClickHouse (clickhouse-103): 01db674ab3 2026-12-01 Changes several places in the aggregator from running N tasks on the pool to forking N - 1. The changelog says tail latency falls on busy servers. • Also seen in Lucene (lucene-129): 60f3b25d06 2019-06-18 A search with a thread pool runs its last slice on the calling thread. • 62e08f5f4b 2024-07-04 The caller takes part in all tasks. The message says that searches may now be started from the same pool without the risk of a deadlock. • Also seen in ispc (ispc-069): cb7976bbf6 2011-09-30 The example task system for POSIX threads starts one worker fewer than there are cores, because the launching thread also runs tasks. While it waits, it takes tasks of its own group, or of another group if none of its own is left. • Also seen in Velox (velox-144): 8be2a9df52 2022-01-28 Adds AsyncSource: a background computation that the consumer runs on its own thread if the background has not begun; the background call then does nothing. If it has begun, the consumer waits. • 7740ffc40b 2026-01-08 Parallel build of a hash table: the main thread now takes part in the work instead of only waiting for the others.

### filament-063 — Run an urgently needed job on the waiting thread and cancel obsolete ones
Lens: concurrency · Source: Filament
Principle: If a thread needs a result whose job is still queued, waiting for a worker adds the whole queue delay. Take the job out of the queue and run it in place. Jobs whose owner has died should be skipped.
Why it is faster: The wait becomes the length of one job. Cancelling avoids spending worker time on results that nobody reads.
Applies elsewhere: Web / backend: Promote a lazy-loaded chunk when the user clicks it. • Native / systems: Work-stealing joins in fork/join pools. • Audio / DSP / graphics: Streaming textures or samples needed this frame. • Embedded: Poll the request directly when its deadline nears.
Watch out: Removal from the queue must be atomic with the worker’s pop. The caller must own any context that the job requires.
Seen in Filament: 083bff62e 2023-08-08 Takes an urgent shader compile out of the thread-pool queue and runs it on the caller. • 675d8bc5b 2026-02-05 Marks a destroyed program as cancelled, because prewarming it could mean five pipeline compilations.

### filament-067 — Delay reuse of ids until every reader has passed the epoch
Lens: concurrency · Source: Filament · Also: LMDB, .NET, CPython
Principle: A freed slot may still be referenced by a subsystem that has not processed the removal. Tag the slot with the current epoch, and recycle it only when all readers have announced a later one.
Why it is faster: Readers pay one store per pass, not a lock or a reference count per access. Subsystems may index by raw slot because it cannot change meaning under them.
Applies elsewhere: Web / backend: Delay deletion of old asset versions until clients move on. • Native / systems: Lock-free structures and read-copy-update. • Audio / DSP / graphics: Resources used by frames in flight. • Embedded: Deferred frees between interrupt and main loop.
Watch out: One stalled reader stops all reclamation. Bound the backlog, and unregister idle readers. List freed blocks per version and reclaim whole batches, counting roots that must survive a crash as readers. Two global epochs of distance are enough if each reader announces its epoch before reading. Mark a thread as absent while it blocks, or one sleeper stops all freeing.
Seen in Filament: 3969941f0 2026-07-15 Adds epoch-based reclamation to the entity manager, so component managers can track entities by raw index. • Also seen in LMDB (lmdb-037): b802bcf 2012-07-05 The page allocator takes a stored list only if its transaction is older than all readers and one more transaction behind, because the previous meta page may still be the one that survives a crash. • a35f9b2 2012-09-17 Made the scan for the oldest reader safe by giving idle readers the largest number. • Also seen in .NET (dotnet-234): cef61f9ca7 2026-02-20 Added epoch-based reclamation to the main runtime and used it for the bucket arrays of its general hash table. Before, readers had to switch their thread into a mode that holds up the garbage collector. • 17ca03d0e3 2026-02-26 Applied the same collector to the bucket arrays that a second kind of hash table leaves behind when it grows. • Also seen in CPython (cpython-142): 5903190727 2024-02-16 Added this scheme to the build without a global lock; the safe point is a check that the interpreter loop makes regularly. • ffcc450a9b 2024-03-05 Used it for the key tables of dictionaries that several threads can read. • c012c8ab7b 2024-03-06 Applied it to whole pages of the allocator: an empty page is not reused for other sizes or returned to the system until all threads have passed. • 113de8545f 2025-06-25 Takes the size of the waiting blocks into account, because freeing in batches by number alone could hold on to much memory.

### filament-068 — Control quality from measured time with a median, headroom and a low-pass
Lens: scheduling · Source: Filament
Principle: To hold a deadline, scale the workload by target over measured time, but filter the measurement first. A median over recent frames rejects spikes, a headroom margin leaves slack and a low-pass prevents oscillation.
Why it is faster: Pixel work is close to proportional to resolution, so a proportional controller converges fast. Raw frame times are noisy, and reacting to each one causes visible pumping and reallocations. The filters trade reaction time for stability.
Applies elsewhere: Web / backend: Adaptive bitrate selection and concurrency limits driven by latency. • Native / systems: Batch-size control in servers with a latency target. • Audio / DSP / graphics: Games, video encoders and synthesiser voice limits. • Embedded: Adjust sampling rate to the measured CPU load.
Watch out: Use GPU time, not wall time, or vertical sync hides the slack. Work that does not scale with resolution limits how far this can help.
Seen in Filament: b3d758f3b 2018-08-03 filament/src/View.cpp in the initial import takes the median of up to 30 frame times, applies a headroom ratio and an exponential low-pass, and clamps the resulting scale. • adbe3a75f 2018-11-19 Replaced the double-ended queue behind this history with a fixed array shifted by a small inline loop, since it holds only a few items.

### filament-070 — Size the worker pool after subtracting the threads that are always busy
Lens: scheduling · Source: Filament
Principle: Count the long-lived threads of the application, such as main and driver threads, and create workers only for the remaining cores. Where cores differ, pin the critical thread to a fast one.
Why it is faster: A worker too many preempts a thread on the critical path or gets preempted while holding a job others wait for. Fewer threads give the same throughput with less jitter. Pinning avoids migrations and slow cores but takes freedom from the scheduler.
Applies elsewhere: Web / backend: Set process counts of web servers with the proxy and database on the same host in mind. • Native / systems: Thread pools in applications that also run dedicated I/O or logging threads. • Audio / DSP / graphics: Game engines, audio workstations and video players. • Embedded: Assign one core to radio or control tasks and the rest to the application.
Watch out: Container limits make the reported core count misleading. Hard affinity can hurt when other programs compete; prefer priorities if it is not needed.
Seen in Filament: 3eceaf20a 2021-06-04 Reduced the pool to the core count minus two, reserving room for the user and backend threads, with at least one worker. • e624dff03 2018-12-10 Sets CPU affinity for job threads and places the driver thread on the last core, a fast one on these devices.

### filament-072 — Provide enough in-flight slots that the producer never waits for the oldest
Lens: scheduling · Source: Filament
Principle: A ring of reusable command buffers stalls when all are still in use by the device. Size it for the number of submissions per frame times the frames in flight, and block only when really none is free.
Why it is faster: With too few slots each submission waits for the GPU to finish an earlier one, which serialises both processors. Extra slots cost a little memory. The bound itself remains necessary to limit latency.
Applies elsewhere: Web / backend: HTTP pipelining and connection pool limits based on latency times throughput. • Native / systems: Queue depth for NVMe drives and asynchronous I/O. • Audio / DSP / graphics: Frames in flight, staging buffers and audio buffer counts. • Embedded: Use three or more DMA buffers when processing time varies.
Watch out: Too many frames in flight adds input lag. Separate the number of submissions from the number of queued frames.
Seen in Filament: 7cd5963d3 2021-06-08 Raised the number of in-flight command buffers from 3 to 10, shrinking a gap of 4.5 ms to 420 microseconds on Pixel 4, and logs stalls. • 0a305a710 2021-05-06 Stalls only when no command buffer is available, by keeping a count. • 714b431cf 2019-02-05 Requests one swap-chain image more than the minimum, so acquiring the next image does not wait.

### filament-073 — Spend a fixed time budget per frame on background jobs
Lens: scheduling · Source: Filament
Principle: Without a worker thread, long queues must run on the main thread. Run jobs until a small budget is used, always at least one, and let urgent requests jump the queue.
Why it is faster: The stall per frame is bounded, while the at-least-one rule guarantees progress. Spacing expensive items leaves frames in between to recover.
Applies elsewhere: Web / backend: Idle-callback style chunking on the main thread. • Native / systems: Incremental garbage collection and compaction. • Audio / DSP / graphics: Asset streaming, table rebuilds between audio blocks. • Embedded: Cooperative schedulers in a main loop.
Watch out: One oversized job still overruns the budget: split it. Completion takes more frames, so load screens may want a larger budget.
Seen in Filament: 38d8ebc67 2026-10-22 Async jobs get a per-frame budget, 2 ms by default, with at least one job per frame. • 592463308 2025-08-06 Compiles queued shaders one at a time, 16 ticks apart, where parallel compilation is missing; a program that is needed now is pulled from the queue at once.

### filament-075 — Average a 2x2 pixel block with screen-space derivatives before writing it
Lens: gpu-rendering · Source: Filament
Principle: Pixel shaders run in 2x2 blocks and the derivative instructions expose the difference to the neighbour in the block. Adding half of that difference with the right sign gives every pixel the block average, so a noisy effect can be box-filtered in the pass that produces it, without any texture read.
Why it is faster: The neighbour values are already in registers of the same block, so the filter costs two derivative instructions and a few multiply-adds instead of texture fetches in a later pass. The later blur can then skip every other sample. The trade-off is blockiness: the filter cannot cross the 2x2 boundary.
Applies elsewhere: Web / backend: WebGL and WebGPU post-processing where each extra pass costs a render-target switch. • Native / systems: Block-wise kernels in compute shaders: use subgroup or quad operations to share values instead of writing and re-reading memory. • Audio / DSP / graphics: Dithered shadows, screen-space reflections and volumetric lighting that already plan a denoise pass. • Embedded: Tile-based mobile GPUs, where removing texture reads directly reduces external memory traffic.
Watch out: Gate the average by a depth or normal difference so it does not bleed across edges. Derivative precision differs by vendor, so ask for the fine variant where one exists.
Seen in Filament: 4e8f323e4 2020-02-18 Added a 2x2 box blur in the ambient-occlusion pass from dFdx/dFdy, skipped across depth edges, which allowed the bilateral blur kernel to be halved. The effect went from 3.4 ms to 2.4 ms on Pixel 4; the smaller kernel also moved the Adreno GPU into direct rendering mode. Quality is reduced, but not severely.

### filament-077 — Let the fixed-function depth test skip pixels a full-screen pass does not need
Lens: gpu-rendering · Source: Filament
Principle: When a full-screen effect is meaningless on background pixels, do not test for them in the shader. Draw the covering triangle at the far plane with a comparison that fails where the depth buffer still holds its clear value.
Why it is faster: Hierarchical depth hardware rejects whole tiles before any shader is launched. A test in the shader still pays for launching the pixel, reading depth and running the 2x2 block at the pace of its slowest member. It requires the depth buffer to be attached to the pass.
Applies elsewhere: Web / backend: Push a selective predicate into the index so the application never receives rows it will throw away. • Native / systems: Skip empty blocks by their summary before running the per-item kernel. • Audio / DSP / graphics: Occlusion, depth of field, fog, deferred lighting and any pass that ignores the sky. Stencil works the same way for material masks. • Embedded: Use a hardware comparator or address filter to drop uninteresting events before they raise an interrupt.
Watch out: Writing depth or discarding pixels in the shader disables early rejection. Clear the target to the effect's neutral value, because skipped pixels are never written.
Seen in Filament: 1b41ef78c 2019-05-22 Draws the ambient-occlusion triangle at the far plane with a greater-than depth comparison, so skybox pixels are eliminated by hardware depth culling.

### filament-078 — Compute smooth effects at reduced resolution and rebuild edges when upsampling
Lens: gpu-rendering · Source: Filament
Principle: Effects that vary slowly can be evaluated at half width and height, then expanded with weights that compare low-resolution depth against full-resolution depth. The expensive kernel runs on a quarter of the pixels and the cheap reconstruction restores object edges.
Why it is faster: Cost is proportional to pixels times samples, and only the pixel factor is cut, by four. The working set shrinks by the same factor. The upsample is a handful of reads, but it is a fixed overhead that must stay well below the saving.
Applies elsewhere: Web / backend: Compute expensive recommendations per segment, then adjust per user with cheap features. • Native / systems: Solve on a coarse grid and interpolate with a guide field. • Audio / DSP / graphics: Occlusion, volumetrics, soft shadows, bloom and depth of field. • Embedded: Run a costly estimator at a low rate and correct its output with a cheap high-rate sensor.
Watch out: Thin geometry can vanish at low resolution and shimmer in motion. When all four weights are near zero, fall back to the nearest-depth sample.
Seen in Filament: 507aeb1e3 2019-05-22 Runs ambient occlusion at half width and half height with its own low-resolution depth pass, which also removed the coupling to the full-size depth buffer. • 62ff7b7d0 2020-05-21 Added an optional 2x2 bilateral upsample of the low-resolution occlusion buffer, weighted by depth, at about 2.0 ms at 250 MHz on Pixel 4. • d3f5164fc 2020-06-25 The rewritten depth of field works on half-resolution foreground and background layers; the message calls it an order of magnitude more efficient, at about 6 ms on Pixel 4.

### filament-079 — Fetch two kernel taps with one bilinear read placed between the texels
Lens: gpu-rendering · Source: Filament · Also: FidelityFX, Skia, Bevy
Principle: A bilinear read returns a weighted mean of adjacent texels. For two neighbouring taps with positive weights a and b, one read at the point b/(a+b) of the way between them, scaled by a+b, gives exactly the same sum. Precompute the merged offsets and weights once.
Why it is faster: The interpolation is done by fixed-function texture hardware that is idle under nearest sampling. Fetches and shader instructions almost halve in one dimension and drop to about a quarter in two. The limit is the precision of the hardware blend factor, typically 8 bits.
Applies elsewhere: Web / backend: WebGL blur filters, where the smaller loop also shortens shader compilation. • Native / systems: Image resizers that target GPU samplers or fixed-function scalers. • Audio / DSP / graphics: Gaussian blur, bloom, shadow filtering and downsampling chains. • Embedded: 2D blitters with bilinear scaling can apply small box and tent filters this way.
Watch out: Weights in a pair must have the same sign. Filtering must happen in linear colour, and depth, packed or integer formats cannot be interpolated.
Seen in Filament: 60b664d3b 2020-01-31 The separable Gaussian for refraction covers 17 taps with 9 linear reads per pass, driven by 5 coefficients stored as weight and offset. • 7bd0b45a2 2021-06-24 Reused the same linear-sampled separable blur for variance shadow maps, with filter widths up to 125 pixels. • 064ebd56e 2020-05-01 Reduced the depth-of-field kernel from 25 samples to 11 at very close quality by placing taps between texels. This is incompatible with dithering, which was removed. • 87fe48225 2020-02-13 On mobile, bloom upsampling uses 4 bilinear taps instead of a 9-tap tent, saving 30% of the GPU time of the upsampling and bringing bloom under 2 ms on Pixel 4. • b3d758f3b 2018-08-03 The low-quality shadow filter evaluates a 3x3 Gaussian with four hardware depth-comparison fetches whose offsets and weights are derived from the sub-texel position (shadowing.fs in the initial import). • f290742f1 2020-01-14 Separable Gaussian where each fetch covers two weights: 9 fetches give a 17-texel-wide kernel, 18 in total for 17x17. • 4821a95f1 2020-08-01 Catmull-Rom history filtering in temporal anti-aliasing is built from bilinear fetches. • 85ebd67a2 2026-01-07 The history filter goes to 5 taps by dropping the low-weight corner samples and renormalizing. • 9f62dc2f2 2023-08-24 Bloom downsampling uses 9 bilinear taps instead of 13, and the upsample is a 3x3 Gaussian from 4 taps. • Also seen in FidelityFX (ffx-036): 8370800 2020-03-06 ffx_spd.h offers a linear-sampler path for loading the source; its comment recommends it because one filtered sample for a 2x2 reduction is faster than four loads with manual averaging. • Also seen in Skia (skia-118): 52b9e815eb 2021-04-12 Reworked the GPU Gaussian blur to use linear sampling with computed offsets. The message says halving the texture reads should more than make up for the change from nearest to linear. • 5d627f3eba 2021-04-21 Removed the switch that could turn the optimisation off. • Also seen in Bevy (bevy-150): df31b808c3 2024-05-13 Uses this in the Gaussian blur of the depth of field effect. • bb0a82b9a7 2025-01-11 Filters light maps bicubically with four fetches instead of sixteen texels; two of the weight functions are approximations. The option is off by default.

### filament-080 — Use one small fixed kernel per pyramid level and map strength to level
Lens: gpu-rendering · Source: Filament
Principle: To offer blur of any strength, do not grow the kernel. Blur and halve repeatedly with the same narrow kernel, note that the effective width doubles with every level, and convert the requested strength to a fractional level at lookup time.
Why it is faster: The total cost of the pyramid is about 4/3 of its first level with constant work per pixel, while a direct kernel costs more taps as the width grows. The final lookup is one trilinear read. The available widths are fixed by the chain and values between levels are interpolated.
Applies elsewhere: Web / backend: Serve image previews and blurred placeholders from a prebuilt pyramid. • Native / systems: Scale-space analysis and multi-resolution smoothing of large grids. • Audio / DSP / graphics: Rough reflections and refractions, bloom, background blur and variance shadow filtering. • Embedded: User interface blur on weak GPUs, where one pyramid serves every panel.
Watch out: Bilinear magnification of a very small level looks blocky; use a smoother upsample for the last step. Bright isolated pixels flicker unless the first reduction limits them.
Seen in Filament: 60b664d3b 2020-01-31 Screen-space refraction moved to a fixed 17-tap kernel at each level and derived the level from roughness, reducing the taps per level significantly and making quality against speed a matter of tuning one kernel width.

### filament-081 — Fold position-dependent cubic and shadow filters into few bilinear fetches
Lens: gpu-rendering · Source: Filament
Principle: Filters whose weights depend on the sub-pixel position can also be merged: compute the weights analytically from the fractional coordinate, group adjacent texels with same-sign weights, and place one bilinear fetch at each group's centre of mass. Groups with negligible weight can be dropped and the rest renormalised.
Why it is faster: A 4x4 Catmull-Rom filter goes from 16 fetches to 9 exactly, and to 5 when the four small corner groups are dropped. For shadow maps the comparison sampler performs four depth tests per fetch, so a smooth 3x3 filter needs four fetches. The added arithmetic is cheap next to texture traffic.
Applies elsewhere: Web / backend: High-quality image zoom in WebGL viewers. • Native / systems: Volume and image resampling kernels on GPUs. • Audio / DSP / graphics: Temporal reprojection, video scaling, soft shadow edges and texture magnification. • Embedded: Display scalers that expose only bilinear hardware.
Watch out: Catmull-Rom has negative lobes, so clamp the result to avoid negative colours that feed back in temporal filters. Bilinear filtering of the source format must be supported.
Seen in Filament: 4821a95f1 2020-08-01 The temporal anti-aliasing history is resampled with a Catmull-Rom filter in 5 fetches, removing the corner samples of the 9-fetch version and dividing by the remaining weight. • b3d758f3b 2018-08-03 shaders/src/shadowing.fs in the initial import offers low, medium and high percentage-closer filters using 4, 9 and 16 hardware comparison fetches with weights and offsets derived from the fractional position.

### filament-082 — Downsample by picking one texel per block in a rotating pattern
Lens: gpu-rendering · Source: Filament
Principle: If a consumer already averages many samples of a reduced image, the reduction does not need to average. Copy one of the four source texels and vary which one with the pixel parity, so no direction is systematically favoured.
Why it is faster: One fetch replaces four, and the output contains only values that existed. For depth this avoids inventing surfaces between foreground and background, which averaging does. The individual texel is noisier, so it only suits consumers that integrate many of them.
Applies elsewhere: Web / backend: Sampled metrics: keep one representative trace per bucket instead of merging spans. • Native / systems: Building coarse levels for randomised estimators. • Audio / DSP / graphics: Depth and normal pyramids for occlusion, reflections and ray marching. • Embedded: Decimating redundant sensor channels by rotating which one is kept.
Watch out: Do not use it for conservative tests: hierarchical occlusion culling needs the true minimum or maximum of the block.
Seen in Filament: e4c6dcf3b 2019-05-29 The depth pyramid for ambient occlusion picks one of the four depth texels from the screen-space offset instead of averaging four fetches; the message cites literature showing no significant impact on the occlusion.

### filament-084 — Pre-scale a transform so its results need no early normalisation
Lens: gpu-rendering · Source: Filament
Principle: If a vector will be normalised at the last stage anyway, earlier stages only have to keep it in a safe range. Divide the transform by its largest column length once on the CPU, and drop the per-vertex normalisation.
Why it is faster: Normalisation costs a dot product, a reciprocal square root and three multiplies per vertex. A bounded input lets the final normalisation run in 16-bit arithmetic without overflow when squaring. One division per object replaces the work for all its vertices.
Applies elsewhere: Web / backend: Defer rounding and formatting to the final render of a value. • Native / systems: Batch vector maths: normalise once at the end of a transform chain. • Audio / DSP / graphics: Vertex shaders with skinning, and tangent-space lighting. • Embedded: Block floating point: one shared scale per buffer instead of per-sample normalisation.
Watch out: Interpolating vectors of different lengths weights them unequally, so under non-uniform scaling the shading differs slightly from the fully normalised version.
Seen in Filament: 1cde20d82 2018-10-18 Scales the normal matrix by the inverse of its largest column length on the CPU so the vertex shader avoids normalize() and the fragment shader can normalise in medium precision. The same is done for skinning bones.

### filament-086 — Compute the factor that can zero the result first, and skip the rest
Lens: gpu-rendering · Source: Filament · Also: Bevy
Principle: When a result is a product, evaluate the cheapest factor that is often zero before the expensive ones. If it is zero, the shadow lookup and the full material evaluation cannot change the answer.
Why it is faster: About half of the directions around a surface face away from a light, and those regions are spatially coherent, so whole groups of pixels take the same branch and the texture reads are truly avoided. When a branch is incoherent, the group runs both sides and the test is extra cost.
Applies elsewhere: Web / backend: Check permissions and feature flags before running expensive queries. • Native / systems: Bounding-box rejection before exact collision tests. • Audio / DSP / graphics: Lights, decals, clear-coat layers and fog volumes. • Embedded: Test a wake-up threshold before running a classifier.
Watch out: Subsurface and cloth models light surfaces that face away, so the shortcut must be disabled for them. Keep texture reads that need derivatives outside the branch.
Seen in Filament: f550fbaa4 2018-09-05 Computes the facing term first and skips shadow sampling and surface shading when it is not positive, controlled by a compile-time flag for material models where that is valid. • 3c42ace49 2020-05-07 Passes a bit mask of shadow cascades that contain visible shadows and samples a cascade only when its bit is set. • 1e1542fe1 2021-05-04 Skips environment samples with zero weight while prefiltering; the comment notes that the check is completely coherent. • f550fbaa4 2018-09-05 Skips the shadow lookup and lighting when NoL ≤ 0, unless the material can transmit light. • 324dcd3c8 2024-07-30 Returns from the fog function before any maths when the fragment is nearer than the fog start. • bfd1de809 2020-09-22 Contact tracing skips surfaces facing away and leaves the march at the first hit. • Also seen in Bevy (bevy-059): 25ee289f73 2026-12-01 Returns early outside the range of a rectangular light: 9.73 to 8.77 ms per frame in a scene with 28 such lights. • f5583afd26 2026-12-01 Skips the clearcoat integral for surfaces without a coat: 9.73 to 8.85 ms. • 0d6ecd4ffb 2026-12-15 Skips the reflection march for pixels faded out at the screen edge: a median of 1.076 to 0.812 ms, with small image differences stated in the message. • e5994a4e55 2024-02-25 Leaves out the bloom passes if the intensity is 0.

### filament-087 — Choose loop length per tile rather than per pixel
Lens: gpu-rendering · Source: Filament
Principle: Compute in a cheap pre-pass the largest demand inside each screen tile, spread it to neighbouring tiles that it can affect, and let every pixel in the tile run the same number of iterations.
Why it is faster: A GPU group runs as long as its longest member, so per-pixel iteration counts save little and add divergence cost. A tile-uniform count is coherent by construction. Tiles with nothing to do take a trivial path.
Applies elsewhere: Web / backend: Choose page size or batch size per shard from its measured load. • Native / systems: Adaptive integration that fixes the step count per cell block. • Audio / DSP / graphics: Motion blur, depth of field, screen-space reflections, variable-rate shading. • Embedded: Set encoder effort per macroblock row rather than per block.
Watch out: Visible seams appear when neighbouring tiles choose different counts; dilate the maximum and keep the normalisation independent of the count.
Seen in Filament: d3f5164fc 2020-06-25 Introduced depth of field with minimum and maximum blur per tile, dilated to neighbouring tiles. • 27c4174ab 2020-07-07 Changed ring density so samples fell from 25 to 21 on mobile and from 49 to 37 on desktop, and improved the fast path for simple tiles. The effect runs about 0.5 ms faster overall, with better quality. • a0c2edd1a 2021-03-25 Derives the ring count from the tile's kernel size, per tile rather than per pixel to avoid divergence. The gain is significant when the maximum ring count is large.

### filament-088 — Peel the first loop iteration when it has nothing to merge with
Lens: gpu-rendering · Source: Filament · Also: OpenBLAS
Principle: Loops that combine each step with the accumulated result need an empty initial state and a merge that does nothing on the first pass. Run the first step separately and let it write the accumulator directly.
Why it is faster: The initialisation and one full merge vanish, and the special case for the first step leaves the loop body, which also shortens every other iteration. It trades a few more instructions of code for less executed work.
Applies elsewhere: Web / backend: Joining strings with a separator: emit the first item before the loop. • Native / systems: Reductions such as minimum, maximum and union that lack a natural empty value. • Audio / DSP / graphics: Ring gathers, layered blending and temporal accumulation. • Embedded: Checksum and filter loops with a warm-up step.
Watch out: Handle an input of zero steps explicitly. For large bodies, check that duplicating the code does not hurt the instruction cache.
Seen in Filament: a59f4dd3f 2021-03-17 The outermost bokeh ring now writes the previous bucket directly, skipping one merge and the initialisation. A constant argument selects the behaviour, so the branch is resolved at compile time. • Also seen in OpenBLAS (openblas-038): 317ff27cda 2020-08-28 The POWER10 kernels use the instruction that writes a product for the first step and the accumulating one for the rest, so the accumulators need no clearing.

### filament-089 — Send a compact frame and derive the redundant vectors where they are used
Lens: gpu-rendering · Source: Filament
Principle: An orthonormal frame has only three degrees of freedom. Store it as a quaternion, or transmit a tangent with a sign, and rebuild the remaining axes with a cross product rather than storing and interpolating all of them.
Why it is faster: Vertex fetch and interpolator bandwidth are limited resources, while a cross product is a few arithmetic operations. Fewer varyings also mean less on-chip storage between the shader stages.
Applies elsewhere: Web / backend: Send identifiers and base values, and compute totals and labels in the client. • Native / systems: Store rotation as a quaternion in animation and physics state. • Audio / DSP / graphics: Normal-mapped meshes, instanced transforms and skinning palettes. • Embedded: Send three components of a quaternion over a slow radio link and derive the fourth.
Watch out: After interpolation the vectors are no longer orthogonal or unit length. Bake normal maps with the same convention or seams will show.
Seen in Filament: 3bd1afedb 2020-05-01 Sends the tangent and a sign as four components and computes the bitangent with a cross product in the fragment shader, saving four varying components. • b3d758f3b 2018-08-03 shaders/src/common_math.fs in the initial import stores the tangent frame of a vertex as one quaternion and expands it to normal and tangent with a few multiplies. • b3d758f3b 2018-08-03 common_math.fs decodes the frame from a quaternion attribute; the shader needs only one attribute for all three axes.

### filament-090 — Compute linear coordinates in the vertex stage and offsets in the sampler
Lens: gpu-rendering · Source: Filament
Principle: Anything that is linear across a triangle, such as scaled or shifted coordinates, can be calculated at its corners and interpolated. Constant texel offsets can be given to the fetch instruction instead of being added to coordinates.
Why it is faster: A full-screen pass has three vertices and millions of pixels, so one vertex instruction replaces millions. Interpolated coordinates also let some GPUs prefetch the texture before the shader starts. Interpolators are a limited resource, though.
Applies elsewhere: Web / backend: Evaluate CSS or canvas transforms per element rather than per point. • Native / systems: Hoist linear index computation out of inner loops by strength reduction. • Audio / DSP / graphics: Post-processing chains, particle quads and user interface rendering. • Embedded: Use DMA stride registers in place of address arithmetic in software.
Watch out: Interpolating large values in medium precision loses sub-texel accuracy. Constant offsets have a small permitted range.
Seen in Filament: dbe01d76a 2020-01-23 Moved a multiplication of coordinates by the resolution into the vertex shader. • 6a4792448 2020-08-10 Uses texture reads with constant offsets instead of computed coordinates; the message says it has a chance to be more efficient. • b3d758f3b 2018-08-03 main.vs computes the light-space position for the shadow lookup and passes it to the fragment shader.

### filament-091 — Compute in 16-bit floats and promote only coordinates and accumulators
Lens: gpu-rendering · Source: Filament
Principle: Make low precision the default and list the quantities that truly need 32 bits: texture coordinates, positions, matrices, depth and sums of high-range values. Reformulate the rest, for example by working on differences, so it fits the short format.
Why it is faster: Mobile GPUs execute 16-bit operations at up to twice the rate, use half the registers and can therefore keep more threads in flight. A few promoted variables keep the image correct without giving up the gain for the bulk of the shader.
Applies elsewhere: Web / backend: Quantise embeddings to 16 or 8 bits, but accumulate scores in 32 bits. • Native / systems: Mixed-precision solvers: low-precision factors, high-precision residuals. • Audio / DSP / graphics: Mobile shaders and neural post-processing; 16-bit samples with a 32-bit mix bus. • Embedded: Q15 data with a 32 or 64-bit accumulator.
Watch out: Desktop GPUs usually ignore the qualifiers, so errors appear only on phones. Test on real devices with bright and distant content.
Seen in Filament: 6a7b1e8cb 2019-06-05 Moved occlusion to a medium-precision sampler and linearised the depth difference directly, so the result fits medium precision. • b4a35c3ee 2020-07-30 Lowered the FXAA colour sampler from high to medium precision. • 4901f6f72 2018-12-14 Correction in the other direction: FXAA coordinates must be high precision, and a small bias against division by zero is lost in medium precision, so an explicit early exit is used. • 274e227f4 2021-04-06 Added missing high-precision qualifiers to coordinates, matrices and pixel positions used for noise, and noted that Adreno ignores qualifiers on struct members. • 9e19a1aca 2021-06-25 The running sum of the Gaussian blur must be high precision for high-dynamic-range and exponential shadow content. • 702f906d4 2021-06-28 Shadow sampling positions need high precision.

### filament-092 — Rewrite 1 − cos² as a squared cross product so half precision suffices
Lens: gpu-rendering · Source: Filament
Principle: One minus a squared dot product cancels catastrophically when the vectors are nearly parallel. For unit vectors the Lagrange identity gives the same value as the squared length of their cross product, which has no cancellation. The whole expression can then stay in 16-bit floats.
Why it is faster: Mobile GPUs run 16-bit arithmetic at up to twice the rate of 32-bit and use half the register space. The cross product adds a few operations, but avoids promoting the surrounding expression to full precision.
Applies elsewhere: Web / backend: Angle-between-vectors code on 32-bit floats in JavaScript typed arrays gets the same accuracy gain. • Native / systems: Prefer it when moving double code to float for wider SIMD. • Audio / DSP / graphics: Any specular lobe, spotlight cone or anisotropy term evaluated in half floats. • Embedded: Fixed-point or half-float maths on microcontrollers benefits from the missing cancellation.
Watch out: The identity holds only for normalized inputs, so interpolated normals must be renormalized first. The final division can still overflow half range: clamp it.
Seen in Filament: b3d758f3b 2018-08-03 The mobile GGX distribution uses |N×H|² for 1−NoH². The comment notes that computing it in highp would also work, but that this form “yields better performance, keeping all computations in mediump”. The result is clamped to the largest half value (brdf.fs in the initial import). • b3d758f3b 2018-08-03 shaders/src/brdf.fs in the initial import computes the GGX denominator on mobile from the cross product by Lagrange's identity. The comment says this gives better performance overall, by keeping all computation in medium precision.

### filament-093 — Replace a two-square-root expression with an interpolation between its exact endpoints
Lens: gpu-rendering · Source: Filament
Principle: When a costly function has simple closed forms at both ends of a parameter, blending these forms with that parameter can be a close enough stand-in. It is exact at both ends by construction.
Why it is faster: Square roots and divisions run on a narrow special-function unit on many GPUs. A linear blend is two or three multiply-adds on the wide arithmetic path. The cost is a bounded error in the middle of the range.
Applies elsewhere: Web / backend: Easing or scoring curves evaluated per item can use endpoint blends. • Native / systems: Model-fitting inner loops can swap a transcendental for an endpoint-exact blend. • Audio / DSP / graphics: Compressor gain curves, BRDF terms and panning laws have simple endpoint forms. • Embedded: Avoids software square roots on cores without a floating-point square-root unit.
Watch out: Compare images or error curves over the whole domain. The error is largest in the middle, where many inputs live.
Seen in Filament: b3d758f3b 2018-08-03 brdf.fs ships the correlated form with two square roots and a “fast” form based on mix(); the clear-coat lobe uses the even simpler 0.25/LoH² visibility.

### filament-094 — Fit a low-degree polynomial that keeps the exact roots and endpoints
Lens: gpu-rendering · Source: Filament · Also: FidelityFX, r8brain-free-src
Principle: Replace a transcendental function over a bounded domain with a short polynomial. Factor in the known roots, so the fit is exactly zero where the function must be zero, and take the squared argument when the function is even.
Why it is faster: Two or three multiply-adds replace sine, arc cosine or logarithm calls. Exact roots matter more than average error in filters, because a non-zero tail leaks energy; working on the squared distance also removes a square root.
Applies elsewhere: Web / backend: Animation easing and map projections with a bounded domain. • Native / systems: Vectorized kernels where library calls block SIMD. • Audio / DSP / graphics: Window functions, resampling kernels and oscillators. • Embedded: Removes the maths library from the hot path.
Watch out: State the domain and clamp to it: polynomials diverge outside. When data is baked with one mapping and read with another, fit both sides together.
Seen in Filament: 92b2dd835 2020-03-29 Degree-1 arc cosine: (−0.1565827·|x| + 1.570796)·sqrt(1−|x|), maximum absolute error 9.0e-3. • b29311f23 2020-04-15 Adds a variant for inputs known to be positive, which drops the reflection for negative values. • a924fbb49 2019-12-14 Maps roughness to a mip level with a quadratic, max·r·(1.686−0.686·r); the baking tool uses the matching inverse, so storage and lookup agree. • 85ebd67a2 2026-01-07 Temporal upscaling evaluates Lanczos-2 as a polynomial of the squared distance. • c89ec0254 2026-10-19 Refits it with exact roots at 1 and 2; the project’s notes give the maximum error going from 0.049 to 0.029. • Also seen in FidelityFX (ffx-050): a3b53ee 2021-07-13 ffx_fsr1.h, spatial upscaling: a Lanczos-2 approximation without sine, reciprocal or square root, with an adjustable negative lobe. • c8fc17d 2022-06-20 ffx_fsr2_sample.h carries the same approximation over to the temporal upscaler. • ea97a11 2022-09-05 v2.1 made the kernel selectable among reference, table and approximation, and builds upsampling with the approximation. • Also seen in r8brain-free-src (r8brain-017): 0735159a11 2013-09-28 Replaced the series for the Bessel function in the filter window by two fixed polynomials that meet at 3.75. The message says filter calculation became 8 times faster. • cb2abb9977 2026-09-30 Fitted this function again, together with new exponential and logarithm functions. The message gives a factor of 1.5 to 3 for filter calculation on 64-bit platforms, depending on the compiler.

### filament-096 — Split an early-exit shader into two passes when the compiler flattens the branch
Lens: gpu-rendering · Source: Filament
Principle: Some shader compilers turn an early return into a select and run both sides for every pixel. Do the cheap classification in a first pass that writes depth, then run the expensive shader in a second pass limited by the depth test.
Why it is faster: Fixed-function depth rejection happens before the fragment shader is scheduled, so rejected pixels never pay for the long path. The extra full-screen pass is worth it only when the branch was really being flattened.
Applies elsewhere: Web / backend: WebGL full-screen effects on phones can use the same depth mask. • Native / systems: In compute, classify tiles into two lists and dispatch each with its own shader. • Audio / DSP / graphics: Upscaling, anti-aliasing and denoising passes with a cheap flat case. • Embedded: Tile-based GPUs keep the depth in tile memory, so the mask is almost free.
Watch out: Measure per vendor and gate it. Writing depth or using discard in the expensive pass disables early rejection.
Seen in Filament: f4ef28390 2021-09-07 Splits the FSR upscaler on Adreno GPUs: “from 5ms to 1.3ms on Pixel4”. It is a per-driver workaround because it costs time on GPUs that branch properly.

### filament-097 — Test local contrast first and run the heavy filter only on edges
Lens: gpu-rendering · Source: Filament
Principle: Edge-aware filters matter only where there is an edge. Read a few luma taps, compare the local gradient with a threshold, and return the plain bilinear sample in flat areas.
Why it is faster: Most pixels in typical images are flat, so most invocations stop after a handful of fetches. Reusing the classification fetches in the full path keeps the edge case from paying twice.
Applies elsewhere: Web / backend: Skip expensive diffing when a cheap hash or size check shows no change. • Native / systems: Image pipelines can classify blocks before running a denoiser. • Audio / DSP / graphics: Upscaling, sharpening, transient detection before a detailed analysis. • Embedded: Motion detection on a low-resolution frame before full processing.
Watch out: The branch must be a real branch on the target compiler. Neighbouring pixels in one quad or wave share the cost, so noisy images gain less.
Seen in Filament: c11364b89 2021-09-01 Adds the mobile version of the FSR upscaler: five luma taps, and return the centre when the squared gradient is below 1/64. • 00d36110d 2021-09-01 Integrates it with 16-bit floats: “78% reduction in execution time (i.e. 4.6x performance improvement). We see the EASU go from 4.2ms to 0.9ms”, with a slight quality loss. • 48a2c6483 2025-01-25 Adds SGSR upscaling, which exits early below an edge threshold and works on one luma gather.

### filament-098 — Read a 2x2 block of one channel with a single gather
Lens: gpu-rendering · Source: Filament · Also: FidelityFX
Principle: When a shader needs raw values of one channel from neighbouring texels, a gather instruction returns four of them at once. Use it for luma, depth and shadow neighbourhoods.
Why it is faster: The sampler already reads a 2x2 footprint for bilinear filtering; a gather returns it unfiltered. Fetch instructions drop up to four times, and the four values arrive already packed for vector arithmetic.
Applies elsewhere: Web / backend: WebGL 2 lacks the call but WebGPU has it for post-processing. • Native / systems: Compute-shader image processing on single-channel data. • Audio / DSP / graphics: Depth-aware blur, edge detection, shadow filtering. • Embedded: Check the driver: mobile parts vary in speed and correctness.
Watch out: Texel order differs from reading order, and rounding at texel edges can select a neighbouring block; sample exactly at the corner. Keep a fallback for bad drivers.
Seen in Filament: c11364b89 2021-09-01 The mobile upscaler reads its 12-tap neighbourhood with gathers and packs values in pairs. • 48a2c6483 2025-01-25 SGSR uses one gather on luma for its edge test. • 9dd8684df 2026-11-06 Adds a specialization constant that replaces gather with texel fetches on PowerVR Vulkan drivers, described as having broken support. • Also seen in FidelityFX (ffx-040): a3b53ee 2021-07-13 ffx_fsr1.h: the 12-tap upscaler uses 4 gathers per channel, documented as reducing position computation and giving a free conversion to structure of arrays. • 840f32d 2020-05-07 ffx_cacao.hlsl: depth preparation, normal reconstruction and the importance map read their depth or occlusion neighbourhoods with gathers.

### filament-099 — Pack the guide signal next to the filtered value so later passes read one texture
Lens: gpu-rendering · Source: Filament
Principle: Edge-aware blur and upsampling need a guide such as depth for every tap. Quantize it into spare channels of the texture being filtered, so one fetch returns both.
Why it is faster: It halves the fetches in every following pass. Both values share a cache line, and the guide only needs enough precision to detect edges.
Applies elsewhere: Web / backend: Keep the sort key beside the value in an index page. • Native / systems: Interleave the predicate field with the payload when both are always read. • Audio / DSP / graphics: Bilateral filters, joint upsampling, denoisers guided by depth or normals. • Embedded: One transfer per tap saves bus traffic.
Watch out: Channels packed as two halves of a number cannot be linearly filtered. Check that the guide’s quantization step is smaller than the edge threshold.
Seen in Filament: 62ff7b7d0 2020-05-21 Stores depth in the green and blue channels beside occlusion in an 8-bit RGB target; the bilateral blur and the bilateral upsample read only that texture. • 3a9d4c7c7 2020-02-20 Packed the linearised depth in the green and blue channels of the occlusion texture, so blur passes read one texture and never linearise. Saved about another 16%, bringing the effect to roughly 2 ms on Pixel 4 at 1080p. • 4738e93b8 2019-02-20 Stored the cloth reflectance term in the unused third channel of the existing two-channel lookup table instead of evaluating or storing it separately. • e5bfe81d0 2021-03-29 Depth of field uses one low-resolution colour source for foreground and background, and a single circle-of-confusion texture reduced from two channels to one with a texture swizzle, to save bandwidth.

### filament-100 — Compute the difference directly instead of converting two values and subtracting
Lens: gpu-rendering · Source: Filament
Principle: If a filter compares two values after a non-linear conversion, derive the closed form of the converted difference. Terms that depend only on the centre value become a constant for the whole kernel.
Why it is faster: Two large, similar numbers no longer cancel, so the maths fits in 16-bit floats, and each tap saves part of a conversion.
Applies elsewhere: Web / backend: Compare timestamps or prices in relative form before formatting. • Native / systems: Error norms between nearly equal states in simulation codes. • Audio / DSP / graphics: Bilateral filters, contact shadows, loudness differences in decibels. • Embedded: Avoids 32-bit emulation for sensor difference checks.
Watch out: The raw difference must itself be computed in enough precision: subtract before narrowing.
Seen in Filament: 6a7b1e8cb 2019-06-05 The bilateral blur linearizes only the depth difference with a constant for the centre sample, so medium precision is enough; the centre tap is handled on its own.

### filament-101 — Reduce a control map to tiles and choose the cheapest kernel per tile
Lens: gpu-rendering · Source: Filament
Principle: Variable-radius effects have large regions where the radius is zero or constant. Build a low-resolution map with the minimum and maximum of the control value, widen it by the largest reach, and select a fast path per tile.
Why it is faster: One fetch from the tile map replaces a full gather in sharp or uniform regions. The reduction costs a fraction of a pass because it halves size at each step.
Applies elsewhere: Web / backend: Per-chunk minimum and maximum let a query skip chunks. • Native / systems: Zone maps over arrays avoid scanning blocks that cannot match. • Audio / DSP / graphics: Depth of field, motion blur, light culling, noise gating by block. • Embedded: Skip processing of quiet blocks with a small summary buffer.
Watch out: The tile map must be dilated by the maximum reach, or blur from a neighbouring tile gets cut off at the tile border.
Seen in Filament: d3f5164fc 2020-06-25 New depth of field at half resolution with a mipmapped circle of confusion, min/max tiles and a dilate pass before the ring gather. • 27c4174ab 2020-07-07 Builds the tiles by successive min/max reduction and picks sample counts by ring: 21, 37 or 57 samples for 3, 4 or 5 rings, with 3 rings on mobile.

### filament-103 — Gate rare features with a specialization constant so they compile to nothing
Lens: gpu-rendering · Source: Filament
Principle: Instead of a uniform branch or a precompiled variant per feature, use a constant that is set when the pipeline is created. The compiler removes the dead side, and the package holds one shader.
Why it is faster: The disabled feature costs no instructions, registers or uniform reads. Unlike preprocessor variants, the number of shipped binaries does not double per feature; the cost moves to one more pipeline compile when the value changes.
Applies elsewhere: Web / backend: Build-time feature flags let bundlers drop code. • Native / systems: Template parameters or JIT constants for rarely changed settings. • Audio / DSP / graphics: Quality tiers, optional lobes, debug overlays. • Embedded: Compile-time configuration removes unused drivers.
Watch out: Changing the value triggers a pipeline compile, which can hitch: set it from scene content that changes rarely, and compile ahead.
Seen in Filament: 14ddf7cda 2026-08-10 Extra directional lights sit behind a constant that is false by default, “in which case this function compiles away entirely”. • f7538342d 2023-05-09 One blur material with specialization constants replaces eight separate ones. • 9dd8684df 2026-11-06 Selects the texel-fetch fallback for gather through a constant, so other GPUs pay nothing.

### filament-105 — Fetch morph targets on the GPU by vertex index instead of rewriting vertex buffers
Lens: gpu-rendering · Source: Filament
Principle: Store all deltas once in a texture array indexed by vertex and target. Each frame, upload only the weights and let the vertex shader sum the targets whose weight is non-zero.
Why it is faster: Per-frame traffic falls from every vertex to a few weights, and the number of targets is no longer limited by vertex attributes.
Applies elsewhere: Web / backend: Animate WebGL characters without re-uploading geometry. • Native / systems: Send parameters rather than results across any slow link. • Audio / DSP / graphics: Facial animation, shape keys, wavetable blending. • Embedded: Saves bus bandwidth between CPU and GPU memory.
Watch out: Vertex texture fetch is slow on some older mobile GPUs. The result is recomputed in every pass, so many shadow passes can make pre-skinning cheaper.
Seen in Filament: 6805940bb 2022-01-13 Moves morphing to the GPU with position and tangent deltas in texture arrays. • 4060b558c 2022-01-25 Reads only the needed component of the weights, and stops clearing a staging buffer that is fully overwritten.

### filament-106 — Keep the common case in fixed-size attributes and flag overflow with a sign
Lens: gpu-rendering · Source: Filament · Also: Oxc
Principle: Most items fit in a small fixed record. Store the rare longer ones in a side table and signal them through a value that the common case never takes, such as a negative weight.
Why it is faster: The usual vertex pays one predictable comparison and no extra fetch, and no additional attribute is needed for the flag or the offset.
Applies elsewhere: Web / backend: Small inline arrays with a pointer to overflow in documents. • Native / systems: Small-buffer optimization in strings and vectors. • Audio / DSP / graphics: Skinning, per-pixel light lists, sparse mixing matrices. • Embedded: Compact records with an escape value.
Watch out: The sentinel must be impossible in normal data: watch for negative zero and for quantized formats without a sign. The key of the side table can be a position that the record already holds.
Seen in Filament: 5d3043562 2023-09-21 Supports more than four bones per vertex: a negative last weight points to a list in a texture. Position, normal and tangent are skinned together so the index and weight fetches are shared. • Also seen in Oxc (oxc-084): 8dd76e4780 2024-08-06 Uses the same idea for lines with Unicode characters in source maps: the column table lies apart and the line itself holds only a reference. • 1886a5b838 2024-01-13 Takes the decoded text of strings with escapes out of the token and stores it in a map keyed by the start of the token, 16 to 12 bytes per token.

### filament-107 — Jitter sample positions per pixel and let a later filter remove the noise
Lens: gpu-rendering · Source: Filament
Principle: Under-sampling along a ray or spectrum gives visible bands. Shift the start of each pixel’s samples by a cheap screen-space noise, so that error becomes high-frequency noise that temporal or spatial filtering averages out.
Why it is faster: Few samples per pixel cover the interval collectively. The noise costs a few multiply-adds, while doubling the sample count doubles the fetches.
Applies elsewhere: Web / backend: Spread polling or cache expiry with jitter instead of polling faster. • Native / systems: Stochastic rounding and sampling profilers use the same trade. • Audio / DSP / graphics: Volumetric fog, soft shadows, reflections, dither in audio quantization. • Embedded: Dithering raises the effective resolution of a slow converter.
Watch out: Without a filter afterwards the noise stays visible. Animate the pattern only when temporal accumulation is active.
Seen in Filament: 15899af7c 2022-01-19 Offsets the screen-space reflection ray start with interleaved gradient noise. • ad2c291d4 2026-01-06 Dispersion samples four wavelengths, and the jitter fills the spectral gaps between them. • 9bd368489 2021-07-08 Transparent shadow casters discard fragments against gradient noise, so an ordinary depth map can hold partial coverage.

### filament-108 — Round pyramid sizes so every level halves exactly
Lens: gpu-rendering · Source: Filament · Also: Bevy
Principle: Choose the base size as a multiple of 2 to the number of levels. Then each texel of a level covers exactly 2x2 texels below, and one centred bilinear fetch is a true average.
Why it is faster: It removes the extra taps and the edge handling needed for odd sizes, and stops the image from shifting between levels, which would flicker as resolution changes.
Applies elsewhere: Web / backend: Generate thumbnails from sizes that divide evenly. • Native / systems: Multigrid and wavelet codes pick sizes with enough factors of two. • Audio / DSP / graphics: Bloom, depth of field, mip generation, octave decimation. • Embedded: Choose buffer lengths that suit the decimation chain.
Watch out: The rounded buffer has a slightly different aspect ratio: map coordinates in normalized units so the effect lines up. In a pyramid of minima or maxima, rounding the size up keeps every cell a true bound, and queries must use the rounded size.
Seen in Filament: 27c4174ab 2020-07-07 Rounds depth-of-field buffers so that four mip levels are clean. • 9f62dc2f2 2023-08-24 Rounds bloom sizes to multiples of 16, and applies the threshold and firefly reduction only on the first level. • Also seen in Bevy (bevy-016): 2d4bf0cfc5 2026-01-20 Changes the read function of the depth pyramid in this way and names correctness as the reason: the old pyramid was conservative only for sizes that are powers of two. The message calls the result more conservative than exact 3×3 handling.

### filament-109 — Find the lights for a pixel with a direct 3D grid index
Lens: gpu-rendering · Source: Filament
Principle: Divide the view volume into cells, screen tiles by logarithmic depth slices, and store for every cell an offset and counts into a shared index list. The pixel computes its cell with a few multiplies and one logarithm.
Why it is faster: Each fragment shades only nearby lights rather than all of them. The lookup is one small packed record, and logarithmic slices keep cells close to cubic at any distance.
Applies elsewhere: Web / backend: Spatial grid index for map markers. • Native / systems: Uniform-grid neighbour search in simulations. • Audio / DSP / graphics: Many-light rendering, decals, reflection probes, spatial audio sources. • Embedded: Fixed-size tables keep memory bounded.
Watch out: Cells need conservative light bounds or lights pop at borders. Plan what happens when the index list overflows.
Seen in Filament: b3d758f3b 2018-08-03 light_punctual.fs in the initial import computes the froxel index with reciprocal multiplies and a log2 depth slice, and unpacks an offset with two 8-bit counts. • edfd06eae 2023-05-22 Reads the froxel data from uniform buffers and stops using textures for it. • 88fa99d78 2025-08-22 Sizes the record buffer from the device limit, which doubles the average from 4 to 8 lights per froxel. • 05a619844 2025-08-24 Caps lights at 255 so the per-cell clamp goes away, and forces the entry count to a multiple of 16 so loops vectorize.

### filament-110 — Use a 1D table when the function acts on each channel alone
Lens: gpu-rendering · Source: Filament
Principle: A 3D colour table is needed only if channels interact. When the configured operations are all per channel, detect that on the CPU and bake a small, longer 1D table.
Why it is faster: The table falls from N³ to N entries, so it is quicker to generate, fits in the texture cache and can afford more resolution.
Applies elsewhere: Web / backend: Replace a composite-key cache by one cache per independent part. • Native / systems: Factor lookup tables when the inputs do not interact. • Audio / DSP / graphics: Tone curves, gamma, per-band gain. • Embedded: Large flash savings from small tables.
Watch out: One cross-channel step such as saturation or gamut mapping makes the shortcut wrong. Decide from the configuration, not by comparing samples.
Seen in Filament: 4fbfd1b8c 2025-03-13 Generates a one-dimensional look-up table for colour grading when the settings allow it.

### filament-111 — Accumulate angular coverage in a bitmask and count bits
Lens: gpu-rendering · Source: Filament
Principle: Quantize the domain into 32 sectors. Each sample sets the sectors it covers with OR, so overlaps count once, and the covered fraction is a population count.
Why it is faster: One 32-bit register replaces sorting or tracking intervals. OR and bit count are single operations, and it handles gaps behind thin objects that a single maximum horizon cannot represent.
Applies elsewhere: Web / backend: Track received chunks or busy calendar slots with bit masks. • Native / systems: Free-slot maps and coverage tests in rasterizers. • Audio / DSP / graphics: Ambient occlusion, occlusion culling, voice allocation. • Embedded: Sector maps from a rotating range sensor.
Watch out: A shift by the full word width is undefined in most languages, so handle a full span. Quantization to 32 steps needs jitter to hide bands.
Seen in Filament: ff394f7c1 2025-08-26 Adds the visibility-bitmask method to ground-truth ambient occlusion with 32 sectors. • fe474a9d7 2025-05-16 The horizon-based version it extends.

### filament-112 — Filter the source once so that each consumer takes a few samples
Lens: gpu-rendering · Source: Filament
Principle: When many pixels need a wide average of the same map, blur the map in a separate pass. This requires a representation that can be averaged linearly, such as statistical moments in place of raw depths.
Why it is faster: The wide kernel is paid once per map texel with a separable blur, not once per screen pixel with random reads. Screen shading becomes a handful of filtered fetches.
Applies elsewhere: Web / backend: Materialized aggregates in place of scanning rows per request. • Native / systems: Summed-area tables and prefix sums. • Audio / DSP / graphics: Soft shadows, glossy reflections, reverberation with precomputed responses. • Embedded: Precompute calibration averages offline.
Watch out: It loses when few pixels read a large map. Moment methods leak light where depths overlap; exponential warps reduce that but need 32-bit or careful 16-bit range.
Seen in Filament: 4dcdb4034 2026-07-14 Contact-hardening shadows from exponential variance maps: 5 fetches in place of 16+16. The message says it “improves performance significantly on the shadow sampling side”, while making the map is typically 2 to 4 times slower. • b3d758f3b 2018-08-03 Image-based lighting samples a prefiltered environment and a 2D table for the BRDF part instead of integrating per pixel (light_indirect.fs).

### filament-113 — Replace a low-frequency lookup by a short polynomial in the direction
Lens: gpu-rendering · Source: Filament
Principle: A signal that is smooth over the sphere is described well by a few spherical-harmonic coefficients. Precompute them once and evaluate a small polynomial per pixel.
Why it is faster: Nine colour coefficients and a few multiply-adds replace a filtered cube-map fetch. The number of bands is a compile-time constant, so low-end devices pay for four terms only.
Applies elsewhere: Web / backend: Send a few coefficients instead of a lookup image. • Native / systems: Low-rank or basis compression of smooth fields. • Audio / DSP / graphics: Diffuse lighting, ambisonic audio, head-related filters. • Embedded: A few constants fit in registers, with no texture memory.
Watch out: Strong directional light rings and can go negative: window the coefficients and clamp.
Seen in Filament: b3d758f3b 2018-08-03 light_indirect.fs evaluates diffuse irradiance from pre-scaled spherical-harmonic coefficients, with the band count fixed at compile time.

### filament-114 — Compute shared geometry and derivatives once for all layers
Lens: gpu-rendering · Source: Filament
Principle: Multi-layer or multi-wavelength evaluation repeats most of its setup. Pull the common terms, angles, derivatives and entry points out of the per-layer code, and issue all texture reads together.
Why it is faster: It removes duplicate arithmetic, and grouped fetches let the GPU overlap their latencies instead of stalling after each one.
Applies elsewhere: Web / backend: Fire independent requests in parallel after a common setup. • Native / systems: Software prefetch: compute all addresses, then load, then process. • Audio / DSP / graphics: Layered materials, multi-band filters sharing one analysis. • Embedded: Queue transfers in one batch before processing.
Watch out: Holding all results raises register use; too much lowers the number of threads a GPU can run. Keep the group small.
Seen in Filament: ad2c291d4 2026-01-06 Dispersion shares the entry geometry and one absorption length among four wavelengths, uses precomputed 3x3 colour matrices and issues its fetches back to back, called “key to performance”. • d49441487 2026-10-15 Shares the derivative-based normal filtering between the base and clear-coat lobes, and computes the reflected vector only when needed.

### filament-115 — Convert relaxed-precision maths to real 16-bit types
Lens: gpu-rendering · Source: Filament
Principle: Precision hints are ignored by some targets. Where the language has true half types, lower the hinted operations to them in the shader toolchain and clean up the conversions afterwards.
Why it is faster: Half arithmetic doubles throughput on many mobile GPUs and halves register use, which allows more threads in flight.
Applies elsewhere: Web / backend: WebGPU shader-f16 for inference and image work. • Native / systems: Half or bfloat16 in machine-learning kernels. • Audio / DSP / graphics: Colour maths, filters, denoisers; keep positions at 32 bits. • Embedded: Smaller types save memory traffic too.
Watch out: Positions, depth and texture coordinates for large textures need 32 bits. Bit-level float tricks break when the width changes.
Seen in Filament: efec4e1ad 2022-05-04 Adds the relaxed-to-half pass for Metal, followed by simplification, redundancy elimination and dead-code removal. • 6a7b1e8cb 2019-06-05 Reworks the bilateral weight so that medium precision is sufficient. • 4522ce342 2021-09-03 Replaces bit-trick reciprocal and square-root approximations with the native functions on mobile, since the integer tricks do not work in medium precision.

### filament-116 — Take a large reduction with a hardware blit before running a wide filter
Lens: gpu-rendering · Source: Filament
Principle: When a source is much larger than the first level a filter needs, first reduce it with the fixed-function copy that scales, then apply the quality filter to the small image. The filter then works at the scale it was designed for.
Why it is faster: A wide downsampling filter at a high ratio reads texels that lie far apart and wastes the texture cache. The blit reads each region once through dedicated paths. The first reduction is a plain bilinear one, which is less accurate but mostly hidden by the filter after it.
Applies elsewhere: Web / backend: Decode JPEG at a reduced scale, then resize precisely to the thumbnail size. • Native / systems: Pre-aggregate with a cheap pass before an exact but slow summarisation. • Audio / DSP / graphics: Bloom, exposure metering, glare and background blur. • Embedded: Use the camera or display scaler to shrink frames before software vision code.
Watch out: Too strong a first reduction aliases bright details and makes them flicker. Check that the blit path supports the format without a conversion.
Seen in Filament: 2a1cbe67c 2020-02-11 Bloom first scales the image to quarter resolution with a blit when the reduction is larger than 2x, saving about 1 ms on Pixel 4.

### filament-117 — Run a per-pixel post-process while the image is still in tile memory
Lens: gpu-rendering · Source: Filament
Principle: On tile-based GPUs, a pass that reads only the pixel it writes can be a subpass that fetches the current framebuffer value. The intermediate image then never has to be written to main memory and read back.
Why it is faster: External memory traffic is the main cost in time and energy on mobile GPUs, and a high-dynamic-range target needs twice the bandwidth of the final one. The fetch reads on-chip tile storage. It works only for effects with no access to neighbouring pixels.
Applies elsewhere: Web / backend: Fuse streaming transforms so records are not written to storage between stages. • Native / systems: Loop fusion and cache blocking: finish all per-element stages while the block is in cache. • Audio / DSP / graphics: Tone mapping, colour grading, deferred lighting and vignette on phones. • Embedded: Process a scan line in tightly coupled memory before sending it to external RAM.
Watch out: Any later effect that needs neighbours or the unmodified image forces the store anyway. Measure per vendor, as the second evidence item shows.
Seen in Filament: 29db39b6a 2020-05-15 Performs tone mapping as a subpass through framebuffer fetch, so the high-dynamic-range buffer is never stored to or loaded from main memory. • afaac3f18 2020-08-12 Counter-example: the same path was built for use together with temporal anti-aliasing but left disabled, being about 0.5 ms slower on Qualcomm hardware. • 29db39b6a 2020-05-15 Runs colour grading as a subpass when no other effect needs neighbouring pixels. • e7250571e 2020-10-19 Adds a subpass parameter type to the material system. • 11a1b31a4 2021-10-05 Does the HDR-aware multisample resolve as a subpass: compress before the resolve, uncompress after. • 9410fc882 2026-12-11 Writes the colour attachment back unchanged in the colour-grading subpass, because an undeclared output could corrupt it.

### filament-118 — Attach a single-sample target and let the GPU resolve multisampling on tile store
Lens: gpu-rendering · Source: Filament · Also: Mesa
Principle: Rather than storing a multisampled image and running a separate resolve, declare a multisampled rendering mode for a single-sample texture. The samples then exist only in on-chip memory and are averaged as the tile is written.
Why it is faster: The multisampled image is several times larger than the resolved one, and an explicit resolve writes and rereads all of it. With an implicit resolve only the final image crosses the memory bus. The individual samples are lost, so no later pass can read them.
Applies elsewhere: Web / backend: WebGL2 cannot express this directly; prefer the browser's own antialiased canvas when it suffices. • Native / systems: Reduce data in the worker that produced it rather than shipping raw parts to a central merge. • Audio / DSP / graphics: Forward renderers on mobile and VR with 4x multisampling. • Embedded: Average oversampled ADC data in the peripheral instead of storing every sample.
Watch out: Verify that the fast path is active: an extension check that fails quietly still renders correctly, only slower. A plain copy can join the producing pass in the same way if size, format and sample count agree.
Seen in Filament: c0e63b24c 2019-02-22 Reworked the driver interface so that a multisampled target can own a single-sample texture and is resolved at the end of the pass, removing the client-side resolve blit; the message stresses that the driver can do this efficiently on tiled GPUs. • 8b515ee4c 2020-05-20 Fixed a misnamed version macro that had silently sent multisampling through the emulated path instead of the render-to-texture extension. • 45522f24c 2021-04-05 Repaired the fast path on Mali: the extension's own renderbuffer and framebuffer calls must be used together, not mixed with the regular ones. • Also seen in Mesa (mesa-161): 66de8b4b5c 2024-07-24 The v3d driver lets the job that writes the source of a copy also write the destination if it has not been flushed. The message says this avoids an expensive load of the tile buffer and possibly a store. Later commits tighten the conditions (d0163f1096d, 5454221cfb7, d289e18d307).

### filament-120 — Clear the whole target without a scissor so the fast clear applies
Lens: gpu-rendering · Source: Filament
Principle: If the clear region equals the entire render target, disable the scissor test. The driver can then recognise a full clear, which starts tiles from a constant instead of from their old contents.
Why it is faster: A clear with an active scissor is treated as a partial update, even when the rectangle covers everything, so tiled GPUs must load previous contents first. A full clear is a register write per tile.
Applies elsewhere: Web / backend: Use TRUNCATE instead of DELETE when a table is emptied completely. • Native / systems: Remap or advise away whole pages rather than writing zeros into them. • Audio / DSP / graphics: Any OpenGL ES renderer, and dynamic-resolution targets with an exact-size attachment. • Embedded: Erase a whole flash sector instead of rewriting its pages one by one.
Watch out: With dynamic resolution the viewport is often smaller than the texture, so the test must compare against the real attachment size.
Seen in Filament: cb6632409 2019-08-01 Stopped enabling the scissor when the viewport covers the target. On Adreno the partial clear had added three extra unresolves, that is loads from memory, per bin.

### filament-121 — Build derived textures on the GPU instead of computing and uploading them
Lens: gpu-rendering · Source: Filament
Principle: When a table is consumed by the GPU and its generator is a pure function of position, evaluate it in a shader that writes directly to the table. The CPU only supplies parameters.
Why it is faster: The upload path costs CPU time, a staging copy, bus transfer and often a synchronisation point. Rendering into the texture avoids all four and runs the generator in parallel. It requires a renderable format for the table.
Applies elsewhere: Web / backend: Compute derived columns in the database rather than fetching, computing and writing back. • Native / systems: First-touch initialisation of arrays by the threads or devices that will use them. • Audio / DSP / graphics: Noise, reflectance tables, environment maps and colour tables. • Embedded: Let a peripheral or coprocessor fill the pattern buffer it will read.
Watch out: Results differ slightly across vendors. Render the table before the first frame that needs it to prevent a hitch.
Seen in Filament: 0427787cb 2021-04-20 Generates the environment-prefilter kernel texture on the GPU, avoiding computation and upload on the CPU. • 1e1542fe1 2021-05-04 Moved computation of the sample weights to the GPU as well.

### filament-122 — Round transient image sizes up to a granule so cached allocations match
Lens: gpu-rendering · Source: Filament
Principle: When image sizes wobble from frame to frame, exact-size caching never hits. Round the allocation up to a multiple of a small granule and render into a sub-rectangle, so nearby sizes share the same object.
Why it is faster: Creating GPU images involves the kernel driver and often page allocation. With a granule of 16 pixels most changes stay in the same bucket. The wasted memory is a thin border. It is safe only for images accessed by pixel position.
Applies elsewhere: Web / backend: Snap requested thumbnail sizes to a fixed ladder so the CDN cache hits. • Native / systems: Size-class allocators, and buffer capacities rounded to a power of two. • Audio / DSP / graphics: Dynamic resolution, window resizing and transient depth buffers. • Embedded: Use a few fixed packet-buffer sizes instead of exact-length ones.
Watch out: Normalised coordinates and border filtering see the padding. Restrict the rounding to images that are not sampled, or correct the coordinates.
Seen in Filament: 1ec72e606 2019-12-03 Rounds the size of attachments that are never sampled up to 16 pixels, so the texture cache hits across small size changes. • b3d758f3b 2018-08-03 filament/src/View.cpp in the initial import rounds dynamic-resolution sizes down to multiples of 4, with a comment that this helps quad shading.

### filament-126 — Turn blending off when the destination content is irrelevant
Lens: gpu-rendering · Source: Filament
Principle: A pass that overwrites a freshly allocated target gains nothing from blending. Decide from what is in the target, not from whether the source has alpha.
Why it is faster: Blending makes the GPU read the destination, and blocks optimizations that skip hidden pixels. Without it a full-screen pass is write-only.
Applies elsewhere: Web / backend: Replace instead of merge when the old state is known to be empty. • Native / systems: Assign rather than accumulate on the first iteration. • Audio / DSP / graphics: Upscaling, first layer of a compositor, first voice of a mixer. • Embedded: Skips read-modify-write on external memory.
Watch out: It is only identical when the target is known to be zero, or fully covered by an opaque source.
Seen in Filament: b15ae15f3 2025-06-30 Removes blending from the upscaling passes, whose destination buffer is newly allocated.

### filament-127 — Swap in fresh storage when an update replaces everything that can be read
Lens: gpu-rendering · Source: Filament · Also: Mesa
Principle: Writing to a buffer that the GPU still reads forces a wait. If the update covers all data that a later read may use, ask for new storage and write there without synchronization.
Why it is faster: The old storage stays alive for in-flight work, and the CPU never blocks. The cost is a temporary second copy.
Applies elsewhere: Web / backend: Swap an immutable snapshot rather than lock and edit it. • Native / systems: Copy-on-write or double buffering for readers in flight. • Audio / DSP / graphics: Uniform, vertex and audio buffers rewritten every block. • Embedded: Ping-pong DMA buffers.
Watch out: Track the valid range: an update that covers less loses data. Behaviour differs per driver, so measure.
Seen in Filament: 30c80ec47 2026-12-17 Orphans the buffer and uploads unsynchronized when all readable data is being replaced. • 5bbc7d763 2026-11-10 Records the per-driver limits: on one PowerVR GPU partial writes wait even when mapped unsynchronized, while whole-buffer rewrites do not; on an older one both wait. • Also seen in Mesa (mesa-126): 5ad0c88dbe 2019-03-12 The iris driver swaps the memory of a buffer whose contents are discarded. For three games the message gives +22% to +27% on average and +11% to +83% for the highest frame rate. • c298f5ff56 2013-10-03 For partial updates the i965 driver tracks the range that the graphics processor may read and writes outside it without waiting. The message gives 7.69854% in DOTA2 and 0.8 to 0.05 seconds in a microbenchmark. • eb430b0e94 2010-08-23 The r300 driver allocates a new vertex buffer after a flush; the message says a gears test went from ~620 to ~750.

### filament-130 — Do uploads before render passes and unbind stale resources
Lens: gpu-rendering · Source: Filament
Principle: Drivers infer dependencies from bindings and from command order. Move buffer updates ahead of all passes, and unbind resources that later passes do not read, so that passes can overlap.
Why it is faster: A copy between two passes needs a barrier that drains the pipeline. A binding left over from an earlier pass creates a dependency that does not exist in the algorithm.
Applies elsewhere: Web / backend: Issue independent requests together before those that depend on them. • Native / systems: Split locks and clear stale references that serialize tasks. • Audio / DSP / graphics: Frame graphs, compute pre-passes, audio graph nodes. • Embedded: Group DMA setup before starting the engine.
Watch out: Per-pass copies must be versioned: moving an update earlier is wrong if an earlier pass still needs the old value.
Seen in Filament: ee8d0e6eb 2025-07-31 Removes fake dependencies on the per-view uniform buffer by updating it outside passes and unbinding it. • 26b68d965 2025-07-25 Caches post-process material instances across frames, but gives each pass in a frame its own instance so that no uniform buffer is shared across passes, for “bubble-reduction” on Vulkan.

### filament-132 — Drop explicit flushes and postpone deletes that force the GPU to finish
Lens: gpu-rendering · Source: Filament
Principle: Some API calls look cheap but act as a sync point. Remove flushes that have no consumer, and queue object deletion until the GPU has completed the frame.
Why it is faster: Partial submissions break up tiling passes and cost driver time. A hidden finish serializes CPU and GPU for a full frame.
Applies elsewhere: Web / backend: Batch layout reads and writes to avoid forced reflow. • Native / systems: Defer file deletion or fsync to a background step. • Audio / DSP / graphics: Render-target pools, graph teardown. • Embedded: Leave cache maintenance to the end of a batch.
Watch out: Keep a flush where another context or process waits for the work. Deferred deletes raise peak memory.
Seen in Filament: afad361ca 2023-08-10 On PowerVR, destroying a framebuffer after a blit is “effectively equivalent to glFinish”, so it is delayed; flush calls are disabled there as well. • 0976542d6 2025-07-28 Removes the explicit queue flushes after large passes: they are expensive on Vulkan and Metal, and GL drivers may ignore them.

### filament-134 — Store generated text as indices into a shared dictionary of lines
Lens: compression · Source: Filament
Principle: Generated programs repeat most lines across variants. Normalise white space and names first, collect distinct lines in one dictionary for all variants and languages, and store each program as a list of line indices.
Why it is faster: Shared lines are stored once and decoding is concatenation, much cheaper than general decompression and random-access per program. Normalising first raises the number of matches.
Applies elsewhere: Web / backend: Share common strings between translations or product variants. • Native / systems: Interned templates for log messages and SQL plans. • Audio / DSP / graphics: Shader packages, preset banks and font subsets. • Embedded: Token dictionaries for user interface text in flash.
Watch out: Shortened names complicate debugging, so keep an unminified option. Whitespace inside string literals or directives may be significant.
Seen in Filament: 7103f4f0b 2020-03-19 GLSL and Metal shader text now share one line dictionary. • a2818037b 2020-03-10 Added a dictionary dump that showed what sharing would save: about 12 KiB in the Android build and 136 to 71 KiB in the macOS build. The same change strips leading spaces and comments from Metal shaders. • b70eea955 2020-12-07 Minifies structure field names in the generated shaders, making the arm64 library 24 KiB smaller. • d5f785ff4 2021-06-22 For binary shaders uses a format-specific transform (smol-v) in the package and decodes it before creating the module.

### filament-136 — Split short codes and their extension bytes into two streams
Lens: compression · Source: Filament
Principle: Sort symbols by frequency so that common ones get one byte. Write the first byte of each code in one stream, and the extra bytes in another.
Why it is faster: Common ids shrink to one byte, and each stream has more uniform statistics, so a general compressor behind it finds more matches.
Applies elsewhere: Web / backend: Columnar encodings for JSON payloads. • Native / systems: Integer codecs with control and data streams. • Audio / DSP / graphics: Side information in audio and texture codecs. • Embedded: Compact firmware tables.
Watch out: Two streams need two cursors and a stored length. For very small inputs the header can cost more than the gain.
Seen in Filament: 167a91efa 2026-03-26 Stores dictionary line ids as 1, 2 or 3 bytes with separate base and extension streams, after sorting by frequency; keeping the bytes apart avoided about 2 KB.

### filament-137 — Cut text at generated names so that the rest deduplicates
Lens: compression · Source: Filament
Principle: Dictionary compression fails when almost equal lines differ in an auto-generated identifier. Split lines around such tokens, so the stable parts become shared entries.
Why it is faster: One changed character makes a whole line unique. After splitting, only the short changing part is unique.
Applies elsewhere: Web / backend: Log storage that separates templates from variables. • Native / systems: Content-defined chunking for backup. • Audio / DSP / graphics: Shader and preset archives. • Embedded: Smaller over-the-air updates.
Watch out: More parts mean more ids: split only at tokens that really vary, and keep the line breaks so that decoding is exact.
Seen in Filament: f5c0fabb1 2025-08-12 Splits shader lines around unstable generated names; the ratio for one material goes from 2.8x to 15x.
