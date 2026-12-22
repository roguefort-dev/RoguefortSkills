# PFFFT — technique cards (19)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### pffft-NNN " pffft.md

### pffft-001 — Compose several levels of permutation into a single sweep
Lens: algorithms · Source: PFFFT
Principle: When nested stages each leave the data in a shuffled order, do not undo the shuffles one at a time. Work out the combined index mapping and apply it once, using a mixed-radix counter to walk the source positions.
Why it is faster: L stacked permutations need L sweeps of the array; their composition is still one permutation and needs one. A mixed-radix odometer yields the next source index with an add and an occasional carry, so no index table is needed.
Applies elsewhere: Web / backend: Collapse a chain of sort-key or column remappings into one index mapping before copying rows. • Native / systems: Fold axis transposes of a tensor library into one transpose. • Audio / DSP / graphics: Combine bit reversal, de-interleave and channel remap into one copy. • Embedded: Precompute one combined pin or sample order instead of remapping twice.
Watch out: The combined walk reads from many places at once. Past the number of streams the prefetcher or cache associativity can follow, two sweeps win.
Seen in PFFFT: 82e8f4a 2026-12-07 Did the real transform reorder in one sweep; with 25 simultaneous streams a phone core lost 4.4%. • bee5313 2026-12-07 Added a per-CPU limit counted in blocks, since the single sweep handles one stream per block. • 04e9bc0 2026-12-08 Did the same for multi-level splits, saving one sweep per extra level: +12.2% with 16 blocks on an EPYC 9V45, but up to 8.8% slower with 25 blocks on an EPYC 7763, so the stream count is capped per CPU.

### pffft-002 — Merge a leftover tiny stage into its neighbour as one larger kernel
Lens: algorithms · Source: PFFFT
Principle: When a size does not divide evenly, multi-stage algorithms end with a very small stage that has high overhead for little work. Combine it with the adjacent stage into one hand-written kernel of the product size.
Why it is faster: Every stage costs a full load and store of the data plus loop setup, however little arithmetic it does. A combined kernel keeps intermediates in registers and, at the last stage, needs no twiddle multiplications. Register count limits how large it can be.
Applies elsewhere: Web / backend: Batch a cheap final step into the previous query or RPC round. • Native / systems: Merge a leftover 2-way merge into a wider final merge in external sorting. • Audio / DSP / graphics: FFT, mixed-radix DCT and multi-stage resamplers. • Embedded: Unroll the final odd pass of a bit-serial or CRC loop.
Watch out: A kernel that needs more live values than registers spills and loses. Try the next size up and stop when it gets slower.
Seen in PFFFT: 2ce8a89 2026-03-20 Added a radix-8 kernel for 32-point transforms, 2-21% faster; a radix-16 version lost 4-6% and was dropped. • 5c321c4 2026-11-24 Merged the trailing 2 and 4 stages of complex transforms into one of 8. • 4a3cf5a 2026-11-24 Did the same for real transforms: on M2 +41.6% at 32 points, +24.1% at 128, +15.4% at 512. • 18b64f6 2026-11-24 Merged trailing 2 and 3 into a radix-6 kernel, about 2% on M2 and 1.6-3.4% on a Xeon 8573C. • 9403132 2026-11-24 Chose between radix 6 and 8 by whether the data fits in 32 KiB.

### pffft-003 — Leave intermediate data in the order the algorithm produces
Lens: laziness · Source: PFFFT · Also: KFR
Principle: If the consumer treats all elements alike, skip the step that sorts them into canonical order. Expose the reorder as a separate call for the few users who need it.
Why it is faster: A pointwise operation followed by the inverse step gives the same result in any consistent order. Skipping the reorder saves a whole permutation sweep in each direction, a poor memory pattern on large arrays.
Applies elsewhere: Web / backend: Do not sort results that will only be aggregated or put in a set. • Native / systems: Keep hash-partition order through a join and sort only at the end. • Audio / DSP / graphics: FFT convolution, spectral gain and correlation without bit reversal. • Embedded: Process DMA data in its hardware order and remap on output only.
Watch out: The native order is an internal contract that may vary by build or vector width. Never store it or send it to another machine.
Seen in PFFFT: 370d209 2011-11-19 The first import (pffft.h, pffft.c) already offered an unordered transform, a convolution step that works on that order, and a separate reorder function. • Also seen in KFR (kfr-006): 1940114 2018-11-27 The chirp-based DFT creates its inner plan with the internal order option, as the spectra are only multiplied pointwise and transformed back.

