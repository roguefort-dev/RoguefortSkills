# xxHash — technique cards (25)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### xxhash-NNN " xxhash.md

### xxhash-001 — Find duplicates by filtering first and storing only the suspects
Lens: algorithms · Source: xxHash
Principle: When unique items vastly outnumber duplicates and the sequence can be generated again, run it twice. The first pass records occupancy in a compact probabilistic filter; the second stores only items whose slot was hit more than once. Sort those and compare neighbours.
Why it is faster: Storing every item costs its full size, while a filter costs a byte or two. False positives only add extra candidates, which the exact comparison removes, and no real duplicate can be missed. It trades a second generation pass for a large reduction in memory.
Applies elsewhere: Web / backend: finding repeated events or identifiers in logs that can be read twice. • Native / systems: duplicate file or block detection, and singleton removal before a join. • Audio / DSP / graphics: finding repeated tiles or samples in a large asset set. • Embedded: duplicate detection with little memory when the source can be replayed.
Watch out: The generator must be deterministic. An undersized filter marks nearly everything as suspect; the project recommends about 2 bytes per item. The tool describes the filter mode as slower, so use it when memory is the limit.
Seen in xxHash: dadcbc4a0f 2020-02-28 The brute-force collision tester works in these three steps. Its README explains that 24 billion 64-bit hashes need 192 GB when stored, while a 32 GB filter leaves candidates that need about 14 GB.

### xxhash-004 — Let callers supply expanded key material and skip per-call derivation
Lens: caching · Source: xxHash
Principle: If a small parameter expands into a table at every call, offer an entry point that takes the prepared table. Send small inputs, which do not need the table, straight to the path that uses the small parameter.
Why it is faster: Expansion is a fixed cost, so it weighs most on inputs just large enough to need it. Callers normally use one seed for millions of keys, and one expansion can serve them all. The default parameter can use a static table with no expansion at all.
Applies elsewhere: Web / backend: prepared statements, compiled regular expressions and imported signing keys. • Native / systems: cipher key schedules and keyed hash tables. • Audio / DSP / graphics: filter coefficients and window tables per parameter set. • Embedded: store the expanded table in flash.
Watch out: Two parameters that must agree can disagree. Provide the generator next to the entry point and test that both routes give identical results.
Seen in xxHash: 4470a5331c 2019-03-17 XXH3 keys start to be customized from the seed on each long-input call. • 0bced63140 2020-05-27 For callers who still pass only a seed, the expansion itself is vectorized. • 665424e720 2021-08-25 A variant takes both the seed and the prepared secret. The documentation notes that on-the-fly generation is fast but perceptible for keys under 1 KB, and that results match the seeded variant. • dfbd52684f 2021-08-26 The 128-bit hash receives the same variant.

### xxhash-005 — Read short inputs with two overlapping loads instead of a byte loop
Lens: branching-fast-paths · Source: xxHash · Also: Abseil
Principle: Any length between w and 2w bytes is covered by one w-byte load at the start and one at the end. Divide small sizes into a few such classes and each class becomes straight-line code without a loop.
Why it is faster: Byte loops on tiny inputs spend their time on loop overhead and on a badly predicted exit. Two loads are independent and have a fixed cost whatever the length is within the class. Bytes read twice are harmless if the consumer tolerates it or if the length is mixed in.
Applies elsewhere: Web / backend: key comparison and hashing for hash maps, where most keys are short. • Native / systems: small memory copies, string equality and tag lookup. • Audio / DSP / graphics: partial vector tails using a final unaligned vector load. • Embedded: only where unaligned loads are supported.
Watch out: Never read outside the buffer: each class needs its own minimum length. If the result does not include the length, overlapping reads can make inputs such as "aa" and "aaa" look identical. For one to three bytes, read the first, middle and last byte.
Seen in xxHash: 45f39e6d34 2019-02-26 The first XXH3 has separate routines for 1 to 3, 4 to 8 and 9 to 16 bytes. The smallest reads first, middle and last byte; the others read one word at each end. • cd33dce88f 2019-06-11 The seeded and keyed variants of these paths are merged into one set of functions. • 0a5f34f8cf 2020-02-13 The 4 to 8 byte mix is reworked for quality, with a note that it should also be slightly faster. • Also seen in Abseil (abseil-039): 74eee2aff6 2023-01-07 Replaces the 9 to 16 byte case by a sequence found with machine learning. • 86c7331fb6 2024-12-30 Replaces that again with one multiply, tests for up to 8 bytes first, and adds a case for up to 32 bytes; this accepts lower hash quality for lower latency, and load tests confirmed the gain. • d498bf66ef 2025-01-13 Separates integer hashing from the string case so the short reads can be tuned for strings. • 9109163f1c 2025-05-12 Simplifies the wide read so that it does not depend on byte order.

