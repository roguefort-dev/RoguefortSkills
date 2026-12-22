# zlib-ng — technique cards (29)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### zlibng-NNN " zlibng.md

### zlibng-004 — Replace a heap by sorted input plus a queue when new items appear in rising order
Lens: algorithms · Source: zlib-ng
Principle: In a merge process where every new item is at least as large as the ones before it, new items form a sorted queue by themselves. Sort the initial items once, then the minimum is always at the head of one of two queues.
Why it is faster: Each heap operation costs a logarithmic number of steps with unpredictable branches. The two-queue form needs one comparison per extraction, and the initial sort of small integer keys is a linear counting sort.
Applies elsewhere: Web / backend: Merging event streams that each arrive in time order. • Native / systems: Huffman and optimal-merge construction, timers with a constant timeout (append only). • Audio / DSP / graphics: Entropy code construction per block in codecs. • Embedded: Two small arrays instead of a heap, with bounded time.
Watch out: The argument needs non-negative keys and a combining step that never yields less than its inputs. Watch for overflow of the summed key. Ties must be resolved by a fixed rule if the output has to be reproducible.
Seen in zlib-ng: 1a5bf164 2026-08-10 Replaced the heap in Huffman tree construction with a counting sort and a two-queue merge; output is identical because the order is total. • 893c0fb5 2026-08-10 Counts the digits for both sort passes during the scan that collects the symbols. • 37ccc804 2026-08-10 Skips the second pass when the histogram shows that all high bytes are zero.

### zlibng-005 — Use the order in which nodes were created instead of recording a visiting order
Lens: algorithms · Source: zlib-ng
Principle: If every parent is created after its children, a loop over the indexes from last to first visits parents before children. No stack, recursion or list of the traversal is needed.
Why it is faster: It drops the writes and the memory of the recorded order and turns the walk into a linear scan, which the hardware prefetches.
Applies elsewhere: Web / backend: Bottom-up aggregation over a component or category tree stored as an array. • Native / systems: Expression trees in compilers, dominator information, arena-allocated syntax trees. • Audio / DSP / graphics: Scene graphs stored parents first: one forward pass updates all transforms. • Embedded: No recursion, therefore a known stack depth.
Watch out: Insertions and re-parenting break the order, so either renumber or restrict this to build-once structures.
Seen in zlib-ng: 534dd5e0 2026-10-03 Derived the walk order from the creation order and dropped a 2.3 KiB array from the stack. • a0d35874 2026-10-03 Moved the remaining queue buffers (2.3 KiB per tree) from the stack into the long-lived state.

### zlibng-006 — Compute the size of each output form from counts, then produce only the best one
Lens: algorithms · Source: zlib-ng
Principle: When several encodings are possible, their exact sizes often follow from a histogram and the code lengths. Compare the numbers first and encode once.
Why it is faster: A size is a sum over a few hundred symbol classes, independent of the block length. Trial encoding costs a full pass per variant and a buffer to hold it.
Applies elsewhere: Web / backend: Choose between compressed, delta or raw responses from known sizes. • Native / systems: Column encodings in databases (dictionary, run length, plain) chosen from statistics. • Audio / DSP / graphics: Codec tools: pick the codebook or predictor by estimated bits. • Embedded: Avoids a second output buffer.
Watch out: The formula must include all headers and extra bits exactly, or the estimate drifts from the real output. Counting itself must be cheap; here it happens while the symbols are recorded.
Seen in zlib-ng: bcf78a20 2011-09-09 The first import tracks the total bit length for the block's own code and for the fixed code while the tree is built, and decides between dynamic, fixed and stored blocks before writing.

### zlibng-008 — Zero only the part of a buffer that a read could reach, and remember how far you got
Lens: laziness · Source: zlib-ng
Principle: If a scan may read slightly beyond the valid data, those bytes must be defined, though their value is irrelevant. Keep a high-water mark of what has ever been written and clear only the next small margin.
Why it is faster: Clearing the whole buffer costs time and touches pages that a short job never uses. With the mark, every byte is initialised at most once, and long streams soon need no clearing at all.
Applies elsewhere: Web / backend: Growing a WebAssembly heap region without clearing it again. • Native / systems: Arena allocators and parsers with padding rules that need defined bytes after the input. • Audio / DSP / graphics: Clear only the next block of a delay line, not minutes of memory. • Embedded: Shorter start-up when large buffers need not be cleared.
Watch out: The margin must cover the longest possible over-read. If data can shrink, the mark must not go down. Memory from the system may already be zero.
Seen in zlib-ng: f6194ef3 2011-09-09 zlib 1.2.3.4 keeps a high-water mark and zeroes at most a maximum match length beyond the data, because the match routines read ahead of it.