### pffft-004 — Compute loop geometry once at setup, not on every call
Lens: amortization · Source: PFFFT
Principle: Counts and strides that depend only on the configured size should be stored in the plan object. The hot call then reads them instead of dividing again.
Why it is faster: Integer division takes tens of cycles and cannot overlap well with the code waiting for it. For small inputs a few divides per stage are a visible share of the call; a load from the plan costs almost nothing.
Applies elsewhere: Web / backend: Compute shard sizes, page counts and format plans when the config loads. • Native / systems: Store a stride and a reciprocal in the container header. • Audio / DSP / graphics: Keep per-block constants in the filter state, updated only when parameters change. • Embedded: Valuable on cores without a hardware divider.
Watch out: Cached geometry must be rebuilt whenever the size changes. Keep it inside the immutable plan object.
Seen in PFFFT: c1f9c6d 2026-12-11 Removed two integer divides per pass, each 10-26 cycles depending on the core.

### pffft-005 — Index a sine table with a wrapping integer phase
Lens: lookup-tables · Source: PFFFT · Also: libvips
Principle: Represent phase as an unsigned integer in which the full range is one turn. The top bits index the table and overflow wraps the phase for free. Extend the table by a quarter period so that cosine is a fixed offset into the same data.
Why it is faster: No comparison or modulo is needed to wrap, and phase never loses precision over time. A 5/4-length table serves both functions with no second mask or table.
Applies elsewhere: Web / backend: Round-robin or consistent-hash positions kept as wrapping integers. • Native / systems: Angles in games stored as integer turns. • Audio / DSP / graphics: Wavetable oscillators and direct digital synthesis. • Embedded: Standard timer-interrupt sine generation for motors and tones.
Watch out: Table size limits spectral purity. Interpolate or dither if the spurs are audible or out of spec. This works for any fixed shift: repeat the first entries behind the end, as many as the shift is long.
Seen in PFFFT: 29eb847 2020-11-11 The decimating down-converter in pf_cic.cpp drives its mixer with a 64-bit fixed-point phase and a table of 5/4 period. • Also seen in libvips (libvips-035): 4d758af087 2014-03-24 Added the line form of the Hough transform with a table of sines. • ce1f236c4d 2018-02-02 Doubled the table so that the cosine index needs no remainder: "another 2x" faster.

### pffft-006 — Give the "loop runs once" case its own code
Lens: branching-fast-paths · Source: PFFFT · Also: Embree
Principle: Inner loops written for any count often run exactly once in one common configuration. Detect that at the outer level and call a version without the loop.
Why it is faster: With one iteration, loop control, pointer updates and constant broadcasts cost as much as the work. Straight-line code drops them and lets the compiler keep values in registers across outer iterations.
Applies elsewhere: Web / backend: Fast path for one-element batches in query or request handlers. • Native / systems: Matrix kernels with a single right-hand side. • Audio / DSP / graphics: Mono paths next to general multi-channel loops. • Embedded: Single-sample paths in block drivers.
Watch out: Each special case is more code to test and to cache. Add it only for counts that profiles show often. Such a path can keep all data in registers and so save the scratch buffer and the final combining loop as well.
Seen in PFFFT: 28614d1 2026-03-05 Added a branch for a single inner iteration in one radix pass, 1.5% less time at 9216 points in a local test. • df0c55e 2026-08-27 Gave the radix-4 passes the same fast path, with the coefficient loads moved out of the loop. • Also seen in Embree (embree-032): 929b09030b 2014-11-14 Stores the grid resolution in the patch and handles grids of at most 16 points directly in registers. • 27dce5f825 2014-11-24 Vectorised the generation of coordinates for such grids: "nice total speedup". • 334834727d 2017-01-26 Added a direct path for bilinear patches, which makes the linear mode "a lot faster" by the message.

