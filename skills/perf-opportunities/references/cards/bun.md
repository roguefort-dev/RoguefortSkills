# Bun — technique cards (8)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### bun-NNN " bun.md

### bun-001 — Walk a tree once with a set of active pattern positions
Lens: algorithms · Source: Bun
Principle: A pattern with "any number of folders" can stand at several positions at the same time. Carry the set of positions down the tree and test each entry against all of them, in place of starting a second walk for each choice.
Why it is faster: Each folder is read once, whatever the number of positions, while separate walks read everything under a branching point again. This is the usual simulation of a state machine with several active states. The set costs a few bits per folder.
Applies elsewhere: Web / backend: Match many route or permission patterns in one pass over a path. • Native / systems: Search tools that test several patterns per folder. • Audio / DSP / graphics: Scene graph queries with wildcards. • Embedded: Match several message filters over one topic tree.
Watch out: Results that come from two positions at once must be reported once. The order of the results can differ from the order of separate walks.
Seen in Bun: e59a147d61 2026-03-24 the file pattern walker keeps a bit set of active pattern parts per folder, held inline up to 127 bits. Before, a folder below a `**/name/` boundary was read twice. The message reports up to 2.9 times on synthetic deep trees and no change for patterns without such a boundary.
Where it doesn't help: for patterns with at most one wildcard for any number of folders: it only tied with separate walks, 0.87-1.14x • for patterns with two or more such wildcards, if every folder name already has a number: use `re2-033` (Build a huge transition table one visited edge at a time); a transition table built on demand gave 2.00-3.76x over separate walks, this 1.30-1.95x • if the active positions are kept in a list and not as bits: separate walks ran 1.33-5.26x faster

### bun-008 — Sort references to the entries, by a rank that was computed once
Lens: algorithms · Source: Bun
Principle: To walk a map in sorted order, sort references to its entries instead of the names alone. If the names come from a fixed set, compare their stored rank, not their text.
Why it is faster: A list of names forces a search for each value afterwards. A reference already leads to the value. Comparing two small numbers replaces comparing two texts.
Applies elsewhere: Web / backend: Ordered output of headers, parameters and JSON keys. • Native / systems: Symbol listings, sorted directory views. • Audio / DSP / graphics: Draw lists sorted by a precomputed key. • Embedded: Menus and parameter lists with a fixed order.
Watch out: References become invalid if the map changes during the walk, so detect that and start the list again at the right place. Names outside the fixed set still need a text comparison. Check the rank table against a real sort in a test.
Seen in Bun: 408c9374b2 2026-10-14 the iterator over HTTP headers sorts entries that point into the map and compares known names by a rank table built once. Before, each step looked its name up again. The message measures 594.7 to 185.5 ns for a loop over 3 known names; other savings of the commit, such as fewer text objects, are part of that. The port to Rust in December 2026 replaced the rank table: a known name's place is the number of smaller names present, counted in a bit set.
Where it doesn't help: when only few different names are possible, such as 93: one slot for each rank, read in order, was 2.0-5.8x faster than sorting

### bun-021 — Go on where the decoder stopped instead of starting over
Lens: amortization · Source: Bun
Principle: A conversion into a guessed amount of memory can run out of room. Let it report how much input it used and how much output it wrote, enlarge the memory and continue there.
Why it is faster: Starting over throws finished work away, and with several enlargements repeatedly. Continuing processes each input byte once. The enlarging still copies what was written.
Applies elsewhere: Web / backend: Decompression and decoding with unknown result size. • Native / systems: Formatting functions that report a needed size. • Audio / DSP / graphics: Sample rate converters with fixed output blocks. • Embedded: Decoders that stop when the DMA buffer is full.
Watch out: The decoder must stop at a whole unit, and the state inside a unit must not be lost. Some library functions leave the output undefined after "no room"; then starting over is the only safe way.
Seen in Bun: 5a48665b78 2026-12-23 base64 decoding goes on with the remaining input when the fast decoder has filled the target, in place of decoding from the start with the tolerant decoder. The message gives no figure for this step.
Where it doesn't help: when an upper limit of the output size is known: use `h2o-046` (Size buffers from what you already know: per-use defaults, declared lengths, last capacity); room for that limit from the start was 1.01-1.25x faster than going on • when the first guess of the size is right: nothing is gained, 0.96-1.04x