### zlibng-010 — Combine partial results with precomputed power operators
Lens: amortization · Source: zlib-ng · Also: Abseil
Principle: To join the checksums of two pieces, the first must be advanced over the length of the second. Advancing by n steps is a linear operator; store the operators for the powers of two and apply those selected by the bits of n.
Why it is faster: Linear work in the length becomes one operation per set bit. If many pieces have the same length, a single operator can be computed once and reused, which leaves one application per piece.
Applies elsewhere: Web / backend: Parallel or resumable uploads: hash the parts separately, then merge. • Native / systems: Jump-ahead for random generators, parallel compression, incremental file checksums. • Audio / DSP / graphics: Skipping oscillators or noise generators ahead for parallel rendering. • Embedded: Checking a firmware image in pieces that arrive out of order.
Watch out: Requires a linear state transition. An operator is valid only for its exact length, so keep it together with that length. Remove initial and final inversion before advancing the state, and restore them afterwards.
Seen in zlib-ng: 9a143bb4 2018-11-02 Added tables for combining checksums; the message says it is faster by a factor of 200. • cc36e352 2018-11-04 Added a function pair that builds the operator for a length once and applies it to many checksums. • a6155234 2022-05-24 The later interleaved CRC also simplified the combination and works with a precomputed operator. • Also seen in Abseil (abseil-016): 57abc0ee3f 2025-07-24 Lets the multiplication carry an extra constant factor that the table cancels out, which removes several instructions; the lowest four bits of the length are handled with plain steps. • 4b34e19765 2023-01-17 Shows algebraically that removing a suffix needs only an XOR and one backward shift instead of a forward shift. • ff5644bb34 2022-12-11 Stores checksums per chunk of a segmented string, so that changes at the ends do not force a full recomputation.

### zlibng-011 — Give a sliding buffer extra room so that it has to be shifted rarely
Lens: amortization · Source: zlib-ng
Principle: When a buffer must keep the last W items, a capacity of 2W means a shift after every W new items. A larger fixed capacity makes shifts rarer without changing which items are visible.
Why it is faster: Each shift copies the history and rewrites every index that points into it, a cost independent of how much new data arrived. Dividing it by a larger stride makes it negligible, which matters most when the window is small compared with the index tables.
Applies elsewhere: Web / backend: Log viewers and streaming parsers: discard consumed text in large steps, not per message. • Native / systems: Tokenizer buffers, network receive buffers, sliding-window statistics. • Audio / DSP / graphics: Delay lines and filter histories: write into a long linear buffer and move the history once per many blocks. • Embedded: Trade spare RAM for fewer copies, or use a ring buffer if contiguous access is not needed.
Watch out: A larger buffer can leave the L1 cache, so stop at a size that still fits. Behaviour tied to the moment of refilling may change results; a19b0fdc was needed for that.
Seen in zlib-ng: 7166b8cf 2026-09-04 Keeps at least 32K of buffer for small windows and slides by the largest possible multiple, so a slide happens about once per 28K of input. 30-64% faster with the smallest window and 3-15% with a 4K window; the two largest window sizes are unchanged. • a19b0fdc 2026-09-15 Kept refilling at the old rhythm, so that decisions tied to the refill points, and therefore the output, stay the same.

### zlibng-014 — Use a small first-level table for the likely keys and enlarge it only when the data pays for it
Lens: lookup-tables · Source: zlib-ng
Principle: Short codes are the frequent ones. A first-level table indexed by few bits resolves them in one step, and a second level catches the rare long keys. Choose the first-level size from the statistics of the current data, not as a constant.
Why it is faster: A full-depth table costs build time and cache for entries that are hardly used; a table that is too small sends many symbols to a second dependent load. The right size depends on how much of the probability mass has long codes.
Applies elsewhere: Web / backend: Routing: a direct array for common ids or status codes, a map for the rest. • Native / systems: Page tables, IP prefix lookup, Unicode property tables, allocator size classes. • Audio / DSP / graphics: Huffman decoding in audio and image codecs; waveshaper tables with a fine zone and a coarse zone. • Embedded: Keep level one in fast RAM and the overflow level in flash.
Watch out: The maximum table size must be recomputed for every new root size, or a crafted input overflows the buffer. Building the table is part of the cost, which matters for short blocks.
Seen in zlib-ng: bcf78a20 2011-09-09 The first import (zlib 0.71, inftrees.c) explains the trade: the most common codes are the shortest, so a short table that points to subsidiary tables balances build time against decode time. • 2d110b17 2022-08-22 Raised the root sizes to 10 and 9 bits. The table array grew by 1920 bytes (33%) for a small gain; small files are unaffected because the root is limited by the longest code in use. • 6143f54a 2026-11-21 Went to 11 bits for literals only when the code lengths show it pays, weighing the code space above the threshold. About 10% on the osdb file and 5% on mr, for 4032 more bytes of table.

### zlibng-015 — Repeat the test for the most common symbol inline while one refill still covers it
Lens: branching-fast-paths · Source: zlib-ng
Principle: If one kind of symbol dominates, handle several of them in straight code before returning to the general loop. The bit budget of a single refill tells you how many can be decoded safely.
Why it is faster: Each inlined test gets its own branch-predictor entry and skips the loop overhead and the refill. Runs of the common symbol then cost only a lookup, a store and a shift each.
Applies elsewhere: Web / backend: Tokenizers and JSON parsers: loop over plain characters in line, leave for escapes. • Native / systems: UTF-8 decoding with an ASCII fast path, varint decoding with a one-byte fast path. • Audio / DSP / graphics: Coefficient decoders where zero or small values dominate. • Embedded: Protocol parsers with a dominant frame type; keep the inline copies few to protect flash size.
Watch out: The two loops stop at slightly different points if the end condition falls inside a group, so reserve the margin before entering. Each copy costs instruction cache; two or three were enough here.
Seen in zlib-ng: 6a74e929 2022-08-22 Added a literal fast path that decodes up to two extra literals before the general symbol handling. • 56b8a0d4 2025-12-28 Consumed the bits before the literal branch, because every path consumes them anyway. • 21b9fe0f 2026-01-16 Placed the jump target after the literal test on the path where the code is already known not to be a literal.