### xxhash-006 — Cover a range of lengths by nesting thresholds and reading from both ends
Lens: branching-fast-paths · Source: xxHash
Principle: For medium inputs, consume blocks in pairs, one from the front and one from the back, and let a few nested comparisons decide how many pairs run. Each comparison covers a whole range of lengths, and the innermost blocks may overlap.
Why it is faster: Lengths 17 to 128 need at most three comparisons and no loop counter, remainder handling or variable-length tail. All reads use fixed offsets from the start or the end, so the compiler emits straight-line code.
Applies elsewhere: Web / backend: comparing or hashing medium-length identifiers and URLs. • Native / systems: memory copy and compare for sizes under a few cache lines. • Audio / DSP / graphics: small-kernel edge handling. • Embedded: prefer the loop when flash is tight.
Watch out: Code size grows with the number of thresholds and random lengths still mispredict. Overlapping blocks are only valid when the operation tolerates repeats or the format defines them.
Seen in xxHash: 593c514654 2019-06-17 Lengths from 129 to 240 get their own path: a fixed count of eight rounds, a short loop and one final overlapping block. • fdf28f6817 2021-12-29 A loop version is used when optimizing for size. The source describes it as smaller and cleaner but slightly slower. • 21804396b4 2023-07-19 The nested form with a single accumulator is the one in use, restored to reproduce the performance of version 0.8.1.

### xxhash-007 — Finish the tail with small loops, not a fully unrolled jump table
Lens: branching-fast-paths · Source: xxHash
Principle: A switch over every possible remainder replaces several loop branches by one indirect jump, but it replicates the tail code for each case. Unless measurements clearly favour it, use a short loop per element size.
Why it is faster: The loops share one copy of each step, so they fit the instruction cache and can be inlined at the call site. The jump table is a single branch, but an indirect one that also mispredicts on random lengths, and it prevents inlining because of its size.
Applies elsewhere: Web / backend: skip hand-unrolled remainder handling in JIT languages; it often exceeds inlining limits. • Native / systems: tails of copies, checksums and decoders. • Embedded: saves flash and is easier to test completely.
Watch out: A microbenchmark that calls one function in isolation favours the switch, because its code is always cached and the length is predictable. Benchmark with random lengths and inside a real caller.
Seen in xxHash: 3bb5bb64ba 2018-02-19 XXH32 first adopted the switch, for a small gain of 5 to 10% with small keys of unpredictable length. • 0e5dab97db 2018-02-20 XXH64 followed one day later. • 288f7dcb59 2019-05-17 A build option returns to loops, chosen automatically for XXH64 on 32-bit targets where the unrolled tail was the largest function in the program and slowed things down. • 94e7193eea 2021-03-25 AArch64 is moved to the loop too, since unrolling did not justify the code size. • 7bf3d9f331 2021-03-26 The XXH64 switch is removed for good: it performs generally worse than the simple loop, especially on 32-bit and ARM systems, and inflates the binary. • dcb69ac3ef 2021-08-23 GCC builds select the loop form by default.

### xxhash-009 — Count full blocks from length minus one so the last block is never empty
Lens: branching-fast-paths · Source: xxHash
Principle: Splitting a length into full blocks plus a remainder creates a special case when the remainder is zero. Using length minus one guarantees that between one byte and one full block is always left for the final step.
Why it is faster: The test for an empty remainder disappears, and so does work that only matters between blocks, such as a state scramble after the last full block. In streaming code the same rule means the buffer always holds some data when finalizing.
Applies elsewhere: Web / backend: pagination and chunked uploads, where the last chunk is always present and flagged as last. • Native / systems: framed file formats and block ciphers with a distinct final block. • Audio / DSP / graphics: tiling a surface so the final tile is always handled by the edge path.
Watch out: Handle length zero separately, because zero minus one wraps to a huge value with unsigned types. If the skipped work affects the output, this is a format change.
Seen in xxHash: 6e5d5d7668 2020-06-22 XXH3 no longer scrambles when the input length is a multiple of the block size, and the "is there a partial stripe" branches turn into unconditional code in both one-shot and streaming paths. • 9c1a86e259 2021-11-27 The streaming per-block path uses the same rule: its stripe count is derived from the remaining length minus one, leaving some bytes for the buffer.

