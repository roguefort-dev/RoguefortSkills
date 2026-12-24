# Oxc — technique cards (18)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### oxc-NNN " oxc.md

### oxc-013 — Label strongly connected groups before searching for cycles
Lens: algorithms · Source: Oxc · Also: .NET
Principle: A search for cycles from every node walks shared parts of the graph again and again. First label each node with its strongly connected component, which takes one linear pass. A node alone in its group needs no search, and the other searches stay inside the group.
Why it is faster: A path that leaves the group can never come back, so everything outside is wasted work. Usually nearly all nodes are in no cycle and need only one look at the label.
Applies elsewhere: Web / backend: Detecting circular foreign keys or service dependencies. • Native / systems: Import cycles and recursive functions. • Audio / DSP / graphics: Dependency graphs of assets or shaders. • Embedded: Checking for loops in signal routing.
Watch out: The labels are valid only for the finished graph; an added edge can join groups. A node that refers to itself forms a cycle in a group of size one and needs its own test. Measured for this catalogue on a Ryzen 9 7900X: without any cycle a plain cycle test (esbuild-003) was 1.99-2.69x faster; keeping searches inside a group cost up to 1.49x without cycles or with small ones. Ordinary nodes that reach the same set of special groups can then be joined as well, which leaves fewer links to compare.
Seen in Oxc: 740adecce9 2026-12-02 Computes the components while linking modules. For one large project the message gives 15.09 s before this series, 2.39 s with its predecessor and 1.61 s with this change. • 79ddb181ce 2026-07-28 An earlier step: tests once per file whether any cycle exists. The message counts 78,760 walks, 98% of them without a result. • Also seen in .NET (dotnet-046): 06def44bd6 2014-05-01 For the exchange with another collector, mono computes which bridge objects reach which others. A new method, selectable at first and the default on Android since July 2016, finds cycles in one walk and gives nodes that reach the same bridges a common "colour". Any number of ordinary objects between bridges then becomes a single node. • f3ae0dae6f 2016-08-19 Looks for existing colours to reuse for large sets as well. For more than three members it compares the hash and the size only. A false match keeps memory alive longer, and a value mixed into the hash changes on each run, so that the error does not repeat.

### oxc-016 — Compute the column only for the last line of a chunk
Lens: laziness · Source: Oxc
Principle: If only the position at the end of a piece of output is needed, the columns of all complete lines in it are irrelevant. Count the line breaks, remember the last one, and measure only the text after it.
Why it is faster: Finding line breaks is a byte search that can run at full speed. The expensive part, converting between text encodings, applies to the tail only.
Applies elsewhere: Web / backend: Progress positions in streamed output. • Native / systems: Editors and terminals that need the cursor after a paste. • Audio / DSP / graphics: Loop position after a block of samples that wraps several times. • Embedded: Cursor tracking on a character display.
Watch out: If someone does need positions in the middle, record them while writing. Define which characters end a line and use the same set everywhere. Measured for this catalogue on a Ryzen 9 7900X: 0.97-1.05x on plain pieces of 12 bytes; with line breaks a search from the back was 0.94-2.05x its speed at 200 bytes and 1.95-13.1x from 4 KB on
Seen in Oxc: ed8ff7df5a 2025-09-22 Unrolls the scan in batches of 32 bytes. The message reports 3 to 8% on the author's machine; a later commit replaced this loop by a word scan. • b7f5c63833 2024-03-04 Spins through the bytes for the last line break while building source maps and converts only the last line, with a separate path for ASCII.

### oxc-018 — Record problems as small codes and write the message at the end
Lens: laziness · Source: Oxc
Principle: While processing, store only a code and the positions of a problem. Build the message, the labels and the help text once at the end, for the problems that are still valid.
Why it is faster: Hot functions no longer carry the code that formats messages, nor room for a large error value in their results and frames. Attempts that are undone cost no text at all.
Applies elsewhere: Web / backend: Validation with many possible findings per request. • Native / systems: Compilers, linters and query planners. • Audio / DSP / graphics: Import tools that report missing resources. • Embedded: Event codes with parameters, translated to text on the host.
Watch out: Whatever the message needs must still be available at the end, so store positions rather than references to temporary data. The codes and their texts must stay in step. Measured for this catalogue on a Ryzen 9 7900X: only 0.97-1.08x when no errors occur and undone attempts already use checkpoints
Seen in Oxc: bcc9de077e 2026-07-19 Keeps errors of the parser as plain values and turns them into diagnostics once at the end. The message says that the size of the fatal error falls from about 150 to 72 bytes. • fb1edf17a5 2026-07-13 Computes the range for fixing a comment only after the comment has turned out to be a directive. The message measures 91.96 against 8.90 ms on a file with 10,000 comments on one line, and 4% on one with 30,000 short lines. • 055a7accb3 2026-03-29 Stores only the start of a modifier and derives its end when an error needs it. • ddfa343475 2024-07-11 Uses constant messages without copying them into allocated text.