### zlibng-017 — Remove the "is there anything to do" test when doing nothing is already correct
Lens: branching-fast-paths · Source: zlib-ng
Principle: If an operation with a zero argument has no effect, the guard in front of it adds only a branch. Let the zero case fall through, or move the check to the single caller that can pass zero.
Why it is faster: The removed branch no longer uses predictor capacity and cannot mispredict; the work that replaces it is one or two cheap operations.
Applies elsewhere: Web / backend: Skip "if list is empty" in front of a loop that already handles it. • Native / systems: Zero-length copies, zero shifts, adding a zero offset. • Audio / DSP / graphics: Adding a gain or offset of zero is cheaper than testing for it per sample. • Embedded: Always write the register value instead of comparing first, if the write has no side effect.
Watch out: Zero is not always harmless: a shift by the full word width is undefined, a zero offset on a null pointer is undefined in C, and count - 1 wraps. Keep the guard if the guarded work is expensive and zero is common. Measured for this catalogue on a Ryzen 9 7900X: with an easily predicted zero test it ran at 0.55x to 0.73x of the guarded version.
Seen in zlib-ng: bcb1d58c 2020-08-13 Dropped the test for zero length-extra bits, since every step is a no-op at zero. About 0.8% faster decoding. • dd753715 2020-08-18 Moved the count == 0 check out of the shared insertion routine into the only caller that passes zero. • 5b5677ab 2020-08-19 With that check gone, the function could also return its last value without a final comparison. • 51598c91 2026-03-12 Tested the reject conditions at the call site, before making the call.

### zlibng-021 — Start the next table lookup with the bits you already hold, then refill
Lens: cpu-microopt · Source: zlib-ng
Principle: In a decode loop, order the work so that the long-latency table load does not wait for the input load. If every path leaves enough bits for one lookup, the lookup can be issued first and the refill can run beside it.
Why it is faster: Refill then lookup is a chain: input load, shift, mask, table load, shift. Moving the refill behind the lookup lets two loads overlap in an out-of-order core, which removes one load latency from the critical path of each symbol.
Applies elsewhere: Web / backend: Interpreters and state machines: fetch the next handler before finishing the bookkeeping of the current one. • Native / systems: Hash probing, B-tree descent and VM dispatch, where the next address is known before the current step ends. • Audio / DSP / graphics: Entropy decoders for audio and video, and table-driven oscillators that can fetch the next sample early. • Embedded: Little gain on an in-order core without a non-blocking cache; there, schedule loads apart from their users.
Watch out: The held-bits invariant must hold on every path into the loop top, including rare long-code paths; write it down and assert it. Compilers may reorder the load back behind the refill, so check the generated code. Measured for this catalogue on a Ryzen 9 7900X: in a native build with codes of 1 to 11 bits it gained only 1.04x; the baseline build gained 1.25x.
Seen in zlib-ng: 5d431fdc 2026-07-02 Moved every refill behind the next table lookup and kept enough bits (at least one root-table index) across all paths. On Apple Silicon the raw inflate benchmark went from 139 to 121 us per MB (-13.1%), and decoding of source files from 919 to 1042 MB/s (+13.4%).

### zlibng-022 — Copy two chunks per iteration with both loads before both stores, only for data with long copies
Lens: cpu-microopt · Source: zlib-ng
Principle: Unroll a copy loop by two and group the loads and the stores. Pick this wider version per block from a statistic you already have, so short copies are not burdened.
Why it is faster: Adjacent loads and adjacent stores can pair into wider memory operations, and the loop runs half as often. For short copies the second chunk is waste, so one decision outside the hot loop selects the version.
Applies elsewhere: Web / backend: Batch copying of rows: choose the bulk path from the average row size known in metadata. • Native / systems: Copy loops in databases and allocators, where a size histogram is available. • Audio / DSP / graphics: Block copies between interleaved buffers with a fixed large frame size. • Embedded: Use multi-register load and store instructions for blocks above a threshold.
Watch out: Loads before stores is only correct when source and destination are at least two chunks apart. The generic C build opted out, because the wide copy could be up to 4x slower there from store-forwarding trouble.
Seen in zlib-ng: c6bb771d 2026-11-20 Copies two chunks per iteration with loads first: -3.6% geometric mean over the Silesia corpus on Apple M5, -10% on xml. A flag derived from the block's length codes sends blocks without matches over 34 bytes to the single-chunk version, which recovered a 3-7% regression on DNA data.

