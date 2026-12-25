# yyjson — technique cards (32)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### yyjson-NNN " yyjson.md

### yyjson-001 — Detect a uniform layout from stored sizes and switch to direct indexing
Lens: algorithms · Source: yyjson · Also: Lucene
Principle: If all elements happen to have the fixed size, the position of element k is a multiplication. Test this in constant time by comparing the recorded total size with the size that uniform elements would give.
Why it is faster: Indexed access drops from O(k) steps to one address computation for the common case of flat arrays. The test uses two numbers that are already in the header.
Applies elsewhere: Web / backend: JSON arrays of numbers or strings, rows without optional columns. • Native / systems: Variable-length record files where all records have the same length; strings with one byte per character. • Audio / DSP / graphics: Streams with a constant frame size: seek by multiplication, not by scanning. • Embedded: Packet logs with equal-sized entries.
Watch out: A loop over get(index) stays quadratic when the layout is not uniform. Offer an iterator and recommend it.
Seen in yyjson: e6a8caae2b 2020-10-08 unsafe_yyjson_arr_is_flat compares length and offset; yyjson_arr_get and yyjson_arr_get_last index directly when it holds. • Also seen in Lucene (lucene-016): bf074502df 2024-04-01 Leaf blocks of the term dictionary whose suffixes all have the same length are searched by binary search. The flag for equal lengths was already in the format.

### yyjson-003 — Point at the tail of a circular list to reach both ends
Lens: algorithms · Source: yyjson
Principle: Link the elements in a ring and let the owner keep only the last one. The first is one step further, so appending, prepending and removing the first element take constant time with one pointer per element.
Why it is faster: It saves the second owner pointer and all "previous" pointers. Rotation is just another choice of the tail. Fixed-size nodes suit a pool.
Applies elsewhere: Web / backend: Round-robin server lists. • Native / systems: Scheduler run queues, intrusive lists in objects of limited size. • Audio / DSP / graphics: Voice allocation lists that rotate by one pointer. • Embedded: One pointer per node matters with small RAM.
Watch out: Loops must stop by count or by meeting the tail, since there is no null. Removing the last element must reset the owner. Measured for this catalogue on a Ryzen 9 7900X: appending tied with separate head and tail pointers at 0.93x to 1.02x, so against those it saves only one pointer per list.
Seen in yyjson: e6a8caae2b 2020-10-08 Mutable arrays and objects link their children in a cycle, and the container points to the last one; append, prepend and remove-first need no loop. • 556ca9d081 2021-09-28 Rotation of an object moves the container pointer, and insertion is append plus rotation. • 6f24d4915c 2021-09-29 Insertion at index 0 keeps the old tail pointer after the append and becomes constant time, instead of rotating through all pairs.

### yyjson-004 — Copy a packed tree as one array and compute the links from positions
Lens: algorithms · Source: yyjson
Principle: If the source nodes are contiguous and the copy keeps their order, every distance between nodes stays the same. Allocate the whole block, copy the nodes in one linear pass and derive the pointers from the source offsets.
Why it is faster: There is one allocation instead of one per node, and no recursion. Source and destination are both walked linearly. No map from old to new nodes is needed.
Applies elsewhere: Web / backend: Turn a cached read-only tree into an editable one for each request. • Native / systems: Deep copy of ASTs or property trees; process snapshots. • Audio / DSP / graphics: Instantiate a scene or preset graph from a packed template. • Embedded: Unpack a menu tree from flash into one RAM block.
Watch out: It works only for packed sources. External data that nodes refer to still needs copying or shared ownership.
Seen in yyjson: e6a8caae2b 2020-10-08 yyjson_val_mut_copy takes all values from the pool with one request. It walks both arrays together and sets each link from the difference between neighbouring source positions.

### yyjson-007 — Delay a copy until something needs it, then share it
Lens: laziness · Source: yyjson
Principle: If an operation copies its argument only for use on a match, make the copy at the first match and reuse it for the later ones. Do not create helper objects that are used just for their content.
Why it is faster: A call without a match allocates nothing. A call with several matches stores one copy instead of many.
Applies elsewhere: Web / backend: Lazy cloning of configuration when one tenant overrides it. • Native / systems: Copy-on-write strings and paths. • Audio / DSP / graphics: Create a private copy of a shared wavetable only when it is edited. • Embedded: Avoids using pool space for operations that change nothing.
Watch out: Sharing requires that the copies are immutable and live equally long, as they do in a pool.
Seen in yyjson: 0d587b411c 2022-09-07 "Optimize the rename key function": the new key text is copied into the pool at the first match and used for all matches, and no value node is created for it.

### yyjson-008 — Delay a destructive write until the byte is no longer needed
Lens: laziness · Source: yyjson
Principle: To end a token in place, a terminator must overwrite the separator, which the parser still has to read. Remember the position and write the terminator when the next token is found.
Why it is faster: It makes zero-copy, terminated tokens possible without saving and restoring bytes. The cost is one pointer and one test for each token.
Applies elsewhere: Web / backend: In-place splitting of header lines in native servers. • Native / systems: Tokenizers that hand C strings to other libraries. • Audio / DSP / graphics: Overwrite a ring-buffer slot only after its last reader has passed. • Embedded: Split command lines in the receive buffer.
Watch out: Until the terminator is written, only the stored length is valid. The last token needs a final write at the end of the input. Measured for this catalogue on a Ryzen 9 7900X: 1.25-1.54x over copies in one second buffer. Where the separator fits in a register, read it first and write the terminator at once: equal or up to 1.12x faster, and nothing has to be remembered.
Seen in yyjson: 804a8b2771 2022-04-09 "Add read number as raw option": the raw number reader keeps a pointer to the end of the previous raw number and stores the terminator when the next one starts.