### oxc-027 — Decode the text once and cut the small strings out of it
Lens: caching · Source: Oxc
Principle: When thousands of names are slices of one source text, decode the text once and take substrings by byte position. This works where bytes and characters count alike. A version of the text with one character per byte keeps byte positions valid everywhere, as long as the slice itself is ASCII.
Why it is faster: A substring is a small object that points into the large string, made without a call into the decoder. Remembering the first and the last unusual byte of the file turns the test into one or two comparisons for most strings.
Applies elsewhere: Web / backend: Tokenisers, CSV readers and template engines in managed languages. • Native / systems: Symbol names that point into the mapped file. • Audio / DSP / graphics: Metadata readers that keep one copy of the text block. • Embedded: Parsing configuration text without copying the values.
Watch out: A short substring keeps the whole text alive in memory. The version with one character per byte must be made with a true one-to-one conversion; the usual label for it can select a different, slower encoding. Measured for this catalogue on a Ryzen 9 7900X: cut names keep the whole text alive: 100 kept names held 305,464 for 6,056 bytes
Seen in Oxc: b72bec4d78 2026-12-14 Passes the last non-ASCII byte too, so that a single comparison suffices for ASCII files. Decoding time changed by -14.0% to +0.5% over seven files. • 012c924a04 2026-04-03 Decodes the source also as one character per byte, so that ASCII slices after an unusual character can be cut from it as well. • a24f75e9e8 2026-03-30 Looks for the first non-ASCII byte and cuts all strings before it from the source text. The message found one such character at position 2.1 million of 2.9 million in a large file, which had switched off the fast path for all of its about 148,000 strings.

### oxc-035 — Look up the binding strength in a table that covers every token
Lens: lookup-tables · Source: Oxc
Principle: After each operand, an expression parser asks whether the next token is an operator that binds tightly enough. Give every token kind an entry, with zero for all that are no operators, and answer with one lookup and one comparison.
Why it is faster: The most frequent answer is "no operator". A chain of tests or a sparse switch reaches it last; the table treats all kinds alike and combines two questions in one comparison.
Applies elsewhere: Web / backend: Rule tables for filters or permissions by type. • Native / systems: Expression parsers and formatters. • Audio / DSP / graphics: Priority tables for voices or layers. • Embedded: Command tables with a default for unknown codes.
Watch out: Right-associative and combined operators need an extra rule after the lookup. Generate the table from the list of kinds, so that a new kind cannot shift the entries. Measured for this catalogue on a Ryzen 9 7900X: a compiler's match over the kinds was slower (0.31-0.93x), but range numbers with a short table reached 1.11-2.81x
Seen in Oxc: fb74db26d0 2026-12-04 Looks up the precedence once in the printer and derives the next lower one from it, instead of several lookups. • bdebc96b72 2026-12-04 Skips the call for the rest of a binary expression if the next operator cannot bind. • 2783295639 2026-06-12 Uses a table of 256 entries for the precedence. The message gives about 1.3% for one TypeScript file.