### zlibng-024 — Break a serial state update into interleaved streams that are merged at the end
Lens: cpu-microopt · Source: zlib-ng
Principle: If a state transition is linear, the message can be split into N interleaved streams of words. Each stream advances its own state over N words at a time, and the states are combined at the end with the ordinary step.
Why it is faster: The plain form does one table lookup after another, each waiting for the previous. Independent streams let the core run the lookups of several streams in parallel, limited by load ports instead of load latency.
Applies elsewhere: Web / backend: Hashing large uploads in script: process several lanes and merge. • Native / systems: CRC, polynomial hashes, linear random generators with jump-ahead. • Audio / DSP / graphics: Recursive filters rewritten with a look-ahead step. • Embedded: Each stream needs its own step tables, so weigh flash and cache against speed.
Watch out: Works only for linear (or otherwise mergeable) updates, not for cryptographic hashes. The extra tables take cache from other code. Short inputs should skip the split. Measured for this catalogue on a Ryzen 9 7900X: where a carry-less multiply is available, folding was 1.3x to 2.9x faster at 300 bytes and 3.1x to 6.7x from 8 KiB.
Seen in zlib-ng: a6155234 2022-05-24 Brought in the interleaved method of Kadatch and Jenkins from zlib; the message gives a factor of 1.5 to 3. The current source uses five streams, chosen by benchmarks on several processors. • 8c945465 2022-05-09 Switched 64-bit PowerPC to 8-byte words for this code.

### zlibng-025 — Process a few items first so that the main loop can use aligned access
Lens: cpu-microopt · Source: zlib-ng
Principle: Handle the first elements one by one until the read pointer is aligned, then run the vector loop with aligned loads. If the input is too short to profit, accept one unaligned step.
Why it is faster: On older cores unaligned vector loads are slow, and loads that cross a cache line cost twice everywhere. An aligned load may also be merged into the arithmetic instruction.
Applies elsewhere: Web / backend: Not controllable from script, apart from aligned offsets in WebAssembly memory. • Native / systems: Checksum and scan loops that must also run on old or small cores. • Audio / DSP / graphics: Allocate audio and image buffers aligned, so no peeling is needed. • Embedded: Mandatory on cores that fault on unaligned access.
Watch out: On modern large cores the extra scalar steps can cost more than they save. Only one of several pointers can be aligned this way.
Seen in zlib-ng: cd37e12f 2022-02-05 Scalar steps up to alignment and a reduced first block for the SSE checksum: 44-50% faster in the unaligned worst case. The message says it no longer matters after Nehalem. • ff554565 2022-01-23 Aligned loads when the table is aligned, more than 50% faster on CPUs before Nehalem, plus 5-7% from unrolling by two. • f921e202 2025-12-12 Replaced an unaligned sliding window over 32 bytes with an aligned 256-byte table, for older x86 and small ARM cores. • f6e28fb1 2025-11-21 Aligned loads that the compiler can fold into the operation.

### zlibng-027 — Write a small record with one wide store and unroll a replicated fill
Lens: cpu-microopt · Source: zlib-ng
Principle: If a record of a few bytes is copied to many slots, combine its fields once into an integer. Then store that integer, several slots per iteration with addresses computed from the same base.
Why it is faster: Three narrow stores become one, and the addresses in the unrolled body do not depend on each other, so the core can start them together. The loop test runs a quarter as often.
Applies elsewhere: Web / backend: Fill a 32-bit view of an RGBA buffer instead of four bytes per pixel. • Native / systems: Table construction, page-table fills, hash-table initialisation. • Audio / DSP / graphics: Filling pixels, vertices or stereo frames. • Embedded: Write a peripheral's configuration as one register access.
Watch out: The packed word must match the memory layout on both byte orders. Reading a field right after a wide store is fine, but reading a wide word after narrow stores can stall.
Seen in zlib-ng: e5638594 2026-05-11 Did this when replicating entries of the decode tables, about 1-5% faster. • 666581bb 2014-04-20 Wrote a 16-bit value with one store instead of two byte stores with a counter update each, 0-3% faster.

### zlibng-029 — Enable a specialised routine only where it is faster, not wherever it runs
Lens: cpu-microopt · Source: zlib-ng
Principle: An instruction may exist on a CPU and still be slow, for example with one execution unit instead of several. Decide from measured throughput per CPU family, and require every sub-feature the routine really uses.
Why it is faster: An unrolled, folded kernel is fast only if the core can start several of its key instructions per cycle. With a single unit it merely does more work for the same rate.
Applies elsewhere: Web / backend: Benchmark at start-up before choosing GPU, worker or main-thread processing. • Native / systems: Hardware gather, wide vectors with frequency effects, crypto instructions. • Audio / DSP / graphics: Choose the FFT or convolution kernel by a short measurement on the device. • Embedded: Check whether an accelerator beats the CPU including its set-up time.
Watch out: Model lists age and need care for new CPUs, so prefer a sensible default for unknown ones. On mixed-core systems the answer depends on the core.
Seen in zlib-ng: e2ecd266 2025-12-07 Uses the wide carry-less multiply CRC only on ARM cores with several multiply units, identified by a list of part numbers. • 2c613c02 2026-07-22 Took the Neoverse N2 off that list: it starts one such multiply per cycle, the same rate as its CRC instruction. • be937644 2025-10-04 Leaves out the copying variant of a checksum, since it was faster only on the small cores. • 1a15c4b2 2024-05-14 Tests all needed AVX-512 subsets, after a processor with only some of them hit illegal instructions. • 429bc4f5 2022-01-18 The opposite correction: dropped an allow list for AVX-512 once the code proved better on every CPU tested.