### pffft-009 — Prefetch the output lines when a loop is stalled on stores
Lens: cpu-microopt · Source: PFFFT · Also: Eigen
Principle: If counters show the store buffer is full, prefetch the destination lines a short distance ahead, not the inputs. Decide once per call whether the data is large enough, rather than inside the loop.
Why it is faster: Stores that miss L1 hold their store-buffer entry until the line arrives, and a full buffer stops the pipeline. Requesting lines early lets stores retire quickly. For data already in L1 each prefetch is only wasted work.
Applies elsewhere: Web / backend: Mostly relevant in native extensions that fan rows out to many buffers. • Native / systems: Partitioning, scatter and struct-to-column conversion loops. • Audio / DSP / graphics: Multi-stream filter banks and transposes. • Embedded: Preload instructions on in-order cores, only for buffers beyond L1.
Watch out: It is specific to a CPU family. The same prefetch that wins on one vendor loses on another, so gate it by CPU and size. If the next output tile lies a large stride away, request it before the inner loop starts.
Seen in PFFFT: c3e1371 2026-11-24 40-50% of cycles were stalled on a full store buffer. Prefetching 128 bytes ahead from 24 KiB up gained 13.2% on a Xeon 6975P-C, 16.7% on an 8573C and 10.2% on an i7-8700B on average; Zen lost up to 6%. • c0eca16 2026-11-24 Extended it to complex transforms, about 5% more. • 85877c2 2026-11-24 Extended it to more passes (+1.5 to +4.7 points) and left single-stream passes to the hardware prefetcher. • ab313ef 2026-11-26 Used a lower threshold for the first pass, which writes a cold buffer: one size went from -8.7% to +6.3%. • a632826 2026-12-06 Removed prefetches of the first few vectors, about 12 ns per call and 7% at 32 floats on a Cortex-A7. • Also seen in Eigen (eigen-052): 8d0441052e 2014-03-31 Added prefetching of the result; the message says it helps to get more stable performance. • e972b55ec4 2015-02-13 Fixed the prefetches in the kernel of three packets by four columns. The message reports 10% on Nexus 4 and Nexus 5. • 692136350b 2015-02-25 Set the prefetch offset to zero after a series of measurements. The message found no significant effect of the offset on two x86 processors and a slight one on a Nexus 5.

### pffft-010 — Trigger a cache workaround on the aliasing stride, not on total size
Lens: cpu-microopt · Source: PFFFT
Principle: When several streams sit exactly a multiple of the L1 way size apart, they compete for the same cache set. Test the stride for that condition and enable the special path only then.
Why it is faster: With more streams than ways, lines evict each other before they are used, whatever the array size. A size threshold turns the workaround on for harmless cases and misses harmful ones; the stride test matches the real cause.
Applies elsewhere: Web / backend: Avoid power-of-two row strides in native column buffers, or detect them. • Native / systems: Matrix kernels, hash partitioning and ring buffers laid out at page multiples. • Audio / DSP / graphics: Delay lines and multi-channel buffers allocated at equal power-of-two spacing. • Embedded: Direct-mapped or two-way caches on small cores make this far more visible.
Watch out: If you control allocation, padding the stride removes the cause. The gate is for when the layout is fixed.
Seen in PFFFT: c60bccb 2026-12-16 Eight output streams spaced by a multiple of the 4 KiB way lost 1.5-5% on an EPYC 9V74. Prefetching for write only at those strides brought it to between -1.5% and +0.4%, and the loss was seen to follow the stride, not the size.

