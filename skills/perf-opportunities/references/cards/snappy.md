# Snappy — technique cards (22)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### snappy-NNN " snappy.md

### snappy-006 — Extend a match backwards into bytes that were skipped
Lens: algorithms · Source: Snappy
Principle: A search that skips positions, or that hashes only a few places, often finds a match after its real start. Compare the bytes in front of both positions and move the start back while they are equal.
Why it is faster: The bytes gained this way would be written as unmatched data. The comparison ends at the first difference and runs only after a hit, so it is cheap. It allows a coarse and fast search without losing all of the density.
Applies elsewhere: Web / backend: Grow a changed range in a text diff in both directions from an anchor line. • Native / systems: Extend a sequence alignment from a seed on both sides. • Audio / DSP / graphics: Refine the start of a sound event after a coarse detection. • Embedded: Grow a matched delta-update block backwards before it is encoded.
Watch out: The limit has to be the first byte that is still unwritten, or data would be produced twice. Moving back also changes the positions that should be entered into the index. Measured for this catalogue on a Ryzen 9 7900X: text became 1.05x smaller, all other data stayed equal; compressing ran at 0.91-1.02x
Seen in Snappy: 766d24c95e 2024-04-04 Level 2 moves the start of a match back while the previous bytes agree, but not past the start of the block or past the first byte that has not been emitted. The header marks the level as experimental.

### snappy-007 — Split a long run so that the remainder keeps the cheap form
Lens: algorithms · Source: Snappy
Principle: If a format limits the length of an item and also has a minimum, plan the split. Take full pieces while enough remains, and make the one before the last a little shorter when the rest would fall under the minimum.
Why it is faster: The rest never needs a special encoding or a different path. A slightly shorter piece costs nothing, while a tiny remainder would have to be written in a more expensive form. The rule needs only two comparisons.
Applies elsewhere: Web / backend: Avoid a last page with a single row by moving a few rows from the page before. • Native / systems: Split work so that no thread gets a tiny remainder. • Audio / DSP / graphics: Choose block lengths so that the last block still fills a transform. • Embedded: Split a long transfer so that the last DMA request respects the minimum burst.
Watch out: The rule holds only from the minimum length up. Recompute the constants when limits change, and test all lengths around the limit. Measured for this catalogue on a Ryzen 9 7900X: it saves 1.04x for 65 to 80 bytes and nothing beyond; encoding ran at 0.51-0.98x
Seen in Snappy: 28a6440239 2011-03-18 Long copies are cut into pieces of 64 while at least 68 bytes remain, then one piece of 60 if more than 64 remain. The comment says that at least four bytes are kept in reserve.

### snappy-009 — Copy from a larger multiple of the period
Lens: algorithms · Source: Snappy
Principle: In data that repeats with a period, any multiple of the period is a valid copy distance. Once the first block is written, choose a multiple that is at least a block, and copy whole blocks from there.
Why it is faster: Source and target of a block no longer overlap, so an ordinary copy is correct. The distance comes from a small table with one entry per period, and no loop over the pattern is needed.
Applies elsewhere: Web / backend: Extend a repeated text block by copying from a multiple of its length. • Native / systems: Clear memory to a struct pattern with the normal copy function. • Audio / DSP / graphics: Extend a periodic waveform with copies of whole cycles. • Embedded: Use DMA for a repeated pattern, with a source that is far enough away.
Watch out: The second block already reaches back to a point in front of the first one, so at least one period must exist there. The distance must not exceed the data that has the period. Measured for this catalogue on a Ryzen 9 7900X: a pattern in a register, spread by a byte shuffle (lz4-046), was 1.4-11x as fast from 40 bytes on; use this without such an instruction
Seen in Snappy: a9730ed505 2020-12-14 The version without shuffle instructions writes the first 16 bytes one by one and then copies blocks from a distance of (16 / i + 1) * i for a pattern of i bytes, taken from a table.