### zlibng-031 — Hash a short key with one load, one multiply and one shift
Lens: cpu-microopt · Source: zlib-ng
Principle: Read the whole key as an integer, multiply by a large odd constant and take the top bits as the bucket. No state has to be carried from key to key.
Why it is faster: The top bits of the product depend on all key bits, so distribution is good. One load, one 3-4 cycle multiply and one shift are fully pipelined; an incremental hash forms a chain from position to position and forces every position to be visited.
Applies elsewhere: Web / backend: Bucketing integer ids in a typed-array hash map (use a 32-bit integer multiply in JavaScript). • Native / systems: Hash tables for integers, LZ matchers, bloom filters, sharding by id. • Audio / DSP / graphics: Spatial hashing of grid cells in shaders and particle systems. • Embedded: One hardware multiply on most 32-bit cores; no table needed.
Watch out: Take the high bits, not the low ones. It is not resistant to chosen keys. A longer key misses matches shorter than the key. A larger table costs cache and reset time.
Seen in zlib-ng: 07207681 2020-04-30 Replaced the shift-and-XOR rolling hash with a multiplicative hash and dropped the hash state from the struct. • d306c75d 2013-07-18 Began hashing 4 bytes instead of 3 for some levels, which shortens the candidate chains and improves each entry. • 51735a59 2026-07-13 Shifting by 32 minus the table bits makes the following mask unnecessary. • 2c870351 2025-11-28 Reused the 4 bytes already loaded by the caller, saving two reads. • cbc3962b 2020-08-21 Enlarged the table from 15 to 16 bits; the message calls the gain good and says it usually also improves compression. • 9953f12e 2024-02-21 Dropped the CRC-instruction hash, because calling it through the function table cost more than it saved.

### zlibng-033 — Sum many small values inside one ordinary integer register
Lens: cpu-microopt · Source: zlib-ng
Principle: Split a word of packed bytes into even and odd positions, so each value gets a wider lane, and add whole words. The lanes accumulate side by side until just before they could overflow; then they are folded together.
Why it is faster: One 64-bit addition does the work of four to eight small ones, on any CPU and without vector instructions. It also avoids the cost of moving data to vector registers for short inputs.
Applies elsewhere: Web / backend: Counting or summing bytes in runtimes that offer 64-bit integers but no SIMD. • Native / systems: Population counts, byte histogram totals, ASCII checks. • Audio / DSP / graphics: Averaging packed 8-bit pixels, mixing low-resolution channels. • Embedded: Two 16-bit lanes in a 32-bit register on cores without DSP instructions.
Watch out: The chunk limit follows from the maximum value per lane and step; exceeding it corrupts the neighbouring lane silently. A platform with fast vector units does better with them. Measured for this catalogue on a Ryzen 9 7900X: on 20 bytes it ran at 0.77x to 0.87x of the plain loop.
Seen in zlib-ng: 829dd1af 2026-03-15 Scalar checksum with even and odd bytes in four 16-bit lanes, prefix sums and a multiply-shift reduction, in chunks of at most 184 bytes, based on the FFmpeg version. On an M3, 4 MB went from 1,131,242 to 232,708 ns (-79.4%) and 64 bytes from 20 to 6 ns. • d580e499 2026-03-19 Follow-up that handles alignment for this loop. • 9fe701c4 2026-11-27 The same lane idea for a saturating subtraction of four 16-bit values per word: 2.5x with Clang and 4.7x with GCC on the 32K table.

### zlibng-034 — Eliminate leading words with a sparse multiple instead of a lookup table
Lens: cpu-microopt · Source: zlib-ng
Principle: Adding any multiple of the divisor leaves a remainder unchanged. With a multiple that has few terms, each input word can be cancelled by XORing shifted copies of itself into later words, and only a short rest needs the normal calculation.
Why it is faster: Shifts and XORs run on any register width, several per cycle, and touch no table. It suits machines without a carry-less multiplier, where table lookups are limited by load ports and latency.
Applies elsewhere: Web / backend: Of use inside WebAssembly, where carry-less multiply is not available. • Native / systems: CRCs on older or simpler cores, linear codes, scrambling sequences. • Audio / DSP / graphics: Generating or removing LFSR sequences word by word. • Embedded: A CRC without a 1 KB table, on cores with a barrel shifter.
Watch out: It needs a sparse multiple with all distances of at least one word, and a set-up that suits only long inputs. Register pressure decides whether it wins.
Seen in zlib-ng: b33ba962 2025-02-14 Introduced the Chorba CRC, which needs only shifts and XORs. • 724dc0cf 2025-02-16 SSE2 version without a stack buffer, about 10% faster than the small variant and about 42% faster than the 32768-byte variant. • 46fc33f3 2025-03-10 SSE4.1 version, about 25-30% faster than the SSE2 one on a Core 2 Quad. • fe179585 2025-11-21 Uses the shortcut in the copying variant only on targets with enough registers, because spills made it slower elsewhere.

### zlibng-042 — Tell the compiler that a library's own functions cannot be replaced from outside
Lens: compiler-build · Source: zlib-ng
Principle: In shared libraries on ELF systems, calls to exported functions may be redirected by the loader. If nobody needs that, declare it with a build flag or visibility settings.
Why it is faster: The compiler may then inline and specialise exported functions within the library and call them directly, not through the procedure linkage table.
Applies elsewhere: Web / backend: Applies to native add-ons for script runtimes. • Native / systems: Any C or C++ shared library; combine it with hidden visibility by default. • Audio / DSP / graphics: Codec and plug-in libraries with many small exported helpers. • Embedded: Embedded Linux only; static firmware does not have the problem.
Watch out: Tools that replace symbols by preloading no longer see the library's internal calls. Some compilers already behave this way.
Seen in zlib-ng: 1f5890d7 2021-01-11 Added the flag where the compiler supports it, to avoid replaced internal calls and allow better optimisation.

