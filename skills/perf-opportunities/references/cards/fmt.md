# fmt — technique cards (57)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### fmt-NNN " fmt.md

### fmt-002 — Replace arbitrary-precision arithmetic with a bounded fixed-point computation
Lens: algorithms · Source: fmt
Principle: Work out how many bits an exact or provably sufficient answer needs in the worst case. If two or three machine words are enough, compute with precomputed constants of that width instead of using big numbers. The precondition is a proof, or an exhaustive check, of the error bound.
Why it is faster: Big-number code loops over limbs, allocates or clears storage and divides repeatedly. A bounded version is one table load, a few multiplications and shifts, with a cost that hardly depends on the input.
Applies elsewhere: Web / backend: Parsing or printing decimal numbers in JSON without a big-number library. • Native / systems: Exact unit conversions such as ticks to nanoseconds with a 128-bit intermediate. • Audio / DSP / graphics: Exact sample-position conversion between rates. • Embedded: Avoids a heap and gives a bounded execution time.
Watch out: The truncated constant is wrong in the last bit for some inputs. Prove the margin, or detect the doubtful cases and send them to an exact version.
Seen in fmt: 4e4b8570e5 2018-05-28 Implemented the Grisu algorithm, which finds the shortest digits with 64-bit integers and cached powers. • 0c8ffe9b0f 2020-09-18 Integrated Dragonbox for shortest output; the documentation puts it at up to 20 to 30 times faster than common `ostringstream` and `sprintf` implementations on dtoa-benchmark. • c8d3d7984f 2026-11-16 Replaced Dragonbox with zmij, which needs a single wide multiplication for most values.

### fmt-003 — Try a cheap approximation that knows when it may be wrong
Lens: algorithms · Source: fmt · Also: LuaJIT, Go
Principle: Compute with limited precision and carry an error bound. When the whole error interval leads to the same answer, return it; otherwise run the exact, slow method. It pays when undecided inputs are rare.
Why it is faster: Almost all inputs finish on the short path, so the average cost is that of the approximation plus one test. The slow method keeps the result correct and can be written for simplicity.
Applies elsewhere: Web / backend: Bloom filters or approximate indexes in front of an exact lookup. • Native / systems: Geometric predicates in floating point with an exact retry. • Audio / DSP / graphics: Collision or intersection tests with conservative bounds. • Embedded: Quick range decisions from a coarse sensor reading.
Watch out: The error bound has to be conservative. Adversarial inputs can force the slow path on every call, so its cost must be acceptable too. Test the fallback with chosen inputs, because random ones seldom reach it. Formatting a slightly lower and a slightly higher value and comparing the digits is a simple form of the test.
Seen in fmt: a97757736b 2019-02-23 Used Grisu with an error bound for a given precision and fell back to the exact path when rounding was undecided. • 0f42c17d85 2023-01-14 Added an algorithm for small given precision that takes its digits from one wide product and calls the big-number code only when more digits are needed. • 9eb7a099c6 2026-12-16 Used zmij for a given precision in place of the previous fallback algorithm. • Also seen in LuaJIT (luajit-074): 18f6aa97fd 2016-02-26 The number formatter rescales the input for low precisions, converts it from 2 units in the last place below, compares with 2 above, and restarts with exact arithmetic when they disagree. • Also seen in Go (golang-101): 0575cd9de4 2012-01-13 Prints the shortest decimal form of a floating-point number with 64-bit arithmetic that recognises when its answer may be wrong; rows are 1.2 to 83.5 times as fast. • a2eb53c571 2020-10-09 Adds a second step to parsing that uses a table of 128-bit powers of ten and gives up in unclear cases; random bit patterns go from 299 to 166 ns. • 71300e8011 2026-01-30 Later replaces both directions by one method with a single scaling step and deletes almost 900 lines. Printing improves in most rows, but some get up to 29.68% slower.

### fmt-004 — Remove a large factor first, then continue in a narrower type
Lens: algorithms · Source: fmt
Principle: When repeated steps strip factors from a number, test for one large power first. If it divides, the quotient may fit a smaller word, and the remaining steps run there. If it does not, the number of remaining steps is bounded.
Why it is faster: Values with many trailing zeros finish after one wide division instead of eight. The remaining work then uses cheap narrow multiplications. Values without them pay for one extra test.
Applies elsewhere: Web / backend: Normalising decimal amounts that mostly end in many zeros. • Native / systems: Counting trailing zero bits or bytes by halving the span. • Audio / DSP / graphics: Reducing time-base fractions with known common factors. • Embedded: Moves the work from software 64-bit division to native 32-bit.
Watch out: Check that the narrowed type really holds the quotient. With inputs that rarely have the large factor, the first test is pure cost.
Seen in fmt: 505cc3d0c2 2025-08-03 Tested divisibility by 10^8 first and reused the 32-bit routine for the quotient. • 0e72a3ecec 2026-11-16 Looped over 10^8, then 10^2, then a single 10 in the final version.
Where it doesn't help: when values have only 0 to 3 trailing zeros: the plain loop ran 1.09-1.56x faster • when values have no trailing zeros: the plain loop ran 1.79-2.33x faster

### fmt-005 — Stop computing where the input holds no more information
Lens: algorithms · Source: fmt
Principle: Find the largest amount of output that can differ from a constant, and compute only that much. Anything requested beyond it is filled in directly. The bound follows from the input format, not from the request.
Why it is faster: Work becomes proportional to the information in the input instead of to a number chosen by the caller. The remainder is a memory fill, the cheapest operation there is.
Applies elsewhere: Web / backend: Clamping page sizes, retries or date expansion to what can exist. • Native / systems: Ending a hash or compare at the length where all candidates differ. • Audio / DSP / graphics: Stopping a reverb or decay loop once the signal is below the last bit. • Embedded: Bounds both buffer size and worst-case time.
Watch out: The limit must be exact for the input type; one digit too few gives wrong rounding. Rounding still has to see whether any dropped digit was nonzero. Measured for this catalogue on a Ryzen 9 7900X: 12.9-16.3x faster for 1,000 decimals of prices and random numbers below 1, 1.52-1.88x for 100, no gain up to 17, and none for numbers near 1e-300 up to 1,000 decimals (0.96-1.06x).
Seen in fmt: f233b56cdd 2020-09-12 Limited the number of generated digits for very large precisions to 767. • 0016da7ab3 2020-09-19 Applied the limit to the general path as well.

### fmt-006 — Compute a power by squaring and take out the factors of two
Lens: algorithms · Source: fmt · Also: Eigen, V8
Principle: Exponentiation by squaring needs a number of multiplications proportional to the bit length of the exponent. If the base is even, raise only its odd part and apply the power of two as one shift. This suits big numbers especially.
Why it is faster: The number of steps falls from the exponent to its logarithm. The odd part produces shorter intermediate values, and the shift moves whole words.
Applies elsewhere: Web / backend: Modular exponentiation and jump-ahead of counters. • Native / systems: Powers of a transition matrix, such as skipping a random generator forward. • Audio / DSP / graphics: Decay over n samples as a power of the per-sample coefficient. • Embedded: Replaces a table of large powers by a short loop.
Watch out: Below about four steps the plain loop is shorter. In floating point the rounding differs from repeated multiplication. Leave the loop before the last squaring, whose result nobody uses; for matrix powers this saves a whole product.
Seen in fmt: b3bf665764 2019-09-08 Assigned powers of ten to the big integer by repeated squaring of five, followed by a shift. • c41cea8b18 2019-10-05 Added a dedicated squaring routine with a column accumulator for it. • Also seen in Eigen (eigen-016): 752d95c20e 2009-02-18 Added an integer power by squaring. • dda869051d 2013-07-20 Restructured the loop for matrix powers so that it exits before the last squaring. • Also seen in V8 (v8-109): cf85bfd725 2012-09-18 The code for whole exponents dropped one unused multiplication and moved the shift, the multiplication and the jump so that the processor waits less: about 20% on x64 for exponents from about 100 to 2,000.
Where it doesn't help: for powers of ten up to 10^300 with a schoolbook multiply: multiplying by the largest power that fits a word was 1.9-5.1x faster • for 32-bit whole numbers with small varying exponents: see the path `whole-power-with-a-varying-exponent`; it ran at 0.65-1.25x of a plain squaring loop; selecting a factor for each bit gave 3.41-4.22x

### fmt-007 — Measure output by counting instead of producing it
Lens: algorithms · Source: fmt · Also: .NET
Principle: When only the length is needed, run the same producer with a sink that counts and discards. Runs of known length are added in one step. Producer and measurement cannot diverge, because they share the code.
Why it is faster: No memory is allocated for the output and little is touched. Copying a string of n characters becomes one addition.
Applies elsewhere: Web / backend: Computing Content-Length before streaming a body. • Native / systems: The two-pass pattern of encoders that first ask for the size. • Audio / DSP / graphics: Measuring rendered text or path extents before layout. • Embedded: Sizing a packet before claiming a buffer from a pool.
Watch out: Two passes double the formatting work; for short output a stack buffer with one pass is better. The arguments must not change between passes. The UTF-8 length is a sum of units, units from 0x80, units from 0x800, minus surrogates, and it vectorises.
Seen in fmt: 16410056bf 2020-09-22 Made copying a string into the counting iterator a constant-time addition. • f6b4a23b83 2024-07-22 Used a counting buffer to measure padded date output instead of building it separately. • 1aa98f8b93 2021-09-09 Kept counting after the destination of a length-limited call was full. • Also seen in .NET (dotnet-159): 3e60d10ac1 2019-04-02 Vectorised the validation of UTF-16 together with the count of the UTF-8 bytes: population counts of masks give an adjustment, and masks of high and low surrogates check the pairing. • 2f02e6f790 2021-04-23 Reduced the work per vector with a saturating addition and made the case without surrogates the predicted one.

