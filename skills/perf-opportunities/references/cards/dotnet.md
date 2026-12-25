# .NET — technique cards (28)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### dotnet-NNN " dotnet.md

### dotnet-003 — Drop the second check when the filter has already compared everything
Lens: algorithms · Source: .NET
Principle: A search in two steps, a filter and a full comparison, can leave out the comparison for patterns so short that the filter has looked at every character. Decide this once, when the pattern is prepared.
Why it is faster: The comparison reads the text again and adds a branch per candidate, and for short patterns it can only say yes. The condition has to prove that the filter is exact, including its case rules.
Applies elsewhere: Web / backend: Leave out the row recheck when an index lookup already covers the whole predicate. • Native / systems: In hash lookups skip the key compare when the stored tag is the complete key. • Audio / DSP / graphics: Skip the exact hit test when the bounding shape is the shape itself. • Embedded: Saves code and cycles for one- and two-byte commands.
Watch out: A filter that is “almost exact”, for example one that ORs the case bit into characters that are not letters, still needs the check.
Seen in .NET: 809d3d2037 2024-11-08 Skipped the verification in the three-anchor string search for values of fewer than four characters also when ASCII letters are compared without regard to case.
Where it doesn't help: for patterns longer than two characters: it does nothing, 0.93-1.18x, middle 1.00x

### dotnet-008 — Remove zero low-order words before expensive arithmetic
Lens: algorithms · Source: .NET
Principle: If an operand ends in words that are zero, it is a shorter number times a power of the word size. Compute with the short number and shift the result. For a division, remove low zero words common to both operands.
Why it is faster: The cost of the operation falls with the shortened length, while the test looks at one word in the usual case. It helps only operands with this structure, so a minimum number of zero words should be required.
Applies elsewhere: Web / backend: Handle amounts with many trailing zeros as mantissa and scale. • Native / systems: Use it for powers of two and shifted masks in big-number code. • Audio / DSP / graphics: Skip silent lead-in or zero-padded blocks before filtering. • Embedded: Drop zero coefficients at the ends of a filter once.
Watch out: Both operands can be all zero; the shortened product is then empty and the result only zeros. Checks for unusual structure add a small cost to normal numbers.
Seen in .NET: 730531f8e2 2026-08-31 Added this among other shortcuts for structured big integers. The message lists 24,280.55 ns to 563.00 ns for a multiplication with 16,384 trailing zero bits on Windows x64; its tables show further operand kinds. Multiplication looks for zero low words from a combined length of 8 words on; addition and subtraction skip them only when both operands share at least 32. • 7a5fb4f025 2024-07-04 Removed trailing decimal zeros before parsing long numbers and accounted for them by the matching power.
Where it doesn't help: for numbers of 2 to 5 words that rarely end in zero words: the test costs up to 13%; from 16 words on it costs nothing measurable

### dotnet-013 — Copy or mirror a balanced tree node by node instead of inserting again
Lens: algorithms · Source: .NET
Principle: The shape of a balanced tree is valid for a copy, and its mirror image is balanced as well. Build the result by one walk over the nodes rather than by n insertions or many small updates.
Why it is faster: The work falls from n log n steps with comparisons and rebalancing to n node copies. It works for operations that keep or mirror the order of the elements.
Applies elsewhere: Web / backend: Clone ordered indexes or ropes. • Native / systems: Map values of a persistent tree without changing keys. • Audio / DSP / graphics: Mirror a scene or clip tree. • Embedded: Use an explicit stack where recursion depth is limited.
Watch out: Mirroring changes the order of the elements, so a search tree must switch its comparison as well. Red-black trees need the colours copied too.
Seen in .NET: 2422bb8fc1 2026-10-20 Reversed the immutable list by mirroring its tree. The message gives 17.16 ms before and 1.23 ms after for the immutable list; leaves are reused where possible. • b01c8e1247 2020-12-14 Copied a sorted dictionary with the same key comparer through the tree copy of the sorted set instead of adding pair by pair. • d4e4d33e18 2021-10-12 Rewrote that tree copy with one stack of pairs of source and target nodes.
Where it doesn't help: for trees of about 300,000 elements: see the path `new-tree-from-an-ordered-tree`; writing a sorted array and building from its middle ran 1.30-1.39x faster • from about 300 elements on: it tied with building from a sorted array, 0.88-1.06x

### dotnet-014 — Append many elements to a heap unsorted and repair it once
Lens: algorithms · Source: .NET
Principle: When an empty heap gets many elements at once, copy them into the array and then restore the order from the last inner node to the root.
Why it is faster: Repairing from the bottom takes a number of steps proportional to n, because most nodes are near the leaves. Single insertions take up to n log n steps for unfavourable input.
Applies elsewhere: Web / backend: Start a scheduler from a stored list of jobs. • Native / systems: Build top-k heaps from the first k values. • Audio / DSP / graphics: Load all events of a file before playback. • Embedded: Heapify a static table once at boot.
Watch out: For small additions to a large heap single insertions are cheaper than repairing everything.
Seen in .NET: f000c7db83 2021-03-23 Let the bulk insertion into an empty priority queue copy the elements straight into its array and call the existing repair routine.
Where it doesn't help: when all elements are taken out again: sorting them once ran 1.23-3.57x faster than a four-way heap filled this way

