# FidelityFX — technique cards (41)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### ffx-NNN " ffx.md

### ffx-001 — Solve for the largest safe strength in closed form
Lens: algorithms · Source: FidelityFX
Principle: When the output is a simple function of one strength parameter and must stay within bounds, invert that function at the bounds. The strictest limit over all bounds and channels is the strongest valid setting. The function must be monotonic in the parameter.
Why it is faster: One evaluation replaces a search or a filter-then-clamp approach that needs reruns. Full strength is available wherever it is safe.
Applies elsewhere: Web / backend: Largest font size or column width that fits, from measured metrics, not by trial. • Native / systems: Step-size limits in solvers and maximum batch size from a memory model. • Audio / DSP / graphics: Limiters, exposure and sharpening without overshoot. • Embedded: Largest duty cycle that respects a current limit.
Watch out: Limiters divide by neighbourhood extremes, so use exact division and guard against zero. Leave out a contributing sample and the bound no longer holds.
Seen in FidelityFX: a3b53ee 2021-07-13 ffx_fsr1.h: the sharpener solves for the lobe weight at which the result would clip, using the minimum and maximum of a four-pixel ring. • a21ffb8 2021-08-20 v1.0.2 includes the centre pixel in the limits of the 32-bit and 16-bit versions.

### ffx-002 — Compute the adaptive weight once from the dominant channel
Lens: algorithms · Source: FidelityFX
Principle: Adaptive filters often repeat the same analysis for each colour channel. If channels are strongly correlated, analyse the one that carries most perceived detail and use its weight for all, or analyse a cheap luma. Keep the complete version as an option.
Why it is faster: Weight computation, usually a reciprocal and a root per channel, falls to a third. Channels are then filtered with the same shape.
Applies elsewhere: Web / backend: Make a layout decision from the largest item instead of from all items. • Native / systems: Choose a compression mode per block from one representative plane. • Audio / DSP / graphics: Denoise, sharpen and resample colour images; linked stereo gain reduction. • Embedded: Auto-exposure from the green pixels of a Bayer sensor.
Watch out: Saturated red or blue detail gets the wrong strength. Test on strongly coloured content.
Seen in FidelityFX: d70012e 2020-03-09 ffx_cas.h uses the green coefficient for all channels by default and offers a slower per-channel mode. • a3b53ee 2021-07-13 The upscaler analyses edges on "luma times 2", computed in two fused multiply-adds.

### ffx-003 — Bound the size of a prefix-sum table by fixing the number of workers
Lens: algorithms · Source: FidelityFX
Principle: A parallel sort needs a prefix sum over bins x groups counters. Fix the maximum number of groups and give each more blocks as the input grows, spreading the remainder one extra block at a time. Then scan in two levels: reduce blocks of counters, scan the reductions, and add them back.
Why it is faster: The count table stops growing with the input, so the scan has a constant depth and a fixed memory bound. Uneven inputs differ by at most one block per group.
Applies elsewhere: Web / backend: Fixed worker pools with proportional shares for map-reduce jobs. • Native / systems: Parallel prefix sums and radix sorts on many-core CPUs. • Audio / DSP / graphics: Stream compaction, sorting and allocation on the GPU. • Embedded: Bounded tables that can be allocated statically.
Watch out: Groups with many blocks run longer, which can harm interactivity or hit time limits. The first groups or the last must take the remainder consistently in every pass.
Seen in FidelityFX: 0ab7e34 2020-11-23 FFX_ParallelSort.h distributes blocks over a capped number of groups and runs count, reduce, scan and scan-add passes before scattering.

### ffx-004 — Compute one expensive result per 2x2 block and add more where variance is high
Lens: algorithms · Source: FidelityFX
Principle: For a noisy signal that is filtered later, evaluate one of four neighbours and copy the result to the rest. Record in the work item which neighbours want the copy. Add individual evaluations where past frames show high variance, and exempt cases that filtering cannot repair.
Why it is faster: Most areas pay for a quarter of the evaluations. The budget follows the places where error shows.
Applies elsewhere: Web / backend: Refresh sparse sample points on a live map and interpolate the rest. • Native / systems: Monte Carlo estimators with adaptive sample counts. • Audio / DSP / graphics: Reflections, ambient occlusion, global illumination and volumetrics. • Embedded: Sample slowly changing sensors rarely and the unstable ones often.
Watch out: It relies on a later spatial or temporal filter. Fast-changing content without history needs a fallback, or blocks become visible.
Seen in FidelityFX: 0b1c05b 2019-07-22 Supports fewer than one ray per pixel, always tracing mirror pixels, with optional extra rays guided by temporal variance. • 16ea8e3 2020-11-24 v1.2 packs the horizontal, vertical and diagonal copy flags into the ray's coordinate word. • 34dcacd 2021-12-07 v1.3 drives the extra rays by comparing the stored variance history with a threshold.

### ffx-005 — March through a min pyramid and change level as you go
Lens: algorithms · Source: FidelityFX
Principle: Store the nearest depth of each 2x2 block in successive levels. A ray that stays in front of a block's minimum can skip the complete block, so move to a coarser level after each skip and to a finer one when it may hit. The reduction must be conservative.
Why it is faster: Empty space is crossed in few large steps rather than pixel by pixel, and detail is examined only near surfaces.
Applies elsewhere: Web / backend: Skip whole blocks of a virtual list or time series using per-block bounds. • Native / systems: Zone maps and skip indexes in databases; empty-space skipping in voxel grids. • Audio / DSP / graphics: Screen-space reflections, height-field tracing, soft shadows. • Embedded: Range queries on logged data with per-page minimum and maximum.
Watch out: A pyramid built with an average or without conservative handling of odd sizes misses hits. Small thin objects force descents, so cap the step count.
Seen in FidelityFX: 0b1c05b 2019-07-22 The intersection shader walks the depth hierarchy this way. • 34dcacd 2021-12-07 The library version takes the most detailed level as a parameter, so rough reflections may stop at a coarser level.

### ffx-006 — Take two samples from every stored offset by mirroring it
Lens: algorithms · Source: FidelityFX
Principle: Kernels that are symmetric about the centre can use each offset twice, once as is and once negated. Rotation, scale, level and weight are computed only once for the pair.
Why it is faster: It halves table size and per-sample setup for the same number of taps, and pairs cancel first-order bias on slopes.
Applies elsewhere: Web / backend: Symmetric layout or animation offsets computed for one side only. • Native / systems: Symmetric stencils and FIR filters that pair taps. • Audio / DSP / graphics: Ambient occlusion, blur and depth of field. • Embedded: Linear-phase filters with half the coefficient storage.
Watch out: Mirrored samples are less varied than independent ones, so the noise pattern changes. Near borders one of the pair may fall outside.
Seen in FidelityFX: 840f32d 2020-05-07 ffx_cacao.hlsl computes the sampling position and its mirror from every entry of the pattern table.