### xxhash-014 — Load large constants from memory when building them stalls the integer pipes
Lens: cpu-microopt · Source: xxHash
Principle: Fixed-width instruction sets build a 64-bit constant with several dependent moves. In a loop unrolled over many different constants, reading them from a table can be faster, even if a single constant is cheaper to build.
Why it is faster: The move chains all compete for the integer pipes that also do the arithmetic, while the load pipes sit idle. Loading spreads the work over more units. Hiding the table address from the optimizer stops it from folding the values back into code.
Applies elsewhere: Native / systems: key schedules, polynomial coefficients and magic-number tables on ARM and RISC-V. • Audio / DSP / graphics: coefficient blocks for unrolled filters. • Embedded: weigh it against flash wait states, which can make loads the slower choice.
Watch out: A cold table costs a cache miss that immediate moves do not. An assertion which tells the optimizer that the pointer is unchanged undoes the barrier, as the project found.
Seen in xxHash: 267bf16826 2020-03-12 Forcing loads in the seeded key derivation on AArch64 clang raises 256-byte seeded hashing from 2654.4 to 3202.9 MB/s on a Snapdragon 835. • acfcfa97ef 2022-07-08 On AVX-512, ordinary loads replace streaming loads in the same routine, since the special form blocked the compilers from fusing the load with the arithmetic. • e701df3908 2023-03-01 The trick is extended to GCC, which had started to generate the same chains.

### xxhash-015 — Position a partial product with the constant instead of a shift
Lens: cpu-microopt · Source: xxHash
Principle: Multiplying a wide value by a narrow constant needs the upper partial product moved up by half a word. If the constant is stored as {0, c} and multiplied lane by lane at half width, that product lands in the upper half directly and the lower half becomes zero.
Why it is faster: The expand, multiply and shift sequence becomes one half-width multiply. This works because bits of the upper product that overflow the word are discarded in any case.
Applies elsewhere: Native / systems: emulated 64-bit multiplies in hash and random number code. • Audio / DSP / graphics: fixed-point scaling where a zero coefficient lane replaces a mask. • Embedded: packed halfword multiplies can clear and place a field in the same way.
Watch out: It is only valid modulo the word size; if the discarded upper bits are needed, use the widening form. Half-width low multiplies are slow on some vector units.
Seen in xxHash: c9a747017d 2023-03-14 The NEON scramble step multiplies by {0, prime, 0, prime} to cancel the unwanted bits, replacing a narrow, multiply and shift sequence.

### xxhash-016 — Build the core step from an operation every target does quickly
Lens: cpu-microopt · Source: xxHash
Principle: An algorithm meant to be fast everywhere should rest on an operation that is a single instruction on small scalar cores, desktop cores and vector units. The 32x32 to 64-bit multiply is one, while a full 64-bit multiply is emulated on many of them. Compensate for the weaker step in the structure around it.
Why it is faster: Eight 64-bit lanes of 32x32 multiplies fit straight into existing vector instructions, and a 32-bit CPU needs one multiply per lane. A product loses information when one factor is zero, so the raw input is also added to a neighbouring lane. That repair costs an addition, not a stronger multiply.
Applies elsewhere: Web / backend: 32-bit integer multiply is the fast primitive in JavaScript, so design hash functions around it. • Audio / DSP / graphics: pick kernels around the widening multiply-add your vector unit provides. • Embedded: a 32x32 to 64 multiply is one instruction on most 32-bit cores.
Watch out: Weak steps need validation with statistical and collision tests, and the output format is frozen once data has been stored with it. Very small instruction sets such as Thumb-1 have no such multiply and call a library routine.
Seen in xxHash: 45f39e6d34 2019-02-26 XXH3 begins with a step of this kind, with scalar, SSE2 and AVX2 versions of the same loop. The README lists 31.5 GB/s with SSE2 and 59.4 GB/s with AVX2, against 19.4 GB/s for XXH64. • a5d5bf778f 2019-03-08 The step is changed so that one member can no longer nullify another. • cd3ab0100d 2019-03-18 Keys are combined by exclusive-or instead of addition, because measurement on SSE and AVX showed no speed difference and it makes collisions harder to engineer. • f03c94f2fa 2019-03-25 The periodic scramble also moves to a single 32-bit prime.