### oxc-045 — Switch to a simpler loop as soon as a question is answered
Lens: branching-fast-paths · Source: Oxc
Principle: A scan often answers a yes/no question on the way, such as whether the text contains a line break. After the first "yes" the answer is final. Leave the loop and continue with one that no longer looks for it.
Why it is faster: The second loop has fewer reasons to stop. It can use a search for a single pattern and does not return to the general code at every line.
Applies elsewhere: Web / backend: Validation that needs only the first violation. • Native / systems: Flag-gathering loops in compilers. • Audio / DSP / graphics: Clipping detection: stop testing after the first clipped sample. • Embedded: Parsing a frame in which an optional field can appear only once.
Watch out: Two loops mean two places to keep correct. If the answer usually comes at the very end or never, the second loop hardly runs. Measured for this catalogue on a Ryzen 9 7900X: 0.74-1.38x on one line or with a late break; with a star on each line it gave 1.09-2.33x, searching star and slash at once 2.37-12.7x
Seen in Oxc: 24ded3cb15 2024-02-28 Uses a library search when only one pattern is left. The message says that the benchmarks do not show it. • 383f5b3081 2024-02-11 Searches a multi-line comment for its end or a line break, and after the first line break only for the end. • 8376f15b9a 2024-02-09 Gives the whitespace after a line break its own path, since indentation usually follows there.

### oxc-049 — Remember the next special position and take the short way before it
Lens: branching-fast-paths · Source: Oxc
Principle: If special items such as comments are rare and come in order, keep the position of the next one. A node that ends before this position cannot be affected and takes the plain way after a single comparison.
Why it is faster: Several searches with an empty result are replaced by one comparison that is easy to predict. The cost of the special items is paid only near them.
Applies elsewhere: Web / backend: Merging rare overrides into a sorted stream. • Native / systems: Attaching comments or annotations to a tree. • Audio / DSP / graphics: Applying automation events between audio blocks. • Embedded: Handling timers: compare with the next deadline only.
Watch out: The limit must include every place that a special item can belong to, also just behind the node. The position must be moved forward each time an item is consumed. Measured for this catalogue on a Ryzen 9 7900X: with a comment for every 2 nodes it gave only 1.56-2.18x with searches behind the test, but 8.14-14.5x with one moving cursor
Seen in Oxc: d80d731251 2026-11-16 Decides with one comparison of offsets whether a comment has already been seen; between 0.76 and 2.04% fewer instructions. • a342f7e91a 2026-10-14 Prints nodes without comment handling when no comment is near. The message counts 98% of the nodes as such and gives 5.2% fewer instructions and 4.7% fewer cycles. • 71a40a222f 2024-12-13 Tests in the printer whether there are any comments at all.

### oxc-058 — Align the block so that half an address is already the offset
Lens: cpu-microopt · Source: Oxc
Principle: If a block of up to 4 GiB starts at a multiple of 2^32, the low 32 bits of any address inside it are its offset from the start. A reader without 64-bit integers can use stored addresses directly.
Why it is faster: The conversion from address to offset disappears: no 64-bit subtraction, no big-number type, one load instead of two. If offset zero is never used, the test for a missing child needs only the low half as well.
Applies elsewhere: Web / backend: Reading native structures from JavaScript. • Native / systems: Heaps with 32-bit compressed pointers. • Audio / DSP / graphics: Tagging buffers by the high half of the address. • Embedded: Placing tables at 256-byte or 64 KiB boundaries so that the low bits are the index.
Watch out: Most systems do not hand out such alignment directly, so request more and trim. An offset read this way says nothing about a wrong block, so check in debug builds that the high half matches. Measured for this catalogue on a Ryzen 9 7900X: only 0.71-1.19x (middle 1.18x) against subtracting the low halves of two addresses, which needs no aligned block
Seen in Oxc: c36aac2626 2026-12-15 Tests only the low half for "nothing", after a preceding change had ensured that it is never zero for a valid address. Decoding time changed by 0 to -2.5% on six files; the message calls the result for a seventh one unclear. • 704350a4f0 2025-07-09 Obtains such blocks by asking for 4 GiB with an alignment of 2 GiB and using the half that starts at a multiple of 4 GiB.

### oxc-060 — Read hexadecimal, octal and binary numbers with shifts
Lens: cpu-microopt · Source: Oxc · Also: V8
Principle: For a base that is a power of two, each digit contributes a fixed number of bits. Collect them with shifts in an integer and skip separators in the same loop. Convert once at the end if another type is needed.
Why it is faster: A shift and an OR take the place of a multiplication and an addition in floating point, which depend on each other for several cycles per digit. No copy without separators is needed.
Applies elsewhere: Web / backend: Parsing ids, colours and hashes. • Native / systems: Assemblers, object files and configuration. • Audio / DSP / graphics: Colour values and bit patterns in presets. • Embedded: Hexadecimal records for firmware updates.
Watch out: The integer overflows for long numbers, so limit the number of digits and use a general method beyond it. The snippet relies on the ASCII codes of valid hexadecimal digits. Measured for this catalogue on a Ryzen 9 7900X: eight digits in a word (simdjson-089) were 1.70-3.16x faster with separators in at most a tenth of the numbers, 0.76-0.97x with separators in all. For numbers of any length, fill the words from the last digit upwards.
Seen in Oxc: a8dc4f34b2 2024-07-15 Skips numeric separators while reading the digits instead of removing them first. • 27030b9eb4 2024-05-17 Uses shifts for hexadecimal, octal and binary literals instead of floating-point multiply-add. • Also seen in V8 (v8-207): cd5f286d67 2021-09-08 Reading long numbers whose base is a power of two puts the bits directly in the right places, without multiplications.