### ffx-007 — Spend a fixed sample budget where a cheap first pass finds variation
Lens: algorithms · Source: FidelityFX · Also: Embree
Principle: Run a small base set of samples everywhere, estimate importance from the local range of the result at low resolution, and smooth that map. Then add samples in proportion to importance, scaled so the total stays within a budget.
Why it is faster: Flat regions stop after the base samples, while difficult ones get many. The global limiter keeps frame time stable when the entire image is difficult.
Applies elsewhere: Web / backend: Prioritise re-rendering of tiles that changed the most. • Native / systems: Adaptive quadrature and adaptive mesh refinement. • Audio / DSP / graphics: Path tracing, ambient occlusion, variable-rate shading. • Embedded: Raise a sensor's oversampling only when its reading is unstable.
Watch out: The base pass can miss small features and will then never refine them. Total cost includes the additional passes, so it only suits high sample counts. If every share is rounded down, the total never exceeds the budget, so room for the output can be reserved beforehand.
Seen in FidelityFX: 840f32d 2020-05-07 The highest quality level runs a 5-tap base pass, builds an importance map in three steps, and adds up to 27 taps under a load-based limiter. • Also seen in Embree (embree-011): 273a997aac 2019-10-01 Added a builder that splits large triangles beforehand within a fixed budget. • 04a91a32ba 2019-10-24 Improved the heuristic for the priority. • 16675f691a 2019-10-23 Tuned the largest number of splits for one triangle and named the priorities below which it is left alone.

### ffx-008 — Reproject by scattering with an atomic minimum
Lens: algorithms · Source: FidelityFX
Principle: To move values to new positions and keep the nearest one per destination, write each source to its target with an atomic min or max. Spread it over the few targets around the exact position and skip those with negligible weight. The values must be comparable as integers.
Why it is faster: One pass over the sources needs no search for which source lands on a target, and no sorting. Skipping small weights removes many atomics.
Applies elsewhere: Web / backend: Last-writer-wins merges keyed by version, done with a conditional update. • Native / systems: Parallel relaxation in graph algorithms with an atomic minimum. • Audio / DSP / graphics: Point splatting, shadow reprojection and software rasterisation. • Embedded: Peak-hold registers updated by hardware compare.
Watch out: Positive floats sort correctly as unsigned integers, negative ones do not. The target must be cleared before each use, and holes need separate handling.
Seen in FidelityFX: c8fc17d 2022-06-20 The reconstruct-previous-depth pass scatters each depth to up to four targets above a weight threshold, with min or max according to the depth direction. • e812d9e 2023-02-16 v2.2 leaves out small motion vectors, according to its changelog, for previous-depth estimation.

### ffx-009 — Update only the tiles touched by a changed rectangle
Lens: laziness · Source: FidelityFX
Principle: If derived data depends locally on its source, translate the changed rectangle into a tile offset and a tile count and process only that. The derived data from the previous update must be kept.
Why it is faster: Cost follows the changed area rather than the full size. Passing an offset lets the same kernel serve both full and partial updates.
Applies elsewhere: Web / backend: Re-render only the changed tiles of a map, canvas or thumbnail sheet. • Native / systems: Incremental updates of summed-area tables and spatial indexes. • Audio / DSP / graphics: Mip updates for streamed or painted textures and shadow atlases. • Embedded: Partial display refresh over a slow bus.
Watch out: Derived tiles that overlap the edge of the rectangle still need unchanged source texels. Any completion counter must use the reduced tile count.
Seen in FidelityFX: c52944f 2020-08-26 v2.0 added a setup helper that turns a rectangle into a group offset, group count and level count, and the shader entry points accept the offset.

### ffx-010 — Compute the full chain but store only the levels someone reads
Lens: laziness · Source: FidelityFX
Principle: If intermediate results are passed on in registers or local memory, writing each of them out is optional. Suppress the stores of levels without a consumer, and skip levels past the configured count.
Why it is faster: It avoids memory bandwidth and compression work for unused outputs, while the reduction itself is unchanged.
Applies elsewhere: Web / backend: Aggregation pipelines: do not persist rollups that no dashboard reads. • Native / systems: Multi-stage filters where only the end and one tap are consumed. • Audio / DSP / graphics: Bloom or luminance chains with one consumer. • Embedded: Reduces writes to slow external memory.
Watch out: Debug views and later features often assume all levels exist. Leave a build switch that writes everything.
Seen in FidelityFX: c8fc17d 2022-06-20 Luminance pyramid: only the level used for shading-change detection and the level that the last group reads back are stored; the final value goes straight to the exposure result. • 8370800 2020-03-06 Each step returns as soon as the requested number of levels has been produced.

### ffx-012 — Convert input formats before a multi-tap filter, not inside its loader
Lens: amortization · Source: FidelityFX · Also: ggml Vulkan
Principle: If a filter reads each pixel from several neighbours, a conversion in the loader runs taps x channels times per output. Do it once in an earlier pass, in the hardware format, or on the output. Alternatively choose a cheaper working space.
Why it is faster: Every source value is converted once rather than once per consumer. The price is storing the converted image, often a pass that exists anyway.
Applies elsewhere: Web / backend: Parse dates or numbers once on arrival, not in every sort comparison or render. • Native / systems: Decode a column block before running several predicates on it. • Audio / DSP / graphics: Blur, sharpening and resampling in linear light. • Embedded: Convert a DMA buffer once before a multi-tap FIR.
Watch out: The stored format needs enough precision, or banding appears. For a single tap the extra pass costs more than it saves. Let the number of readers decide: with a single one, decoding while computing ran 1.62-2.96x faster than converting first.
Seen in FidelityFX: d70012e 2020-03-09 ffx_cas.h warns of a 15x cost amplifier for 5 loads x 3 channels, and 36x for 12 loads when scaling, and suggests an earlier pass or gamma 2.0 as a cheap approximation. • c8fc17d 2022-06-20 A dedicated pass writes exposure-adjusted, colour-converted input that later passes read. • Also seen in ggml Vulkan (ggmlvk-014): dc72703fc6 2026-08-20 Unpacks an 8-bit key-value cache once into 16-bit floats, in the order in which attention reads it, from 64 query rows on. Left out where it was slower, such as Intel Xe1. • 7c989a9cd4 2026-12-10 Adds a 4-bit format: on an old AMD GPU at 32K context, prompt speed rose from 82.46 to 116.44 t/s and generation from 13.19 to 16.60 t/s. • 51071835c5 2026-12-14 Adds four more formats: at 64K, prompt speed rose from between 100.9 and 107.4 to between 174.6 and 183.0 t/s. With another model at 32K one format gained (167.9 to 182.5) and one lost slightly (172.1 to 169.7). The values are rounded to 16-bit floats. • 733f57a999 2026-10-15 Copies even uncompressed data once on AMD GPUs, except RDNA4, if its rows are not contiguous, because such strided reads would concentrate on a few memory channels; from 256 query rows on. • d2b3eb9b60 2026-11-11 Enables the conversion for the second cooperative matrix extension too, but only from a certain number of queries and reuse on.
Where it doesn't help: for an input with a single reader: use `duckstation-003` (Decode data on the fly in the shader instead of building derived copies); decoding 16-bit floats while computing ran 1.67-3.66x faster • for a conversion of one vector instruction, such as 16-bit floats, with 2 to 8 readers: use `duckstation-003` (Decode data on the fly in the shader instead of building derived copies); decoding at every use still ran 1.10-2.38x faster