### yyjson-009 — Derive error details from the position only after a failure
Lens: laziness · Source: yyjson · Also: V8
Principle: During parsing, keep nothing but the current position. When an error occurs, scan the input again to find the line and column, and to tell truncated input from invalid input.
Why it is faster: Successful runs, which are nearly all, do not pay for counting lines or classifying causes in each step. A failure costs one more scan.
Applies elsewhere: Web / backend: Validate quickly, and rerun in a detailed mode only for rejected requests. • Native / systems: Compilers store byte offsets and compute lines when printing. • Audio / DSP / graphics: Log a sample index and convert it to time code when displaying. • Embedded: Store a raw fault code and decode it on the host.
Watch out: The input must still be available and unchanged, which in-place parsing violates. If failures are the common case, the second scan is no longer free. Measured: counting line and column in a loop that handles each byte anyway cost nothing (0.8-1.1x without it). It pays only when the loop can then go by words or vectors. Keep all settings and inputs of the step, so that repeating it with extra output is sure to give the same result.
Seen in yyjson: 8f609cf794 2024-05-08 Adds yyjson_locate_pos, which computes line, column and character index from a byte position on request. • 315a2ef482 2025-01-15 Extends the separate non-inlined function that inspects the end of the input after an error, to decide whether more data could complete it. • Also seen in V8 (v8-048): 1d07dd85da 2026-12-16 The fast WebAssembly compiler no longer writes the table from machine code to source positions. It is made by compiling the function again when a stack trace, debugger or profiler needs it, and a check makes sure that the code has the same size. This saves about 4% of that compiler's time and about 8% of the memory for data about WebAssembly code. It follows an option that is on by default. • 37e5a28add 2022-12-15 At the start of a debugging session all code of a module used to be compiled again for debugging, and developers ran out of memory. Now the code is dropped and compiled for debugging function by function when it is entered. The message expects delays of a few milliseconds. Second landing with three repairs.

### yyjson-010 — Record a property you prove while reading and use it to skip work when writing
Lens: caching · Source: yyjson
Principle: A scan often proves something about the data as a by-product, such as "contains nothing that needs escaping". Keep that as a flag beside the data, so later stages can take a shorter path.
Why it is faster: The flag costs one spare bit and no extra pass. The later stage changes from a table lookup per byte to a block copy.
Applies elsewhere: Web / backend: Mark template fragments as already escaped, or strings as ASCII. • Native / systems: Cache "is sorted" or "is normalised" on arrays and paths. • Audio / DSP / graphics: Flag silent or constant blocks so later effects skip them. • Embedded: Note that a sector is blank while verifying it.
Watch out: Any mutation must clear the flag. The flag holds only for the rules it was proven with, so stricter output options must ignore it.
Seen in yyjson: d203eee634 2023-06-24 "Add YYJSON_SUBTYPE_NOESC, improve string writing speed": the reader marks strings that ended in the first plain scan, and the writer copies them in blocks of 16 and 4 bytes when the default escape rules apply.

### yyjson-014 — Trim trailing zeros by looking up the last digit pair
Lens: lookup-tables · Source: yyjson
Principle: When digits are produced in pairs, a 100-entry table gives the number of trailing zeros of each pair. Move the end of the text back by that amount, instead of testing characters one by one.
Why it is faster: A loop over trailing zeros has a data-dependent exit that mispredicts. One lookup and one subtraction give the answer for a pair, and a zero low group is skipped as a whole.
Applies elsewhere: Web / backend: Shorten decimals in exported reports. • Native / systems: Decimal and rational printing; normalising scaled integers. • Audio / DSP / graphics: Compact display of gain or frequency values. • Embedded: 100 bytes of flash replace a loop with divisions.
Watch out: Handle the case where all digits are zero before. The table is useful only if the pairs are already in registers. Measured for this catalogue on a Ryzen 9 7900X: with the writing of 16 digits in the time it was 1.2-1.8x as fast as the byte loop, but a 16-byte vector compare was up to 2.5x faster than the table and never slower.
Seen in yyjson: be676e01c7 2020-12-13 dec_trailing_zero_table has 100 entries. The significand writer tests whole 4-digit and 8-digit groups for zero and applies the table to the last non-zero group. • e6d49912d4 2024-08-10 The new 16 to 17 digit writer keeps the trimmed fixed-length layout.

### yyjson-016 — Turn options into a choice of table made once, before the loop
Lens: lookup-tables · Source: yyjson
Principle: Put the effect of configuration flags in the data of a lookup table and pick the table pointer at the start. The inner loop is the same for all configurations and never looks at the flags.
Why it is faster: Flag tests in a per-byte loop cost branches and registers even when they predict well. A pointer choice costs one branch per call. Each additional option costs memory, not time.
Applies elsewhere: Web / backend: Encoder policies: HTML attribute or text, strict or loose URL encoding. • Native / systems: Locale or case-folding variants in string comparison. • Audio / DSP / graphics: Choose a waveshaper curve by pointer. • Embedded: Tables in flash selected at configuration time.
Watch out: Tables multiply with each independent option. Only the tables really used should stay hot in cache. Measured for this catalogue on a Ryzen 9 7900X: with 40% special bytes and both options on, it ran at 0.77x to 0.82x of the per-byte flag tests.
Seen in yyjson: e6a8caae2b 2020-10-08 Four 256-byte escape tables cover the two write options, and get_esc_table_with_flag returns the pointer. • 0a73d0add5 2022-04-25 Re-numbers the action codes so that half the code is the number of input bytes, which gives the length check without another table.