### fmt-008 — Copy runs between special characters as blocks
Lens: algorithms · Source: fmt · Also: esbuild, Valkey, Oxc, V8, NumPy, Bun
Principle: When most characters pass through unchanged, search for the next one that needs treatment and copy everything before it in one step. Then handle the special one and continue. Works for escaping, encoding and filtering.
Why it is faster: The per-character path writes and checks the capacity for each byte. A run needs one check and one block copy, while the scan touches each byte once with a simple test.
Applies elsewhere: Web / backend: HTML, JSON and URL escaping. • Native / systems: Shell quoting and byte stuffing in serial protocols. • Audio / DSP / graphics: Processing constant-parameter stretches as blocks between events. • Embedded: SLIP or HDLC framing with a block copy to the FIFO.
Watch out: Input with many specials makes the runs short and the overhead visible. Multi-byte characters must not be cut in half.
Seen in fmt: 6397095ca4 2021-08-21 Passed each code point together with its position in the text, so that callers can work on ranges. • a34a97cc1d 2022-01-30 Searched for the next code point that needs escaping and copied the stretch before it as a whole. • Also seen in esbuild (esbuild-030): a193324e8f 2022-12-04 CSS identifiers that need no escape are written with one append: 84ms to 66ms, about 25%. The release notes give 19ms to 11ms for a 4.8mb CSS file across this group of changes. • 0e8de10e7b 2020-08-08 JSON quoting copies runs of plain characters whole. • Also seen in Valkey (valkey-012): cf1a1e0931 2024-11-25 The function that prints a quoted form of a string appends consecutive printable characters in one call. • Also seen in Oxc (oxc-033): e3bfff1d8e 2025-08-19 Splits comments into lines by looking at bytes instead of decoded characters. • 775abac8d1 2025-04-02 Prints string literals byte by byte with a lookup table and writes them in chunks. If nothing needs an escape, the whole string is written at once, and the quote character is chosen only when it is needed. • Also seen in V8 (v8-201): 335c8603fb 2026-06-12 Names and strings are now copied into the scanner's buffer as ranges. Median parse time for 10 MB of mixed source fell by 8%; a JetStream 3 item with a large program had 2.6% shorter iterations and another one scored 3.5% higher. • 111bd0760f 2026-11-20 Runs of simple numbers in long array literals are read straight from the buffer, up to 64 at a time, with one update of the scanner per run. The JetStream 3 item web-ssr, whose program consists largely of such tables, gained about 22% on an arm64 machine, on top of another change. • Also seen in NumPy (numpy-087): 1e15b43ae1 2021-10-20 The new reader behind loadtxt, written in C, tokenizes in this way, reads files in blocks and converts the fields directly into the growing array; it replaced a loader written in Python. • Also seen in Bun (bun-007): 335667496f 2026-12-07 the YAML parser takes scalars run by run. The message measures 8.6 to 2.6 µs for a plain text of 480 characters, 3.7 to 2.2 µs quoted, and 42 to 39 µs for 80 very short ones, but 205 to 256 µs, slower, for 20,000 quoted lines of one character.
Where it doesn't help: for strings of about 8 bytes: byte-wise pushes ran 1.08-1.32x faster • when every fourth byte is special: byte-wise pushes ran 1.16-1.30x faster • for removing backslashes from texts of 1,000 bytes and more: see the path `unescape-into-a-new-text`; copying blocks and patching at escapes gave 2.4-33x over growing byte by byte, runs 0.93-20.7x

### fmt-010 — Collect all needed results in a single pass
Lens: algorithms · Source: fmt · Also: SPIRV-Tools, OpenCV
Principle: When several properties of the same data are needed, compute them in one traversal. In particular, remember the byte position while counting rather than converting a count back to a position later. Stop as soon as the answer is known.
Why it is faster: Each further pass decodes the data again. Variable-length data makes this worse, since positions cannot be computed directly.
Applies elsewhere: Web / backend: Truncating text with an ellipsis without a second measuring pass. • Native / systems: Minimum, maximum and sum in one table scan. • Audio / DSP / graphics: Peak and loudness from the same loop over a block. • Embedded: Checksum and copy in one loop over external memory.
Watch out: Loops that do too much can prevent vectorisation. If the first result often makes the second unnecessary, keep them apart. First work out which questions need an answer at all, and skip the walk if there are none. A question about an inverted or mirrored copy can often be turned into one about the original, so no copy is made.
Seen in fmt: 067bc479b4 2025-06-20 Returned the byte offset directly from the pass that measures the width. • 2fa3e1a1bb 2025-07-04 Computed the size and the display width of escaped text in the same traversal. • Also seen in SPIRV-Tools (spirv-014): 6057b057a0 2026-09-30 Merged three walks over the parts of a type into one, with an early return if there is nothing to look for. The message gives a steady gain of 2% and says that the function is called for very many types. • Also seen in OpenCV (opencv-036): 853ee9b961 2026-06-18 Counts border errors of square markers for the normal and the inverted case in one scan, without building an inverted matrix. With the search for inverted markers switched on, which is not the default, the message measures 30 to 45 times for this step alone; without it the time is the same. The whole detection shows no visible gain, and its measurements vary by about 8%.

### fmt-012 — Copy a configuration only if this call modifies it
Lens: laziness · Source: fmt
Principle: When a shared, parsed configuration may need per-call changes, test for that need first. Use the original read-only in the usual case. Only the rare case makes a private copy.
Why it is faster: The copy costs loads, stores and stack space on every call. The test is one predictable branch on data that is needed anyway.
Applies elsewhere: Web / backend: Per-request overrides on top of a shared client configuration. • Native / systems: Copy-on-write for strings, page tables and query plans. • Audio / DSP / graphics: Using a shared preset until a voice has its own modulation. • Embedded: Working from configuration in flash until a field is changed.
Watch out: The callee must treat the shared object as read-only. For very small records the copy is cheaper than the test.
Seen in fmt: 6214f15a0c 2021-05-09 Copied the format specification only when the width or the precision comes from an argument.

### fmt-013 — Do not build an options object for default handling
Lens: laziness · Source: fmt
Principle: If a request carries no options, call a function that takes none. Do not build a default record and let the general code discover that every field is unset. The default routine must match the general one with default options.
Why it is faster: Building and passing the record costs stores and loads, and every feature test in the general code costs a branch. The direct routine has neither and is small enough to inline.
Applies elsewhere: Web / backend: Serving a plain request without a middleware context. • Native / systems: Sort or hash functions with a separate version without callbacks. • Audio / DSP / graphics: A pass-through path when no effect is enabled. • Embedded: Printing plain integers without linking the full formatter.
Watch out: Two routines may drift apart, so test that they agree. Too many special versions grow the binary.
Seen in fmt: 7110b46076 2018-09-12 Performed default formatting without creating a specification object. • eef4ba9c02 2021-03-11 Skipped size and padding computations when neither width nor precision is given. • d9d50495ac 2025-05-30 Gave default floating-point formatting its own short path.

### fmt-018 — Fold a threshold comparison into one addition with carry
Lens: lookup-tables · Source: fmt
Principle: To compute a base value plus one when a number reaches a threshold, store `(base << 32) - threshold` style constants. Adding the number carries into the high half exactly when the threshold is reached. The number must fit in the low half.
Why it is faster: One load, one addition and one shift replace two loads, a comparison and a subtraction. There is no flag to consume and no branch, so the latency is minimal and constant.
Applies elsewhere: Web / backend: Tiered pricing or rate limits where a value picks one of two adjacent tiers. • Native / systems: Classifying sizes into buckets without a compare. • Audio / DSP / graphics: Selecting a quantiser step with one boundary inside each octave. • Embedded: Suits cores with a cheap 64-bit add; on 8-bit cores the comparison is smaller.
Watch out: The table needs a 64-bit entry per bit position, 256 bytes for 32-bit input. For 64-bit input the sum needs 128 bits, which is why {fmt} uses the two-table form there.
Seen in fmt: 3eeb084e71 2021-06-04 Adopted Kendall Willets' method for 32-bit values: the table entry increments the upper 32 bits once the threshold is added. • 0e36681b8e 2021-06-07 Tidied the routine to use the single addition at run time and the division loop during constant evaluation.
Where it doesn't help: when every value has one digit: a plain division loop was 1.1-1.2x faster • in a native build: it only tied with the two-step table form

### fmt-020 — Precompute complete encoded pieces for a small domain
Lens: lookup-tables · Source: fmt
Principle: When a value has only a few hundred possible outcomes, store the final bytes for each one, padded to a register width. Put the length in a spare byte of the same entry. Output becomes one load, one store and one addition.
Why it is faster: Sign tests, digit splits and length branches move to build time. The fixed-width store writes a few surplus bytes, which is cheaper than a copy of variable length.
Applies elsewhere: Web / backend: HTTP status lines, header names and small integers in responses. • Native / systems: Opcode names in disassemblers, or escape sequences per byte. • Audio / DSP / graphics: Note names and parameter labels for all 128 MIDI values. • Embedded: Segment patterns for every displayable digit pair.
Watch out: The table takes cache space from other data; about 650 exponents need 5 KB. The buffer must have room for the surplus bytes, or the last entries need an exact copy. Measured for this catalogue on a Ryzen 9 7900X: for the length in the head of a reply, pieces stored with a fixed width ran 1.19-1.21x as fast as digits by division; copied with their exact length they lost, 0.83-0.97x
Seen in fmt: 028a422eef 2026-11-16 Took over zmij with an optional table of exponent strings that holds text and length in eight bytes per exponent.
Where it doesn't help: when all pieces have the same length, in a native build: it ran at 0.79-1.01x of computing the digits; mixed lengths gained 1.7-2.7x