### snappy-011 — Validate data by decoding into an output that only counts
Lens: laziness · Source: Snappy
Principle: To learn whether encoded data is valid, run the normal decoder with an output that stores nothing. It keeps only the size produced so far and applies the same checks.
Why it is faster: No output is allocated or written, and the bytes of unmatched stretches are skipped without being read. Validator and decoder cannot disagree, because they share the parsing code.
Applies elsewhere: Web / backend: Check an uploaded archive before storage without unpacking it. • Native / systems: Compute the size of a serialized message with a counting writer. • Audio / DSP / graphics: Parse a stream for its duration without decoding samples. • Embedded: Check a firmware image before the flash is erased.
Watch out: It proves only that the structure is valid. Wrong content needs a checksum. If the caller decodes right afterwards, checking during the decode is cheaper than two passes.
Seen in Snappy: 28a6440239 2011-03-18 The first import has a writer that only counts. The public header says that validation is usually at least a factor of four faster than decompression. • 3b571656fa 2020-12-14 The validator goes through the new fast loop too. It uses integer positions in place of pointers, and its copy functions do nothing.

### snappy-012 — Prefetch both streams once a run has proved to be long
Lens: caching · Source: Snappy
Principle: A comparison or a copy between two places usually ends early. Issue prefetches only after the first block has matched, when further data is likely to be needed, and issue them for both places.
Why it is faster: Short runs, the common case, pay nothing. For long runs the next cache lines start to arrive while the current words are compared. The older place matters most, since it can lie far back and out of the first-level cache.
Applies elsewhere: Web / backend: Read ahead in a table only after several sequential requests. • Native / systems: Prefetch the next node of a list when the first comparison did not settle the search. • Audio / DSP / graphics: Prefetch the reference block after the first rows of a block match agree. • Embedded: Start the next flash read early once a transfer proves to be sequential.
Watch out: Hardware prefetchers often cover sequential reads already, so measure. The distance depends on the machine and on the work per line. A prefetch still takes a load slot. Measured for this catalogue on a Ryzen 9 7900X: no gain: 0.97-1.05x with data in cache and 0.95-1.07x with 64 MB, as the mean of several places of the code
Seen in Snappy: 37f375ddeb 2023-01-12 The decompression loop prefetches its input 128 bytes ahead, once for every two tags. In both commits the message gives no numbers. • 92f18e66fd 2023-03-29 The match length function prefetches 64 bytes ahead in both ranges, after the first eight bytes have been compared. • cfc573e08f 2023-04-11 Defines the prefetch macros that the header needed.

### snappy-014 — Take the simple case out of the lookup table
Lens: lookup-tables · Source: Snappy
Principle: If one kind of item can be decoded by a single shift, test for it first and compute it. Use the table only for kinds that need it.
Why it is faster: A table lookup takes several cycles even from the first-level cache, a shift takes one. The branch on the kind existed anyway, so moving the lookup behind it removes work and adds none.
Applies elsewhere: Web / backend: Compute the size of fixed-width columns and look up only the others. • Native / systems: Handle ASCII bytes by a comparison before a Unicode table. • Audio / DSP / graphics: Compute gains for whole decibel steps with shifts and look up the rest. • Embedded: Handle single-word instructions of an emulator before the length table.
Watch out: It helps if the branch exists already or predicts well. A new unpredictable branch costs more than the lookup saves. Measure on several inputs, since gains and losses are small. Measured for this catalogue on a Ryzen 9 7900X: with the branch already there it gave only 0.96-1.09x over one table for all kinds
Seen in Snappy: 197f3ee9f9 2011-06-03 Literal lengths are computed by a shift and no longer read from the table, which then serves only copies. The message says some tests gain up to 10%, with 1-4% more typical. Its table also shows losses, for example 1.2% for jpg and 2.9% to 4.1% in some validation rows.

### snappy-019 — Return what the exit path already knows
Lens: branching-fast-paths · Source: Snappy
Principle: A function often leaves through different exits for different kinds of results. If the caller branches on the same distinction right after, return a flag that is a constant in each exit.
Why it is faster: After inlining, the compiler can join each exit directly with the code for its case. The second test then costs nothing, and the code for the short case is laid out next to the place that finds it.
Applies elsewhere: Web / backend: Let a parser return the kind of number it saw, so the caller need not inspect the text again. • Native / systems: Return found or inserted together with the slot of a hash table. • Audio / DSP / graphics: Return from a decoder whether a block was all zero and skip its transform. • Embedded: Return the reason with the value when a receive loop ends.
Watch out: The gain depends on inlining. Without it, a pair may be returned through memory. The flag and the value must never disagree, so assert that in debug builds. Measured for this catalogue on a Ryzen 9 7900X: it gave 0.97-1.12x in a whole compressor
Seen in Snappy: 38a5ec5fca 2017-01-26 The match length function returns a pair with the length and whether it is less than 8. The message explains that a difference is likely within the first eight bytes compared, that the total length is then less than 12, and that the two-byte form of a copy needs that. Together with other changes to emitting copies, the geometric mean of the compression benchmarks went from 47,290 ns to 45,741 ns. • eb47f79631 2019-01-04 The caller now branches on the flag into two separately compiled versions of the function that emits the copy.