### xxhash-017 — Pick shift distances that avoid crossing registers on narrow CPUs
Lens: cpu-microopt · Source: xxHash
Principle: When a design leaves a shift amount free, choose one at or above the native word size of the smallest target. A 64-bit xor-shift by 47 touches one half on a 32-bit machine, while a shift by 13 needs both halves and a funnel shift.
Why it is faster: With a distance under 32, each output half mixes bits from two registers. At 32 or more the upper half does not change and the lower half needs one shift and one exclusive-or. On 64-bit targets both choices cost the same.
Applies elsewhere: Web / backend: JavaScript hash code that keeps 64-bit values as two 32-bit halves. • Native / systems: mixers and random generators shared between 32-bit and 64-bit builds. • Embedded: rotate or shift 64-bit timestamps and fixed-point values by whole words where possible.
Watch out: The distance also decides mixing quality, so rerun quality tests after changing it. It is a design-time decision, since changing it alters stored results.
Seen in xxHash: 2685b58257 2020-02-27 A comment records this rule with both expansions side by side, as part of the subset of 64-bit operations that XXH3 allows itself.

### xxhash-018 — Express narrow operands so the fused narrow multiply-add is used
Lens: cpu-microopt · Source: xxHash
Principle: If both factors are known to fit in half a word, tell the compiler by converting to the narrow type and back, not by masking a wide value. It can then select the narrow widening multiply-add.
Why it is faster: A mask leaves the compiler with a full-width multiply plus an extra and. The narrow multiply-add has shorter latency on many cores and discards the upper bits by itself. Its accumulator operand should be the value that is ready last, since it is read late in the pipeline.
Applies elsewhere: Web / backend: use the 32-bit multiply primitive of your runtime when operands are known to be small. • Native / systems: hash steps, limb arithmetic and index calculations on 64-bit ARM. • Embedded: long multiply-accumulate instructions replace a multiply, an add and a carry.
Watch out: Forcing the choice with inline assembly fixes the instruction for every core, so confine it to architectures where it was checked and keep a plain fallback.
Seen in xxHash: 558c9a97bf 2020-02-21 The 32x32 multiply helper switches from masks to a narrowing cast, because older compilers emitted the mask and a full 64-bit multiply. • e701df3908 2023-03-01 AArch64 code forces the 32-bit long multiply-add. The full 64-bit form is documented as having 4 cycles more latency and a 2 cycle stall on little cores. The vector version also keeps the multiply-accumulate ahead of the final add.

### xxhash-019 — Order the partial products so a wide multiply needs no carry tests
Lens: cpu-microopt · Source: xxHash
Principle: A double-width product is the sum of four half-width products. Add the pieces in an order where each intermediate sum provably fits in a word, and every carry comparison disappears.
Why it is faster: The largest half-width product leaves room for two more half-width values, so the upper half of the low product, the lower half of one cross product and the whole other cross product can be summed without overflow. That removes compares, conditional adds and long carry chains, and lets compilers use multiply-accumulate instructions.
Applies elsewhere: Web / backend: 64-bit hashing and random numbers in runtimes with only 32-bit integer multiply. • Native / systems: big-number limbs, fixed-point scaling and multiply-based range reduction. • Audio / DSP / graphics: high-precision phase accumulators on 32-bit DSPs. • Embedded: maps to long multiply-accumulate-accumulate instructions.
Watch out: Use the native wide multiply first when there is one; this is the fallback. The no-overflow argument depends on the exact order of additions, so test with all-ones operands.
Seen in xxHash: a951c0aeba 2019-03-06 A 32-bit fallback for the 64x64 multiply is added, using four products and explicit carry comparisons. • 7558f18493 2019-03-07 It is replaced by an improved routine, with compiler intrinsics where a native long multiply exists. • c94e68d705 2019-09-16 The multiply is rewritten and documented as one shared helper, replacing cryptic inline assembly. • 15abfc22c7 2021-10-28 MSVC on ARM64 is given the native high-multiply intrinsic instead of the portable path.

### xxhash-020 — Fold a masked add into the multiplier constant
Lens: cpu-microopt · Source: xxHash
Principle: An expression that adds the high part of a value to a product of its low part needs a mask to separate the two. Because x equals its high part plus its low part, adding all of x and multiplying by one less gives the same sum.
Why it is faster: The mask costs a constant load and an instruction. The identity high + low*c = x + low*(c-1) moves the correction into a compile-time constant, at no run-time cost.
Applies elsewhere: Web / backend: packed keys that combine a scaled low field with an untouched high field. • Native / systems: address and tag calculations, fixed-point rescaling. • Embedded: saves a literal-pool load for the mask.
Watch out: It relies on wrapping unsigned arithmetic. On CPUs narrower than the word the original form can be better, which is why both exist here.
Seen in xxHash: 4bc56e466d 2020-02-28 The comment derives the identity step by step for the 9 to 16 byte 128-bit hash. The literal masked form is kept on 32-bit targets, where the split is free and the merged form would add a carry.