### pffft-012 — Reduce the angle exactly in integers before calling sine and cosine
Lens: cpu-microopt · Source: PFFFT
Principle: To tabulate cos and sin of 2 pi k / n, first fold k into the first eighth of a turn with integer arithmetic. Then call the library on a small angle and restore the result by swapping and negating.
Why it is faster: Rounding error in a floating-point angle grows with the angle. Integer folding is exact, so the table reaches the accuracy of the type. That accuracy can then be spent on faster kernels with fewer correction steps; the price is setup time only.
Applies elsewhere: Web / backend: Reduce day, degree or phase values modulo a cycle in integers before converting to floating point. • Native / systems: Any table built from a rational multiple of a constant. • Audio / DSP / graphics: Twiddle factors, windows and wavetables. • Embedded: Keep phase as an integer turn count and convert only the reduced part.
Watch out: Watch for integer overflow when k is scaled by 8. Compute the table in higher precision if setup time allows.
Seen in PFFFT: 29daa88 2026-11-26 Transform error fell to 0.55 of the old value for complex float and 0.53 for complex double, at up to twice the setup time.

### pffft-019 — Reshape a kernel when the compiler runs out of registers
Lens: compiler-build · Source: PFFFT · Also: Eigen
Principle: If a kernel is much slower than its instruction count suggests, look for spills in the compiled code. Then cut live values: reload constants, choose a denser store instruction or limit the register set.
Why it is faster: Each spill adds a store and a load, and on in-order cores they stall the pipeline. A small change of form can keep everything in registers. The fix is specific to compiler and target.
Applies elsewhere: Web / backend: Applies to native add-ons; in JITs, split huge functions. • Native / systems: Hand-tuned crypto, codec and matrix kernels. • Audio / DSP / graphics: Large butterflies and filter kernels with many coefficients. • Embedded: Common on Thumb and 32-bit ARM with few registers.
Watch out: These are tied to compiler versions. Comment the reason, keep a benchmark and re-test on upgrades. Fold constant offsets into one start position before the loop and advance by the stride only.
Seen in PFFFT: 857ad99 2026-12-03 One compiler produced code 23-33% slower with 32 double registers than with 16 on 32-bit ARM, so the smaller set is used. • 51a086b 2026-12-03 An interleaving store cut a sequence from 43 to 18 instructions where it had been 24% slower. • 2b6a336 2026-12-03 Kept per-period constants in a local array, 13-41% in the affected pass. • Also seen in Eigen (eigen-058): 47076bf00e 2016-01-20 Lets tensor accessors hold a direct pointer with the offset applied. The message reports about 35% for matrix times vector. • 141c2c53f4 2026-06-04 Turns off one scheduling pass for the kernel, because it moved loads too early. The comment counts 20 saved registers falling to 2 and about 2.1 times the speed on one ARM core.

### pffft-020 — Vectorise across independent subproblems instead of inside one
Lens: simd · Source: PFFFT
Principle: Split the input into as many interleaved subproblems as there are SIMD lanes, run the plain scalar algorithm with every variable replaced by a vector, then combine with one transpose-and-merge step.
Why it is faster: Vectorising inside an irregular kernel needs shuffles at each step. Across subproblems every operation is lane-wise, so the scalar code carries over with no shuffles and full lane use. Only the final combine step is SIMD-specific.
Applies elsewhere: Web / backend: Hash or parse several independent keys in parallel lanes. • Native / systems: Multi-buffer hashing, batched tree walks and batched small matrices. • Audio / DSP / graphics: Run four voices or channels of a recursive filter in one vector. • Embedded: Dual 16-bit operations on two channels at once.
Watch out: The input must be large enough to split; a scalar fallback is needed below the minimum size, and wide lanes raise that minimum.
Seen in PFFFT: 370d209 2011-11-19 The first import ran classic scalar FFT passes on four-lane vectors, followed by a 4 x 4 transpose and a merging step. • 230dcf7 2026-12-18 Generalised the merge to eight lanes with an 8 x 8 step. • 9654181 2026-12-18 Built an eight-lane twin of the engine for AVX2 float and AVX-512 double: 1-67% faster than four lanes when prefetching was left out.