### oxc-074 — Fold upper and lower case before a range test in lanes
Lens: simd · Source: Oxc
Principle: Letters of both cases differ in one bit. Set this bit in all lanes, subtract the first letter, and one unsigned comparison covers both ranges. Combine the classes into a bit mask and take the position of the first zero.
Why it is faster: A class with five ranges shrinks to a few operations without branches, applied to 16 bytes at once. The length of the run comes from one count of trailing ones.
Applies elsewhere: Web / backend: Validation of tokens, identifiers and base-64 text. • Native / systems: Lexers and word-boundary search. • Audio / DSP / graphics: Checking blocks of 8-bit samples or pixels against a range. • Embedded: Classifying characters without a 256-byte table.
Watch out: Setting the bit also maps a few other characters onto each other, for example "@" and the backquote, so check the borders of the range. Very short runs may be faster in a table loop. Measured for this catalogue on a Ryzen 9 7900X: 0.92-1.06x in minified code and tables of numbers, 1-1.17x with long comments or strings
Seen in Oxc: fdb3a8b268 2026-12-17 Finds the end of identifiers 16 bytes at a time with a folded range test and a bit mask. The message reports 5.12% less time (geometric mean of five files), and 22 of 25 files faster in a wider run. • 050d132811 2026-10-30 Tests characters that differ in only one bit together with one AND and one comparison in the separate lexer crate.

### oxc-087 — Keep all columns of a table in one allocation
Lens: memory-layout · Source: Oxc
Principle: Tables that store each field in its own array often keep one growable list for each. These lists always have the same length. Put the columns behind each other in one block, with one length and one capacity.
Why it is faster: Adding a row tests the capacity once, and growing allocates once. The table itself shrinks to a pointer and two numbers, while each column stays continuous.
Applies elsewhere: Web / backend: Column blocks in analytic queries. • Native / systems: Symbol, scope and node tables. • Audio / DSP / graphics: Entity components and particles. • Embedded: Sensor logs with several channels in one buffer.
Watch out: Columns of different types need correct alignment, so sort them by descending size or pad. Growing has to move every column to its new offset. A column cannot be handed out as an independent list. Measured for this catalogue on a Ryzen 9 7900X: 0.80-0.86x when one table grows to a million rows; whole rows at random were 1.21-1.86x faster in a list of records
Seen in Oxc: 5b90d46391 2026-02-12 Stores the three columns of the scope table in one allocation: 24 instead of 72 bytes for its description, and one test of the capacity for each new row. • 75c9ff6e0f 2023-05-21 The much older step from one list of records to separate lists for each field.

### oxc-090 — Store a checkpoint per block instead of an entry per line
Lens: memory-layout · Source: Oxc
Principle: To convert offsets into line numbers, store the number of lines before each block of 1 KiB. A query takes the checkpoint of its block and counts the line breaks from there to the offset.
Why it is faster: The table has a fixed small size relative to the text, and the block is found by a shift instead of a binary search. Counting at most 1,023 bytes is fast, since it can be done in bulk.
Applies elsewhere: Web / backend: Paging in large logs and text files. • Native / systems: Editors, source maps and diagnostics. • Audio / DSP / graphics: Seek tables for compressed audio and video. • Embedded: Rank queries on bit maps in flash memory.
Watch out: Many queries in the same block scan the same bytes again; sort them or keep the last result. A line break of two characters can lie across the border of a block. The block size decides between memory and time. Measured for this catalogue on a Ryzen 9 7900X: 0.44-1.61x with a question for every 20 bytes, 0.03-0.09x in minified text; for near or rising questions esbuild-004 was 0.98-3.18x its speed
Seen in Oxc: 28e3f0971d 2026-12-18 The step before: builds the index only as far as positions have been requested. • 041ec22030 2026-12-18 Stores the line number and the start of the line once per 1 KiB. The message notes that this trades memory for scanning up to 1,023 bytes at each query.