### zlibng-047 — Turn a running sum of sums into a weighted sum over a block
Lens: simd · Source: zlib-ng
Principle: A recurrence such as b += (a += x) looks serial. Expanding it over a block of V items shows that a grows by the plain sum, and b grows by V times the old a plus a sum with fixed weights V, V-1, ..., 1. Both are ordinary dot products.
Why it is faster: The closed form has no dependency from item to item, so a vector unit can process the block with multiply-add instructions. Only one short update per block remains serial.
Applies elsewhere: Web / backend: Prefix-type aggregates over typed arrays in WebAssembly SIMD. • Native / systems: Checksums, polynomial hashes (weights are powers of the base), running balances per batch. • Audio / DSP / graphics: First-order recursive filters and integrators evaluated block-wise. • Embedded: Dual multiply-accumulate instructions on DSP-capable microcontrollers.
Watch out: Watch lane width: weights times maximum values must fit the intermediate type. The factor V * a can be moved out of the loop by summing all a values and multiplying once at the end. Measured for this catalogue on a Ryzen 9 7900X: without explicit vector instructions in a baseline build, the weighted form ran at 0.83x to 0.96x of plain summing with delayed reduction.
Seen in zlib-ng: 32f6ac98 2016-11-16 Rewrote the checksum with SSE and AVX variants. For 1907 MB on a 2.3 GHz Haswell: 970,682 us scalar, 403,403 us SSE, 264,453 us AVX. • ec02ecf1 2017-04-22 NEON version, about 3x faster on ARMv8 (350 ms to 125 ms in the test). The author reports about 18% for image decoding in Chromium. • 403a9aee 2022-01-28 AltiVec version rebuilt around the instructions that sum bytes into 32-bit lanes; more than twice as fast.

### zlibng-050 — Rebase a table of positions with a saturating subtraction
Lens: simd · Source: zlib-ng
Principle: When positions are shifted down, every stored position must be reduced, and those that fall off become "none". If none is zero, a saturating unsigned subtraction does both with no comparison.
Why it is faster: Vector units have saturating subtraction for 16-bit lanes, so 8 to 32 entries are done per instruction, and the compiler can produce it if the loop is written plainly. The branchy form cannot be predicted, because old and new entries are mixed.
Applies elsewhere: Web / backend: Rebasing offset arrays when the front of a buffer is dropped. • Native / systems: Ageing counters in caches, renumbering generations, timer tables. • Audio / DSP / graphics: Subtracting a black level from pixels with clamping at zero. • Embedded: Saturating halfword instructions in the DSP extension of small cores.
Watch out: It works only if zero means "none", so position 0 cannot be used. Narrow types limit the range of positions. Avoid the pass entirely where the table is not read. Measured for this catalogue on a Ryzen 9 7900X: tied with the plain compare-and-subtract loop from 10000 entries in a baseline build, 0.98x, because the compiler already vectorises it.
Seen in zlib-ng: 5545321e 2014-03-09 Rewrote the loop so that GCC could vectorize it with a saturating subtract: forward pointer, 16-bit local variables. About 7% for the program on a Core i7. • 56404812 2013-07-02 Hand-written SSE2 version working on 16 bytes at a time. • 94876909 2017-04-20 NEON version of the same table pass. • fd053688 2026-01-31 AVX2 version with 32 entries per iteration. • 9146bd47 2022-01-23 Loads four registers with one NEON instruction, a marginal gain. • 9fe701c4 2026-11-27 Fallback for machines without vectors, with four 16-bit lanes in a 64-bit integer. Text compression at levels 1-3 gained 8% (Clang) and 22% (GCC), and the table pass was 2.08x faster on a 32-bit PowerPC G3.

### zlibng-051 — Count into a small histogram by adding one-hot vectors
Lens: simd · Source: zlib-ng
Principle: If the number of bins is at most the number of lanes in a vector, load for each item a vector that is 1 in the lane of its bin and 0 elsewhere, and add it to a counter vector.
Why it is faster: The memory histogram loads, increments and stores the same few addresses, so consecutive equal items wait for store forwarding. The vector counter lives in a register and each item costs one load and one add.
Applies elsewhere: Web / backend: Counting status classes in WebAssembly SIMD. • Native / systems: Code-length counts, radix-sort digits with few bins, nucleotide counts. • Audio / DSP / graphics: Histogram of quantiser classes or zero-crossing categories. • Embedded: Without vectors, pack four 8-bit counters into one word.
Watch out: Lanes are narrow: the number of items must stay below the lane maximum, or the sums need widening from time to time. Not suited to histograms with many bins. Measured for this catalogue on a Ryzen 9 7900X: with 256-bit vectors, one counting pass per value was 1.8x faster from 10000 items; the baseline build gained at most 1.2x there.
Seen in zlib-ng: 801f8247 2025-12-09 Counted the code lengths of a block with vector adds, following zlib-dougallj. • f921e202 2025-12-12 Changed the lookup from an unaligned sliding window over 32 bytes to an aligned 256-byte table, because unaligned loads are slow on older x86 and small ARM cores. • 9b3bae8a 2026-03-07 Altivec version, with a small gain.