### dotnet-024 — Merge a chain of wrappers into one flat operator
Lens: algorithms · Source: .NET
Principle: When an operator is applied to the result of the same operator, build one node that holds all inputs, instead of a wrapper around a wrapper.
Why it is faster: With nested wrappers an element of the first input passes through every level, so n inputs cost on the order of n calls per element. One node passes each element on once and also knows all inputs, for example to add up their sizes.
Applies elsewhere: Web / backend: Merge chained filters or projections in a query plan. • Native / systems: Join string concatenations into one node. • Audio / DSP / graphics: Collapse stacked gains or transforms into one. • Embedded: Avoids deep call chains on small stacks.
Watch out: The snippet extends the list in place, so the first wrapper must have no other user. If it has one, share the parts as a linked list, because copying the list at each step makes building quadratic. Only chains that grow on the right are flattened.
Seen in .NET: 436c280168 2016-02-15 Did this for concatenation. The message lists about 15% faster for two ranges of 10 numbers, about 30% for three, and about 4 times for ten ranges of 100. It also names N+1 additional interface calls as the cost. • ff2533947c 2016-05-02 Let repeated Append and Prepend calls share a list of added elements in one operator.
Where it doesn't help: for long chains, such as 1,000 short parts, if the list of parts is copied at each join: see the path `sequences-joined-one-after-another`; it ran at 0.05-0.06x; extending one list in place gave 2.19-538x over wrappers • for only two parts: it gained nothing reliable, 0.61-1.82x

### dotnet-029 — Search for the literal behind a leading loop and walk backwards
Lens: algorithms · Source: .NET
Principle: A pattern such as “word characters followed by @” offers no good first character. Search for the literal with the fast search, then walk backwards over the class to find where the match begins.
Why it is faster: Texts without the literal are rejected by one vectorised search, instead of being consumed run by run. The loop class must not contain the literal, so that the first literal found is the right one.
Applies elsewhere: Web / backend: Find assignments, addresses or “key:” by their separator. • Native / systems: Scan logs for a marker and then find the start of the line. • Audio / DSP / graphics: Find a peak first and then its onset by walking back. • Embedded: Search for the sync byte and step back over the preamble.
Watch out: If the literal is frequent and the loop often fails, the backward walks add up. Do not walk back past the end of the previous match.
Seen in .NET: 78dea7ff65 2022-01-15 Added this to regular expressions as a fallback when no better leading search was found, for a character, a string or a small set after a leading loop. • 0cd1774178 2023-10-18 Accepted loops inside groups and literals inside further constructs, and searched for more than the first character of a string when case is ignored.
Where it doesn't help: when the literal does not occur in the text: it only tied with a plain test for the literal before the usual search, middle 1.01x

### dotnet-032 — Resolve “..” in a path with one pass from the end
Lens: algorithms · Source: .NET
Principle: Going backwards, count the “..” segments seen so far. Each normal segment either cancels one of them or is kept, and kept segments are written into the output from its end, without a list of segments.
Why it is faster: Removing segments in a forward pass moves the rest of the path each time, which is quadratic for paths with many of them. Backwards, every character is moved at most once.
Applies elsewhere: Web / backend: Normalise request paths and file names. • Native / systems: Cancel matching undo and do operations in a log. • Audio / DSP / graphics: Remove overwritten automation points from the end. • Embedded: Works in place without a stack of positions.
Watch out: Rules differ between standards, for example for empty segments, a trailing “..” and backslashes. Security checks must see the result of the same rules.
Seen in .NET: 42a2f25447 2025-07-23 Rewrote the path compression of the URI type to linear time, scanning backwards.
Where it doesn't help: for paths with few dots: see the path `dot-segments-of-a-path`; a first look for dots, and else a plain copy, ran 1.04-2.22x faster • if the pass keeps a list of segments: the best other form ran 1.32-4.35x faster

### dotnet-033 — Append and reverse once instead of inserting at the front
Lens: algorithms · Source: .NET
Principle: If elements arrive in the opposite of the wanted order, append them and reverse the array at the end.
Why it is faster: Each insertion at the front moves all elements that are already there, which is quadratic. Appending and one reversal are linear.
Applies elsewhere: Web / backend: Rebuild a path from parent links. • Native / systems: Return the newest entries first from an append-only log. • Audio / DSP / graphics: Reverse a list of undo steps for display. • Embedded: Needs no second buffer.
Watch out: If the elements are consumed one at a time, iterate backwards and skip the reversal.
Seen in .NET: 56b3798de9 2026-08-22 Did this for the entries parsed from a tracing header. The message calls it a change from O(n²) to O(n).
Where it doesn't help: for lists of 12 to 200 elements: see the path `insert-into-a-list-that-grows`; a ring that grows at both ends was as good or up to 1.37x faster • for building a path from links to the parent, up to a depth of about 23: see the path `path-from-links-to-the-parent`; measuring the length first and filling from the end was equal or better