### snappy-020 — Build both short encodings from one word and select the difference
Lens: branching-fast-paths · Source: Snappy
Principle: If two formats of an item share most of their fields, compute the common word first. Then add one of two constants or small terms, and advance by one of two lengths. Both choices become conditional moves.
Why it is faster: Whether a value fits the shorter format is close to random in real data, so a branch on it is often mispredicted. When the program is limited by a long chain of dependent loads anyway, the additional arithmetic is nearly free.
Applies elsewhere: Web / backend: Write one-byte and two-byte varints with one store and a selected length. • Native / systems: Encode near and far jumps in a code generator with one word. • Audio / DSP / graphics: Choose between two symbol formats in an audio packer by selection. • Embedded: Use conditional instructions on cores that have them.
Watch out: It writes more bytes than needed, so it needs room. Check that the compiler really keeps the selection. If one form is much more common, the branch is cheaper. Measured for this catalogue on a Ryzen 9 7900X: a branch was faster when the formats follow a pattern or the choice feeds the next item: 0.61-0.93x
Seen in Snappy: 0faf56378e 2020-04-11 Copies of 4 to 11 bytes are emitted without a branch on the offset. The comment says this branch had the highest share of mispredictions in the benchmarks. The message reports that mispredictions fall from 15% to 11% for txt1 and from 5.6% to 4% for pb.

### snappy-027 — Skip the fast path where the context already rules it out
Lens: branching-fast-paths · Source: Snappy
Principle: A fast path has an entry fee: the checks that decide whether it applies. In code that is reached only when these checks will probably fail, call the general version directly.
Why it is faster: The checks are cheap only in relation to the work they save. On a path that has just found the data to be large or the buffer nearly empty, they almost never pay. Simpler code there also helps the compiler.
Applies elsewhere: Web / backend: Skip the cache lookup for requests marked as uncached. • Native / systems: Call the general allocator directly for sizes over the small limit. • Audio / DSP / graphics: Go directly to the resampler when the rates are known to differ. • Embedded: Skip the wait-free attempt when the queue was just found full.
Watch out: The assumption about the context can become false after later changes, so note it in a comment. If the fast path would succeed in a relevant share of cases, keep the attempt. Measured for this catalogue on a Ryzen 9 7900X: no gain for runs split over two pieces of input, 0.98-1.02x
Seen in Snappy: f540673740 2011-06-03 In the branch that has found less input than the literal needs, the general append is called without trying the fast one. The message reports a win on Core 2, Core i7 and Opteron for typical cases. The rows of flat decompression on the Core i7 gain 0.7% to 5.7%.

### snappy-028 — Run two rounds for each check of the limits
Lens: branching-fast-paths · Source: Snappy
Principle: If each round moves the cursors by at most a known amount, reserve that amount twice and test the limits only after two rounds. A general loop finishes the rest.
Why it is faster: Half of the comparisons and jumps for the limits disappear. Two copies of the body also let the compiler alternate registers, so that values need not be moved at the end of each round.
Applies elsewhere: Web / backend: Parse two fields for each check of the remaining input. • Native / systems: Unroll a merge by two when both runs have at least two items. • Audio / DSP / graphics: Process two short frames for each check of a ring buffer. • Embedded: Feed two words for each poll when the FIFO is half empty.
Watch out: The margin grows with the number of rounds, so short inputs spend more time in the slow loop. A larger body can overflow the micro-op cache. More than two rounds often gives nothing further. Measured for this catalogue on a Ryzen 9 7900X: 64 KB blocks gave 0.94-1.1x, blocks of 1,000 bytes 0.82-1.02x, as the larger margin leaves more to the slow loop
Seen in Snappy: 3b571656fa 2020-12-14 The body of the fast loop runs twice for each check of the input and output limits, with doubled margins. The message says this removes loop checks and also register moves that the compiler had to insert.