### zlibng-053 — Compute cheap derived values, or fix them at compile time, instead of loading them
Lens: memory-layout · Source: zlib-ng
Principle: A mask that is size minus one does not need its own field. If the size itself never varies, make it a constant.
Why it is faster: One subtraction on a value already in a register is cheaper than another load. A constant can be folded into the instruction and lets the compiler simplify shifts and loops.
Applies elsewhere: Web / backend: Bundler-inlined constants instead of configuration look-ups in hot code. • Native / systems: Hash tables with power-of-two capacity, ring buffers, fixed page sizes. • Audio / DSP / graphics: Fixed block sizes known when compiling let loops be unrolled fully. • Embedded: Saves RAM as well as cycles.
Watch out: Fixed sizes remove a tuning option; zlib-ng keeps a build option for small memory. Do not recompute anything that needs a division.
Seen in zlib-ng: e7bb6db0 2020-08-21 Replaced the fields for hash bits, size and mask by compile-time constants. • 2c7fbfba 2025-12-05 Computes the window mask instead of storing it in the state. • b9aeb4aa 2025-12-07 Did the same for the number of window bits.

### zlibng-054 — Create a large buffer only when a call actually has to leave data in it
Lens: allocation · Source: zlib-ng
Principle: If the whole job can be finished inside the caller's buffers, internal history is never needed. Postpone the allocation until the first call that ends with work left over.
Why it is faster: One-shot calls then avoid the allocation, its page faults and the final copy into the history. For small messages these fixed costs can exceed the real work.
Applies elsewhere: Web / backend: Create per-request buffers and parsers only when the body arrives in several parts. • Native / systems: Small-buffer optimisation, lazily created hash tables in small maps. • Audio / DSP / graphics: Allocate delay memory when an effect is switched on, though never on the audio thread. • Embedded: Usually the opposite is better: fixed allocation at start.
Watch out: Late allocation can fail in the middle of a job and causes latency spikes, which is why 63e1d460 reversed it. Choose according to whether one-shot throughput or predictability counts.
Seen in zlib-ng: 7c2a874e 2011-09-09 zlib 1.2.0 stopped allocating the 32K window unless and until it is needed. • 421c7a61 2011-12-08 Restored this for streams that finish in a single call, after another change had made them allocate again. • 63e1d460 2024-04-16 Went the other way later: state and window are allocated together at start, for predictable latency and no late out-of-memory failure, at the price of more memory when no window is needed.

### zlibng-057 — Make an outer buffer a multiple of the inner layer's output unit
Lens: io · Source: zlib-ng
Principle: If a wrapper hands work to an engine with its own internal buffer, size the wrapper's buffer so that the engine can deliver whole units. Too small a buffer forces extra round trips.
Why it is faster: Every call has fixed costs: entry checks, state load and store, partial flushes. Larger matching buffers spread them over more bytes and also cut system calls.
Applies elsewhere: Web / backend: Stream chunk sizes that match the compression or encryption record size. • Native / systems: File copy tools, database log writers, TLS records. • Audio / DSP / graphics: Host block size as a multiple of the FFT hop. • Embedded: Sector-sized buffers for SD cards and flash pages.
Watch out: Bigger buffers raise latency, memory per connection and cache use. Interactive streams still need explicit flushes.
Seen in zlib-ng: baff847d 2021-03-09 Raised the default file buffer from 8 KB to 128 KB, a multiple of the compressor's pending buffer, for fewer calls into it. • 5a66b109 2021-03-17 Kept 8 KB as part of a build option for small memory.

### zlibng-058 — Flush a bit buffer with one unconditional word store, then advance by the whole bytes it held
Lens: compression · Source: zlib-ng
Principle: A bit writer does not have to ask whether the buffer is full. Store the whole 64-bit accumulator every time, move the output position by the number of complete bytes, and keep the leftover 0-7 bits. It needs a few bytes of spare room after the logical end of the output.
Why it is faster: The "is the buffer full" branch depends on the data and is hard to predict; a store that overlaps the previous one is cheap because it goes to the store buffer. The cost is one store per flush instead of one per 8 bytes, and up to 7 bytes written past the current position.
Applies elsewhere: Web / backend: Binary protocol encoders, varint and bit-packed column writers: write a full word and advance by the real length. • Native / systems: Entropy coders, succinct index builders, bitmap serializers. • Audio / DSP / graphics: Audio and video bitstream writers (Rice, Huffman, Exp-Golomb residuals). • Embedded: Radio frame packing on a 32-bit core: the same shape with a 32-bit store and at most 24 new bits per flush.
Watch out: The spare bytes must exist at the very end of the buffer, and nothing that is already valid may sit there. With a 64-bit accumulator holding up to 7 leftover bits, no more than 56 new bits should be added before the next flush. Measured for this catalogue on a Ryzen 9 7900X: with predictable code widths, storing only when the word is full was 1.6x to 1.7x faster; on long unpredictable input this was 1.7x to 2.0x faster.
Seen in zlib-ng: 67610a2b 2026-09-04 Replaced the boundary test with an unconditional 8-byte store once per symbol, advancing by bits >> 3 and keeping the residue. Output is bit-identical. On Apple M5 the message reports 2-5% at levels 3-9, 13-25% for Huffman-only and 13-20% for run-length encoding. The pending buffer got a pad for the overshoot. • e7bb3afe 2026-07-17 Earlier step: always OR the value in, and keep a single branch for crossing 64 bits, with a carry shift written so that a zero count is not undefined. • 600dcc30 2020-05-06 Widened the bit buffer from 32 to 64 bits, so several codes fit between flushes. • dc0f1876 2020-02-02 Widened it from 16 to 32 bits.