### yyjson-017 — Rework two algorithms so that they share one table
Lens: lookup-tables · Source: yyjson
Principle: When reading and writing need similar large constants, choose algorithms or derivations that use the same table, even if one of them needs a small extra computation.
Why it is faster: Large tables cost binary size and cache misses. One shared table is more likely to be warm, and the derived values cost a multiplication or an index calculation.
Applies elsewhere: Web / backend: One Unicode property table for validation, folding and width. • Native / systems: One set of twiddle or prime tables for several transforms. • Audio / DSP / graphics: A quarter-wave sine table for sine and cosine at all sizes. • Embedded: Flash is saved directly.
Watch out: Sharing couples both algorithms: changing range or precision for one affects the other. Test both after each change.
Seen in yyjson: be676e01c7 2020-12-13 The new float writer uses the 128-bit table of the reader. It drops two tables for powers of five (4.5 KB and 5.7 KB) and most of a 2.4 KB table of doubles; the shared table has 10.4 KB.

### yyjson-019 — Skip overflow checks for as many steps as can never overflow
Lens: branching-fast-paths · Source: yyjson · Also: Apache Arrow, Go
Principle: Work out how many digits (or items) always fit the accumulator. Run that many steps without any overflow test and use the exact test only for the step that can overflow.
Why it is faster: The per-step test needs a division or a wide multiply plus a branch. The bound is known in advance: 19 decimal digits always fit in 64 bits, so only a 20th digit needs care, and few inputs have one.
Applies elsewhere: Web / backend: Parse numeric ids: 15 digits always fit a JavaScript safe integer. • Native / systems: Checksum accumulators: fold only after the number of blocks that cannot overflow, not after each one. • Audio / DSP / graphics: Sum N samples of B bits without saturation while N * 2^B fits the accumulator. • Embedded: Compute how many ADC readings fit in 32 bits and rescale only at that count.
Watch out: Leading zeros break the digit-count bound: either forbid them, as JSON does, or skip them first. Measured for this catalogue on a Ryzen 9 7900X: for numbers of 1 to 9 digits it ran at 0.88x to 1.15x of a comparison at each digit, for longer ones at 1.26x to 1.41x. Branch once on the text length, so that short numbers use a loop without any overflow test.
Seen in yyjson: e6a8caae2b 2020-10-08 The number reader consumes up to 19 digits with no test, and compares with U64_MAX / 10 and U64_MAX % 10 only when the integer has exactly 20 digits; longer ones go to the floating-point path. • 0567befc5e 2022-04-29 Array indexes in JSON Pointer clamp the end of the scan to the safe digit count once, so the loop needs no overflow test. • Also seen in Apache Arrow (arrow-082): 516750216b 2018-09-25 Replaced the conversion through a C++ stream by such code, unrolled for each integer width. The table in the message shows 1388 ns down to 23 ns for signed 8 bits, 2131 to 49 ns for signed 64 bits and 1637 to 33 ns for unsigned 64 bits; most of this comes from leaving the stream. • 27f50c7ad5 2020-09-07 Leaves the unrolled code early when the input is used up. • Also seen in Go (golang-076): 46aa9f5437 2017-06-02 Adds a short loop for numbers of fewer than 19 characters on 64-bit systems and fewer than 10 on 32-bit ones. Rows that use it take 46.24% to 59.22% less time on amd64; numbers of 63 bits do not change.

### yyjson-022 — Sniff the layout from a few bytes and dispatch to a loop tuned for it
Lens: branching-fast-paths · Source: yyjson
Principle: Data often comes in two or three layouts, such as compact and pretty-printed. Look at the first bytes, choose a loop written for that layout, and let every loop still accept all valid input through a slower path.
Why it is faster: Each loop tests the expected separator first, as one multi-byte compare, so branches are predictable and several bytes are consumed at once. A wrong guess costs speed, not correctness.
Applies elsewhere: Web / backend: CSV with or without quotes; choose the reader from the first lines. • Native / systems: Text log parsers that detect CRLF or LF once. • Audio / DSP / graphics: Pick an interleaved or planar mixing loop once per stream. • Embedded: Detect the framing variant at link start and keep one tight handler.
Watch out: Every specialised loop needs the same tests, since they duplicate logic. Fuzz each loop with the other layouts.
Seen in yyjson: e6a8caae2b 2020-10-08 The reader picks read_root_pretty when two whitespace bytes follow the first bracket and read_root_minify otherwise. The pretty loop tests ",\n", ": " and pairs of spaces first and falls back to general whitespace handling. • 585678e11e 2026-10-07 The writer keeps space indentation as the likely branch with 4-byte copies, and handles tabs beside it.