### fmt-021 — Store a tiny lookup table inside an integer constant
Lens: lookup-tables · Source: fmt · Also: LuaJIT, Brotli, Snappy, Mesa, ggml Vulkan
Principle: A table with up to 64 bits in total, such as 32 entries of two bits, fits in one integer. Index it by shifting and masking. The key must be bounded so that the shift stays inside the word.
Why it is faster: The table is part of the instruction stream or one constant load, with no separate cache line. Shift and mask are single-cycle operations.
Applies elsewhere: Web / backend: Character class tests in validators. • Native / systems: Decoding instruction lengths from opcode bits. • Audio / DSP / graphics: Step patterns and small permutations packed in a word. • Embedded: Avoids a table in RAM or a slow flash read.
Watch out: On 32-bit machines a 64-bit variable shift takes several instructions. Values larger than the field width silently spill into the next entry. Sixteen results of four bits fit in one 64-bit constant, which can replace a switch on a type. In a shader it also saves the binding of a buffer; more than one word needs a selection between words, which ran at 0.77-0.78x of a storage buffer on an RX 6800 XT.
Seen in fmt: d9bc5f1320 2023-03-03 Replaced the string-literal table for the length of a UTF-8 sequence by a packed 64-bit constant. • Also seen in LuaJIT (luajit-034): 5140b40b44 2010-10-11 lua_type() maps internal tags to public type numbers with one 64-bit constant on 64-bit machines, instead of choosing between two 32-bit halves. • Also seen in Brotli (brotli-038): 94cd708 2015-08-10 Distance short codes use the constants `0xaaafff1b` and `0xfa5fa500` as tables of 2-bit values. • cdca91b 2017-03-06 The encoder does the same with `0x520D40` when it combines insert and copy codes. • 4b2b2d4 2019-04-12 Another decoder table is packed into `0x605142`. • Also seen in Snappy (snappy-016): f2db8f77ce 2021-08-02 Moves the offset masks out of the structure shared with the tag table. On x86 they are read from a packed 64-bit constant, elsewhere from a separate array. The message reports a consistent 1.5-2% for ARM. • f52721b2b4 2021-08-06 Uses the packed constant with shifts on ARM. The message counts 2 cycles against 4 for the load, with about 0.3% on Neoverse N1 and about 3% on Cortex-A72. • 77534271b3 2026-04-15 Uses the shift on 64-bit RISC-V too. • 2ac1356d4d 2026-05-09 On x86, the constant had been stored to the stack and read back at an unaligned address. The message describes the additional latency, and the constant becomes static. • Also seen in Mesa (mesa-047): e38522608f 2023-07-17 The pass for constant arrays in shaders turns small ones into a shift and a mask. The message gives -0.58% instructions and -0.89% code size for RADV in the 70 affected shaders (0.05% of the collection). • 0975e1513a 2026-03-20 Uses a comparison if all values are equal except at one index. The message says games often use arrays to choose between 1.0 and 0.0 or -1.0, and gives -0.26% instructions and +0.02% code size in the affected shaders (2.96% of the collection). • Also seen in ggml Vulkan (ggmlvk-019): 8fe90e1fbf 2026-09-07 Adds a decoder for ternary weights whose powers of three stand in a packed 32-bit value with seven bits per entry. A first version within the same change had used a constant array, which may not be kept in registers. The tests passed as before; the message gives no timing.
Where it doesn't help: when a small byte table stays in cache: it only tied with it, 0.98-1.13x • for mostly ASCII text, where the class is easy to predict: a predicted branch was 3.3-6x faster than either table • on a graphics processor, with 512 look-ups in each lane: a storage buffer ran 1.48-1.86x faster; with 8 look-ups one packed word gained 1.07-1.08x

### fmt-022 — Encode a sparse yes/no table as run lengths and exceptions
Lens: lookup-tables · Source: fmt
Principle: A predicate over a large domain is mostly long runs of equal answers with isolated exceptions. Store run lengths in one or two bytes and the exceptions grouped by their high byte. Decode only the part that a query needs.
Why it is faster: The table shrinks from kilobytes to a few hundred bytes, which matters for binary size and cache use. A query costs a short scan, acceptable when it is rare.
Applies elsewhere: Web / backend: Character classes in client-side validators, where download size counts. • Native / systems: Unicode properties and sparse bitmaps. • Audio / DSP / graphics: Run-length masks for sprites or silence maps. • Embedded: Fonts and character properties in small flash.
Watch out: Lookup is linear in the number of runs, so put a fast test for common values in front. Generate the tables with a script and test the complete domain.
Seen in fmt: cdb4299acb 2021-08-22 Added the test for printable code points with generated tables in this form, plus separate lists of single exceptions. • 3ada4aed20 2024-09-08 Allowed the tables to be left out when the binary should be small.
Where it doesn't help: for single lookups, with 60 to 700 runs: they took 16 to 180 ns against 0.4 ns for a bitmap; binary search over the boundaries was 1.7-27x faster

### fmt-024 — Build a sparse lookup table at compile time
Lens: lookup-tables · Source: fmt
Principle: When all keys are known at build time but sparse, generate an open-addressed hash table as constant data. Use a power-of-two size at least twice the number of keys. A free slot then ends every unsuccessful search.
Why it is faster: A lookup takes one hash and usually one or two probes, whatever the number of keys. Nothing is built at start-up, and the free slots guarantee termination without a length check.
Applies elsewhere: Web / backend: Header name or MIME type lookup from a generated table. • Native / systems: Keyword recognition in lexers and command dispatch. • Audio / DSP / graphics: Mapping parameter ids of a plug-in to indexes. • Embedded: Object dictionaries of field buses in flash.
Watch out: Few keys are faster with a plain scan. The hash must mix well into the low bits, and an empty key list still needs one free slot.
Seen in fmt: e589a16ecb 2026-08-29 Replaced the linear scan for sparse enumerations by a constant hash table with a load factor of at most 0.5.
Where it doesn't help: with only 4 to 8 keys and half of the lookups missing unpredictably: a linear scan was 1.4-1.6x faster

### fmt-026 — Test several fields for their defaults with one comparison
Lens: branching-fast-paths · Source: fmt · Also: HarfBuzz
Principle: When a fast path requires several fields to hold their default values, transform each so that its default becomes zero and combine them with OR. One comparison with zero then answers for all. The same applies to comparing short byte strings as one integer.
Why it is faster: Two or three data-independent operations replace two or three branches. There are fewer predictor entries and mispredictions, and the compiler can keep the hot path as a straight line.
Applies elsewhere: Web / backend: Checking that a set of optional request parameters is absent. • Native / systems: Validating header fields that must all be zero. • Audio / DSP / graphics: Skipping a filter whose gain, pan and send are all neutral. • Embedded: Comparing a two-byte command code in one load.
Watch out: `precision + 1` must not overflow in the signed type. Read both bytes only after the length check.
Seen in fmt: cdf877d4b1 2021-03-11 Replaced the two-part test for unpadded integers with one OR, described as a missed compiler optimisation. • 2c6165a22b 2020-05-29 Compared the two characters of the default format string with one two-byte comparison. • Also seen in HarfBuzz (harfbuzz-088): b98ffb1fbd 2026-10-19 Added a key range check on reads and folded overflow, tag mismatch and the empty entry into one condition. Without the range check, keys just past the range matched empty entries when the packed word left storage bits unused.
Where it doesn't help: when the fields always hold their defaults: it gained only 1.05-1.11x over two predicted tests

### fmt-027 — Index a table of layouts instead of branching on the shape
Lens: branching-fast-paths · Source: fmt
Principle: When outputs differ only in where the pieces go, describe each shape by a few offsets in a table. Then run one sequence of moves for all shapes. All moves must be harmless for shapes that do not need them.
Why it is faster: The shape of the next value is close to random, so branches on it are mispredicted often. One load replaces them, and the work done for nothing is a few register moves.
Applies elsewhere: Web / backend: Encoders whose records have a few optional fields in fixed order. • Native / systems: UTF-8 encoding with a per-length table of shifts and masks. • Audio / DSP / graphics: Channel up-mix and down-mix described by index maps. • Embedded: Pin or segment mapping tables in place of nested switches.
Watch out: If one shape dominates, a predicted branch is faster and the table a wasted load. The moves write beyond the final length, so the buffer needs slack.
Seen in fmt: 028a422eef 2026-11-16 Took over zmij with a layout entry per decimal exponent; a comment on the related clamped index says that predicting the shape costs more than emitting it.
Where it doesn't help: when the shape never changes: a three-way branch ran 1.10-1.28x faster

### fmt-029 — Collect all rare cases behind a single test
Lens: branching-fast-paths · Source: fmt · Also: ispc
Principle: Find one condition that is true for all ordinary inputs, and test only that on the hot path. The special cases are then told apart inside the unlikely block. A range check on one field can often cover several of them.
Why it is faster: The common path has one well-predicted branch instead of one per special case. The rare code can be placed away from the hot instructions, which saves instruction cache.
Applies elsewhere: Web / backend: One check for a plain request before handling upgrades, trailers and ranges. • Native / systems: Interpreter fast paths guarded by one type-tag mask. • Audio / DSP / graphics: One flag for any parameter change, instead of a test per parameter. • Embedded: One status-register mask for all error bits in an interrupt handler.
Watch out: The combined test must cover every special case. If the special cases are common in your data, the nested tests add latency for them. Subtracting a constant from float bits puts zero, subnormals, infinities, NaN and negative numbers into one wrapping unsigned range for a single comparison.
Seen in fmt: 6f3536f974 2020-09-29 Moved the check for zero into the branch for subnormal numbers. • 028a422eef 2026-11-16 Took over zmij, which tests once whether the exponent is ordinary and marks the other side as unlikely. • Also seen in ispc (ispc-013): 7f2bcf72ba 2026-04-16 The new logarithm tests its input once like this and enters a slower path for special values only if some lane needs it. In the fast variant special values are not supported.
Where it doesn't help: when the compiler has already merged the nested tests: they ran 1.02-1.33x faster in a baseline build; a native build gained at most 1.10x • when about 1 in 10 values is special and several run side by side: see the path `floats-that-need-care`; lifting tiny values first and masking at the end was 1.18-1.55x faster

### fmt-032 — Test membership in a small set with a shift and a mask
Lens: branching-fast-paths · Source: fmt · Also: Skia, Go, .NET
Principle: If the candidates are small integers below the word size, represent the set as a constant bit mask. Membership is one shift and one AND. Unions of sets become an OR at compile time.
Why it is faster: A chain of comparisons or a jump table becomes two register operations without a branch per member. The cost does not depend on the size of the set.
Applies elsewhere: Web / backend: Checking methods, roles or feature flags against a permitted set. • Native / systems: Character classes in lexers, split over two 64-bit words for ASCII. • Audio / DSP / graphics: Testing whether a note belongs to a scale with a 12-bit mask. • Embedded: Valid state transitions as one mask per state.
Watch out: A shift by the word size or more is undefined or wraps, so bound t first. For more members than bits use a small table. Scattered constants need one mask for each group of 64 values that has members; a switch that the compiler lowers was slower than hand-written masks.
Seen in fmt: a73a9b6a84 2022-12-30 Built named bit sets of argument types and validated format specifiers with one test each. • Also seen in Skia (skia-080): 4f722fa5e6 2026-11-30 Replaced a linear search over 29 and 25 code points by a switch: 1.3x to 6.5x faster on every tested input by the message. It also measured binary search, which lost to the linear one on mixed text on x86-64, and range rejection plus linear search, which beat the switch in some x86-64 cases. • Also seen in Go (golang-202): f9ce1dddc2 2025-04-22 Replaces searches in strings and decoding of characters by two 64-bit constants when media types are parsed; the benchmark takes 55.53 instead of 71.75 µs, and faulty input 3.603 instead of 5.330 µs. A mistake of this change was corrected later in c761b26b56. • Also seen in .NET (dotnet-082): 0ee10e98da 2021-05-11 Tested hexadecimal digits with a 64-bit constant and no branch in 64-bit processes; 32-bit processes kept the lookup table. • 3dbc67e1b8 2022-04-06 Generated the 64-bit form for regular-expression classes whose members lie within 64 characters. • fa76d3c2a3 2022-11-29 Added a 32-bit form for classes within 32 characters, so that common white-space classes are also handled in 32-bit processes.
Where it doesn't help: when only counting members in a native build: it tied with a chain of comparisons, 1.00-1.06x, because the compiler vectorised both • for finding the next such character in 16-bit text: see the path `characters-of-a-set-in-16-bit-text`; tables indexed by half bytes in lanes gave up to 42.9x over comparing in turn, the mask up to 6.64x