### pffft-021 — Use wider registers by pairing two rows, keeping the narrow layout
Lens: simd · Source: PFFFT · Also: BLAKE3
Principle: To benefit from registers twice as wide without changing the data format, load two consecutive narrow vectors, or a real and imaginary pair, into one register and run the same kernel on both.
Why it is faster: Instruction count for arithmetic drops by almost half while tables, layouts and the rest of the code stay valid. Pairing real with imaginary parts can cost lane swaps, so gains stay under two times.
Applies elsewhere: Web / backend: Widen a hot decode loop in a native module without a format migration. • Native / systems: Move SSE code to AVX2 or NEON code to SVE step by step. • Audio / DSP / graphics: Process stereo pairs or two scanlines per register. • Embedded: Pack two 16-bit samples in one 32-bit SIMD word.
Watch out: Beyond L2 the memory limits speed and wide code gains nothing. Check that loads do not straddle recent narrow stores. Complete states of separate items can be paired this way too, which suits remainders too small for one item per lane.
Seen in PFFFT: 01d81e8 2026-12-11 Ran two rows per 256-bit register; a static analyser reported 11-43% fewer cycles per butterfly. • 6ac637e 2026-12-11 Gave the matching backward pass the same two-row form. • 2c9eebc 2026-12-12 Left it off on cores that split 256-bit operations into halves: a model gave 16.1-17.6 cycles per butterfly against 13.6-15.9 for the narrow loops. • 38ef728 2026-12-16 Limited it to arrays up to 256 KiB for one compiler, where complex transforms gained 5-19%. • Also seen in BLAKE3 (blake3-031): b6b3c27 2020-02-11 The AVX2 assembly handles leftover inputs in pairs with one state in each half of a register, inserting the second input into the upper half on load. • b28fedc 2026-11-27 Corrected loads in this code that read more bytes than needed, by using 16-byte loads before the insert.

### pffft-022 — Move register halves through load and store ports, not the shuffle port
Lens: simd · Source: PFFFT
Principle: Rearranging data between vectors can often be done by loading or storing half-registers at the right addresses. Prefer that when shuffles are what limits the loop, and choose the shortest shuffle network otherwise.
Why it is faster: Many x86 cores have one port for cross-lane shuffles but several for loads and stores. Moving work to idle ports raises throughput without changing the arithmetic. Which form wins depends on the core and compiler.
Applies elsewhere: Web / backend: Relevant for WASM SIMD, where the engine picks the real instruction. • Native / systems: Transpose, interleave and table conversion kernels. • Audio / DSP / graphics: Planar/interleaved sample conversion and matrix transposes. • Embedded: Use paired load/store instructions to swap halves for free.
Watch out: Do not generalise from one core. Inspect port pressure in a static analyser and confirm on hardware.
Seen in PFFFT: 4ff7dbf 2026-08-27 Chose a different shuffle order for WebAssembly, 39.4 to 41.3 GFlop/s. • caa6bb8 2026-11-25 Cut the reorder from 8 shuffles to 4 per block, 48.3 to 36.2 cycles in a Skylake model. • 7f0eb2f 2026-11-25 Used 128-bit pair loads and stores instead, 48.3 to 29.3 cycles per block. • c99e497 2026-12-18 For one compiler with AVX-512 the opposite held: whole stores with 24-28 shuffles beat 16 half stores with 40, a 3-7% loss undone.

### pffft-026 — Buffer each output stream until a whole cache line can be written
Lens: memory-layout · Source: PFFFT
Principle: When a loop scatters small vectors to several output streams, collect enough results per stream to fill a full cache line and store them back to back. This helps on cores that can claim a fully overwritten line without reading it first.
Why it is faster: A store that covers part of a line normally forces the old line to be read from memory. Consecutive stores covering the whole line let many cores skip that read, which cuts memory traffic. It needs more live registers, so register-poor targets can spill and lose.
Applies elsewhere: Web / backend: Fill a whole block of a column buffer before moving to the next column when splitting rows. • Native / systems: Software write-combining for radix partitioning and hash joins. • Audio / DSP / graphics: De-interleaving many-channel audio or splitting planar images. • Embedded: Group writes to match the external memory burst length.
Watch out: The gain depends on the core. Check read bandwidth counters, and expect a loss in cache or when registers run out.
Seen in PFFFT: 63f7776 2026-12-04 Reads fell from 32 to 16 MiB per 16 MiB moved and the cost per level from 9.5 to 5.5 million cycles on a phone; no change on M2. • da32d5f 2026-12-04 A 16 MiB real transform read 240 MiB instead of 456. • 5b61a3e 2026-12-04 Traffic fell from 44 MiB to 28-31 MiB in the fused pass, and a 2M-point run from 83.5 to 79.2 million cycles. • 0b07f40 2026-12-04 Set limits per CPU: some Xeons gained 0.5-15.2% on doubles, Zen 3 lost 4.6-8.2% and never uses it, and 32-bit ARM lost up to 32% to spills. • 1f2d348 2026-12-12 Stored both halves of a line one after the other; storing them apart was 2-5% slower on a Xeon 8370C.