### oxc-096 — Rebuild a value in its place without a stand-in
Lens: allocation · Source: Oxc
Principle: To wrap a node in another one, the old node has to leave its slot first. Filling the slot with a dummy meanwhile creates waste in an arena. Offer one operation that reads the slot, runs a function on the old value and writes the result back.
Why it is faster: It saves the creation of the dummy, its memory, which an arena does not give back before the end, and one write. The slot is written once with its final value.
Applies elsewhere: Web / backend: Updating nested immutable state through a function instead of a temporary empty object. • Native / systems: Tree rewrites in compilers and query planners. • Audio / DSP / graphics: Swapping an effect in a chain for a wrapper around it. • Embedded: State machines whose states own resources.
Watch out: Between read and write there are two owners of the value. If the function can fail and somebody can look at the slot afterwards, the value would be used twice, so the failure must end the program or restore the slot. Measured for this catalogue on a Ryzen 9 7900X: 0.94-1.24x when a walk over the nodes follows, and 0.41-1.36x (middle 1.18x) with 1 or 10% of the slots wrapped
Seen in Oxc: c35d8abb24 2026-07-17 Moves the path for a panic inside the function out of line and marks it cold. • b227a069a5 2026-07-09 Uses the operation in the minifier. • 7db7a29aab 2026-07-05 Adds a trait that replaces a node in place. The message explains that the older pattern wrote a dummy node which was cut off from the tree at once but stayed in the arena.

### oxc-114 — Run independent steps of an automatic build side by side
Lens: scheduling · Source: Oxc
Principle: Look at which steps of a build job need the results of others. Start those that do not at the same time, and move long checks that nobody waits for into a job of their own.
Why it is faster: Downloads and installations mostly wait for the network, so they overlap well. The time until the result is that of the longest chain, not the sum of all steps.
Applies elsewhere: Web / backend: Service pipelines with tests, images and scans. • Native / systems: Release builds for several platforms. • Audio / DSP / graphics: Asset conversion beside the compilation. • Embedded: Firmware builds for several boards.
Watch out: Steps that write to the same folder or cache must stay in order. A new job repeats the set-up and occupies another machine, so very short steps are not worth it. Measured for this catalogue on a Ryzen 9 7900X: a separate job for the documents cost 1.35-1.66x the machine time of the chain in a computed model; very short steps saved only 0.7-2.2 of 23.2 seconds
Seen in Oxc: 17a3aad5a7 2026-10-09 Runs independent set-up steps in parallel; the message gives 51 s instead of 75 to 78 s for one job. Steps that share a cache stay in order. • eae3461d1f 2026-03-22 Moves the build of the documentation into its own job, which saves about 84 s in the lint job according to the message. • 82a136f775 2026-03-20 Parses the source files of the code generator in parallel.

### oxc-116 — Ask for the few possible file names instead of listing the folder
Lens: io · Source: Oxc
Principle: To find out whether a folder contains one of a few known files, ask the file system for these names. List the folder only when one of them exists and the exact spelling matters.
Why it is faster: The cost of listing grows with the number of entries, and folders with packages can have thousands. A query for a missing name is short, and in most folders all names are missing.
Applies elsewhere: Web / backend: Looking for index or override files. • Native / systems: Finding configuration and project files. • Audio / DSP / graphics: Checking for replacement assets. • Embedded: Looking for an update file on a card.
Watch out: With many possible names, or if the folder is listed anyway, one listing is cheaper. File systems that ignore upper and lower case can report a differently spelled name. Measured for this catalogue on a Ryzen 9 7900X: 0.53-0.6x in folders of 3 or 30 files when one of two names exists, 0.22-0.35x with ten names; 0.18-1.02x if the list is needed anyway
Seen in Oxc: 4dc97ccd26 2026-11-26 Uses the same function in the other places. According to the message, a query for a missing file costs about a tenth of a listing or less. • 54de365fda 2026-11-26 Tests the names of configuration files before listing the folders above a file. The message gives 80 to 85 and about 2 ms for one repository, and 110 to 128 and 16 to 18 ms for another.