### dotnet-035 — Let old entries of a side table drop out of the frequent scan
Lens: algorithms · Source: .NET
Principle: A table that refers to objects of different age should store for each block of entries the youngest age inside it. A frequent pass over young data skips every block whose entries are all old, and a full pass visits everything.
Why it is faster: Entries that have survived for long rarely matter in a pass that only looks at new data. One small number per block saves the visit to all entries of the block and to what they point at. The number must go down again when an entry is changed to refer to something young.
Applies elsewhere: Web / backend: Expiry sweeps that skip buckets whose earliest expiry lies in the future. • Native / systems: Handle tables, remembered sets, log-structured merge levels. • Audio / DSP / graphics: Skip animation groups whose next key frame is not due. • Embedded: Timer lists with the nearest deadline per group.
Watch out: Forgetting to lower the number on a change makes the pass miss an entry, which is a correctness error. Keep this in the only function that changes entries.
Seen in .NET: f39bc38997 2026-06-18 Dependent handles, pairs in which one object keeps another alive, now age like all other kinds of handles. Until then they stayed in the youngest group and were visited in every collection, which is wasted work for objects that are already old.
Where it doesn't help: when new entries are scattered over the table and do not lie together: see the path `entries-of-different-age-in-a-side-table`; a separate list of the new entries ran 1.09-7.69x faster

### dotnet-037 — Keep a front pointer so that an item across two ranges is handled once
Lens: algorithms · Source: .NET
Principle: When ranges are processed in ascending order and items may reach from one range into the next, remember the end of the last item handled. Skip any item that begins before it.
Why it is faster: Items that cross a border would otherwise be processed once per range. The test is one comparison with a value in a register. It needs no flag inside the items and no set of finished ones.
Applies elsewhere: Web / backend: Merging search hits that arrive per text chunk. • Native / systems: Dirty page scans, range deletes, highlighting. • Audio / DSP / graphics: Sprites that overlap two dirty rows of tiles. • Embedded: Records that cross a sector border.
Watch out: The two versions give the same result only if visiting twice has no other effect than the first visit. Both lists must be sorted and the items must not overlap each other.
Seen in .NET: ff04b3f5f5 2014-10-23 The scan of changed memory cards remembers for each block how far it has come, so that an object which lies on two marked cards is scanned only once. A first attempt twelve days earlier reset this position at every card and so had no effect.
Where it doesn't help: for small objects, which rarely cross into the next range: it gained little, 0.94-1.15x

### dotnet-043 — Choose merge sort if a comparison costs more than a move
Lens: algorithms · Source: .NET
Principle: If the comparison is slow, for example because it follows several pointers or compares long names, use an algorithm with few comparisons. Merge sort is one, and its halves can be sorted in parallel.
Why it is faster: Quicksort variants are tuned to use little extra memory and to move elements quickly, but they need more comparisons on average. Merge sort comes close to the theoretical minimum. It needs a second array of half or the same size.
Applies elsewhere: Web / backend: Sorting with a comparison that calls the locale functions. • Native / systems: Sorting pointers to records, external sorting. • Audio / DSP / graphics: Rarely; use integer keys and a radix sort there. • Embedded: Sorting records in slow memory.
Watch out: Computing a cheap sort key once per item is often better still. The simple version here allocates on each level; a real one alternates between two arrays.
Seen in .NET: 038f3623b1 2020-05-06 The ahead-of-time compiler sorts a lot so that its output is always the same. The most important sorts became a parallel merge sort. The message explains that the comparisons are expensive and that the sorts ran in phases that had been single-threaded. A large compilation took 82 instead of 106 s, and one of many assemblies 96.9 instead of 121.6 s. These gains contain both the algorithm and the parallelism.
Where it doesn't help: for plain numbers or other cheap comparisons: quicksort ran 1.18-1.29x faster, the unstable sort of the library 4.53-6.60x • for 5,000 random rows and more: it tied with quicksort even with a costly comparison, 0.96-0.99x, and the unstable sort of the library ran 1.22-1.38x faster

### dotnet-053 — Clean a block when it is next used, not at the end of the phase
Lens: laziness · Source: .NET
Principle: After a phase that marks what is still in use, record only that the blocks need cleaning. Do the cleaning when someone wants to allocate from a block or to look inside it.
Why it is faster: The pause at the end of the phase no longer grows with the size of the data, and blocks that nobody touches before the next phase are not cleaned at all. A cleaned block is also in the cache when the allocator uses it. The work moves into the running program, where it shows up as small delays.
Applies elsewhere: Web / backend: Expire entries when they are read and let a slow sweeper take the rest. • Native / systems: Slab and page allocators, tombstone removal in stores. • Audio / DSP / graphics: Clear a tile only when something draws to it. • Embedded: Erase flash sectors ahead of use but not all at once.
Watch out: Unfinished work must be completed before the marks are reused by the next phase. Statistics such as free space are only estimates until then. If marking runs in pieces, let the search for dead places go on where it stood: from the start it first passes over all that was allocated during the marking (measured for this catalogue on a Ryzen 9 7900X: 50 us in place of 4-7 us with 1,000,000 objects, 85% alive).
Seen in .NET: 495592017b 2012-11-10 Added lazy sweeping to the block-based collector of mono, with the switch for it on from the start. • e473fe8a4e 2012-11-16 The aim, by its title, was that the scan for changed blocks cleans a block only when a change flag is set in it. For blocks with small objects this was already so. For blocks with larger objects it became true only with a common loop in October 2014, which looks at the flags first. • f9b5600bc6 2016-04-06 With cleaning done by a separate thread, allocating a new block no longer waits until that thread has finished.
Where it doesn't help: when all freed places are used again and total time counts, not the pause: see the path `dead-objects-swept-into-free-lists`; the whole round gained only about 1.12x; taking free places straight from the marks was 1.02-5.26x faster