### pffft-027 — Handle the edge cases of a row while the row is still in cache
Lens: memory-layout · Source: PFFFT
Principle: Kernels often do the first element, the middle and the last element of every row in three separate loops over all rows. Swap the loops so each row gets all three parts before moving on.
Why it is faster: Separate loops walk the same memory several times, so out of cache each line is fetched once per loop. Finishing a row at once needs one walk and also gives the prefetcher a simple forward pattern.
Applies elsewhere: Web / backend: Compute a record header, body and trailer together instead of in three loops over all records. • Native / systems: Boundary handling in stencils and matrix kernels. • Audio / DSP / graphics: Do left edge, interior and right edge of each scanline in turn. • Embedded: Finish one sensor frame, including its checksum, before the next.
Watch out: With very short rows the loop overhead of the middle part dominates. Specialise those lengths.
Seen in PFFFT: 183d52c 2026-11-24 Put the tail right after each row in the float passes; the separate loop was 3-5 points slower. • 8f94be4 2026-12-04 Merged three walks into one. A pass that had read 97 MiB and written 55 MiB dropped to 33 and 18; an EPYC 7763 gained 5-20% from 32768 points and Neoverse V3 2-10% beyond L1.

### pffft-029 — Use a cheaper product when one operand is known to be real
Lens: signal-processing · Source: PFFFT
Principle: A symmetric, zero-phase filter has a purely real frequency response. Detect or require that and multiply each complex bin by one real number.
Why it is faster: A complex product needs four multiplications and two additions; a real scale needs two multiplications. The filter table also halves, which saves loads and cache space.
Applies elsewhere: Web / backend: Use the diagonal or identity path when a permission or transform matrix is trivially structured. • Native / systems: Symmetric, diagonal and triangular matrix kernels. • Audio / DSP / graphics: Linear-phase FIR by FFT with the delay removed, blur kernels, equal-gain EQ curves. • Embedded: Store half the coefficients of a symmetric filter.
Watch out: The filter must be centred at time zero with wrap-around; otherwise the imaginary part is not zero. Verify it at setup.
Seen in PFFFT: 1c92c3b 2026-08-24 Added a multiply routine for real-only spectra: two multiplications per bin instead of four, and 1.47x to 1.60x the speed of the general one on M2.

### pffft-032 — Decimate with integrators and combs in wrapping integers
Lens: signal-processing · Source: PFFFT
Principle: A cascade of running sums at the input rate, then differences at the output rate, equals a moving-average filter of any length without multiplications. Use unsigned integers and let them wrap.
Why it is faster: Cost per input sample is one addition per stage, whatever the decimation ratio. Wrap-around cancels exactly in the differences, so sums need no scaling. The response droops, so a small correction filter usually follows.
Applies elsewhere: Web / backend: Rolling-window totals from two reads of a cumulative counter that may wrap. • Native / systems: Prefix sums for box filters and range queries. • Audio / DSP / graphics: Software radio front ends, sigma-delta decoding, large box blurs. • Embedded: The classic multiplier-free decimator for PDM microphones.
Watch out: The word must hold input bits plus stages times log2(ratio). Floating point does not work here because errors never cancel.
Seen in PFFFT: 29eb847 2020-11-11 Added such a decimator with a table-driven mixer (pf_cic.cpp): the last sum and first difference collapse into a block sum, and sums use the previous iteration values so they can overlap. • a1df6ed 2026-12-02 Moved the sums to unsigned types so that wrapping is well defined.