### fmt-033 — Call the grow routine only after an inline comparison
Lens: branching-fast-paths · Source: fmt · Also: LuaJIT, Git
Principle: Compare the free space with the need in line, and enter the reserve function only if it is too small. After growth, take what the sink offers and loop for the rest. This lets fixed-size and flushing sinks share the code.
Why it is faster: The usual append is one subtraction, one comparison and a copy. The unconditional call, and a second comparison after it, vanish from the hot path.
Applies elsewhere: Web / backend: Writing large bodies into a chunked transfer buffer. • Native / systems: Ring buffers, arenas and bit writers. • Audio / DSP / graphics: Splitting a render request at the end of a circular buffer. • Embedded: Filling a transmit FIFO in as many bytes as fit.
Watch out: If the sink makes no progress the loop never ends, so a full sink must discard or stop. Recompute pointers after every growth, because the storage may have moved.
Seen in fmt: 4cce5f458d 2025-09-22 Restructured the append loop this way. • d870468159 2020-07-11 Introduced appending in pieces, so that buffers of fixed size work with the same function. • 9197f51593 2026-10-02 Applied the same loop to padding, filling as much as fits per step. • 4afd0e498e 2026-10-04 Computed the fill pointer after the resize and cached the size per step. • Also seen in LuaJIT (luajit-082): c5ebfa0c67 2013-05-29 Buffer growth is split into helpers that are marked as never inlined, behind inline functions that only check the space left. • 29bc1f04ac 2021-07-19 Writing one character gets a direct store when there is room, and a separate function for the full buffer. • Also seen in Git (git-106): fec501dae8 2015-04-16 Tests for free space before the call: 0.159 to 0.140 s when reading a configuration with a million lines. • 31471ba21e 2016-07-21 Avoids enlarging twice when one buffer is appended to another. • 29d9fdcf10 2026-05-18 Makes the overflow checks in the growing function cheaper with a compiler built-in; about 4% on one ARM processor with one compiler.

### fmt-036 — Peek one token ahead for the usual short form
Lens: branching-fast-paths · Source: fmt
Principle: Within a parser, check whether the next characters form the most frequent complete construct, and finish it on the spot. Otherwise enter the full grammar. The check must be decidable from one or two characters.
Why it is faster: The full grammar tests optional parts one after another, although they are nearly always absent. The peek replaces those tests by one comparison. The rest can move out of line.
Applies elsewhere: Web / backend: Query strings without escapes, or JSON integers of one digit. • Native / systems: Assemblers and shells with mostly simple operands. • Audio / DSP / graphics: MIDI running status with an unchanged status byte. • Embedded: Single-letter commands on a serial console.
Watch out: The short form must not be ambiguous with a longer one, such as a fill character that is a letter. Test both spellings against the full grammar.
Seen in fmt: 86287b8d56 2020-10-21 Added the shortcut for a single type letter directly before the closing brace. • f0a42346a4 2020-10-21 Moved the check one level up, so that the short form also skips building the specification object. • 87c5cd46ac 2021-03-10 Inlined the common case of an argument index and moved the remaining grammar out of line.

### fmt-037 — Decode variable-length items with tables of masks and shifts
Lens: branching-fast-paths · Source: fmt
Principle: Read the maximum length at once, look the actual length up from the first byte, and use it to index masks and shifts. Validity checks are collected in one error value. At least the maximum length must be readable.
Why it is faster: Mixed text makes the length unpredictable, so a branch per length is mispredicted often. Table lookups and shifts have a fixed cost, and the start of the next item is known early.
Applies elsewhere: Web / backend: Validating and decoding multilingual text. • Native / systems: Prefix varints and instruction formats with a length in the first byte. • Audio / DSP / graphics: Compressed event streams with short and long records. • Embedded: Constant decoding time per symbol for real-time links.
Watch out: For mostly ASCII text a predicted branch is faster, so test for it first. Reading ahead needs padding or a separate tail.
Seen in fmt: 0012917f69 2019-12-15 Added a public-domain branchless UTF-8 decoder that reports errors in one accumulated value. • 13b117b5bc 2021-02-13 Moved the decoder into the header as part of improving the code point computation.
Where it doesn't help: for ASCII or nearly ASCII text: a branching decoder ran 3.13-5.56x faster • when every character has three bytes: a branching decoder ran 1.75-2.38x faster

### fmt-039 — Take the high half of a product from the native widening multiplication
Lens: cpu-microopt · Source: fmt
Principle: Fixed-point scaling usually needs only the upper word of a full product. Ask for the widening multiplication directly, rather than assembling it from half-width pieces. Keep the portable version as a fallback.
Why it is faster: Hardware produces both halves in one instruction, while the portable form needs four multiplications and several additions. Carrying the two halves as separate words also avoids clumsy code for a built-in double-width type.
Applies elsewhere: Web / backend: Fast range reduction of a random or hashed 64-bit number. • Native / systems: Clock scaling such as ticks to nanoseconds. • Audio / DSP / graphics: Q31 or Q63 gain, taking the high half of a widening product. • Embedded: The 32x32 to 64 instruction on most 32-bit microcontrollers.
Watch out: The built-in exists on some compilers only and not on 32-bit targets. Test the fallback too, because it runs on machines that developers rarely use.
Seen in fmt: bade46aae5 2019-04-13 Used the 128-bit type for the scaled-float multiplication and kept the four-multiplication form for other compilers. • 70561ed13e 2022-01-12 Limited built-in 128-bit integers to the multiplications, noting that they usually give slower code than manual handling of two words. • 3dc26b44d3 2022-01-13 Rewrote the carry of the fallback addition so that compilers recognise it: `high += (low < n)`.
Where it doesn't help: when the compiler recognises the product assembled from halves: it tied, 0.99-1.01x, because the wide multiplication was emitted anyway

### fmt-040 — Keep arithmetic as narrow as the values
Lens: cpu-microopt · Source: fmt · Also: CPython
Principle: Instantiate or select the algorithm for the narrowest type that holds the value, rather than widening everything to the largest type. Often two versions, 32-bit and 64-bit, are enough.
Why it is faster: Narrow division and multiplication have lower latency on many processors, and on 32-bit machines a wide operation takes several instructions or a call. The narrow version also permits tricks with a wider intermediate product.
Applies elsewhere: Web / backend: Typed integer arrays instead of big integers in JavaScript. • Native / systems: 32-bit indices and hashes inside structures that never exceed four billion entries. • Audio / DSP / graphics: 16-bit fixed-point paths, which also double the SIMD lanes. • Embedded: The gain is largest where a 64-bit division is a library routine.
Watch out: Every extra width duplicates code. Negating the most negative value needs unsigned arithmetic of the same width. Write quotient and remainder of the same operands next to each other, so that one division gives both.
Seen in fmt: 3017fc6fb7 2014-02-17 Improved 32-bit integer formatting by parameterising the digit writer on the integer type. • e9b2191689 2014-02-19 Added a 32-bit digit counter next to the 64-bit one. • Also seen in CPython (cpython-103): c7f20f1cc8 2022-01-23 The division of a long integer by one digit was rewritten in this way, because compilers had used a 128-bit division. A comment in the code speaks of up to 20 % on current compilers. • 7c26472d09 2022-01-24 The division by longer numbers got the same form for its trial quotient.
Where it doesn't help: on 64-bit x86 with constant divisors: it tied, 0.97-1.03x

### fmt-041 — Insert a sentinel bit instead of testing for zero
Lens: cpu-microopt · Source: fmt · Also: Valkey, ScyllaDB
Principle: Bit-scan instructions are undefined or slow for zero. When the top bit is unused, shift the word left by one and set the lowest bit. The scan then always finds something, and the constant folds into the result.
Why it is faster: The zero test and its branch or conditional move vanish. Folding the constant subtraction also lets the compiler cancel the correction it adds for reversed bit numbering.
Applies elsewhere: Web / backend: Finding the end of a delimiter-terminated chunk in a word-wise scan. • Native / systems: Slot searches in occupancy bit masks with a guard bit at the end. • Audio / DSP / graphics: Headroom estimation that must also handle a silent block. • Embedded: Avoids a branch on cores whose scan returns a special value for zero.
Watch out: The sentinel must not change valid results, so it needs a bit that real data never uses. The formula depends on which end holds the first byte. Set the bit at an upper limit, and the count of trailing zeros also never exceeds that limit.
Seen in fmt: 028a422eef 2026-11-16 Took over zmij with this scan for the last nonzero digit; its comment explains the avoided range check and the folded subtraction. • Also seen in Valkey (valkey-054): 744b13e302 2024-08-28 The HyperLogLog pattern length uses the count instruction. The guard bit was present before, to end the loop. • e3a958b501 2026-12-03 Calls the compiler builtin directly and explains that the guard keeps its argument from being zero. • Also seen in ScyllaDB (scylladb-040): d43ad8738c 2021-02-15 Added byte searches in arrays of 16 and 32 entries for the radix tree. The compare gives a mask, a bit after the last position is ORed in and the count of trailing zeros is the result.
Where it doesn't help: when the processor has a zero count that is defined for zero: it only tied in a native build, 0.97-1.07x

### fmt-045 — Copy the last partial block into a padded scratch buffer
Lens: cpu-microopt · Source: fmt · Also: Vectorscan
Principle: If the inner loop always reads a fixed block, run it over the data as long as a full block is available. Copy the rest into a zero-filled buffer of sufficient size and run the same loop there. The input itself never needs padding.
Why it is faster: The hot loop has no bounds check inside a block and may read ahead safely. The copy happens once per input, so its cost hardly shows on longer data.
Applies elsewhere: Web / backend: Validators and base64 decoders written for whole blocks. • Native / systems: SIMD parsers whose input ends at a page boundary. • Audio / DSP / graphics: Running a block filter on the last short frame. • Embedded: Feeding a hardware engine that accepts only full words.
Watch out: Zero padding must not be taken for valid data. The scratch buffer needs the longest tail plus one full block of read-ahead. The front can be treated in the same way if the loop also reads in front of the current place.
Seen in fmt: e6b37b4aff 2019-12-21 Ran the UTF-8 decoder over full blocks and handled the remaining bytes in a padded buffer. • 1afe201ae8 2019-12-18 Introduced the split between the block loop and the copied tail. • Also seen in Vectorscan (vectorscan-067): 598f0565cf 2016-03-24 Removed the generated code for the string matcher and introduced zones: up to three, with the first and last held in a buffer of 64 bytes for each.