### yyjson-023 — Encode parser state as the place in the code, not as a variable
Lens: branching-fast-paths · Source: yyjson · Also: .NET
Principle: Write each parser state as its own block with direct jumps to the next blocks. Give states that differ only by context, such as "after a value in an array" and "after a value in an object", their own copies.
Why it is faster: A state variable costs a store, a load and an indirect or shared branch per token. With blocks, each jump site has its own prediction history, and the code can use what is already known, for example that a key must follow.
Applies elsewhere: Web / backend: Generated lexers (re2c style) for protocols. • Native / systems: Threaded interpreters and protocol decoders; tail calls work as well as goto. • Audio / DSP / graphics: Envelope generators: one render loop per stage instead of a stage test for each sample. • Embedded: Coroutines written as resumable blocks.
Watch out: Duplicated states need duplicated fixes. In languages without goto use tail calls or nested loops, and check that the compiler does not merge the branches again. If a later test repeats an earlier condition, each branch can continue in its own copy of the code between them.
Seen in yyjson: e6a8caae2b 2020-10-08 The document readers consist of labels such as arr_val_begin, arr_val_end, obj_key_begin, obj_key_end and obj_val_begin, joined by goto. The writer uses val_begin and ctn_end in the same way. • 315a2ef482 2025-01-15 The incremental reader keeps this form and stores a label number only when it must suspend. • Also seen in .NET (dotnet-100): a568dccad5 2021-01-12 Added this to the compiler: when the outcome of a branch is fixed by an earlier branch and both outcomes can reach it, the predecessors jump directly to the right successor.

### yyjson-024 — Keep spare slots at the end so that a group of items needs one capacity check
Lens: branching-fast-paths · Source: yyjson · Also: LuaJIT, V8
Principle: If items are appended in small groups, place the "full" mark a few slots before the real end. After one check at the first item, the rest of the group can be written without checks.
Why it is faster: It removes a compare and branch, and the reload of the limit, for each extra item. The cost is a few unused slots.
Applies elsewhere: Web / backend: Append name and value pairs to a flat array in a native module. • Native / systems: Emitters that write an opcode and its operands; event recorders. • Audio / DSP / graphics: Vertex writers that append a whole quad after one check. • Embedded: Ring buffers that check space once per frame, not once per byte.
Watch out: Document how many slots one check covers. A later change that appends a third item silently breaks the margin.
Seen in yyjson: e6a8caae2b 2020-10-08 val_end is placed two slots before the end of the block, commented "padding for key-value pair reading". The key step runs the check and the value step only increments. • Also seen in LuaJIT (luajit-050): 55b1695971 2009-12-08 The assembler uses "Sparse limit checks using a red zone before the actual limit", with a zone of 64 bytes. • Also seen in V8 (v8-098): 5ecd9a0bf6 2026-07-10 Generated code for patterns checked the stack limit at each start. The limit has a reserve of tens of kilobytes, so patterns with at most 32 registers, 256 bytes, no longer check. The checks inside loops stay. At first for x64 and ARM64; no figures.

### yyjson-027 — Always write the separator and repair the last one at the end
Lens: branching-fast-paths · Source: yyjson
Principle: Write the separator after every element without asking whether another one follows. When the container closes, step back and overwrite the last separator with the closing character.
Why it is faster: The test "is this the first or last element" disappears from the inner loop. The repair happens once per container.
Applies elsewhere: Web / backend: Build CSV rows, SQL value lists or query strings. • Native / systems: Code generators and list printers. • Audio / DSP / graphics: Interleave markers after each block and drop the last one. • Embedded: Works directly in a transmit buffer that has not been sent yet.
Watch out: It needs an output that can be changed. If data is flushed to a stream, keep at least the last separator in the buffer. Measured for this catalogue on a Ryzen 9 7900X: writing one-digit numbers, it tied at 0.97x to 1.01x in a native build and gained 1.05x to 1.20x in a baseline build.
Seen in yyjson: e6a8caae2b 2020-10-08 The writer adds ',' after every value and moves the cursor back at the end of a container. Empty containers have their own path. The indented writer does the same with ",\n".

### yyjson-028 — Derive alternating roles from the parity of a counter
Lens: branching-fast-paths · Source: yyjson
Principle: If items alternate between two roles, such as key and value, the remaining count already tells which one is next. Count all items and use the low bit instead of a second state variable.
Why it is faster: There is no extra variable to save, restore and test, and one loop handles pairs and single items. The role is available as 0 or 1 for a select.
Applies elsewhere: Web / backend: Encode flat key, value, key, value arrays. • Native / systems: Double buffering: buffer index from the low bit of the frame counter. • Audio / DSP / graphics: Interleaved stereo: channel is the sample counter modulo 2. • Embedded: Ping-pong DMA buffers selected by counter parity.
Watch out: The counter must be changed exactly once per item on every path. The rule fails if an item can be skipped. Measured for this catalogue on a Ryzen 9 7900X: it gained at most 1.09x over a toggled flag, and for plain arrays it ran at 0.82x to 0.95x.
Seen in yyjson: e6a8caae2b 2020-10-08 The writer shifts the length by the object flag on entry and computes is_key = ctn_obj & ~ctn_len for each string. The stack entry holds only the count and the object bit.

### yyjson-029 — Detect values that are really simple and send them down the cheap path
Lens: branching-fast-paths · Source: yyjson · Also: V8
Principle: Data in a general type is often of a simple kind, such as whole numbers stored as floating point. Detect that with a few bit operations and convert with the cheap algorithm for that kind.
Why it is faster: The test uses exponent and trailing zero count, which are already decoded. It avoids wide multiplications and table loads for a frequent group of inputs.
Applies elsewhere: Web / backend: Most numbers from script engines are integers held in doubles; test before formatting. • Native / systems: Big-number libraries with a one-word path; Unicode functions with an ASCII path. • Audio / DSP / graphics: Unity gain, or integer delay without interpolation. • Embedded: Skip soft-float routines when the value is an integer.
Watch out: The extra test is pure cost if the simple kind is rare. Keep the output identical to that of the general path.
Seen in yyjson: be676e01c7 2020-12-13 Comes with the rewritten writer as the "fast path for small integer number without fraction". • 6d41604782 2024-08-25 Applies the same test to the single-precision and fixed-precision writers. • Also seen in V8 (v8-105): 4aa97de1af 2018-12-19 The conversion of numbers to text asks whether the number is a 32-bit integer and then prints that. This recovered most of a slowdown in a JSON benchmark that appeared when smaller integers made more values floating point.