### pffft-033 — Pick thresholds from a per-CPU table at setup
Lens: platform · Source: PFFFT · Also: Folly, Eigen
Principle: Cutoffs for prefetching, blocking or wide registers differ by core. Detect the CPU family once, copy its tuned limits into the plan, and let the hot code compare against those.
Why it is faster: A single constant is a compromise that costs some CPUs several percent. Reading a field from the plan is as cheap as a constant, so tuning adds no run-time cost.
Applies elsewhere: Web / backend: Choose worker count and batch size from the detected instance type at start. • Native / systems: Memcpy, sort and hash-join cutoffs by microarchitecture. • Audio / DSP / graphics: Choose tile or workgroup size by GPU family. • Embedded: Board-specific tables for flash wait states and cache size.
Watch out: Unknown CPUs need safe defaults. The table ages, so store the script that produces it next to it. Derive the limit for non-temporal stores from the size of the last-level cache. Read cache sizes at start, count only your share of a shared level, and clamp missing values.
Seen in PFFFT: 620190b 2026-11-26 Moved the split, prefetch and radix-6 limits from compile-time constants in the transforms to values decided once at setup. • e9670d4 2026-11-26 Let programs read the default limits, change a field and create a setup with their own values. • 896ace0 2026-11-26 Detected the CPU once per process and took its limits from the first matching row of a table keyed by vendor, model and cache sizes. • e53b979 2026-12-06 Filled in blocking thresholds from sweeps on several machines. • 6e39266 2026-12-16 Turned a fixed 512-byte limit for wide complex kernels into per-CPU lower and upper limits. • Also seen in Folly (folly-160): b12621520b 2023-10-25 First introduced one fixed limit for switching to the string-move instruction. • 22183a4d29 2026-11-04 Began 512-bit CRC folding at 1024 bytes on AMD and at 4096 on Intel; 1.89x at 8 KiB on one AMD part. • 2026c324a1 2026-12-04 Set CRC thresholds for five server CPUs, using the sizes and cache states seen in production. • 292c0b5449 2026-12-08 Tuned copying per CPU: up to 2.4x faster for 1–16 KiB on AMD. Two earlier landings (d8b1004fd, 9bfb05029) were backed out, the second because a binary rewriter trapped the new wide instructions. • Also seen in Eigen (eigen-049): 0212eec23f 2010-06-21 Block sizes are computed from cache sizes found at run time, with fallbacks of 8 KB and 1 MB for unknown caches. • 4946d758c9 2015-11-20 Moved the query into the constructor of a static object, so that the first use is safe from any thread. • f15ef42591 2026-04-21 Replaced a fixed limit of 32,000 bytes in the matrix-vector product by the detected first cache. • cc36112318 2026-08-30 Reads the topology from sysfs on Linux and sizes the right panel by the share of the last cache that belongs to one core. The comment warns that a panel of the full size would evict the data of all other cores.

### pffft-035 — Benchmark at several code alignments and keep the fastest batches
Lens: observability · Source: PFFFT
Principle: Moving unchanged code by a few bytes can alter its speed. Build with different padding, count cycles in short batches, interleave the candidates in random order and compare minimum times.
Why it is faster: Branch predictors and the decoded-instruction cache depend on addresses, so a single build measures layout luck as well as the change. Short batches with a minimum filter out interrupts and clock changes, which only add time.
Applies elsewhere: Web / backend: Interleave A and B runs in one process rather than comparing two separate runs. • Native / systems: Any micro-optimisation claimed at under 5%. • Audio / DSP / graphics: Measure DSP kernels in cycles per sample with the minimum of many blocks. • Embedded: Flash line alignment has the same effect; vary the link address.
Watch out: The minimum hides costs that are part of real life, such as cold caches. Measure those in a separate test.
Seen in PFFFT: 3341b52 2026-11-20 Used cycle counters and batches of about 300 microseconds, keeping the fastest; spread fell to 0.001-0.5% from 12%. • b4947ab 2026-11-27 Added layout padding to the benchmark and documented that the same code, moved, changed by up to 16% on an EPYC 7763.