### ffx-013 — Read distant taps from coarser levels
Lens: caching · Source: FidelityFX · Also: Filament, Bevy
Principle: When a kernel samples at varying distances, choose the source level from the logarithm of the distance plus an offset found by experiment. Far samples represent larger areas, so a prefiltered value is adequate. The logarithm of each table offset can be stored in advance.
Why it is faster: At full resolution widely spaced reads each touch a new cache line. In a coarser level the same distance is only a few texels, so reads hit the cache and are also less noisy.
Applies elsewhere: Web / backend: Use downsampled data for the zoomed-out part of a chart. • Native / systems: Multi-resolution summaries for far time ranges. • Audio / DSP / graphics: Ambient occlusion, soft shadows, cone tracing and glossy reflections. • Embedded: Decimated histories for long averaging windows.
Watch out: Averaged depth invents surfaces between foreground and background, so weight the average or use a minimum. Too positive a bias loses thin objects.
Seen in FidelityFX: 840f32d 2020-05-07 ffx_cacao.hlsl selects the depth level from the sample distance. Its bias of -4.3 is commented as the best noise, quality and performance trade-off, found empirically. • Also seen in Filament (filament-076): 9befaeb3a 2019-05-23 Ambient occlusion reads a hierarchical depth buffer with the level derived from the screen-space radius of the sample, to improve data-access locality. Levels stop at 32 pixels. • 6a7b1e8cb 2019-06-05 Lowered the level bias from 4 to 3, handled the centre pixel separately and moved the depth sampler to medium precision. • 583c1c07c 2020-09-28 Applied the same rule to cone tracing of contact shadows. The occlusion pass improved by 30% on Pixel 4 at 585 MHz, and the gain grows with the shadow distance. • 9befaeb3a 2019-05-23 Adds hierarchical depth mips to ambient occlusion “to improve performance”, limited to levels of at least 32 pixels. • dbaaa977e 2019-11-14 Builds each level by picking one texel from every 2x2 block on a rotated grid, which is cheap and keeps real depth values. • 863e7d724 2026-11-24 Reconstructs each tap at the texel its depth came from, because a mismatch gave false occlusion on flat surfaces. • 26b427773 2026-10-26 Fixes a view restriction that made the Vulkan backend always read level 0; the message gives −0.6 ms per frame on a Mali phone. • Also seen in Bevy (bevy-154): 64a15f1b10 2024-01-12 Fixes the level choice in ambient occlusion, which had always read level 0 because the offset was not in pixels. The message gives about 3.2 to 1 ms at 4K and 507 to 256 µs at 1080p, without obvious visual differences. • 49d5248574 2026-12-04 Tracks the width of a ray cone through reflections to choose the texture level: 5.63 to 5.43 ms for the main pass.

### ffx-015 — Bake per-frame random values once into a small tile
Lens: lookup-tables · Source: FidelityFX
Principle: If each pixel draws its random numbers from a repeating tile, there are only as many distinct values per frame as texels in the tile. Evaluate the generator for the tile in a small pass, and let all consumers read the result.
Why it is faster: Several dependent table reads and bit operations per draw become one fetch. The generator runs for 128x128 texels rather than for every ray on the screen.
Applies elsewhere: Web / backend: Precompute a tile of jitter values for a canvas effect. • Native / systems: Random number blocks generated in bulk and consumed by index. • Audio / DSP / graphics: Dithering, ray jitter, grain and stochastic sampling. • Embedded: A small noise table refreshed when idle.
Watch out: Everything using the same tile is correlated; use offsets per effect or per bounce. The tile must be refreshed each frame where temporal filters expect new noise.
Seen in FidelityFX: 34dcacd 2021-12-07 v1.3 added a pass that prepares a 128x128 blue-noise texture and removed the three sampler buffers from the intersection shader.

### ffx-016 — Accumulate a cheap indicator while loading and skip the heavy loop if it is zero
Lens: branching-fast-paths · Source: FidelityFX
Principle: When a loop's result is the neutral value unless some input is non-zero, load all inputs first and add them up. Run the expensive part only if the sum is positive. Inputs must be non-negative.
Why it is faster: Most of the image has empty masks, and those pixels then pay for loads and additions only. A single test per pixel replaces tests per sample, and it is coherent across neighbours.
Applies elsewhere: Web / backend: Check whether any filter is set before running the matching pipeline. • Native / systems: Or-reduce a block of flags before a detailed scan. • Audio / DSP / graphics: Sparse masks such as decals, particles or selection outlines. • Embedded: Skip signal processing for blocks below a silence threshold.
Watch out: It helps only if inactive regions are large and contiguous. In divergent areas the wave runs both parts, so measure on busy content. Measured for this catalogue on a Ryzen 9 7900X: 11-14.5x for an empty mask, 2.6-2.8x with 3 percent scattered, 0.91-0.98x with all of it set. Asking once for 16 pixels and only then for each gained 93-102x, 3.5-3.8x and 0.99-1.00x, so test a block first.
Seen in FidelityFX: e812d9e 2023-02-16 v2.2 added the mask sum to its reactive mask dilation, putting the similarity and power computation behind it.

### ffx-017 — Mirror the sampling order so the needed subset is always at the same place
Lens: branching-fast-paths · Source: FidelityFX
Principle: If the relevant part of a neighbourhood depends on which side of the centre the sample falls, flip the order of rows and columns when loading. Subsequent code always uses the same indices.
Why it is faster: The conditional applies to a few coordinates rather than to every loaded colour value. The main loops then use fixed indices and can be unrolled.
Applies elsewhere: Web / backend: Normalise right-to-left layouts at the input instead of in each component. • Native / systems: Swap operands first so that one code path handles both orders. • Audio / DSP / graphics: Bicubic or tetrahedral interpolation with symmetric cases. • Embedded: Reverse a buffer's start pointer and stride rather than branch per sample.
Watch out: The weights must use the flipped positions too. Check all four quadrants of the sub-pixel offset.
Seen in FidelityFX: c8fc17d 2022-06-20 ffx_fsr2_upsample.h flips rows and columns while loading; the comment says it reduces branches or conditional moves on the colours by moving the overhead to positions, which "apply to less values".