### dotnet-060 — Fill a block with random bytes and mask each byte
Lens: amortization · Source: .NET
Principle: To pick many items from at most 256 choices, ask the generator for a block of bytes and use one byte per item. Mask the byte to the next power of two and discard values that are too large.
Why it is faster: The call to the generator is the expensive part, above all for a cryptographic one, and it is shared by hundreds of items. With a power-of-two number of choices nothing is discarded; otherwise under half of the bytes are.
Applies elsewhere: Web / backend: Generate tokens, passwords and test data. • Native / systems: Read operating-system randomness in blocks. • Audio / DSP / graphics: Generate dither or noise per block. • Embedded: Drain a hardware generator once per block.
Watch out: Taking the byte modulo the number of choices would be biased. For secrets, clear the buffer afterwards.
Seen in .NET: 4d948a0e50 2023-09-18 Added the batches for power-of-two numbers of choices up to 256, using a 512-byte stack buffer. • e49d49711d 2024-09-20 Extended them to other numbers of choices with rejection. Seeded generators and derived types keep one call per item, so their visible sequence does not change.
Where it doesn't help: for texts of 8 to 32 letters: see the path `letters-drawn-from-an-alphabet`; one random word for each letter, taken from a block, was 2.63-4.35x faster; the gain needs about 1,000 letters

### dotnet-088 — Keep one byte of facts per memory region, indexed by the high bits
Lens: lookup-tables · Source: .NET
Principle: Divide the address or key space into equal regions with a power-of-two size and keep one byte of facts per region. A shift and one load then answer a question that otherwise needs a search through ranges.
Why it is faster: The table is small and usually in the cache, and the lookup has no loop. It also makes a finer decision affordable: a check that costs a little more per write can save much more work later, because fewer places are recorded for a later scan.
Applies elsewhere: Web / backend: Route by the first bits of a hash into a small table of shard facts. • Native / systems: Page flags, heap ownership tests, address classification in debuggers. • Audio / DSP / graphics: Tile property maps in place of rectangle lists. • Embedded: Memory map checks: flash, RAM, peripheral by the top address bits.
Watch out: Ranges have to begin and end on region borders. Changing the table while other threads read it needs a rule for which value they may see.
Seen in .NET: 063f7b761d 2022-08-09 Added a table with one byte per region that holds the current age group, the planned one and some flags. The mark phase and the write barrier, the code that runs when a pointer is stored, index into it. The barrier then records only pointers from old to young objects and sets single bits. The message notes that this costs an atomic operation when the bit is not yet set, and that less scanning more than made up for it in the tested cases. A setting selects cheaper barriers. • e2ad5fcc17 2025-05-17 Brought these barriers to 64-bit ARM. The message shows both sides: with the default setting two store microbenchmarks became 16 and 20 % slower, while in an allocation test on an 8-core machine the pauses of the youngest generation became 21 % shorter and those of the next one 14 %. These are numbers for Linux; on Windows the pauses improved by about 8 to 10 %.
Where it doesn't help: when a later pass can cheaply visit some needless places: marking at every store without any question was 0.87-5.99x faster, and behind only in some runs with 256 MB and 5% young targets

### dotnet-116 — Give paired saves a position that cannot straddle a page
Lens: cpu-microopt · Source: .NET
Principle: If two registers or fields are always loaded and stored together, place the pair at a multiple of its full size. A pair that lies across the border of two pages can be many times slower on some processors.
Why it is faster: An aligned pair never crosses a cache line or a page. The slow case depends on where the stack or the buffer happens to start, so it shows up as unexplained variation between runs. The cost is some unused bytes of padding.
Applies elsewhere: Web / backend: Seldom visible; look for it when timings vary from run to run. • Native / systems: Register saves, 16-byte atomics, lock and pointer pairs. • Audio / DSP / graphics: Align vector and matrix data to their full size. • Embedded: Pairs that a DMA engine or double-word instruction reads.
Watch out: Alignment inside the frame only helps if the frame itself is aligned. The size of the effect depends strongly on the processor.
Seen in .NET: 07401132fe 2026-11-04 Aligned the pairs of registers that functions on 64-bit ARM save at their entry; the ahead-of-time compiler had been doing this for its targets. In the message, a test with nine saved registers on an Apple M4 Max falls from 16.8-17.9 to 1.78-1.86 ns at the four bad stack positions. A frame may grow by 16 bytes. Total code size fell slightly, although some functions grew.
Where it doesn't help: for pairs that do not cross a page: it gained nothing, 0.92-1.06x, and 1.08-1.16x across a cache line; pairs across a page gained 3.9-4.0x