### zlibng-059 — Assemble several short codes in a register and send them to the bit writer as one
Lens: compression · Source: zlib-ng
Principle: When the maximum width of consecutive codes is known to fit in a machine word, concatenate them with shifts first and pay the flush logic once for the group.
Why it is faster: The expensive part of emitting a code is the shared state update: capacity check, store, count update. Merging turns N dependent updates into one, while the concatenation itself is only shifts and ORs on local values.
Applies elsewhere: Web / backend: Building a response header from many small constant pieces: join once, append once. • Native / systems: Log record encoders, instruction encoders in a JIT, key encoders. • Audio / DSP / graphics: Entropy coding of coefficient tokens followed by their sign and magnitude bits. • Embedded: Shift out command, address and flags as one SPI word instead of three transfers.
Watch out: Prove the worst-case total width, including bits already waiting in the accumulator. Detecting runs costs work on data without runs, so keep the test to one load and one mask.
Seen in zlib-ng: 1bdb9dc3 2026-09-04 Split out a helper that merges length code, length extra bits, distance code and distance extra bits (at most 48 bits) into one value and its width. • 8b02ef99 2026-07-16 Packed up to four consecutive literals, 15 bits each at most, into one 64-bit send. One 8-byte load covers three symbol records, so a mask test finds the run length. • 2fa982e4 2026-07-20 Replaced the bit-scan and division by 24 used to find that run length with direct tests of the three fields, because the division compiled to a high multiply. • 67610a2b 2026-09-04 Reduced the literal batch from four to three, so the batch always fits next to the residue of the new branchless flush.

### zlibng-060 — Refill a bit reader with one unaligned word load and no "do I need more" loop
Lens: compression · Source: zlib-ng
Principle: Load 64 bits at the current byte position, OR them above the bits still held, and advance the pointer by the number of bytes that really became valid. ORing the same bits twice is harmless, so the reader may overlap its previous load.
Why it is faster: The byte loop has a data-dependent trip count and one load, shift and branch per byte. The replacement is a fixed handful of operations and leaves at least 56 valid bits, so several symbols can be decoded before the next refill.
Applies elsewhere: Web / backend: Decoders for compressed or bit-packed payloads (columnar data, protocol fields). • Native / systems: Decompressors, bitmap iterators, bytecode readers with sub-byte operands. • Audio / DSP / graphics: MP3, AAC, FLAC, JPEG and video entropy decoders. • Embedded: On a 32-bit core use a 32-bit load and keep 24-31 valid bits.
Watch out: It reads up to 8 bytes past the current position, so the fast loop must stop early enough and hand over to a bounds-checked tail. After the loop, give back unread whole bytes and mask the garbage above the valid count. Byte-swap on big-endian machines. Measured for this catalogue on a Ryzen 9 7900X: when field widths are known beforehand, a single bit index with one wide load per field was 1.3x to 1.4x faster.
Seen in zlib-ng: 3cebd472 2022-08-22 Replaced the conditional refills inside the inflate loop with one unconditional refill per symbol, keeping 56-63 valid bits. • 13904538 2025-12-05 Computed the pointer advance as (63 ^ bits) >> 3 instead of adding 7 and subtracting (bits >> 3) & 7. • dd70d6c4 2018-11-07 Introduced the 64-bit load per refill. The original author reported up to 1.2x on x86-64; the zlib-ng benchmark quoted in the message saw about 5.4%. • 029c7e18 2017-03-16 Loaded two bytes at once in place of two byte loads, as part of a set of wider memory operations.

### zlibng-062 — Hand the whole operation to a hardware unit when the request fits, and keep software for the rest
Lens: platform · Source: zlib-ng
Principle: Some machines implement a complete algorithm in one instruction or device. Check at start whether the parameters are supported and route to it; otherwise use the normal code with the same interface.
Why it is faster: Fixed-function logic processes many bytes per cycle with no instruction overhead. The check and set-up are paid once per call.
Applies elsewhere: Web / backend: The runtime's native crypto and compression instead of script versions. • Native / systems: Crypto engines, checksum offload in network cards, storage accelerators. • Audio / DSP / graphics: Hardware video and audio codecs, texture compression units. • Embedded: CRC, crypto and DMA peripherals.
Watch out: The output can differ between hardware generations and even with buffer alignment, as the commit warns, so it is unsuitable where bytes must be reproducible. Some features need the software path, and switching in mid-stream may be impossible.
Seen in zlib-ng: 8e30d117 2019-04-10 Added the compression instruction of IBM Z for level 1 and for all decompression. The author expects performance orders of magnitude above software, with a ratio like level 1.