### yyjson-030 — Unroll a scan so that each step has its own exit and the position is a constant
Lens: cpu-microopt · Source: yyjson
Principle: Expand a scanning loop into N copies that read at fixed offsets from an unchanged base pointer. Each copy jumps to its own exit, which knows the offset as a constant and adjusts the pointer once.
Why it is faster: The hot path has no counter and no pointer update, only load, test and a branch that is not taken. Loads do not depend on a previous increment, so they overlap. Each exit branch also gets its own prediction history. Code size grows with N.
Applies elsewhere: Web / backend: Find the end of a token in a log or template parser written in a compiled language. • Native / systems: strlen-like scans, varint decoding with one exit per length. • Audio / DSP / graphics: Find the first sample above a threshold, with a constant offset per lane. • Embedded: Useful on cores without SIMD; choose N to fit the instruction cache or prefetch buffer.
Watch out: Reading ahead is safe only because each step runs after the previous one passed and a stop byte is guaranteed. If compilers merge the exits, check the generated code. Measured for this catalogue on a Ryzen 9 7900X: on long input with mixed run lengths up to 100 bytes it ran at 0.88x to 0.99x; an sse2 scan was 1.9x to 6.7x faster for runs above 20 bytes.
Seen in yyjson: e6a8caae2b 2020-10-08 String scanning tests 16 bytes per round with 16 separate stop labels. The integer digits are read by 18 generated steps, and the exit at step i enters the fraction chain at the same step, so digits are never counted. • ba1de898e9 2020-11-15 The comment explains the choice: compilers may not generate the wanted instructions from the plain unrolled loop, so it is written with explicit gotos. • c43d0933c3 2022-02-12 "Performance optimize": the string writer no longer jumps back to its outer entry after each full block, so the block loop simply continues. • 0a73d0add5 2022-04-25 The string writer uses the same 16-step and 4-step blocks, with exits that copy exactly i bytes.

### yyjson-034 — Write all digits in one go, then shift a fixed block to insert the point
Lens: cpu-microopt · Source: yyjson
Principle: To insert something in the middle of a short text, write the text without it at a known place, move a fixed-size block by one position, and store the character. Pre-fill the area with the padding character.
Why it is faster: The digit writer stays simple and works in pairs. The move is a single 16-byte load and store, whatever the position. Pre-filled zeros remove loops for leading and trailing zeros.
Applies elsewhere: Web / backend: Thousands separators in short amounts. • Native / systems: Insert into small sorted arrays held in one vector register. • Audio / DSP / graphics: Time-code strings with separators at fixed places. • Embedded: Use two 8-byte or four 4-byte moves, loaded before storing.
Watch out: Load the whole block before storing, since source and target overlap. The block must cover the longest tail. Measured for this catalogue on a Ryzen 9 7900X: with the digits made from a number, it ran at 0.88-1.01x of a loop byte by byte with the point always after the first digit, and gained 1.37-1.50x with the point anywhere inside and 1.80-1.87x with mixed forms. If the 16 digits already stand in a register, shift the tail out there instead of loading it back from the text: 2.2-2.7x faster with the point among the digits.
Seen in yyjson: e6d49912d4 2024-08-10 The rewritten writer fills 32 bytes with '0', writes 16 or 17 digits at an offset, moves 16 bytes to leave space for the point and stores it. • 6d41604782 2024-08-25 The fixed-precision writer uses the same layout.

### yyjson-040 — Feed big-number arithmetic with the largest chunks a word can hold
Lens: cpu-microopt · Source: yyjson · Also: Apache Arrow
Principle: When decimal digits go into a multi-word integer, collect up to 19 digits in one 64-bit word and do one multiply-add for the group. Skip zero low words, and treat powers of two as shifts.
Why it is faster: The cost of a big-number step grows with its length and not with the size of the factor. One step per 19 digits is 19 times fewer passes than one per digit. A fixed array on the stack avoids allocation.
Applies elsewhere: Web / backend: Parse big integers or decimals in a native module. • Native / systems: Base conversion in cryptographic or numeric libraries. • Audio / DSP / graphics: Exact rational time bases with large numerators. • Embedded: Use 9 digits per 32-bit word.
Watch out: The array bound must cover the longest accepted input after truncation. The last, shorter chunk needs its own power.
Seen in yyjson: e6a8caae2b 2020-10-08 bigint_set_buf collects 19 digits before it multiplies. bigint_mul_u64 skips leading zero words, and bigint_mul_pow2 moves whole words and shifts the rest. • Also seen in Apache Arrow (arrow-084): 175c53d0b1 2020-09-10 Kept groups of 18 digits, which were present before, and did the wide step directly on an array of 64-bit words and no longer with the general 128-bit class. The message reports 263 ns down to 180 ns. • 2825452dfc 2019-06-25 Removed several string copies from the same parser earlier.