### dotnet-124 — Use a separate routine when both factors are the same
Lens: cpu-microopt · Source: .NET · Also: BoringSSL, libsodium
Principle: In a square, the partial products a[i]*a[j] and a[j]*a[i] are equal. Compute each only once, double it, and add the squares of the single words.
Why it is faster: About half of the multiplications disappear. The doubling can overflow a double word, so it needs care with carries. Testing whether both operands are the same object costs one comparison.
Applies elsewhere: Web / backend: Speed up modular exponentiation and signature checks. • Native / systems: Compute covariance or distance matrices for one triangle only. • Audio / DSP / graphics: Autocorrelate a signal by using its symmetry. • Embedded: Halves the multiplications of elliptic-curve field squarings.
Watch out: The doubled product needs one bit more than two words. For long numbers, squaring needs its own threshold for switching the algorithm.
Seen in .NET: 9c1ba5e78d 2015-04-19 Added a squaring routine for big integers and called it when both operands of a multiplication share the same array. • Also seen in BoringSSL (boringssl-060): a934ee9e1f 2025-03-15 Adds the squares of the words into the doubled cross products in a single pass, so that the scratch buffer for the squares disappears. The author could not measure a consistent speed difference and names the removed dependency on scratch memory as the benefit. • d5440dd2c2 2025-04-05 Computes a square with the squaring routine instead of the general multiplication in the setup of the GHASH key powers; the message speaks of saving a few instructions. • Also seen in libsodium (libsodium-032): b88d92d69d 2013-03-25 The imported ref10 code has its own squaring next to the multiplication: some limbs are doubled and some are multiplied by 19 or 38 beforehand, so that each cross product with its modular folding is computed once. • bfd656b67b 2017-11-05 The 51-bit representation added here follows the same plan with five limbs: three wide products per column instead of five.
Where it doesn't help: for numbers of 2 words, if the square is formed by rows: the full product ran 1.05-1.27x faster; the form by columns gained 1.34-1.53x there • for numbers of 256 words and more: see the path `square-of-a-long-number`; splitting the number into halves gave 3.20-5.58x over the full product, this 1.31-2.04x • for squares modulo 2^255 - 19 in full 64-bit words, one after another: computing every pair twice ran 1.12-1.16x faster

### dotnet-132 — Look for the plain array behind a general sequence
Lens: compiler-build · Source: .NET
Principle: A function that accepts any sequence should check once whether it was given an array or a growable list, and then loop over the memory directly. All other sources take the general way.
Why it is faster: The general way costs two indirect calls per element. The direct loop has none, and the compiler or the author can vectorise it. The check costs a few cycles per call.
Applies elsewhere: Web / backend: Take a fast path for contiguous buffers in stream APIs. • Native / systems: Specialise generic algorithms for contiguous iterators. • Audio / DSP / graphics: Process a contiguous block of a ring buffer in one call. • Embedded: Avoid function pointers per byte in drivers.
Watch out: A derived list may override iteration, so test for the exact type. A list that is changed during the loop is no longer detected. Vectorised floating-point sums may round differently.
Seen in .NET: e5faab09dd 2022-02-04 Added a helper that extracts the memory of an exact array or list, and used it for sum, average, minimum and maximum; the float and double sums were vectorised on top. • 4d49539c8a 2024-07-22 Used the helper for counting with a condition and for further operators such as First, Any and All.
Where it doesn't help: for sources without an array behind them: it changed little, 0.79-1.04x of the best other form • for a source that reports its size and fills the target itself: see the path `items-of-a-source-into-one-array`; that tied and needs no look behind the interface

### dotnet-144 — Weigh the gain of a second copy against its size
Lens: compiler-build · Source: .NET
Principle: Before you generate or write a specialised copy of a loop, estimate the cycles saved per call and divide them by the size of the copy. Make the copy only above a limit, and never for very large bodies.
Why it is faster: Specialised copies win in a microbenchmark and lose in a big program, where they push other code out of the instruction cache and lengthen compilation. The ratio keeps the small loops with many removable checks and rejects long bodies with a single one.
Applies elsewhere: Web / backend: Do not ship a specialised bundle for a path that hardly anyone uses. • Native / systems: Inlining, unrolling, multi-versioned functions. • Audio / DSP / graphics: Shader variants: count users before adding another one. • Embedded: Flash is limited, so rank candidates by gain per byte.
Watch out: Both numbers are estimates and the limits need tuning with real programs. The two versions decide differently on purpose; the program computes the same either way.
Seen in .NET: 209898103e 2024-10-14 Stops copying loops above a size limit. The limit was chosen from the distribution of loop sizes in a benchmark collection. • a2ec76b069 2026-06-02 Added a second condition, the estimated cycles saved per call divided by the size of the copy. The default asks for at least 0.04, that is 4 cycles per 100 copied nodes of the expression tree. Counting the size stops as soon as the result is certain.
Where it doesn't help: when every saved cycle counts more than code size: counted in a model: it missed 20% of the possible savings; without the size limit 1%, but with 19% more code instead of 5%