### xxhash-024 — Set unrolling explicitly for the hot loop, per compiler
Lens: compiler-build · Source: xxHash
Principle: Compilers choose unroll factors by heuristics that may be too timid or too aggressive for a short, dense kernel. Mark that one loop, or limit the optimization level for that file, based on measurement.
Why it is faster: Unrolling removes loop overhead and exposes independent work to the scheduler. Too much of it exceeds the micro-op cache and spills registers. The right value differs between compilers for identical source, so a global flag will be wrong for one of them.
Applies elsewhere: Native / systems: decoders, hash kernels and matrix loops built with more than one compiler. • Audio / DSP / graphics: inner filter loops with short, fixed trip counts. • Embedded: unroll one loop by pragma and compile everything else for size.
Watch out: These hints age. The Clang pragma was dropped later in c94e68d705, and unroll pragmas need a compiler version check (3e4af280ee). Record the measurement next to each.
Seen in xxHash: c5953f132c 2019-03-08 An unroll hint for Clang on the accumulate loop gives a 1.4 to 1.5x speedup, with throughput going from 15 to 21 GB/s. • 11ded569a6 2019-04-25 The forced unrolling is disabled for Clang on ARM, where it is detrimental. • 5309e282ce 2020-02-21 GCC with AVX2 is held at -O2 because it goes overboard with unrolling at -O3 and ends up slower than MSVC and Clang. • abf8f03887 2021-12-06 GCC is made to unroll the scalar lane loop on 32-bit ARM, which is 20% faster on ARMv6.

### xxhash-025 — Derive every address from one counter and bound it by the raw length
Lens: compiler-build · Source: xxHash
Principle: Write loops with a single index, compute each pointer from it, and compare it with a value already at hand. Avoid separately advanced pointers and trip counts obtained by dividing.
Why it is faster: Vectorizers and address-mode selection work best on a simple indexed form. A division that is multiplied back only truncates low bits, and compilers do emit both shifts. Biasing the index by one block lets the unmodified length serve as the bound.
Applies elsewhere: Web / backend: simple counted loops over typed arrays let JITs remove bounds checks. • Native / systems: any loop walking two or more arrays in step. • Audio / DSP / graphics: planar channel buffers indexed by one sample counter. • Embedded: some cores prefer post-increment pointers, so compare both.
Watch out: The bound must not overflow: "end + 32" can wrap when lengths approach the maximum of the type. The same rewrite caused small regressions for the 64-bit variant on Apple M1 and was not applied there. In our benchmark it mostly tied with the plain loop, because current compilers often do this themselves.
Seen in xxHash: a39b22e01b 2019-06-07 Indexing the key by the loop counter instead of advancing its pointer takes the scalar path from 20 to 24 GB/s with Apple LLVM 10. • 9b6fa1067f 2019-10-03 The scalar accumulate loop is rewritten in a plain indexed form because neither GCC nor Clang could follow the previous one. • 755445db88 2023-01-11 The 129 to 240 byte loop uses the unchanged length as its upper bound, removing a pair of shifts on x86 and some on AArch64.

### xxhash-027 — Declare functions without side effects so repeated calls can be merged
Lens: compiler-build · Source: xxHash
Principle: If a function only reads its arguments and the memory they point to, state that in its declaration. The compiler may then merge repeated calls with the same inputs or move them out of loops, even without seeing the body.
Why it is faster: A call to an external function must normally be assumed to change any memory. That blocks merging and forces values to be reloaded after the call. The annotation removes the assumption at no run-time cost.
Applies elsewhere: Native / systems: length, hash, compare and lookup functions exported from a shared library. • Audio / DSP / graphics: math helpers kept in a separate translation unit. • Embedded: accessor functions for configuration tables.
Watch out: A wrong annotation gives silent miscompilation: calls whose result is unused can vanish, along with any logging or counter inside. Functions that write through a pointer do not qualify.
Seen in xxHash: 08aff8bfd0 2021-12-11 The one-shot hash, digest and canonical conversion functions are declared pure. • 74eafa97ca 2021-12-11 The stricter form, for results that depend on the arguments alone, goes on the version function. The message says it does not affect much but is a starting point.