### snappy-030 — Write a loop with few possible rounds as separate conditions
Lens: branching-fast-paths · Source: Snappy
Principle: If a loop runs at least once and at most four times, write the first round without a test and each further round behind its own condition on the length.
Why it is faster: A loop has one branch for all rounds, so neither the predictor nor a profile-guided compiler can treat them differently. Separate conditions each have their own probability. The common short case becomes a straight line.
Applies elsewhere: Web / backend: Write a retry with at most three attempts as nested conditions. • Native / systems: Handle one to four key columns with separate code. • Audio / DSP / graphics: Unroll short filter loops with a test after each group of taps. • Embedded: Write a bounded wait as a few explicit polls.
Watch out: The gain depends on profile data or a skewed distribution. The upper limit must be guaranteed by the format. For many possible rounds a loop is smaller and better. Measured for this catalogue on a Ryzen 9 7900X: for 1 to 32 bytes it ran at 0.60x of the loop, for 1 to 16 bytes 3.36-3.62x as fast; 32 bytes always and 32 more rarely (redis-127) was 1.38-4.48x as fast as the conditions
Seen in Snappy: b5477a8457 2020-01-14 The copy loop with one to four rounds becomes four steps with separate conditions, so that profile-guided optimization sees the probability of each. The message reports 15% for protobuf and 9% for html on Skylake and about 2% for the rest, and on Haswell 23%, 16% and about 3%. • a9730ed505 2020-12-14 Uses the same shape for short patterns.

### snappy-033 — Give the first tries of an adaptive loop their own plain loop
Lens: cpu-microopt · Source: Snappy
Principle: A loop whose step adapts often starts with a phase in which the step is constant. Run that phase as a separate loop with a fixed count and fixed steps, and enter the adaptive loop with the state it would have had.
Why it is faster: In the adaptive form each position depends on a computed step, which puts the bookkeeping into the chain of every probe. With constant steps the positions are known ahead, so probes overlap and several can share one load. The extra code is worth it because most searches end within the first tries.
Applies elsewhere: Web / backend: Try the first few retries at once and compute backoff delays only after them. • Native / systems: Probe the first cache line of a hash bucket in a fixed loop before the general probe sequence. • Audio / DSP / graphics: Handle the first taps of a filter in a fixed block when most kernels are short. • Embedded: Poll a flag a fixed number of times before the loop with growing waits starts.
Watch out: The second loop has to take over the exact state, or results shift. A fixed prefix needs its own test for enough remaining input. If hits normally come late, the prefix only adds code. Measured for this catalogue on a Ryzen 9 7900X: it gave 0.99-1.13x where matches come soon, else about 1.0x
Seen in Snappy: 0c7ed08a25 2020-04-11 The first 16 positions of the match search become a 4 by 4 loop with step 1, and the adaptive loop starts after them with its counter raised by 16. The message gives about 19% on the protobuf benchmark for this together with shifting a 64-bit word where the loop had reloaded, and says results vary with how compressible the data is.

### snappy-035 — Take the next bytes from words that are already loaded
Lens: cpu-microopt · Source: Snappy
Principle: If a computed length tells where the next read starts, that read waits for the length. When the length is small and bounded, load words that cover all possible places beforehand and select from them with a shift.
Why it is faster: A load at the new position adds its full latency to a chain that repeats for every item. The early loads depend only on the old position, so they run in parallel with the computation of the length. Only a select and a shift remain in the chain.
Applies elsewhere: Web / backend: Pick the next token from a loaded 16-byte block after its length is known. • Native / systems: Follow a tag stream through a register and refill it on the side. • Audio / DSP / graphics: Take the next variable-length code from a preloaded bit window. • Embedded: Avoid it on simple in-order cores, where the additional load costs more than it saves.
Watch out: It reads past the needed bytes, so it needs a margin at the end. Compilers may turn the select back into a branch, so check the generated code. If the length is well predicted, a branch can be the better choice. Measured for this catalogue on a Ryzen 9 7900X: in a whole compressor it gave 0.91-1.10x; it paid for short matches directly behind each other, and a pinned select was no steady gain over one left to the compiler
Seen in Snappy: 0faf56378e 2020-04-11 The match length function also returns the eight bytes after the match. On x86-64 it shifts them out of two loaded words with a double-width shift. The message says this shaves a few cycles off the dependency chain. • d674348a0c 2020-04-11 Uses a conditional move and a plain variable shift, which yields five valid bytes. The message gives the double-width shift a latency of 4 cycles and the plain one 1 cycle. It also keeps the fifth byte for the first probe of the next search. The commit title says 5-10%, and the jpg rows show no significant change. • 6a2b78a379 2022-05-09 Writes the select for ARM so that conditional select instructions are used, for 5-10% in compression according to the title.