### yyjson-041 — Cut off excess precision and keep one sticky digit for what was lost
Lens: cpu-microopt · Source: yyjson · Also: LuaJIT
Principle: A rounding decision depends on a limited number of leading digits plus one fact: whether anything non-zero follows. Cut the input at the limit, and force the last kept digit to be non-zero if the rest is not zero.
Why it is faster: The work is bounded by a constant, whatever the input length. A number with a million digits costs a scan, not a million-digit multiplication.
Applies elsewhere: Web / backend: Bound the cost of hostile numeric input in request bodies. • Native / systems: Software floating point: shift right and OR the lost bits into the lowest bit. • Audio / DSP / graphics: Fixed-point rounding with a sticky bit after a long accumulation. • Embedded: Keeps worst-case time and memory constant.
Watch out: The limit must come from the target format, not from a guess. Removing trailing zeros first is essential, otherwise an exact tie is turned into a round-up. For hexadecimal or binary input, OR the mark into the lowest kept bit.
Seen in yyjson: e6a8caae2b 2020-10-08 The big-integer path removes trailing zeros first, keeps at most F64_MAX_DEC_DIG + 1 digits and sets the last one to be non-zero, commented "for correct rounding". • Also seen in LuaJIT (luajit-076): 4c882fe714 2012-08-25 The scanner limits the number of digits it processes and folds all others into the lowest bit, with the comment "Summarize rounding-effect of excess digits."

### yyjson-042 — Let the compiler run the check when the argument is a constant
Lens: compiler-build · Source: yyjson
Principle: If an inlined helper is often called with literals, detect that the argument is a compile-time constant and run a full check in a form that the compiler can fold. For run-time arguments skip the check and use the general path.
Why it is faster: The check costs no instructions, because only its result stays in the program. Typical calls use fixed keys, so most of them gain the fast flag.
Applies elsewhere: Web / backend: Constant query strings or route patterns validated at build time. • Native / systems: constexpr hashing, format-string checks, constant-size copy selection. • Audio / DSP / graphics: Precompute filter coefficients when cutoff and rate are literals. • Embedded: Pin configuration checks that disappear from the image.
Watch out: If folding fails, the unrolled code ends up in the program at every call. Inspect the output for each compiler and limit the length.
Seen in yyjson: d203eee634 2023-06-24 unsafe_yyjson_is_str_noesc does this for string literals of up to 32 bytes. The comment records that GCC folds the plain loop only up to length 17 at -O3, so the loop is unrolled by macro.

### yyjson-048 — Pack kind and length in one word and test or compare them together
Lens: memory-layout · Source: yyjson · Also: Oxc
Principle: Store type, subtype and length of a variant value in a single machine word, with the type in the low byte and the length above it. Build the word in a register and store it once.
Why it is faster: One load gives everything needed to dispatch. Checking "is a string of length n" is one compare. Values shrink to two words, so more fit a cache line. Keeping the kind in a whole low byte allows a byte load with no shift.
Applies elsewhere: Web / backend: Tagged values in script engines and binary message formats. • Native / systems: Slices with flags, AST nodes, file-system extents. • Audio / DSP / graphics: Event lists: type, channel and timestamp in one 64-bit word, compared or sorted directly. • Embedded: Message headers packed in a 32-bit word that a register can hold.
Watch out: The length limit falls by the tag bits. A combined compare fails once optional flag bits are added to the tag: mask them out, or compare length and kind separately. Give a flag that changes often a whole byte, so that it can be written without reading the word.
Seen in yyjson: e6a8caae2b 2020-10-08 Values are 16 bytes: tag word and payload union. Key lookup compares the complete tag (type and length) before it calls memcmp. • af4d49971c 2020-10-16 Widens the tag area to 8 bits so the type can be read with a byte load, and builds the tag with one combined store instead of a store followed by an OR. • Also seen in Oxc (oxc-055): 80c2a5bb39 2025-05-15 Gives each flag 8 bits. • a711ff4335 2025-05-14 Numbers the kinds so that the default token is all zeros. • cfd1ed33e4 2025-05-13 Stores the token as one 128-bit integer. • 20679d1e1e 2024-01-30 Pads the token from 12 back to 16 bytes, so that a copy is one 16-byte load and store.

### yyjson-050 — Keep the open-node stack inside the nodes by reusing a field that is filled later
Lens: memory-layout · Source: yyjson
Principle: While a node is open, a field such as its final size is still unknown. Store the distance to the parent there, and overwrite it with the real value when the node closes. The nodes then form their own stack.
Why it is faster: No separate stack has to be allocated, bounded or grown, and no recursion is needed. The link shares the cache line of the node. Relative distances stay valid when the array is moved by a reallocation.
Applies elsewhere: Web / backend: Build nested comment or menu structures from flat rows in one pass. • Native / systems: Bytecode generators: chain unresolved jumps through their own operand fields. • Audio / DSP / graphics: Chunked file writers that patch the chunk size on close. • Embedded: Nested structures without heap or call-stack growth.
Watch out: Readers must not see the structure before it is complete, because open nodes hold the wrong value. Store distances, not addresses, if the array can move.
Seen in yyjson: e6a8caae2b 2020-10-08 On open, the reader stores the offset to the parent in the field that later holds the offset to the next value, and saves the element count so far in the tag. Nesting depth has no fixed limit. • 7b57844402 2025-10-08 Because depth is not limited by a stack, an optional limit is added as a compile-time counter only where wanted.