### dotnet-158 — Decode hex digits without branches by taking the smaller of two candidates
Lens: simd · Source: .NET
Principle: Compute for every character its value as a decimal digit and its value as a letter, with subtractions that saturate, so that anything invalid becomes a large number. The minimum of both is the value, and anything over 15 is an error.
Why it is faster: All characters go through the same few vector operations, whatever they are, and the validity of a whole block is one test. It pays from about one vector of input on.
Applies elsewhere: Web / backend: Decode hashes, tokens and binary columns in text form. • Native / systems: Parse hexadecimal dumps or colour lists. • Audio / DSP / graphics: Classify packed sample codes with the same minimum trick. • Embedded: The scalar form without branches takes constant time per character.
Watch out: 16-bit characters have to be narrowed with saturation first, or large ones would alias valid digits. Find the exact error position with a scalar loop after a failed block.
Seen in .NET: f1b32fe87e 2023-03-31 Vectorised the conversion from hexadecimal text for inputs of at least 16 characters, with saturating additions and subtractions, a minimum, and a multiply-add that joins two digits to a byte. The snippet replaces the saturating steps by equivalent selections. • 2f1def8c55 2021-01-24 Vectorised the opposite direction earlier: a shuffle maps 16 values to digit characters.
Where it doesn't help: for very short inputs, such as 2 digits: it tied with a table look-up, 0.87-1.04x; the gain starts at 16 digits

### dotnet-176 — Share the index part of an immutable map when only a value changes
Lens: memory-layout · Source: .NET
Principle: Keep the hash index of an immutable map in arrays separate from keys and values. Replacing the value of an existing key then needs a new value array, while the index arrays are shared by both versions.
Why it is faster: Nothing about the positions changes, so no key is hashed again and less memory is copied. Adding a new key still builds everything.
Applies elsewhere: Web / backend: Keep copy-on-write configuration or request context. • Native / systems: Version symbol tables where most changes are to values. • Audio / DSP / graphics: Snapshot parameter sets for the audio thread. • Embedded: Keep the index in flash and only the values in RAM.
Watch out: Every write still copies all values, so large or frequently written maps need a tree. The snippet stores keys and values in separate arrays; the project keeps each pair together.
Seen in .NET: 9dae0469a3 2026-08-27 Introduced such a map for more than sixteen asynchronous-local values. On an i7-12700K the message gives, for writing an existing value, 164.11 to 41.95 ns with 17 values and 1793.85 to 208.47 ns with 256; for 1 and 4 values the ratio is 1.02.
Where it doesn't help: for maps with 1,000 large values and more: see the path `small-map-with-one-value-changed`; copying only the one block of values that changes was far faster • with about 100 look-ups after each change: it only tied with the best other form, 0.89-1.04x

### dotnet-186 — Write one record with a set in place of one record per member
Lens: memory-layout · Source: .NET
Principle: If an event regularly affects many items at once, store it as one record that contains a bit set of the items. Keep these records in a list of their own next to the per-item lists.
Why it is faster: Fewer records mean less memory and fewer steps in all passes that read them. Finding the next event for a given item becomes a little harder, since the search has to skip records that do not contain it, but usually there are few of those.
Applies elsewhere: Web / backend: One audit entry with a list of ids for a bulk action. • Native / systems: Register allocators, invalidation messages, event logs. • Audio / DSP / graphics: One event for all notes that are switched off together. • Embedded: A bit mask of pins per time stamp instead of an entry per pin.
Watch out: The set needs a fixed small universe to fit into a word. If most events affect a single item, the plain form is smaller.
Seen in .NET: f95a76b58e 2024-05-02 At each call the register allocator noted for each register separately that its content is lost. These notes were as common as all uses and definitions together on 64-bit x86, and three times as common on ARM. One record now covers all registers of a call. The memory use of the compiler fell by around 12 % for ARM and around 7 % for x86.
Where it doesn't help: when the next event is asked for very often and memory is no concern: noting the next event at every place was mostly faster, up to 6.2x; one record for a set gained only 0.91-2.03x

### dotnet-203 — Put a per-thread slot in front of a shared pool that is split by core
Lens: allocation · Source: .NET
Principle: Returning a buffer stores it in a slot of the current thread for its size class. The buffer that was there moves to a small locked stack of the current core. Renting looks in the reverse order and then at the stacks of the other cores.
Why it is faster: The usual pair of rent and return needs no synchronisation and gets back the memory that is still in the cache. The second level lets buffers pass between threads that only rent and threads that only return.
Applies elsewhere: Web / backend: Pool I/O and serialisation buffers. • Native / systems: Place thread caches in front of a general allocator. • Audio / DSP / graphics: Pool temporary mix buffers. • Embedded: Combine a per-task slot with a global free list.
Watch out: Every thread keeps up to one buffer per size class, which adds up with many threads. A buffer that is returned twice or used after its return corrupts other users.
Seen in .NET: cce843ee8d 2016-11-22 Added this pool as the shared pool for bytes and characters, with a per-thread cache in front of stacks per core. • 6bd059660f 2016-12-23 Refreshed the stored core number of a thread from time to time, since threads move and several could end up at the same stack. • 55117cd2b3 2018-04-10 Trimmed buffers that had been unused for a while on full garbage collections, sooner when memory is short.
Where it doesn't help: when each thread borrows three buffers at once: plain thread-local lists ran 1.06-2.22x faster • when another thread gives the buffers back: thread-local lists ran 2.86-20x faster