### xxhash-029 — Sort plain keys with a sort that inlines the comparison
Lens: compiler-build · Source: xxHash
Principle: A sort routine that takes a comparison callback makes an indirect call for each comparison. For simple keys, use a generic sort that is instantiated for the type, so the comparison becomes one inline instruction.
Why it is faster: Sorting n items takes on the order of n log n comparisons. With integers the comparison is a single instruction and the call around it is most of the cost. An instantiated sort can also keep keys in registers.
Applies elsewhere: Web / backend: use typed array sort for numbers rather than a comparator callback. • Native / systems: templates, monomorphized generics or macro-generated sorts for fixed key types. • Audio / DSP / graphics: sort draw keys packed into one integer. • Embedded: a small insertion sort written for the type beats the library routine on short lists.
Watch out: Each instantiated type adds code. When comparing, never subtract wide integers and truncate the result, since overflow gives a wrong order.
Seen in xxHash: dadcbc4a0f 2020-02-28 The collision tester links a small C++ file so that 64-bit candidates are sorted with the template sort. Comments say it is faster than the C library sort and avoids that sort's extra memory, which had led to out-of-memory crashes.

### xxhash-030 — Run a few lanes on scalar units next to the vector lanes
Lens: simd · Source: xxHash · Also: Abseil
Principle: When the vector pipes are saturated and the integer pipes idle, process most lanes with vectors and the remaining lanes with ordinary integer code in the same iteration. Lanes must be independent, and the core must be wide enough to issue both.
Why it is faster: Vector and integer units are separate resources on many cores. A pure vector loop is limited by its two vector pipes while the front end has slots to spare, so moving a quarter of the lanes to scalar shortens the vector part without lengthening the iteration.
Applies elsewhere: Native / systems: interleave a scalar checksum with a vector copy so both advance over the same cache lines. • Audio / DSP / graphics: update envelopes and phase counters in integer code while vectors process samples. • Embedded: on dual-issue cores pair each vector instruction with an integer one.
Watch out: It depends on pipe counts: the project measured about 5% on a Cortex-A73, nothing on an in-order A53 and a loss on Apple M1. An odd number of vector pairs also breaks paired-vector kernels, so make the split a tunable constant.
Seen in xxHash: df8f69941f 2021-11-30 XXH3 on AArch64 uses six NEON lanes and two scalar lanes: 7434.8 to 9814.9 MB/s with GCC 11.1 (+32.0%) and 8788.4 to 10158.2 MB/s with Clang 13 (+15.5%) on a Cortex-A76. • abf8f03887 2021-12-06 Placing the scalar loop before the vector loop lets GCC interleave the two. Together with the other changes of the commit, a Cortex-A76 went from 9.8 to 11.1 GB/s. • 620facc545 2022-08-31 Apple cores are excluded, since the hybrid is about 3% slower on an M1 (37.3 against 36.1 GB/s). • Also seen in Abseil (abseil-124): 1687dbf814 2022-11-09 Releases the checksum library with combined scalar and carry-less multiply streams selected per CPU. • ca649d1553 2026-10-16 Interleaves both kinds every 16 bytes for a small gain on all tested platforms. • 0abf9f7186 2026-10-22 Shrinks the block to 16 bytes per stream so that fewer bytes are left for the slow tail loop, and computes the merge constant before the loop to hide its latency. • 078bfb1e83 2026-12-15 Tunes the counts again after the other changes, for about 2%. • 0c60e214e9 2026-05-13 Removes the vector stream on one CPU because it seemed marginally faster without. • ea6faacbe7 2026-10-19 Puts it back five months later: such tuning expires when the surrounding code changes.

### xxhash-031 — Choose the equivalent instruction that runs on an idle port
Lens: simd · Source: xxHash · Also: Highway
Principle: Several instructions can produce the bits you need, but they are bound to different execution ports. Find the port that limits the loop and replace operations on it with equivalents that run elsewhere.
Why it is faster: Loop throughput is set by the busiest port, not the instruction count. Shuffles often have a single port, while shifts have another. If the next operation ignores the upper half of each element, a shift delivers the same useful bits as a shuffle.
Applies elsewhere: Native / systems: read per-port counters before tuning a parser or codec kernel. • Audio / DSP / graphics: swap shuffles for shifts, blends or unaligned loads in deinterleaving code. • Embedded: the same reasoning applies to dual-issue pairing rules.
Watch out: Gains are small and specific to one microarchitecture. The change was not applied to SSE2, where a shift overwrites its source and needs an extra register copy. To test several blocks for bitwise equality, OR their XOR differences and compare once.
Seen in xxHash: f534e5bf02 2022-07-19 A right shift replaces a shuffle in the AVX2 and AVX-512 accumulate step. Hashing 1 MB 100000 times fell from 5,363,095,005 to 5,305,723,460 cycles on AVX-512, and the message shows port counters before and after. • Also seen in Highway (highway-043): 06945680dc 2022-09-07 The FAQ explains the effect, with Skylake shuffles on port 5 and Arm V1 predicate instructions as examples, and recommends this replacement. • e5a641e504 2026-09-11 Uses it in an unrolled equality test of two spans. • ab806c7ab0 2026-10-07 Accumulates XOR differences in the sort to detect whether all keys are equal.