### ffx-018 — Clamp only on the side a constant offset can cross
Lens: branching-fast-paths · Source: FidelityFX
Principle: If the base coordinate is already valid and the offset is a compile-time constant, only one border can be violated per axis. Write the clamp as conditions on the offset's sign, so that the unnecessary half folds away.
Why it is faster: A full clamp costs a minimum and a maximum per axis and per tap. After constant folding there is at most one per axis, and none on an axis with zero offset.
Applies elsewhere: Web / backend: Index helpers in hot WebAssembly loops with constant neighbour offsets. • Native / systems: Stencil code generated for fixed offsets. • Audio / DSP / graphics: Neighbourhood loads in post-processing. • Embedded: Fixed-tap filters near buffer ends.
Watch out: With a run-time offset the conditions stay and it gets slower. The base coordinate really has to be inside the image.
Seen in FidelityFX: ea97a11 2022-09-05 v2.1 introduced this helper for the software bicubic and bilinear fetches; the comment gives the preconditions. • e812d9e 2023-02-16 v2.2 changed the general neighbour-load helper from a two-sided clamp to the same form.

### ffx-019 — Approximate reciprocal and roots through the float's bit pattern, by required precision
Lens: cpu-microopt · Source: FidelityFX · Also: ispc
Principle: The bits of a positive float, read as an integer, are roughly its logarithm. So a subtraction or a shift with a tuned constant approximates 1/x, sqrt(x) and 1/sqrt(x). Offer a crude version and one refined by a Newton step, and pick per use according to visible error.
Why it is faster: One integer operation, or about three with refinement, replaces a transcendental instruction that many GPUs run at a lower rate. Values that only steer a decision rarely need full precision.
Applies elsewhere: Web / backend: Rarely worthwhile in scripts; useful in shader code. • Native / systems: Vector code without fast reciprocal instructions. • Audio / DSP / graphics: Sharpening, normalisation in lighting and dynamics processing of audio. • Embedded: Cores that have float add and multiply but slow division.
Watch out: Zero, negative and infinite inputs give nonsense. The header comments note that the benefit shrinks where transcendentals execute alongside other instructions. Check the maximum relative error over the used range. For a cube root guess bits/3 + 709921077 and refine twice with a(a^3+2x)/(2a^3+x), which gives about 3 units in the last place.
Seen in FidelityFX: 8370800 2020-03-06 The shared header ffx_a.h carries these approximations in 32-bit and 16-bit form, for positive inputs only. • d70012e 2020-03-09 ffx_cas.h uses them for its amplitude and weights by default, with an option for exact math. • a3b53ee 2021-07-13 ffx_fsr1.h grades them: low precision for edge direction, medium for the final resolve to avoid visible tonal changes, exact reciprocals for the limiters. • Also seen in ispc (ispc-023): a43b80428f 2024-08-18 Adds the cube root to the library this way: a first guess from the bits, with the division by 3 as a multiplication, then two steps of Halley’s method (error stated as <5 ULP) or, in the fast library, two of Newton’s (<30 ULP). Very large and very small inputs are scaled first.

### ffx-020 — Approximate fourth and eighth roots by shifting the exponent
Lens: cpu-microopt · Source: FidelityFX
Principle: Curves such as x^(1/4) or x^(1/8) divide the logarithm by a power of two, which on a float's bit pattern is a right shift plus a constant. The inverse is repeated squaring. It suits encodings that only have to spread values perceptually.
Why it is faster: A pair of power functions becomes a shift with an addition, and going back costs two or three multiplications. A Newton step can be added where accuracy matters.
Applies elsewhere: Web / backend: Fast perceptual spacing for colour ramps in shaders. • Native / systems: Compact logarithmic-style quantisation of metrics. • Audio / DSP / graphics: Working in a perceptual space for filtering, dithering or loudness curves. • Embedded: Sensor companding without a maths library.
Watch out: It is an approximation of the standard curve, so do not use it for final output encoding. Encode and decode must use matching forms, and inputs must be positive.
Seen in FidelityFX: a3b53ee 2021-07-13 ffx_a.h adds low, medium and high quality conversions between gamma 2.0, linear and a PQ-like curve modelled as an eighth root.

### ffx-021 — Keep per-level values in variables and scale them when the level changes
Lens: cpu-microopt · Source: FidelityFX
Principle: If a loop moves one level up or down at a time and every level-dependent quantity doubles or halves, carry those quantities along and multiply by 2 or 0.5. Precompute reciprocals such as the inverse direction before the loop.
Why it is faster: It removes a size lookup or shift, a conversion and a division from each iteration and leaves one multiplication per value.
Applies elsewhere: Web / backend: Zoom handling: scale the current factor rather than recalculate it from the level. • Native / systems: Tree descents that halve a stride at each step. • Audio / DSP / graphics: Ray marching, mip selection and multigrid cycles. • Embedded: Bit-serial algorithms that shift a step size.
Watch out: It is exact only for powers of two. With sizes that round down at each level, the carried value differs from the true size, so use a resolution where this is harmless.
Seen in FidelityFX: 0b1c05b 2019-07-22 The source comments that these values could be recomputed each iteration, "but it's faster to hoist them out and update them". • 34dcacd 2021-12-07 v1.3 also distributed the inverse direction over the subtraction, so the origin term is constant during the loop.

### ffx-024 — Pack several small counters into one word and prefix-sum them together
Lens: simd · Source: FidelityFX · Also: dav1d
Principle: If each counter's maximum fits in a few bits, keep several in one integer. One addition adds all of them, and shifting and adding the word to itself yields the running totals across the fields.
Why it is faster: A single wave-wide prefix sum computes the ranks for all four bins, where four separate ones were necessary. Bin start offsets take three shifts and three adds.
Applies elsewhere: Web / backend: Several small flags or counts in one integer reduce over an array once. • Native / systems: Counting sort on nibbles, population counts and rank structures. • Audio / DSP / graphics: Stream compaction into several output classes in one scan. • Embedded: Four 8-bit counters updated by one 32-bit add.
Watch out: No field may overflow into the next one: with 8 bits the group must hold at most 255 elements. Watch the order of shifts when the total is exactly the limit.
Seen in FidelityFX: 0ab7e34 2020-11-23 FFX_ParallelSort.h sorts keys within a group by two bits at a time with a packed histogram, which fits because a group has 128 threads. • Also seen in dav1d (dav1d-047): 70b66ff13f 2019-08-20 Each level byte holds the token in bits 0 to 5 and the clipped low token in bits 6 to 7, so one neighbour sum yields both context values. • fe2bb77424 2021-02-10 The AVX2 self-guided filter packs two running values in one 32-bit integer and computes neighbours of both simultaneously.

### ffx-025 — Sort a block locally so that scattered writes come out in runs
Lens: memory-layout · Source: FidelityFX
Principle: In a radix pass, first arrange the block's items by digit in fast local memory, then write to the global destination. Items for the same bin sit together and get consecutive addresses.
Why it is faster: Random single writes become short sequential runs, which coalesce in caches and memory controllers. Local rearrangement is far cheaper than scattered global writes.
Applies elsewhere: Web / backend: Group writes by partition or table before sending them in batches. • Native / systems: Software write-combining buffers in CPU radix partitioning. • Audio / DSP / graphics: Particle or fragment sorting on the GPU. • Embedded: Collect records by flash page before programming.
Watch out: The local sort must be stable or a multi-pass radix sort breaks. With few items per bin in a block, the runs are too short to matter.
Seen in FidelityFX: 0ab7e34 2020-11-23 FFX_ParallelSort.h orders each group of 128 keys by the current digit in shared memory before scattering, with the global bin offsets cached in shared memory and advanced per block.