### dotnet-206 — Enlarge a bounded work stack before the run that would overflow it
Lens: allocation · Source: .NET
Principle: If an algorithm copes with a full work stack by a slow recovery pass, size the stack from the amount of work expected in the next run and grow it at a moment when nothing is using it. Keep the recovery pass for the case where memory is short.
Why it is faster: Recovery usually means scanning large parts of the data again to find what was dropped. One allocation in advance is far cheaper than one such rescan. The price is memory that a quieter run does not need.
Applies elsewhere: Web / backend: Pre-size queues of a crawler or job runner from the size of the last run. • Native / systems: Mark stacks, traversal stacks, undo buffers with a spill path. • Audio / DSP / graphics: Particle or contact lists that are sized between frames, not inside one. • Embedded: Choose the static size from the worst measured run, and count overflows in the field.
Watch out: Growing inside the run would be no better than a normal growing array and may be forbidden there. Bound the growth, or one unusual input keeps the memory for good.
Seen in .NET: c7596ea0e5 2021-04-14 Added a check at the end of a collection that enlarges the mark stack of the background collector in proportion to the heap once the heap has at least 4 GB, to avoid an overflow later. It does nothing after collections of only the youngest objects. The stack is only created when background collection can be used at all.
Where it doesn't help: against a stack that doubles during the run, one made of blocks or a large fixed one, where these are allowed: it ran at 0.65-1.03x of the best of them. Its gain over a small fixed stack (1.67-3.13x) needs data that overflow that stack again and again; with one or two passes it was 0.65-1.10x

### dotnet-208 — When a request does not fit, bypass the local buffer if much of it is left
Lens: allocation · Source: .NET
Principle: If a thread's private allocation buffer is too short for one request, look at what remains. When that is more than a small limit, take this one request from the shared area and keep the buffer. Replace the buffer only when little is lost.
Why it is faster: Throwing the rest away wastes memory and brings the next collection or refill sooner. The bypass costs one slower allocation. With a limit, the waste per refill is bounded whatever the order of sizes.
Applies elsewhere: Web / backend: Batching rows into fixed pages: send a large row alone and keep the open page. • Native / systems: Arena and thread-local allocators, log buffers. • Audio / DSP / graphics: Vertex or uniform ring buffers with rare large uploads. • Embedded: Fixed packet buffers with an occasional long message.
Watch out: The two versions return different addresses. A stream of requests just above the limit goes to the shared path every time, so watch how often that happens.
Seen in .NET: 29c09d0ebf 2011-05-26 Allocates directly from the shared young area when more than a set number of bytes would be thrown away with the thread buffer. The message reports 5 times less waste with a small web server test and calls that test silly itself. • b1b33a89d8 2010-05-27 A refill accepts a smaller free piece when no piece of the wanted size turns up. The use of the area improved by 3.5 % and 0.5 % in two tests, with running times unchanged.
Where it doesn't help: if allocation should become faster, not only waste less: it ran at 0.80-1.02x of giving up the rest; its gain is lost space cut from up to 15% to 0.5%

### dotnet-211 — Ask for a large batch and retry with half the size when it is refused
Lens: allocation · Source: .NET · Also: DPDK
Principle: Reserve many blocks with one call. If the call fails, halve the number and try again until a single block is refused too. Only then report an error.
Why it is faster: The bulk request keeps the number of system calls low in the normal case. The fallback turns a hard failure in a fragmented address space into a slightly slower success, after at most log2 of the batch size extra calls.
Applies elsewhere: Web / backend: Shrink a batch insert or page size after a "too large" answer. • Native / systems: Huge pages, contiguous buffers, large reads. • Audio / DSP / graphics: Large texture arrays that fall back to smaller ones. • Embedded: DMA buffers from a fragmented heap.
Watch out: Remember the size that worked, or each request repeats the failing calls. When memory is really exhausted, this only delays the error. If a refusal is dear, let the remembered limit only shrink and never try the full size again.
Seen in .NET: 7baafaa536 2013-03-15 The mono collector asked for a fixed number of heap blocks at once and gave up when that failed. It now halves the number until one block is left. The message names address space fragmentation as the reason. • Also seen in DPDK (dpdk-099): 3a3d0c75b4 2020-01-17 Replaced the retry with the largest available zone when a memory pool is filled. A pool larger than the biggest free area could take several minutes to fail, because each round first grabbed all huge pages and released them again. The new loop halves the size on out-of-memory and stops below the smallest useful piece.
Where it doesn't help: if the source is broken up into short runs and every request starts again at the full size: it made 249 requests; remembering the size that worked made 133 • when the source has plenty of long runs: it equals one large request, because nothing is refused