### xxhash-032 — Merge chained bitwise operations into one three-input operation
Lens: simd · Source: xxHash · Also: Highway, zlib-ng
Principle: Some instruction sets evaluate any boolean function of three inputs in a single instruction. A pair of exclusive-ors, or any two-step logic expression whose intermediate value is unused, collapses into one.
Why it is faster: One instruction fewer means one execution slot and one dependency step fewer. The compiler may miss it when the code is written with intrinsics for the individual operations.
Applies elsewhere: Native / systems: hash rounds, bitmap filters with "a and b and not c", and select-by-mask expressions. • Audio / DSP / graphics: mask blending and sign manipulation. • Embedded: many cores have combined shift-and-logic or bit-clear instructions with the same effect.
Watch out: The author calls the gain minor because the step is off the critical path. Newer compilers may do this alone, so check their output before adding hand-written code. If operands share no set bits, OR and ADD can become XOR to reach a three-input form.
Seen in xxHash: b2929c469c 2022-10-31 Two exclusive-ors in the AVX-512 scramble step become one ternary logic instruction, because neither Clang nor GCC up to 11.2 did so. Hashing 8 KB on Icelake went from 5,451,267,137 to 5,400,583,791 cycles. • Also seen in Highway (highway-079): 1dc1caf7bf 2022-11-23 Adds the three-input XOR and uses it in place of OR in bit packing. • ff817ce24b 2022-11-24 Restructures the packing for more instruction-level parallelism and more three-input XORs. • 4d80af5391 2026-07-28 Uses three-input forms for merging fields and accumulating error flags in Base64. • 2c28ed43ab 2026-09-02 Uses it in the CRC folding step. • Also seen in zlib-ng (zlibng-049): 9087c75f 2023-04-29 Used the AVX-512 ternary instruction for the XORs of the CRC folding step, an approach borrowed from ISA-L. • bc372511 2026-01-11 Extended it to further places in the folding code. • b5638a82 2025-12-28 Used the ARMv8 three-way XOR in a carry-less multiply CRC that handles 192 bytes per iteration.

### xxhash-033 — Process two vectors together so one shuffle prepares both
Lens: simd · Source: xxHash
Principle: A widening multiply needs the low halves of the elements in one register and the high halves in another. Splitting one vector at a time wastes half of each result register. Take two vectors, deinterleave them once, then use the low-half and high-half forms of the widening multiply.
Why it is faster: Two narrowing operations per vector become two deinterleave operations per pair of vectors, and all lanes of the intermediate registers carry data. Instruction sets that lack half-width registers benefit most, since a half-filled register would be padded or scalarized.
Applies elsewhere: Web / backend: WebAssembly SIMD offers extended multiplies on low and high halves; feed them full registers. • Audio / DSP / graphics: complex multiplies on interleaved real and imaginary data have the same shape. • Native / systems: widening checksums and big-number products.
Watch out: An odd vector count falls back to the slow path. The WebAssembly commit warns that lane counts which are not a multiple of four are scalarized.
Seen in xxHash: 620facc545 2022-08-31 The NEON accumulate step handles two vectors at a time with an unzip followed by low and high widening multiplies, keeping a single-vector path for the odd one. • c9a747017d 2023-03-14 The paired path maps directly to WebAssembly SIMD128, which has no half vectors. The changelog for that release reports x2 to x3 for WebAssembly.

