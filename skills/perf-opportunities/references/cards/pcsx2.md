# PCSX2 — technique cards (181)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### pcsx2-NNN " pcsx2.md

### pcsx2-001 — Generate a specialized inner loop per configuration and cache it by key
Lens: jit-interpreters · Source: PCSX2 · Also: Dolphin, ares, Mesa
Principle: When a hot loop's behavior depends on a dozen mode flags, a generic version tests every flag on every pixel or item. Pack the flags into one integer key, generate machine code with only the selected paths for that key at runtime, and keep the result in a map. All the per-item flag tests disappear, and each configuration is compiled only once.
Why it is faster: —
Applies elsewhere: query engines compiling a filter expression to native code once per query shape, regex engines JIT-compiling patterns, shader permutation caches keyed by material flags.
Watch out: If the setting is known while generating code, emit that conversion in place instead of the jump. Let a general version do the work until the special one is ready, and stop making versions above a limit.
Seen in PCSX2: The GSdx software rasterizer replaced its template/function-pointer scanline variants with an xbyak code generator. `GSDrawScanline` looks up `m_env.sel` (a bitfield of ztst, fge, tfx, iip, alpha modes and so on) in a map of `GSDrawScanlineCodeGenerator` objects and calls the emitted function through `m_dsf`. A follow-up moved more of the pipeline into generated code and deleted about 2,500 lines of hand-written variants. 9ee9d817c 2009-02 “GSdx software renderer speed-up, using xbyak to JIT compile a few things” · e131e22ea 2009-02 “GSdx: more JIT code and a little clean-up” • Also seen in PCSX2 (pcsx2-292): `GSCodeGeneratorFunctionMap` keeps `std::unordered_map<u64, VALUE> m_cgmap`, where the key is the scanline selector (`sel.key`), with code memory from `GSCodeReserve`. `GSFunctionMap` also keeps per-key frame, prim, tick and pixel statistics for profiling. There are x64 and arm64 generators (`GSDrawScanlineCodeGenerator.all.cpp`/`.arm64.cpp`). current code: pcsx2/GS/Renderers/Common/GSFunctionMap.h, pcsx2/GS/Renderers/SW/ • Also seen in Dolphin (dolphin-333): `psq_lXX` checks `js.constantGqrValid[i]` and calls `GenQuantizedLoad(single, type, scale)` inline. Otherwise it masks the GQR with `0x3F07`, ORs it into the base of a 256-byte-aligned `paired_load_quantized` table, and does `CALLptr`. Scale factors come from `alignas(16)` tables such as `m_dequantizeTableS`, and a per-region `ConstantPool` keeps constants within RIP-relative reach. current code: `Source/Core/Core/PowerPC/Jit64/Jit_LoadStorePaired.cpp`, `Jit64Common/Jit64AsmCommon.cpp`, `Jit64Common/ConstantPool.h` • Also seen in Dolphin (dolphin-295): JIT code now consults `m_ppc_state.feature_flags & FEATURE_FLAG_MSR_DR` (and the IR and PERFMON flags) at compile time, in place of raw MSR/MMCR reads. The same flags become the high bits of the block-map index and of the BLR return-stack key. This makes explicit why ppcState is safe to read at JIT time. 94b31eb4f4 2023-08 “Jit: Replace MSR/MMCR access with feature_flags access” • Also seen in ares (ares-125): The CPU JIT replaced 256-byte "pools" (and whole-pool eviction) with 4 KiB `Section`s of per-word `Block*` chains. `block()` walks the chain for a matching `stateKey` and `vaddrPage`. The load emitter reads `emitStateKey` to choose 32-bit or 64-bit address checks during compilation. 6d6c5d5fa 2026-04 “n64: refactor CPU JIT to introduce 4K sections and state key” · 9e6be60b9 2026-04 “n64: implement all aligned load opcodes in JIT” • Also seen in Mesa (mesa-075): b7501184b9 2020-09-29 The radeonsi driver can replace uniform values in shaders by literals. The message says this helps large all-purpose shaders and that the special versions are compiled in another thread without stalls. It first had to be switched on with an option; since July 2021 it is on by default (c5478f9067f). • d23a9380dd 2022-06-27 The software Vulkan driver lavapipe inlines values from any uniform buffer, and turns this off for shaders that are small or do not shrink enough. The message gives 4750.76s before and 0.505s after for one test shader, which is an extreme case. The feature was removed in 2025 (e93592dc62d), because it had been broken by a rework of the descriptors.

### pcsx2-002 — Gate values with an AND mask instead of multiplying by 0 or 1
Lens: branching-fast-paths · Source: PCSX2 · Also: Oxc
Principle: If a per-channel on/off switch is stored as 0 or 1 and applied by multiplication, every sample pays for an integer multiply. Store the switch as an all-zeros or all-ones mask (0 or -1) and apply it with a bitwise AND, which is cheaper, has no branch, and maps directly onto SIMD. Put the mask fields together, and aligned, so that a vector AND can later handle them all at once.
Why it is faster: —
Applies elsewhere: audio mixers muting buses, branchless select in image filters (`(a & m) | (b & ~m)`), SIMD predicate masks in database scans.
Watch out: With OR, a mask of all ones replaces the value where AND would clear it.
Seen in PCSX2: In the SPU2 mixer, voice and core routing gates such as `DryL`/`WetL` went from `s8` 0/1 values to `s32` masks, and `SDL += VValL * vc.DryL` became `SDL += VValL & vc.DryL`. SPU2-X then regrouped the gates into `V_CoreGates DryGate/WetGate` structs and moved them to the top of `V_Core` so they would be 16-byte aligned for SSE2. 8630529f8 2009-02 “SPU2ghz: … implemented some minor speedups.” · 7d00eb7ec 2009-03 “SPU2-X: Resorted the mixer so that it's a little faster” · ef2e9e209 2009-03 “SPU2-X: Fixes alignment condition for SSE2-dependent members” • Also seen in Oxc (oxc-039): ba65790029 2026-07-16 Represents the choice between keeping and dropping semantic ids in a tree clone as 0 and as the largest 32-bit number, so that cloning an id is one OR. For the optional form of an id it is a NOT and an AND.

### pcsx2-006 — Fill dispatch tables with a "compile me" stub instead of null
Lens: jit-interpreters · Source: PCSX2
Principle: If an empty slot in a lookup table holds null, every dispatch has to check for null and branch. Initialize every slot with a pointer to a stub that does the slow work (compile, load or resolve) and then overwrites the slot. Dispatch becomes an unconditional indirect jump.
Why it is faster: —
Applies elsewhere: lazy PLT binding in dynamic linkers, vtables whose entries point at a resolver on first call, lazy-initialized function pointers in plugin hosts.
Watch out: Measured: 1.0x for a dispatch loop in compiled code, where the test is always predicted.
Seen in PCSX2: The EE and IOP block managers fill `recLUT` (now a static `uptr recLUT[0x10000]`) with the address of `JITCompile`. The dispatcher went from a `PC_GETBLOCK` lookup, a `startpc` compare and a conditional recompile to `mov ecx,[recLUT+esi*4]; jmp [ecx+ebx*2]`. `JITCompile` recompiles the block and jumps into it. 482505d24 2009-03 “Improved block managers for EE/IOP recompilers! … replacing NULL/invalid pointer checks with a direct link to a JIT dispatcher” · 801d71f7f 2009-03 “Fixes for the new block manager optimizations… a bit more speed even”

### pcsx2-010 — Group hot lookup tables into one cache-aligned block
Lens: memory-layout · Source: PCSX2 · Also: fmt
Principle: Placing related hot tables as separate globals lets the linker scatter them. They can then conflict in the cache, and performance shifts with unrelated code changes. Put them in one struct aligned to a cache line, so their placement is fixed and they don't evict each other.
Why it is faster: —
Applies elsewhere: packet-processing lookup tables in DPDK, per-core counters padded to cache lines, interpreters keeping dispatch and register tables together.
Watch out: Order the members by use, reach them through one base pointer and put rare variants last.
Seen in PCSX2: The vtlb's `pmap`, `vmap` and `RWFT[5][2][128]` handler table were moved into one `PCSX2_ALIGNED(64, MapData vtlbdata)`, and every access went through it. The commit message blames a 30% slowdown in an earlier revision on “bad cacheline coloring”. c5b366095 2009-03 “Fix for some random slowdown introduced in 815 (bad cacheline coloring caused a random 30% speed drop)” • Also seen in fmt (fmt-083): 028a422eef 2026-11-16 Took over zmij, whose static data is ordered so that the values needed for a float fit in one cache line. • ffdc3fdbd9 2024-07-24 Aligned the digit-pair table so that no entry straddles a hardware boundary.

### pcsx2-011 — Inline the fast path and share out-of-line slow-path stubs
Lens: jit-interpreters · Source: PCSX2 · Also: ares, melonDS, Flycast, .NET, CPython
Principle: At every generated memory access, emit only the common case inline: a table lookup and a direct load or store. Send rare cases through a conditional jump to a stub shared by all call sites. Generated code stays small, the hot path has no call setup, and the shared stubs stay warm in cache.
Why it is faster: —
Applies elsewhere: JIT write barriers and allocation fast paths in GCs, bounds checks that branch to a shared trap handler, `__builtin_expect` with `noinline` cold helpers in C.
Watch out: The table can also be an emulated cache: compare the line address. One shared slow way was 1.14 to 1.2x faster than one at each place with 40 blocks, 1.8 to 2.8x with 1,000. End the shared piece with a jump to the handler, so that the handler returns straight to the generated code. Fixing up the result of the fallback belongs there as well. If one address range is by far the hottest, test for it first.
Seen in PCSX2: `vtlb_dynarec_init` generates ten tiny indirect dispatchers (read/write × 5 operand sizes), each 64-byte aligned, into one executable page `m_IndirectDispatchers`. Each one does `movzx eax,al; sub ecx,0x80000000; sub ecx,eax; call [RWFT…]; jmp ebx`. The inline code is just the `vmap` lookup, a direct access, and `xJS(GetIndirectDispatcherPtr(mode,szidx))`. The commit reports a 2–3% speedup. 1cf028ccf 2009-05 “Optimized vtlb direct path memory operations using some crafty asm code. Expect 2-3% speedups” • Also seen in ares (ares-129): Instruction fetch used to call `CPU::jitFetch`. It is now `cmp32(IcacheTagKeyMem(lineIndex), imm(expectedTagKey))` with a deferred `jitIcacheFillMiss`. Aligned loads compute the dcache line pointer from `(addr>>4)&0x1ff`, compare `tagKey`, add 2 cycles and read the word directly. A miss falls back to the interpreter. b698206d0 2026-04 “n64: in CPU JIT, inline fastpath of icache hit check” · 9e6be60b9 2026-04 “n64: implement all aligned load opcodes in JIT” • Also seen in melonDS (melonds-073): `Gen_MemoryRoutine9(store, size)` emits a shared routine. It checks DTCM and ITCM with `SUB`/`CMP`/`J_CC(CC_B)` and handles them inline. Other addresses get a cycle cost computed with two `CMOVcc` and then `JMP NDS::ARM9Write32`, a tail call. A comment in the file says about 99% of accesses hit the same region every time, and the later speculative fast path builds on that observation. 2c44bf92 2019-07 “JIT: most mem instructions working + branching” • Also seen in PCSX2 (pcsx2-095): For 8- and 16-bit loads, the EE recompiler's `vtlb_DynGenRead32` emitted a `MOVSX`/`MOVZX` after every load. The commit generates sign- and zero-extending variants of the indirect (slow-path) dispatcher in `vtlb_dynarec_init` (7×64-byte slots instead of 5×64), so the extension now happens only after the handler call, inside the shared dispatcher. 3286f0079 2011-07 “EE: very minor VTLB optimisation.” • Also seen in Flycast (flycast-105): A `MemType::StoreQueue` write stub checks `(addr >> 26) == 0x38`. On a match it masks `addr & 0x3F` and stores directly into `p_sh4rcb->sq_buffer`, otherwise it `jmp`s to `WriteMem32`/`64`. The rewrite path picks this stub when the faulting address is in that range. It was done for x64/x86, ARM64 and ARM32. 65290a70f 2021-03 “x64/x86: store queue dynarec optimization” · e2f309b5c 2021-03 “arm64: store queue write dynarec optimization” • Also seen in .NET (dotnet-149): 2c5e62998c 2020-12-16 Each imported method had its own stub for the first call. The compiler now shares a handful of stubs. The runtime finds the import cell by looking at the call instruction, so the stub no longer has to pass it. Together with shared cells for virtual calls, the framework shrank from 92,392,504 to 87,051,832 bytes, 5.8 %. • Also seen in CPython (cpython-113): bf82f77957 2024-03-26 Split the generated code into the hot path and a cold part for exits, which made most pieces smaller at the cost of slower exits. • e7b55f564d 2025-08-01 Replaced per-exit preparation by one common cold stub that all new exits point to until they are used.

### pcsx2-013 — Remove arbitrary capacity caps that force full flushes
Lens: allocation · Source: PCSX2
Principle: A fixed limit on cache entries, when hitting it means "throw everything away", causes periodic stalls well before memory actually runs out. Let the index grow dynamically, and flush only when the real resource (the code buffer) is full.
Why it is faster: —
Applies elsewhere: connection pools with a hard maximum that drop everything, fixed-size hash tables rebuilt from scratch, translation caches in emulators and binary translators.
Watch out: —
Seen in PCSX2: `BaseBlocks` no longer takes a `size`, and `New()` no longer returns null at `EE_NUMBLOCKS` (1<<15) or `PSX_NUMBLOCKS` (1<<12). The vector just reserves 0x4000 and grows, so the EE and IOP recompilers stop calling `recResetEE`/`recResetIOP` merely because the block count hit the limit. a7cbcae4b 2009-05 “removing the legacy limit on the number of recompiled blocks (was causing recompilers to reset the code buffers way more than necessary)”

### pcsx2-014 — Store entries by value in a sorted array and binary-search it
Lens: memory-layout · Source: PCSX2 · Also: LMDB
Principle: A vector of pointers to separately allocated records costs a pointer chase and a likely cache miss per comparison. Store the records contiguously in address order, and look them up by binary search, including reverse lookups by output address.
Why it is faster: —
Applies elsewhere: symbol tables for profilers that map PCs to functions, interval maps for memory regions, read-mostly sorted arrays replacing `std::map`.
Watch out: New block numbers are often the highest, so most inserts into the sorted array are plain appends.
Seen in PCSX2: `BASEBLOCKS`, a `vector<BASEBLOCKEX*>` with special cases for 0 and 1 elements, became `BaseBlocks` holding `std::vector<BASEBLOCKEX>` with reserved capacity. `GetByX86(ip)` is a binary search over `fnptr` with a bounds check against `x86size`, and the accessors are now `__forceinline`. 801d71f7f 2009-03 “Fixes for the new block manager optimizations” · 4d8769ecc 2009-04 “Implemented another block lookup method” · 9513be547 2009-04 “retained a minor optimization” • Also seen in LMDB (lmdb-030): 1aa5105 2011-08-14 Replaced the queue of dirty pages by an array of page numbers and pointers in number order.