### fmt-046 — Settle four outcomes by comparison before each division
Lens: cpu-microopt · Source: fmt
Principle: When a loop divides only to find out how many steps remain, compare against several constants first and divide by a larger step. This suits any logarithm-like count where small results are common.
Why it is faster: Comparisons with constants cost one cycle and predict well, while a division costs many cycles and depends on the previous one. Doing one division for every four digits removes three quarters of the chain.
Applies elsewhere: Web / backend: Finding the length of a variable-length integer encoding. • Native / systems: Choosing a size class or tree depth from a byte count. • Audio / DSP / graphics: Choosing an octave or mip level when the platform has no bit scan. • Embedded: A good default where neither a divider nor a leading-zero instruction exists.
Watch out: Uniformly random sizes make the comparisons unpredictable; a bit-scan version is better when the hardware has one.
Seen in fmt: ccbe94189c 2012-12-24 Added the digit counter that handles four digits per division, to make integer formatting faster. • 85ba271639 2021-03-10 Kept the same loop as a shared fallback for types without a bit-scan path, including 128-bit integers.
Where it doesn't help: for numbers of mixed length: a leading-zero count with a table was 2.5-16x faster • when 90% of the numbers are below 100: it ran at 0.79-1.10x of the plain loop

### fmt-047 — Index a table with the fraction bits left by a reciprocal multiplication
Lens: cpu-microopt · Source: fmt
Principle: Multiplying by a scaled reciprocal gives the quotient in the high bits and the remainder, as a fraction, in the bits below. When the remainder only selects a table entry, take a few fraction bits as the index and arrange the table to match, instead of recovering the exact remainder.
Why it is faster: The usual route is multiply, shift, multiply back and subtract. Here one multiplication yields both results, so the second multiplication and the subtraction disappear. The table grows from 100 to 128 entries because a few slots are duplicates or holes.
Applies elsewhere: Web / backend: Splitting timestamps into fields that are only used to look up text. • Native / systems: Hash tables with a constant size, where the fraction selects the bucket. • Audio / DSP / graphics: Phase accumulators, where the fraction bits index a wavetable directly. • Embedded: Useful where a widening multiplication is cheap and a second one is not.
Watch out: The reciprocal is slightly too large, so the index drifts upwards with the value; each entry has to cover its drift. Products above 64 bits wrap: {fmt} adds the lost 2^25 back for the largest inputs.
Seen in fmt: 7ad8004d57 2025-12-26 Added the 128-slot table and the single-multiplication step for 32-bit values. The changelog gives about 3% faster integer formatting. • 7077b016cc 2026-07-11 Restricted the path to types with exactly 32 value bits, since the constant is only valid for them.
Where it doesn't help: when the numbers of digits vary: it ran at 0.91-1.07x of the plain table of digit pairs

### fmt-048 — Peel digits off the front of a fixed-point fraction
Lens: cpu-microopt · Source: fmt
Principle: Scale the number once so that its leading digits form the integer part of a fixed-point value. Each further group of digits then comes from masking the fraction and multiplying by the base. It produces digits in reading order and needs the digit count in advance.
Why it is faster: One reciprocal multiplication is followed only by small multiplications and shifts, which are cheaper than repeated division with remainder. Output goes forwards, so no reversal or second pass is needed.
Applies elsewhere: Web / backend: Fixed-width account numbers, times and amounts. • Native / systems: Printing fixed-precision values that are already held as fractions. • Audio / DSP / graphics: Turning a normalised level into a decimal read-out. • Embedded: Fits microcontrollers with a 32x32 to 64 multiplier but a slow divider.
Watch out: The rounded-up constant is only correct for a limited digit count; prove the error bound or test the whole range. Variable lengths need a dispatch on the digit count, which can cost more than it saves.
Seen in fmt: e37151021e 2017-12-10 Added an integer formatter in this style, selecting the length first and then writing pairs. • ccaae0c019 2017-12-10 Credited the jeaiii itoa project for the 4.32 fixed-point idea. • f443bd3baf 2019-12-05 Removed that formatter again; the plain pair loop stayed as the general path. • 0f42c17d85 2023-01-14 Used the same scheme for nine-digit segments when printing floating-point values with a given precision.
Where it doesn't help: for long lists with evenly mixed lengths: it ran at 0.90-0.98x of the plain digit loop, because the branch on the digit count was mispredicted

### fmt-050 — Replace double-word division by a constant with a precomputed reciprocal
Lens: cpu-microopt · Source: fmt · Also: Go, .NET
Principle: Compilers turn division by a constant into a multiplication only for native widths. For double-word dividends, normalise the divisor, precompute its reciprocal word and do the quotient estimate and corrections by hand. It pays when the divisor is fixed and the division is on a hot path.
Why it is faster: The library routine handles any divisor and may loop or use a slow divide instruction. The reciprocal version costs two word multiplications and a few additions, with a bounded number of corrections.
Applies elsewhere: Web / backend: Modular reduction with a fixed 64-bit modulus in ids or checksums. • Native / systems: Hashing modulo a large prime, or timer conversion with a fixed frequency. • Audio / DSP / graphics: Exact sample-rate conversion of 64-bit positions. • Embedded: The same scheme one size down gives 64 by 32 division without a library routine.
Watch out: The dividend's high word must be below the divisor, so reduce it first. Rare correction steps are easy to miss in tests; add inputs where the remainder is zero and D - 1. A reciprocal made for each number pays only from about ten words on; shorter numbers need one that is stored. Where hardware divides two words by one, feeding each remainder into the next step guarantees that the quotient fits. Measured for this catalogue on a Ryzen 9 7900X: one product modulo a number of 62 bits, with a stored reciprocal and factors of any size, gained 1.20-1.27x over the 128-bit division; with smaller moduli or a factor below 256 it ran at 0.78-1.16x.
Seen in fmt: dcdef1b80e 2026-11-07 Divided by 10^19 with a Möller and Granlund reciprocal instead of the 128-bit division call; the message reports about 1.8x faster 128-bit formatting on arm64. • Also seen in Go (golang-107): d54a9a9c42 2020-08-25 Replaces the division in the loop over the words of a big number by a multiplication with a prepared reciprocal; on arm64, 100 words go from 3.44 to 1.30 µs, while 2 words get 5.39% slower. • Also seen in .NET (dotnet-123): c43fc89660 2024-10-30 Used the 128-by-64-bit division instruction on x64 for dividing 128-bit unsigned numbers by 64-bit ones. • 44eca5fbb0 2026-04-23 Rewrote 128-bit division on its own in place of the algorithm taken over from big integers, with less work for this fixed size and early returns for simple cases. • ca99c8084c 2025-02-03 Used 64-by-32-bit division in decimal arithmetic where the quotient is known to fit.

### fmt-051 — Derive digit counts for power-of-two bases from the bit length
Lens: cpu-microopt · Source: fmt
Principle: In base 2^k each digit covers exactly k bits. The number of digits is therefore the position of the top bit divided by k, plus one. No loop over the digits is needed.
Why it is faster: A bit scan and a division by a small constant replace a loop whose trip count depends on the data and whose exit is mispredicted.
Applies elsewhere: Web / backend: Lengths of base32 or hexadecimal ids and of LEB128 integers. • Native / systems: Page-table depth or radix-tree height for a given address. • Audio / DSP / graphics: Exponents for block floating point and headroom estimation. • Embedded: One instruction on cores with a leading-zero count.
Watch out: Zero still needs one digit, which `n | 1` provides. Division by 3 for octal is a multiplication, so only k = 1, 2 and 4 are free.
Seen in fmt: 605b603735 2021-03-10 Used the bit scan for 32-bit values in hexadecimal, octal and binary digit counting.
Where it doesn't help: when every value has one digit, in a baseline build: the shift loop ran 1.47-1.61x faster

### fmt-054 — Test divisibility and divide with one modular multiplication
Lens: cpu-microopt · Source: fmt · Also: Go, CPython
Principle: Multiplying by the inverse of an odd divisor modulo the word size gives the exact quotient when the division has no remainder, and a very large number otherwise. A rotation handles factors of two in the same test. The value must be nonzero if the loop is to end.
Why it is faster: Remainder by a constant takes a widening multiplication, shift, multiplication and subtraction, then the quotient has to be kept. Here a single low multiplication, a rotation and a comparison yield both answers.
Applies elsewhere: Web / backend: Checking whether an id belongs to a shard in a scheme with a constant modulus. • Native / systems: Recovering an index from a pointer difference with a constant element size. • Audio / DSP / graphics: Finding frames that fall on a multiple of a hop size. • Embedded: Needs only the low half of a product, which even small cores have.
Watch out: Zero is a multiple of everything, so the loop never ends for it. The inverse belongs to one word size; using a 32-bit constant with 64-bit values gives wrong answers. For binomials, tables of the odd parts and inverses of factorials leave three products and one shift.
Seen in fmt: 10642e6082 2022-02-08 Rewrote trailing-zero removal with inverses of 5 and 25 and a rotation, removing two zeros per step. • 0e72a3ecec 2026-11-16 Kept the idea as a small helper that returns the quotient, or a value above the limit when n is not a multiple. • Also seen in Go (golang-102): a28a942768 2019-03-09 Lets the compiler use this rule for unsigned numbers; the check gets 24.28% to 49.96% faster on amd64, for example 2.52 to 1.26 ns with 32 bits. • 4d9dd35806 2019-04-05 Extends it to signed numbers with one more addition; 30.33% to 46.48% faster in the rows of the message. • 44343c777c 2019-04-23 Handles powers of two for signed numbers with a mask, `x & (d - 1) == 0`, without the correction that a signed division needs; 1.78 to 0.81 ns with 64 bits. • Also seen in CPython (cpython-093): 02b5417f11 2021-12-28 Uses tables of the odd parts of factorials and of their inverses for binomial coefficients with n up to 67; the exponent of two is found by counting one-bits. A table for the exponents replaced this counting three days later (0b58bac3e7).
Where it doesn't help: when no value has a trailing zero: the plain loop ran 1.76-2.7x faster