### xxhash-035 — Drop the build-only half of a structure once it is finished
Lens: memory-layout · Source: xxHash
Principle: Some structures need auxiliary data only while being built. When the build ends, compact the part needed for queries towards the front in place and return the rest of the memory.
Why it is faster: The query phase touches half as many bytes per entry, and the freed memory can be used by the next stage, often the one that sets the peak. In-place forward compaction is a single sequential pass and needs no second buffer.
Applies elsewhere: Web / backend: drop lookup maps after freezing an index into sorted arrays. • Native / systems: static hash tables, succinct indexes and compiled automata. • Audio / DSP / graphics: discard adjacency data after building a mesh. • Embedded: reuse the build area as working memory.
Watch out: The copy for the first record goes from offset 32 to 0, so source and destination never overlap here; other proportions need an overlapping-safe move. A shrink may still move the block, so refresh saved pointers.
Seen in xxHash: 981414861b 2023-07-23 After the first pass of the collision tester, only the "seen twice" half of each line is kept and the filter is reallocated to half its size, before candidates are stored.

### xxhash-037 — Give each thread a slice of the key space instead of sharing a structure
Lens: concurrency · Source: xxHash
Principle: To deduplicate or join in parallel without locks, let every worker scan the whole input and keep only items whose hash falls in its own partition. Equal items always meet in the same worker, and each worker has a private structure.
Why it is faster: There are no locks, no shared cache lines and no merge beyond adding counters. Producing the input is repeated by every worker, which is worthwhile when generation is cheap and access to a huge shared table is the bottleneck. Private tables also shrink with the number of workers.
Applies elsewhere: Web / backend: partition consumers by key so that no coordination is required. • Native / systems: radix-partitioned joins and aggregations; partition the input in a first pass if scanning is expensive. • Audio / DSP / graphics: assign screen tiles to workers and let each cull the full list. • Embedded: split work between two cores without shared locks.
Watch out: Total generation work grows with the number of workers, so the gain fades once scanning dominates. Skewed keys overload one worker, and the partition bits should not be reused for indexing inside the private table without further mixing.
Seen in xxHash: dadcbc4a0f 2020-02-28 Each thread of the collision tester goes through all samples, keeps those whose hash matches its selector, and works with its own filter and candidate table. The filter budget is divided by the number of threads and results are summed at the end.

### xxhash-040 — Test alignment once per call and run a loop specialized for the answer
Lens: platform · Source: xxHash
Principle: On CPUs where unaligned loads are slow or forbidden, check the start address once and branch to a copy of the loop that uses plain aligned loads. Skip the check completely where unaligned loads are cheap.
Why it is faster: Safe unaligned reads on such CPUs take several instructions per word. Most buffers are aligned in practice, so one predictable branch per call selects the short form. The same body is compiled twice with a constant flag.
Applies elsewhere: Native / systems: copies, checksums and parsers built for older ARM, MIPS or SPARC. • Audio / DSP / graphics: choose aligned or unaligned vector loops at the start of a buffer. • Embedded: most useful here, notably on Cortex-M0 class cores.
Watch out: On CPUs with fast unaligned loads it is a small loss for tiny inputs. It also doubles the code size of the loop.
Seen in xxHash: 681ea2aad6 2013-06-04 Support for unaligned input on strict-alignment CPUs is added, with direct access kept for CPUs known to allow it. • 7c14a40411 2013-12-05 Detection of aligned input on those CPUs is corrected. • 7ad240669e 2016-03-24 The check becomes a setting. It is off on x86 because it adds a branch per hash, and callers that guarantee alignment can turn it off elsewhere. • 37a68f29df 2020-06-04 AArch64 also drops the check, as it handles unaligned access well. The README says the direct path can bring a dramatic improvement on CPUs that cannot load unaligned.

### xxhash-045 — Write to benchmark buffers before measuring reads
Lens: observability · Source: xxHash
Principle: Operating systems may back freshly zeroed, never written memory with one shared physical page. Fill the buffer with data first so that a read benchmark uses real, distinct memory.
Why it is faster: If every virtual page maps to the same physical page, a scan of a large buffer hits that page in the cache each time. The result is cache speed, reported as memory bandwidth. Filling also moves the page faults out of the timed section.
Applies elsewhere: Web / backend: large typed arrays or buffers are usually zero pages until written. • Native / systems: any throughput test over memory from a zeroing allocator or an anonymous mapping. • Audio / DSP / graphics: use realistic non-zero samples, which also avoids special cases for zero.
Watch out: Filling leaves the end of the buffer in the cache, so do a warm-up pass or make the buffer larger than the last-level cache, depending on what you want to measure.
Seen in xxHash: 948ea9f79a 2026-09-14 The internal benchmark fills its buffer with non-zero content, with a comment on how an untouched zeroed buffer can be backed entirely by the same physical page on Linux.