### bun-044 — Cut an unfinished character off the end of a chunk so that the fast decoder can run
Lens: simd · Source: Bun
Principle: Chunks of a stream can end in the middle of a character. Look at the last three bytes at most, keep an unfinished character for the next chunk, and give the rest to the fast decoder for whole text.
Why it is faster: A fast decoder rejects a chunk that ends inside a character, and the slow path then has to decode all of it. The cut takes a few comparisons whatever the length. For long chunks of non-Latin text most chunks end this way.
Applies elsewhere: Web / backend: Decoding streamed responses. • Native / systems: File readers with fixed blocks, terminals. • Audio / DSP / graphics: Cut an incomplete sample frame off a block before a vector routine. • Embedded: Radio payloads that split a multi-byte value.
Watch out: A tail can be invalid instead of unfinished; only a tail that more input could complete may be held back. At the end of the stream a held tail is an error to report. The sample assumes valid input. Do not join the rest with the whole next chunk: that copies every chunk.
Seen in Bun: 684cf6178f 2026-12-07 the stream decoder finds the length of an unfinished tail before decoding, so that the vector library handles chunks that end inside any character. The message gives no figures.
Where it doesn't help: for ASCII text in chunks of 64 bytes: going byte by byte after a cut ran 1.16-1.25x faster; joining the rest with the next chunk was slower still • for ASCII text in larger chunks: it only tied with going byte by byte after a cut, 0.94-1.07x

### bun-053 — Move the state along and copy it only where a loop comes back
Lens: memory-layout · Source: Bun
Principle: An analysis over blocks of a program usually saves the state at the entry of each block, in case it is visited again. Only a block that a later one jumps back to can be, so move the state everywhere else.
Why it is faster: A copy per block costs memory in proportion to blocks times state, and long straight programs have many of both. Without copies one state wanders through. The result is the same because the saved states were never read.
Applies elsewhere: Web / backend: Workflow engines that save state for each step. • Native / systems: Data-flow analysis, regular expression engines, undo logs. • Audio / DSP / graphics: Render graphs: copy a target only if it is read again. • Embedded: Save a context only where a retry can return to.
Watch out: "Can be reached by a back edge" must include blocks inside a loop, not just its first block, if the method visits those again. The sample has a straight list of blocks and marks only jump targets. Tests should compare the output of both ways.
Seen in Bun: 2da1e61e28 2026-09-11 a compiler pass keeps copies only for blocks that a back edge reaches; two other places with quadratic memory are fixed as well. The message gives 979 to 49 MB for an expression of 400 terms and 1 GB to 84 MB for an array pattern of 300 elements, with byte-identical output.
Where it doesn't help: when about every second block is the target of a jump back: copying before every block into one shared array was up to 3.57x faster; with its own copies in one array too, this gave 0.98-2.02x