### fmt-055 — Read quotient and divisibility from different bits of one product
Lens: cpu-microopt · Source: fmt
Principle: For a small bounded number, `n * M` with a rounded-up reciprocal M holds the quotient in the top bits. A field below it is zero exactly when n is a multiple of the divisor. Both answers come from shifts and masks of the same product.
Why it is faster: One small multiplication replaces a division and a remainder. With a bounded n the product even fits in a 32-bit word.
Applies elsewhere: Web / backend: Calendar rules such as every tenth or hundredth item. • Native / systems: Ring buffers and tiled layouts with constant small sizes. • Audio / DSP / graphics: Detecting beat or bar boundaries from a small tick counter. • Embedded: One 16-bit multiplication on an 8-bit or 16-bit core.
Watch out: Valid only up to a small limit. Verify all values in the range, since the check costs nothing at build time.
Seen in fmt: f7a809be6e 2022-01-23 Documented the two conditions on the constant and derived it from the divisor and the bit counts instead of listing magic numbers. • 0c8ffe9b0f 2020-09-18 Introduced the divisibility checks by small powers of ten with the shortest-float algorithm.

### fmt-056 — Choose the scale so that a decimal split becomes a bit split
Lens: cpu-microopt · Source: fmt
Principle: When a scaled number is to be split into a head and one more digit, scale it so that the head is the integer part. The next digit then comes from the fraction bits by a multiplication with the base. No division by ten is needed afterwards.
Why it is faster: A division by ten is a widening multiplication plus a shift and a second multiplication for the remainder, all in the longest dependency chain. The fraction is already in a register, and both parts are computed in parallel.
Applies elsewhere: Web / backend: Splitting a price or duration into units and one decimal. • Native / systems: Hash-to-bucket mapping that also needs a secondary hash from the fraction. • Audio / DSP / graphics: Phase accumulators, with the integer part as index and the fraction for interpolation. • Embedded: Fixed-point sensor scaling to one decimal without a divider.
Watch out: The scale factor is normally rounded, so the fraction carries an error of a few units in the last place. Digits near a rounding boundary need a check.
Seen in fmt: 028a422eef 2026-11-16 Took over zmij with this optimisation by Xiang JunBo; the code comment says that it eliminates the division by 10 from the critical path.
Where it doesn't help: in a native build: it tied with dividing by ten, 0.95-0.97x; the baseline build gained 1.2x

### fmt-057 — Round half to even with one biased addition
Lens: cpu-microopt · Source: fmt
Principle: Rounding to a multiple of a power of two means adding something and clearing the low bits. Add half of the unit minus one, plus the lowest kept bit. Ties then go up only if the kept part is odd.
Why it is faster: One addition replaces the extraction of the remainder and two comparisons with branches. The rounding outcome is data dependent and nearly random, so avoiding the branch matters.
Applies elsewhere: Web / backend: Rounding money held in binary fixed point. • Native / systems: Software floating point and conversion to half precision. • Audio / DSP / graphics: Reducing sample word length without a bias. • Embedded: Q-format arithmetic in filters and controllers.
Watch out: The addition can carry out of the word, so detect the wrap or keep a spare bit. Decimal units need the general comparison.
Seen in fmt: 028a422eef 2026-11-16 Took over zmij, whose hexadecimal output rounds this way and lets the carry run into the leading digit.
Where it doesn't help: in a native build: it gained only 1.02-1.07x over the vectorised comparisons • with a predictable outcome: the baseline build tied as well

### fmt-058 — Detect tag conflicts in several fields with one addition
Lens: cpu-microopt · Source: fmt
Principle: Give each field in a packed word a small tag and one spare bit above it. Choose the tag codes so that adding two set tags always carries into the spare bit, while adding an unset tag never does. One addition and one mask then check all fields together.
Why it is faster: The comparison of each field with its counterpart, and the branches for it, become one addition, one mask and one test. It is SIMD inside an ordinary register.
Applies elsewhere: Web / backend: Checking several small quotas packed in one counter word. • Native / systems: Saturation or carry checks on packed counters. • Audio / DSP / graphics: Overflow detection when adding packed pixels. • Embedded: Validating several state fields in one interrupt-safe operation.
Watch out: Mask out the payload first, or it carries into the tags. The spare bits must be zero in both operands.
Seen in fmt: b776cf66fc 2025-03-01 Packed a text style with two colours into 64 bits and checked both colour kinds with one addition and overflow bits, as its layout comment explains.

### fmt-059 — Turn an alignment option into a shift amount
Lens: cpu-microopt · Source: fmt
Principle: The share of padding that goes to the left is all, none or half of it. Express this as a right shift by 0, a large number or 1, looked up by the option. One expression covers all alignments.
Why it is faster: One small table load and one shift replace a switch with three outcomes and separate code for each. The rest of the padding is a subtraction.
Applies elsewhere: Web / backend: Table layout in terminal tools with a per-column alignment. • Native / systems: Rounding modes or scaling options encoded as shifts. • Audio / DSP / graphics: Pan positions left, centre and right as gain shifts. • Embedded: Text placement on character displays without a multiply.
Watch out: A shift of 31 gives zero only below 2^31, and a shift by the full word width is undefined. The default may differ by type, for example right for numbers.
Seen in fmt: 3e69847616 2020-04-29 Replaced the branches on the alignment by a table of shifts. • e3ebf366a6 2021-09-06 Put the small table into the function as a string literal, so that it needs no separate object.
Where it doesn't help: in a native build, where the compiler vectorises the switch: the plain switch ran 1.79-1.89x faster • with a constant alignment, in a baseline build: it ran at 0.95x of the switch

### fmt-060 — Erase argument types at the call and keep one shared worker
Lens: compiler-build · Source: fmt · Also: Cap'n Proto
Principle: Let the generic function do nothing but turn its arguments into a uniform array of tagged values. A single non-generic worker then handles every call. It fits interfaces with many call sites and argument combinations but few basic value kinds.
Why it is faster: Machine code for the worker exists once instead of once per combination, which saves instruction cache, binary size and compile time. The cost is one indirect or switched dispatch per argument.
Applies elsewhere: Web / backend: Prepared-statement binding: one executor for all parameter lists. • Native / systems: Tracing macros that store raw arguments and a type string. • Audio / DSP / graphics: Command queues between interface and audio thread with tagged parameters. • Embedded: One worker keeps variadic logging affordable in small flash.
Watch out: The worker can no longer specialise, so tiny hot calls may prefer a dedicated path. The items refer to the caller's data and must not outlive the call.
Seen in fmt: beb00edf73 2014-09-23 Passed argument types separately from the values, which prepared the compact argument list for variadic calls. • cf04d98d06 2015-03-24 Encoded all argument types of a call in one integer, so that the array holds only values. • cad876be4c 2024-09-06 Simplified the call site to one aggregate of descriptor and values. • 4fcb22bf65 2026-09-06 Describes the benchmark behind the size claims: 100 translation units with several calls each, compared with other formatting methods. • Also seen in Cap'n Proto (capnp-033): 4db1f9d6af 2026-12-01 Failed checks now share one formatter per type. The message reports machine code smaller by 22.6% in the `capnp` tool, 14.3% in the HTTP benchmark and 19.8% in the JSON benchmark, with the benchmarks that throw executing 0.3-0.7% more instructions. • c075066257 2013-09-12 An earlier use of the same idea: promise nodes were made mostly independent of the result type by passing the output as a type-erased parameter.

### fmt-062 — Store one function pointer instead of a virtual interface
Lens: compiler-build · Source: fmt · Also: EnTT
Principle: If an abstraction has a single overridable operation that is rarely called, keep its address as a plain field. All other operations are ordinary inline code on shared fields. The slow operation handles every difference between variants.
Why it is faster: There is no table per class, no run-time type data and no virtual destructor, which reduces binary size. The hot path tests size against capacity and never makes an indirect call.
Applies elsewhere: Web / backend: One flush callback on a response writer. • Native / systems: Stream readers with a refill function. • Audio / DSP / graphics: Block sources that expose a buffer and one "render next block" pointer. • Embedded: Driver structures with a single callback in place of a class hierarchy.
Watch out: The callback has to leave the fields consistent, including when it cannot grow. With several overridable operations, a shared constant table of pointers is smaller per object.
Seen in fmt: 63ce170853 2024-01-02 Replaced the virtual grow function of the buffer by a function pointer. • e253b371b2 2020-04-19 Held the allocator as a member rather than a base class, so that no type information is generated for it. • Also seen in EnTT (entt-036): c5679b208f 2019-12-31 Similar idea in the registry's group data: a virtual base class gave way to plain function pointers. • e216144d07 2021-07-29 "optimize single function vtables": the type of the table member is picked at compile time, a function pointer for one-function concepts and a pointer to the table otherwise.

### fmt-064 — Validate constant input at compile time
Lens: compiler-build · Source: fmt
Principle: Patterns, queries and schemas that are literals in the source can be checked by the compiler. The run-time path can then rely on them and report only cheap errors. It needs a parser that runs in both worlds.
Why it is faster: Checks move from every call to one build. Errors also surface before the program runs. The run-time code loses branches and error texts.
Applies elsewhere: Web / backend: Typed SQL and route definitions checked in the build. • Native / systems: Regular expressions and state machines validated during constant evaluation. • Audio / DSP / graphics: Shader interface layouts checked against host structures. • Embedded: Pin assignments and register maps verified with static assertions.
Watch out: Input from users or files still needs the run-time check, through a separate entry point. Heavy compile-time work slows every build that includes it.
Seen in fmt: 780b44bf82 2017-11-04 Added the compile-time check of format strings. • 1e1ac6e964 2020-04-22 Placed the argument index checks in a compile-time context, because at run time they would add substantial overhead and be redundant. • bfd0129b91 2025-11-04 Stopped running the check at run time on compilers without guaranteed compile-time evaluation.

### fmt-069 — Write hot headers so that unoptimised builds stay small
Lens: compiler-build · Source: fmt
Principle: Debug builds translate every abstraction literally. Use forms that need no code there, such as enumerators for constants and plain fields for wrappers. Force inlining only in release builds.
Why it is faster: Without the optimiser each helper means a call, stack traffic and copies. Fewer layers mean fewer instructions. Forced inlining would repeat the unoptimised body at each call site.
Applies elsewhere: Web / backend: Development bundles that must stay responsive without minification. • Native / systems: Games and engines that are played in debug builds. • Audio / DSP / graphics: Real-time audio that has to run without drop-outs in a debugger. • Embedded: Debug images that still have to fit the flash.
Watch out: Do not make release code worse for the sake of debug builds. Macros instead of functions are harder to step through.
Seen in fmt: 7ba6420540 2024-01-09 Used enumerators instead of constexpr variables, because the latter may generate code. • f1e3016c13 2024-09-04 Stored pointer and size directly instead of a nested string view. • ef7a566413 2025-11-03 Stopped forcing inlining in debug mode, which cut the debug size in the bloat test from about 200k to about 85k. • 35c71ff536 2021-03-27 Restricted a lightly optimising compiler directive to builds that are otherwise unoptimised.