### oxc-120 — Read a field of a many-shaped object once
Lens: platform · Source: Oxc
Principle: In JavaScript engines, reading a property is fast if the place in the code has seen few object shapes. Where it has seen many, each read is a search. Read the field once into a local variable, and pass the value along to functions that need it again.
Why it is faster: The engine does not remove the second read by itself, because it cannot prove that nothing changed. A local variable is a register.
Applies elsewhere: Web / backend: Tree walkers, schema validators and state reducers in JavaScript. • Native / systems: Virtual calls or map lookups whose result is constant within a function. • Audio / DSP / graphics: Uniform or parameter lookups by name inside a loop. • Embedded: Reading a volatile register once per decision.
Watch out: The copy goes stale if the object changes in between. Where only one or two shapes occur, there is nothing to gain. Measured for this catalogue on a Ryzen 9 7900X: 0.99-1.00x with 1 to 4 shapes
Seen in Oxc: ff5eae8c5f 2026-10-12 Stores the type of nodes that can have many shapes in a local variable in the statement printer. The message says that V8 does not cache the result of such reads. • 3d2f93f87c 2026-10-08 Passes the type of the left operand on to the function for binary expressions, so that the common case reads it once instead of twice.

### oxc-121 — Give every object all of its fields from birth
Lens: platform · Source: Oxc
Principle: JavaScript engines generate fast code for objects that share one shape. A field that is added later, or deleted, gives the object a new shape. Declare a field for the cached value at creation and set it later.
Why it is faster: Code that meets one shape reads a field at a fixed offset. With several shapes it has to compare, and beyond a few it falls back to a search. A constructor also lets the engine reserve room for all fields inside the object.
Applies elsewhere: Web / backend: Records, view models and tree nodes in JavaScript. • Native / systems: Classes in dynamic languages with inline caches. • Audio / DSP / graphics: Scene objects in browser games. • Embedded: Scripting layers on devices, where memory per object matters.
Watch out: Each additional field costs memory in every object, so do this for fields that are often used. The behaviour depends on the engine and its version; measure in the one you ship on. Measured for this catalogue on a Ryzen 9 7900X: 0.68-1.58x in time (middle 1.35x), and 57 for 51 bytes per object when few objects need the late field
Seen in Oxc: 8741b776d1 2026-12-14 Does the same for tree nodes. The message gives 160.0 instead of 231.2 microseconds per file for decoding plus rules that read positions, and 106.3 instead of 154.8 for decoding alone. • 481b638b70 2026-10-29 An intermediate step that changed how nodes get their prototype: 0.91 s instead of 4.49 s for decoding 15,122 files. The class replaced it. • 77f1c719ce 2026-03-03 Makes tokens instances of a class with a private field for the cached position. Before, the added property had to be deleted for reuse, which put the object into a slow dictionary mode. • 31766fdefe 2025-10-13 An earlier step that moved the getter from each node to the prototype; the message says that this reduced its cost from about 300% to around 20%.

### oxc-123 — Keep numbers in the integer type that the engine handles best
Lens: platform · Source: Oxc
Principle: JavaScript engines handle small signed integers directly, while an unsigned 32-bit result may need a wider representation. If a limit on the input keeps all values below 2^31, use signed views and the signed shift.
Why it is faster: The engine then knows from the operation itself that the result is a plain small integer. It can drop range checks and never has to put the number into a heap object.
Applies elsewhere: Web / backend: Index arithmetic and parsers in JavaScript. • Native / systems: Compilers to JavaScript that choose operators. • Audio / DSP / graphics: Canvas and audio code with typed arrays. • Embedded: Choosing the native word size for loop counters.
Watch out: The limit must be enforced where the input arrives, because a larger value silently becomes negative. Measure it in the engine that you use. Measured for this catalogue on a Ryzen 9 7900X: 1.05-1.08x in searches of 10,000 entries or more, 0.98-1.01x for values collected in a list
Seen in Oxc: c0278abf55 2026-04-07 Reads offsets from a signed view of the buffer, whose 2 GiB size keeps every offset positive. • 43482c7bb1 2026-04-07 Uses the signed shift in binary searches. The message argues that the source is limited to 1 GiB, so that a sum of two offsets stays below 2^31.