### snappy-039 — Shift the next tag out of the word that was just loaded
Lens: cpu-microopt · Source: Snappy
Principle: When an item is short, the word loaded for its payload already contains the first byte of the next item. Shift the word by the payload size and use its low byte, instead of loading again at the new position.
Why it is faster: The speed of a decoding loop is limited by the chain that leads from one position to the next. Taking the tag from the register removes a load of about five cycles from that chain. The loads of the payload then run beside the chain.
Applies elsewhere: Web / backend: Parse packed varint lists through a 64-bit window. • Native / systems: Decode variable-length instructions from a preloaded word. • Audio / DSP / graphics: Read variable-length codes from a bit reservoir that is refilled on the side. • Embedded: Read register-sized chunks from slow memory and take several fields from each.
Watch out: The word must contain the next tag for every allowed size. The end of the input needs slack or a separate loop. The snippet assumes little-endian loads. Measured for this catalogue on a Ryzen 9 7900X: where literals and copies mix, a table or select without branches was faster: 0.55-0.8x of that
Seen in Snappy: 3c77e01459 2020-04-11 After a copy, the next tag comes from the 32-bit word that was loaded for the offset, shifted by its size. Message and comment say that this shortens the chain of the input pointer from 7 to 4 cycles.

### snappy-040 — Branch off the rare format so that the usual step is trivial
Lens: cpu-microopt · Source: Snappy
Principle: If one rare format breaks a simple rule for the item size, test for it with a predictable branch. For all others, the size follows from the tag by plain arithmetic.
Why it is faster: A branch-free solution for all formats puts a table lookup into the chain that leads to the next item. A well-predicted branch is no part of that chain, because the processor continues on the guess. So the branch is faster here than the code without it.
Applies elsewhere: Web / backend: Assume the common record version and branch away for the old one. • Native / systems: Test for escape bytes and treat all other bytes as one unit. • Audio / DSP / graphics: Assume mono or stereo frames and branch off for unusual channel counts. • Embedded: Handle extended addresses in a separate path of a bus decoder.
Watch out: It needs a format that really is rare in all relevant inputs. An attacker can choose data that makes the branch unpredictable. Check with counters that mispredictions stay low. Measured for this catalogue on a Ryzen 9 7900X: where literals and copies mix it ran at 0.51-0.83x of a table of sizes, which needs no branch
Seen in Snappy: 9eabb7baba 2020-04-11 The commit title says it cuts a load from the critical dependency chain by speculating that copies with a 4-byte offset do not occur. The comment compares a chain of 12 cycles through the table with one of 7 cycles.

### snappy-041 — Do each copy one item later, when its address is ready
Lens: cpu-microopt · Source: Snappy
Principle: If the result of a copy is not needed by the control flow, remember source and length and carry the copy out right before the next one. The order of writes stays the same.
Why it is faster: Source and length have just been computed when the copy would start, so it would wait for them. One item later both are ready, and the copy starts without delay. The loop only carries two more values in registers.
Applies elsewhere: Web / backend: Queue one write and submit it when the next one is known. • Native / systems: Delay the store of an interpreter result until the next instruction is decoded. • Audio / DSP / graphics: Write the previous vector while the next one is computed. • Embedded: Start the next DMA descriptor while the current values are prepared.
Watch out: Any code that writes directly or reads the output must first carry out the pending copy, and so must every exit. The margin at the end also has to count the pending length. The gain is small, so measure. Measured for this catalogue on a Ryzen 9 7900X: only a native build with a selected source gained, 1.04-1.1x; base 0.96-1.01x, plain runs 0.98-1.01x, a full decoder 0.73-1.01x
Seen in Snappy: 7b82423c59 2023-03-07 The loop saves source and length of a copy, and performs it when it reaches the place of the next one. The message explains that this gives the calculations time to finish, and reports 1.84% on Cascade Lake and 0.97% on Milan.