### yyjson-052 — Size the first allocation from the input with a measured ratio
Lens: allocation · Source: yyjson · Also: Skia, Oxc
Principle: The input size predicts the number of output items. Choose a typical ratio for each kind of input, allocate that much plus a small constant, and let geometric growth cover the exceptions.
Why it is faster: A good first guess removes nearly all reallocations and their copies. Growth by half keeps the cost amortised when the guess is low.
Applies elsewhere: Web / backend: Reserve response buffers from row count times average row size. • Native / systems: Token and AST arrays from source length; hash tables from expected keys. • Audio / DSP / graphics: Decoder output from bitrate and duration. • Embedded: Choose static buffer sizes from the measured ratio plus margin.
Watch out: Check the size computation for overflow. Many small documents with a poor ratio waste memory: shrink or cap the estimate. Measured for this catalogue on a Ryzen 9 7900X: at 64 kb of input it gained only 1.05x to 1.21x; at 4 mb with a ratio three times too low, counting first was 1.9x to 2.2x faster. For many lists with a known total, reserve about twice the mean in each; trimming costs much of the gain.
Seen in yyjson: e6a8caae2b 2020-10-08 Reader: input length divided by 6 (compact) or 16 (indented). Writer: 18 or 32 bytes for each value. Growth is by one half. • 6936ec0544 2023-03-23 "Optimize yyjson_mut_write performance": the writer of mutable documents sums the sizes of the pool chunks to estimate the value count, instead of starting with a minimal buffer. • 99a4fe96ca 2026-11-16 Lets a build override the ratios. • 03b048d748 2026-12-19 Guards the multiplication against overflow, after a wrapped size could have led to an undersized buffer. • Also seen in Skia (skia-101): 092dab9822 2014-10-09 Reserves the tile lists of a bounding-box grid from the number of commands and shrinks them when done. The message expects 5-15% less recording time and about 15% fewer bytes at the end, with up to 30% more memory while building. • 18a45b341d 2021-03-29 Reserves one syntax-tree node per 10 source characters before parsing a shader; about 3% on a large shader. The message measured ratios from 8:1 to 12:1. • Also seen in Oxc (oxc-097): a70a3936cb 2026-12-21 Reserves two more bytes for each group of comments, because the output had ended slightly over the reserved size and doubled the buffer just before the end. • 63147e1c0a 2026-12-15 Halves the reservation for source map tokens after measuring 8 to 23 source bytes per token on seven files. For the largest file, the message gives 27.5 MB reserved instead of 55 MB, of which 18 MB are used. • d4608f1bba 2025-09-11 Lowers a fixed start capacity from 256 to 16 entries because the list now grows as needed. • 1bfc4595c5 2025-02-25 Estimates the length of the JSON output from the length of the source, with a table of measured ratios in the code.

### yyjson-053 — Let output grow up and the work stack grow down in one buffer
Lens: allocation · Source: yyjson · Also: LuaJIT
Principle: Put two growing regions at opposite ends of one block: data from the start, a stack from the end. The block is full only when they meet, so one comparison protects both.
Why it is faster: One allocation serves two purposes, and neither needs its own limit. Free space is shared, so no split has to be guessed.
Applies elsewhere: Web / backend: Page formats with a slot directory at one end and rows at the other. • Native / systems: Arena allocators with permanent data from one side and temporary data from the other. • Audio / DSP / graphics: Per-frame arena shared by vertex and scratch data. • Embedded: The classic heap and stack layout; useful for protocol buffers in a small static block.
Watch out: Moves can overlap, so use an overlap-safe copy. The stack side needs its own alignment. Freed stack space must not be read after output has passed it. It also suits machine code and its constants, which then stay within short addressing range.
Seen in yyjson: e6a8caae2b 2020-10-08 The writer keeps the output cursor and the stack of open containers in one buffer. On growth the stack part is moved to the new end. Each stack entry packs the remaining count and an "is object" bit in one word. • 1d3f49c212 2026-06-16 Tells the compiler that the stack pointer never lies past the end, so the size difference is known to be non-negative. • b01620fc18 2026-11-16 Aligns the end of a caller-supplied buffer down, since the stack entries start there. • Also seen in LuaJIT (luajit-114): 55b1695971 2009-12-08 The intermediate code buffer holds constants that grow downward and instructions that grow upward from a common base index, and can shift its content when one side runs out.

### yyjson-055 — Take a parent and its known children with one allocation
Lens: allocation · Source: yyjson
Principle: When the number of parts is known before building, request one run of slots for all of them and link them by position. Request only what the caller has not already provided.
Why it is faster: One capacity check and one failure path cover the whole group, and traversal later walks adjacent memory. Links are computed from the index.
Applies elsewhere: Web / backend: Insert parent and child rows in one batch. • Native / systems: Create a tree node with inline child array. • Audio / DSP / graphics: Allocate all partials of a voice together. • Embedded: One static record that holds a message and its fields.
Watch out: Parts of a group cannot be freed one by one. Helpers shared by several callers tend to over-allocate, so check each use.
Seen in yyjson: e6a8caae2b 2020-10-08 yyjson_mut_arr_with_func builds an array from a C array with 1 + count slots. Helpers that add a key with a new value take both slots together. • 9033f7931b 2026-12-21 yyjson_mut_obj_add_val asked for two slots although the caller already supplied the value; it now takes only the key slot.

### yyjson-057 — Derive the worst-case memory from the input size and reuse one caller buffer
Lens: allocation · Source: yyjson
Principle: If the number of objects is bounded by the input length, publish the formula. A caller can then allocate once for the largest input and run every job in that buffer.
Why it is faster: No system allocation happens during work, memory stays warm in cache, and failure is known in advance. A simple pool allocator inside the buffer is enough.
Applies elsewhere: Web / backend: One parse arena for each worker thread. • Native / systems: Codecs with a "maximum compressed size" function. • Audio / DSP / graphics: Ask for the scratch size at prepare time, never allocate in the audio callback. • Embedded: Proves at build time that a static buffer is sufficient.
Watch out: The formula must follow every change to growth factor or value size. Broken input can need more than valid input, so take the bound over all input. Check for overflow in the formula.
Seen in yyjson: e6a8caae2b 2020-10-08 yyjson_read_max_memory_usage returns length * 12, plus the length when the input is copied, plus 256, with the derivation in a comment. The example shows several documents read with one buffer and "no more alloc() or realloc() call during reading". • 0eada75ee2 2025-09-08 Adds writers that work in a caller-supplied buffer without any allocation.