### bun-077 — Read into a fixed buffer first and ask for the file size only if it was full
Lens: io · Source: Bun
Principle: Loading a whole file often starts with a size query, although most files are small. Read into a buffer of fixed size first; a short read already holds the whole file and tells its length.
Why it is faster: Small files lose one system call, and the result can be allocated at its exact size. Large files pay one extra copy of the first piece, which is small beside the rest. The size query is only needed to allocate the large result.
Applies elsewhere: Web / backend: Template, configuration and static file loaders. • Native / systems: Compilers and search tools that open thousands of short files. • Audio / DSP / graphics: Presets and shader sources, which are nearly always a few kilobytes. • Embedded: Reading short status files of a Linux system, whose reported size is often 0.
Watch out: A short read means the end only for regular files. For pipes, sockets and special files keep reading until the read returns 0. A file that grows meanwhile gives the state at the time of the read. A 16 KB stack buffer is too much for threads with tiny stacks.
Seen in Bun: 781a392baa 2024-11-11 `fs.readFile` tries to read up to 256 KB before it asks for the size. • 363bdf5c6c 2025-02-22 the bundler's file reader reads into a 16 KB stack buffer first and asks for the size only when the content does not fit.
Where it doesn't help: for files of 40 to 90 KB, which do not fit the first buffer: asking for the size first ran 1.05-1.33x faster; at 1 MB it was a tie, 0.92-1.03x • when each small file is also opened and closed: the gain shrinks to 1.06-1.24x

### bun-093 — Reject poor matches with a bit-parallel common subsequence
Lens: compression · Source: Bun
Principle: The length of the longest common subsequence of two short words can be computed with one addition and a few bit operations per character. From it follows a lower limit for the edit distance, which removes most candidates.
Why it is faster: The usual table needs one cell for each pair of characters. Here a whole column fits in one machine word. The place masks of the searched word are built once for all candidates.
Applies elsewhere: Web / backend: "Did you mean" for commands, fields and routes. • Native / systems: Compilers, search in command palettes, duplicate detection. • Audio / DSP / graphics: Match preset or track names loosely. • Embedded: Tolerant matching of short received codes.
Watch out: The count equals the distance only if a replacement costs as much as a deletion plus an insertion. With cheaper replacements it is just a filter when the limits are chosen to fit, and the full calculation must follow. The sample uses the first case. Longer words need several machine words with carries. Compare the lengths first.
Seen in Bun: a8b4058065 2026-12-13 the search for a likely spelling builds masks for names of up to 64 ASCII characters and skips the full distance for candidates that hold too many unmatched characters, in place of a filter that compared only the sets of letters. The message gives no figure for this step.
Where it doesn't help: for a list of about 100,000 sorted words: use `tantivy-041` (Keep the automaton states of the shared prefix); an automaton that keeps the states of the shared prefix was 1.19-5.57x faster • when at most one change is allowed: comparing sets of letters as the filter was up to 1.7x faster

### bun-094 — Mark the usual case with a bit and store only the exceptions
Lens: compression · Source: Bun
Principle: Tables of related columns often change in step. Store the difference of one column, a bit per row that says whether the other column changed equally, and a value only where it did not.
Why it is faster: The usual row costs one bit instead of a byte or more for the second column. Blocks of 64 rows with an absolute start value allow binary search, and a lookup decodes one block at most. Less memory also means fewer cache misses.
Applies elsewhere: Web / backend: Time series, event logs, column stores. • Native / systems: Debug line tables, index files. • Audio / DSP / graphics: Automation curves, vertex indices. • Embedded: Sensor logs where most channels stay still.
Watch out: The masks fit the data they were chosen for; other data can grow. Every reader and writer must follow the same version of the format. Lookups become slower than in a plain array when all data is hot in the cache.
Seen in Bun: b2d3f5d5b5 2026-04-16 stores positions of generated code in this form while a program runs. The message gives 1.29 MB in place of about 11.3 MB for 563,000 entries, and a first error trace in a file of 150,000 lines in about 0.1 ms in place of about 5 ms. Two benchmarks of repeated traces got about 6 to 8% slower, a simple loop 19% faster.
Where it doesn't help: when only 10 or 75 of 100 steps are equal in both columns: reading two differences for each row ran 1.12-1.45x faster • when about 2 million rows are read: use `duckdb-070` (Bitpack integers with frame-of-reference and delta modes); packed differences were read at least 1.9x as fast as two numbers a row, this 1.01-1.18x at best • when tables are built more often than read: writing two differences for each row ran 1.05-1.56x faster