### dotnet-228 — Start at the shard of the current processor and move only for a clear advantage
Lens: concurrency · Source: .NET
Principle: With several equal pools, begin the search at the one that belongs to the current processor, look at a few others, and switch only if another one is better by a fixed margin. Use a larger margin for pools on a remote memory node.
Why it is faster: Local memory is quicker to reach and local locks are less contended, so staying is worth something. The margin expresses that worth in the same unit as the balance measure. Looking at a changing subset keeps the search short on machines with very many processors.
Applies elsewhere: Web / backend: Sticky routing to a server with a threshold before a session moves. • Native / systems: Sharded allocators, run queues, connection pools. • Audio / DSP / graphics: Render job queues on processors with several core clusters. • Embedded: Mostly irrelevant with one core and one memory.
Watch out: The two versions may choose different pools; what stays the same is that each request gets one. A margin that is too high lets the home pool run dry while others are full.
Seen in .NET: a56b60eefe 2019-04-26 For large objects, the search for a heap starts at the heap of the current processor and no longer at the heap last used for small objects. The preference for it is small, and the cost of going to another memory node was lowered but kept higher than the local one. • b08047db36 2020-08-13 Allocation looks only at a subset of the heaps, a different one each time, inside and outside the local memory node, with a preference for near heaps. Together with placing memory on the right node this gave 18 to 28 % in a pure allocation test on a machine with 256 logical processors. On a machine with 56 the results ranged from 3 % slower to 8 % faster. • 626f3247ac 2023-11-03 Handle tables are balanced separately from the heaps: a thread changes to another table after 15 new handles, so that threads which create many handles do not meet at one lock.
Where it doesn't help: if only one processor asks: see the path `pool-for-each-request`; choosing one pool by turns and one by chance ran 1.16x faster in a model with assumed costs

### dotnet-233 — Link the old bucket array to the new one so that readers can continue
Lens: concurrency · Source: .NET
Principle: Let the bucket array carry its own length and a pointer to its successor. During growth, entries move into the successor, always the last one of a chain first, and a reader who finds nothing in the old array looks in the next one. Readers take no lock at any time.
Why it is faster: Length and buckets come from the same pointer, so a reader cannot combine an old length with a new array. Without the link, a reader would have to wait for the resize or risk missing an entry that has just moved.
Applies elsewhere: Web / backend: Rolling over an in-memory index while requests continue. • Native / systems: Symbol tables, route tables, type caches with rare inserts. • Audio / DSP / graphics: Asset tables that grow while the render thread reads. • Embedded: Two-bank configuration tables that point to their successor.
Watch out: Entries are never freed here; removal needs extra protection for readers. The writer must set the successor before it moves the first entry, and must link an entry into the new array before it cuts it from the old chain. It may only move the last entry of a chain. Otherwise a reader who stands on a moved entry misses those behind it, unless the chain ends carry a mark that tells the reader to start again. The example contains the reader only.
Seen in .NET: 5da8f31789 2021-11-14 Lookups of loaded types became free of locks. The bucket array holds its length in slot 0 and, during growth, the next version of the array in slot 1. Callers no longer need the lock or the special thread mode that it required. • 68b410f5b2 2023-07-05 Repaired a race in this scheme. Growth moved the first entry of a chain, and a reader standing on it could miss entries behind it that had not moved yet. Each chain now ends in a mark with a version, and a reader who reaches the end of a newer chain starts again. • 4441c765d2 2016-11-22 The mono runtime moved its cache of generic types to a hash table whose readers take no lock.
Where it doesn't help: when readers matter most and a full copy of the table is affordable: see the path `keys-looked-up-while-the-table-grows`; publishing a full copy at the end is simpler and reads equally fast, 0.80-1.14x • when inserts matter most: see the path `keys-looked-up-while-the-table-grows`; many small locked parts that grow alone inserted 1.41-2.08x faster

### dotnet-242 — Keep timers that are due soon apart from the others
Lens: scheduling · Source: .NET
Principle: Hold two unsorted lists: one with timers due before a threshold in the near future and one with all others. When something fires, scan only the short list. Look at the long list when the threshold has passed and move what is due.
Why it is faster: Insertion and removal stay constant-time list operations, which matters since most timers are cancelled. Scans no longer visit thousands of long-lived timers for every short one that fires.
Applies elsewhere: Web / backend: Hold request time-outs that are mostly cancelled. • Native / systems: Expire cache entries in stages. • Audio / DSP / graphics: Schedule events of the next audio blocks apart from later ones. • Embedded: Keep one sorted short list for the hardware timer.
Watch out: If most timers fall into the near window nothing is gained; choose the window from the usual distribution. All timers at the same distance make the move step expensive at one moment.
Seen in .NET: dd56fa79bf 2018-10-09 Split the timer list of each partition into a short and a long one. The message says that a priority queue was considered and why it was not chosen.
Where it doesn't help: for timers that must fire on time: it ran at 0.35-1.60x of the best other exact form, middle 1.01x • if timers may fire late: see the path `entries-with-own-lifetimes`; looking at a few timers in turn was mostly faster, 1.65-193x against 1.03-211x over a sorted list