### yyjson-059 — Keep freed blocks sorted by size and enlarge the largest if none fits
Lens: allocation · Source: yyjson
Principle: For a loop of similar jobs, do not return freed blocks to the system. Reuse the smallest one that fits. If all are too small, enlarge the largest instead of adding a new one.
Why it is faster: After a few rounds the set of blocks fits the workload, and no further system calls occur. Memory stays bounded by the largest job, not by its history. Rounding sizes to 4 KB increases reuse.
Applies elsewhere: Web / backend: Buffer reuse for each connection or worker. • Native / systems: Scratch memory for codecs, query operators. • Audio / DSP / graphics: Render-target or convolution buffers of varying size. • Embedded: Suits systems where the heap fragments easily.
Watch out: Lists are searched linearly, so this suits a handful of blocks. Enlarging can copy old content that nobody needs. Release everything when load falls, and do not share it between threads.
Seen in yyjson: fd4b51a1e4 2023-08-13 "Add dynamic allocator API": yyjson_alc_dyn_new keeps a sorted free list and a used list, with a minimum chunk size of 0x1000 bytes.
Where it doesn't help: for sizes that change from run to run, if time counts: use `varnish-071` (Bucket free extents by size and coalesce neighbours); places cut from blocks of 16 MB ran 1.69-5.95x faster, with about the same memory at the most

### yyjson-060 — Tell the allocator the size the caller already knows
Lens: allocation · Source: yyjson
Principle: The owner of a buffer knows its current size. Pass it with resize requests, so that an allocator does not have to store or look it up.
Why it is faster: Custom allocators can work without a size header, save memory for each block and avoid touching the block's metadata cache line. A copy fallback knows how many bytes to move.
Applies elsewhere: Web / backend: Native plug-in interfaces that let the host supply memory. • Native / systems: Sized deallocation in C++ works on the same idea. • Audio / DSP / graphics: Host-provided allocators for plug-ins. • Embedded: Header-free blocks save RAM when there are many small ones.
Watch out: Passing a wrong size is a silent memory error, so check it in debug builds. Adding the parameter later breaks existing implementations.
Seen in yyjson: 31db654f24 2023-01-15 Adds the old_size parameter to the realloc callback, and all growing buffers in the reader and writer pass the capacity they track.

### yyjson-061 — Save parser state only at token boundaries and plant a stop byte at the end of the data
Lens: io · Source: yyjson
Principle: To parse input that arrives in pieces, record a resume point after each finished token. Put a temporary stop byte after the available data, run the normal parser, and when it stops there, restore the byte and return. The next call jumps to the recorded label.
Why it is faster: The inner loops stay as they are and need no "more data?" test. Only the unfinished token is read again, and long strings can store their own position.
Applies elsewhere: Web / backend: Parse large uploads in slices to keep an event loop responsive. • Native / systems: Protocol parsers on non-blocking sockets. • Audio / DSP / graphics: Decode a stream in time slices between audio callbacks. • Embedded: Process a message during idle time in bounded steps.
Watch out: The buffer must keep its address and content between calls. A number or literal cut at the end can look complete, so accept it only when a following byte is known. Measured for this catalogue on a Ryzen 9 7900X: with 100 kb strings arriving in 1460-byte pieces, resuming inside the token was 18x to 35x faster, because each call rescanned the unfinished string.
Seen in yyjson: 315a2ef482 2025-01-15 "Incremental parsing": save_incr_state records label, position, current value and container at resumable places. The string reader keeps two pointers so that it can continue inside a string. • 9a44f67da1 2026-12-20 Limits the extra end-of-data checks in the UTF-8 loop to the resumable variant.

### yyjson-063 — Validate a multi-byte sequence with one word load, a mask and a pattern
Lens: compression · Source: yyjson
Principle: Load the whole candidate sequence as one integer. Compare all its fixed bits at once with a mask and an expected pattern, then test the few bits that rule out forbidden ranges.
Why it is faster: Checking byte by byte costs a load and a branch for each byte. One load, one AND and one compare settle all marker bits, and a second AND settles the overlong and reserved ranges.
Applies elsewhere: Web / backend: UTF-8 checks in gateways and string libraries. • Native / systems: Match fixed header fields: magic, version and reserved bits in one masked compare. • Audio / DSP / graphics: Detect MPEG frame sync together with the forbidden field values. • Embedded: Validate protocol frame headers with one 32-bit load.
Watch out: The load can read past a short sequence, so padding is needed. Write the constants for the byte order of the target, or for a byte-order-neutral load. Measured for this catalogue on a Ryzen 9 7900X: on ascii, latin and mixed text it ran at 0.86x to 1.05x of byte tests; from 4 kb, vector nibble-table validation was 2.2x to 27x faster.
Seen in yyjson: e6a8caae2b 2020-10-08 The import classifies 2, 3 and 4-byte UTF-8 sequences with a 4-byte mask and pattern, with constants chosen per byte order so nothing is swapped at run time. • ba1de898e9 2020-11-15 "strict UTF-8 validation" adds the required and forbidden bit tests for overlong forms, surrogates and values above U+10FFFF, documented with a bit diagram. • 0a73d0add5 2022-04-25 The writer validates with the same masks before copying.