### fmt-072 — Replace a heavy dependency by the few lines you need
Lens: compiler-build · Source: fmt
Principle: Measure what each included header costs. If a large one is used for one small function or constant, write that function yourself or declare just the needed name. It pays most in headers that many files include.
Why it is faster: Standard and system headers can bring in tens of thousands of lines, which the compiler reads for every file. A loop of three lines costs nothing by comparison.
Applies elsewhere: Web / backend: Replacing a utility package by one local function. • Native / systems: Build analysis with compiler time reports before cutting includes. • Audio / DSP / graphics: Keeping vendor SDK headers in one source file. • Embedded: Avoiding stream or locale headers that also pull in code.
Watch out: Own versions must match the original in edge cases. Declaring standard library names yourself is fragile and formally not allowed.
Seen in fmt: b5dac0f0f8 2020-11-11 Dropped the algorithm header from the main one with the comment that it is very slow to compile in C++20. The changelog for 8.0 reports a preprocessed header about 20% smaller. • 253d63159f 2020-09-26 Declared the needed system function instead of including the Windows header. • 0e3e61cc0a 2024-01-03 Removed the numeric limits header. • 1b7d9db0ce 2024-01-06 Forward-declared the string type in the core header rather than including its definition.

### fmt-073 — Refer to a heavy optional type through an opaque pointer
Lens: compiler-build · Source: fmt
Principle: If an interface only passes a rarely used, expensive type along, store an untyped pointer to it. Only the implementation that uses the type includes its definition and converts back. The absence of the object is a null pointer.
Why it is faster: Files that never use the feature do not parse its header. Passing a pointer is also cheaper than copying an object with reference counting, and the default case is a null test.
Applies elsewhere: Web / backend: Passing an optional tracing context as an opaque handle. • Native / systems: Hidden implementation pointers and C interfaces. • Audio / DSP / graphics: Host-specific data handed through a neutral processor interface. • Embedded: User context pointers in driver call-backs.
Watch out: The conversion back is unchecked, so there must be exactly one possible type. The object has to live longer than the reference.
Seen in fmt: 7f351dec27 2017-12-03 Separated the core from the locale header. • 489fd7ca4b 2025-08-31 Placed one such reference class in the base header, with the comment that it avoids the heavy include.

### fmt-075 — Merge call sites that differ only in data
Lens: compiler-build · Source: fmt
Principle: If several branches end in the same expensive generic call with different arguments, compute the arguments in the branches and call once at the end. Small single-use types that force separate instantiations can go as well.
Why it is faster: Each inlined or instantiated copy of the callee adds its whole body. After the change there is one copy, and the branches only select values.
Applies elsewhere: Web / backend: Building one query object instead of three nearly equal fetch calls. • Native / systems: Switches whose cases differ only in constants, turned into a table. • Audio / DSP / graphics: One draw call with parameters rather than a branch per material. • Embedded: Merging register sequences that differ in one value.
Watch out: Merged code can carry run-time tests into a hot loop that the branches had avoided. Keep separate copies where the specialisation pays.
Seen in fmt: 9ac1eebd47 2020-04-29 Reduced the library size by replacing separate writer types and duplicated branches with shared ones.

### fmt-076 — Keep the names of generic instantiations short
Lens: compiler-build · Source: fmt
Principle: Full type names, including all template parameters, end up in the symbol table. Replace long standard types in frequently used signatures by a small named type of your own. Compute helper types in default parameters, not in the signature.
Why it is faster: Shorter names mean smaller object files, libraries with exported symbols and debug information. Linking and dynamic symbol lookup compare fewer bytes.
Applies elsewhere: Web / backend: Property name mangling in bundles. • Native / systems: Expression templates and lambdas in public signatures. • Audio / DSP / graphics: Processor graphs expressed as nested types. • Embedded: Keeps symbol-heavy debug files and link times manageable.
Watch out: Run-time speed does not change. Renaming exported types breaks binary compatibility.
Seen in fmt: 2833c76f22 2019-06-01 Moved a computed type into a default template parameter to reduce the symbol size. • 24b677d053 2021-05-20 Introduced a dedicated output iterator class for the common character type. • c9d233c0a4 2024-01-02 Made it an independent class instead of one derived from the standard iterator. • 1e0c6cdc3b 2024-09-03 Shortened class and parameter names for the same reason.

### fmt-079 — Format three small fields with one multiplication
Lens: simd · Source: fmt
Principle: Place several small numbers in separate lanes of one wide integer. One multiplication by a reciprocal, one mask and one shift then act on all of them. Every lane needs enough spare bits for its product.
Why it is faster: Three divisions, three table loads and eight byte stores become a handful of register operations and one eight-byte store.
Applies elsewhere: Web / backend: Log timestamps, by far the most frequent formatted value in a server. • Native / systems: Dotted or colon-separated addresses with fixed-width fields. • Audio / DSP / graphics: Time codes in hours, minutes, seconds and frames. • Embedded: Clock displays that redraw several times a second.
Watch out: A field of 100 or more spills into its neighbour, so validate first. The store needs swapped bytes on big-endian machines.
Seen in fmt: 67cb2dad37 2021-09-10 Used the packed form for the `%F` date with zero-padded month and day. • 92614ecbf9 2021-09-13 Extended it to `%T` and `%D` with the separator as a parameter.
Where it doesn't help: in a native build: it gained only 1.03-1.05x over the vectorised plain version • in a baseline build: a table of digit pairs was 1.2x faster

### fmt-080 — Jump to the next delimiter with a vectorised search
Lens: simd · Source: fmt · Also: SuperCollider
Principle: When special bytes are rare in long text, use the platform's byte search to find the next one and handle everything before it as one block. If two bytes are special, search for the one that matters and check the skipped part for the other.
Why it is faster: The library routine examines 16 to 64 bytes per step, compared with one per step and several branches in a character loop. The text between delimiters is then copied as a block.
Applies elsewhere: Web / backend: Template engines, multipart boundaries and CSV with long fields. • Native / systems: Log scanning, line splitting and lexers skipping comments. • Audio / DSP / graphics: Finding the next event or marker in a mostly empty mask. • Embedded: Word-at-a-time search where no vector unit exists.
Watch out: Set-up costs make it slower on short strings or dense delimiters. The second search must stay inside the first segment, or the pass becomes quadratic.
Seen in fmt: e7e9578ed4 2018-07-14 Parsed with two byte searches per segment; the code comment gives up to 2.5 times the speed of a naive single pass on big format strings. • 5614289dd8 2018-09-09 Optimised and simplified the loop around these searches. • 3302fd1088 2020-11-08 Used the byte search for `%` in the printf-style parser. • Also seen in SuperCollider (supercollider-009): 02be582b53 2012-06-20 The split method searches for the separator from an offset and copies ranges, and accepts longer separators and other sequences. The commit was reverted two months later (bf2f488a43) because it broke the splitting of strings, and the current source adds one character at a time again.
Where it doesn't help: with a delimiter about every 5 bytes: the byte loop ran 1.16-1.54x faster; testing for both bytes in one vector pass was up to 4.5x faster

### fmt-082 — Leave the gap while writing instead of shifting afterwards
Lens: memory-layout · Source: fmt
Principle: If a separator has to go inside a sequence, produce the part behind it, then the separator, then the part before it. With backward generation all positions are known. Nothing that has been written has to move.
Why it is faster: The shifted bytes would be read right after being written in other widths, which stalls on the pending stores. Writing in place also removes the extra copy.
Applies elsewhere: Web / backend: Building a length-prefixed frame by leaving room for the header. • Native / systems: Inserting thousands separators during conversion. • Audio / DSP / graphics: Interleaving a header into a sample block at a known offset. • Embedded: Avoids overlapping moves on slow external memory.
Watch out: The position of the gap has to be known in advance. For very short outputs a single wide store plus one byte move may still win.
Seen in fmt: 7e4bc94510 2021-10-09 Wrote the fraction digits backwards, then the decimal point, then the integer part, instead of writing all digits and shifting some.
Where it doesn't help: for lists of 64,000 or more numbers: shifting the front part afterwards ran 1.14-1.37x faster in a native build, up to 1.19x in a baseline build

### fmt-084 — Pack the type tags of a short list into one integer
Lens: memory-layout · Source: fmt
Principle: If a list has few elements and each tag needs only a few bits, store all tags in a single integer constant. The array itself then holds bare values. A longer list falls back to an array of tagged values.
Why it is faster: The integer is known at compile time, so a call loads one constant instead of storing a tag beside each value. The array loses its padding, which saves half its size for 8-byte values. Fewer stores also mean smaller call sites.
Applies elsewhere: Web / backend: Column type codes for a result row in one number. • Native / systems: Calling-convention descriptors and small tuple layouts. • Audio / DSP / graphics: Describing which inputs of a node are connected and of which kind. • Embedded: Message schemas with 4-bit field types in one 32-bit word.
Watch out: The shift by 4 * i must stay below the word size. A new kind may not fit the tag width, which forces a wider tag and a shorter list.
Seen in fmt: cf04d98d06 2015-03-24 Packed the argument types of a call into one integer. • 8d2559bd96 2015-04-20 Stored plain values instead of tagged arguments when the types fit the packed form. • bcf3fcd673 2018-11-30 Reserved one descriptor bit to say that a list is not packed. • 02a6fe59fb 2020-05-09 Returned from five to four bits per tag, which allows more packed arguments.

### fmt-085 — Keep rare metadata in a hidden slot before the array
Lens: memory-layout · Source: fmt
Principle: If only a few arrays need extra data, reserve one element in front of the first one and set a flag. The pointer still addresses the first real element. Ordinary users pay neither a parameter nor a field.
Why it is faster: The common call passes the same two words as before and does not store a null pointer. The rare case costs one extra element and one flag test.
Applies elsewhere: Web / backend: Optional debug information in front of a buffer in a native addon. • Native / systems: Allocator headers and length-prefixed strings. • Audio / DSP / graphics: Optional automation data attached to a parameter block. • Embedded: Descriptors that carry a prefix only for some message types.
Watch out: Reading the slot without testing the flag reads foreign memory. Every function that builds or copies such arrays has to respect the hidden element.
Seen in fmt: 8a4630686e 2020-04-14 Moved the table of named arguments behind the element before the first argument, with the comment that this avoids bloating the argument list object. • fdcf7870a2 2020-04-11 Kept names and indexes of named arguments in an array on the caller's stack.