### ffx-026 — Read memory in lane order, then transpose in fast memory for a serial scan
Lens: memory-layout · Source: FidelityFX
Principle: If each thread should scan a contiguous run, direct loads make neighbouring threads read far-apart addresses. Load so that neighbouring threads read neighbouring addresses, place the values in shared memory transposed, and scan there.
Why it is faster: Slow external reads and writes become wide and coalesced. The awkward access pattern happens only in on-chip memory, where stride hardly matters.
Applies elsewhere: Web / backend: Rarely applicable outside WebGPU compute. • Native / systems: Tiled matrix transposition in cache before row-wise work. • Audio / DSP / graphics: Prefix sums, column filters and transforms in compute shaders. • Embedded: Block-copy to tightly coupled memory, then process in any order.
Watch out: It needs shared memory for the block and a barrier. For runs that already match the hardware's access width it only adds work.
Seen in FidelityFX: 0ab7e34 2020-11-23 The scan pass states its goal as turning uncoalesced loads into coalesced loads followed by scattered loads from shared memory, and it writes results back coalesced.

### ffx-027 — Copy the one field that later passes need into its own compact array
Lens: memory-layout · Source: FidelityFX · Also: astc-encoder
Principle: If several later passes read only one component of a wide record, write that component to a narrow buffer the first time the record is loaded. It needs two or more consumers, or a consumer with many reads.
Why it is faster: Later passes transfer only the bytes they use, so caches hold more pixels. The extraction is nearly free when some pass reads the record already.
Applies elsewhere: Web / backend: Send list views a slim projection, not the full documents. • Native / systems: Split hot fields from cold ones in arrays of records. • Audio / DSP / graphics: Depth-only, roughness-only or luma-only inputs for filters. • Embedded: Keep a compact copy of the few values the interrupt handler needs.
Watch out: It duplicates data, which must be rewritten if the source changes. For a single consumer the additional write is a loss.
Seen in FidelityFX: 16ea8e3 2020-11-24 v1.2: classification writes a separate roughness texture, "to avoid loading all 4 channels in the follow up passes". • e812d9e 2023-02-16 v2.2 gives the lock pass its own luma resource, so its neighbourhood test reads a single channel. • Also seen in astc-encoder (astcenc-075): 621b789c14 2022-03-10 Moves the coverage masks out of the large partition records into one contiguous array for each partition count, and replaces the dispatch per item by one loop per count.

### ffx-028 — Split an image into interleaved layers before sampling widely
Lens: memory-layout · Source: FidelityFX
Principle: For a kernel with wide, sparse taps, reorder the image so that every second pixel in x and y forms its own quarter-size layer. Process each layer with one shared sample pattern and interleave the results at the end. The effect must tolerate each pixel seeing only its own layer.
Why it is faster: Taps that were far apart are adjacent in the smaller layer, so they share cache lines. Neighbouring threads use one pattern and read coherently as well.
Applies elsewhere: Web / backend: Rarely needed, though large-radius canvas filters can use it. • Native / systems: Stencils with large strides: group the points by residue class. • Audio / DSP / graphics: Ambient occlusion, wide bokeh and stochastic gathering. • Embedded: Polyphase processing of multichannel sample streams.
Watch out: Splitting and merging cost two passes and memory. A blur or denoise is needed to hide the pattern between layers, and it must respect depth edges.
Seen in FidelityFX: 840f32d 2020-05-07 Depth is split into four layers, ambient occlusion runs once per layer with its own constants, and the apply pass interleaves the layers again. The library builds on Intel's ASSAO.

### ffx-029 — Quantise side data to a few bits and pack it next to the main value
Lens: memory-layout · Source: FidelityFX
Principle: Edge weights, flags and confidence values rarely need more than a couple of bits. Combine them in one channel, or use an otherwise unused bit such as the sign of a non-negative value.
Why it is faster: Fewer channels are read and written per pixel, and less shared memory is needed. Decoding costs a few shifts, which are cheap next to a memory access.
Applies elsewhere: Web / backend: Bit flags in one integer column or cookie. • Native / systems: Tagged pointers and compact headers. • Audio / DSP / graphics: Thin G-buffers and history buffers. • Embedded: Status bits in the spare bits of an ADC sample.
Watch out: A sign flag is lost when the value is exactly zero, so keep a minimum magnitude. Packed data cannot be filtered by hardware sampling.
Seen in FidelityFX: 840f32d 2020-05-07 ffx_cacao.hlsl packs four 2-bit edge strengths into one 8-bit channel beside the occlusion value. • 16ea8e3 2020-11-24 A ray's pixel coordinate and its three copy flags share one 32-bit word. • e812d9e 2023-02-16 v2.2 keeps "was in motion last frame" in the sign of the stored reactive factor.

### ffx-030 — Mark intermediates that need not survive so that other work can share their memory
Lens: allocation · Source: FidelityFX
Principle: Separate resources that must persist between runs from those used only within one run. Expose the difference through the allocation interface, so that the host can place transient ones over memory whose content it does not need at that time.
Why it is faster: It lowers peak memory without touching the algorithm, which leaves room for other data. It needs correct synchronisation when ownership changes.
Applies elsewhere: Web / backend: Reuse scratch buffers between requests that never overlap. • Native / systems: Arena memory for one phase, reused by the next phase. • Audio / DSP / graphics: Render graphs that overlap targets with separate lifetimes. • Embedded: Overlay buffers for start-up and run-time tasks.
Watch out: Contents are undefined at the first use, so clear or overwrite them completely. Wrong lifetime flags cause corruption that depends on timing.
Seen in FidelityFX: c8fc17d 2022-06-20 Resource descriptions carry an aliasable flag, and applications can take over allocation to use it. • e812d9e 2023-02-16 The v2.2 README lists for 3840x2160 in Performance mode a 376MB working set, of which 63MB can be aliased.