### snappy-047 — Combine disjoint bit fields with addition
Lens: cpu-microopt · Source: Snappy
Principle: If fields do not overlap, OR and addition give the same value. Addition lets the compiler merge the constants of several fields and use address arithmetic.
Why it is faster: Constants in `(len - 1) * 4 + tag` fold into one, which an OR forbids unless the compiler can prove that the bits do not meet. On x86 one LEA instruction can shift, add and add a constant.
Applies elsewhere: Web / backend: Build cache keys or packed ids from disjoint fields by addition. • Native / systems: Compute tagged pointers with an added tag when the low bits are known to be zero. • Audio / DSP / graphics: Pack color channels by addition when each is already limited to its range. • Embedded: Merge register field constants by addition so that they fold.
Watch out: If a field exceeds its width, addition carries into the next field and damages it, where OR would damage only bits. Assert the ranges. Current compilers may already do this. Measured for this catalogue on a Ryzen 9 7900X: it gained only for a tag whose kind has no known range, 1.01-1.21x; otherwise the compiler does it, 0.95-1.03x
Seen in Snappy: 698af469b4 2013-01-04 Three ORs in the emission of copies become additions. The message explains the LEA instruction and the folding of the tag constants with the shifted negative constants, and reports 0.5-1.0% on the compression benchmarks on three CPUs.

### snappy-055 — Load a whole block before storing any of it
Lens: compiler-build · Source: Snappy · Also: .NET
Principle: If source and target may overlap, read the block into a local value and then write it. With a fixed size this has a defined meaning, and it compiles to a load and a store.
Why it is faster: A plain copy function forbids overlap, and the version that allows it chooses a direction at run time. The local block costs nothing, since the compiler keeps it in a register. The fast path becomes legal without losing speed.
Applies elsewhere: Web / backend: Shift a small window in a buffer by a few bytes. • Native / systems: Move an element inside a node with a fixed-size load and store. • Audio / DSP / graphics: Copy a delay line onto itself, vector by vector. • Embedded: Swap or shift small register images through a local value.
Watch out: It equals a move, not a byte-by-byte forward copy, so repeated patterns need another method. For large blocks the local copy no longer fits in registers.
Seen in Snappy: 3c706d2230 2017-03-08 The 8-byte and 16-byte copies go through a local array, because the direct form is undefined when the ranges overlap. The message says there is no difference to plain unaligned loads and stores. • 597fa795de 2017-03-08 Removes the older copy helper in favour of this one. • Also seen in .NET (dotnet-170): 59a17b1ecb 2023-03-21 A memory move with a small constant length becomes a sequence of vector loads into registers followed by vector stores. The comment in the code shows 120 bytes with four 32-byte registers, the last one at an overlapping offset.

### snappy-059 — Decide the usual case first and give its loop a single exit test
Lens: compiler-build · Source: Snappy
Principle: If a loop tests both the end of the work and the end of the buffer, check before the loop which one comes first. The usual case gets a loop with one condition, the rare case its own loop. Stop the compiler from unrolling loops that run a few rounds.
Why it is faster: A loop with one predicate is easy to lay out well, while two exits invite transformations that hurt. Unrolling helps long loops, but for one to four rounds it only adds code and branches.
Applies elsewhere: Web / backend: Split a parser loop into one for the middle of a buffer and one for its end. • Native / systems: Hoist a check that cannot change out of a loop. • Audio / DSP / graphics: Use one loop for full blocks and another for the last frame. • Embedded: Turn unrolling off for cold loops to save flash.
Watch out: Such tuning is tied to one compiler version, so keep the benchmark that justified it. More loops mean more code to test. Do not write pragmas without a measurement. Measured for this catalogue on a Ryzen 9 7900X: put the test behind the copy: 1.04-1.45x for 1 to 64 bytes; with the test in front 0.76-1.25x, from 65 bytes on about 1x
Seen in Snappy: 4aba5426d4 2018-01-04 Tests the terminal condition first and provides two versions of the copy loop, each with a single predicate, and turns unrolling off. The message describes how sensitive the loop is to layout and to loop transformations. It also mentions a loss of 5% for the protobuf benchmark with the LLVM version of that time. • a9730ed505 2020-12-14 Marks the cold loop for patterns near the end of the buffer as not to be unrolled, to save code size.