### fmt-087 — Carry a very short string and its length in one integer
Lens: memory-layout · Source: fmt
Principle: A string of up to three bytes fits in a 32-bit integer together with its length in the top byte. Appending a character is an OR plus an addition. The whole value passes in a register.
Why it is faster: There is no array on the stack, no pointer and no aliasing for the optimiser to worry about. An empty string is the value zero, so one test skips the output.
Applies elsewhere: Web / backend: Two-letter country and language codes as integers in maps. • Native / systems: Four-character codes and file signatures. • Audio / DSP / graphics: Short MIDI messages with status, two data bytes and length. • Embedded: Command mnemonics of up to three letters.
Watch out: Only strings without zero bytes can use zero as the end mark. The capacity is hard, so a fourth byte would overwrite the length.
Seen in fmt: af567538a0 2021-03-11 Packed sign and base prefix of integers into one 32-bit integer instead of a small character array.
Where it doesn't help: when the string is built byte by byte: it tied with a small array, 0.93-1.15x • with prefixes of random length: storing always and moving on by a condition was 1.4-7x faster

### fmt-088 — Write to one buffer type and adapt destinations at the edges
Lens: memory-layout · Source: fmt
Principle: Let the core produce into contiguous memory only. Wrap every other destination, such as an iterator, a bounded array or a counter, in a small buffer that flushes when full. The core is then compiled once and works in bulk.
Why it is faster: Contiguous writes need one capacity check per run, not one abstract step per element. The code of the core is not repeated for each destination type.
Applies elsewhere: Web / backend: Encoders that target sockets, strings and files through one writer. • Native / systems: Compressors working on input and output windows. • Audio / DSP / graphics: Processing in internal blocks regardless of the host's block size. • Embedded: One formatter for UART, display and flash log.
Watch out: Short outputs to a slow destination gain an extra copy. Errors in the destination appear only at a flush, which must not be forgotten.
Seen in fmt: eb90da2e82 2020-07-18 Erased the output iterator type by formatting into a buffer. • a2c4fed981 2020-07-10 Avoided a second buffer when the destination already is contiguous. • 1aa98f8b93 2021-09-09 Wrote length-limited output directly into the destination, then switched to a scratch buffer that only counts.

### fmt-089 — Recognise a wrapped container and append in bulk
Lens: memory-layout · Source: fmt
Principle: A generic element-by-element output often hides a contiguous container. Detect this case, fetch the container and append the whole range at once. The result is identical.
Why it is faster: One reservation and one block copy replace a capacity check, a store and a size update per element. The block copy can use vector instructions.
Applies elsewhere: Web / backend: Passing arrays to a stream's batched write instead of one call per item. • Native / systems: Specialising algorithms for contiguous iterators. • Audio / DSP / graphics: Using a block copy when a channel view turns out to be tightly packed. • Embedded: Handing a contiguous buffer to DMA rather than looping.
Watch out: The container may alias the source range, for instance when it appends to itself. Detection must not match user types with special push behaviour.
Seen in fmt: 192859c2b5 2022-09-12 Wrote directly to the buffer when the output is a back-inserter into one. • 7b2c4d064b 2026-03-25 Used bulk append and insert for back-insert iterators of containers that support them. • 168df9a064 2024-10-26 Appended whole ranges to any container behind a back-inserter that offers a range append. • e4f57bfd7f 2020-07-11 Added an append overload so that whole ranges reach the buffer.

### fmt-093 — Hold one lock for the whole operation, and buffer when callbacks may lock
Lens: concurrency · Source: fmt · Also: BLAKE3, Git
Principle: Taking a lock once around a series of small writes is cheaper than locking for each. It is only safe if no foreign code runs inside that could need the same lock. Classify the participants and use a private buffer for the unknown ones.
Why it is faster: One atomic pair replaces many, and the output of a message stays together. The safe group avoids a copy, while the rest pays for the buffer only.
Applies elsewhere: Web / backend: Holding a connection for a batch of statements when no hook can query. • Native / systems: Iterating a map under its lock only with trusted callbacks. • Audio / DSP / graphics: Applying a batch of parameter changes under one short lock. • Embedded: Holding a bus for a sequence of transfers.
Watch out: The default for unknown types must be the safe one. Long work under the lock blocks other threads, even if it cannot deadlock.
Seen in fmt: 3bc6cc1e63 2024-03-02 Selected the direct path only when no argument type may take a lock. • 7f951f2502 2024-06-23 Declared range formatting free of locks, so that it uses the direct path. • 8db8f22490 2024-05-09 Did the same for joined ranges. • Also seen in BLAKE3 (blake3-042): ec1233b 2020-01-13 The raw output loop of b3sum locks standard output once before writing blocks. • Also seen in Git (git-145): 82912d1de8 2015-04-16 Locks once per line: 18.9 to 11.0 s for a file of 1.6 GB with names (best of three). • f80c153bea 2015-04-16 Tests for free space in the buffer before calling the function that enlarges it: 10.9 to 8.6 s. • 0cc30e0e84 2015-04-16 Uses the library function for whole lines if there is one: 8.6 to 6.8 s (both best of five).

### fmt-094 — Use an unsynchronised, larger buffer for output with one owner
Lens: io · Source: fmt · Also: FLAC
Principle: Standard streams lock on every call and use small buffers. When a file is written by one thread, keep your own buffer and write to the system only when it is full. A size of tens of kilobytes is a good starting point.
Why it is faster: Each lock and unlock is an atomic operation, and each system call costs far more than copying a line. A larger buffer divides the number of system calls. Formatting directly into it also saves a copy.
Applies elsewhere: Web / backend: Access logs written by one worker, or static export files. • Native / systems: Database dumps, compilers writing assembly text. • Audio / DSP / graphics: Streaming a recording to disk from one writer thread. • Embedded: Collecting a flash page before programming it.
Watch out: Data still in the buffer is lost in a crash, so flush important messages. Use from two threads needs an outer lock. Errors show up only at flush or close. Check the kind of target first: a pipe or terminal usually wants the data soon, a disk file does not.
Seen in fmt: f69b6eaabd 2020-06-28 Added an output file class with its own buffer and no synchronisation. • 7c4c5c79d2 2020-08-01 Made the buffer size a parameter. • 2a69f56769 2020-08-05 Tuned the default to 32 KiB; the changelog reports 5 to 9 times the speed of `fprintf` together with compiled formats. • Also seen in FLAC (flac-046): 6a6207b52a 2014-09-24 Gave the output file of the encoder a buffer of 10 MB; the message names slow encoding on highly fragmented disks, in particular on Windows. • e863247777 2014-09-28 Limited the change to Windows, because it is only really needed there. • f0ee453c23 2015-12-12 Used the large buffer only if the output is a disk file, because it is undesirable for a pipe, for example.

### fmt-097 — Give a stream interface your own buffer rather than a string stream
Lens: io · Source: fmt
Principle: When a library insists on writing to its stream type, supply a minimal sink that appends to the buffer you already have. The detour through a separate string object disappears. The sink only implements the few functions that are called.
Why it is faster: A string stream allocates, grows its own string and is then copied out. The adapter writes into existing memory. The heavy stream header may become unnecessary too.
Applies elsewhere: Web / backend: Piping a serialiser into the response stream, not into a string. • Native / systems: Memory-backed file objects over an existing arena. • Audio / DSP / graphics: Encoders that write to a caller-supplied ring buffer. • Embedded: Redirecting a library's character output to a UART.
Watch out: Constructing the stream object itself still has a cost. Errors that the library records in the stream state must be checked.
Seen in fmt: c240d98ffd 2021-12-05 Replaced the string stream for localised time by a plain stream on a buffer adapter. • fc5e59fe4a 2022-09-02 Wrote localised integers to the output directly rather than returning a string from a string buffer.

### fmt-099 — Offer a size switch that drops tables and special paths
Lens: platform · Source: fmt · Also: Opus, BoringSSL
Principle: Fast paths, large tables and rare features cost space that some users do not have. Group them behind one build setting with few levels, tested in the source as an ordinary constant. Small and fast variants must give the same results.
Why it is faster: Dead branches on a constant are removed entirely, including the data they refer to. Small devices get a small binary, and all others keep the speed.
Applies elsewhere: Web / backend: Builds with and without locale or time zone data. • Native / systems: Configuration options of an embedded database. • Audio / DSP / graphics: Quality levels with smaller wavetables or impulse responses. • Embedded: The main case: one library for small and large devices.
Watch out: Every option multiplies the test matrix, so keep the levels few. Mixing files compiled with different settings violates the one-definition rule. For levels beyond the chosen maximum, return a clear error.
Seen in fmt: 5eb023cd56 2024-08-29 Added the switch and turned off digit counting tables and other special paths with it. • f213d83306 2024-08-29 Extended it to locale support. • 377cf203e3 2024-08-25 Added a setting that treats built-in types like user types, described as a trade between library size and size per call. • 3ada4aed20 2024-09-08 Made the Unicode tables optional. • c0ef0de0f5 2026-11-29 Selected compressed floating-point tables when the compiler itself is asked for small size. • Also seen in Opus (opus-081): 9bac46c8 2026-10-17 In `src/mapping_matrix.c`, `src/mapping_matrix_hoa.c` and `src/mapping_matrix.h`, each order's projection matrix is wrapped in `#if MAPPING_MATRIX_MAX_AMBISONIC_ORDER >= N`, with `OPUS_AMBISONICS_MAX_ORDER` (default 5) set via autotools/CMake/meson. Message: "The projection matrices for all 12 orders take 181 KiB of .rodata"; "max order 5 659.9 KiB -7.1 KiB (default)" and "max order 1 653.7 KiB -13.3 KiB" against 667.0 KiB. • Also seen in BoringSSL (boringssl-038): 8519ca628a 2026-12-10 The P-384 base-point code runs with a 3 KiB table in size-optimized builds. Compared with the generic code there, the listed operations take 70 to 92 percent less time; compared with the 45 KiB table of normal builds they take 0.7 to 52.6 percent more. • d6467d0883 2026-12-10 Introduces the parameterized comb and with it replaces a 195 KiB table by one of 45 KiB at nearly the same speed.