### ffx-031 — Let the last worker to finish carry on with the next stage
Lens: concurrency · Source: FidelityFX · Also: libjxl
Principle: Workers that complete a stage increment an atomic counter. Whoever sees the final count knows that all inputs are ready and continues with the follow-up work, while the others exit. The remaining work must fit one worker.
Why it is faster: It replaces a global barrier and a second dispatch with one atomic operation per group. Nobody waits: early workers leave and free their slots.
Applies elsewhere: Web / backend: Fan-out and fan-in jobs: the last shard to complete triggers the merge, with no polling coordinator. • Native / systems: Task graphs with dependency counters, and parallel tree reductions. • Audio / DSP / graphics: Tiled post-processing followed by a small global step. • Embedded: Two cores splitting a buffer, where the second to finish starts the transfer.
Watch out: The results must be visible to the continuing worker: only the hand-over data needs coherent access, and it needs memory ordering, not just the count. A forgotten counter reset breaks every later run. For borders between tiles keep one small counter or set of bits for each border, and let the second neighbour to finish handle it, so that no thread waits for all tiles.
Seen in FidelityFX: 8370800 2020-03-06 ffx_spd.h: a global atomic counter picks the group that computes levels 7 to 12 from the level written by all the groups. • 2773348 2020-05-05 v1.0 marks the counter buffer as globally coherent in the integration instructions. • c52944f 2020-08-26 v2.0 added a reset of the counter by the last group, so the application no longer clears it, and one counter per array slice. • Also seen in libjxl (libjxl-087): f2aeba7e3d 2021-03-16 Added a class that keeps an atomic byte for each corner between four groups. Bits outside the image are set at the start, and the group that sees the corner complete gets the area to finish. A comment explains that acquire and release order is needed so that the pixels are written before the bit is seen.

### ffx-033 — Update a global statistic from a subset of threads and rescale it
Lens: concurrency · Source: FidelityFX
Principle: A global average for control purposes does not need every element. Let every k-th element contribute and divide by the fraction that was sampled. The subset should be spread evenly over the data.
Why it is faster: Atomics on one address are serialised across the machine. Contributing one in nine cuts that traffic by the same factor with little effect on a smooth average.
Applies elsewhere: Web / backend: Sampled metrics and tracing with a known sampling rate. • Native / systems: Approximate counters updated with a fixed probability. • Audio / DSP / graphics: Average load, exposure or occupancy estimates. • Embedded: Run statistics on every n-th sample to spare the bus.
Watch out: Regular subsets alias with regular content, so use it on blurred data or pick random subsets. Do not use it where the exact total matters.
Seen in FidelityFX: 840f32d 2020-05-07 The importance pass adds only every ninth value "to avoid InterlockedAdd congestion", compensating with a factor of 9 in the divisor constant.

### ffx-034 — Group items that use the same parameters into one dispatch slice
Lens: scheduling · Source: FidelityFX
Principle: If pixel (x, y) uses one of k sample patterns chosen by position, threads in a group normally mix patterns. Add a dispatch dimension for the pattern and compute the pixel from it, so that all threads of a group share one pattern.
Why it is faster: Neighbouring threads then read at the same relative offsets, so their fetches fall close together and reuse cache lines. Total work stays the same.
Applies elsewhere: Web / backend: Batch requests by query shape so that caches and prepared plans are reused. • Native / systems: Loop interchange over a small parameter set; grouping by key before processing. • Audio / DSP / graphics: Ambient occlusion, dithering and any interleaved sample pattern. • Embedded: Handle all channels with the same configuration in one go.
Watch out: Results are written sparsely, which can lower write efficiency. Verify that the mapping visits each pixel exactly once, including at the right border.
Seen in FidelityFX: 0ddca95 2021-04-22 v1.2: the lower quality levels are dispatched in five slices with a sparse pixel mapping, so that one slice covers pixels with the same rotation index.

### ffx-035 — Build a whole reduction pyramid in one dispatch through group shared memory
Lens: gpu-rendering · Source: FidelityFX · Also: Bevy
Principle: Let each thread group own a tile large enough to produce many levels, and pass intermediate levels between its threads in shared memory. Levels that would each need a pass and a global barrier then become steps inside a group. The reduction must need only a small, aligned neighbourhood.
Why it is faster: Pass-per-level chains drain the GPU between levels and write and re-read each level through memory, and the small levels barely occupy it. Within a group only a local barrier separates levels, and the next level's input is already on chip.
Applies elsewhere: Web / backend: WebGPU histogram, bloom or thumbnail pyramids with fewer passes. • Native / systems: Tile-based multi-level reductions on CPUs: finish all levels of one cache-sized tile first. • Audio / DSP / graphics: Mip chains, hierarchical depth, bloom and average luminance. • Embedded: Multi-resolution image pyramids computed strip by strip in local memory.
Watch out: The tile size limits how many levels a group can finish by itself, and sizes that are not powers of two need a rule for the edges. Shared memory limits the texel format, so check its budget.
Seen in FidelityFX: 8370800 2020-03-06 ffx_spd.h: 64x64 texel tiles per 256-thread group and up to 12 levels from one dispatch. • b9c98e6 2020-05-11 The depth hierarchy for reflections is built with the same downsampler, using a minimum as the reduction. • c8fc17d 2022-06-20 The luminance pyramid pass reuses it and also derives automatic exposure from the 1x1 level. • Also seen in Bevy (bevy-146): 5536079945 2024-06-03 Replaces the raster passes of the depth pyramid by two compute dispatches based on a published single-pass downsampler. The message calls reading the source and the barriers between passes the largest bottlenecks.

### ffx-037 — Exchange 2x2 neighbours through quad lanes instead of shared memory
Lens: gpu-rendering · Source: FidelityFX
Principle: If four consecutive lanes hold a 2x2 block, cross-lane reads within a quad supply the neighbours. Lanes must be mapped to positions in quad order. After the reduction one lane in four carries the result on.
Why it is faster: A register exchange replaces a shared-memory write, a group barrier and four reads for that level.
Applies elsewhere: Web / backend: WebGPU subgroup operations, with a fallback path. • Native / systems: SIMD kernels that shuffle inside a register instead of going through a buffer. • Audio / DSP / graphics: Downsampling, derivative estimates and edge detection in compute. • Embedded: Pairwise lane instructions on small vector units.
Watch out: Hardware support and the guaranteed lane order vary, so ship the shared-memory version too and test both. Inactive lanes return undefined values.
Seen in FidelityFX: 8370800 2020-03-06 The first release has wave-operation and shared-memory variants of each reduction step. • c52944f 2020-08-26 The README says wave operations "can provide faster performance" and recommends that path when supported. • 16ea8e3 2020-11-24 Ray classification reads the "needs a copy" flag of the horizontal, vertical and diagonal neighbour from the lanes of its quad.

### ffx-038 — Give each thread several outputs so the next level uses only its own values
Lens: gpu-rendering · Source: FidelityFX
Principle: When work shrinks fourfold per level, have each thread process four tiles of the current level. The following level then depends only on values that thread holds in registers, so it needs no synchronisation.
Why it is faster: It saves a barrier and a round trip through shared memory. It also keeps all threads busy at a level where three quarters of them would be idle.
Applies elsewhere: Web / backend: Tree-shaped aggregation: each worker takes four leaves and also combines them. • Native / systems: Parallel reductions with a grain size that covers two tree levels. • Audio / DSP / graphics: Pyramid construction, summed blocks and light-tile culling. • Embedded: Two reduction steps per pass through a register file.
Watch out: Register use grows with the number of tiles per thread. Beyond one or two levels the fan-out makes it impractical.
Seen in FidelityFX: 8370800 2020-03-06 ffx_spd.h, the step for levels 7 and 8: "no barrier needed, working on values only from the same thread".