### pcsx2-015 — Skip computing outputs that no consumer ever reads
Lens: jit-interpreters · Source: PCSX2 · Also: SPIRV-Tools
Principle: If analysis shows that nothing downstream reads a result, such as a flag register or a derived field, don't generate the code that computes it. When it is read only sometimes, compute only the part that is read, and only on the instructions whose results can reach a reader.
Why it is faster: —
Applies elsewhere: dead-store elimination in compilers, GraphQL resolvers that compute only the requested fields, lazily evaluated derived columns in dataframes.
Watch out: —
Seen in PCSX2: `mVUcheckSflag` runs the analysis pass over a whole microprogram. If no instruction reads the status flag, `sFlagHack` clears `_doStatus` and the stores to `VI[REG_STATUS_FLAG]` are skipped (8–10% in FFX's intro). A second variant (`CHECK_VU_FLAGHACK2`) works per block. A further change added `doNonSticky`: only the last few instructions before a reader clear and update the O/U/S/Z bits. ef01d581b 2009-05 “optimizes out all status flag updates in a microprogram if the entire program doesn't read the status flags” · 342da0e2a 2009-05 “Added a new status-flag speedhack” · b65b439e6 2009-06 “Further optimized status flag updating” • Also seen in SPIRV-Tools (spirv-070): 684997eb72 2018-01-11 Added removal of inserts into a vector, matrix or structure that no later step reads or that a later insert replaces, also through chains with merges of control flow; inserts into arrays were left alone because the marking can be expensive for large arrays. The message says it removes dead texture reads from real HLSL shaders and is needed for that. • 2c0ce87210 2018-04-23 Added a pass that finds dead code for each component of a vector and replaces what is not used by an undefined value. • 9ba0879ddf 2018-04-27 The pass also follows single values, the functions of the standard GLSL set and instructions that build composites.

### pcsx2-016 — Search caches in recency order and age entries in generations
Lens: algorithms · Source: PCSX2
Principle: When a lookup scans a cache of expensive artifacts, check recently used entries first, because hits cluster in time. Rather than evicting everything when full, age entries: young entries are searched before old ones, entries unused for a long time are killed, and only a fraction is evicted when the cache is full.
Why it is faster: —
Applies elsewhere: generational GCs, CLOCK/2Q page replacement, CDN edge caches, prepared-statement caches in database drivers.
Watch out: Measured: with uniform lookups over 200 entries, move-to-front ran at 0.63-0.73x of a fixed order.
Seen in PCSX2: microVU program search: `mVUcmpProg` first checks programs with `last_used` set. Programs unused for about 7 seconds are killed (`curFrame - frame`). When all slots are full, a quarter are killed instead of all of them. A `progList` keeps search order oldest to newest. Later, `isOld` was added after 30 frames unused: young programs are searched first, then old ones, and death comes after 3,600 frames. 2c3043862 2009-05 “Cached Program search is faster/smarter … search recently used blocks first” · 7f5827cee 2009-07 “Kill programs if they haven't been used in ~7 seconds. Only kill 1/4” · 2bcf704ff 2009-07 “we now have young/old/dead programs”

### pcsx2-017 — Validate a cached artifact against only the input bytes it used
Lens: laziness · Source: PCSX2 · Also: uv, Faust
Principle: If a cached result (compiled code, a rendered fragment) depends on only part of a large input, record which ranges were actually consumed. On lookup, compare just those ranges. Unrelated changes elsewhere in the input no longer cause misses, and the comparison costs less.
Why it is faster: —
Applies elsewhere: build systems hashing only the headers a file actually includes, React memo comparing selected props, HTTP caches varying only on the headers that matter.
Watch out: Record each condition that was tested with its answer; repeat only these tests, and reuse the result if all answers are the same. A build result on disk can list each included file with the hash of the bytes really read, since a file may change meanwhile.
Seen in PCSX2: Each `microProgram` records `range[0..1]`, the PCs that were actually compiled (`mVUsetupRange`). `mVUcmpProg(..., cmpWholeProg=0)` runs `memcmp_mmx` over only that slice of VU micro memory, which helps games that upload many small programs. The single range later became a list (`ranges.range[j]`, checked by `mVUcmpPartial`), so fewer program slots are used. ac00db5dd 2009-05 “Added partial program searching support (helps to recompile less…)” · 8f74247b4 2009-06 “Smarter microProgram comparison. Games will now use less microProgram 'slots'” • Also seen in uv (uv-043): cf84444f46 2026-12-21 The last dependency list built for a package and version is saved together with the answers of the platform, condition and conflict checks. Another branch repeats the checks in order and reuses the list if all agree. The message shows, for example, 32% less time for one project with an empty and 41% with a warm cache; another project was inconclusive. • Also seen in Faust (faust-026): 37607a2072 2017-09-13 A Max/MSP object saved its machine code in the document, to speed up loading. • 5f081475ea 2026-10-28 Moved the code to a disk cache shared by all objects and documents, because a program was otherwise compiled again unless the right document had been saved. The key covers versions, machine, target, source, options and library paths. An entry records a hash of each library file and is dropped if one changed. It is written aside and then renamed, and the cache is limited to 512 MB, with the least recently used entries removed first.

### pcsx2-018 — Compare fixed-size keys with aligned SIMD and order fields for early exit
Lens: simd · Source: PCSX2
Principle: For a fixed-size, aligned struct used as a lookup key, a generic `memcmp` is slower than comparing 16 bytes at a time with vector equality plus a movemask. Put the most discriminating fields first and test the first chunk before the rest, so most mismatches exit after one or two vector compares.
Why it is faster: —
Applies elsewhere: hash-table probes comparing 16-byte keys, SwissTable-style metadata matching, deduplication of fixed-size records.
Watch out: The compare width can be chosen at runtime, so one binary uses 256-bit compares where they exist.
Seen in PCSX2: `microRegInfo` was reordered “for Faster Compares” (`needExactMatch` and `VI[16]` first) and padded to 160 bytes, 16-byte aligned. `mVUsearchXMM` does `movaps`+`pcmpeqd`+`pand` on the first 32 bytes, exits if `movmskps != 0xf`, and otherwise checks the remaining eight chunks. The routine was first naked inline asm. Later it was emitted at startup by the project's x86 emitter, so Linux builds could use it too. c4531a5c3 2009-06 “Implemented a faster block-compare algorithm” · 2ca4a603b 2009-06 “Rewrote the custom compare function to use the emitter instead of inline asm” • Also seen in PCSX2 (pcsx2-203): `mVUsearchXMM` is a JIT-emitted comparator for the 160-byte `microRegInfo`. It went from ten SSE `PCMPEQD` blocks to `VMOVUPS`/`VPCMPEQD` on ymm, with an early `xForwardJB8` after the first 32 bytes. Block links are now 32-byte aligned. A later change emits AVX2 or SSE based on host CPU features instead of the build flag. 197d4d1c8 2022-10 “x86/microVU: Use AVX2 for full block comparisons” · e0a0e0b00 2022-10 “microVU: Choose AVX2/SSE at runtime”
Where it doesn't help: when the first difference can lie anywhere in keys of 16 to 128 bytes: see the path `keys-of-one-length-compared`; a loop compiled for each length that joins all differences ran 1.36-6.41x faster • with keys that differ only in the last field, compiled with AVX-512: see the path `find-record-key-in-short-list`; up to twice the time of the plain build; joining all differences in one test was faster

### pcsx2-020 — Propagate constants to turn indirect jumps into direct branches
Lens: jit-interpreters · Source: PCSX2
Principle: If simple constant tracking shows that the register used by an indirect jump holds a known value, the compiler can treat the jump as a direct branch: link to the target block, or compile it, at compile time. This removes the runtime lookup by address.
Why it is faster: —
Applies elsewhere: devirtualization in C++/Java compilers, inline caching for monomorphic call sites, constant folding of computed gotos.
Watch out: —
Seen in PCSX2: `mVUconstReg[]` tracks VI registers set by immediate ops (`setConstReg`), and vi15's constness is carried across blocks in `mVUregs.vi15`. `mVUanalyzeJump` sets `mVUlow.constJump`, and the compiler then searches or compiles `mVUblocks[jumpAddr/8]` directly, as for a normal branch. d9b5baf8f 2009-07 “Added Simple Constant Propagation to detect Constant Indirect Jump addresses allowing them to act as normal branches. (speedup)”

### pcsx2-021 — Use one shared arena instead of fixed per-tenant partitions
Lens: allocation · Source: PCSX2
Principle: Dividing a buffer evenly among slots wastes space in idle slots and forces overflow in busy ones. Let all tenants allocate from one shared arena, and size the slot count to the workload, so capacity goes where demand is.
Why it is faster: —
Applies elsewhere: a shared buffer pool in a database instead of per-table pools, a unified GPU memory heap, one JIT code cache shared across modules.
Watch out: —
Seen in PCSX2: microVU used to give each cached program `cacheSize/(prog.max+1)` of the code buffer. It now emits all programs into one global `prog.x86start..x86end` region, and VU1's program slots went from 64 to 400. Earlier the slot counts were rebalanced to 64 for VU1 and 8 for VU0, which sped up FFXII. d4132141d 2009-06 “changed VU1's cached program amount from 32 to 64, and vu0's from 32 to 8” · d9b5baf8f 2009-07 “Made microPrograms recompile to a global rec-cache instead of per-program cache”

### pcsx2-022 — Deduplicate constants in a pool using a small hash
Lens: memory-layout · Source: PCSX2
Principle: Appending a fresh copy of every constant that generated code references fills the constant area quickly and forces resets. Look the value up in a small direct-mapped cache of recently pooled constants first, and reuse the existing slot on a hit.
Why it is faster: —
Applies elsewhere: string interning, literal pools in assemblers, deduplicating uniform buffers in renderers.
Watch out: Measured: 0.36-0.50x of plain appending, 8-9x over scanning a pool of 60; 1,000 constants in 256 hints left 3 copies each.
Seen in PCSX2: `recAllocStackMem(8,4)` was replaced with `recGetImm64(hi, lo)`. It checks `imm64_cache[lo % 509]` and returns the existing pointer if both words match. Otherwise it appends to `recConstBuf`. The commit says this means fewer recompiler resets, for example in Espgaluda, which had been resetting every couple of seconds. 5bd531e21 2009-07 “reuse recent constants rather than duplicating for every instance, resulting in less recompiler resets”

### pcsx2-023 — On reset, clear only what is actually stale
Lens: memory-layout · Source: PCSX2
Principle: A reset routine that wipes every buffer, including large regions that are rebuilt or never read before being overwritten, turns each reset into a visible stall. Clear only the metadata that encodes validity, and keep debug-pattern fills for debug builds.
Why it is faster: —
Applies elsewhere: arena allocators resetting a bump pointer instead of zeroing, GPU resource pools invalidating handles instead of clearing memory, an HTTP server reusing request buffers without memset.
Watch out: —
Seen in PCSX2: `recResetEE` now skips the 32 MB RAM copy inside `m_recBlockAlloc` (`m_recBlockAllocSize - Ps2MemSize::Base`), and the `0xcc` fill of `recMem` runs only when `IsDevBuild`. This was tried first as a separate `recResetEE_Fast`, then made the only path. ae85ad0f3 2009-07 “Tweak for recompiler resets, helps a bit against the stalls” · 21dac5015 2009-07 “Cleaner version of the EE reset optimisation”

### pcsx2-025 — Merge partial writes in a vector register cache instead of writing back
Lens: jit-interpreters · Source: PCSX2
Principle: When a cached vector register is only partly modified, writing it to memory and reloading it to combine lanes costs two memory round trips. If another register already holds the same variable, blend the modified lanes into it in registers, and load known-zero values with a register XOR instead of from memory.
Why it is faster: —
Applies elsewhere: SIMD code generators for shader compilers, SSA-based vector lane tracking, game-engine math libraries with masked updates.
Watch out: —
Seen in PCSX2: microVU's regAlloc `clearNeeded` used to write back every partial write (`xyzw < 0xf`). Now, if a read-only copy of the same VF register is cached, it calls `mVUmergeRegs(i, reg, xyzw)` and drops the partial register. Loads of VF0 without the w lane emit `PXOR`. Finishing regAlloc removed the per-op `flushAll` “for Testing” calls, for a 0–2% gain. 98c185591 2009-07 “More regalloc work/fixes” · 37675b6c4 2009-07 “Finished implementing regAlloc”

### pcsx2-030 — Specialize the dominant format pair in a generic copy loop
Lens: algorithms · Source: PCSX2 · Also: meshoptimizer, astc-encoder
Principle: A generic converter that dispatches read and write functions per pixel or element through pointers is slow for the common case where source and destination formats match. Add a dedicated loop for the dominant pair, and hoist per-row address computation out of the inner loop with precomputed offsets.
Why it is faster: —
Applies elsewhere: image libraries with RGBA8 to RGBA8 fast paths, serialization with a memcpy path for identical layouts, database bulk-copy when schemas match.
Watch out: If both layouts match and are tightly packed, one memory copy replaces the loop.
Seen in PCSX2: GSdx's local-to-local transfer used `rp`/`wp` function pointers per pixel. It now computes `sbase = spsm.pa(0,sy,…)` and `soffset = spsm.rowOffset[sy&7]` once per row and, when both formats are `PSM_PSMCT32`, calls `WritePixel32(dbase+doffset[dx], ReadPixel32(sbase+soffset[sx]))` directly. This fixed BoF5's speed, and a further rework boosted FFXII and ICO. 35655edb4 2009-04 “GSdx: the BoF5 speed fix” · 09ee76d9e 2009-05 “GSdx: optimized local-local transfer a bit” • Also seen in meshoptimizer (meshopt-091): ac62ae1045 2023-05-30 Moved shared work out of the element loop and added a direct copy for packed floats; parsing about 10% faster without the copy path and 1.5x faster with it. • Also seen in astc-encoder (astcenc-035): a9f23ad16e 2021-04-30 Selects loader, channel swizzle and conversion through function pointers before the loop. • b6a3cdec7a 2022-04-09 Adds a fast loader for 8-bit images in normal range that need no swizzle.

### pcsx2-031 — Precompute offset tables for swizzled or tiled addressing
Lens: lookup-tables · Source: PCSX2 · Also: Flycast, Snes9x
Principle: Addressing tiled or swizzled memory involves bit shuffling for every pixel. Precompute per-row and per-column offset tables, and per-block tables for coarser loops, so the inner loop becomes base plus a table lookup.
Why it is faster: —
Applies elsewhere: Morton/Z-order texture addressing, tiled framebuffer drivers, column-major to row-major transposes with index tables.
Watch out: —
Seen in PCSX2: GSdx added `blockOffset32/16/8/4[256]` tables beside the existing `rowOffset` tables to support block-granular texture-cache tracking. CLUT reads went from `ReadPixel32(base + offset[i])` to `s[o[i]]`, using a cached `PixelOffset` with `row[]`/`col[]` arrays obtained through `GetPixelOffset`. 3202a4257 2009-05 “GSdx: Reworked the sw renderer texture cache a bit … keeping track of blocks” · f9f056d58 2009-07 “GSdx: fixing/breaking things again…” • Also seen in Flycast (flycast-216): `u32 detwiddle[2][11][1024]` is filled at load by `twiddle_slow` for every power-of-two size. Converters use `static u32 twop(u32 x, u32 y, u32 bcx, u32 bcy) { return detwiddle[0][bcy][x] + detwiddle[1][bcx][y]; }`. A twiddle table already existed in the 2013 import (1c16baeb0). current code: core/rend/texconv.cpp • Also seen in Snes9x (snes9x-147): `fx_computeScreenPointers()` fills `GSU.apvScreen[32]` and `GSU.x[32]` for each height and mode. It runs only `if (GSU.vMode != GSU.vPrevMode || GSU.vPrevScreenHeight != GSU.vScreenHeight || GSU.vSCBRDirty)`. The plot then does `a = GSU.apvScreen[y >> 3] + GSU.x[x >> 3] + ((y & 7) << 1);`. current code: fxemu.cpp (fx_computeScreenPointers), fxinst.cpp (fx_plot_*)

### pcsx2-035 — Size producer–consumer queues for bursty workloads
Lens: concurrency · Source: PCSX2
Principle: If a ring buffer between threads is smaller than the largest burst, the producer stalls waiting for the consumer, and the two threads end up running in lockstep. Make the buffer big enough to absorb the biggest bursts, and the threads overlap again.
Why it is faster: —
Applies elsewhere: audio callback buffers, Kafka/LMAX disruptor ring sizing, GPU command-buffer queues, log shippers.
Watch out: —
Seen in PCSX2: The MTGS ring buffer between the EE thread and the GS thread grew from 2 MB to 8 MB (`m_RingBufferSizeFactor` 17 → 19), which fixed slowness in data-heavy games such as the Xenosaga series. a0e6c8c26 2009-03 “Increased the MTGS ringbuffer from 2 to 8mb. Fixes slowness in games with lots of data moving”

### pcsx2-038 — Leave thread placement to the OS after a pinned measurement
Lens: platform · Source: PCSX2
Principle: Pinning a thread to one core makes sense for a timing measurement, such as calibrating a cycle counter. Leaving it pinned afterwards stops the scheduler from spreading load. Restore the full affinity mask once the measurement is done.
Why it is faster: —
Applies elsewhere: benchmark harnesses that pin during warm-up, RDTSC calibration in game engines, test runners that inherit a restricted CPU mask.
Watch out: —
Seen in PCSX2: CPU detection pinned the thread with `SetSingleAffinity()` to time the CPU and never undid it. `UnSetSingleAffinity()` now restores `0xFFFFFFFF`, which the commit puts at up to 25% faster on an Athlon X2 and about 5% on a Core 2. Calibration also switched from `timeGetTime` to `GetCPUTicks`, making startup “near instantaneous”. 62cc3cfbf 2009-08 “Workaround a problem with thread affinities. Should fix some slowness issues, mainly on AMD cpus” · 074a87ead 2009-06 “Improved the cpu speed/ghz detection … and is faster”

### pcsx2-039 — Use compiler-native thread-local variables instead of TLS API calls
Lens: platform · Source: PCSX2
Principle: OS TLS APIs such as `TlsGetValue` and `pthread_getspecific` make a function call and an index lookup on every access. A compiler `thread`-qualified variable compiles to a segment-relative load.
Why it is faster: —
Applies elsewhere: `thread_local` in C++11, `__thread` in GCC, per-thread allocator caches, request-scoped context in native servers.
Watch out: —
Seen in PCSX2: In w32pthreads, `pthread_getspecific(ptw32_selfThreadKey)` was replaced with `__declspec(thread) ptw32_thread_t* ptw32_selfThread` in `pthread_self`, `pthread_exit` and `pthread_setspecific`. 6c0afe7c4 2009-09 “w32pthreads: minor optimization using _declspec(thread) for internal thread handles, instead of TlsAlloc”

### pcsx2-041 — Don't shrink short-lived buffers after use
Lens: allocation · Source: PCSX2
Principle: Calling shrink-to-fit on a temporary that will soon be freed costs an extra allocation and copy for no lasting benefit. It also defeats any over-allocation done up front to avoid reallocating. Shrink only long-lived objects with significant slack.
Why it is faster: —
Applies elsewhere: `std::string::shrink_to_fit` in formatting helpers, Java `trimToSize` on temporary lists, Go slices re-sliced instead of copied.
Watch out: Measured: 0.98-1.12x for 100 to 1,000,000 values where the allocator shrinks in place.
Seen in PCSX2: In the bundled wxWidgets `string.cpp`, the `Shrink()` after printf-style formatting was commented out. That function starts with a 1 KB buffer, which the shrink immediately threw away. 4047e0ee9 2009-10 “Cure wxWidgets of some over-joyous re-allocation of formatted strings”

### pcsx2-042 — Append in bulk and use shifts for power-of-two radixes
Lens: algorithms · Source: PCSX2
Principle: Padding a string one character at a time in a loop calls append repeatedly, each time checking capacity. A single `append(n, c)` does the same work in one call. For base-16 output, `& 0xf` and `>> 4` replace a general division and modulo.
Why it is faster: —
Applies elsewhere: JSON/CSV writers, hex dump utilities, logging formatters, `String.prototype.padStart` versus loops.
Watch out: Measured: padding of 2 characters ran at 0.6x in bulk; 54 characters gained 6x.
Seen in PCSX2: In `vssprintf.cpp`, `while (size-- > 0) dest += c;` became `dest.append(size, c)`, digit copies became `dest.append(tmp, n)`, and the number conversion got a `base == 16` branch using `num & 0xf` / `num >> 4`. d1ae92e20 2009-03 “Minor optimizations to vssprintf”

### pcsx2-043 — Pad a handler table to the full index range to drop the range check
Lens: lookup-tables · Source: PCSX2 · Also: OpenCV
Principle: Dispatching through a small table means bounds-checking the index first. Extend the table to cover every possible index, filling unused slots with a default handler, and the check becomes an unconditional indexed call.
Why it is faster: —
Applies elsewhere: 256-entry byte-dispatch tables in interpreters and tokenizers, syscall tables padded with `ENOSYS` stubs, HTTP method lookup by first byte.
Watch out: Measured: no gain (0.83-1.00x), and 0.28-0.77x with 25% invalid indexes, which then took an indirect call. In a second test, with every access called and half of the numbers valid, it ran at 0.99-1.31x of a range test.
Seen in PCSX2: The GIF path's `Handlers[3]` for registers 0x60–0x62, guarded by `handler >= 0x60 && handler < 0x63`, became `Handlers[0x100-0x60]` filled with `RegHandlerUNMAPPED` through macros, guarded only by `handler >= 0x60`. The handlers became `__fastcall`, and the path-1 check in `incTag` was dropped. 32550ef6a 2009-09 “Removed two redundant/unneeded conditional checks from GIFpath processing” • Also seen in OpenCV (opencv-053): e647b7c7e8 2015-02-17 In denoising by similar patches, the table from patch distance to weight is computed at full size, with zeros for negligible weights, and the test in the innermost loop is gone. The commit title gives the reason. • d588c717da 2015-02-13 Four days earlier the same table had been cut off where the weights become negligible, to limit its size; the title notes that 16-bit images remained a problem. That was the change that needed the test in the inner loop.

### pcsx2-044 — Skip a whole run of no-op iterations arithmetically
Lens: algorithms · Source: PCSX2
Principle: When a loop's iterations only advance pointers and counters unless some rare item is present, check up front that the item is absent and the data is all there. Then advance by the total in one step instead of iterating.
Why it is faster: —
Applies elsewhere: protocol parsers skipping fixed-size payloads without inspecting them, run-length fast-forwarding in decoders, a tokenizer bulk-skipping whitespace with `memchr`.
Watch out: —
Seen in PCSX2: The MTGS dummy GIF transfer (`gifTransferDummy`) walked every register of every loop to find A+D writes that might raise GS interrupts. The tag now records `numregs` and `hasADreg`. If there's no A+D register and `numregs*nloop <= size`, `nloopOpt` calls `incTag` twice to skip all remaining loops and sets `nloop = 0`. A follow-up reverted this because it broke games. 8234604dc 2009-09 “MTGS: Optimization for gsTransferDummy to reduce idle loops”

### pcsx2-045 — Pack and unpack bitfields with lane-parallel shifts
Lens: simd · Source: PCSX2 · Also: DuckStation
Principle: Converting packed formats (5:5:5:1 to 8:8:8:8 and back) element by element in scalar code needs a dozen shifts and masks per element. Do the same shift/mask/OR sequence on whole vector registers, so every lane converts at once with no branches.
Why it is faster: —
Applies elsewhere: RGB565/RGBA5551 conversion in image libraries, bit-packed column decoding in Parquet/ORC readers, network header field extraction with SIMD.
Watch out: —
Seen in PCSX2: The EE MMI instructions PPAC5/PEXT5 used to fall back to the interpreter. Now they are recompiled as SSE2 sequences of `PSLLD`/`PSRLD`/`PSRLW`/`POR` on two temporary XMM registers that pack or unpack the 1:5:5:5 fields of four words at once. The same series added recompiled versions of other MMI opcodes and SSSE3 detection. 33d5c66ac 2009-02 “This update adds recompiling for several MMI opcodes … and adds SSSE3 detection” · b6f3f8e41 2009-03 “MMI: Added recompiled version of PPAC5/PEXT5, and optimized PADDUW a bit” • Also seen in DuckStation (duckstation-193): `DecodeTexture4/8/16` in the texture cache were templated on the destination format and vectorized, about 100% faster for RGBA8 and 50% for RGB5A1. `Image::ConvertToRGBA8` got a SIMD path for RGB565, 8 pixels at a time with `srl16`/`sll16`. A `DONT_VECTORIZE_THIS_LOOP` macro stops the compiler from auto-vectorizing the scalar tail as well. c6e2235ee 2024-11 “GPU/HW: Vectorize texture conversion routines” · b68d7c8ad 2025-02 “Image: Vectorize RGBA8 conversion and add A1BGR5”

### pcsx2-046 — Evaluate transcendentals with SIMD polynomials instead of x87
Lens: simd · Source: PCSX2
Principle: Switching between legacy x87 and SIMD state is costly, and x87 instructions are slow. Approximate sine, exp, atan and similar functions with fixed polynomial coefficients evaluated in SSE registers, using aligned broadcast constant vectors.
Why it is faster: —
Applies elsewhere: fast-math libraries (SLEEF, Cephes-style polynomials), audio DSP oscillators, game-engine approximations of `sin`/`exp`.
Watch out: —
Seen in PCSX2: microVU's EFU ops (EATAN, EEXP, ESIN and others) use `PCSX2_ALIGNED16` coefficient vectors such as `mVU_S2..S5` and `mVU_E1..E6` with SSE multiply-add chains. The commit says they were written this way mainly to avoid x87 instructions, because MMX registers were in use for storage. Loads from VF0 emit `XORPS` instead of a memory load. 93b85af33 2009-03 “implemented all EFU opcodes … mainly did it to avoid using x87 FPU instructions”

### pcsx2-050 — Wake a blocked producer only after a useful amount of room frees up
Lens: concurrency · Source: PCSX2 · Also: Mesa
Principle: If a producer outruns its consumer, it should sleep. But waking it for every freed slot means a context switch per item. Have the producer record how much room it needs. The consumer counts down and signals once, when that much is free. For very short waits, spinning is cheaper than a sleep/wake round trip.
Why it is faster: —
Applies elsewhere: a bounded queue with a low-water-mark wakeup; a network send path that unblocks a writer once the socket buffer has drained a set number of bytes, not on every ACK.
Watch out: Measured: 1.07x in time, although the producer slept 46 instead of 376-488 times.
Seen in PCSX2: In the MTGS ring buffer, the EE (producer) thread sets `m_SignalRingPosition` to the amount it needs and `m_SignalRingEnable`, then waits on `m_sem_OnRingReset`. The GS thread does `AtomicExchangeSub(m_SignalRingPosition, ringposinc)` and posts the semaphore once the count reaches zero. In `RestartRingbuffer`, if the shortfall is ≤ 0x80 quadwords, the EE just `SpinWait()`s instead of sleeping. 2f99d8c51 2009-11 “MTGS Optimization! Implemented EEcore thread sleeping and signaling…” · b288e82b9 2009-11 “Couple more MTGS sync fixes, and some final optimizations.” • Also seen in Mesa (mesa-133): 25219134d3 2026-10-03 Adds this as an option of the shared job queue and uses it for the OpenGL thread and, unless the driver thread can wait for render pass information, for the threaded context. The message reports unchanged frame rates, but for the application thread 401 to 91, 186 to 56 and 104 to 38 context switches per frame in three tests, and 131.0M to 123.1M, 101.6M to 98.7M and 26.6M to 24.8M cycles over the threads.

### pcsx2-051 — Tune how far a pipelined producer may run ahead
Lens: concurrency · Source: PCSX2 · Also: FLAC
Principle: A producer/consumer pipeline needs enough queued work to hide jitter on both sides. Too little lookahead and the stages take turns waiting for each other. Too much and latency grows and the working set leaves the cache. Measure, and pick the smallest depth that keeps both sides busy.
Why it is faster: —
Applies elsewhere: how many frames a game or browser compositor buffers ahead (input lag vs. stutter); prefetch depth in a streaming decoder; the number of in-flight requests in an HTTP client pipeline.
Watch out: With ordered output, about two slots for each worker, written back in input order, are a good start; more helps when block costs vary.
Seen in PCSX2: The MTGS ring buffer once let the EE queue up to 8 frames, which caused input lag. The redesign capped it at 2. A later fix found an off-by-one that allowed only 1 frame of lookahead, so the two threads were stalling on each other: `if( AtomicIncrement(m_QueuedFrameCount) == 0 ) return;` became `< 2`. 0433a3872 2009-11 “(experimental) Partial implementation of a new model MTGS…” · ae4248131 2009-11 “More MTGS optimizations.” · a6b3acb5d 2010-07 “ReorderingMTGS: Minor performance tweak. MTGS was only queuing 1 frame ahead instead of 2.” • Also seen in FLAC (flac-040): acf6f8ff11 2023-07-07 Added multithreaded encoding with one task per thread; the main thread waits for the oldest frame, writes it and refills its slot, so the frames stay in order. • a4b8b0f0f2 2023-07-12 Queued two tasks per thread; the message expects better throughput from it but gives no figure. • 9abbcd4184 2023-07-18 Raised the number of slots by two more, together with letting the main thread do encoding work.

### pcsx2-052 — Power-of-two ring buffer with masked indices
Lens: memory-layout · Source: PCSX2 · Also: LMAX Disruptor, Faust
Principle: If a ring buffer's size is a power of two, wrapping an index is just `(pos + n) & mask`. There is no compare-and-branch, no special restart packet, and no stall while the reader catches up to the start. The buffer stays continuously in use.
Why it is faster: —
Applies elsewhere: lock-free SPSC queues (LMAX Disruptor, Linux kfifo), audio callback buffers, UART receive buffers in firmware.
Watch out: Let both positions grow without wrapping: their difference is the number of waiting items, and no slot has to stay empty. For a delay of only one or two steps, fixed at compile time, moving the values was faster than a ring.
Seen in PCSX2: The first MTGS redesign forced a wrap ("restart") back to the start every other frame, partly so that the front of the buffer, likely still in L2 cache, got reused. The ReorderingMTGS replaced the restart mechanism with "a truly free-flowing wrapping mechanism" over `RingBufferSize = 1<<RingBufferSizeFactor` (8 MB) and `RingBufferMask = RingBufferSize - 1`. This removed overhead from `PrepDataPacket`. 0433a3872 2009-11 “(experimental) Partial implementation of a new model MTGS…” · a9084741b 2010-07 “ReorderingMTGS: * Implemented GIFPath_CopyTag…” • Also seen in LMAX Disruptor (disruptor-012): 4ec64e2687 2011-04-25 The ring already works this way in the first code: the size is rounded up to a power of two and a slot is found by a mask of a growing 64-bit sequence. • dc6907ac97 2011-09-05 The size is no longer rounded up; a size that is not a power of two is refused. • Also seen in Faust (faust-059): 49263c2e3a 2006-06-27 Fixed delays shorter than a limit are generated as copies, longer ones as a power-of-two ring with a masked index. • 2b63beb073 2006-06-27 Made the limit a compiler option, with 16 as the default. • c812aa7973 2023-12-27 In the older C++ generator, each delay gets one of several forms from its length and its number of reads: none, a single variable, copies, a dense window or a ring.

### pcsx2-053 — Copy while you parse, in one pass
Lens: memory-layout · Source: PCSX2
Principle: If data must be both validated and moved, a parse pass followed by a copy pass reads the input twice. Do the copy inside the parse loop instead. Each cache line is touched once, and the copy can use wide moves because the parser already knows the record boundaries.
Why it is faster: —
Applies elsewhere: a network stack that computes the checksum while copying the packet; a JSON or CSV reader that unescapes into the output buffer as it tokenizes; memcpy-with-CRC in DMA drivers.
Watch out: Measured: 0.92-1.05x from 30 bytes to 16 MB for an ASCII check with a copy; both passes vectorise.
Seen in PCSX2: GIF packets were run through `GIFPath_ParseTag` to find their size and then `memcpy`'d into the MTGS ring. `GIFPath_CopyTag(pathidx, const u128* pMem, size)` now writes each 128-bit quadword into `RingBuffer.m_Ring[ringpos]` with `_mm_store_ps(_mm_loadu_ps(...))` during the parse. The commit calls this a "big speedup over the old parse-then-copy strategy". a9084741b 2010-07 “ReorderingMTGS: * Implemented GIFPath_CopyTag, which performs a "copy-in-place" while parsing tags…”

### pcsx2-054 — Stream large one-shot writes past the cache, then fence once
Lens: simd · Source: PCSX2 · Also: x264, Abseil
Principle: When you write a large buffer that this core won't read again soon, non-temporal stores avoid evicting useful cache lines and skip the read-for-ownership. Small copies should still use normal stores, because the consumer will probably read them while they are still in cache. One store fence after a batch of streaming copies is enough before handing the data to another thread.
Why it is faster: —
Applies elsewhere: framebuffer or texture uploads; zero-filling large allocations; logging into a big ring that only a background thread reads.
Watch out: Offer both variants, because a copy routine cannot know whether the target is read soon. Measured for this catalogue on a Ryzen 9 7900X: for clearing a picture, streaming stores won only for a part of a 3840 x 2160 picture with gaps between its rows (1.2-1.3x over plain stores); for whole pictures and small ones they were slower, up to 19 times
Seen in PCSX2: `memcpy_amd_qwc` keeps cached moves for small copies ("small copies should be cached (definite speedup)") and uses `prefetchnta` + `movntq` for 32-byte blocks. It deliberately leaves out the fence and adds `Threading::StoreFence()` (`sfence`) "so that many memcpys can be issued in a row more efficiently". In zzogl, the 16→32-bit texture resolve was ported to intrinsics with `_mm_stream_si128` to "reduce cache pollution", and an `_mm_sfence()` was added afterwards. 934578c8f 2010-07 “ReorderingMTGS: Added a new optimized memcpy_amd_qwc, for use by GIFpath copies…” · 3a1ef55cb 2010-09 “GregMiscellaneous: zzogl-pg: * Port more ASM to intrinsics. Note use non-cacheable store…” · 703927056 2010-09 “… use a fence after non temporal move…” • Also seen in x264 (x264-048): 125b8f6c36 2010-03-23 Changed two of the interpolated output planes to non-temporal writes, together with a faster multiply-add form; described as a measurable win. • Also seen in Abseil (abseil-098): f6fc4efa6e 2023-08-29 Turns streaming copies on for further AMD models. • 73bcd1cce4 2026-10-01 Brings back the choice: some users read the destination on the same core, so streaming must not be the default. • ce145d2f07 2026-10-30 Prefetches destination lines, but only for regular stores on x86; with streaming stores and on 64-bit Arm this caused extra line allocations. • fd819992ef 2026-11-13 Avoids inline assembly in the streaming loop because a compiler pass inserted a fence before every block. • 861a8c3fb9 2026-11-09 Fixes the same pass adding a fence after every store because of an empty debug hook, a slowdown of more than 30x.

### pcsx2-055 — Prefer inlinable intrinsics over opaque asm or generated routines
Lens: compiler-build · Source: PCSX2
Principle: The compiler can't inline a hand-written assembly function or a pointer to runtime-generated code. Every call pays for the call/return and for spilling registers around it, and constants can't be propagated in. The same logic written with intrinsics can be inlined, specialized for known sizes and register-allocated with the caller.
Why it is faster: —
Applies elsewhere: replacing an `extern "C"` asm memcmp with SSE/NEON intrinsics in a hash table probe; using `__builtin_memcpy` with constant sizes so the compiler can emit inline moves.
Watch out: —
Seen in PCSX2: The newVif block cache compared keys through a JIT-generated function, `nVifMemCmp`. It switched to an inline `_mm_movemask_ps(_mm_cmpeq_epi32(_mm_load_si128(a), _mm_load_si128(b))) & 0x7` ("about 1-2% faster"). `memcpy_vibes` also got an SSE intrinsic version, a Duff's-device `switch` over `_mm_store_ps/_mm_load_ps`, that "is able to inline fully (no call/ret overhead)". c5b47530f 2009-12 “newVif: minor optimizations…” · 383c58ba3 2010-07 “Added a third alternative for memcpy_vibes. This one uses SSE intrinsics and is able to inline fully…”

### pcsx2-057 — Search outward from the most likely position, and cache the answer
Lens: algorithms · Source: PCSX2
Principle: When a brute-force search target usually sits near a known point, start there and move outward in both directions, instead of sweeping from one end. Expected cost drops from proportional to the range to proportional to the typical offset. Persist the result under a compact key so the search only ever runs once per input.
Why it is faster: —
Applies elsewhere: finding a sync marker in a media file near its expected offset; bisect-style probing around the last known good value; caching a font or ICC lookup by a hash of the file path.
Watch out: Measured: a target far from the guess and near the start of the range ran at 0.02x.
Seen in PCSX2: `FindLayer1Start` looked for the DVD layer-break "CD001" descriptor by scanning from 25% to 75% of the image. It now begins at `midsector = (iso->blocks/2) & ~0xf` and reads `midsector-deviation` and `midsector+deviation` on each step, because "most images have the layer break quite close to the middle". The result is cached in `LayerBreakCache.ini` under `HashTools::Hash(filename)`. c2368da81 2009-11 “Layer break search works on an inside->out path now (should be a good bit faster for most images).” · fedbb42a9 2009-11 “* Cdvd Layer break cache uses hashed strings instead of the literal filename…”

### pcsx2-058 — Emit trivial operations inline instead of calling a generic handler
Lens: jit-interpreters · Source: PCSX2 · Also: ares, Flycast, DuckStation
Principle: If a frequently executed operation is only a few loads, tests and stores, generating that code directly avoids flushing cached registers, the function call itself, and any forced exit from the fast path. Keep the generic call only for the rare complex cases.
Why it is faster: —
Applies elsewhere: a bytecode VM that inlines `GETFIELD` on monomorphic shapes; a template engine that compiles simple property lookups to direct accesses instead of going through a resolver.
Watch out: Turn the state of the helper into plain variables that generated code can update.
Seen in PCSX2: `recDI` (Disable Interrupts) used to `iFlushCall(0)`, end the block's cycle window and call `Interp::DI`. It now emits `xMOV eax, Status; xTEST eax, 0x20006; …; xAND eax, ~0x10000; xMOV Status, eax` inline. The commit reports "a significant speedup in Suikoden 3 menu's." e2933b842 2009-11 “Disable Interrupt is now recompiled, thanks to pseudonym :p This is a significant speedup in Suikoden 3 menu's…” • Also seen in ares (ares-120): J/JAL/JR/JALR used to call `RSP::J` and similar. They are now emitted as `mov32(BranchReg(nextpc), imm(...)); mov32(BranchReg(nstate), imm(DelaySlot|EndBlock));`, with the link value masked inline. 2585b4667 2026-04 “n64: inline simple RSP JIT jump opcodes” • Also seen in Flycast (flycast-049): The ARM64 and x64 backends first fell back to `CallRuntime(OpDesc[...]->oph)`, the interpreter handler, for most SH4 IL ops. They now emit native code for shifts, logic, add/sub, `adc`/`sbc`, rotates, `shld`/`shad`, the set-compare family, 16-bit multiplies, `swaplb` and more, using a generic `ngen_BinaryOp_RRO(op, &MacroAssembler::And, ...)` that takes member-function pointers. a9a2aad8f 2019-01 “arm64: use register spans allocation. Implement some opcodes natively” · 18a16f83a 2019-01 “arm64: more native opcodes implemented” · e5ee48efa 2019-01 “arm64: implement swaplb and pref. Various optimizations” · a2cd9d7af 2019-01 “x64 dynarec: ... implement native opcodes” • Also seen in DuckStation (duckstation-023): GTE (coprocessor 2) instructions used to make the recompiler fall back to the interpreter. They became native code that calls thunks. Register reads now emit `EmitLoadCPUStructField(offsetof(Core, m_cop2.m_regs.r32[index]))` for most indices. Only IRGB/ORGB reads and a few sign-extending writes still call `Thunks::ReadGTERegister`/`WriteGTERegister`. a5afb250e 2019-12 “CPU/Recompiler: Don't require fallback for GTE instructions” · 37933e967 2019-12 “CPU/Recompiler: Read GTE registers directly from struct” • Also seen in ares (ares-092): `CPU::instructionEpilogue` held a 7-case `branch.state` switch. This was replaced by a `Pipeline{pc,nextpc,state,nstate}` that the recompiler updates with inline `mov`/`add`/`test` and exits on `jumpEpilog(flag_nz)`. The JIT was then restricted to code running from the icache, and the epilogue call was removed: the icache is simulated by a `jitFetch` call once per 32-byte line, plus an inline `step(2)`. Blocks whose icache is not coherent return `nullptr` and run interpreted. 12f0d0470 2024-08 “n64: remove branch state machine from epilogue (#1598)” · f43da416f 2024-09 “n64: refactor devirtualize and memory ops, force JIT only with instruction cache (#1635)” · 863593ed7 2024-10 “n64: remove call to epilogue function from the jit (#1663)”

### pcsx2-059 — Generate nothing for operations that do nothing
Lens: jit-interpreters · Source: PCSX2 · Also: ares, DuckStation, PPSSPP
Principle: A code generator that faithfully translates no-ops still pays for register flushes, calls and the instruction bytes. Spot instructions whose effect is empty, such as a canonical NOP or a call to an empty function, and emit nothing. Account only for their cost in the timing model.
Why it is faster: —
Applies elsewhere: a query planner that drops `WHERE 1=1`; a shader compiler that removes multiply-by-one; a JS engine that compiles away calls to empty functions after inlining.
Watch out: Known sequences without visible effect count as well, such as a trap after a test for division by zero.
Seen in PCSX2: `recCACHE` flushed every register and called the interpreter's `CACHE`, which is an empty function. That code is now commented out ("Suikoden 3 uses it a lot"). The EE recompiler also checks `cpuRegs.code == 0x00000000` and only adds cycles, skipping `opcode.recompile()` for NOPs, which share an opcode table entry with `SLL`. 7bf9a0d99 2010-01 “Disable recCACHE, since it calls an empty interpreter function only. Small speedup in Suikoden 3.” · 2edc49552 2010-02 “Added a check for NOPs in the eerec…” • Also seen in ares (ares-116): The RSP JIT used to emit `mov32(mem(R0), imm(0))` after every op that defined a register. Now each ALU case starts with `if(!Rtn) return 0;`. Helpers that have side effects still run, and they guard the write themselves with `if(&rt != &ipu.r[0])`. a4ac042f2 2026-04 “n64: skip R0 writes in RSP JIT paths” • Also seen in DuckStation (duckstation-093): `CompileInstruction()` now checks `IsNopInstruction(cbi.instruction)` (`bits == 0`) and emits only the prologue and epilogue (cycle counting). Before this, every `sll $zero,$zero,0` also went through PGXP hooks. The commit reports a 35% speedup in PGXP CPU mode in Racing Lagoon. baad1a4b2 2021-05 “CPU/Recompiler: Optimize away nops completely” • Also seen in PPSSPP (ppsspp-129): In the IR frontend's `BranchRSRTComp`, a likely branch of offset 4 whose delay slot is `MIPS_IS_BREAK(op)` is now eaten. It emits no branch and decrements `js.downcountAmount` so cycle counting stays balanced. 066b0b7fdf 2016-05 “jit-ir: Optimize out beql; break; sequences.”

### pcsx2-064 — Size a translation cache to the working set, and let it grow
Lens: jit-interpreters · Source: PCSX2 · Also: Dolphin, Flycast
Principle: If a code or result cache is smaller than the hot working set, it thrashes: entries are evicted and rebuilt over and over, and rebuilding costs far more than looking up. Make the default large enough for real workloads. Then grow on demand up to a cap, rather than flushing everything when it fills.
Why it is faster: —
Applies elsewhere: JVM/V8 code-cache sizing; database buffer pools; a CDN edge cache sized to the hot-object set.
Watch out: —
Seen in PCSX2: VU0's microVU cache went from 5 MB to 8 MB because it "fixes constant recompilation problems in Ratchet and Clank". Soon after, `mVUresizeCache` was added. When `x86end` is reached, mVU `SysMmapEx`s a bigger block, up to `mVUcacheMaxSize` (100 MB for VU1, 50 MB for VU0). The dispatchers moved into their own `dispCache` so they survive a resize. e8f546849 2010-06 “Increase vu0 dynarec cache to 8mb, fixes constant recompilation problems in Ratchet and Clank…” · 8ae1e91f7 2010-06 “microVU: Now supports growable rec-cache…” • Also seen in Dolphin (dolphin-012): `JitCache.cpp`: `CODE_SIZE` went from 8 MB to 16 MB and `MAX_NUM_BLOCKS` from 65536 to 131072. 7dfbc574ae 2008-11 “Increase default JIT cache size to 16MB.” • Also seen in Flycast (flycast-058): `CODE_SIZE` in `core/hw/sh4/dyna/ngen.h` went from 6 MB to 10 MB. The commit message says frequent invalidation for lack of space “kills performance (Extreme Sports)”. 0df91770d 2018-07 “Increase dynarec code cache size to 10 MB”

### pcsx2-065 — Bucket a cache by its lookup key and keep a last-hit shortcut
Lens: algorithms · Source: PCSX2
Principle: One global pool of cached entries means every lookup scans unrelated candidates. Split the pool by the key you already have, such as an entry address, and keep a direct pointer to the most recent hit in each bucket. Repeated lookups become O(1), and misses scan only the right bucket.
Why it is faster: —
Applies elsewhere: inline caches in dynamic-language VMs; per-route memoization in a web router; a TLB-style "last translation" register in front of a page-table walk.
Watch out: —
Seen in PCSX2: microVU's cache of compiled micro-programs was one fixed array searched as a whole, with a `mVUsortProg` step that moved the hit to the front. It became `mVU->prog.prog[startPC/8]` (a `deque<microProgram*>` per start PC), plus `mVU->prog.quick[startPC/8]`, which holds the last matching `{block, prog}`. Hits are `push_front`'d. The commit says God of War "don't constantly recompile", and memory use fell by about 170 MB. fe915cfa6 2010-03 “mVU: work-in-progress cache and memory model rewrite…” · 69fd9fb39 2010-03 “microVU: Finished most of the caching/memory model rewrite…”

### pcsx2-067 — Compare fixed-layout keys as a few wide words
Lens: simd · Source: PCSX2 · Also: Oxc, V8
Principle: Comparing a key byte by byte, field by field, or with a general `memcmp` costs many branches and length handling. Lay the key out as an aligned block (pad it if you must), and compare it with one or two 32/64-bit compares or a single SIMD compare plus a mask.
Why it is faster: —
Applies elsewhere: Swiss-table style hash maps comparing 16 control bytes at once; IPv6 address matching in a router; packed tuple keys in a columnar database.
Watch out: —
Seen in PCSX2: `nVifBlock` was rearranged into a 32-byte `__aligned16`, padded struct, so the hash probe can compare its first 16 bytes with one SSE compare, first through generated code and then inline. microVU's `microRegInfo` became a union with `u32 simple32[2]`, so block lookup uses "two 32 bit compares for fast block compares, instead of 6-7 individual u8 compares". 7b2c66e54 2009-12 “newVif: created a custom memcmp for the vif dynarec block finder…” · c5b47530f 2009-12 “newVif: minor optimizations…” · 76d639ff3 2010-09 “microVU: * Remove need for packed structs through use of unions…” • Also seen in Oxc (oxc-052): a43560c056 2025-01-18 Hashes a range as one 64-bit number: 3 instructions instead of 7 and one register instead of three. • 63eb29868d 2025-01-18 Compares referenced ranges as one 64-bit number. • 3fff7d293b 2025-01-18 Aligns source ranges like a machine word, so that a range fits in one register on 64-bit platforms. The message names the cost: four small types grow from 12 to 16 bytes, which it considers irrelevant next to 8-byte aligned neighbours. • Also seen in V8 (v8-139): 1a17848c9c 2026-12-04 The one-pass WebAssembly compiler compares the state of a value (8 bytes) with one 64-bit compare and skips slots that are the same. Clearing an unused field raised the share of slots found identical from 86 to 92% in real modules. Compiling the WebAssembly benchmarks of JetStream 3 got about 2% faster on x64. • 1dd1126b9f 2026-11-19 A flag had been added to a table entry, which doubled it from 4 to 8 bytes and raised peak compile memory for large merges by about 76%. The flag moved into the unused lowest bit of the index, and the memory went back to its earlier level.

### pcsx2-069 — Emit tighter instruction sequences in generated code
Lens: jit-interpreters · Source: PCSX2
Principle: Generated code runs millions of times, so a few saved instructions per operation add up. Shorter code also leaves more of the instruction cache for everything else. Look for cheaper identities, such as XOR-based sign tests and arithmetic shifts in place of compare-and-mask, short jumps when targets are near, and base+displacement addressing instead of recomputing pointers.
Why it is faster: —
Applies elsewhere: peephole passes in compilers; hand-tuning a hot hash function's inner loop; a regex JIT using short branches for local jumps.
Watch out: —
Seen in PCSX2: PADDSW's saturation went from a PSRLD/PCMPEQD/PANDN sequence to PXOR sign tests plus `PSRAD 31`, and QFSRV was compacted ("Big difference in the opening fatal frame fmv … probably cache related"). SLT replaced an `xSmartJump` with `xForwardJump8`. MFIR lost an instruction. The VPU unpack recompiler switched to "displaced memory offsets (1-2% speedup)". e27208035 2010-05 “R5900 recompiler: more compact code generation for QFSRV and PADDSW…” · 5a7508d43 2010-07 “* Removed a completely unnecessary use of xSmartJump in the SLT instruction generation…” · 9b896dda0 2010-07 “microVU: … one less x86 instruction for MFIR.” · b27b89b16 2009-12 “newVif: … Optimized codegen of the VPU recompiler using displaced memory offsets…”

### pcsx2-070 — Use newer ISA instructions when the CPU has them, with fallbacks
Lens: simd · Source: PCSX2 · Also: Dolphin
Principle: Newer instruction sets often replace a shuffle-then-store sequence, or a blend built from AND/ANDN/OR, with one instruction. Check CPU features once at startup, emit or call the better path where it exists, and keep the baseline path for older hardware.
Why it is faster: —
Applies elsewhere: glibc's ifunc-selected `memcpy`/`strlen`; image libraries with AVX2/NEON kernels; database scans that use popcount/BMI2 when present.
Watch out: Examples: load with byte swap (MOVBE), bit scatter (PDEP), and-not (ANDN). Choose once for a whole array: measured for this catalogue on a Ryzen 9 7900X, a function pointer called for each word took 3.5-4.3x as long as one called for the array.
Seen in PCSX2: microVU's partial-vector store `mVUsaveReg` uses `SSE4_EXTRACTPS_XMM_to_M32` to store a single lane directly when `x86caps.hasStreamingSIMD4Extensions` is set, and otherwise falls back to `PSHUFD` + `MOVSS`. The VIF unpack recompiler and interpreter also gained "a lot of sse4.1 optimizations". 1d338c3a6 2010-06 “microVU: untested sse4 optimizations…” · a5272f8dc 2009-12 “Wrote a vif 'unpack' packet recompiler…” • Also seen in Dolphin (dolphin-160): `EmuCodeBlock::LoadAndSwap`/`SwapAndStore` emit `MOVBE` if `cpu_info.bMOVBE` is set, otherwise `MOV`+`BSWAP`. They replaced the hand-written swaps in `JitAsmCommon`. The x64 vertex loader converts RGB565 and RGBA4444 colors with `PDEP` into immediate masks on BMI1+BMI2 CPUs, which replaced a shift/AND/OR chain. `ps_sum1` uses `BLENDPD` on SSE4.1. fcbe265adc 2014-03 “Jit_Util: Provide two util functions to load/store and swap values, using MOVBE internally when possible.” · 6cb42859d4 2014-03 “JitAsmCommon: Use MOVBE everywhere it matters (!x86 only code, !old CPU support code).” · bc5cf10ad5 2015-01 “VertexLoaderX64: optimize color conversions” · 05a55de08f 2015-05 “Jit64: optimize ps_sum”

### pcsx2-072 — Skip preserving state that is almost never read again
Lens: jit-interpreters · Source: PCSX2
Principle: When a translator can't see what a successor will need, such as after an indirect jump, the safe choice is to materialize all pending state, and that can be expensive. Where the chance of that state being read is negligible, for example two blocks later, skip the materialization behind an opt-in switch.
Why it is faster: —
Applies elsewhere: speculative optimizations in JS engines guarded by deopt; relaxed consistency for analytics counters; skipping a full cache flush when the next consumer is known not to read it.
Watch out: —
Seen in PCSX2: A VU's status/MAC/clip flags can have up to 4 live instances. For a block ending in `JR/JALR`, microVU sets `needExactMatch |= 7` and shuffles all instances into place. The optional "mVU Block Hack" (`CHECK_VU_BLOCKHACK`) skips that shuffle when the indirect jump comes in the block after a branch. Together with a flag-propagation fix, the commit reports 66→73 fps on a God of War title screen. 25e63c243 2010-06 “microVU: - Fixed some logic for flag propagation. Its a 3% speedup… - Added a new mVU speedhack…”

### pcsx2-073 — Stop compiling at an invalid instruction to avoid recompile loops
Lens: jit-interpreters · Source: PCSX2
Principle: If translating a region fails or gets thrown away, every visit triggers another translation attempt. A path that is decoded often but never taken can then cost a full compile each time. Compile the region up to the bad point, emit a stub that reports the error only if it actually runs, and cache that result like any other.
Why it is faster: —
Applies elsewhere: negative caching of failed DNS or template lookups; a JIT that caches a "bailout" stub instead of retrying a method that failed to compile.
Watch out: —
Seen in PCSX2: In Dawn of Mana, a branch led into illegal opcodes and the block kept being recompiled. `mVUcheckBadOp` now ends the block (`isEOB`) when its first instruction is illegal, and `handleBadOp` emits a call to `mVUbadOp0/1` that prints an error and exits only if the block runs. This "solves the constant recompilation". 856968812 2010-06 “Better fix for Dawn of Mana problem; solves the constant recompilation as well…”

### pcsx2-074 — Give high-churn small objects their own heap
Lens: allocation · Source: PCSX2
Principle: Many small, short-lived allocations, such as strings and list nodes, fragment a shared process heap, and the heap lock becomes a point of contention between threads. Sending each category to its own private heap or allocator keeps their churn apart and spreads the lock traffic.
Why it is faster: —
Applies elsewhere: Windows `HeapCreate` per subsystem; jemalloc arenas per thread; a std::allocator that routes a container type to a pooled allocator.
Watch out: Measured on Windows 11 with blocks of 16 to 72 bytes: a private heap for each thread ran at 1.00-1.04x of the process heap with 1 thread and at 1.17-1.26x with 8 threads. Created without its lock it ran at 0.38-0.40x and 0.46-0.48x, because such a heap has no lists of small blocks. Not tested: older systems whose process heap has one lock, and fragmentation over a long time.
Seen in PCSX2: wxWidgets string buffers (`wxCharBuffer`, `wxMemoryBuffer`), `std::vector`-backed arrays and `std::list`-backed lists were switched to `_allocHeap_wxString`/`_allocHeap_wxObject` and `wxStringAllocator<T>`/`wxObjectAllocator<T>`. PCSX2's event handler queues were then moved to the wxObject allocator too, citing reduced heap fragmentation and "multithread performance". 6ec36fa37 2010-05 “wxWidgets/MSW: Applied my custom string/object heap allocators to several more wxWidgets containers…” · 9e7394aff 2010-05 “* Set the PCSX2 event handler queues to use the wxObject allocator…” • Also seen in PCSX2 (pcsx2-040): wxWidgets on Win32 (`wxUSE_PRIVATE_HEAP`): `wxObject` gets `operator new/new[]/delete` that call `_allocHeap_wxObject`/`_freeHeap_wxObject`, and `wxString` has its own heap as well (`HeapAllocator.cpp`). 67957b13b 2009-10 “Added a private heap allocation feature … should reduce fragmentation and multithreaded contention”

### pcsx2-075 — Bulk-load records into preallocated blocks with a pre-sized index, off the startup path
Lens: allocation · Source: PCSX2
Principle: Loading thousands of records with one growing vector means repeated reallocate-and-copy. Each element also lands at an index that must be stored and resolved again later. Allocate fixed-size blocks of records, keep stable pointers into them, and size the hash index up front so it never rehashes during the load. If the data isn't needed straight away, load it on a worker thread so the load overlaps UI startup.
Why it is faster: —
Applies elsewhere: arena-allocated AST nodes in a parser; game asset tables loaded into slabs; `reserve()` on an `unordered_map` before importing a CSV; IDEs that index the project after the window opens.
Watch out: —
Seen in PCSX2: GameDB stored `gList.push_back(game)` with `gHash[id] = index`. `BaseGameDatabaseImpl` now `malloc`s blocks of `m_GamesPerBlock = 256` `Game_Data`, constructs records in place via `createNewGame(id)`, and keeps a `gHash(9400)` that maps directly to `Game_Data*`. That hash is a `google::dense_hash_map`-based `pxDictionary` introduced just before. The commit fixes "long loading times of the database", and also "added a thread at startup to load the gamedb in the background while PCSX2 is opening windows and printing to the console". 24ae022a7 2010-06 “Fully implement hash-based database lookup…” · 00ec82019 2010-06 “GameDB: Fix long loading times of the database, by using a very efficient block-based allocation system…”

### pcsx2-079 — Place fixed-size memory at static addresses the compiler can see
Lens: memory-layout · Source: PCSX2 · Also: DuckStation
Principle: Reaching emulated or pooled memory through separately allocated global pointers costs an extra load per access. It also hides sizes and aliasing from the optimizer. Put fixed-size regions in one struct at a static or once-set address, and bind hardware views as references to fixed offsets. Addresses then become constants, and templates can work out buffer sizes for themselves.
Why it is faster: —
Applies elsewhere: embedded firmware mapping peripherals as `volatile` structs at fixed addresses; a game engine's single static arena for subsystem state; replacing many `malloc`'d globals with one aligned struct.
Watch out: Constant initialisation places the object in the data segment and removes the start-up guard.
Seen in PCSX2: The EE's `psM`/`psR`/`psS`/`psH` pointers were merged into one `eeMem` struct (`eeMem->HW[0xD000]` and so on), described as "improves compiler optimization … allows templated code to deduce the size of memory buffers automatically." The IOP got the same treatment: `psxM/psxH` became `iopMem`/`iopHw`, and DMA registers became `static dma_mbc& hw_dma0 = (dma_mbc&) iopHw[0x1080];` in place of pointer-deref macros. a8e406523 2010-08 “Improved EE/VTLB memory management: Removes various psM/psR/psS/psH pointers…” · 36d150358 2010-09 “Converted IOP to use a static/global hardware register allocation…” • Also seen in DuckStation (duckstation-227): `std::unique_ptr<GPU> g_gpu` became `ALIGN_TO_CACHE_LINE GPU g_gpu`, and `g_gpu->` became `g_gpu.` throughout the bus, DMA, timers and rasterizer. The CPU's `State g_state` is now `constinit` with default member initializers, so it is constant-initialized in `.data`/`.bss`. 26db661a0 2024-12 “GPU: Remove global indirection” · e08dda0a0 2025-01 “CPU: Declare state with constinit”

### pcsx2-080 — Use whole bytes and words instead of bitfields for hot fields
Lens: memory-layout · Source: PCSX2
Principle: Every read of a bitfield member compiles to a load, shift and mask, and every write to a read-modify-write. If a field is already byte- or word-aligned, declaring it as a plain `uint8_t`/`uint32_t` lets the compiler use a single move.
Why it is faster: —
Applies elsewhere: network header structs where fields are naturally byte-aligned; ECS component layouts; GPU constant buffers.
Watch out: Measured: no gain for single fields (0.92-1.01x); summing three fields over an array ran at 0.5x of packed words.
Seen in PCSX2: GSdx's GS register unions declared fields like `uint32 R:8; uint32 G:8; uint32 B:8;`, `uint32 SIGID:32` and `uint64 REGS:64`. These became `uint8 R, G, B; uint8 _PAD1[5];` and plain `uint32`/`uint64`, as part of a "minor optimization" to VertexKick/DrawingKick and the packed-register handlers. 645188e0e 2010-08 “GSdx: Minor optimization and some code simplifications relating to VertexKick/DrawingKick…”

### pcsx2-082 — Age out idle pooled resources
Lens: gpu-rendering · Source: PCSX2
Principle: An object pool avoids the cost of creating objects, but without a limit it keeps every object ever made and pins memory (or VRAM) after a spike. Stamp each pooled object with when it was last used, and each frame or tick free the oldest ones once the pool is over a size threshold and they have sat idle for N ticks.
Why it is faster: —
Applies elsewhere: database connection pools with idle timeouts; GPU staging-buffer pools in game engines; thread pools that let surplus workers exit.
Watch out: —
Seen in PCSX2: `GSDevice::AgePool()` runs once per frame: `m_frame++; while (m_pool.size() > 20 && m_frame - m_pool.back()->last_frame_used > 10) { delete m_pool.back(); m_pool.pop_back(); }`. Each texture records `last_frame_used` when it is recycled into the pool. ab77eb464 2010-05 “GSDx: Free textures that have been in the unused texture pool for a few frames…”

### pcsx2-086 — Derive repeated outputs by copying, not recomputing
Lens: algorithms · Source: PCSX2 · Also: SVT-AV1
Principle: If several outputs share most of their values with ones already computed, such as corners of a quad or shared vertices of a strip, copy the finished results and patch the few fields that differ. Don't run the full transform again for each.
Why it is faster: —
Applies elsewhere: mesh builders reusing shared vertices; spreadsheet engines copying a computed row and adjusting one cell; CSS layout reusing measurements for identical siblings.
Watch out: If several divisions of a region share a piece, the geometry says which results coincide, without a hash or search.
Seen in PCSX2: zzogl's sprite kick used to call `SetKickVertex` six times. It now converts two vertices and sets `p[3] = p[0]; p[2] = p[0]; p[4] = p[1]; p[5] = p[1];` before adjusting x coordinates. A follow-up keeps `gsTriFanVertex` so that strips and fans reuse the previously computed vertex. 02efc340e 2010-10 “GregMiscellaneous: zzogl-pg: * copy some vertex instead of re compute them twice…” · 3c6dd04c1 2010-10 “… Reuse previous computed vertex for _strip & _fan primitives” • Also seen in SVT-AV1 (svtav1-034): bef675015e 2019-04-27 Adds a table of redundant blocks and a check for an already coded twin before a block is evaluated, inside a large mixed commit. • 6652076ec4 2023-12-22 Restructures the block loop. At HEAD a function copies the first block of a three-part shape from the two-part shape that starts with the same block.

### pcsx2-087 — Move 128-bit data with 128-bit loads and stores
Lens: simd · Source: PCSX2 · Also: Flycast
Principle: Copying 16-byte records as four 32-bit words, or as two 64-bit halves, costs four (or two) times the instructions of one SSE move, and can cause partial-register stalls. Align the data and use a single 128-bit load/store per record.
Why it is faster: —
Applies elsewhere: copying UUIDs or 128-bit hashes with SSE/NEON; packet descriptors in DPDK; pixel blocks in image codecs.
Watch out: —
Seen in PCSX2: IPU FIFO reads and writes replaced `for (i=0;i<=3;i++) data[writepos+i] = pMem[i];` with `CopyQWC(&data[writepos], pMem)`. The MFIFO hardware-register handlers changed from two `psHu64` copies to `CopyQWC(out, &psHu128(VIF0_FIFO))`. zzogl's `update_4pixels_sse2` was redone to "Do 128 bits transfer instead of 32bits." 1c75440a6 2010-09 “IPU optimizations -- use SSE for FIFO reads/writes…” · 20adde44a 2010-08 “PCSX2/EEcore: * Now using SSE for all hardware register reads and writes…” · 28d04d4fb 2010-09 “GregMiscellaneous: zzogl-pg: * Redo update_4pixels_sse2. Do 128 bits transfer instead of 32bits…” • Also seen in Flycast (flycast-214): `struct simd256_t { alignas(32) __m128 data[2]; };` (with a NEON `uint64x2_t` variant and a `u64[4]` fallback) is copied with `*dst = *data;`. `ta_vtx_data` calls `ta_thd_data32_i` four times per iteration while `size >= 4`. current code: core/hw/pvr/ta.cpp

### pcsx2-088 — Fold a scalar fix-up pass into the SIMD pass
Lens: simd · Source: PCSX2
Principle: If a vectorized kernel is followed by a scalar loop that sets a default value in every element, the data is walked twice and the second walk is slow. Build the constant in a vector register, in-register if possible, and merge it in the SIMD pass. Keep scalar code only for the exceptions.
Why it is faster: —
Applies elsewhere: setting alpha to 0xFF during an RGB→RGBA SIMD conversion; zero-extending while widening; OR-ing flag bits into packed records as they are stored.
Watch out: —
Seen in PCSX2: The IPU's colour conversion ran a separate loop `p[3] = p[7] = p[11] = p[15] = 0x80` after the SSE yuv2rgb. The SSE path now generates `0x80` in `xmm7` (`pcmpeqb; psllw 15; psrlw 8; packuswb`) and writes the alpha there. The scalar loop only sets the `0x40` threshold exceptions. a98072a3c 2010-05 “IPU: include default alpha in SSE code for maybe a small speed gain.”

### pcsx2-089 — Precompute derived values at decode time
Lens: other · Source: PCSX2 · Also: Embree
Principle: If a hot loop keeps re-deriving a value from a header field (with a test, a mask or a count), compute it once when the header is decoded and store it beside the header. The same applies to expensive constant resources: build them once.
Why it is faster: —
Applies elsewhere: storing parsed content-length beside a request header; caching the computed stride of an image row; creating placeholder bitmaps once at startup.
Watch out: If the original form is never needed, store the derived one in its place, such as edges for corner points; items then stay small.
Seen in PCSX2: GIFpath stored `numregs = ((tag.NREG-1)&0xf) + 1` once per tag and now uses that "precached value for numregs in place of a convoluted test against NREG". `SetTag` also counts `DetectE` (A+D register entries) once per tag, so the REGLIST/PACKED paths only take the slow path when it is non-zero. In GSDumpGUI, the "No Image" bitmap "is created once". 56d3982dc 2010-07 “* Minor optimization to GIFpath, by utilizing the precached value for numregs…” · c59022cc6 2010-06 “- Optimized the ParseTag function a little…” · b7f3b93ec 2010-03 “GSDXGSDumpGUI : Big optimization… Now the Bitmap of "No Image" is created once.” • Also seen in Embree (embree-025): b5dcb1e424 2013-11-30 The first import (kernels/xeon/geometry/triangle4.h) stores one vertex, two edges and the normal for each triangle. • 05126f5f20 2015-04-15 Used one shared version of this test for the 4-wide and 8-wide triangle leaves. The changelog for 2.16.0 later removed the stored normal in the default mode, for up to 20% less memory.

### pcsx2-090 — Drop redundant masking when the address width already bounds it
Lens: branching-fast-paths · Source: PCSX2
Principle: If an address or index is already limited by its type or by the lookup that follows, an extra `& mask` with a conditional choice of mask adds a compare, a select and an AND to every access for nothing. Remove it, and mark small hot helpers to be inlined in release builds.
Why it is faster: —
Applies elsewhere: removing double bounds checks in a bytecode interpreter after verification; letting a `uint8_t` index wrap naturally rather than masking.
Watch out: —
Seen in PCSX2: The VU interpreter's `_vuLQ/_vuSQ/_vuLQI/…` computed `addr = (...)*16 & (VU == &VU1 ? 0x3fff : 0xfff)` before calling `GET_VU_MEM`, which masks anyway. The ternary mask was removed, which also fixed VU0's view of the VU1 registers, and the functions became `__ri` (release-inline). 17df6e218 2010-08 “VU interpreters: removed redundant VU memory masking… and improved inlining a little bit.”

### pcsx2-092 — Don't build position-independent code where nothing needs it
Lens: compiler-build · Source: PCSX2
Principle: On 32-bit x86, PIC reserves a register for the GOT pointer and sends global accesses through an extra indirection. On a register-starved ISA that is a real cost. If the modules never need to be relocatable shared objects, leave PIC off.
Why it is faster: —
Applies elsewhere: building static, non-PIE binaries for hot-path tools on i386; using `-fvisibility=hidden` to avoid PLT/GOT indirection in shared libraries.
Watch out: —
Seen in PCSX2: The CMake build removed `-fPIC` from all plugins and cleared `CMAKE_SHARED_LIBRARY_C/CXX_FLAGS`, with the comment "we only support x86 architecture. And last but not least it impact the performance." Some `__forceinline` variadic functions had to drop the qualifier as a result. f8163336b 2010-07 “[cmake] remove -fPIC. Expect a little speed up…”

### pcsx2-094 — Per-site cache for indirect jump targets
Lens: jit-interpreters · Source: PCSX2
Principle: An indirect jump has to look up where its target lives on every execution. Most indirect jumps go to the same few targets over and over. Give each jump site a small table, indexed by target address, that remembers the resolved entry point, and check it against a cheap validity token before using it. The full search then runs only on a miss or after an invalidation.
Why it is faster: —
Applies elsewhere: inline caches for virtual or dynamic method dispatch in JS and Smalltalk VMs, per-route handler caches in a web router, memoised `dlsym` lookups.
Watch out: —
Seen in PCSX2: Before this change, microVU's JR/JALR called `mVUsearchProg` on every execution. Each block that ends in an indirect jump now allocates `microJumpCache[mProgSize/2]`. `mVUcompileJIT` returns `jc.x86ptrStart` immediately when `jc.prog == mVU->prog.quick[startPC/8].prog`, so the cached entry is used only if the micro-program that owns it is still current. The check stays valid until VIF writes micro memory again. 835127b69 2010-12 “microVU: Implemented indirect jump address caching (speedup)”

### pcsx2-097 — Compare floats as integers when the ordering matches
Lens: simd · Source: PCSX2 · Also: OpenCV
Principle: IEEE floats of the same sign order the same way as their bit patterns read as signed integers. Integer compares are cheaper and run on more ports than FP compares, especially compared with widening to double. With a sign fix-up you get min and max from integer SIMD compares and blends.
Why it is faster: —
Applies elsewhere: radix-sorting floats by flipping bits, branch-free float clamps in shaders or DSP code, ordering float keys inside a database index.
Watch out: Measured: 1.0-1.24x; a floating-point minimum was 3x faster. Formats with sign and magnitude in fewer than 16 bits can be compared this way too, and only the winner is decoded.
Seen in PCSX2: microVU's `MIN_MAX_PS` used to widen ZW and XY to doubles (masking and OR-ing in exponent bits) and compare them as doubles. It now uses integer comparisons, which take less code and are faster “especially on AMD cpus”. 996ca8fff 2011-06 “microVU: Reimplemented mini/max opcodes using integer comparison operations instead of double comparison.” • Also seen in OpenCV (opencv-081): c415e4fcef 2026-10-29 Added minimum and maximum search for two 8-bit float formats: blocks of 1024 bytes are flipped and passed to the existing kernel for signed bytes, and the result is flipped back and decoded with a table. For 1920x1080 elements on one thread of an Apple M1 Pro it takes 0.14 ms (0.11 ms for plain bytes); the first version of the change, which converted each element to float, took 2.8 ms. NaN values are ordered by their bits. • 18520b5674 2026-10-29 Applied the same order to the search for the position of the minimum or maximum along an axis: the values are compared as flipped signed bytes without a temporary copy.

### pcsx2-098 — Sorted flat array with memmove and range erase
Lens: allocation · Source: PCSX2 · Also: CRoaring
Principle: A generic container can do far more work than the access pattern needs. Erasing items one by one means O(n) shifts per erase, and growth means element-wise copies. A purpose-built sorted array with binary search, one `memmove` to open a gap, and a single range erase for a contiguous run turns O(k·n) into O(n).
Why it is faster: —
Applies elsewhere: a timer wheel or interval list kept in a sorted vector, an LSM memtable flush, or deleting a contiguous run of rows from an in-memory table with one splice.
Watch out: Inserting a range works the same way: find both bounds, move the tail once, then write the middle.
Seen in PCSX2: `BaseBlocks` in `BaseblockEx.h` replaced `std::vector<BASEBLOCKEX>` with `BaseBlockArray`, which does binary-search insert, `memmove` to make a hole, and `erase(first,last)`. `psxRecClearMem` and the EE equivalent now count the blocks to drop and remove the whole range at once instead of calling `Remove(blockidx)` in a loop. Compile time for some blocks fell from nearly 1 s to 0.1–0.3 s. cfe376491 2011-04 “Patch by Firnis: He wrote his own, faster replacement for std::vector and used it for the EE and IOP block managers.” • Also seen in CRoaring (croaring-019): d4d373d42d 2018-06-08 Added a range insert that counts elements below and above, then moves the tail once. • e68b832a6f 2018-07-18 Added the matching range removal, for lists and for run lists.

### pcsx2-099 — Precompute ownership instead of dividing per query
Lens: lookup-tables · Source: PCSX2
Principle: A modulo by a runtime value compiles to a hardware divide, which costs tens of cycles. If the answer depends only on a small index and on parameters that rarely change, fill a byte table whenever the parameters change. Each query then becomes one load.
Why it is faster: —
Applies elsewhere: shard-to-worker maps in a server, round-robin slot tables, and precomputed "which core owns this tile" arrays in a tiled renderer.
Watch out: —
Seen in PCSX2: `GSRasterizer::IsOneOfMyScanlines` used to compute `((scanline >> THREAD_HEIGHT) % m_threads) == m_id`. It now returns `m_myscanline[scanline >> THREAD_HEIGHT] != 0`. `SetThreadId` rebuilds the table only when the id or thread count changes. Multi-threaded mode got 5–10% faster. d20da5f26 2011-03 “GSdx: 5-10% speedup in multi-threaded mode, replaced that modulo operator with a lookup table.”

### pcsx2-101 — One reciprocal instead of many divides
Lens: algorithms · Source: PCSX2 · Also: Eigen, Faust
Principle: Several divisions by the same denominator can become one reciprocal and several multiplies. Several divisions by related denominators can often be rewritten around a single shared quantity, such as a cross product. Horizontal SIMD instructions then collapse the per-lane leftovers without shuffles.
Why it is faster: —
Applies elsewhere: normalising a vector with `inv = 1/len` and three multiplies, perspective divide in a software rasteriser, or dividing a column of values by the same total.
Watch out: Check that 1/d neither overflows nor vanishes; divide where it does.
Seen in PCSX2: `GSRasterizer::DrawTriangle` used to divide each edge delta by its own `dy` (`dv[i] / dv[i].p.yyyy()`) in a three-way switch. It now computes the triangle's cross product once, takes `cross.rcpnr()` (a reciprocal with a Newton–Raphson step), and derives the gradients from it. A follow-up commit uses SSE3 `hsubps` in the same setup. 47713eee8 2011-03 “GSdx: Replaced a few divs with something more obscure in DrawTriangle” · 686b6da8e 2011-03 “GSdx: finally, some use for hsubps (SSE3).” • Also seen in Eigen (eigen-070): 32fa4e7aab 2026-12-08 Triangular solves multiply by reciprocals that pass this test and divide by the other diagonal entries. The comment gives the bounds and says that Cholesky factors satisfy them by construction. • Also seen in Faust (faust-038): 96125299d9 2026-11-19 A real division is written as a product by a reciprocal when the divisor is slower than the division or is shared by two divisions, and its proved range lies within 2^-100 to 2^100. Values that reach a delay length, an index or an integer conversion keep the division. A synthesizer program had 33 divisions in its loop, of which 21 now use 6 reciprocals. A version written by hand, in double precision with g++ 15.2, went from 1.29 to 1.09 times the reference time. On by default.

### pcsx2-103 — Detect invariants early and pick the cheaper variant
Lens: laziness · Source: PCSX2
Principle: When a check made before dispatch proves a general feature has no effect, such as a value clamped to a constant, flip the selector bits so the specialised kernel without that feature runs. This pays off most when kernels are generated per feature combination.
Why it is faster: —
Applies elsewhere: a query planner skipping a sort when the input is already ordered, an image library using a nearest-neighbour path at scale 1.0, a JSON encoder taking the ASCII fast path when no escapes are present.
Watch out: A kernel for a constant input can drop its interpolation.
Seen in PCSX2: In `GSRendererSW::GetScanlineGlobalData`, if the vertex trace's minimum LOD is already at or above `TEX1.MXL`, the draw now sets `sel.lcm = 1` (constant LOD) and `sel.mmin = 1`, because tri-linear filtering can't have any effect. This happens before the per-pixel LOD path would be selected. The commit notes it makes those draws “half fps maybe” cheaper. d7a6b484c 2011-03 “GSdx: small mipmapping optimization, half fps maybe” • Also seen in PCSX2 (pcsx2-239): The software renderer's `sel.zequal` was restored. When it is set, `GSDrawScanline` and the JIT code generator broadcast `zbase` once (`f64toi32`) and skip the per-step `local.d[].z` adds and the `zoverflow` path. 9084ef35b 2022-05 “GS:SW: Restore zequal for optimization”

### pcsx2-105 — Dedicated handler for the most frequent input shape
Lens: branching-fast-paths · Source: PCSX2 · Also: HarfBuzz
Principle: Measure which input format dominates, and give it a straight-line handler that decodes the whole record at once instead of going through per-field generic dispatch. Detect the shape once per batch header so the check is amortised.
Why it is faster: —
Applies elsewhere: a protobuf parser fast path for messages laid out in field order, an HTTP parser specialised for `GET` with no body, or a memcpy path for structs that need no endianness conversion.
Watch out: Compare the whole flag word with the common value once, instead of testing its bits one by one.
Seen in PCSX2: `GIFPath::SetTag` now recognises the register list `0x00040102` with `nreg == 3` (STQ, RGBA, XYZF2) as `TYPE_STQRGBAXYZF2`. `GSState::Transfer` sends such packets to `GIFPackedRegHandlerSTQRGBAXYZF2<prim>`, which builds each vertex with a few SSE loads and shuffles and calls `VertexKick` directly, instead of three per-register handler calls through member-function pointers. The software renderer got a matching shortcut: sprites with no frame or z test whose bounding box lies inside the scissor take a direct rectangle-fill path. 9aabcc170 2012-01 “GSdx: added a shortcut in GSState::Transfer for the most frequent vertex format I found (helps quite a lot)” · 19be60515 2012-02 “…added a sprite drawing shortcut” • Also seen in HarfBuzz (harfbuzz-086): cc868439ea 2026-11-18 Handled pair values that hold only a horizontal advance directly. The message reports 6.470 to 6.171 ms for English words against main, with 6.221 ms for release 15.1.0.

### pcsx2-106 — Memoise expensive derived maps by a packed key
Lens: laziness · Source: PCSX2 · Also: Flycast
Principle: If a costly structure is a pure function of a few small parameters, pack those parameters into one integer key and cache the result in a hash map. The key must cover every input that matters. A key that leaves one out forces worst-case assumptions or gives wrong hits.
Why it is faster: —
Applies elsewhere: caching compiled templates keyed by name and locale, glyph atlases keyed by (font, size, codepoint), or tile-to-page maps in a map renderer.
Watch out: —
Seen in PCSX2: `GSLocalMemory::GetPage2TileMap` rebuilt its page-to-tile list (a `map` of `hash_set`s) on every call. It is now cached in `m_p2tmap` under a hash of `TBP0|TBW|PSM|TW`, which made Dragon Quest 8 “fast again”. A later change widened the key to 34 bits of `TEX0` so that TH is included, which removed the hard-coded 1024-line scan. fd0245d36 2011-04 “GSdx: implemented the caching of the new page/tile map, dq8 should be fast again” · 5325f9b49 2011-12 “GSdx: Small optimizations here and there” • Also seen in Flycast (flycast-091): `GetProgramID()` returned an index into a fixed `pogram_table`, and every caller checked `program == -1` and compiled. `GetProgram()` now looks up `gl.shaders[rv]` (an `unordered_map`) and compiles inside the lookup. Uniforms are set for all shaders once per frame. Per draw, only `trilinear_alpha` is updated. gl4 replaced `std::map<int, gl4PipelineShader*>` plus `new` with an `unordered_map<u32, gl4PipelineShader>` that stores the shaders by value. 994d52e01 2019-04 “gl: put shaders in a map and set uniforms once for all before each frame” · 05df2f06e 2019-04 “imgui: use glcache, don't save/restore state”

### pcsx2-107 — Drop a cache that grows faster than it saves
Lens: memory-layout · Source: PCSX2
Principle: A cache keyed on something with high cardinality, such as arbitrary rectangles, keeps growing, and its memory and hashing cost can exceed the cost of just recomputing. Measure both. If recomputation is cheap, remove the cache and make the computation itself lean.
Why it is faster: —
Applies elsewhere: memoising on full request URLs that include query strings, caching per-user rendered fragments that are never reused, or HTTP caches that never get a hit.
Watch out: —
Seen in PCSX2: `GSOffset::GetPages` kept a `hash_map<uint64, list<uint32>*>` keyed on the rectangle and “was caching a ridiculous amount of data”. The cache was removed. The function now walks the rectangle, uses a bitset to deduplicate, and pushes pages straight into a pre-`reserve`d `vector`, which drops a second pass with `_BitScanForward`. 6f97ca35e 2011-12 “GSdx: GSOffset::GetPages was caching a ridiculous amount of data, it isn't that much slower without it.”

### pcsx2-108 — Caller-provided scratch buffers instead of per-call heap allocation
Lens: allocation · Source: PCSX2 · Also: Go
Principle: Once the real work is cheap, the allocator can become the hot spot in a short function that allocates on every call. Let the caller pass a buffer that lives in the object or on the stack, sized for the worst case, and fall back to allocating only when no buffer is given.
Why it is faster: —
Applies elsewhere: `Read(buf)` APIs in Go, `ArrayPool` or `stackalloc` in .NET, reusing a `StringBuilder`, or `char buf[256]` for short formatting on embedded targets.
Watch out: A small inlined outer function can create the record, so that it lands in the caller's stack frame.
Seen in PCSX2: VTune showed that the slowest part of the uncached `GetPages` was `new uint32[]`. `GetPages(rect, pages, bbox)` now writes into `m_tmp_pages[512+1]` in `GSRendererSW`, or into `m_temp` in the texture cache, and the matching `delete []` calls were removed. In zzogl, `FlushDecodeClut` similarly replaced a heap `vector<char>` with an `__aligned16` stack array. 651196f66 2012-01 “GSdx: vtune tells me GSOffset::GetPages is too slow without the cache and its slowest part is new uint32[], lets use pre-allocated buffers then.” · 2d38e8919 2011-01 “zzogl: align_16 array before sse2 instruction + minor stuff” • Also seen in Go (golang-158): cc4e6160a7 2021-02-11 Splits the function that receives a datagram in this way, so that the sender address can stay with the caller; the benchmark allocates 64 instead of 112 bytes per round in 2 instead of 3 blocks. The time does not change measurably. • d9349175ad 2021-05-26 Removes the next allocation on the sending side by passing the address as a plain structure instead of through an interface, at the price of duplicated code; 1 instead of 2 blocks and 12.38% less time.

### pcsx2-110 — Direct-indexed arrays for small key spaces
Lens: lookup-tables · Source: PCSX2 · Also: RE2
Principle: When a key has only a few bits, such as a shader-variant selector, a plain array indexed by the key beats a hash map. There is no hashing, no probing and no node allocation, and the lookup is a single load.
Why it is faster: —
Applies elsewhere: opcode tables in an interpreter, state × event tables in a protocol state machine, caches of pipeline objects keyed by a small bitfield.
Watch out: —
Seen in PCSX2: `GSDeviceOGL` replaced `hash_map<uint32, GLuint>` for vertex shaders, geometry shaders and samplers, and `hash_map<uint32, GSDepthStencilOGL*>` for depth-stencil states, with `GLuint m_vs[1<<5]`, `m_gs[1<<3]`, `m_ps_ss[1<<3]` and `m_om_dss[1<<6]`. ca1edbf2c 2013-06 “gsdx ogl: … replace various hash_map by basic array” • Also seen in RE2 (re2-064): a834dce 2017-02-17 Where keys are not dense, at least moves the compiler's suffix cache from an ordered to a hashed map, as nothing needs the order. • 58141dc 2020-04-05 Returns the fan-out histogram as a vector indexed by bucket rather than as a map. • 0c5616d 2022-03-30 Turns the parent lists of prefilter nodes, and the maps that held them, from ordered integer maps into vectors.

### pcsx2-112 — Send only the fields the consumer reads
Lens: concurrency · Source: PCSX2
Principle: Every byte you put in a cross-thread queue costs bandwidth and ring capacity, and a full ring stalls the producer. Define a compact message struct that holds only the fields the consumer actually uses, rather than copying the whole state block.
Why it is faster: —
Applies elsewhere: DTOs instead of whole ORM entities in a message queue, sending deltas instead of full game state over the network, worker `postMessage` payloads trimmed to what the worker needs.
Watch out: —
Seen in PCSX2: MTVU copied the whole `VIFregisters` block (about 400 bytes with padding) into the ring for every unpack. `WriteRegs`/`ReadRegs` now move a `VIFregistersMTVU` containing only cycle, mode, num, mask, itop and top, which saves “at least half of the ring buffer space”. da7324dbf 2012-02 “Not transferring unused vif registers to the MTVU thread can save at least half of the ring buffer space.”

### pcsx2-113 — Self-contained jobs, synchronised only on real hazards
Lens: concurrency · Source: PCSX2
Principle: If every job reads shared mutable state, workers have to stop at every boundary. Copy each job's inputs (parameters, vertices, a palette) into the job object so that workers can run behind the producer. Track which resources in-flight jobs touch, with per-page reference counts, and wait only when a new write overlaps something still being read or written.
Why it is faster: —
Applies elsewhere: immutable snapshots handed to background workers, render graphs that insert barriers only on resource conflicts, or databases using MVCC instead of locking everything.
Watch out: —
Seen in PCSX2: In the software renderer, `GSRendererSW::Draw` now `memcpy`s vertices and global data into a `shared_ptr<GSRasterizerData>` and queues it. `Sync()` happens only when the frame/z-buffer offset changes, a texture can't be updated, or invalidated pages are in use, so threads “must be synchronized lot less, 1/10th in average”. Each rasterizer had already been given its own copy of the per-draw globals (`memcpy(&m_global, param, …)`), which brought about 10% in MT mode. Later, `UsePages` refcounts texture and target pages with `_InterlockedIncrement16`, so `InvalidateVideoMem` syncs only if `m_fzb_pages[page] | m_tex_pages[page]`. f318e84ac 2011-12 “GSdx: Better multi-threading for the sw renderer.” · 257d57ba5 2011-02 “Tweaked the rasterizer to be about 10% faster in multi-threaded mode” · eaf06e8b1 2011-12 “GSdx: bit less idle time by refcouting used texture pages.”

### pcsx2-114 — Bin work to the workers whose region it touches
Lens: concurrency · Source: PCSX2
Principle: If work is split by spatial region but every job is broadcast to every worker, each worker spends time rejecting jobs that aren't its own. Compute the job's bounding box once on the producer side and enqueue it only to the workers whose regions intersect it.
Why it is faster: —
Applies elsewhere: tile binning in GPU and software rasterisers, routing events to the shard that owns the key range, or spatial partitioning in physics broadphase.
Watch out: Measured: 0.7-1.1x in total for 50,000 small jobs on 4 and 12 workers; workers gained 1.6-3.5x, but serial binning cost as much.
Seen in PCSX2: `GSRasterizerList::Queue` computes `bbox = data->bbox.rintersect(data->scissor)` and calls `r->Queue(data)` only if `r->IsOneOfMyScanlines(bbox.top, bbox.bottom)`. The old per-thread reject check at the top of `DrawTriangle` was removed. b86e3ebd1 2011-12 “GSdx: Polished the recent changes a bit. … everything needed is packed and copied for the worker threads”

### pcsx2-117 — Flush batched work only when someone needs the result
Lens: concurrency · Source: PCSX2
Principle: Batching amortises handoff cost, but a forced flush on every partial batch throws that away. Find the one event that actually requires the consumer to be up to date, such as a read-back, and flush only there.
Why it is faster: —
Applies elsewhere: flushing a write-behind cache only before a read of the same key, Nagle-style coalescing until a reply is expected, or `glFlush` only before a read-back.
Watch out: —
Seen in PCSX2: An earlier fix pushed every incomplete GS packet to the MTGS thread. `Gif_Unit::FlushToMTGS()` is now called only when `GS_BUSDIR` switches to GS→EE (a download), and it sends only completed primitives. The commit message: “doing it this way should be faster than flushing every incomplete gs packet”. c918df60d 2011-07 “newGif: do what r4829 did, except only flush the gs primitives to the mtgs when theres going to be a GS download (busdir=1).”

### pcsx2-118 — Have the blocker wake the waiter instead of polling
Lens: laziness · Source: PCSX2 · Also: memcached, CPython
Principle: A waiter that reschedules itself every few ticks to check a condition can spin through thousands of useless wake-ups, each with its own dispatch overhead. Stop rescheduling while the condition is false, and have whoever clears the condition wake the waiter directly.
Why it is faster: —
Applies elsewhere: promises or condition variables instead of `setInterval` polling, epoll instead of a non-blocking read loop, webhooks instead of polling a status API.
Watch out: —
Seen in PCSX2: When VIF1 is waiting on GIF path 3 (`vif1Regs.stat.VGW && gifPath[GIF_PATH_3].state != GIF_PATH_IDLE`), `vif1Interrupt` and `vifMFIFOInterrupt` no longer re-queue `CPU_INT(DMAC_VIF1, …)`. Instead, `gifInterrupt` fires `CPU_INT(DMAC_VIF1, 1)` when path 3 finishes. The loop had been running “over 1000 times”. Reported results: Outrun 2006 went from 43–46 to 45–47 fps and GTA:SA from 63–67 to 66–70. GIF likewise stops re-scheduling itself while path 3 is masked, so the recompiler exits less often. 489bce662 2012-05 “Path 3 games speed up. Stopping VIF looping when waiting for Path 3 to finish” · 098640b06 2012-05 “Path3: Stopped Path3 looping when MskPath3 is enabled” · 64447dd23 2012-06 “Path3 Masking: Optimization got missed during r5277 revert.” • Also seen in memcached (memcached-100): 7f09e20ba5 2009-01-27 `assoc_expand()` only signals `maintenance_cond`, and the expansion thread waits on it. • 57a9856a2f 2012-07-15 The rebalancer waits on `slab_rebalance_cond`, and `slabs_reassign` signals it, so "it should start moving a page instantly". 0d1f505c15 2014-04-14 the LRU crawler wakes the same way. • 2896cc6c49 2020-11-12 The idle-timeout thread uses `cond_timedwait` so shutdown doesn't wait out the full sleep. d63db64889 2021-08-09 the logger thread "would wake up once per second looking for watchers … Now sleeps on a condition". • Also seen in CPython (cpython-153): 3ec60183a4 2010-11-17 Removed a loop without waiting from the function that yields finished background tasks in order of completion. • ce50df41e3 2026-12-01 Threads that leave the interpreter while a pause of all threads is requested now notify the requesting thread; before, such pauses could take about 1 ms longer.

### pcsx2-120 — Bind context-global resources once
Lens: gpu-rendering · Source: PCSX2
Principle: Some bindings belong to the context rather than to the object you are drawing with. Binding them again on every draw is wasted work. Bind them once at setup and drop the per-draw parameter.
Why it is faster: —
Applies elsewhere: binding a UBO to a fixed binding index once in WebGL2, setting static descriptor sets once in Vulkan, configuring a peripheral's clock once instead of before each transfer.
Watch out: —
Seen in PCSX2: In `GSDeviceOGL`, `glBindBufferBase(GL_UNIFORM_BUFFER, …)` for the merge and interlace constant buffers moved into `Create()`. `VSSetShader`/`PSSetShader`/`StretchRect` lost their per-call constant-buffer argument and the rebind logic with it: “constant buffer are attached to contexts not programs. So do it only once!” 4029cc519 2011-12 “gsdx-ogl: LINUX-ONLY * constant buffer are attached to contexts not programs. So do it only once!”

### pcsx2-124 — Index shared vertices instead of duplicating them
Lens: gpu-rendering · Source: PCSX2 · Also: DuckStation
Principle: Expanding strips and fans into independent triangles copies each shared vertex up to three times. Store every vertex once and emit 32-bit indices instead. That cuts copying and conversion work, and the buffer can be trimmed of unused trailing vertices.
Why it is faster: —
Applies elsewhere: indexed meshes in any 3D engine, string interning and dictionary encoding in columnar formats, and deduplicated tile references in sprite sheets.
Watch out: —
Seen in PCSX2: GSdx's `GSState` gained `m_vertex` (head/tail/stride) and `m_index` buffers. For `GS_TRIANGLESTRIP`, `VertexKick` now writes `buff[0..2] = head+0..2` and advances `head` by one instead of copying three vertices. The buffers grow by 1.5× with a −100 slack, so that skipped vertices never trigger growth inside the hot `VertexKick`. f68f007f0 2012-01 “GSdx: the promised index buffer update, needed a lot of changes” • Also seen in DuckStation (duckstation-168): `GPU_HW` moved from `AddVertex` into a mapped vertex buffer to `MapGPUBuffer(required_vertices, required_indices)`, which maps both the vertex and index stream buffers (`m_batch_index_ptr`, with space capped at `u16` max). Draws are indexed. 250fb5683 2024-03 “GPU/HW: Switch to indexed draws”

### pcsx2-125 — One large read instead of a read and seek per record
Lens: io · Source: PCSX2 · Also: NATS
Principle: Reading a small header and then seeking past each fixed-size record costs one system call per record. Read big chunks, such as 1 MB, and walk the records inside memory, carrying the offset over to the next chunk.
Why it is faster: —
Applies elsewhere: scanning fixed-width logs, building an index over a tar-like archive, or parsing records from flash on an MCU in page-sized reads.
Watch out: —
Seen in PCSX2: `BlockdumpFileReader::Open` built its sector table with a `Read(4)` followed by `SeekI(m_blocksize)` for every block. It now reads 1 MB at a time and pulls each `u32` out at `off += 4 + m_blocksize`, carrying `off -= has` into the next chunk. 187175073 2012-12 “Attempt at making blockdump loading faster, may go either way.” • Also seen in NATS (nats-148): e8f465eaf3 2020-05-19 "Filestore read perf": `bufio` plus `io.CopyN(ioutil.Discard)` replaced by `ReadFile` of the block and an index walk; default block size cut from 512 MB to 128 MB. • b358773ddf 2021-02-06 `rebuildState` stops looping `ReadAt(hdr)` per record, reads the block once, verifies checksums in memory and truncates at the first bad record. • b3753aba1b 2021-06-22 `loadBlock()` stats the file and allocates exactly once. • 960c45df81 2021-07-06 `loadBlock(buf)` reuses the caller's buffer when capacity suffices and uses `io.ReadFull`; `streamSnapshot` reuses one buffer across all blocks.

### pcsx2-130 — Reserve address space up front, commit pages on first touch
Lens: memory-layout · Source: PCSX2 · Also: Filament
Principle: Reserve one large contiguous virtual range at a fixed address up front, but give it physical memory only for the blocks that are actually touched. A page-fault handler commits each block on demand. Code then gets stable addresses it can embed as constants, without paying memory for unused capacity.
Why it is faster: —
Applies elsewhere: JVM and V8 heaps that reserve and commit lazily, sparse arrays backed by `mmap(PROT_NONE)` plus `mprotect`, growable arenas in game engines.
Watch out: Keep a bitmap of committed blocks. Commit in large blocks, or leave it to the system's own demand paging instead of a fault handler.
Seen in PCSX2: The newHostVM branch added `VirtualMemoryReserve` (Reserve/Commit/Reset) and `BaseVmReserveListener`, whose `OnPageFaultEvent` calls `CommitBlocks` for the faulting block. EE, IOP and VU memory and the recompiler caches map at fixed host addresses. Moving the VIF recompilers to `RecompiledCodeReserve` “saves another 4-8mb of memory, depending on game”. be1a59046 2010-11 “newHostVM: … Applied host virtual memory mapping to the EE/IOP/VU main and on-chip memory banks.” · 63b254c8b 2010-11 “newHostVM: Applied the new RecompiledCodeReserve to the VIF recompilers (saves another 4-8mb of memory…)” • Also seen in Filament (filament-053): fd9ec7ff9 2026-10-30 Pool allocators keep a high-water mark and a free list, and no longer thread the whole list upfront; private dirty memory falls by 8,140 kB. • 9dcf533b1 2026-10-30 The command buffer alternates between two lazily faulted banks; resident size falls from 6,212 to 276 kB. • Also seen in PCSX2 (pcsx2-081): `SpatialArrayReserve` builds on the new `BaseVirtualMemoryReserve`. Its `DoCommitAndProtect` is called from `OnPageFaultEvent`, it tracks committed blocks in a bit array, and `TryResize` can grow or shrink the reservation. It was introduced for "recompiler lookup tables (large portions of these tables are never used by many games)". Applying it to the R5900 recompiler "reduces the recompiler's lookup tables from ~40mb to a mere 1-3mb." dc7f00d05 2010-11 “newHostVM: * Preliminary implementation for the SpatialArrayReserve class…” · d6de2e394 2010-11 “newHostVM: Made use of the new SpatialArrayReserve for the EE/R5900 recompiler…” • Also seen in PCSX2 (pcsx2-173): `RecompiledCodeReserve` sizes grew: R5900 to 16 MB, R3000A to 8 MB, microVU to 16 MB, VIF to 8 MB. Code memory is now handled in big blocks, so lazy commit faults are rarer. `SpatialArrayReserve`, a SIGSEGV-driven block allocator for the EE block array, was removed in favour of kernel lazy allocation. a4a0b42f8 2015-11 “recompilers: handle the memory by big block (instead of 4KB)” · 7565bcc78 2015-11 “ee: drop SpatialArrayReserve allocator”

### pcsx2-131 — Replace a counting loop with arithmetic
Lens: algorithms · Source: PCSX2
Principle: A loop that just decrements a counter once per fixed-size chunk can be replaced by one division. Keep the loop only for the irregular case that isn't fully understood yet, and log when it runs.
Why it is faster: —
Applies elsewhere: computing how many pages a byte range spans instead of iterating, or computing elapsed periods in a scheduler with `(now - start) / period`.
Watch out: —
Seen in PCSX2: For partial non-fill VIF unpacks, `nVifUnpack` used to loop with `--vifRegs.num` per vector. It now does `vifRegs.num -= (size / vSize)`. The fill case still loops, but also computes a guessed value and prints it for checking. The commit message notes that Guitar Hero sends big partial chunks. 44a1d17c9 2011-04 “Small optimization for partial unpacks, won't make a noticable difference, but every little helps :P”

### pcsx2-132 — Drop checks that rarely pay off
Lens: laziness · Source: PCSX2
Principle: A "compare before copy" or a full-data analysis only pays if it often lets you skip work. When the expected outcome is almost always "go ahead", the check is pure overhead, so remove it. Likewise, in generated code, emit loads and merges only for the parts a mask actually selects.
Why it is faster: —
Applies elsewhere: skipping an `If-None-Match` round-trip for content that always changes, not diffing before writing a file that is always new, avoiding a full-table min/max scan whose result is rarely used.
Watch out: —
Seen in PCSX2: `_vifCode_MPG` stopped calling `memcmp_mmx` on VU micro memory before copying (“likelyhood is that the program isnt there, thats why its copying it. Faster without”), and switched to `memcpy_aligned`, which measured 1 fps faster in Grandia 3. In the same commit, `VifUnpackSSE_Dynarec::SetMasks`/`doMaskWrite` recompute the row, column and write-protect masks so that `xmmRow` and the destination are loaded only when the mask uses them. Separately, GSdx removed `GSClut::GetAlphaMinMax32`'s per-palette alpha scan, since textures were almost never proven opaque that way. f19c0b7ca 2012-08 “VIF: Some optimizations for the VIF Rec, some small clean-up/optimizations for VIF itself.” · 21522e71b 2012-06 “GSDX: Skip checking each palette entry's expanded alpha when deciding whether a texture is fully opaque.”

### pcsx2-133 — Wider vectors and non-destructive SIMD encodings
Lens: simd · Source: PCSX2
Principle: Three-operand VEX encodings remove the register-copy moves that two-operand SSE needs. 256-bit integer vectors (AVX2) process twice the data per instruction. Unrolling so that several independent vectors are in flight helps keep the wider load and store units busy. Build per ISA level and dispatch at runtime.
Why it is faster: —
Applies elsewhere: multiversioned builds (`-march=haswell` plus a generic fallback), simdjson's runtime kernel selection, AVX2 paths in image codecs and in compression libraries such as zstd.
Watch out: —
Seen in PCSX2: The software renderer's JIT (`GSDrawScanlineCodeGenerator`) was converted to VEX encoding, which made it 3–5% faster. Later, `GSVector8i` and an AVX2 build (`_M_SSE = 0x501`) arrived. They upgraded `GSBlock` column read/write and expand routines, which were unrolled to four 256-bit rows per step, and added `GSDrawScanlineCodeGenerator.x86.avx2.cpp`, measured at about +10% when not EE-limited. ca7abd983 2011-02 “Mostly code cleanups, XBYAK 2.99, VEX conversion for the sw renderer (3-5% faster)” · 43c7235cc 2013-06 “GSdx: Added a vector class for AVX2 and upgraded a few functions to use it” · d20bd4f86 2013-06 “GSdx: The sw renderer now uses avx2, not much faster though, +10% maybe”

### pcsx2-137 — Prefer the platform memcpy over hand-rolled copy loops
Lens: compiler-build · Source: PCSX2
Principle: Modern C libraries and compilers pick the best copy strategy for the CPU they run on, and they inline copies of constant size. Old hand-tuned assembly copies fall behind on newer chips. Where the buffers can't overlap, use `memcpy` rather than `memmove`.
Why it is faster: —
Applies elsewhere: remove custom SSE copy loops from legacy C++ code. In JS use `TypedArray.set`, and in Java use `System.arraycopy`, instead of element-by-element loops.
Watch out: —
Seen in PCSX2: The `memcpy_fast`/`memcpy_const`/`memcpy_qwc` macros in `MemcpyFast.h` now map to plain `memcpy`, with the size multiplied by 16 for the quadword variants. The AMD-tuned routines were then removed from the core and the plugins. `BaseBlockArray` growth copies into freshly allocated memory, so it switched from `memmove` to `memcpy`. 9168c344b 2014-08 “Use generic memcpy from now on. Tests show generics are good enough now.” · 3f7cb991e 2014-08 “Remove some slow, redundant memcpy implementations” · 0f2f25845 2014-11 “core: use memcpy and reserve function”

### pcsx2-138 — Shrink records to the fields actually consumed
Lens: memory-layout · Source: PCSX2 · Also: Mesa
Principle: Bandwidth scales with record size. When the receiver ignores some components, or treats them as constants, drop them from the wire format and supply them on the receiving side. Then check the alignment, so the struct really gets smaller.
Why it is faster: —
Applies elsewhere: leave constant fields out of JSON API payloads. Send 2D positions instead of 4D vectors to a WebGL shader. Pack sensor telemetry structs on embedded links.
Watch out: Fields that are always equal need to be passed only once, provided that producer and consumer are built together.
Seen in PCSX2: Full-screen copy quads (`StretchRect`, `SetupDATE`) sent `GSVertexPT1`, with a vec4 position whose z and w were always 0.5 and 1.0. A new 16-byte `GSVertexPxyT1` (vec2 position plus vec2 texcoord, explicitly 16-aligned so it doesn't pad to 32) halves the upload, and `convert.glsl` fills in z and w itself. 0d45e6d70 2014-04 “gsdx-ogl: avoid to send constant to the GPU” • Also seen in Mesa (mesa-171): 70be9afccb 2018-12-10 If a shader writes the same value to several outputs, the inputs of the next stage read only one. Over the affected i965 shaders of shader-db (Skylake) the message gives -2.59% instructions (3080 better, 8 worse) and -2.40% estimated cycles (2975 better, 477 worse); on radeonsi (Vega) VGPRs -2.40% and SGPRs +0.28%. • c66967b5cb 2023-04-06 Adds a common pass for all shader stages that removes unused values, passes constants on, merges duplicates, moves code between stages and packs the rest.

### pcsx2-141 — Keep state objects alive across calls so unchanged fields stay unchanged
Lens: laziness · Source: PCSX2
Principle: If you rebuild a state struct from scratch each call, stale or default fields make the dirty-check see changes that aren't real. Keep the struct as a member, update only the fields that are relevant, and preserve the rest (even inside a SIMD word, by blending lanes). Then "unchanged" really means unchanged, and fewer uploads happen.
Why it is faster: —
Applies elsewhere: mutate a retained render-state object rather than allocating a new one per frame. Keep memoized selector inputs stable in Redux. Avoid rewriting peripheral registers whose value is unchanged.
Watch out: —
Seen in PCSX2: `vs_cb` and `ps_cb` became members of `GSRendererOGL` rather than locals in `DrawPrims`, which cut UBO updates by about 10%. Later, the fog-colour write uses `fc.blend32<8>(ps_cb.FogColor_AREF)` so AREF in lane 3 is left alone, and `MskFix`/`MinMax` are written only in region-clamp modes. The same change was ported to the D3D renderer. 4d1241070 2015-08 “gsdx-ogl: latch constant buffer in rendering object” · 37f9bcf9c 2015-08 “gsdx-ogl: reduce state change” · 11bad7b07 2018-08 “GSdx-d3d: Reduce state change - port from GL.”

### pcsx2-142 — Cache decompressed chunks with a size-bounded LRU
Lens: io · Source: PCSX2 · Also: Tantivy, DuckStation
Principle: Random reads from a compressed archive keep paying the decompression cost again. Keep recently extracted chunks in memory, with the total size capped, and serve overlapping reads from them. Memory is traded for CPU and disk time.
Why it is faster: —
Applies elsewhere: block caches for zstd or gzip seekable archives. Tile caches for compressed map data. Decoded-image caches in browsers and mobile apps.
Watch out: Let sequential scans bypass the cache, which they would only flush, and release its lock while a block is being decoded.
Seen in PCSX2: `CompressedFileReader.cpp` gained a `ChunksCache`. It started as an array of 50 most-recent entries and became a `std::list` with a byte limit (`SetLimit`/`MatchLimit`, 200 MB by default). `CopyAvailable` serves the part of a read already covered by a cached extraction. 36fe83afc 2014-04 “Gzip ISO: add cache (50 chunks of 4M)” · 86a6fcddc 2014-04 “gzip-iso: Better cache, more cpu for quicker extract” • Also seen in Tantivy (tantivy-042): 9ab25d2575 2020-11-14 Replaced the cache of the document store reader by a least-recently-used cache of decompressed blocks. • Also seen in DuckStation (duckstation-263): `SoundEffectManager` keeps an `LRUCache<std::string, CachedEffectPtr>` of 32 decoded sample arrays and plays a `PlayingCachedEffect` instead of reopening a `WAVReader`. Reads happen asynchronously. `WAVReader` gained in-memory chunk parsing over a `std::span<const u8>`. a49447722 2025-12 “SoundEffectManager: Add caching and async reading” · c7c29d414 2025-12 “WAVReader: Add in-memory parsing” • Also seen in DuckStation (duckstation-089): A generic `LRUCache<K,V>` (a `std::map` plus a `last_access` counter) was added. The fullscreen UI's cover map now stores only paths, and the textures live in `s_texture_cache` with `SetMaxCapacity(128)`. The save-state selector builds `m_load_legend` and the other legends in `RefreshHotkeyLegend()` when it opens or settings change, instead of on every frame. e540ab703 2021-02 “Common: Add LRUCache class” · 47e26b1ad 2021-02 “FullscreenUI: Put cover images through the texture cache” · 78f9136fb 2021-02 “Save State UI: Cache legend strings”

### pcsx2-143 — Save decoder state at each visited span to resume sequential reads
Lens: io · Source: PCSX2
Principle: Seeking inside a stream-compressed file means decompressing again from the nearest index point. Store the decoder state at the end of every span you have already decoded. Later reads that continue from a visited span then pick up where they left off instead of restarting.
Why it is faster: —
Applies elsewhere: resumable parser checkpoints for large logs. Seekable video decoders that keep decoder state per GOP. Incremental CSV readers.
Watch out: —
Seen in PCSX2: `GzippedFileReader` replaced its single `Zstate m_zstate` with an array `Czstate* m_zstates` sized to `uncompressed_size / span + 2` (`InitZstates`). Most previously visited spans can now continue sequentially, at the cost of about one more index's worth of RAM. d28669761 2014-05 “gzip-iso: Speedup some cases by using more memory.”

### pcsx2-144 — Warm the OS cache with a throwaway async read
Lens: io · Source: PCSX2
Principle: Once you know which disk region comes next, issue an asynchronous read for it and discard the result. The OS pulls the data into its page cache in the background, so the later synchronous read doesn't wait on a seek.
Why it is faster: —
Applies elsewhere: `posix_fadvise(WILLNEED)` or `readahead()` before scanning a file. Prefetching the next media segment. Database read-ahead of the next pages.
Watch out: —
Seen in PCSX2: On Win32, after each extract, `GzippedFileReader::AsyncPrefetchChunk` opens the file with `FILE_FLAG_OVERLAPPED | FILE_FLAG_SEQUENTIAL_SCAN` and issues an overlapped `ReadFile` of the next `READ_CHUNK_SIZE` into a dummy buffer. `AsyncPrefetchCancel` cancels it before the next real read. This often hides seek time on fragmented files. 6b4878470 2015-02 “gzip iso: reduce seek time on fragmented files by OS prefetch on win32”

### pcsx2-145 — Reset and reuse codec state instead of rebuilding it
Lens: allocation · Source: PCSX2 · Also: Pebble, LZ4, Velox, Git
Principle: Setting up and tearing down a decompressor allocates its windows and tables each time. Keep one instance and call its reset function between independent blocks.
Why it is faster: —
Applies elsewhere: reuse `zlib.Inflater` with `reset()` in Java. Pool `gzip.Reader` in Go with `Reset`. Reuse ZSTD_DCtx in servers.
Watch out: —
Seen in PCSX2: `CsoFileReader::ReadFromFrame` used to call `inflateInit2` and `inflateEnd` on a stack `z_stream` for every frame. Now a member `m_z_stream` is initialised once in `Open` and `inflateReset` runs after each frame. 49cfc3424 2015-04 “Keep around z_stream between decompression passes.” • Also seen in Pebble (pebble-077): 18864becbf 2025-04-07 `zstdCompressor{ctx zstd.Ctx}` in a `sync.Pool`, a `Close()` on compressors, and buffers pre-sized to `MaxVarintLen64+CompressBound`. • abc4ac2150 2025-04-11 Avoids compressing twice with the noop compressor. • a4f8e7e104 2025-06-02 One `TempBuffer` pool replaces separate compressed and uncompressed pools. `4b9290a541` (2025-07-29) puts the trailer in the same buffer, so one `Write` call is enough. • 0c92743053 2025-08-08 `DecompressedLen` and `DecompressInto` share one decompressor instead of two pool trips. • Also seen in LZ4 (lz4-019): 1e4dce4d70 2023-12-30 Shares the thread pools between files: many files of 5 MB at level 1 with 6 threads go from 3 s to 2.8 s. • 52c8260a8b 2026-12-11 Decompression keeps its threads, checksum state and 28 MB of buffers across files, created at the first large one. • Also seen in Velox (velox-132): 312efd9a7f 2026-12-15 The shared-dictionary encoding can be bound to the next payload; for map keys in small payloads making and freeing it had taken about 3 times the CPU of decoding. All checks of the constructor run again for each payload. • 64d7b5e008 2026-06-05 One part of the change to the delta decoder: child decoders are reset and not allocated again per page, which saves 3 allocations at each page border. • Also seen in Git (git-132): a155ab2bf4 2024-04-08 Keeps the compression stream while writing blocks of the change log. • ce1f213cc9 2024-04-08 Keeps the decompression stream while reading them. Walking through one million log entries fell from 23,028 to 302 allocations and from 163 MB to 88 KB allocated in total.

### pcsx2-146 — Keep the last file handle open and skip redundant seeks
Lens: io · Source: PCSX2 · Also: Csound
Principle: Opening a file, seeking and closing it again for every small access costs system calls and path resolution. Cache the most recently used handle. Reopen only when the target file or mode changes, and seek only when the current offset differs from the one you need.
Why it is faster: —
Applies elsewhere: file-descriptor caches in static file servers. A log appender that keeps its file open. SQLite-style pagers that keep the database file open.
Watch out: —
Seen in PCSX2: `FolderMemoryCard` gained a `FileAccessHelper m_lastAccessedFile` with `ReOpen()`, so consecutive page reads and writes to the same host file reuse one `wxFFile`. Each read and write now checks `file->Tell()` before calling `Seek`. Path building and per-file metadata writes then moved into `Open`, so they happen once per consecutive access instead of once per chunk. f73db1a57 2015-06 “FolderMemoryCard: Optimize file access by keeping a file open between consecutive reads/writes to the same file.” · 385bdfb86 2015-06 “FolderMemoryCard: Further optimize file access times.” • Also seen in Csound (csound-088): 52f2cad77a 2026-09-11 Kept the descriptor of the system random source when the opcode is initialised again, and closed it reliably at the end; before, each initialisation opened a new one.

### pcsx2-147 — Build a reverse index instead of walking chains on each lookup
Lens: algorithms · Source: PCSX2 · Also: HarfBuzz, Wasmtime, Bun, SPIRV-Tools
Principle: If finding the owner of a block means walking every file's cluster chain, each lookup costs O(total clusters). Build a map from block to owner (with parent and position) once at load time. Lookups then become a single map access.
Why it is faster: —
Applies elsewhere: an inode-to-path cache in filesystem tools. Reverse maps from page to object in allocators. Child-to-parent maps in tree UIs.
Watch out: Measured: for a single lookup, building the index cost more than walking the chains (0.4x). For a few questions, prefix sums of the run counts with a binary search answer them without unpacking the runs. If the table keeps changing, update the reverse set in the one function that inserts; with removals it needs counts. Build the reverse map at the first removal, because many runs never remove anything.
Seen in PCSX2: `FolderMemoryCard::AddFileEntryToMetadataQuickAccess` walks each file's FAT chain once and fills `m_fileMetadataQuickAccess[cluster]` with the entry, its parent and its consecutive cluster index. Reads and writes look a cluster up directly. The old per-access traversal loop is no longer used. 80feb1087 2015-06 “FolderMemoryCard: Add a helper structure to quickly access a file entry from a file data FAT cluster.” • Also seen in HarfBuzz (harfbuzz-027): a4d98b63ea 2022-05-16 Collected the map from glyph to string id for subsetting. The three rows in the message show 10% to 13% less time on a large font. • 8f1a4e0634 2026-11-16 Built the table on first use for glyph names. The message gives 321 to 168 million instructions and 77 to 38 million cycles for a run over 1,500 lines of text. • b9a176e268 2021-08-29 Replaced a quadratic search by a map when writing a character map, 7 s to 0.7 s for 22,000 characters according to the message. • Also seen in Wasmtime (wasmtime-028): 79fc5540c1 2026-11-19 The question whether a global, memory or table is exported used to go through all exports. The export table now also keeps one set per kind, filled on insertion and rebuilt when a stored module is loaded. • 9d199bc050 2026-10-07 An analysis of components resolves the arguments of all instances once, in order, instead of following chains of re-exports again for each question. The subject line calls the old lookups accidentally quadratic. • Also seen in Bun (bun-010): 24ae0c91cd 2026-12-17 finding the modules to reload after a mock indexes the registry once per pass. In a project of 4,000 modules the message gives 8,428 to 1,868 ms for a mock 50 levels deep and 1,009 to 983 ms for 1 level; with no importer at all one step got slower, 0.54 to 0.70 ms. • 5431749208 2026-04-14 a new option runs only tests that can reach a changed file; it builds the same kind of reversed graph once and searches from all changed files together. • Also seen in SPIRV-Tools (spirv-005): 0e9f2f948a 2018-02-12 Added a map from each id to its name instructions, used when an instruction is removed. In the author's test, compile time for 50 shaders fell from 1 min 57 s to 55 s (Linux, release build).

### pcsx2-148 — Flush only data that actually changed
Lens: io · Source: PCSX2 · Also: esbuild
Principle: Snapshot each page before its first write. At flush time, compare the snapshot with the current page and drop pages whose contents match, then write out only the real changes. This cuts I/O and leaves file timestamps alone.
Why it is faster: —
Applies elsewhere: dirty-page diffing in editors' autosave. Skip rewriting config files whose content is unchanged, as build systems do to keep mtimes stable. Flash wear-levelling layers that skip identical writes.
Watch out: A hash per output can replace the snapshot, but check that the file on disk is still in place.
Seen in PCSX2: `FolderMemoryCard` copies a page into `m_oldDataCache` on its first write. `RemoveUnchangedDataFromCache` compares old and new pages (`memcmp` over `PageSize`) for files whose metadata is unchanged, and erases matching pages from `m_cache` before the flush. 6bd578ccb 2015-07 “FolderMemoryCard: Reduce unnecessary file I/O by only flushing files that have actually changed” • Also seen in esbuild (esbuild-066): 3153032c7d 2023-01-13 Rebuilds skip writing files that have not changed since last time, and delete outputs that are no longer produced. • c6cd557f8e 2023-08-06 Output files expose a hash, and the build context retains hashes for comparison between builds.

### pcsx2-150 — Don't run a cheap pre-pass under an expensive exact pass
Lens: gpu-rendering · Source: PCSX2
Principle: When an exact method already handles a case, a coarse pre-filter in front of it only adds work. Choose one path per case, not both.
Why it is faster: —
Applies elsewhere: skip a bloom-filter probe when the exact hash set is already in L1. Don't run a regex pre-scan before a full parser that rejects the same inputs.
Watch out: —
Seen in PCSX2: Destination-alpha testing (DATE) in `GSRendererOGL::DrawPrims` used the stencil method and the image-load-store shader method together. The stencil setup now runs only `if (dev->HasStencil() && !advance_DATE)`, and the shader method runs otherwise. bd6ea17bd 2015-04 “gsdx-ogl: speed improvement for DATE”

### pcsx2-151 — Check a precondition that unlocks a single-pass path
Lens: algorithms · Source: PCSX2
Principle: Multi-pass algorithms often exist only to handle overlap or dependencies between items. Test cheaply whether the batch has any. When it doesn't, use the single-pass version. Cap the cost of the test so that large batches fall back to the conservative path.
Why it is faster: —
Applies elsewhere: use `memcpy` instead of `memmove` when ranges are disjoint. Apply a batch of DB updates in parallel when their keys don't collide. Run lock-free when the transaction footprints don't intersect.
Watch out: —
Seen in PCSX2: `GSRendererOGL::PrimitiveOverlap()` checks whether sprites intersect. With no overlap, the shader can read the render target directly behind a texture barrier (SotC at 6× went from 30 to 40 fps), and accurate DATE later became one pass (`DATE_one`: clear stencil to 1, test in the shader). The overlap check is skipped for draws of more than 256 vertices, because the pairwise test got too slow in Virtua Fighter. c207632e4 2015-04 “gsdx-ogl: improve date performance for GL45” · e776118de 2016-05 “gsdx-ogl: implement previous DATE optimization in a single shader pass” · c6ff7531f 2015-08 “gsdx-ogl: performance boost on virtuafighter”

### pcsx2-154 — Use value-range analysis to narrow the slow path
Lens: algorithms · Source: PCSX2
Principle: A slow exact path is often needed only when values can leave a safe range. Compute the actual min and max of the inputs, which can be lazy and cached, and take the slow path only when the range proves it is needed.
Why it is faster: —
Applies elsewhere: skip overflow-checked arithmetic when bounds analysis shows it is safe. Choose int16 storage when column stats fit. Skip clamping in image filters when the input range is known.
Watch out: —
Seen in PCSX2: In `ACC_BLEND_FULL` mode, the renderer used to switch to software blending for nearly every non-trivial blend. It now calls `GetAlphaMinMax()` when needed and requires software blending only if `m_vt.m_alpha.max > 128` (or `FIX > 128`), because only then can the coefficient exceed 1. The commit reports a massive speed-up at that accuracy level. 9f92f6319 2015-08 “gsdx-ogl: Use GetAlphaMinMax to limit the scope of FULL accurate blending”

### pcsx2-158 — Copy only payload bytes, not the source stride
Lens: memory-layout · Source: PCSX2
Principle: When the source rows are wider than the region you need, a single bulk copy of rows × pitch moves padding too. Copy row by row, taking only `width × bpp` bytes into a tightly packed destination. Fewer bytes move, and the staging buffer is smaller.
Why it is faster: —
Applies elsewhere: crop images before upload. Pack sub-rectangles of a canvas into a WebGL texture. Repack strided NumPy views before sending them over the network.
Watch out: —
Seen in PCSX2: `GSTextureOGL::Update` used to copy `pitch*height` into the PBO and set `GL_UNPACK_ROW_LENGTH`. It now loops over rows copying `row_byte = width << m_int_shift`, which shrinks the PBO footprint and drops the row-length state. f37f3cb3c 2015-05 “gsdx-ogl: improve texture uploading”

### pcsx2-160 — Move work from a stage that needs a barrier into one that doesn't
Lens: gpu-rendering · Source: PCSX2
Principle: If an exact result in a fixed-function stage needs the full feedback path (read back, then barrier), compute the hard part earlier, where it is cheap and exact, and leave the fixed unit only a simple operation it does exactly. To handle overflow, accumulate in a wider format and apply the wrap in one post-pass.
Why it is faster: —
Applies elsewhere: premultiply alpha in the shader so blending is plain addition. Accumulate in float, then quantise once. Do aggregation in SQL instead of row-by-row in client code.
Watch out: —
Seen in PCSX2: For the `Cs*As + Cd` and `Cs*Af + Cd` blends, `PS_BLEND_ACCU` does the multiply in the fragment shader and the blend unit only adds, so accurate blending needs no costly barrier. The fast accurate colclip then accumulates into a half-float target and wraps it in a final pass over the bounding box. Half-float gave about 12 fps more at 4×. ae8df002a 2015-07 “gsdx-ogl: optimize Cs * As + Cd and Cs * Af + Cd blending” · e026f1bac 2015-07 “gsdx-ogl: implement a fast accurate colclip algo”

### pcsx2-162 — Ask the driver for less validation and more threading
Lens: platform · Source: PCSX2
Principle: Graphics drivers spend CPU time on error checks and on serial command processing. Where the API allows, request a no-error context and enable the driver's threaded mode, so command submission overlaps with your own work.
Why it is faster: —
Applies elsewhere: disable debug layers in release Vulkan builds. Set `preserveDrawingBuffer: false` in WebGL. Enable the driver's multi-threaded mode on NVIDIA.
Watch out: —
Seen in PCSX2: The WGL context creation adds `GL_CONTEXT_FLAG_NO_ERROR_BIT_KHR`. On Linux, `GSopen` sets `__GL_THREADED_OPTIMIZATIONS=1` by default (option `enable_nvidia_multi_thread`), and texture storage is turned on with that driver mode. 77f911330 2015-12 “gsdx-gl: use CONTEXT_FLAG_NO_ERROR_BIT_KHR to reduce driver overheard” · 8a7384953 2015-05 “gsdx-ogl: enable multithread driver by default for nvidia”

### pcsx2-163 — Declare only the bindings each program uses
Lens: gpu-rendering · Source: PCSX2
Principle: Some drivers revalidate every active binding when any one of them changes. Declaring all uniform blocks and images in a shared header makes every program pay for all of them. Declare each binding only in the shaders that read it.
Why it is faster: —
Applies elsewhere: smaller descriptor sets per pipeline in Vulkan. Fewer bound uniform blocks in WebGL2 programs. Narrow dependency injection scopes.
Watch out: —
Seen in PCSX2: The cb10, cb11 and cb14 blocks moved out of `common_header.glsl` into `merge.glsl`, `interlace.glsl` and `fxaa.fx`, and unused `cb22` was commented out. The commit notes that Nouveau validates all constant buffers when one is updated. 2b00447a4 2016-06 “glsl: optimize the number of active constant buffer”

### pcsx2-164 — Emit one strip instead of separate primitives
Lens: gpu-rendering · Source: PCSX2
Principle: A quad emitted as two separate triangles writes 6 vertices and ends two primitives. As one triangle strip it writes 4 vertices and ends one. Geometry amplification costs per emitted vertex, so fewer vertices means less work.
Why it is faster: —
Applies elsewhere: sprite batchers that use strips or indexed quads. Instanced quads in particle systems.
Watch out: —
Seen in PCSX2: `tfx_vgs.glsl` changed from `max_vertices = 6` with two `EndPrimitive` calls to `max_vertices = 4` with one strip (lt, lb, rt, rb) for sprites and lines. c5d35d434 2017-07 “glsl: reduce geometry shader complexity”

### pcsx2-171 — Tune work-unit granularity for parallel workers
Lens: concurrency · Source: PCSX2
Principle: Small work units balance load well but add per-unit sync overhead. Large units cut overhead but leave cores idle waiting for stragglers. Size the units from the thread count (or expose the size as a setting) and turn parallelism on by default.
Why it is faster: —
Applies elsewhere: `chunksize` in Python `multiprocessing.map`. OpenMP `schedule(dynamic, N)`. Tile sizes in parallel image filters.
Watch out: —
Seen in PCSX2: `GSRasterizer` replaced `#define THREAD_HEIGHT 4` with `m_thread_height` from `extrathreads_height` (log2 rows per band, 1–8, default 4). The commit notes that small values add overhead and large ones add wait latency. Extra software-rendering threads now default to 2. e642bbc42 2016-07 “gsdx sw: add extrathreads_height to control the quantity of pixels processed by a thread” · 0c4b25bce 2015-12 “gsdx: defaulting extra rendering threads to 2”

### pcsx2-174 — End chains with a sentinel instead of storing their length
Lens: algorithms · Source: PCSX2
Principle: If lookups almost always hit, storing and checking a length on every probe is wasted work. Terminate each chain with a sentinel record (for example a null code pointer). The hot find loop then needs only its key compare and the sentinel test, and the rare insert walks the chain to count.
Why it is faster: —
Applies elsewhere: NUL-terminated strings. Sentinel nodes in linked lists. Open-addressing tables with empty-slot markers.
Watch out: —
Seen in PCSX2: The VIF unpack `HashBucket` replaced `SizeChain{Size, Chain}` with `std::array<nVifBlock*, hSize> m_bucket`, where each chain ends in a block whose `startPtr == 0`. `find` loops until it hits that sentinel, and `add` (the cold path) traverses to get the size. 10b3d429f 2016-12 “vif: new implementation of the hash bucket”

### pcsx2-175 — Pack lookup keys and cache derived values in the entry
Lens: memory-layout · Source: PCSX2
Principle: Shrink key fields to their real range so the key fits in fewer machine words. Use the freed space to store values computed from the key, so a hit doesn't recompute them.
Why it is faster: —
Applies elsewhere: cache a string's hash in its header. Store a precomputed bounding box with geometry. Pack flags into spare bits of an ID.
Watch out: Measured: scanning 256 entries 1.25-1.29x, 32 entries 0.73-1.01x, 4 entries 0.94x, packing included.
Seen in PCSX2: `nVifBlock` packed `cl` and `wl` from `u16` to `u8` and added a `u16 length`, the precomputed transfer length, that the dispatch code uses on a hit. Key comparison then became two integer compares (`key0`, `key1`). 1a3206243 2016-12 “vif: repack nVifBlock struct”

### pcsx2-176 — Use scalar compares for short early-exit searches
Lens: branching-fast-paths · Source: PCSX2
Principle: A SIMD compare, movemask and test sequence has latency and blocks compare/branch fusion. For a search that usually ends within one or two entries, plain integer compares on the key words are faster and easier to predict.
Why it is faster: —
Applies elsewhere: small linear lookups in interpreters' inline caches. Short key arrays in B-tree nodes. Tag checks in software caches.
Watch out: Measured: with hits moving unpredictably between the first two of 32 entries, vector compares ran 1.2x faster with AVX-512, 0.88x baseline.
Seen in PCSX2: `HashBucket::find` replaced `_mm_cmpeq_epi32` + `_mm_movemask_ps` with `if (chainpos->key0 == d.key0 && chainpos->key1 == d.key1)`. The commit message compares the generated assembly for both versions. 7a33cda12 2016-12 “vif: replace sse cmp code with standard cmp”

### pcsx2-178 — Inline small helpers so duplicate checks merge
Lens: branching-fast-paths · Source: PCSX2 · Also: CPython
Principle: A helper that returns a sentinel, followed by a caller that tests the sentinel, does the same check twice. Inlining it, or putting its logic straight into the caller, lets one branch decide the path. Don't search again after a miss you already handled.
Why it is faster: —
Applies elsewhere: mark hot accessors `inline`. Fold `Optional` unwrap chains into a single branch. Reuse the insertion point from a failed lookup, as `try_emplace` does.
Watch out: —
Seen in PCSX2: `dVifsetVUptr` returned NULL when a block would wrap, and the caller tested for it. Its body moved into `dVifUnpack`, so one bounds check picks dynarec or interpreter. Earlier, block compilation stopped re-searching the hash after a miss. The `LogicalOp*` emitter helpers were inlined as direct `xAND`/`xOR`/`xXOR` switches, and single-use renderer methods were marked `inline`. e4c2c53b1 2016-12 “vif: inline dVifsetVUptr function” · 3dc7dc0cd 2016-12 “vif: improve block compilation management” · 357046783 2015-11 “core: inline LogicalOp* functions” · 2fc244a3e 2016-05 “gsdx-ogl: inline function only call once” • Also seen in CPython (cpython-084): db0de9e7ca 2004-03-12 Put the body of the "next item" helper into the loop instruction; the message measured 15 % less loop overhead with an empty body.

### pcsx2-180 — Store scanned collections contiguously, not as node lists
Lens: memory-layout · Source: PCSX2 · Also: Valkey, .NET
Principle: Linked lists scatter their nodes across the heap, so each step of a scan risks a cache miss. A vector, or a list whose links are indices into one contiguous array, keeps the nodes together. Linear scans then run at memory bandwidth, and move-to-front stays cheap.
Why it is faster: —
Applies elsewhere: slot maps or arenas with index links in game engines. `Vec` instead of `LinkedList` in Rust. Array-backed LRU lists.
Watch out: Measured: a list linked by indices into one array gained only 1.17-1.24x once its order was shuffled.
Seen in PCSX2: `GSDirtyRectList` and `GSCodeBuffer::m_buffers` moved from `std::list` to `std::vector`. A new `GSFastList<T>` stores `Element{data, uint16 next_index, prev_index}` in one buffer, with `MoveFront(index)`. It replaced `std::list` in the hardware and software texture caches and in `GSDevice`. b431d172b 2017-08 “GSdx GSDirtyRect: std::vector instead of std::list, to speedup linear scan.” · 3300470a2 2017-05 “GSdx GSCodeBuffer: std::vector instead of std::list” · 676c7b89c 2017-08 “GSdx GSFastList: Introducing the custom container template class.” · a0aa585af 2017-08 “GSdx GSTextureCache: Using FastList instead of std::list.” · 965334350 2017-08 “GSdx GSTextureCacheSW: Ported erase iterator trick. Using FastList” • Also seen in PCSX2 (pcsx2-109): `GSLocalMemory::GetPage2TileMap` switched from `list<GSVector2i>[MAX_PAGES]` to `vector<GSVector2i>` and sorts each page's vector in place instead of sorting a temp vector and splicing it into a list. The same month, `GSOffset::GetPages` started returning a `vector<uint32>` instead of a `list<uint32>`. 5325f9b49 2011-12 “GSdx: Small optimizations here and there” · 6f97ca35e 2011-12 “GSdx: GSOffset::GetPages was caching a ridiculous amount of data…” • Also seen in Valkey (valkey-090): 3b25c4d6b8 2025-06-18 The SCAN family gathers keys in a vector. The message shows gains for SCAN from 5.6% at COUNT 4 to 54.5% at COUNT 512. • 729ca117cc 2025-05-26 Search results of GEORADIUS live in an array that starts on the stack and holds the points themselves. • b5eb793079 2024-10-07 Hash iterators moved from the heap to the caller's stack. • Also seen in .NET (dotnet-180): ac3c463fcb 2014-09-02 The mono collector keeps its memory blocks in an array. Following the links had taken much time in one benchmark. The message calls the change much faster and gives no number. • f3fce827bd 2019-10-23 Did the same for large objects, which also lets each scan job take its part without walking the whole list. In a stress test with about 600 MB of byte arrays the pauses for young objects fell from about 20 to about 7 ms with one thread and from 19 to under 5 ms in parallel. • fbad10c4d1 2014-12-27 Moved the list of pinned objects used for statistics to an array as well.

### pcsx2-181 — Memoize expensive derived bitmaps by their input key
Lens: caching · Source: PCSX2
Principle: When the same parameters keep producing the same derived structure (such as a coverage bitmap), compute it once per distinct key and keep it in a hash map. Align the result to a cache line so it is read in one fetch.
Why it is faster: —
Applies elsewhere: caching compiled regexes or query plans by their text. Glyph-coverage masks in font renderers. Permission bitsets per role.
Watch out: —
Seen in PCSX2: `GSTextureCache::SourceMap::GetPagesCoverage` looks up a 64-bit key (`TEX0.u64 & 0x3ffffffff`: base, width, format and size) in `m_pages_coverage`. On a miss it builds a 64-byte-aligned page bitmap. `Add` walks the set bits with `_BitScanForward`. The self time of `SourceMap::Add` fell from 5.39% to 0.23%. fa1377a8e 2016-04 “gsdx tc: reduce texture cache overhead”

### pcsx2-182 — Give proxy objects a lightweight constructor
Lens: allocation · Source: PCSX2
Principle: An object that only forwards to another one doesn't need the buffers a full instance allocates. A constructor flag that skips those allocations makes proxies nearly free.
Why it is faster: —
Applies elsewhere: view objects that borrow buffers (`string_view`, slices). Flyweight wrappers. Lazy ORM proxies that allocate nothing until a field is accessed.
Watch out: —
Seen in PCSX2: `GSTextureCache::Source` gained a `dummy_container` argument. Shared-texture sources skip the `m_clut` and `m_write.rect` `_aligned_malloc`s, the `m_valid` memset and the page-to-tile map. The commit says this makes them almost free in CPU terms. 49d175b67 2016-04 “gsdx tc: allow to create a dummy Source without tons of memory allocation”

### pcsx2-184 — Pick instruction sets at code-generation time, not build time
Lens: jit-interpreters · Source: PCSX2 · Also: Flycast
Principle: A binary built for the lowest common CPU leaves newer instructions unused. A run-time code generator can check CPUID and emit the better instruction sequence, so one portable build still gets most of the speed.
Why it is faster: —
Applies elsewhere: function multiversioning (`target_clones`). Runtime dispatch in BLAS libraries and simdjson. WASM SIMD feature detection with fallback.
Watch out: —
Seen in PCSX2: `GSDrawScanlineCodeGenerator` replaced `#if _M_SSE >= 0x401` blocks with `if (g_cpu.has(util::Cpu::tSSE41))`, so an SSE2 build still emits `pblendw`/`pmovzxbw` on SSE4.1 CPUs. Follow-ups did the same for AVX and for SetupPrim. 6b78b8f9c 2016-11 “gsdx sw JIT: dynamically select SSE41 at runtime even on SSE2 build (scanline)” • Also seen in Flycast (flycast-065): `rec_x64.cpp` creates an `Xbyak::util::Cpu cpu` and emits `vfmadd` when `cpu.has(tFMA)`, `haddps` when `tSSE3`, and AVX or AVX-512 forms for `ftrv`, with SSE sequences otherwise. A later commit disables the AVX path (`vfmadd231ps`, `vmulps`) again because of rounding differences. cd4e4cbdc 2019-01 “x64 dynarec: check if extension is supported by cpu” · eb37dacad 2019-01 “x64: disable the use of AVX instructions because of rounding issues” • Also seen in Flycast (flycast-135): `arm7_rec_x64.cpp` now checks `cpu.has(Cpu::tBMI1)` before emitting `andn`. Without BMI1 it emits `mov`/`not`/`and`. cb52d0b6e 2021-03 “x64: andn() needs BMI1 cpu feature”

### pcsx2-185 — Specialize generated prologues and prefer 32-bit operations
Lens: jit-interpreters · Source: PCSX2
Principle: Generated code knows its configuration, so it can skip saving, loading and restoring registers that this variant never uses. On x86-64, 32-bit operations zero-extend for free and encode shorter than 64-bit ones and sign-extending moves.
Why it is faster: —
Applies elsewhere: shader permutations that leave out unused bindings. Query-specialized code in database JITs. 32-bit indices in x64 hot loops.
Watch out: —
Seen in PCSX2: The x64 AVX scanline generator now saves, loads and restores r14 and r15 only `if (need_clut)` or `if (need_tex)`. Several `mov`/`and`/`shl`/`movsxd` sequences on 64-bit registers became `ebx`/`ebp`/`a1.cvt32()` forms. 141c9e9c8 2016-11 “gsdx sw x64: prefer faster 32 bits operation when possible”

### pcsx2-186 — Share one constant table across threads, allocated low in memory
Lens: memory-layout · Source: PCSX2 · Also: FFmpeg
Principle: Per-instance copies of constant tables waste cache, because every thread pulls in its own copy. A single shared table stays hot. If it lives in the low 2 GB, generated x64 code can use absolute 32-bit addresses instead of keeping a base pointer in a register.
Why it is faster: —
Applies elsewhere: shared read-only lookup tables in thread pools. `-mcmodel=small` placement for hot data. Constant pools in JITs.
Watch out: —
Seen in PCSX2: `GSScanlineConstantData` holds `m_test_*`, `m_shift_*` and `m_log2_coef_*` as POD arrays in one global `g_const`, allocated on the heap. The comment explains that static storage may be relocated above 2 GB, while a small heap allocation can land below it and allow absolute addressing. 3b5bc9c38 2016-11 “gsdx sw: create a constant buffer” • Also seen in FFmpeg (ffmpeg-194): 6c7a344b65 2023-09-21 Coefficient code tables of about 1.195 MiB had been duplicated in every frame thread; they are now shared across threads. • 1fee3a3dce 2023-09-20 Made the fixed tables static, "especially important for frame-threaded decoders ... because up until now each thread had an identical copy". • b43e946b71 2021-05-07 Hardcoded three small tables: the initialisation code (109 bytes) was larger than the 94 bytes of data it saved, and initialising at run time was a data race. • a89b9d155b 2022-10-22 Stopped initialising parts of a run-level table the encoders never read (it had also been initialised twice). • ad2b755d3f 2022-06-30 Stopped allocating a full duplicate decoder context per slice thread when the copies differed in exactly one field. • 2af5f55b2e 2022-10-22 Used a smaller descriptor for transform tables that have no factor list, saving 3*15*16 bytes of data. • c5cdec9731 2020-11-29 A crossover filter reduces memory use: "Split biquad coefficients from biquad state." • d131541445 2019-09-06 A projection filter reduces allocations "by reusing duplicated remaps" across planes. • ca0900bc6e 2020-11-30 With that layout the processing loop was then unrolled, "significantly faster for higher orders". • d61c4e731e 2006-10-11 Arithmetic-decoder state-transition tables made global instead of per-context copies; slightly faster. • 143d7f1443 2008-07-27 H.264 neighbour setup: the left-block index list is a pointer to one of four constant arrays rather than eight element writes. • e6e32bdc5f 2009-12-19 VP3 stops copying one motion vector into six slots per macroblock; about 2 s saved on a 10-minute 1080p clip.

### pcsx2-187 — Pass helper arguments in registers from generated code
Lens: jit-interpreters · Source: PCSX2
Principle: When generated code calls runtime helpers, a register calling convention avoids stack pushes and pops. A single emitter helper that places the arguments keeps the convention consistent at every call site.
Why it is faster: —
Applies elsewhere: `__fastcall`/`regparm` for hot callbacks. Trampolines in interpreters that pass arguments in registers.
Watch out: —
Seen in PCSX2: `xCALL` sites across iCOP0, iFPU, iR3000A, iR5900 and microVU became `xFastCall(func, arg1, arg2)`, for example `xFastCall(WriteCP0Status, g_cpuConstRegs[_Rt_].UL[0])` in place of a manual `xMOV(ecx, …)` followed by `xCALL`. e3d5eb5a4 2016-01 “core: convert xCALL to xFastCall”

### pcsx2-193 — Use a byte shuffle as a 16-entry lookup table
Lens: simd · Source: PCSX2 · Also: DuckStation, Highway, astc-encoder
Principle: When the table is small (16 entries or fewer) and the indices are 4 bits wide, keep the table in vector registers and use a byte shuffle (`pshufb`/`vpshufb`) as the lookup. One instruction does 16 or 32 lookups at once, where a gather or scalar loop needs a memory access per element.
Why it is faster: —
Applies elsewhere: hex encoding and decoding, popcount by nibble, base64 and UTF-8 validation, mapping 4-bit codes to colours in image decoders.
Watch out: Many shuffles index within 128-bit blocks, so repeat the table in every block of a wider vector. Tables of 32 or 64 bytes need chained shuffles; store each row xored with the row before, so that xor merges the parts.
Seen in PCSX2: `GSBlock::ReadAndExpandBlock4_32` used to expand 4-bit texels by gathering from a 64-bit palette (`gather64_8`). The new `LoadPalVecs` splits the 16 palette entries across four vectors, one byte plane each. `ReadClut4AndWrite` then does `p0.shuffle8(idx)` through `p3.shuffle8(idx)` and interleaves the results with `sw8`/`sw16`. 679cc7af3 2021-04 “GS: pshufb-based ReadAndExpandBlock4_32” • Also seen in DuckStation (duckstation-305): For 4-bit textures, `PixelVectors` now preloads `clut_lo`/`clut_hi` from `g_gpu_clut[0..15]`, and `LookupCLUT4Vector` uses `shuffle8` on both and interleaves the results. Without `srlv`, the index is moved to the top of the word by a multiply. 5–20% faster for 4-bit primitives. 5542670f4 2026-10 “GPU/SW: Use shuffle for 4-bit palette lookups” • Also seen in Highway (highway-019): 05230e7c36 2026-03-23 Adds an eight-entry lookup operation used by the fast math functions for piecewise coefficients. • c9e92f9318 2026-06-09 Extracts the seed byte by a byte shuffle rather than a variable shift. • 4ecb74a64b 2026-07-02 Limits the per-bucket multipliers to 16 entries so that they fit in registers and are selected by shuffles. • 680627387f 2026-09-23 For alphabets that fit in two vectors, the entropy decoder looks up frequencies with a two-register shuffle, and otherwise uses plain loads from a 1 KiB table; both replace gathers from a 16 KiB table. • Also seen in astc-encoder (astcenc-061): 550ac49108 2022-06-03 Replaces gathers from small tables by register lookups. ARM has them for several registers; on x86 the commit chains 16-byte shuffles over xored rows, and the message credits the idea to a public post. • f749b59f0b 2022-06-03 Uses the one-row form when the table has at most 16 entries. • c6b9e4501d 2026-11-08 On CPUs with 16 lanes and a native permute of 32-bit entries, uses it for tables of up to 64 floats. The message gives up to 7% less compression time on one server CPU.

### pcsx2-194 — Choose against hardware gather on CPUs where it is microcoded
Lens: simd · Source: PCSX2 · Also: astc-encoder
Principle: The same vector instruction can cost very different amounts on different microarchitectures. On some CPUs, gather is split into dozens of micro-ops and is slower than plain scalar loads. Detect the CPU at startup and pick the implementation through a function pointer, so the fast path is not a pessimisation elsewhere.
Why it is faster: —
Applies elsewhere: runtime dispatch in codecs and compression libraries (choosing kernels by CPUID), choosing among AVX-512 and AVX2 paths in database engines, JS engines turning off an optimisation on CPUs known to be slow at it.
Watch out: Measured: the scalar form ran at 0.56-0.92x on Zen 4. Byte indices that already lie in memory make the scalar form cheaper, since nothing must be extracted from a register.
Seen in PCSX2: `ReadAndExpandBlock8_32HSW` unswizzles to a stack block and then does `GSVector4i(pal[s[0]], pal[s[1]], ...)` in place of `VPGATHERDD`. The `GSLocalMemory` constructor uses `Xbyak::util::Cpu` to flag Haswell model IDs and all AMD Zen as `slowVPGATHERDD`, and installs the HSW variants in `m_psm[].rtxbP`. a6887715c 2021-04 “GS: Faster palette lookup for AVX2 platforms with slow VPGATHERDD” • Also seen in astc-encoder (astcenc-063): 546f9dddb4 2024-11-04 Adds a gather that takes byte indices from memory, and a build option to turn off hardware gathers. The message names AMD Zen and Intel CPUs before Skylake as those where they are much slower than the scalar form. The option is on by default.

### pcsx2-195 — Match vector code to each instruction's real cost
Lens: simd · Source: PCSX2
Principle: Some vector operations cost nothing extra and others are expensive on particular cores. Store a 128-bit constant once and broadcast-load it, since that is free on AVX2. Build a 256-bit register from two 128-bit loads rather than one load plus a cross-lane permute, which is very slow on early Zen. Fold mask-and-shift into the order that needs one constant, and drop the alignment special cases once unaligned loads cost the same as aligned ones.
Why it is faster: —
Applies elsewhere: image-processing and codec kernels tuned per core, JSON parsers avoiding cross-lane shuffles, and SIMD string search that drops its alignment prologue on modern CPUs.
Watch out: Measured on a Ryzen 9 (Zen 4): four half loads in place of two loads and two shuffles ran at 0.55x in the cache and at 0.94x from memory. The costs that favoured them belong to older processors: measure on yours.
Seen in PCSX2: `GSBlock`: `m_r16mask` shrank from a `GSVector8i` to a `GSVector4i`, used through `GSVector8i::broadcast128`. A new `LoadSW128` replaces `load; load; sw128` (`vperm2i128`) with two half loads. `Expand16to32` became `(c << 3) & rmask` with dedicated L/H variants. `WriteColumn32` lost its 32/16/8-byte alignment branches behind `FAST_UNALIGNED`. 1f6b2e629 2021-04 “GS: Use broadcast loads on AVX2” · cbf4a83b3 2021-04 “GS: Minor Zen optimizations” · 244a4da28 2021-04 “GS: ReadBlock16 performance improvements” · 4139da82b 2021-04 “GS: Remove special casing alignment on AVX+”

### pcsx2-196 — Vectorize short loops that decode fields one at a time
Lens: simd · Source: PCSX2
Principle: A loop that pulls 4-bit or 8-bit fields out of a word one by one, tests each one and stores it, can be done with a few vector instructions: mask, unpack nibbles, compare, movemask. Saturating vector add and subtract also replace per-channel clamps.
Why it is faster: —
Applies elsewhere: unpacking bit-packed column data in analytics engines, RGBA8888-to-RGB565 conversion, protocol header parsing with movemask-based flag detection.
Watch out: —
Seen in PCSX2: `Gif_Tag::analyzeTag` now loads the 64-bit REGS field, masks it to `nRegs` nibbles, and splits the nibbles with `_mm_unpacklo_epi8`. It sets `hasAD` through `_mm_movemask_epi8(_mm_cmpeq_epi8(...))`. `ipu_dither_sse2` dithers with `_mm_adds_epu8`/`_mm_subs_epu8` and packs to 16 bpp. d0039c292 2022-03 “Gif_Unit: Vectorize analyzeTag()” · c533a6576 2019-10 “pcsx2: Add IPU dither block SSE2 implementation”

### pcsx2-197 — Don't vectorize scalar work
Lens: simd · Source: PCSX2
Principle: Putting independent scalars in vector lanes, or in an array that gets indexed, adds insert, extract and spill traffic and blocks register allocation. Use named scalar locals and plain field writes when the operation touches one lane.
Why it is faster: —
Applies elsewhere: geometry code that keeps a vec4 only to update one coordinate, and small fixed arrays in hot functions that compilers keep in memory.
Watch out: —
Seen in PCSX2: In `GSRasterizer::DrawTriangle`, `GSVertexSW2 dv[3]` became `dv0`/`dv1`/`dv2`. `edge.p.insert32<0,1>(...)` became `edge.p.y = vertex[...].p.x`, and `edge.p.xxzw()` became `edge.p.y = edge.p.x`. 56bba522a 2022-05 “GS:SW: Unvectorize unneccessarily-vectorized things”

### pcsx2-198 — Pack several divisions into one vector divide
Lens: algorithms · Source: PCSX2
Principle: Division has long latency and low throughput. When two or three values each need dividing by their own divisor, put the numerators in one vector and the divisors in another, and divide once. You get all the quotients for the cost of a single divide.
Why it is faster: —
Applies elsewhere: perspective divide for several vertices at once, normalising several vectors, computing ratios in a batch of statistics.
Watch out: —
Seen in PCSX2: `GSVertexTrace` with accurate STQ used to do `stq0.xyww() / q.xxxx()` and `stq1.xyww() / q.zzzz()` separately. It now computes `st = stq0.xyxy(stq1) / stq0.wwww(stq1)` once and shuffles the halves back out. A `noopt()` asm barrier stops clang from undoing the change. 2e1d14713 2020-11 “GS: Faster accurate_stq calculations”

### pcsx2-199 — Compute addresses incrementally, not through cached offset tables
Lens: algorithms · Source: PCSX2
Principle: A cache of per-configuration lookup tables costs a hash lookup, pointer chasing and cache pollution on every use. If the address formula is cheap, compute it inline. Make the format a compile-time constant wherever it is known, and use a helper that computes the row base once and only adds the column term per element.
Why it is faster: —
Applies elsewhere: tiled or Morton-order texture addressing, strided tensor indexing that hoists row offsets, and image libraries that specialise on pixel format at compile time.
Watch out: —
Seen in PCSX2: `GSLocalMemory::GetOffset` returned a heap-cached `GSOffset*` holding `pixel.row`/`pixel.col` arrays. `GSOffset` is now a small value type built by `GSOffset::fromKnownPSM(bp, bw, PSM_PSMT8)`. Loops use `paMulti()`/`bnMulti()` helpers that step per X, and `readWriteHelper` recomputes the row only at line ends. 8eb50c351 2021-02 “GS: Switch to new non-cached GSOffset” · 39c7f11b9 2021-03 “GS: Pixel loop optimizations” · 59fd815c3 2021-03 “GS: Faster GSOffset::PAHelper”

### pcsx2-200 — Skip the zero taps in polyphase filters
Lens: algorithms · Source: PCSX2 · Also: speexdsp, r8brain-free-src
Principle: Half-band and interpolation filters have coefficients that are zero at every other tap, and upsampling buffers are half zeros. Loop only over the non-zero taps, store only the real samples, and select the phase by parity. That halves the multiply-adds.
Why it is faster: —
Applies elsewhere: audio resamplers, 2× image upscalers, and decimation stages in software-defined radio.
Watch out: Measured on a 39-tap half-band filter: 1.5x faster in a native build, but 1.8x slower than the full loop in a plain x86-64 build. The two sides are equal: add the two mirrored samples before the multiplication, which halves the multiplications again.
Seen in PCSX2: In the SPU2 `Reverb.cpp` downsampler, the tap loop now steps `i += 2` and adds the centre tap (19) separately. `ReverbUpsample(bool phase)` stores samples at half rate in `RevbUpBuf[R][pos >> 1]`. It uses only the centre tap on one phase and only the even coefficients on the other. 458f22d21 2021-02 “SPU2: Optimize reverb downsampling.” · 64c526ede 2021-02 “SPU2: Optimize reverb upsampling” • Also seen in speexdsp (speexdsp-057): bbce5d1ba0 2002-10-26 Rewrote the up-sampling filter to skip the inserted zeros and to produce four outputs per pass. • a629adae51 2006-11-28 Merged the synthesis of both bands into one routine with no full-rate intermediates; the message reports 2.5 kB saved in the encoder and in the decoder. • 3b09214446 2006-12-01 Stopped storing the zeros in the up-sampler input, about 800 bytes of stack. • Also seen in r8brain-free-src (r8brain-028): 2b6136143e 2019-03-02 The half-band downsampler skips the zero taps and adds mirrored samples before multiplying, with one function for each tap count. • 0beee4c0d0 2019-05-02 The upsampler copies the input to the even outputs and computes only the odd ones, from folded pairs.

### pcsx2-201 — Use a FIFO ring, not a scan for enabled slots
Lens: algorithms · Source: PCSX2
Principle: If entries complete in the order they were issued, keep them in a ring buffer with read and write positions and a count. Retiring work then means checking only the head and stopping at the first entry that is not ready. Scanning every slot for an `enable` flag and the oldest timestamp costs far more.
Why it is faster: —
Applies elsewhere: timer queues where every timer has the same duration, in-order retirement in CPU simulators, network send windows.
Watch out: —
Seen in PCSX2: The VU interpreter's `fmacPipe fmac[8]` and `ialu[8]`, which were scanned twice per flush to find a start position, became 4-entry rings with `fmacreadpos`/`fmacwritepos`/`fmaccount`. `_vuFMACflush` walks from the read position and returns at the first unfinished entry. The commit reports about 2× interpreter speed. 83143bd42 2021-09 “VU Int: Rewrote most of the FMAC/IALU handling, now with 2x performance”

### pcsx2-202 — Search a dense array of key-and-pointer pairs
Lens: memory-layout · Source: PCSX2
Principle: A linear search through a linked list of large nodes touches one cache line, and suffers a dependent miss, for each candidate. Keep a separate contiguous array of `{key, pointer}` pairs: eight fit in a 64-byte line, the hardware prefetcher streams them, and only the match is dereferenced. Compare the key as one 64-bit word instead of two 32-bit halves, and move hits on the slow list to the front.
Why it is faster: —
Applies elsewhere: small hash-bucket arrays in Swiss tables, inline caches in VMs, routing tables with packed prefixes.
Watch out: —
Seen in PCSX2: microVU `microBlockManager::search` walked `qBlockList` nodes and compared `pState.quick32[0..1]`. It now scans `std::vector<microBlockLinkRef> quickLookup` of `{microBlock*, u64 quick}`. The full-compare list moves the matched link to the head. ab295f0f1 2022-10 “x86/microVU: Add a reference list for quick block lookups” · bf95193d5 2022-10 “x86/microVU: Use 64-bit comparisons for quick lookup”

### pcsx2-204 — Don't switch contexts for slices too small to do useful work
Lens: jit-interpreters · Source: PCSX2 · Also: ares
Principle: Entering and leaving a component (a JIT, a coroutine, a worker) has a fixed cost. Record how much budget the next unit of work needs and skip the switch until that much has accumulated. When exact timing is not required, run in a minimum quantum, so a three-cycle slice does not pay the full entry cost.
Why it is faster: —
Applies elsewhere: batching small tasks in a work-stealing scheduler, Nagle-style coalescing, game loops that step physics only after a minimum timestep.
Watch out: —
Seen in PCSX2: microVU now writes `nextBlockCycles` at each block exit. `BaseVUmicroCPU::ExecuteBlock` returns early if `delta < nextBlockCycles`, and the EE JIT subtracts it before calling into VU0. `CalculateMinRunCycles` runs VU0 for at least 16 cycles, except inside interlocked COP2 blocks (`s_nBlockInterlocked`). d8dfe0a1e 2021-08 “VU: optimise entering VU JITs” · 6dc5087cb 2022-02 “VU: Run sync ahead on small blocks” • Also seen in ares (ares-039): `SH2::instruction()` ran one recompiled block per call. It now loops `do { block = recompiler.block(PC-4); block->execute(); } while(CCR <= recompiler.min_cycles);`, and the 32X sets `min_cycles = 46`. Later, writes to the uncached area zero the budget so that shared-memory communication is seen promptly. The final form loops `while(CCR < cyclesUntilSync)`, which unifies the interpreter and the recompiler. 3da4e2090 2021-07 “sh2: allow cores to set min recompiler block size” · 109ebc468 2021-07 “32x: use min block size of 46 for sh2 rec” · a4d03c263 2022-09 “sh2: break min_cycles loop on uncached writes” · cbfd7ed27 2022-09 “m32x: unify interpreter/recompiler sync timing” • Also seen in ares (ares-086): `PIF::mainHLE()` went from `step(1024)` to `step(10240*8)`. The commit says it "shouldn't matter much anyway". 1918c912c 2023-02 “n64: increase the HLE steps as it shouldn't matter much anyway”

### pcsx2-205 — Key compiled-code caches by the entry the code was compiled from
Lens: jit-interpreters · Source: PCSX2
Principle: If the cache is indexed by where execution resumes rather than where the compiled unit starts, a resumed run misses and recompiles code it already has. Keep the original start address and use it as the lookup key, then pick the block to resume from inside that program.
Why it is faster: —
Applies elsewhere: shader caches keyed by pipeline rather than by draw, template caches keyed by source file rather than by render call site.
Watch out: —
Seen in PCSX2: VU registers gained `start_pc`, set through `SetStartPC` when a microprogram is launched. `mVUsearchProg` indexes `mVU.prog.quick[]`/`prog[]` by `start_pc/8` and then sets `quick.block = cur->block[startPC/8]`, so a partial run reuses the cached program. 4595aae0d 2020-12 “mVU: Keep start PC, modify prog search to avoid recompilation Also fix some M-Bit stuff”

### pcsx2-206 — A minimal setjmp/longjmp that saves only callee-saved registers
Lens: platform · Source: PCSX2
Principle: The C library's `setjmp`/`longjmp` may save signal masks, shadow stacks or SEH state, and on some platforms it unwinds frames. When you only need a non-local exit from generated code, a few lines of assembly that store and restore the callee-saved registers, the stack pointer and the return address are much cheaper.
Why it is faster: —
Applies elsewhere: coroutine and fiber libraries, interpreters that use longjmp for exceptions, parser error recovery.
Watch out: —
Seen in PCSX2: New `common/FastJmp.asm` and `FastJmp.cpp` provide `fastjmp_set`/`fastjmp_jmp` for x86-32 and x86-64. The x86-32 version saves eip, ebx, esp, ebp, esi and edi. `iR5900-32.cpp` switched `m_SetJmp_StateCheck` from `jmp_buf`/`longjmp` to `fastjmp_buf`. 4594e0281 2021-09 “Common: Add Fastjmp” · 8e1470f63 2021-09 “iR5900: Use fastjmp instead of longjmp”

### pcsx2-207 — Semaphores with a userspace fast path
Lens: concurrency · Source: PCSX2 · Also: Abseil, Jolt Physics
Principle: Put an atomic counter in front of a kernel semaphore. Post increments it and makes a syscall only if a waiter is parked (the old value was negative). Wait decrements it and sleeps only if the count goes below zero. When nothing is contended, neither side enters the kernel, and acquire/release ordering is all that is needed.
Why it is faster: —
Applies elsewhere: futex-based mutexes, Go's runtime semaphores, lightweight semaphores in lock-free queue libraries.
Watch out: If the count never goes negative, waking only when it was zero is safe with a single waiter. When releasing n permits at once, post only min(n, sleepers) to the kernel semaphore in a single call.
Seen in PCSX2: `DarwinSemaphore` called `semaphore_signal`/`semaphore_wait` on every Post and Wait. Now `if (__atomic_fetch_add(&m_counter, 1, __ATOMIC_RELEASE) < 0) semaphore_signal(...)`. Later, `Threading::UserspaceSemaphore` wraps `KernelSemaphore` the same way and replaces it for MTGS `m_sem_Vsync`, `m_sem_OnRingReset` and MTVU `semaXGkick`. cf02893d2 2021-02 “macOS: faster semaphores” · faf750a54 2022-11 “GS: Use semaphores with a fast userspace path” • Also seen in Abseil (abseil-118): fa8c75182f 2019-11-13 Brings this rule, which the futex version already had, to the semaphore version. • ab3552a189 2019-10-15 Runs idle housekeeping only after a wake-up without a token, because after a real wake-up it is wasted work. • 77f87009a3 2019-12-06 Uses the value that a failed compare-and-swap returns, instead of loading it again. • Also seen in Jolt Physics (jolt-060): af77fa8e 2025-01-18 Replaced the mutex and condition variable on Linux and macOS by pthread semaphores and Grand Central Dispatch behind the atomic count. A release went from 30 us to 1 us per call, and the performance test ran 5-20% faster at higher thread counts, mainly on Linux.

### pcsx2-208 — Try the wait before releasing a lock to sleep
Lens: concurrency · Source: PCSX2
Principle: If a thread drops a lock, blocks, and takes the lock back, every wait wakes the lock's other waiters for nothing. Try a non-blocking acquire of the event first, and do the release, block and reacquire sequence only if it fails.
Why it is faster: —
Applies elsewhere: condition-variable loops that check the predicate before waiting, connection pools that try an idle connection before queueing.
Watch out: —
Seen in PCSX2: In `MTGS.cpp`, the XGKICK wait was `busy.PartialRelease(); semaXGkick.WaitWithoutYield(); busy.PartialAcquire();`. It is now guarded by `if (!vu1Thread.semaXGkick.TryWait())`. The commit says the GS thread was spending about 8% of its time waking the VU thread for nothing. 85f1acb7b 2021-03 “MTGS: Don't unlock mutex if you're just going to lock it again”

### pcsx2-211 — Pin the main pipeline threads to separate cores
Lens: concurrency · Source: PCSX2 · Also: Dolphin, Aeron, Seastar, H2O, HAProxy, DuckStation, mGBA, Mesa
Principle: A few long-running threads that hand data to each other run better when each one stays on its own physical core. They keep warm caches, avoid migration, and don't land on SMT siblings of each other. Choose the cores from the processor topology.
Why it is faster: —
Applies elsewhere: audio callback threads, DPDK and low-latency trading cores, game engines that pin render and game threads.
Watch out: Logical cores 2n and 2n+1 are often siblings on one physical core. Threads made later inherit the affinity of their maker: reset it for helpers. Skip the topology when threads are not pinned: then the placement does not hold. A protocol that is heavy on state can be kept to some of the threads. Use the fast cores first and keep threads that share data on one shared cache. On phones with fast and slow cores, use those that the system reserves for the program in front. On fixed hardware extra cores, caches and clock modes may have to be requested first. Check now and then where the main thread runs and move only the helpers, not a thread that belongs to the application.
Seen in PCSX2: `VMManager` gained `AffinityControlMode`, which orders the EE, VU and GS threads onto distinct processors using `cpuinfo` topology. Software-renderer worker threads in `GSRasterizer.cpp` are placed according to the same setting. 543fb282f 2021-10 “VMManager: Set affinities for threads” • Also seen in Dolphin (dolphin-096): With “Lock threads to cores” enabled, `EmuThread` pinned the video thread to affinity 2. On HyperThreaded CPUs that is the CPU thread's sibling. It now uses affinity 3 when `cpu_info.num_cores > 3` (“third, non-HT core”). 7c0e08b0e7 2010-12 “Forced the video thread to the third core when "Lock threads to cores" is enabled.” • Also seen in Aeron (aeron-105): cedda98fe3 2016-08-07 ThreadFactories for each media driver thread "to support programmatically pinning threads" (client `98b8759ad9`, 2016-07-26). • de85352a1b 2022-03-03 C driver per-agent CPU affinity via `sched_setaffinity` (`e7d1706b1f`, 2022-04-22, fixed pinning to CPU 0). • c2eaf7b11d 2024-04-26 Async executor uses `prestartAllCoreThreads()` so pool threads are created by the launcher, not by a pinned agent. • 267b92a0e2 2026-07-10 Agents started in reverse order so none shares affinity with the conductor (`7935ab199f`). `7ffe6a5c03` (2026-09-02) builds L3 and die tables from sysfs and warns on sets spanning them; `8acb17ae1b` uses die id; `d338cf4320` (2026-10-12) pinning and topology checks for Java driver, archive and cluster; `ead1be54d1` cgroup validation; `d6f0df0c25` async-agent affinity. • Also seen in Seastar (seastar-115): 8d5924a734 2014-10-12 Pins reactor threads to cores; 77f13169c0 splits NUMA resources (memory) per core. • 616e09e6b8 2026-06-14 The asymmetric io_uring backend pairs I/O-driving vCPUs with application cores by SMT sibling first, then same NUMA node, then remote. • 4ece3dd62e 2026-10-08 With `--thread-affinity 0`, skips hwloc, per-node I/O groups and per-node memory splits entirely. • Also seen in H2O (h2o-099): 463fa172aa 2019-03-25 `sched_setaffinity` from `cpu-list`. 71a3b71de9 2019-04-12 replaced it with a per-thread `thread_map` applied with `pthread_setaffinity_np`. • 4cc228f48c 2019-03-27 `num-quic-threads` limits the threads that process QUIC. • Also seen in HAProxy (haproxy-141): 149ab779cc 2019-01-26 Starts one thread per bound CPU by default. • 6c88e27cf4 2025-05-13 CPU clusters sorted by per-CPU capacity, evicting those below 80% of the previous; 158da59c34 groups by CCX. • b74336984d 2025-06-26 The default `cpu-policy` became `performance`; 8aef5bec1e and c524b181a2 later added per-CCX and per-thread affinity. • Also seen in DuckStation (duckstation-086): `EmulationThread.setExclusiveCores()` calls `Process.getExclusiveCores()` (API 24+) and passes the result to native `setThreadAffinity`, which builds a `cpu_set_t` and calls `sched_setaffinity(gettid(), ...)`. 35dc530b9 2021-01 “Android: Pin emu thread to exclusive cores where supported” • Also seen in mGBA (mgba-096): On New 3DS, threads are created on core 2 (`svcCreateThread(..., 0x18, 2)`), with a fallback to the default core. The CIA's `cia.rsf.in` gains `EnableL2Cache: true`. 3e9a1a399 2016-08 “3dS: Attempt to use Core 2 for threads”; 1fce32719 2016-01 “3DS: Enable L2 cache on n3DS” • Also seen in Mesa (mesa-175): 5957b0c162 2020-10-07 The OpenGL thread checks every 128 batches which L3 cache the application thread uses and moves the driver threads there. The message gives 33% as the best improvement on a Ryzen 3900X with four L3 caches. Later versions keep the policy in a shared place and use it on x86 processors with more than one L3 cache.

### pcsx2-213 — Ring-buffer heap for producer/consumer data that dies in FIFO order
Lens: allocation · Source: PCSX2
Principle: When one thread allocates per-job data and worker threads free it in roughly the order it was made, a bump-pointer ring heap with atomic usage counters replaces general `malloc`/`free` and `shared_ptr` control blocks. Allocation is a pointer bump, and freeing is an atomic decrement.
Why it is faster: —
Applies elsewhere: per-frame transient allocators in renderers, log record buffers, message arenas in actor systems.
Watch out: —
Seen in PCSX2: New `GSRingHeap` with `alloc`, `free` and `make_shared`, tracking per-quadrant usage in `std::atomic<size_t> m_usage[]`. `GSRendererSW` now allocates `SharedData`, vertex/index `buff`, `clut` and `dimx` from `m_vertex_heap` rather than `new`/`_aligned_malloc`, and the job queue holds `GSRingHeap::SharedPtr`. 342170b07 2021-05 “GS: Add new heap for SW renderer allocations” · 6d4713e06 2021-05 “GS: Alloc sw renderer things on custom heap”

### pcsx2-214 — Over-align only hot allocations
Lens: allocation · Source: PCSX2
Principle: Aligned allocation gets slower as the alignment grows, because the allocator over-allocates and searches for a fitting address. Use cache-line alignment only for objects on hot paths, and minimal alignment for placeholder objects that are never accessed in loops.
Why it is faster: —
Applies elsewhere: hash-table sentinel buckets, empty-collection singletons, pool headers.
Watch out: Measured on Windows 11 with a Ryzen 9: asking the system allocator for 64- or 4,096-byte alignment costs at most 1.1x of a normal allocation (23 to 33 instead of 22 to 24 ns), so there is little to gain here.
Seen in PCSX2: In `newVif_HashBucket.h`, empty buckets were allocated with `_aligned_malloc(sizeof(nVifBlock), 64)` and now use 16. The commit says 64-byte memalign was noticeably slower. 314c84029 2022-11 “VIF: Reduce alignment of empty hash buckets”

### pcsx2-215 — Use small fixed buffers on the stack and stream large inputs
Lens: allocation · Source: PCSX2 · Also: Faust
Principle: A heap allocation for a small fixed-size scratch struct costs more than the work done with it. Use a stack array. For a whole-file conversion, process one fixed-size chunk at a time in a stack buffer, not one buffer the size of the file.
Why it is faster: —
Applies elsewhere: `stat`/`readdir` wrappers, checksum passes over large files, embedded firmware without a heap.
Watch out: Whatever depends on the position in a block, such as a fade or a decimation phase, must continue from piece to piece.
Seen in PCSX2: The memory-card RAW conversion in `MemoryCardFile.cpp` did `malloc(size)` for the whole card. It now loops over 512-byte pages in `u8 buffer[512]`. In `IopBios.cpp`, HostFS `dread`/`getstat` replaced `new char[sizeof(fio_dirent_t)]` with stack arrays. 3a054b9f9 2020-11 “Avoid malloc when converting to RAW” · 1606a50bb 2021-04 “HostFS: Improving buffers allocation” • Also seen in Faust (faust-070): 6c23a3e69c 2014-05-03 A plug-in template allocated an array of output pointers in every processing call, in three places. The commit replaced them by one fixed array of 64 pointers; since 2015 this array holds 2. • b69e8ee2c4 2026-12-13 The combiners of processors kept buffers of 4096 frames but wrote as many frames as the host asked for. Longer blocks are now computed in slices, with channel pointers allocated in the constructor. • 7d40b6f097 2026-12-13 The same correction for the sample-format adapters and the polyphonic mixer; shorter blocks take the old path. • 1aef318d49 2026-12-14 The sample-rate adapters allocated the temporary frames of every channel on the stack in each call. With 8-times up-sampling in stereo, a block of 8192 frames crashed a thread with a 512 KB stack. Buffers of 4096 frames are now allocated once. When down-sampling, the slices are a multiple of the factor, so that the kept frames do not change.

### pcsx2-220 — Read from the original instead of copying when nothing differs
Lens: gpu-rendering · Source: PCSX2 · Also: DuckStation
Principle: If the copy would be identical to the source (same size, same format, no reinterpretation), let the consumer read the source directly and mark it as shared. You save the allocation and the copy bandwidth.
Why it is faster: —
Applies elsewhere: copy-on-write strings and buffers, zero-copy views (`string_view`, slices), sampling a render target in place of blitting it.
Watch out: The same holds for an intermediate result that an earlier step has already produced. Pass the source with a rectangle; a negative height handles a vertical flip.
Seen in PCSX2: In `GSTextureCache::CreateSource`, when `use_texture` holds and the dimensions match `dst->m_texture`, it sets `src->m_texture = dst->m_texture; m_shared_texture = true` instead of `CreateTexture` plus `CopyRect`. The earlier OGL version created a dummy texture and set `m_from_target` so the shader samples the framebuffer. 1677ef318 2022-07 “GS/TextureCache: Elide copies when source matches target” · f406051ed 2019-04 “gsdx ogl: Bypass the texture cache when the frame buffer will be sampled.” • Also seen in DuckStation (duckstation-255): UI transitions now receive the existing blur target, `RenderTransitionBlend(swap_chain, transition_texture)`, rather than drawing into a separate `transition_current_texture` and copying out of it. cbc6a162e 2026-03 “VideoPresenter: Reuse blur target for transitions” • Also seen in DuckStation (duckstation-011): For plain 15-bit, non-interlaced output, scanout used to `CopySubresourceRegion`/`glCopyImageSubData` the visible area into `m_display_texture`. It now calls `SetDisplayTexture(m_vram_texture, offset_x, offset_y, width, -height, ...)` and the host display samples VRAM directly. a397979d7 2019-11 “GPU/HW: Elide buffer copy in scanout and fix flipped display”

### pcsx2-221 — Do transfers where the data already is
Lens: gpu-rendering · Source: PCSX2 · Also: DuckStation
Principle: When both the source and destination of a copy already exist in device memory, do the copy on the device. Reading back to the CPU, moving the bytes and uploading again costs two bus transfers and a sync.
Why it is faster: —
Applies elsewhere: server-side copy in object stores (S3 CopyObject), `copy_file_range`/reflinks, GPU-to-GPU blits instead of readback.
Watch out: State that is only restored, never looked at, can stay on the device; reuse the textures of old snapshots.
Seen in PCSX2: `GSRendererHW::Move` calls the new `GSTextureCache::Move`. When the source and destination formats match and both are cached targets, the copy is done with `CopyRect` on the GPU, and the local-memory move in `GSState::Move` is skipped. d552f8dc4 2022-04 “GS/HW: Implement moves in texture cache” • Also seen in DuckStation (duckstation-075): Memory-only save states, used for rewind and runahead, pass a `HostDisplayTexture**` into `GPU::DoState`, so VRAM is copied with `glCopyImageSubData`/`CopyFramebufferForState` instead of downloaded. The next commit reuses the existing texture when width, height and sample count match. OpenGL ES also got a `glCopyImageSubDataOES` path for VRAM copies, which previously required a draw. 516d685dd 2021-01 “System: Add memory-only save states and rewind” · 3f96473fb 2021-01 “System: Reuse existing texture/buffers for runahead/rewind” · e7139fe0d 2020-11 “OES_copy_image support”

### pcsx2-222 — Simplify blend math using known value ranges
Lens: gpu-rendering · Source: PCSX2 · Also: Faust
Principle: If an operand's range is known per batch (alpha is exactly 0 or 1, or two terms are equal), rewrite `(A−B)·C + D` into a simpler equivalent and drop modes that turn out to be no-ops. The draw can then use the fixed-function path instead of the costly programmable fallback.
Why it is faster: —
Applies elsewhere: SQL planners folding predicates once column statistics are known, shader specialisation constants, removing no-op CSS compositing layers.
Watch out: In a hold circuit, choosing between input and old value also removes the chain of arithmetic that runs from sample to sample.
Seen in PCSX2: In `GSRendererNew::EmulateBlending`: if `blend_a == blend_b`, or B==D with alpha exactly 1, the term becomes zero (A=B=C=0). If alpha max is 0, A and B are zeroed. PABE is skipped when `GetAlphaMinMax().max < 128`. On 16-bit targets, an FBMSK touching only unused bits is set to 0. On DX11, clamp-0 colclip uses a cheap `& 0xFF` wrap where it used the HDR path. 22dfe0528 2022-03 “GS-hw: Optimize blending when ALPHA.A is equal to ALPHA.B.” · 14c17916f 2022-03 “GS-hw: Optimize blending equations based on alpha value.” · 04ef9af70 2021-12 “GS-hw: Optimize PABE.” · f84cb1c9c 2022-02 “GS-hw: Optimize fbmask on 16bit format.” · d0cb0f59d 2019-06 “gsdx-d3d11: Extend BLEND_NO_BAR to also hit on clamp 0, it's faster than standard HDR algo.” • Also seen in Faust (faust-046): 682a719cfd 2017-06-16 Rewrote the sample-and-hold function of the library of that time from a blend with the trigger to a selection in the feedback loop. • 1a7ac8210a 2026-10-14 The compiler applies the rule itself: a weight that is only 0 or 1, such as a button or a condition, turns the interpolation into a selection. The message notes that a generator may still compute it as a blend where that pays.

### pcsx2-223 — Issue barriers only when a shader reads what it writes
Lens: gpu-rendering · Source: PCSX2
Principle: GPU texture barriers serialise work and can split one draw into one draw per primitive. Work out exactly which shader configurations read the render target (a feedback loop). Emit a barrier only for those, and never combine framebuffer fetch with fixed-function blending when one of them is enough.
Why it is faster: —
Applies elsewhere: Vulkan render graphs that compute minimal pipeline barriers, avoiding `glFinish` or `memory_order_seq_cst` where weaker ordering is enough.
Watch out: —
Seen in PCSX2: `PSSelector::IsFeedbackLoop()` now needs a software-blend term that really references Cd (`(sw_blend_bits | blend_c) & 1`). `GSDeviceOGL::SendHWDraw(config, needs_barrier)` and the Vulkan equivalent skip `glTextureBarrier` and per-primitive splitting otherwise. `GSRendererHW` folds `blend_ad_alpha_masked` into `one_barrier`, so a draw that already needs a barrier does all blending in the shader. de724d957 2022-03 “GS/HW: Skip unnecessary barriers (usually two pass alpha)” · 77471bd9d 2022-05 “GS: Avoid using both blending and fbfetch”

### pcsx2-224 — Use hardware modes when the emulated one is equivalent
Lens: gpu-rendering · Source: PCSX2
Principle: If a general mode that needs shader emulation reduces, for the current parameters, to a mode the hardware supports natively, switch to the native mode. Region-clamp spanning the full texture is plain clamp, and region-repeat with a full mask is plain repeat.
Why it is faster: —
Applies elsewhere: query planners choosing an index scan when a predicate is a simple range, codecs using a hardware decoder when the stream fits its profile.
Watch out: —
Seen in PCSX2: In `GSRendererHW::Draw`, `CLAMP_REGION_CLAMP` with MINU=0 and MAXU=tw−1 becomes `CLAMP_CLAMP`. `CLAMP_REGION_REPEAT` with MINU=tw−1 and MAXU=0 becomes `CLAMP_REPEAT`. Region modes whose UVs never touch the boundary (per `tmm.uses_boundary`) become `CLAMP_CLAMP`. 8c16e3231 2022-01 “GS:HW: Add a few clamp mode optimizations”

### pcsx2-225 — Pack scalar uniforms into vec4 padding
Lens: gpu-rendering · Source: PCSX2 · Also: SPIRV-Tools
Principle: Uniform buffers are laid out in 16-byte slots, so a lone float in its own vec4 wastes 12 bytes and costs extra upload and comparison. Put scalars into the unused components of existing vectors.
Why it is faster: —
Applies elsewhere: std140 constant-buffer layout in game engines, packing flags into the spare bits of a struct, columnar packing of small fields.
Watch out: Where scalar layout rules are allowed, an array of floats takes 4 instead of 16 bytes per element without hand packing.
Seen in PCSX2: The OGL `PSConstantBuffer` merged `MaxDepth` (a separate `GSVector4`) into `TA_Af.z`, renamed `TA_MaxDepth_Af`. That drops one vec4 from the buffer and one lane from the dirty-compare in `Update()`. `common_header.glsl` was updated to match. 6c3e357d9 2021-12 “GS-ogl: Optimize fragment shader uniform buffer.” • Also seen in SPIRV-Tools (spirv-055): b31baff4ee 2024-09-05 Added a pass that gives the members of one named structure new offsets, packed tightly by a chosen set of rules, from the old ones with 16-byte steps to scalar alignment.

### pcsx2-226 — Persist compiled shader binaries keyed by source hash
Lens: gpu-rendering · Source: PCSX2 · Also: Dolphin, Filament, OpenCV, ncnn Vulkan
Principle: Compiling and linking shaders at runtime causes stutter and slows startup. Hash the source of each stage, look the hash up in an on-disk index, and load the driver's program binary on a hit. Compile only on a miss, then append the result to the cache. Add a version constant so the cache is invalidated when the shaders change.
Why it is faster: —
Applies elsewhere: browser GPU process shader caches, Python `.pyc` files, ccache-style build caches.
Watch out: Record the binary format and driver version, so a driver change makes the cache miss. Do not load binaries from a place that others can write to, and limit the size of the cache. Add a sum over the contents: without one a changed bit ran damaged code in every test; one sum for each entry recompiles only that entry.
Seen in PCSX2: `GL::ShaderCache` stores `CacheIndexEntry` records (MD5 low/high plus length for each of the vertex, geometry and fragment stages, the blob offset and format). `GetProgram` calls `prog.CreateFromBinary(...)` on a hit. `GSDeviceOGL` replaced `Compile()`/`Link()` with `m_shader_cache.GetProgram(...)` and added `SHADER_VERSION`. 69ff12645 2021-12 “Common: Add GL/ShaderCache” · 55695bb5b 2021-10 “GS/OpenGL: Use ShaderCache” • Also seen in Dolphin (dolphin-272): Backends gained support for returning "cache data" from `AbstractPipeline`. `ShaderCache` now serializes `SerializedGXPipelineUid`/`SerializedGXUberPipelineUid` keys with the pipeline data in `LoadCaches()` and passes the data back when creating pipelines, alongside the existing shader-source caches. 00b83b4196 2019-04 “ShaderCache: Utilize pipeline cache data where possible” • Also seen in Dolphin (dolphin-111): `ProgramShaderCache.cpp` gained `g_program_disk_cache` (a `LinearDiskCache<PROGRAMUID,u8>`). It sets `GL_PROGRAM_BINARY_RETRIEVABLE_HINT`, saves the program binary with its `ProgramFormat` and reloads it at startup when `bSupportsGLSLCache` is set, which the commit says reduced F-Zero startup stutter. Uniform locations are also queried once per program and cached in the entry instead of being looked up each time. a10656b1b2 2011-12 “Implement Program shaders cache” • Also seen in Filament (filament-017): 9b8b88281 2023-05-04 Adds the program blob cache to the GL backend. • aa1773d63 2023-05-08 Continues it in the shader compiler service. • 7d280fac0 2026-10-30 Saves the Vulkan pipeline cache after 120 quiet flushes on the compiler thread, since mobile apps are usually killed and not shut down; vendor, device and cache identifier are checked first. • Also seen in OpenCV (opencv-042): 8e6280fc8e 2017-10-12 Added a cache of compiled OpenCL programs on disk. There is a directory for each device context, the entry stores a signature of the source that is compared on loading, the build options are hashed with CRC-64, and a lock file protects against other processes. • Also seen in ncnn Vulkan (ncnnvk-009): 8c18666821 2026-05-09 Added saving and loading of a single file with compiled SPIR-V per shader hash and the driver cache data, with strict checks of device, driver, shader and payload. The project documentation names lower cold-start latency as the purpose and says that a failed load is treated as a miss. No figures are given.
Where it doesn't help: if the one file is read whole although a start needs 1 in 10 of large functions, such as 64 KB: reading the index first and then only the entries in use ran 4.52-9.23x faster; even a file for each function ran 2.35-2.94x faster • if nearly all of many small entries are needed, such as 500 of 4 KB, and each is read by itself: 0.45-0.50x of reading the whole file at once

### pcsx2-227 — Pick memory types by access direction
Lens: gpu-rendering · Source: PCSX2 · Also: Flycast, Mesa, OpenCV
Principle: CPU-to-GPU upload buffers should be write-combined and coherent, so no flushes are needed. GPU-to-CPU readback buffers should be host-cached, because uncached reads are very slow. Textures belong in device-local memory. A dedicated allocator also replaces one allocation per buffer with sub-allocation.
Why it is faster: —
Applies elsewhere: D3D12 upload and readback heaps, DMA buffer cacheability on embedded SoCs, mmap flags for shared memory.
Watch out: A value that the processor writes rarely and the device reads for every command belongs in device memory. On chips with shared memory too, buffers that only the device touches should not be of the kind that both can see.
Seen in PCSX2: `Vulkan::StreamBuffer` moved to VulkanMemoryAllocator with `preferredFlags = VK_MEMORY_PROPERTY_HOST_COHERENT_BIT`. The GS download buffer prefers `HOST_CACHED`, and `Vulkan::Texture` requires `DEVICE_LOCAL`, failing cleanly on out-of-memory. 6187f36c3 2021-12 “Vulkan/StreamBuffer: Use VulkanMemoryAllocator” · 793ba944d 2022-01 “GS/Vulkan: Prefer coherent for upload and cached for download buffers” · 81a139b87 2022-01 “Vulkan: Force textures to be allocated in device local memory” • Also seen in Flycast (flycast-124): Vulkan textures are now uploaded through a staging buffer. `BufferData` had always been allocated `CPU_TO_GPU`. It now uses `VMA_MEMORY_USAGE_GPU_ONLY` when `eDeviceLocal` is requested, which covers the OIT buffers. The non-OIT depth attachment gained `eTransientAttachment`, and the OIT pointers image uses optimal tiling. ebec2966d 2019-10 “vulkan: create SamplerManager. Use staging buffer for textures” · cd49b3247 2019-12 “vulkan: allocate oit buffers in device-local mem. NVidia fixes” • Also seen in Mesa (mesa-102): 64b4e52755 2025-09-04 NVK moves the memory for conditional rendering out of memory reached over the bus. The message gives 422 to 595 frames per second for a demo with all rendering disabled. • e7b97899ac 2022-12-17 The driver for Apple graphics uses cached memory for buffers where it looks beneficial, such as staging data. The message says processor usage falls from 200% to 50% in video playback with software decoding. • Also seen in OpenCV (opencv-134): 377bff2639 2026-12-14 Temporary arrays can ask for memory of the device only. On a chip with an integrated GPU (gfx1151) each allocation of shared memory cost 0.7 to 22 ms for 4 to 130 MB; allocating and freeing device memory takes 0.04 to 0.16 ms. The first reads of the GPU from shared pages were also slow. Separate graphics cards behave as before, and if device memory is full, shared memory is used.

### pcsx2-228 — Treat a full overwrite as invalidation, not a draw
Lens: laziness · Source: PCSX2
Principle: If an operation provably overwrites a whole buffer with a constant (opaque, unmasked, untested, starting at the origin), don't run it through the expensive pipeline. Record the constant cheaply and mark any cached copies invalid.
Why it is faster: —
Applies elsewhere: `TRUNCATE` rather than `DELETE`, discard or invalidate on render-target load ops, `MADV_DONTNEED` in place of memset-zero.
Watch out: —
Seen in PCSX2: `GSRendererHW::Draw` checks for a sprite with no texture, opaque, `FBMSK == 0`, no ATE/ZTE and constant colour from (0,0). If `OI_GsMemClear()` handled it and the height is over 1024, it calls `InvalidateVideoMem`/`InvalidateVideoMemType` for the colour and depth targets and returns without a GPU draw. 05dd0831c 2022-11 “GS: Avoid large clears in HW”

### pcsx2-229 — Flush batched work only when state that matters has changed
Lens: laziness · Source: PCSX2
Principle: Batching renderers flush the pending batch when state changes. Compare the new state with the state the batch was built under, using XOR under a mask of relevant fields, and keep a bitmask of dirty registers. Flush only when that mask is non-zero and there is pending work. Writes that restore the old value, or that change fields the batch does not use, then cost nothing.
Why it is faster: —
Applies elsewhere: sprite batchers in 2D engines, React's shallow-compare bailout, coalescing database writes.
Watch out: —
Seen in PCSX2: `GSState` replaced `m_reg_draw_dirty`/`m_reg_texture_dirty` with `m_dirty_gs_regs`. Writes to PRIM, TEX0 and others set or clear their bit by comparing with `m_prev_env` (for TEX0, under mask `0x1f78001fffffffff`). `CheckFlushes` is skipped for vertices with the skip bit. `GSClut::WriteTest` now reports a pending CLUT write only if `(TEX0.PSM & 7) >= 3`, that is, a paletted format. 3922091a5 2022-06 “GS: New state opt optimisation pass” · 37ccd8198 2021-12 “GS: Avoid some unnecessary flushes”

### pcsx2-230 — Clip the input range to the visible output
Lens: laziness · Source: PCSX2
Principle: When output will be clipped (scissored), map the clip back to the input coordinates with the known linear gradient. Then you convert, upload or validate only the part of the source that can be seen.
Why it is faster: —
Applies elsewhere: decoding only the visible tiles of a large image, predicate pushdown into scans, virtualised list rendering.
Watch out: —
Seen in PCSX2: `GSState::GetTextureMinMax`, for non-perspective sprites (`FST == 1`), intersects the primitive rectangle with `scissor.in` and shrinks `st` by `(clip delta) * uv_range / pos_range`, unless repeat would wrap. The next commit limits this to single-sprite draws and fixes the repeat check. cf1d67d92 2022-04 “GS: Adjust texture coverage based on scissor” · 85c754b45 2022-05 “GS: Limit scissor optimisation, fix repeat condition”

### pcsx2-233 — Allow the compiler to fuse multiply-add
Lens: compiler-build · Source: PCSX2 · Also: Jolt Physics, SPIRV-Tools
Principle: Some compilers keep `a*b+c` as two rounded operations by default. Enabling FP contraction lets them emit a single FMA instruction, which halves the instruction count and latency of multiply-add chains (with slightly different rounding).
Why it is faster: —
Applies elsewhere: DSP filters, matrix and physics code, ML inference kernels.
Watch out: Contraction is a separate option from fast-math, so NaN and ordering rules stay; x*x - y*y can turn slightly negative, so guard square roots.
Seen in PCSX2: `pcsx2/CMakeLists.txt` adds `-ffp-contract=fast` for GCC/Clang (Clang defaults to off) and `/fp:contract` for MSVC 1930+. ced58a047 2022-05 “CMake: Set fp-contract=fast” • Also seen in Jolt Physics (jolt-040): 5414078c 2026-05-16 Contraction in fast mode gave 2-5% on x86-64 with Clang and GCC. ARM keeps the mode on, because fast could split explicit fused operations there. A comment explains that -ffast-math is avoided because of inaccuracies. • Also seen in SPIRV-Tools (spirv-078): 2b2b0282af 2022-04-19 Added a rule that turned a multiplication followed by an addition into a fused one, at the request of one user of the library. • 671f6e633f 2022-04-20 Reverted it the next day. • 1295dca8e2 2022-05-03 Added it again. The message says that conformance tests had failed because a program that makes shaders had not marked the places where joining is forbidden, and that this was fixed there. • 130a05d2e3 2022-05-31 Extended the rule to subtractions, with negated operands. • 336b5710a5 2024-05-22 Removed both rules. The message says that they led to poor code on Adreno devices for 16-bit values, and that the change was meant to be neutral in general.

### pcsx2-235 — Collapse per-field or per-row work into one block operation
Lens: memory-layout · Source: PCSX2 · Also: Dolphin, Mesen2, OpenCV, ggml Vulkan
Principle: When elements are contiguous (equal source and destination stride, equal to the row size), copy or compare the whole span with a single `memcpy`/`memcmp`. A small struct compared with `memcmp` compiles to one wide compare and one branch, instead of one per field.
Why it is faster: —
Applies elsewhere: image blits that detect tightly packed rows, ORM dirty checks over POD structs, packet header comparison.
Watch out: Measured: one copy of 2 MB or more with the Windows C library ran at 0.45-0.6x of 4 KB row copies. The same test collapses per-row fills into one memset. The product of width and height can overflow 32 bits, and one long row leaves no natural places to split the work.
Seen in PCSX2: `StringUtil::StrideMemCpy`/`StrideMemCmp` gained the fast path `if (src_stride == dst_stride && src_stride == copy_size) memcpy(dst, src, src_stride * count)`. `GSVector2T::operator==` changed from `x == v.x && y == v.y` to `memcmp(this, &v, sizeof(*this)) == 0`. 325542283 2022-03 “Common/StringUtil: Optimize equal stride copy case” · f2e6c61bf 2022-09 “GS: Use memcmp for GSVector2 comparisons” • Also seen in Dolphin (dolphin-059): `CreateTexture2D`/`ReplaceTexture2D` (D3D9, A8R8G8B8) now check `if (pitch*4 == Lock.Pitch && !swap_r_b) memcpy(Lock.pBits, buffer, Lock.Pitch*height);` and fall back to the row loop otherwise. The commit says EFB-to-RAM copies, which upload big textures, get faster. 4f10ded2b6 2010-05 “Slightly optimize uploading D3DFMT_A8R8G8B8 data to textures” • Also seen in Mesen2 (mesen2-108): `Renderer::DrawScreen` and `DrawHud` on Windows used a per-row `memcpy` into the mapped D3D11 texture. They now check `if(rowPitch != dd.RowPitch)` to keep the row loop, and otherwise call `memcpy(surfacePointer, videoBuffer, rowPitch * height)`. af2afc4c 2023-10 “Reduced CPU usage for HUDs and when paused” • Also seen in Dolphin (dolphin-308): Clearing a skipped EFB copy now does `std::memset(dst, clear_byte, bytes_per_row * num_blocks_y)` when `bytes_per_row == stride`. The XFB clear dropped x86-only SSE intrinsics and memcpy's a `static constexpr` 32-byte pattern, so ARM gets vectorised code too. d74e757bad 2026-09 “TextureCacheBase: Optimize EFB and XFB uninitialization” • Also seen in OpenCV (opencv-061): 127d6649a1 2010-05-11 The first import has a small helper (modules/core/src/precomp.hpp) that returns the full size as one row if all matrices are continuous. Many element-wise functions call it before their loops. It is still used widely. • Also seen in ggml Vulkan (ggmlvk-047): fdc3db9b65 2026-06-11 Copies a two-dimensional region with a single copy if the rows are contiguous on both sides, for transfers between host and device memory. The message gives no figures.

### pcsx2-240 — Pass and return wide values in registers
Lens: platform · Source: PCSX2 · Also: Flycast
Principle: Returning a 64-bit or 128-bit value through a hidden pointer, or passing it by reference, forces a store to memory and a reload. Use calling conventions (`__vectorcall`, the SysV vector ABI) and types that keep such values in SIMD or 64-bit general registers.
Why it is faster: —
Applies elsewhere: math libraries returning `__m128` by value, Rust and C++ small-struct returns in registers, UUID and hash types passed by value.
Watch out: On 32-bit ARM choose the calling convention that passes floats in float registers.
Seen in PCSX2: vtlb `read64`/`read128` handlers and `readCache64`/`128` now return `RETURNS_R64`/`RETURNS_R128` (`r64`/`r128` in SSE registers, `__vectorcall`), where they used to fill a `mem128_t*`. The memory revamp also passes 64-bit and 128-bit arguments by value in registers and uses 64-bit GPRs for LDL/LDR/SDL/SDR. e9518f78c 2021-09 “vtlb: Switch read64 and read128 handlers to return in sse regs” · 00bcb4cf0 2022-10 “System: Revamp memory allocation” • Also seen in Flycast (flycast-007): Under `ARM_HARDFP`, `ngen_CC_Param`/`ngen_CC_Call` in the ARM JIT now place `CPT_f32` arguments and return values in `f0`... with `VMOV` instead of in `r0`... `-mfloat-abi=softfp` was dropped from `core.mk`, and `Android.mk` notes that hardfp needs NDK r9b+. 35b38e3a7 2014-01 “hardfp calling support”

### pcsx2-241 — Reschedule a periodic event only while something consumes it
Lens: laziness · Source: PCSX2
Principle: A self-rescheduling event that fires whether or not its consumer is active turns into a busy loop that steals time from real work. Re-arm it only while the consumer channel is active.
Why it is faster: —
Applies elsewhere: timers that re-arm only while a socket has pending writes, UI animation loops that stop once idle, polling only while a request is outstanding.
Watch out: —
Seen in PCSX2: IPU0 rescheduled `IPU_INT_FROM(64)` unconditionally in `IPUdma.cpp`. Now `IPU_Fifo.cpp` raises it only `if (ipu0ch.chcr.STR)`, which fixed heavy slowdowns in Ratchet games with bad IPU streams. 378eccc6e 2020-12 “IPU: Stop IPU0 looping when there's no data for it to read Fixes bad slowdowns in Ratchet games when using EE Timing fix caused by bad IPU streams”

### pcsx2-243 — Measure at thread granularity, not per operation
Lens: other · Source: PCSX2
Principle: Timing every operation with `rdtsc` start/stop pairs adds overhead to the hot path. Ask the OS for each thread's CPU time once per reporting interval: it gives the same utilisation figure at almost no cost.
Why it is faster: —
Applies elsewhere: sampling profilers instead of instrumentation, `getrusage`/`QueryThreadCycleTime` in metrics agents.
Watch out: —
Seen in PCSX2: The `GSPerfMon::Start/Stop` calls around each worker draw (`WorkerDraw0..N` timers with `__rdtsc`) were removed. `PerformanceMetrics` now reads per-thread CPU time for each software-renderer thread (`GetGSSWThreadUsage`) once per update. 206f80c5f 2022-03 “GS: Compute SW CPU per-thread not per-draw”

### pcsx2-245 — Preload a block's operands into free registers at entry
Lens: jit-interpreters · Source: PCSX2
Principle: If registers are free when a block starts, scan ahead and load the values the block will read into them up front. Later instructions then find their operands already in registers and do not stall on loads scattered through the body.
Why it is faster: —
Applies elsewhere: software prefetching of loop inputs, and hoisting loads into a loop preheader.
Watch out: —
Seen in PCSX2: `mvuPreloadRegisters()` walks forward through the block until an XGKICK, calling `preloadVF`/`preloadVI` for every register read. It stops when fewer than `REQUIRED_FREE_XMMS = 3` or `REQUIRED_FREE_GPRS = 1` remain free, so temporaries still have room. 4f65ef4d3 2022-12 “x86/microVU: Preload registers at beginning of block”

### pcsx2-246 — Replace emitted store sequences with one shared wide-copy routine
Lens: jit-interpreters · Source: PCSX2
Principle: Emitting one immediate store per word to restore a state struct bloats every block that needs it. Put the data inline as a table, emit one call that passes the table's address, and have a single shared routine copy it with a few wide vector moves. Code shrinks and each copy needs a handful of instructions.
Why it is faster: —
Applies elsewhere: calling a tuned `memcpy` on a constant table instead of unrolled stores, and outlining repeated prologues in compilers.
Watch out: —
Seen in PCSX2: `mVUsavePipelineState` emitted one `xMOV(ptr32[...], imm)` per dword of `microRegInfo`. Blocks now `xLoadFarAddr(rax, ...)` to an aligned inline copy of the state and `xFastCall` `mVU.copyPLState`. That routine, generated once, moves 160 bytes with five `ymm` loads and stores on AVX2, or ten `xmm` moves otherwise. cdadad568 2022-12 “x86/microVU: Use unrolled copy loop for updating PL state”

### pcsx2-247 — Specialize instructions whose source is a hardwired zero register
Lens: jit-interpreters · Source: PCSX2
Principle: When an operand is architecturally always zero, the general instruction does wasted work. Add zero becomes a move, add immediate becomes a constant load, and a load at zero plus an offset becomes an absolute address that the translator computes at compile time.
Why it is faster: —
Applies elsewhere: peephole passes that fold `x + 0`, and RISC-V or MIPS translators that treat `x0`/`$zero` as a constant.
Watch out: —
Seen in PCSX2: In microVU, `IADD` with `_Is_ == 0 || _It_ == 0` now emits a single `xMOV`, and `IADDI`/`IADDIU` from vi00 emit `xMOV(regT, imm)` or `xXOR`. Loads and stores based on vi00 go through `mVUoptimizeConstantAddr()`, which returns a fixed `xAddressVoid`, so the address computation and the `mVUaddrFix` wrap are both skipped. 958467205 2022-12 “x86/microVU: Rewrite IADD from vi00 to mov” · 6018936dc 2022-12 “Optimize loadstores to offsets from vi00”

### pcsx2-248 — Forward a value straight into its consumer's register
Lens: jit-interpreters · Source: PCSX2
Principle: If a value is written to memory only so that a later instruction can read it back, the store and reload are wasted. Put the value directly into the register the consumer reads from, and leave memory stale until it actually has to be flushed.
Why it is faster: —
Applies elsewhere: store-to-load forwarding in compilers, and passing results in registers instead of through out-parameters.
Watch out: —
Seen in PCSX2: An EE `CTC2` to VU0's I register used to write memory and invalidate any cached XMM copy. It now allocates VF slot 33 (I) as an XMM register and broadcasts the GPR into it with `xPSHUF.D`, or `xMOVDZX` followed by `xSHUF.PS`. Later VNNNi instructions read I from that register. 1a7263cb9 2022-12 “x86/microVU: Forward CTC2 I direct to VNNNi instructions”

### pcsx2-249 — Skip a mode-register reload when the mode is unchanged
Lens: jit-interpreters · Source: PCSX2
Principle: Writing a control register such as the FP control word is a serializing, slow instruction. If the translator can tell at compile time that the old and new modes are the same, it should not emit the write.
Why it is faster: —
Applies elsewhere: graphics state trackers that drop redundant `glEnable` calls, and a skipped `fesetround` when the rounding mode already matches.
Watch out: —
Seen in PCSX2: microVU entry and exit always ran `xLDMXCSR`. `mvuNeedsFPCRUpdate()` now compares `g_sseMXCSR.bitmask` with the VU's mask, so the instruction is emitted only when the two differ, or on the VU1 thread, which owns its own MXCSR. 1dff9897c 2023-01 “x86/microVU: Only update MXCSR when it's different”

### pcsx2-251 — Fast-forward idle countdown loops to the next event
Lens: jit-interpreters · Source: PCSX2
Principle: A guest loop that only decrements a counter until it reaches zero burns host time while doing nothing observable. Detect it, compute how many iterations fit before the next scheduled event, advance the cycle counter and the loop register in one step, and exit.
Why it is faster: —
Applies elsewhere: idle-loop skipping in other emulators, and discrete-event simulators that jump straight to the next timestamp.
Watch out: —
Seen in PCSX2: `recSkipTimeoutLoop()` emits `new_cycles = min(v0*8 + cycle, nextEventCycle)` using `LEA` and `CMOVB`. It writes the cycle count back and subtracts `(new_cycles - cycle) >> 3` from v0. If v0 reaches zero it links straight to the loop exit; otherwise it jumps to `DispatcherEvent`. b3e6e2882 2023-04 “x86/iR5900: Fast forward timeout loops”

### pcsx2-252 — Inline a rare-case check as a branchless compare
Lens: branching-fast-paths · Source: PCSX2
Principle: Calling a helper only to test whether two inputs match a magic pair costs a call, argument setup and register saves on every execution. Emit `(a ^ K1) | (b ^ K2)` and one conditional jump instead, so the common path runs a few ALU instructions.
Why it is faster: —
Applies elsewhere: comparing several fields at once with XOR/OR, as in SWAR string compares and header-magic checks.
Watch out: —
Seen in PCSX2: `FPU_MUL_HACK`, a game-specific special case, was a C function called from every recompiled FPU `MUL`. The JIT now emits `xXOR(ecx, 0x3e800000); xXOR(edx, 0x40490fdb); xOR(edx, ecx); JNZ8` and loads the result from an aligned constant. As a side effect this fixed a clang crash in which the callee clobbered r8. 28b111b66 2023-03 “x86/iFPU: Inline FPU_MUL_HACK to dynarec”

### pcsx2-253 — Drop frame setup for code you never return through
Lens: jit-interpreters · Source: PCSX2
Principle: If JIT code is entered once and always left with a long jump, its entry stub does not need to save callee-saved registers or build a frame. It only has to meet the stack-alignment and shadow-space rules of the ABI. Keep the dispatchers inside the JIT arena as well, so generated code reaches them with direct relative jumps.
Why it is faster: —
Applies elsewhere: trampolines and coroutine switches that leave through `longjmp`, and VM interpreters with a tail-calling dispatch loop.
Watch out: Measured: leaving out the frame gained little next to the own long jump: 66 to 75x over the library with unwinding, against 58 to 70x with the frame kept (8.2 to 12 ns against 8.6 to 15 ns for one entry and exit). It pays only if code is entered very often.
Seen in PCSX2: The EE recompiler's entry point used to wrap execution in `xScopedStackFrame` and keep an `ExitRecompiledCode` label to return to. It now just does `xSUB(rsp, 32 + 8)` on Win32 (8 elsewhere), because it "never return[s] through this function, instead we fastjmp() out". It ends with `xJMP(DispatcherReg)`. The dispatchers themselves were moved into recompiler code space. 8e2af39c0 2023-10 “x86/R5900: EE rec doesn't need a stack frame” · 377746f15 2023-10 “x86: Move dispatchers to recompiler code space”

### pcsx2-254 — Clamp floats with integer min/max on their bit patterns
Lens: simd · Source: PCSX2
Principle: IEEE floats of the same sign order the same way as their bit patterns read as integers. A signed integer min clamps positive values, and an unsigned min clamps negative ones, whose sign bit makes them large. Two integer instructions replace a copy, a mask, an FP min/max pair and an OR to restore the sign.
Why it is faster: —
Applies elsewhere: radix sorts on float keys, and branchless float compares in shaders that use `floatBitsToInt`.
Watch out: —
Seen in PCSX2: `fpuFloat3`-style sign clamping used `MOVSS, AND.PS, MIN.SS, MAX.SS, OR.PS` plus a temporary register. It is now `xPMIN.SD(regd, g_maxvals); xPMIN.UD(regd, g_minvals);` using SSE4.1. 0d519a5f2 2023-12 “x86/FPU: Use SSE4 pminsd+pminud for sign clamping”

### pcsx2-255 — Let the hardware's saturation value handle half the edge cases
Lens: algorithms · Source: PCSX2
Principle: Before writing fix-up code, check what the instruction already returns for out-of-range input. If it already gives the correct answer for one side, only the other side needs patching, and that can often be done with a single compare and conditional move on the input bits.
Why it is faster: —
Applies elsewhere: relying on `cvttss2si`'s "integer indefinite" result, or on saturating SIMD packs, in place of explicit clamping.
Watch out: —
Seen in PCSX2: For FTOI/CVT.W, `cvttss2si` already returns `0x80000000` for negative overflow. The fix-up code went from `MOVMSKPS`, AND, ADD and CMP/CMOVE down to `xCMP(edx, 0x4f000000); xMOV(edx, 0x7fffffff); xCMOVGE(eax, edx)` on the raw float bits. The double-precision fallback paths were removed as well. c72e894fc 2025-05 “iR5900: Faster FTOI”

### pcsx2-258 — Skip work at compile time when masks make it dead
Lens: jit-interpreters · Source: PCSX2
Principle: A specialized code generator knows the write and fill masks when it compiles. If every lane is masked or filled from a constant row, it can omit the source read entirely, and if every lane is write-protected it can emit nothing.
Why it is faster: —
Applies elsewhere: query engines that drop scans for columns the projection never reads, and shader compilers that strip writes masked off by a constant.
Watch out: —
Seen in PCSX2: In the VIF unpack JIT's fill mode, `m0 = (m0 >> 1) | m0; if ((m0 & 0x55) != 0x55) xUnpack(upkNum);` skips loading the source when no vector actually uses it. Another check returns early when `doMask && m4 == 0xf`, meaning the whole vector is write-protected. fd2960c9c 2023-05 “VIF-JIT: Skip src reads on fill writes using regs” · bf6a0a035 2023-05 “VIF-JIT: Ignore completely write protected vectors”

### pcsx2-259 — Replace a memory mask constant with a register blend
Lens: simd · Source: PCSX2
Principle: ANDing with a mask from memory costs a load on every use. If the effect is to zero chosen lanes, blend with a zero register created once with `xor reg,reg`. The immediate blend mask encodes the lane selection, so nothing is read from memory.
Why it is faster: —
Applies elsewhere: `_mm_blend_ps` against `_mm_setzero_ps()` in hand-written SIMD, and immediate-operand lane selects in NEON.
Watch out: —
Seen in PCSX2: The VIF unpacker removed its `SSEXYZWMask` table. Unpacks that need to clear W now emit `xBLEND.PS(destReg, zeroReg, 0x8)`, where `zeroReg` (xmm2) is zeroed once per block for V2_32/V3 formats. dd2d4edff 2023-05 “VIF-JIT: Get rid of mem read for mask”

### pcsx2-262 — Overlap constant tables and index them with unaligned loads
Lens: simd · Source: PCSX2 · Also: Highway, Eigen, Vectorscan
Principle: A table of shifted masks or step vectors can be one array with sliding windows into it, instead of N separately aligned vectors. Unaligned loads read any window. The table shrinks, more offsets fit in a one-byte displacement, and less cache is used.
Why it is faster: —
Applies elsewhere: a single "sliding" byte array for tail masks, such as loading from `mask + 16 - n` to mask the last `n` bytes.
Watch out: Limit the offset to the vector size, or the load reads past the table. With mask registers, one or two instructions build the mask from the count without any load.
Seen in PCSX2: The AVX2 rasterizer constants `m_shift` and `m_test` are now one strip each. `load_shift(i)` is `GSVector8::load<false>(&g_const_256b.m_shift[8 - i])`, and the edge mask is `i8to32(&m_test[16 - skip]) | i8to32(&m_test[0 - (steps & (steps >> 31))])`. The commit message says this "allows more instructions to use 1-byte offsets". a291936bf 2024-10 “GS:SW: Use unaligned loads to reduce constant size on AVX2” • Also seen in Highway (highway-023): 4a2426f014 2023-03-24 Contrast: with mask registers, computes the mask for the first n lanes by bit instructions and lets constant n fold completely. • 89003dd359 2026-08-20 Replaces computed shuffle indices with loads from a 48-byte table for sliding lanes by a variable amount on NEON. • Also seen in Eigen (eigen-036): f3ec3aac5b 2026-10-17 Tests segments shorter than a packet with one masked load. The mask comes from a table of bytes, so that the same table serves all lane widths. • Also seen in Vectorscan (vectorscan-066): 904e436f11 2015-10-20 Present in the import: the table of masks for the ends of the buffer in src/fdr/teddy.c. • 49bb3b5c82 2016-05-13 Sets, clears and tests a single bit of a vector with a mask loaded from a table, in place of code that worked on parts of the vector.

### pcsx2-263 — Make a thread return early from work it doesn't own
Lens: concurrency · Source: PCSX2
Principle: When work is partitioned by an ownership rule, test that rule before any setup. A thread that owns none of the item returns at once and does no per-item work at all.
Why it is faster: —
Applies elsewhere: sharded consumers discarding messages for other shards before parsing, and tile-binned rasterizers culling primitives per tile.
Watch out: —
Seen in PCSX2: In `GSRasterizer`, a horizontal line (`delta_y == 0.0f`) that falls on a scanline another thread owns, without AA, now returns before edge setup: `if (delta_y == 0.0f && !IsOneOfMyScanlines(ryi0) && !aa) return;`. 5f3dc1a76 2025-10 “GS/SW: Early exit optimization for multithreaded horizontal lines.”

### pcsx2-264 — Do per-vertex coordinate math in vector lanes
Lens: simd · Source: PCSX2
Principle: Fixed-point conversions on X and Y (offset, shift, widen) are the same operation on each component. Load both coordinates as one vector and apply widen, subtract and shift once, instead of running scalar code per component and per vertex.
Why it is faster: —
Applies elsewhere: SIMD bounding-box accumulation in physics engines, and vectorized pixel-coordinate transforms in image libraries.
Watch out: —
Seen in PCSX2: The CLUT draw-rect update in `VertexKick` used to compute `(XYZ.X - OFX) >> 4` as scalars. It now uses `GSVector4i::loadl(&XYZ).upl16().sub32(voffset).sra32(4)`. The vertex count per primitive also became a `constexpr NumIndicesForPrim(prim)`, so the loop is fully unrolled. 7c2a1f0f3 2023-02 “GS: Vectorize CLUT rect update”

### pcsx2-265 — Fill linear runs of a swizzled layout with a plain vector fill
Lens: memory-layout · Source: PCSX2
Principle: In a tiled or swizzled layout, writing a constant pixel by pixel through the address function is slow. When the region covers whole tiles that are contiguous in memory, the order no longer matters, so the region can be filled with a straight vector store loop. The general path is kept for the ragged edges.
Why it is faster: —
Applies elsewhere: clearing whole pages with `memset` in a paged allocator, and full-tile fast clears in GPU drivers.
Watch out: —
Seen in PCSX2: For a page-aligned memory clear (`left == 0 && top == 0 && (right & (pgs.x - 1)) == 0`), `GSRendererHW` takes `paMulti(...)` for each page row and writes `*(ptr++) = vcolor` across `pages_wide * pixels_per_page / 4` vectors. A separate variant preserves the alpha byte for 24-bit formats. 44460365c 2023-05 “GS/HW: Vectorize mem clears”

### pcsx2-266 — Compute an expensive predicate once per unit of work
Lens: laziness · Source: PCSX2
Principle: If a costly test is called from several places while handling one item, store its result in a `std::optional` member and reset it when the next item starts. Each item then pays for the test at most once.
Why it is faster: —
Applies elsewhere: per-request memoization in web frameworks, and the cached `hashCode` in Java strings.
Watch out: —
Seen in PCSX2: `GSRendererHW::PrimitiveCoversWithoutGaps()` walks the vertex list. It now writes into `std::optional<bool> m_primitive_covers_without_gaps`, which is reset on each draw. Similarly, `IsConstantDirectWriteMemClear()` is evaluated once into `is_possible_mem_clear` rather than in three places. 6babbc1ff 2023-06 “GS/HW: Cache PrimitiveCoversWithoutGaps() value” · 0822d3e3e 2023-04 “GS/HW: Cache possible mem clear value”

### pcsx2-267 — Memoize the result of a brute-force geometric search
Lens: lookup-tables · Source: PCSX2
Principle: If an offset is found by scanning a 2-D grid until an address matches, and the same pairs of surfaces come up again and again, cache the answer keyed on both surfaces' parameters. Repeat lookups become a single hash-map probe.
Why it is faster: —
Applies elsewhere: caching layout and position results in UI frameworks, and memoizing route lookups in a router.
Watch out: —
Seen in PCSX2: `TranslateAlignedRectByPage` searched block by block for `b2a_offset` such that `bn(x, y, tbp, sbw) == sbp`. It now builds a `SurfaceOffsetKey` from source and target `{bp, bw, psm, rect}` and checks `m_surface_offset_cache` first. `DirtyRectByPage` uses the same cache. 47897fc2b 2025-10 “GS/TC: Add caching to block offset calculation for TranslateAlignedRectByPage and DirtyRectByPage.”

### pcsx2-268 — Carry a computed result over to the next loop iteration
Lens: algorithms · Source: PCSX2
Principle: A scanning loop sometimes finds a candidate it can't use in the current iteration and drops it, only to compute the same thing again on the next pass. Save it in a small struct and consume it first on the next iteration.
Why it is faster: —
Applies elsewhere: a one-token lookahead buffer in a lexer, and "unget" in stream parsers.
Watch out: —
Seen in PCSX2: The draw-list overlap computation detects triangle-strip quads using `CheckTriangleQuads`. It now keeps a `SavedTristrip { saved, skip, axis_aligned, bbox }`, so a strip found but rejected at the end of one batch is reused when the next batch starts. e83a343ba 2026-02 “GS/HW: Save tristrips in draw list computation to avoid recomputing.”

### pcsx2-269 — Keep several batches open and resume the one that matches
Lens: gpu-rendering · Source: PCSX2 · Also: Mesa
Principle: A guest that switches back and forth between a few render states forces a flush at every switch, which produces many tiny draws. Keep a few vertex and index buffers, each with its own state snapshot. When the state switches back to one that is still pending, append to that buffer, and flush all of them together when ordering or a hazard requires it.
Why it is faster: —
Applies elsewhere: sprite batchers that bucket by texture, and command-buffer sorting by material in game engines.
Watch out: With several render targets, close a batch only if another one needs its result, and limit the number of open batches.
Seen in PCSX2: `GSState` now has `MAX_DRAW_BUFFERS = 3` sets of `m_vertex_buffers`, `m_index_buffers` and `m_env_buffers`. A new draw looks for an earlier context whose TEX0 fields match under a mask (`0x1fffffffff`: TBP0, TBW, PSM, TW, TH, TCC, TFX) and joins it. Follow-up commits only compact the buffers when more than one is in use, and replace repeated `m_vertex->` dereferences with local references. 76c401b0f 2026-01 “GS: Implement draw buffering” · 7887919e7 2026-07 “GS: Reduce draw buffer copying” · 99cfbb49c 2026-07 “GS: Optimize draw buffering pointer logic” • Also seen in Mesa (mesa-143): f597ac3966 2016-09-08 The vc4 driver follows each render target on its own and flushes only when necessary. The message gives 27% and 17% for two desktop tests of glmark2 with shadow and blur effects.

### pcsx2-271 — Push descriptors inline instead of allocating sets per frame
Lens: gpu-rendering · Source: PCSX2
Principle: Allocating and updating descriptor sets from per-frame pools for every draw costs CPU time and pool management. Push descriptors write bindings straight into the command buffer, so no set objects are needed.
Why it is faster: —
Applies elsewhere: root descriptors and constants in D3D12, and argument buffers in Metal.
Watch out: —
Seen in PCSX2: The Vulkan backend now requires `VK_KHR_push_descriptor` and checks `maxPushDescriptors >= NUM_TFX_TEXTURES`. The texture, RT and PrimMin bindings moved into set 1, which is pushed, replacing per-frame allocations. `GSDeviceVK.cpp` shrank by about 300 lines. cf523d421 2023-08 “GS/Vulkan: Use push descriptors instead of per-frame allocations”

### pcsx2-272 — Pipeline GPU readback and encoding across frames and threads
Lens: io · Source: PCSX2 · Also: Dolphin, Flycast
Principle: A synchronous readback stalls the CPU until the GPU catches up, and encoding inline stalls the render thread on top of that. Queue the readbacks into a ring of N staging textures, map each one a few frames later, and hand mapped frames to an encoder thread through a condition variable.
Why it is faster: —
Applies elsewhere: pixel-buffer-object ring buffers for screenshots, and the asynchronous capture pipelines in OBS-style recorders.
Watch out: —
Seen in PCSX2: `GSCapture` keeps `std::array<PendingFrame, NUM_FRAMES_IN_FLIGHT * 2>` entries, each a `GSDownloadTexture` moving through the states `Unused → NeedsMap → NeedsEncoding`. A dedicated `s_encoder_thread` waits on `s_frame_ready_cv`, and the OSD shows its CPU usage as "CAP". dedcf21a3 2023-01 “GSCapture: Make readback for capture asynchronous” · 6834367a3 2023-01 “GS: Move video capture encoding onto its own thread” • Also seen in Dolphin (dolphin-216): Frame dumping used to call `glReadPixels` into a `std::vector` and encode on the render thread. Now there is an `m_frame_dump_thread`, two PBOs read back one frame late via `glMapBufferRange`, `glBufferData` runs only when width or height differs, and a `==`/`!=` typo that recreated the dump texture every frame was fixed. d79840078f 2016-10 “Renderer: Threaded frame dumping.” · f6a6cc9c67 2016-10 “OGL: Use PBO for framedump, with async readback.” · 741debe229 2016-11 “OGL: Avoid reallocation of frame dumping PBO.” · 2687c55cf6 2018-04 “Renderer: Only recreate frame dump texture if dimensions differ” • Also seen in Flycast (flycast-127): Render-to-texture copies back to emulated VRAM now `glReadPixels` into `gl.rtt.pbo` (`GL_PIXEL_PACK_BUFFER`, `GL_STREAM_READ`). The data is picked up later by `readAsyncPixelBuffer()` through `glMapBufferRange`. 24d172bd5 2021-04 “gl: use async PBO to copy texture back to vram”

### pcsx2-273 — Merge dirty rectangles into fewer uploads
Lens: gpu-rendering · Source: PCSX2
Principle: Each texture upload has fixed driver and synchronization overhead. Coalesce overlapping or adjacent dirty regions before uploading, so several small transfers become a few large ones.
Why it is faster: —
Applies elsewhere: damage-region coalescing in compositors, and batched `glTexSubImage` calls in UI toolkits.
Watch out: —
Seen in PCSX2: `GSDirtyRectList` lost `GetDirtyRectAndClear`, which popped one rect at a time. It gained an indexed, `const` `GetDirtyRect(index, TEX0, clamp)`, and the texture cache now combines rects before updating the target. The commit says: "Fewer texture uploads makes Intel GPUs happy." f0798f651 2023-02 “GS/HW: Combine dirty rectangles for target updates”

### pcsx2-274 — Prove no overlap before paying for a hazard copy or barrier
Lens: gpu-rendering · Source: PCSX2 · Also: Eigen
Principle: Sampling from the render target being drawn normally needs a copy or a barrier. If the sampled rectangle and the drawn rectangle don't intersect, or the primitives form non-overlapping quads, there is no hazard and both can be skipped.
Why it is faster: —
Applies elsewhere: alias analysis that allows `memcpy` instead of `memmove`, and fine-grained barrier tracking in render graphs.
Watch out: The same test spares a temporary in array code; include strides, and check callers' promises in debug builds.
Seen in PCSX2: When the texture is the RT, `GSRendererHW` now computes `src_rect` from `m_vt.m_min/max.t` and returns early if `m_r.rintersect(src_rect).rempty()`. Separately, draw-list analysis recognizes triangle strips and fans whose triangles pair into non-overlapping quads by checking which side of the shared edge each unshared vertex falls on. Those draws need fewer barriers. 054e0509c 2026-05 “GS/HW: Avoid hazard copy if read and draw don't overlap” · a1173c53d 2026-01 “GS/HW: Reduce barriers in triangle strips/fans.” • Also seen in Eigen (eigen-101): 94e1629a1b 2008-05-22 Lets the caller mark a product as safe for `c += a * b`. The message calls the temporary expensive and useless in such common cases. • a076632bfc 2026-09-19 Marks further products inside the library whose target is separate from the operands. • 889fe797f9 2026-11-15 Avoids product temporaries in updates with permutations and swaps. • 4f9519ab96 2026-12-05 Uses ownership: the comment says that two objects which own their storage share no memory unless they are the same object.

### pcsx2-276 — Stage constant data into device-local memory
Lens: gpu-rendering · Source: PCSX2
Principle: Reading constants directly from CPU-visible upload heaps makes the GPU fetch them over the bus on every access. Write them to the upload buffer, then copy the written range once per batch into a device-local buffer that the shaders read.
Why it is faster: —
Applies elsewhere: staging buffers in Vulkan engines, and "dynamic but static per frame" buffer strategies.
Watch out: —
Seen in PCSX2: `D3D12StreamBuffer::Create(size, gpu_backed_buffer)` now also allocates a `D3D12_HEAP_TYPE_DEFAULT` buffer. `FlushMemory()` issues a `CopyBufferRegion` from `m_current_copy_offset` to `m_current_offset`, and the GPU address points at the default-heap buffer. 0e667a9b0 2026-03 “GS/DX12: Copy constant buffers to default heap”

### pcsx2-277 — Build tables at compile time and size buffers statically
Lens: allocation · Source: PCSX2 · Also: Go
Principle: Tables computed at startup and buffers allocated on the heap add init code, an indirection and a failure path. When their size is fixed, make them `constexpr` arrays and static storage, so they sit in the binary's data section ready to use.
Why it is faster: —
Applies elsewhere: `constexpr` CRC tables, and static arenas in embedded firmware.
Watch out: —
Seen in PCSX2: The SPU2 `PsxRates[160]` are now produced by `constexpr ComputePSXRates()`, and `pcm_cache_data` became a fixed array of `pcm_BlockCount` instead of a `new`. The register table is built by `ComputeRegTable()` from a static original, and the alloc/free code in `spu2.cpp` was deleted. 6426f4432 2023-05 “SPU2: Get rid of dynamic allocations” • Also seen in Go (golang-205): 7b32830f58 2021-04-29 Stores the precomputed table of an elliptic curve in the source; about 88 KB less on the heap, about 77 KB more in the binary. • e5c512520b 2021-07-28 Turns this table into a constant string, because constants can be marked as read-only; the message calls the effect on speed noise.

### pcsx2-278 — Lay out filter coefficients for SIMD multiply-add
Lens: simd · Source: PCSX2
Principle: An FIR filter is a dot product. Store the coefficients as aligned `s16` arrays in tap order, and arrange the interpolation table so the taps for one phase sit next to each other. A few multiply-add and horizontal-add instructions then replace a scalar loop.
Why it is faster: —
Applies elsewhere: polyphase resamplers in audio libraries, and convolution kernels in image codecs.
Watch out: —
Seen in PCSX2: Reverb downsampling and upsampling dropped their `s32` per-tap loops for `alignas(32)` `s16` coefficient arrays, using `GSVector8i` under AVX2. A new `hadds16` wraps `_mm256_hadds_epi16`. The Gaussian interpolation table was reshaped from `interpTable[0x200]` into `interpTable[i][0..3]` so the four terms are contiguous. f29346f0b 2023-10 “SPU2: Optimize reverb resampling” · 6bff6016f 2023-10 “SPU2: Rearrange interpolation table”

### pcsx2-279 — Sync coprocessors at their next event, not on a fixed time slice
Lens: scheduling · Source: PCSX2
Principle: Synchronizing two simulated processors on a fixed small interval forces many context switches that change nothing. Let the secondary processor run until its next scheduled event, or up to a larger cap, and schedule the main CPU's next sync from that point.
Why it is faster: —
Applies elsewhere: conservative time windows in parallel discrete-event simulation, and timer coalescing in OS schedulers.
Watch out: —
Seen in PCSX2: The IOP's next event was previously set to `cycle + 32`. It is now `cycle + iopWaitCycles` (384). The EE runs the IOP when `EEsCycle >= nextIopEventDelta`, replacing the fixed `EEsCycle > 192` threshold, and calls `cpuSetNextEventDelta(iopDelta - psxRegs.iopCycleEE)`. 7fbc63b8e 2023-06 “EE/IOP Sync: Optimize EE/IOP sync for more intelligent syncing”

### pcsx2-281 — Re-check flush conditions only when an input actually changed
Lens: laziness · Source: PCSX2
Principle: If a check that decides whether to flush pending work runs on every incoming command, gate it on cheap change detection: a different primitive class, a dirty-register bit, or the first vertex that actually draws. Defer the full check until one of those triggers.
Why it is faster: —
Applies elsewhere: dirty-flag-driven layout invalidation in UI frameworks, and incremental build systems that check timestamps before hashing.
Watch out: —
Seen in PCSX2: In `GSState`'s GIF packed and REGLIST paths, `CheckFlushes()` now runs only if `!adc`, the primitive class changed, or `DIRTY_REG_XYOFFSET` is set. Otherwise it runs lazily before the first non-skipped `VertexKick`, tracked by a `flushes_checked` flag. ec9e5402c 2023-09 “GS: Reduce unnecessary flushes”

### pcsx2-282 — Bound content-addressed caches by entry count
Lens: memory-layout · Source: PCSX2
Principle: A cache bounded only by age can grow without limit when a workload creates thousands of short-lived unique entries. Add a hard cap on the number of entries and evict the least useful ones in a batch once the cap is passed.
Why it is faster: —
Applies elsewhere: `maxsize` on Python's `lru_cache`, and entry caps on CDN edge caches.
Watch out: —
Seen in PCSX2: The hardware texture hash cache now enforces `MAX_HASH_CACHE_SIZE = 800` in addition to a VRAM budget. Unreferenced entries are collected into `s_hash_cache_purge_list` and removed oldest first, after one game produced more than 16,000 textures. The palette map cap was later cut from 65535 to `MAX_CACHED_PALETES = 4096`. a4e99366f 2023-04 “GS/HW: Put a cap on the hash cache count” · 2fda2d512 2026-03 “GS/HW: Reduce number of cached palettes”

### pcsx2-283 — Use the pointer's sign bit to mark entries that need a handler
Lens: memory-layout · Source: PCSX2
Principle: A software page table can store host pointers and handler IDs in the same word. Tag the handlers by setting the top bit, then the hot path needs only one add and a sign test to choose between a direct access and a callback.
Why it is faster: —
Applies elsewhere: NaN-boxing and pointer tagging in JS engines, and the "present" bit in hardware page tables.
Watch out: —
Seen in PCSX2: `VTLBVirtual` holds `value = host_base - vaddr_page` for RAM, or a handler ID with `POINTER_SIGN_BIT` set. `isHandler(vaddr)` is `(sptr)(value + vaddr) < 0` and `assumePtr(vaddr)` is `value + vaddr`, so one add serves both the test and the address. Handlers come from a `RWFT[5][2][128]` table indexed by width and direction. current code: pcsx2/vtlb.h

### pcsx2-288 — Look up compiled variants by a packed key, falling back to a move-to-front list
Lens: algorithms · Source: PCSX2 · Also: Git
Principle: When most lookups match on a few key fields, pack those fields into one 64-bit word and scan a vector comparing single integers. Keep the full-state comparison for the rare cases that need an exact match, and move each hit to the front of that list.
Why it is faster: —
Applies elsewhere: polymorphic inline caches, and self-organizing lists for small symbol tables.
Watch out: In an open-addressed table, swap a found item with the one in its home slot; lookups then write, so threads need a lock.
Seen in PCSX2: `microBlockManager::search` scans `quickLookup`, a vector of `{pBlock, quick}`, comparing against `pState->quick64[0]`, with constant-propagation checks on `vi15`. If `needExactMatch` is set, it walks `fBlockList` with `compareState()` and relinks the hit to the head of the list. current code: pcsx2/x86/microVU.h • Also seen in Git (git-089): 9a414486d9 2013-05-01 Swaps a found object to the slot where its search started. A listing of all objects fell from 2.24 to 1.86 s (-17%). The message proves that no other entry becomes unreachable: slots are exchanged, never emptied. • 9f36c9b7f7 2013-09-10 Replaces the division of the hash, the first bytes of the id, by a mask, since the table size is a power of two. The share of time in this lookup fell from 27.5% to 24.1%.

### pcsx2-289 — Store hash chains as contiguous arrays ended by a sentinel
Lens: lookup-tables · Source: PCSX2
Principle: A linked hash chain costs a cache miss per hop. Store each bucket as a cache-line-aligned array of entries ending in an all-zero sentinel. A lookup then scans linearly through memory the prefetcher can follow, and needs no bounds check.
Why it is faster: —
Applies elsewhere: open-addressing and bucketized cuckoo tables, and SwissTable's group probing.
Watch out: —
Seen in PCSX2: In the VIF unpack JIT cache, `HashBucket::find` loops `chainpos++` comparing `key0`/`key1` until it reaches `startPtr == 0`. `add()` grows the array with `pcsx2_aligned_realloc(..., 64, ...)`, and the source comment says "64B align to reduce cache miss penalty in `find`". current code: pcsx2/Vif_HashBucket.h

### pcsx2-290 — Use a single-producer ring with indices on separate cache lines
Lens: concurrency · Source: PCSX2 · Also: KFR, mGBA, ares, DuckStation
Principle: To stream commands from one thread to another, use a power-of-two ring buffer. The producer owns the write index and the consumer owns the read index, each on its own cache line to avoid false sharing. Acquire/release ordering on those indices replaces locks.
Why it is faster: —
Applies elsewhere: the LMAX Disruptor, io_uring submission and completion queues, and audio callback FIFOs.
Watch out: —
Seen in PCSX2: MTGS declares `alignas(__cachelinesize) std::atomic<unsigned int> s_ReadPos` and `s_WritePos`, and its consumer loop runs `while (s_ReadPos.load(relaxed) != s_WritePos.load(acquire))`. MTVU uses the same pattern: a 16 MB `buffer[]` whose size must be a power of two, with `m_ato_read_pos`, `m_ato_write_pos` and a thread-local `m_read_pos`, each cache-line aligned. current code: pcsx2/MTGS.cpp, pcsx2/MTVU.h • Also seen in KFR (kfr-048): da1d09a 2017-04-04 Added a single-producer single-consumer ring with padding between cursors and block copies in at most two parts. • dba19ac 2026-08-06 Switched to 64-bit cursors with explicit cache-line alignment, and expressed ordering as acquire loads and release stores on the cursors instead of separate fences. • Also seen in mGBA (mgba-234): `RingFIFO` moves its pointers with `ATOMIC_LOAD_PTR`/`ATOMIC_STORE_PTR`. It carries the threaded video proxy's register, VRAM and OAM writes, and the `mVideoProxyBackend` commands. current code: src/util/ring-fifo.c, src/feature/video-logger.c, src/gba/extra/proxy.c • Also seen in ares (ares-159): `queue_spsc<T[Size]>`: `size() = (_write - _read) % (2*Size)`, and the write index cycles through [2·Size, 4·Size). `await_read`/`await_write` spin with `spinloop()`. The PS1 GPU renderer thread consumes `queue_spsc<Render[65536]>`. current code: nall/nall/queue/spsc.hpp • Also seen in DuckStation (duckstation-345): `VideoThread` has a 16 MB `command_fifo_data` (`COMMAND_QUEUE_SIZE`), an `ALIGN_TO_CACHE_LINE std::atomic<u32> command_fifo_write_ptr`, and a separate `command_fifo_read_ptr`. `WakeThreadIfSleeping()` avoids a syscall when the consumer is still spinning, and `SyncThread(spin)` handles the producer-side wait. current code: src/core/video_thread.cpp

### pcsx2-291 — Build a spin-then-sleep work semaphore on one atomic state word
Lens: concurrency · Source: PCSX2
Principle: Keep the worker's spinning, sleeping or running state and a pending-work count in a single atomic integer. Notifying the worker is then one `fetch_add`, and only the sleeping case needs a kernel post. Waiters spin briefly before falling back to a kernel semaphore.
Why it is faster: —
Applies elsewhere: futex-based mutexes, and Go's runtime parking with a spinning phase.
Watch out: —
Seen in PCSX2: In `WorkSema`, `NotifyOfWork()` is `if (m_state.fetch_add(2, release) == STATE_SLEEPING) m_sema.Post();`. The states are `SPINNING = -2`, `SLEEPING = -1` and `RUNNING_N >= 0`, with a `STATE_FLAG_WAITING_EMPTY` bit. A comment says to "optimize states for fast NotifyOfWork". `WaitForEmptyWithSpin()` calls `ShortSpin()` until `SPIN_TIME_NS` passes and then sleeps on `m_empty_sema`. current code: common/Threading.h, common/Semaphore.cpp • Also seen in PCSX2 (pcsx2-209): The software renderer's `GSJobQueue` worker now keeps draining while `waited < SPIN_TIME_NS`, accumulating `ShortSpin()`, and `Wait()` spins on `IsEmpty()` before blocking. `Threading::WorkSema` has states `STATE_SPINNING`/`SLEEPING`/`RUNNING_N` and `WaitForWorkWithSpin`. It replaced `Semaphore` plus two ring-buffer mutexes in MTGS and `SysThreadBase`. c3e5b4225 2021-03 “GSdx:SW: Prevent thread ping-pong in software renderer sync” · d73373095 2022-03 “Common: Add WorkSema” · 1a0a0423e 2022-03 “Core: Switch MTGS and SysThreadBase to WorkSema”

### pcsx2-293 — Split rasterization by interleaved scanline bands, fed from a ring-buffer heap
Lens: concurrency · Source: PCSX2 · Also: ggml Vulkan
Principle: Give each thread every Nth band of scanlines, so the load stays balanced without locking pixels and every thread can process the same primitive list. Allocate the shared per-draw data from a ring-shaped heap that one producer writes and many consumers free roughly in order, so per-draw allocation stays cheap.
Why it is faster: —
Applies elsewhere: sort-middle tiled rendering, and arena or region allocators for per-frame data.
Watch out: Measured: 0.6x of whole bands when the triangles are spread evenly. It fits any sum that does not depend on the order; dear blocks spaced by the thread count all fall to one thread.
Seen in PCSX2: `GSRasterizerList` keeps a `m_scanline` ownership table (`m_thread_height` rows per band) and `GSJobQueue<GSRingHeap::SharedPtr<GSRasterizerData>, 65536>` workers. `IsOneOfMyScanlines()` gates the work for each primitive. `GSRingHeap` is documented as "A ring buffer pretending to be a heap… one producer… multiple consumer threads". current code: pcsx2/GS/Renderers/SW/GSRasterizer.h, pcsx2/GS/GSRingHeap.h • Also seen in ggml Vulkan (ggmlvk-044): c06699f5a6 2026-12-10 Lets each workgroup of a split attention take every n-th block of keys, because a sliding window leaves most contiguous ranges completely masked. Enabled on AMD RDNA3 for the path with the first cooperative matrix extension. The message gives no figures.
Where it doesn't help: if every sixth block is dear and six threads take single blocks in turn: one range for each thread ran 3.3-5.3x faster • for 100,000 short blocks of the same cost, in bands of 16: one range for each thread ran 1.22-1.29x faster

### pcsx2-295 — Select vector operations from template-constant masks
Lens: simd · Source: PCSX2 · Also: ispc
Principle: When a write mask is a template parameter, the blend instruction can be chosen at compile time. An all-zero mask is a no-op, an all-ones mask is a plain store, a halfword mask is a cheap 16-bit blend, and only arbitrary masks fall back to byte blends.
Why it is faster: —
Applies elsewhere: `if constexpr` dispatch in Eigen and xsimd, and specialization on known strides in BLAS kernels.
Watch out: A mask known to select only the leading lanes becomes a plain store of a narrower vector instead of a masked one.
Seen in PCSX2: `GSVector8i::smartblend<mask>` returns `*this` for 0 and `a` for `0xffffffff`, uses `blend16<0x55>`/`<0xaa>` for `0x0000ffff`/`0xffff0000`, and handles other masks byte by byte. `GSBlock::WriteColumn32<i, alignment, mask>` swizzles two rows with `acbd()` and `sw64()`, then stores through `smartblend<mask>`. current code: pcsx2/GS/GSVector8i.h, pcsx2/GS/GSBlock.h • Also seen in ispc (ispc-026): 562d61caff 2012-01-04 Adds a pass for masked loads: a mask with all lanes on becomes a plain load, a mask with all lanes off removes it. • 66c8e1d40a 2024-03-07 Adds a pass that finds masked stores and loads whose first half is on and second half is off, and replaces them with narrow plain ones, plus a shuffle for loads. According to the message this avoids extra spills and lets the back end use narrower registers.

### pcsx2-296 — Index cached surfaces by memory page
Lens: lookup-tables · Source: PCSX2 · Also: DuckStation
Principle: To find which cached textures a memory write invalidates, keep one list of surfaces per page of guest memory. A write then visits only the pages it touches, instead of testing every cached surface for overlap. Index-based intrusive lists keep insertion and removal O(1) without pointer invalidation.
Why it is faster: —
Applies elsewhere: reverse maps from page to VMA in OS kernels, and spatial hash grids for collision broad-phase.
Watch out: A hash of the contents (pixels and palette) lets an invalidated texture be used again when nothing has really changed.
Seen in PCSX2: `SourceMap` holds `std::array<FastList<Source*>, GS_MAX_PAGES> m_map` plus an `unordered_set` of all surfaces. `FastList` elements link through `u16 next_index` and `prev_index` into one growable buffer, and its iterators are "index based, not pointer based", so they survive `Grow()`. current code: pcsx2/GS/Renderers/HW/GSTextureCache.h, pcsx2/GS/Renderers/Common/GSFastList.h • Also seen in DuckStation (duckstation-344): In `GPUTextureCache`, each `PageEntry` holds `TList<Source> sources` and `TList<VRAMWrite> writes`. `HashCacheKey{texture_hash, palette_hash, mode}` maps to a `HashCacheEntry` with an age for eviction. `ListPrepend`, `ListMoveToFront` and `ListUnlink` are `ALWAYS_INLINE_RELEASE` intrusive-list helpers. VRAM write tracking uses dirty rectangles (`m_vram_dirty_draw_rect`, `m_vram_dirty_write_rect`) to flag texture-page overlap. current code: src/core/gpu_hw_texture_cache.cpp, src/core/gpu_hw.cpp

### pcsx2-298 — Cache pipeline objects under a packed state selector
Lens: gpu-rendering · Source: PCSX2 · Also: Flycast, mGBA, ncnn Vulkan
Principle: Creating GPU pipeline objects is expensive. Pack every state that affects the pipeline into a fixed-size POD key, hash it, and keep the compiled pipelines in a map, backed by an on-disk pipeline cache that survives across runs.
Why it is faster: —
Applies elsewhere: PSO caches in Unreal and other game engines, and `VkPipelineCache` serialization.
Watch out: Look up handles such as uniform locations once at the start as well.
Seen in PCSX2: Vulkan uses `std::unordered_map<PipelineSelector, VkPipeline, PipelineSelectorHash> m_tfx_pipelines`. The selector is asserted to be 32 bytes, and `PipelineSelectorHash` runs `HashCombine` over `vs.key`, `ps.key_hi/lo`, `dss`, `cms`, `bs` and `key`. `VKShaderCache` persists compiled shaders and the pipeline cache. current code: pcsx2/GS/Renderers/Vulkan/GSDeviceVK.h, pcsx2/GS/Renderers/Vulkan/VKShaderCache.h • Also seen in Flycast (flycast-219): `PipelineManager::GetPipeline` computes `u64 pipehash = hash(listType, sortTriangles, &pp, gpuPalette, dithering);`, which ORs Gouraud, Offset, Texture, ShadInstr, blend factors, depth mode, cull mode, palette mode and Naomi 2 flags into fixed bit positions. It returns the cached `vk::Pipeline` or calls `CreatePipeline`. Modifier-volume and depth-pass pipelines have their own small keys. current code: core/rend/vulkan/pipeline.h • Also seen in mGBA (mgba-127): Each shader got a VAO over a shared VBO, and its uniform locations are cached at compile time. Previously client-side vertex arrays were respecified on every draw. ee6cd3640 2019-05 “OpenGL: Use VAOs” · 90c656961 2018-09 • Also seen in ncnn Vulkan (ncnnvk-008): 164273de61 2020-07-04 Added a pipeline cache with a digest over shader, option bits, constants and local size. Each network creates its own by default, and a caller can pass one through the options to share it between networks. The present digest also includes the subgroup size. No timing is given.