### snappy-066 — Cut the input into blocks so that positions fit in 16 bits
Lens: memory-layout · Source: Snappy
Principle: If work is done in blocks of at most 65,536 items, a position inside the block needs two bytes. Store block-relative positions in tables and add the start of the block when one is used.
Why it is faster: A table of pointers is four times as large as a table of 16-bit positions with the same number of slots. The small one is cleared in a quarter of the time and fits in the first-level cache. The cost is that nothing can refer across a block border.
Applies elsewhere: Web / backend: Store row numbers inside a page as 16-bit values and keep the page number once. • Native / systems: Use 16-bit node indices in arenas of limited size. • Audio / DSP / graphics: Use 16-bit vertex indices by splitting meshes into small clusters. • Embedded: Store offsets from a base address where full pointers would double the RAM.
Watch out: A block of exactly 65,536 items works for positions, but its length does not fit in 16 bits. Smaller blocks lose references, larger ones overflow without an error. Measured for this catalogue on a Ryzen 9 7900X: blocks of 64 KB gained only 1.02-1.16x over 32-bit positions, inputs of 4 KB 1.09-1.57x
Seen in Snappy: 28a6440239 2011-03-18 The first import splits the input into blocks and keeps a hash table of 16-bit positions relative to the block start. • 27a0cc3949 2013-01-18 Raises the block from 32 to 64 KB, the limit that 16-bit positions allow, which the new comment states. Density improves by 3.1% in the geometric mean and 17.9% at most. The sum of all speed benchmarks moves by +0.6%, -0.3% and +0.1% on three CPUs.

### snappy-069 — Allocate output block by block when the size is only claimed
Lens: allocation · Source: Snappy
Principle: If a header states the size of the output, it may be wrong or hostile, and a contiguous area of that size may be hard to get. Allocate fixed blocks as data arrives, limited by the stated size, and find earlier data with a shift and a mask.
Why it is faster: Memory use follows the data that was really produced. No growing buffer has to be copied, since full blocks stay where they are. Equal blocks of a power of two make a position in old output cheap to find.
Applies elsewhere: Web / backend: Accept uploads in chunks and ignore a huge length header. • Native / systems: Grow an append-only store by blocks, so that addresses stay valid. • Audio / DSP / graphics: Record audio of unknown length into a list of blocks. • Embedded: Take blocks from a fixed pool as messages arrive.
Watch out: Consumers that need contiguous memory must join the blocks. The stated size still has to be checked at the end. Copies that cross a block border need a slower path. Measured for this catalogue on a Ryzen 9 7900X: with honest sizes and output that the receiver copies, blocks ran at 0.84-0.88x of one allocation up to 100 KB and at 1.18-1.25x from 1 MB on
Seen in Snappy: b2312c4c25 2015-07-06 If the sink offers no flat buffer for the whole output, a writer allocates blocks of up to 64 KB as they are needed. The last one is only as large as the remaining expected size. References across blocks use a shift and a mask, and a comment says that the own compressor does not create them.

### snappy-081 — Write the critical step once in the idiom of each processor
Lens: platform · Source: Snappy
Principle: If one short step limits the speed of a loop, keep a version for each architecture that fits its cheap instructions. The rest of the loop stays common, and all versions must return the same result.
Why it is faster: Architectures differ in which combined operations take one cycle. ARM can select and add one in a single instruction, x86 selects between two finished values, and both can start loads before the selection. A form that is best for one can cost further moves on another.
Applies elsewhere: Web / backend: Keep separate kernels per architecture for one checksum step. • Native / systems: Use bit tests on x86 and bit-field extracts on ARM for the same parser step. • Audio / DSP / graphics: Use fused multiply-add only where it is native. • Embedded: Use saturating instructions on DSP cores and compares elsewhere.
Watch out: Test all versions against one reference, also in builds that do not run on the developer machine. Limit this to steps that a profile proves critical. Compilers may generate the same code for both forms. Measured for this catalogue on a Ryzen 9 7900X: measured on x86-64 only, where the form for ARM ran at 0.87-1.06x of the form for x86
Seen in Snappy: b4888f7616 2021-07-05 Adds a version of the step to the next tag for ARM, which is written so that the compiler uses the conditional increment instruction. The comment says it also removes several register moves. • aeb5de55a9 2021-08-30 Rewrites it so that the new position is computed beside the load of the tag. The message reports about 4.2% for one benchmark and 3.7% for the mixed one. • 28590427a6 2026-04-17 Adds a version for RISC-V that computes both advances and selects. The title gives +4% throughput, and the comment names the Zicond extension.