### ffx-039 — Spread shared-memory slots of later levels to avoid bank conflicts
Lens: gpu-rendering · Source: FidelityFX
Principle: On-chip shared memory is divided into banks by address. When a shrinking data set is stored densely, simultaneous accesses hit the same few banks. Store it with a stride and offset so neighbours land in different banks.
Why it is faster: Accesses that collide on one bank are serialised, and accesses to different banks proceed together. The memory is allocated for the largest level anyway, so spacing costs nothing.
Applies elsewhere: Web / backend: Not usually visible to web code, except in WebGPU compute with heavy workgroup memory use. • Native / systems: Banked caches and scratchpads: avoid strides that map to one bank or one cache set. • Audio / DSP / graphics: Reductions, transforms and prefix sums in compute shaders. • Embedded: DSPs with X and Y memory: put the two operands of each cycle into different banks.
Watch out: Bank layout is specific to the hardware, so a pattern tuned for one GPU may do nothing on another. Benchmark, and keep the mapping in one function.
Seen in FidelityFX: 8370800 2020-03-06 ffx_spd.h writes later levels to staggered positions with the comment "try to reduce bank conflicts", and notes that separate scalar arrays per channel are potentially faster.
Where it doesn't help: for a pyramid of 32 by 32 numbers on an RX 6800 XT: a dense layout ran as fast, or 1.04-1.06x faster when the shared memory steps were repeated 16 times

### ffx-042 — Process two distant tiles together, one in each half of packed 16-bit registers
Lens: gpu-rendering · Source: FidelityFX
Principle: If results tolerate 16-bit floats and the hardware does two 16-bit operations per instruction, let one thread handle two pixels. Give all variables two components, with component k belonging to pixel k. Choosing pixels one tile apart leaves each tile's layout intact.
Why it is faster: Each instruction does double work, and all operations pair naturally because both halves run the same code. Packing the channels of one pixel would leave odd, unpaired operations.
Applies elsewhere: Web / backend: WebGPU shaders with the 16-bit float feature. • Native / systems: SIMD over two independent streams rather than within one record. • Audio / DSP / graphics: Image filters and stereo processing with left and right in the two lanes. • Embedded: Dual 16-bit multiply instructions processing two samples at once.
Watch out: Keep coordinates and fractional positions in 32 bits, since half precision cannot address large images. Watch for overflow in intermediate products, and fall back when the feature is missing.
Seen in FidelityFX: d70012e 2020-03-09 ffx_cas.h: the packed version filters a 16x8 region per call and only unpacks right before the store. • a3b53ee 2021-07-13 ffx_fsr1.h offers sharpening for one pixel or for a pair in 16-bit math, and the comments point to the pair form as the faster one. • 840f32d 2020-05-07 ffx_cacao.hlsl blurs four pixels per thread with packed 16-bit values, stored as pairs in shared memory.

### ffx-043 — Let one thread group filter several tiles in a row
Lens: gpu-rendering · Source: FidelityFX · Also: Mesa
Principle: When a thread's setup is significant relative to a small filter, cover more pixels per thread by repeating the body for a few fixed tile offsets. Unroll it so the constants and setup are shared.
Why it is faster: Launch and setup cost is spread over four times as many pixels, and fewer groups need scheduling. Threads stay alive, close to one persistent shader.
Applies elsewhere: Web / backend: Have each web worker claim several tiles per message. • Native / systems: Chunk size selection in parallel loops. • Audio / DSP / graphics: Simple full-screen filters in compute. • Embedded: Process several blocks per interrupt or per task wake-up.
Watch out: Edge groups do more wasted work outside the image, so skip or clip it. Longer groups also reduce the scheduler's freedom to balance load. For copies, choose the block so that each lane moves about 8 to 16 bytes, whatever the pixel format.
Seen in FidelityFX: d70012e 2020-03-09 ffx_cas.h says the filter "is designed to work best in semi-persistent form" and shows a 64-thread group covering 16x16 pixels. • a3b53ee 2021-07-13 The spatial upscaler and sharpener use the same four-tile loop. • c8fc17d 2022-06-20 The sharpening pass is dispatched in 16-pixel units instead of 8. • Also seen in Mesa (mesa-168): 5b3e1a0532 2024-04-12 The clear and copy shader of radeonsi handles blocks of pixels with a target of 8-16 bytes per lane, found by benchmarks. The code comment says the sizes were tuned for one chip and that small copies do not benefit.

### ffx-044 — Map linear lane numbers to positions in nested 2x2 order
Lens: gpu-rendering · Source: FidelityFX
Principle: Lane indices run linearly, but 2D algorithms need lanes 0 to 3 to form a 2x2 block, 0 to 15 a 4x4 block and so on. Derive x and y by picking alternate bits of the index, and process those coordinates.
Why it is faster: It lets lane-to-lane operations serve 2D reductions, which removes shared-memory traffic. Neighbouring lanes also read neighbouring texels.
Applies elsewhere: Web / backend: Tile numbering in map viewers, so that nearby ids are nearby on screen. • Native / systems: Z-order traversal of matrices and grids for cache locality. • Audio / DSP / graphics: Compute versions of pixel shaders that need derivatives or quad sharing. • Embedded: Block scan order for tiled frame buffers.
Watch out: Check that the hardware's lanes are really assigned in order of thread index. Block dimensions must be powers of two.
Seen in FidelityFX: 8370800 2020-03-06 The downsampler maps lanes to positions with a remap function so that wave operations can reduce 2x2 blocks. • a3b53ee 2021-07-13 ffx_a.h contains both a simple remap for 2D blocks and one that keeps the order needed for 2D wave reductions. • 16ea8e3 2020-11-24 Classification remaps lanes so that four neighbouring lanes are one pixel quad.

### ffx-045 — Append from a whole wave with one atomic operation
Lens: gpu-rendering · Source: FidelityFX · Also: ispc, Mesa
Principle: When some lanes want to append to a shared list, count them across the wave, let one lane reserve that many slots, and give each lane its own slot from a prefix count. The order within the list must not matter beyond the wave.
Why it is faster: Contention on the counter falls from one atomic per item to one per wave of 32 or 64 lanes, and the entries of a wave are contiguous.
Applies elsewhere: Web / backend: Reserve an id range per batch from the database rather than one id per row. • Native / systems: Per-thread buffers that claim a block of a shared queue with one atomic. • Audio / DSP / graphics: Ray lists, visible-instance lists and particle emission. • Embedded: One index update per burst in a shared ring buffer.
Watch out: Items appear in a different order from run to run. Handle a wave with zero items and the list's capacity limit. It also works for sums of any values, minimum, maximum and bit operations; each lane derives its own old value from the prefix.
Seen in FidelityFX: 0b1c05b 2019-07-22 The initial tile classification shader compacts the rays of a wave with a prefix count and adds the total once. • 34dcacd 2021-12-07 v1.3 has the first lane of each wave add its ray count to the global counter directly. • Also seen in ispc (ispc-065): e144724979 2011-08-31 For add, and, or and xor: reduces the active lanes locally, issues one hardware atomic, and derives each lane’s return value from the old value. • 606cbab0d4 2011-08-26 For minimum and maximum: a local reduction followed by one atomic operation. • 1bba9d4307 2012-01-20 For swap: one hardware swap, and exchanges among the lanes, so that the result equals some order of single swaps. • Also seen in Mesa (mesa-115): f83bc5beb8 2020-09-01 Adds a pass that does one atomic operation per group of lanes if the address is the same for all. The message says this can improve performance significantly for shaders with a very large number of atomics.
Where it doesn't help: on a graphics processor (RX 6800 XT), if the kept items lie in long runs, such as 256 neighbours, so that whole groups of lanes are busy or idle: a test for each item ran 1.05-1.06x faster than the list

### ffx-046 — Classify first, then dispatch work only for the items that need it
Lens: gpu-rendering · Source: FidelityFX · Also: Bevy, Cycles
Principle: A cheap pass writes a list of the pixels or tiles that need an expensive one, and also the arguments for an indirect dispatch. Later passes read positions from the list. It pays when a sizeable part of the screen needs nothing.
Why it is faster: Threads are not launched for empty areas, and the threads that run all do useful work instead of diverging. The CPU does not have to read counters back.
Applies elsewhere: Web / backend: Filter a work list on the server before fanning out jobs. • Native / systems: Two-phase algorithms: a selection vector first, then the heavy operator. • Audio / DSP / graphics: Reflections, shadows, particle simulation, lighting by material class. • Embedded: Scan flags cheaply and wake the expensive task only for set entries.
Watch out: Classification and barriers cost time, so it loses when almost everything qualifies. List positions break spatial order, so store whole tiles for passes that read neighbours. The flag can come from the compiler: a program with a constant result needs no evaluation stage at all.
Seen in FidelityFX: 0b1c05b 2019-07-22 The first version already writes a ray list and a tile list during classification. • 34dcacd 2021-12-07 v1.3 counts denoiser pixels per tile and appends each tile at most once, so mirror-like and very rough areas skip the denoiser. • 0ab7e34 2020-11-23 Can derive all its dispatch sizes on the GPU from a key count that only the GPU knows. • Also seen in Bevy (bevy-143): 16531fb3e3 2024-04-28 Adds optional frustum culling in the mesh preprocessing shader; surviving instances take a slot in an indirect draw. • 35101f3ed5 2025-01-14 Builds tightly packed draw commands in a second shader and passes the number of draws from a GPU buffer where the device supports it, so that empty draws disappear. • Also seen in Cycles (cycles-093): a7b9644d51 2026-01-07 Moved the shader evaluation for direct light into its own GPU kernel, which is used only when the light has no constant emission. The message reports 5 to 10% for various benchmark scenes and devices, about no change on others, and a loss on an Intel Arc A750 under Linux.
Where it doesn't help: if the work for each item is cheap, such as 8 steps of arithmetic: the list gained at most 1.10x, and with half of the items kept a test for each item ran 1.22x faster • for 16 to 256 small items whose state the host knows: use `vkfft-034` (Cover all items of a batch with one dispatch and derive the item number from the invocation index); a list written by the host ran 2.41-2.89x faster than one made by the device

### ffx-047 — End a loop early when only a few lanes are still working
Lens: gpu-rendering · Source: FidelityFX
Principle: A wave runs until its slowest lane finishes. If a lane's remaining work can be cut short with acceptable quality, count the active lanes per iteration and stop when the count drops to a minimum. Exempt lanes whose result must be exact.
Why it is faster: A single long-running lane keeps 31 or 63 idle ones occupied. Quitting frees the whole wave for new work, at the cost of a few approximate results.
Applies elsewhere: Web / backend: Return a page when most shards have answered, and fill in the rest later. • Native / systems: Batch solvers that drop the last unconverged systems into a separate queue. • Audio / DSP / graphics: Ray marching, path tracing and iterative fractals. • Embedded: A deadline that ends iterative refinement with the best result so far.
Watch out: Results depend on which lanes share a wave, so output is not deterministic and may flicker. Tune the threshold together with the fallback and the denoiser.
Seen in FidelityFX: 0b1c05b 2019-07-22 The march ends when the wave's occupancy reaches a configurable minimum, except for mirror reflections.

### ffx-048 — Run several filter iterations in one group with a shrinking border
Lens: gpu-rendering · Source: FidelityFX
Principle: Load a tile plus a border as wide as the number of iterations into shared memory. Iterate there with two alternating arrays, then write only the inner tile. The kernel radius and iteration count must be small.
Why it is faster: Each separate pass costs a global barrier plus reading and writing the image. Here the image is read and written once. The overlap between tiles is recomputed, which is the trade.
Applies elsewhere: Web / backend: WebGPU image effects with repeated small kernels. • Native / systems: Temporal blocking of stencil codes in cache-sized tiles. • Audio / DSP / graphics: Separable or a-trous-like denoisers, morphological operations and fluid relaxation. • Embedded: Line-buffer pipelines that run several filter stages per strip.
Watch out: The useful part of a tile shrinks as iterations grow, so there is a crossover to separate passes. Give each iteration count its own compiled variant.
Seen in FidelityFX: 840f32d 2020-05-07 ffx_cacao.hlsl has edge-sensitive blurs of 1 to 8 iterations as single dispatches, with one 16x16 group covering several pixels per thread.
Where it doesn't help: on a graphics processor (RX 6800 XT), for 4 cheap steps of 3x3 over one number per pixel: use `ggmlvk-062` (Load the input region of an output tile once, border included); a pass for each step, each with its tile in shared memory, ran 1.47-1.62x faster

### ffx-049 — Request the wave width a kernel runs best with
Lens: gpu-rendering · Source: FidelityFX
Principle: Hardware that supports more than one wave width picks one by heuristics. If measurement shows that a kernel prefers a particular width, request it explicitly where the platform allows it, and fall back to the default elsewhere.
Why it is faster: A kernel with coherent work gains from wide waves with less scheduling overhead, while divergent work prefers narrow ones. Making it explicit removes the guess.
Applies elsewhere: Web / backend: Not controllable in most browsers; read the reported subgroup size and adapt. • Native / systems: Choice of vector width on CPUs where wide units lower the clock. • Audio / DSP / graphics: Post-processing kernels with uniform work per pixel. • Embedded: Selecting a DSP's single or dual-lane mode.
Watch out: The best width differs by GPU generation and by shader. Every width is one more variant to compile and test, so decide with measurements.
Seen in FidelityFX: c8fc17d 2022-06-20 The README explains width selection as a tool for optimisation, and the host code chooses 64-wide shaders on suitable DirectX 12 hardware.
