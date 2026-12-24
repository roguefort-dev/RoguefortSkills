# RE2 — technique cards (58)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### re2-NNN " re2.md

### re2-001 — Evaluate one representative per equivalence class and share the answer
Lens: algorithms · Source: RE2 · Also: libjxl, Vectorscan
Principle: When a loop runs over a whole domain but the function only depends on the class of each element, compute once per class. Find a representative of each class first, then loop over representatives.
Why it is faster: Work drops from the size of the domain to the number of distinct behaviours. The function being skipped is usually the expensive part, while finding representatives is one cheap pass.
Applies elsewhere: Web / backend: Evaluate a feature flag or price rule once per segment, not per user. • Native / systems: Exhaustive testing and table generation: enumerate classes, not raw values. • Audio / DSP / graphics: Compute a gain or colour transform once per palette entry and map pixels. • Embedded: Generate calibration tables only at the distinct ADC steps in use.
Watch out: The classes must be at least as fine as what the function observes. If a new rule looks at more detail than the class map does, results go silently wrong. When a table is built, invert the mapping and add all members of a class to the result in one step.
Seen in RE2: 8e007b1 2017-06-20 Building every DFA state now tries one input byte per class rather than all 257 inputs for each state. • Also seen in libjxl (libjxl-035): 52aaea503e 2025-05-12 The search for the filter sharpness evaluated a logarithm for each 8x8 block. It now fills a table for 3x3x3 combinations of neighbour and own value. The message puts it as 27 logarithms and not one for every 64 pixels. • Also seen in Vectorscan (vectorscan-043): 6898dc9864 2016-03-04 Uses the classes in the search for skip schemes. • 3b392d6b70 2017-08-11 Did the same for the extension of paths ("make extend() faster"), with a hash map in place of an ordered one.

### re2-002 — Stop reading as soon as the answer can no longer change
Lens: algorithms · Source: RE2 · Also: Tantivy, QuestDB, Lucene, Vectorscan
Principle: Identify states from which every continuation gives the same result, such as "already failed for good" or "matches whatever follows", and leave the loop when one is reached. The result must be computable without the rest of the input.
Why it is faster: The remaining input costs nothing instead of one step per element. Detecting such states is done once when the state is built, so the check in the loop is a comparison with a constant.
Applies elsewhere: Web / backend: Stop validating a request body once it is certain to be rejected. • Native / systems: Short-circuit policy evaluation, constraint checks and checksum comparison of known-bad data. • Audio / DSP / graphics: Skip the rest of a mix when the envelope is at zero and cannot rise. • Embedded: End a sensor debounce or frame parser on an unrecoverable error.
Watch out: If the caller also needs the position of the end, or side effects such as consuming the stream, those still have to be provided. Over sorted keys, one settled state also answers the whole run of following keys that share the prefix. A distinct count over a coded column is final once all codes were seen; test this once per block. For input in pieces, store the finding as a flag in the state, so that later pieces return at the first test.
Seen in RE2: 0a38cba 2010-03-02 The first release has a dead state, which ends the search at once, and a full-match state for "matches everything from here on", recognised through a dedicated instruction for the trailing any-byte loop. • f33e706 2016-03-15 Adds a benchmark for that match-everything case. • Also seen in Tantivy (tantivy-030): 6c311b311d 2026-09-24 Uses the always-match hint of the automaton in the streamer. The changelog reports up to 2x for the series of streamer changes. • 2bb52f1460 2026-09-23 Moved branches that depend on the kind of query behind compile-time parameters, so plain range scans carry no automaton checks. • Also seen in QuestDB (questdb-029): dad03b6cc9 2023-11-20 Added an early exit to aggregate functions and used it for `count_distinct` over a dictionary column: the scan stops when the number of values equals the size of the dictionary. • Also seen in Lucene (lucene-014): f6e694652c 2026-11-19 The walk over the term dictionary finds accepting states that loop to themselves on the whole alphabet, and takes terms below them directly. Prefix queries, term ranges and custom automata gain. • Also seen in Vectorscan (vectorscan-052): 9e9bb6a960 2016-02-02 Packs the flags of a stream into one status byte that is copied between stream and working memory. • bbd64f98ae 2017-01-31 Marks streams as exhausted when no group is active and there is no other way to report. The message says that this allows "to stop maintaining the history buffer on subsequent stream writes" and that before it happened in fewer cases. • Also seen in Vectorscan (vectorscan-053): 8e4c68e9df 2016-05-19 Reports a literal that must be at the end of the data when it occurs, where possible, "rather than setting a state bit and waiting for EOD processing".

### re2-003 — Read a property off the high-level description instead of probing the compiled form
Lens: algorithms · Source: RE2
Principle: Facts such as "every match starts with this literal" are plain in the original tree and buried in the lowered machine. Compute them once while both exist, and store them with the compiled object.
Why it is faster: Rediscovering the fact from low-level code needs an exploration of its states and usually finds a weaker version. The source form gives it in a short walk, and often a stronger one, such as a whole prefix rather than one byte.
Applies elsewhere: Web / backend: Take index hints from the parsed query, not from the execution plan. • Native / systems: Have the front end pass alignment, range and aliasing facts to the back end. • Audio / DSP / graphics: Derive buffer sizes and latencies from the graph before it is flattened. • Embedded: Generate constants and masks from the protocol description at build time.
Watch out: The two analyses can differ at the edges, for example with case folding or empty matches. Compare against brute force before removing the old one.
Seen in RE2: 5ff625f 2016-05-13 Moves the first-byte analysis from each engine into the program object so it is done once. • 209319c 2020-04-23 Computes it eagerly at compile time, removing a once-guard. • 75220ad 2020-05-11 Replaces the 60-line walk over instructions with the required prefix taken from the regular expression tree. • 4cd7d37 2020-05-11 Adds the tree query that returns the required prefix of an unanchored pattern. • 1956725 2020-05-15 Computes the prefix only for forward programs, the ones that use it.

### re2-005 — Find where the answer is with a cheap pass, then run the expensive pass only there
Lens: algorithms · Source: RE2
Principle: If a fast algorithm can decide whether and where a result exists but not its full detail, run it first. The detailed algorithm then processes only the narrowed span, and nothing at all for negatives.
Why it is faster: Most inputs or most of each input are irrelevant, and the cheap pass discards them at its own speed. The expensive cost scales with the match length instead of the input length.
Applies elsewhere: Web / backend: Fetch ids from an index, then load full records only for the page shown. • Native / systems: Bounding-box or checksum tests before exact comparison. • Audio / DSP / graphics: Coarse onset or motion detection before precise analysis. • Embedded: Wake on a threshold comparator, then sample at full rate.
Watch out: The cheap pass must agree with the expensive one about the bounds, including context at the edges. When nearly everything matches and is short, the extra pass is overhead.
Seen in RE2: 0a38cba 2010-03-02 The first release runs the DFA to reject non-matching text and to find the overall match bounds, then runs a capture-capable engine only on that span, anchored at both ends. For short texts and one-pass programs it skips the first step, since the detailed engine is fast enough.

### re2-006 — Run a mirrored scan backwards to find the end you are missing
Lens: algorithms · Source: RE2
Principle: A forward scan that keeps only a state can tell where a match ends but not where it began. Build the mirrored machine and run it backwards from the known end. If a pattern is tied to the end of the data, only the backward scan is needed.
Why it is faster: Tracking possible starting points during the forward scan needs per-thread storage. Two simple linear scans at table speed are much cheaper. For end-anchored patterns the backward scan inspects only the tail.
Applies elsewhere: Web / backend: Read a log or paginated list from the newest end when the query concerns recent items. • Native / systems: File-extension and suffix rules, trailing-delimiter trimming, footer-first file formats. • Audio / DSP / graphics: Trim trailing silence from the end rather than measure the entire clip. • Embedded: Search flash for the last valid record from the top down.
Watch out: The reverse machine doubles compile cost, so build it only when needed. Direction-dependent rules such as priorities and multi-byte units must be mirrored correctly.
Seen in RE2: 0a38cba 2010-03-02 The first release compiles a reversed program, scans forward for the end of the match, then backward from there for its start. • 05faa8d 2020-01-31 For patterns anchored at the end of the text, skips the forward scan and runs only the reverse one.

### re2-007 — Compare the fixed prefix directly and run the general machinery on the rest
Lens: algorithms · Source: RE2 · Also: Vectorscan
Principle: When a rule begins with a constant at a known position, strip it from the rule at build time. At run time compare it as a block and hand only the remainder to the interpreter.
Why it is faster: A block compare handles many bytes per step and rejects most non-matching input before any state is set up. The interpreted part also becomes smaller.
Applies elsewhere: Web / backend: Match the static part of a route or key before the parameterised part. • Native / systems: Magic numbers and version bytes ahead of a full parser. • Audio / DSP / graphics: Check a fixed file or frame header before decoding. • Embedded: Compare address and command bytes in the interrupt handler, parse later.
Watch out: The remainder must still see the right context: positions reported to the caller and rules such as "start of text" refer to the original input. A part of fixed length in front of a string can be tested backwards, class by class, after the string was found.
Seen in RE2: 0a38cba 2010-03-02 The first release extracts a required literal prefix from patterns anchored at the start, compiles only the suffix, and checks the prefix with memcmp or a case-insensitive compare before searching. • Also seen in Vectorscan (vectorscan-029): 4d7469392d 2016-05-13 Makes such checks cheaper with word compares. • cdaf705a87 2016-06-16 Finds more prefixes that can be turned into checks of nearby bytes.

### re2-009 — Detect inputs that need no search and run them on a single track
Lens: algorithms · Source: RE2
Principle: A general solver tracks many possibilities at once. If analysis at build time shows that each input symbol leaves exactly one possible continuation, use a machine with one current state that records results as it goes.
Why it is faster: The general method keeps a list of active threads, each with its own copy of results. The deterministic form needs one state and one result array, so each step is a table load plus an occasional store.
Applies elsewhere: Web / backend: Recognise single-shard or single-key queries and skip the distributed planner. • Native / systems: LL(1) grammar parts need no backtracking; monomorphic call sites need no dispatch. • Audio / DSP / graphics: A graph that is a simple chain needs no scheduler. • Embedded: Replace a general protocol engine by a fixed sequence where only one is legal.
Watch out: The analysis has its own cost and can be large for big inputs, so cap it. It must be conservative: one missed ambiguity gives wrong answers.
Seen in RE2: 0a38cba 2010-03-02 The first release includes a one-pass engine for programs where it is always clear which alternative to take. A comment puts the NFA at about 1/20 of PCRE's speed and says one-pass programs run at about the same speed as PCRE. • 5835165 2016-07-22 Later stops reserving the worst-case table when checking whether a program qualifies.

### re2-010 — Make backtracking linear with one visited bit per state and position
Lens: algorithms · Source: RE2 · Also: Oxc
Principle: If the outcome from a (state, position) pair does not depend on how it was reached, exploring it twice is wasted. Mark pairs in a bitmap and skip any already seen. Keep the bitmap across starting positions, since a pair that failed once fails again.
Why it is faster: Naive backtracking can revisit the same pair exponentially often. With the bitmap the work is at most states times positions, at one bit each. Clearing the bitmap is a fixed cost, so the method suits small products.
Applies elsewhere: Web / backend: Memoise failed (rule, input position) pairs in validators and routers. • Native / systems: Packrat-style parsing, graph search, constraint solvers. • Audio / DSP / graphics: Mark visited (cell, direction) pairs in flood fill and path tracing. • Embedded: Replace recursion depth risk by a small bitmap plus an explicit stack.
Watch out: Captured values must not influence whether a pair can succeed; back-references do, and break the scheme. Cap states times positions, since clearing the map dominates short searches.
Seen in RE2: 0a38cba 2010-03-02 The first release has this engine in re2/bitstate.cc for small programs and texts. A comment notes that the bitmap is not cleared between starting points, because a state already explored without success need not be tried again. • a5c78ae 2020-04-19 Uses 64-bit words for the bitmap. • Also seen in Oxc (oxc-028): 414532b1d0 2026-11-17 Remembers failed attempts at type arguments by position and context. For two constructed inputs the message reports about 234 to 0.10 ms and about 3.25 s to 24 microseconds. Ordinary files change by -1.84 to +0.16%.

### re2-011 — Record visits only where paths can meet again
Lens: algorithms · Source: RE2
Principle: In a graph walk with a visited set, a node that has a single way in cannot be reached twice unless its predecessor is. Only nodes with several ways in need the test, so give just those a dense number and a bit.
Why it is faster: Straight-line stretches run without touching the bitmap, which saves a read-modify-write per node, and the bitmap itself shrinks to the number of merge points. Fewer bits also mean larger inputs fit under the same size cap.
Applies elsewhere: Web / backend: Deduplicate jobs only at fan-in nodes of a workflow graph. • Native / systems: Garbage-collector marking, taint analysis; compiler passes working on block heads. • Audio / DSP / graphics: In a node graph, cache results only for nodes with several consumers. • Embedded: Smaller marker arrays let a checker fit in RAM.
Watch out: "Only entered at the head" must be an invariant of the builder. Assert it in debug builds, as RE2 does.
Seen in RE2: f03adb8 2019-03-11 Skips the bitmap test when execution merely continues within the same instruction list. • ca3d853 2019-03-11 Removes another redundant test at push time on the same day. • 5a982a6 2019-03-14 Sizes the bitmap by lists rather than instructions, with 16-bit dense list numbers for programs of up to 512 instructions.

### re2-012 — Test a candidate against the next input before queueing it
Lens: algorithms · Source: RE2
Principle: In a step-by-step simulation, most queued candidates may die at the very next element. If that element is already known, test it when producing the candidate and queue only survivors.
Why it is faster: A dropped candidate costs one comparison instead of an insert, a reference count and a later removal. Shorter queues make every following step cheaper.
Applies elsewhere: Web / backend: Filter messages at the publisher when the subscriber's predicate is known. • Native / systems: Check visibility or validity before pushing onto a work queue; push predicates below joins. • Audio / DSP / graphics: Cull voices or particles that end within this block before scheduling them. • Embedded: Drop packets with a wrong address in the receive interrupt.
Watch out: Needs one element of look-ahead, so streaming input must handle "not yet known". Take care at the end of the input, where accepting candidates must still get through.
Seen in RE2: aef4f41 2016-05-03 Enqueues only the byte-range instructions that match the next byte, so the simulation no longer stores threads that are about to die.

### re2-013 — After a hit, jump to the next candidate that could also hit
Lens: algorithms · Source: RE2
Principle: In an ordered list of ranges tested against one value, a hit on one range rules out all ranges that do not overlap it. Precompute for each entry the next one that overlaps, and follow that link after a hit.
Why it is faster: The scan skips tests whose outcome is already known. When ranges are disjoint, the usual case, one hit ends the scan. The links are computed once, from back to front.
Applies elsewhere: Web / backend: Rule lists such as firewalls or routes: link each rule to the next overlapping one. • Native / systems: Switch-like dispatch over ranges, interval lists. • Audio / DSP / graphics: Keyboard zones: after one zone matches, jump to the next overlapping zone. • Embedded: Address decoders with ordered windows.
Watch out: "Overlap" must include every way an entry can match. The link holds only after a hit; after a miss, go to the next entry.
Seen in RE2: a7ff8e7 2019-03-08 Computes these hints for byte-range instructions and uses them in the bit-state engine. The builder works backwards over each list and recolours ranges, so finding the nearest conflict stays linear. • 75e4950 2019-03-08 Corrects the first version the same day: case-insensitive ranges also match upper-case letters. • e7486fd 2019-03-13 Uses the hints in the NFA. • f71aaa0 2019-12-29 Uses them in the DFA's state construction.

### re2-014 — Use a sparse/dense pair of arrays for a set you clear constantly
Lens: algorithms · Source: RE2
Principle: For a set of small integers, keep the members in insertion order in a dense array and, for each integer, its position there. A member is valid only if the two arrays agree. Clearing sets the count to zero.
Why it is faster: Insert, test and clear take constant time, and iteration visits only members, whereas a flag array must be cleared and scanned across its full range. Because members keep insertion order and may be added while iterating, the same structure is also a work queue.
Applies elsewhere: Web / backend: Track touched ids per request or per tick without clearing big maps. • Native / systems: Register allocation, dataflow work lists, entity-component storage. • Audio / DSP / graphics: Active-voice and dirty-tile lists. • Embedded: Pending-event sets with constant-time reset inside an interrupt budget.
Watch out: It needs two integers per possible value, so it suits dense id ranges only. Where output order matters, note that it differs from an ascending scan. Measured for this catalogue on a Ryzen 9 7900X: with half of all ids inserted per step it ran at 0.13x to 0.38x of a cleared flag array; a bitmap was 2.3x to 6.3x faster.
Seen in RE2: 0a38cba 2010-03-02 The first release has SparseArray and SparseSet as work queues for all engines, crediting Briggs and Torczon and noting that constant-time clearing is unusual. • f07ea7a 2010-05-10 Replaces arrays that map an instruction to itself with sets; the message puts the saving at 60% of the storage used by sparse arrays.

### re2-015 — Detect duplicates by looking only at the last element
Lens: algorithms · Source: RE2 · Also: Vectorscan, uv
Principle: If equal items always arrive one after another, a new item is a duplicate exactly when it equals the last one stored. No set is needed.
Why it is faster: One comparison replaces hashing or a tree lookup, and no extra structure is allocated.
Applies elsewhere: Web / backend: Collapse repeated rows in a sorted result stream. • Native / systems: Building inverted indexes, edge lists and dependency lists. • Audio / DSP / graphics: Merge repeated controller events with the same time stamp. • Embedded: Log a status only when it differs from the previous one.
Watch out: Works only if equal items are adjacent. A later reordering of the outer loop breaks it silently, so state the assumption next to the code. If handling an item twice is harmless, equal items need not be adjacent; the test then only saves work. If equal items come close together but not always in a row, compare with the last few entries instead of only the last.
Seen in RE2: 0c5616d 2022-03-30 Drops the per-node set of unique children. Each node appends its own id to a child's parent list unless that id is already the last entry. • Also seen in Vectorscan (vectorscan-050): 904e436f11 2015-10-20 Present in the import (src/nfa/nfa_api_queue.h, pushQueue); a second function without the test exists for events that cannot repeat. • Also seen in uv (uv-014): cb34a65a28 2026-12-20 A version chosen by a finished branch is not stored again if an equal entry is among the last 32 for that package. For one project with many branches the message gives 295.8 to 42.4 s with an empty and 306.7 to 28.5 s with a primed cache; 1,192 of 355,125 entries were stored.

### re2-016 — Build sequences from the end and reuse identical tails
Lens: algorithms · Source: RE2 · Also: Lucene
Principle: When generating many short sequences that end alike, construct each from last to first and look up (element, next) before creating a node. Equal tails become one node. Merge equal beginnings with a trie.
Why it is faster: The result has far fewer nodes, which reduces memory and the number of alternatives to try at run time. Each lookup is one hash probe while building.
Applies elsewhere: Web / backend: Deduplicate identical subtrees in templates and configuration. • Native / systems: Dictionary automata, hash-consed expressions, linker string-tail merging. • Audio / DSP / graphics: Share identical ends of envelopes or pattern data. • Embedded: Overlap constant strings in flash that end the same.
Watch out: Shared nodes must not be modified later. When adding a leading-byte trie, RE2 clones cached nodes before changing them. With sorted input, nodes behind the prefix shared with the next key are final, so freeze and look them up at once.
Seen in RE2: 0a38cba 2010-03-02 The first release caches byte-range suffixes when compiling UTF-8 character classes. Its comment says this takes "." from 32 to 24 instructions and the matching one-pass table from 16 to 8 nodes. • 7446ad3 2016-01-25 Adds a trie over the leading bytes to reduce fan-out. • Also seen in Lucene (lucene-013): 994aaec2ef 2010-12-12 The first transducer implementation freezes nodes behind the shared prefix and finds equal frozen nodes through a hash table of node addresses. • c701a5d9be 2023-10-26 For the index of the term dictionary the sharing of tails is turned off, because most tails are not in that index anyway.

### re2-017 — Special-case the common input and allow a harmless superset
Lens: algorithms · Source: RE2
Principle: If the exact description of a set is complex but a slightly larger set behaves the same for all valid input, use the simpler, larger one. Recognise the common case and emit a fixed short form.
Why it is faster: The simpler form has fewer nodes and fewer branches at run time, and recognising it costs one comparison of the bounds when building.
Applies elsewhere: Web / backend: Validate strictly at the boundary once, and use loose checks inside. • Native / systems: Bounding volumes, conservative dependency tests, coarse filters. • Audio / DSP / graphics: Clamp to a power-of-two range rather than the exact legal one. • Embedded: Decode address windows with fewer bits when the rest is unused.
Watch out: "Harmless" depends on who supplies the input. For untrusted data the strict check must happen somewhere; overlong encodings have been a security problem.
Seen in RE2: 0a38cba 2010-03-02 The first release used a precomputed instruction table for the same range; its comment says this made compiling a small expression containing a dot about 10% faster. • 6a86f6b 2019-12-09 Emits a short fixed sequence for the range of all non-ASCII code points, accepting overlong encodings and values above the maximum. The new comment says this significantly reduces the size of the bytecode and the number of byte equivalence classes.

### re2-018 — Put the variant flag on one entry rather than list every variant
Lens: algorithms · Source: RE2
Principle: If several alternatives differ in a regular way, such as letter case, use one entry with a flag telling the comparison to normalise first.
Why it is faster: Fewer entries mean fewer nodes to queue and test. The normalisation is one or two arithmetic operations on a value already in a register.
Applies elsewhere: Web / backend: Mark a route or header rule as case-insensitive instead of storing variants. • Native / systems: Lexer tables with a modifier bit; opcode families with a size flag. • Audio / DSP / graphics: One sample zone with a transpose flag rather than copies. • Embedded: A mask field in filter tables, as in network controllers.
Watch out: Everything that analyses the entries must know about the flag. In RE2 the hint computation missed it at first and was corrected the same day.
Seen in RE2: 0a38cba 2010-03-02 The first release gives byte-range instructions a fold-case flag. Its comment says that a letter of (?i)abc then takes one instruction instead of three.

### re2-019 — Nest optional steps so that failing one skips the rest
Lens: algorithms · Source: RE2
Principle: "Up to k more" can be written as k independent optional steps or as one optional step containing the next. The nested form expresses that step j+1 only makes sense after step j succeeded.
Why it is faster: In the flat form, every optional step may be skipped separately, so the many ways to use j out of k steps all mean the same and all get explored. In the nested form, there is one way per count.
Applies elsewhere: Web / backend: Validate dependent optional fields as a chain, not as independent switches. • Native / systems: Unrolled loops with early exits; grammar rules with optional tails. • Audio / DSP / graphics: Stop evaluating later harmonics or iterations once one falls below threshold. • Embedded: Read optional protocol bytes in order and stop at the first missing one.
Watch out: Applies only when a later step is meaningless without the earlier one. Deep nesting may hit recursion limits in tools that walk the structure.
Seen in RE2: 0a38cba 2010-03-02 The first release rewrites x{2,5} as xx(x(x(x)?)?)?, with a comment that the machine does less work when the optional copies are nested.

### re2-020 — Normalise the description before compiling it
Lens: algorithms · Source: RE2
Principle: Apply cheap algebraic identities to the high-level form first: merge repeated neighbours, collapse nested operators, drop no-ops, cap repetition of steps that consume nothing.
Why it is faster: Every node removed saves run-time work for each input element. Simplification can also remove ambiguity and thereby qualify the program for a faster engine. The cost is one linear pass when building.
Applies elsewhere: Web / backend: Simplify filter expressions and queries before planning. • Native / systems: Peephole and algebraic passes ahead of code generation. • Audio / DSP / graphics: Merge consecutive gains or matrices in a processing graph. • Embedded: Combine adjacent register writes when generating command lists.
Watch out: Each identity has conditions: greedy versus lazy repeats, captures inside the repeated item and flags all matter. Check equivalence by brute force on short inputs.
Seen in RE2: b77e1a4 2015-06-23 Merges runs of repeats of the same literal or class. The message says this can reduce ambiguity, that lower fan-out means a smaller linear-time constant, and that an unambiguous result may use the one-pass engine. • aa627d9 2017-02-13 Squashes **, ++ and ?? while parsing. • 14d0f1c 2017-02-28 Squashes mixed pairs such as *+ and ?* to a single star. • e664633 2023-07-10 Caps counted repetition of zero-width operators at one instead of expanding it; the message credits Andrew Gallant for doing this first in Rust.

### re2-021 — Factor shared prefixes out of alternatives, sorting them first if order is free
Lens: algorithms · Source: RE2
Principle: When many alternatives start alike, test the common part once and branch afterwards, recursively. If the order of alternatives has no meaning, sort them so that shared prefixes become neighbours.
Why it is faster: The number of candidates alive after the first elements falls from the number of alternatives to the number of distinct prefixes. The structure also gets smaller.
Applies elsewhere: Web / backend: Route tables, redirect lists and permission paths as prefix trees. • Native / systems: Keyword recognition, instruction decoding, command parsers. • Audio / DSP / graphics: Share the common beginning of effect chains and split later. • Embedded: Decode shared opcode bits first, then the rest.
Watch out: Factoring is easy to get subtly wrong: priority between alternatives, captures and flags must survive. RE2 fixed several such bugs over the years.
Seen in RE2: 9760347 2010-07-15 Factors common literal prefixes out of alternations. • 55add0f 2015-06-20 Removes an earlier merging step that sometimes prevented the factoring. • d20bad9 2016-01-07 Fixes wrong matches caused by factoring out complex prefixes. • cdcd94b 2016-01-12 Allows zero-width operators at the front again after that restriction. • ed5be2c 2017-10-11 Sorts the patterns of a set before compiling, to bring common prefixes together. • 39173d4 2017-12-08 Removes a factoring round that flattening the bytecode had made redundant. • 0ff0fab 2024-02-19 Fixes an old bug in which factoring lost the encoding flag of the prefix.

### re2-022 — Give expansion and analysis passes a hard work budget
Lens: algorithms · Source: RE2 · Also: LuaJIT, Vectorscan
Principle: Compact input can describe exponentially large output, as nested repetition does. Compute or count the expanded size as you go and stop with an error or a conservative answer at the limit.
Why it is faster: The worst case becomes a constant chosen by you. Checking costs one counter or a small multiplication along the nesting path, far less than the expansion it prevents.
Applies elsewhere: Web / backend: Limit query depth and expanded cost in public APIs; bound decompression output. • Native / systems: Inlining, unrolling and template expansion budgets. • Audio / DSP / graphics: Cap recursion in procedural geometry or modulation graphs. • Embedded: Check loop counts in downloaded scripts before running them.
Watch out: Set the limit from legitimate use, and return a clear error. If the pass returns a default instead, callers must treat it as "unknown", not as a result. Test a cheap lower bound of the size before any work begins.
Seen in RE2: 0a38cba 2010-03-02 The first release limits tree walks that may be exponential by a maximum number of visits, after which the walker returns a safe default. • b57cac0 2015-04-02 Rejects nested repetitions whose combined count exceeds 1000 copies of the innermost item; the message says this is a port of the check in the Go package. • Also seen in LuaJIT (luajit-120): a01602a826 2022-01-13 "Limit work done in SINK pass": the dependency check stops after 64 steps and pretends that a dependency exists. • 5c8f1f2594 2010-03-19 The bounded search for conflicts when merging a load into its user is raised from 15 to 31 instructions. • Also seen in Vectorscan (vectorscan-057): 7ca81ff530 2017-03-07 Limits a test tool to 15000 states, because tests with more "are very, very slow". • 698653766b 2017-04-06 Stops collecting pairs of bytes at the ninth, since only eight can be used. • 5a7d5958d1 2017-05-30 Skips an analysis for literals if every vertex accepts 200 or more different bytes. • 2fba9bd16c 2017-06-26 Rejects an automaton with more vertices than the final limit of states before any work on it. • e8f09aa8c6 2017-06-26 Tests the limit on added parts after each addition.

### re2-023 — Combine many patterns into one machine and scan the input once
Lens: algorithms · Source: RE2 · Also: mold
Principle: Instead of running each of k matchers over the same input, merge them into one automaton whose final states carry the ids of the patterns that match.
Why it is faster: The input is read once rather than k times, and per element there is one transition however many patterns there are. The combined machine can have many states, so it needs lazy construction or a memory cap.
Applies elsewhere: Web / backend: Match all alert rules or routes against an event in one pass. • Native / systems: Virus signatures, lexers with many token kinds, log classification. • Audio / DSP / graphics: Detect several gestures or keywords from one feature stream. • Embedded: Combine several byte-pattern triggers in one serial-port monitor.
Watch out: Combined state counts may explode with patterns that begin with wildcards. Plan what happens at the memory limit, since there may be no fallback that yields all ids. For a handful of patterns simple comparisons win, so measure the pattern count from which the automaton pays.
Seen in RE2: c334dcc 2010-07-15 Adds an experimental set class that compiles many expressions into one alternation, each with its own match id. • 4f47841 2016-07-03 Fixes the memory accounting for these machines. • f7ad022 2017-10-04 Makes tracking of the ids cheaper. • Also seen in mold (mold-023): 455e729393 2021-12-17 Merged all patterns into one regular expression. • 27147dfe32 2021-12-18 Used a faster regular-expression library; linking a Qt library took about 30% less time. • d0c1c4db19 2022-01-02 Replaced it by an Aho-Corasick automaton, taking a pass from 1.10 s to 0.05 s. • cc32a6d559 2025-06-07 Flattened the nodes of the trie into arrays. • dac20fa243 2025-06-05 Built a bit-vector automaton for general wildcards. • dd06a8969b 2026-07-31 Used the bit-vector automaton from 64 patterns up; with 128 patterns the pass went from 1.00 s to 0.197 s. • 8eae808223 2022-01-22 Undid a conversion of the trie to a full state table, because it was slower.

### re2-024 — Record a result where it occurs instead of carrying a marker along
Lens: algorithms · Source: RE2
Principle: If a marker is passed from state to state only so that it can be read at the end, store the information in the one state in which it arises. The states in between need not differ because of it.
Why it is faster: Carried markers enlarge every state and split states that otherwise are equal, which multiplies construction work and memory. Attaching the result to one state removes both costs.
Applies elsewhere: Web / backend: Emit an event when a condition occurs rather than carry a flag through all stages. • Native / systems: Dataflow passes: attach facts to edges or blocks where they start. • Audio / DSP / graphics: Store cue points beside the block in which they occur. • Embedded: Raise the event at the transition instead of doubling the state count.
Watch out: The meaning may shift: "matched somewhere" needs the consumer to collect ids over time, whereas "matches at the end" reads only the last state.
Seen in RE2: f7ad022 2017-10-04 Pattern sets had propagated match instructions through all intermediate DFA states to the end of the input. The commit propagates match ids only to the next state, which its message says avoids most of that inefficiency.

### re2-025 — Derive a cheap necessary condition and run the full test only where it holds
Lens: algorithms · Source: RE2 · Also: Tantivy, VictoriaMetrics, Lucene, Oxc, Stockfish
Principle: For each expensive rule, compute something that must be present for it to match, such as a literal substring. Find all literals in one fast pass, then evaluate only rules whose condition is met.
Why it is faster: With thousands of rules, most have no chance on a given input. A single multi-string search has a cost nearly independent of the number of rules, and only a few full evaluations remain.
Applies elsewhere: Web / backend: Alert rules, ad targeting, web application firewalls, search queries by trigram index. • Native / systems: Bloom filters before disk lookups; type checks before deep comparison. • Audio / DSP / graphics: Test bounding volumes or energy bands before a detailed classifier. • Embedded: Hardware address filter ahead of software message filters.
Watch out: The condition must be truly necessary, including case folding and normalisation. Common literals trigger everything; prefer longer or rarer ones. If an expression returns null for a null argument, the presence index of its inputs lists the candidate rows without evaluating anything. If a rule requires an exact field value, a map from that value to its rules replaces one comparison per rule. Index each rule by its rarest required term and look up the input's terms; other rules are then never visited. A name that occurs only once in the whole file cannot clash with another one.
Seen in RE2: 0a38cba 2010-03-02 The first release derives AND/OR conditions over required strings from each expression, returns the strings for the caller to search for, and then runs only the expressions whose condition holds. Strings shorter than a minimum length are not used, and rules without a usable condition are always run. • fd50554 2017-11-14 Keeps the table used to merge equal conditions only while building. • Also seen in Tantivy (tantivy-034): 047464cf92 2026-09-28 Infers from an expression a boolean formula over the presence of its variables. Documents that do not satisfy it are skipped, and the expression is not evaluated for them. • Also seen in VictoriaMetrics (victoriametrics-015): 690f02f19c 2026-08-14 Stores the required metric name of each `if` expression when it is parsed. In a list of expressions, those with another name are skipped by one comparison, and the name is read from the labels only once and only if needed. • Also seen in Lucene (lucene-048): 251dbe7cea 2019-06-13 The new monitor module filters stored queries by the terms of a document. Queries without a usable term get a special token and are always run. • Also seen in Oxc (oxc-021): 9db4b168c5 2026-12-19 Compares the names in a constructor with outer names before scanning the initial values of fields. The message gives 4.1% less time overall, nearly all of it from one file with 19.1%. • 7c1274324f 2026-01-19 Skips the check of exports for files of a module type that cannot have any. • 80d0b3e10f 2024-12-15 An earlier fast path in the same place for classes without a constructor or without names in it. • Also seen in Stockfish (stockfish-056): e0bd0f250b 2012-09-11 Checks the legality of a move only if there are pinned pieces, if the king moves, or for the special pawn capture. Counting all moves became more than 20% faster. • 0db374777e 2021-01-19 Narrows the first condition from "some piece is pinned" to "this piece is pinned", for another 2 to 3% in the same test.

### re2-026 — Evaluate many AND/OR conditions by counting satisfied inputs upwards
Lens: algorithms · Source: RE2
Principle: Share equal sub-conditions in one graph. Start from the facts that hold and push upwards: an OR node fires at its first satisfied child, an AND node when its counter reaches the number of children.
Why it is faster: Only nodes reachable from true facts are visited. The work depends on what is present, not on the number of conditions, and shared sub-conditions are evaluated once.
Applies elsewhere: Web / backend: Feature-flag and entitlement rules, workflow joins, build systems counting missing inputs. • Native / systems: Topological scheduling, Datalog and constraint propagation. • Audio / DSP / graphics: Fire a graph node once all input blocks are ready. • Embedded: Interlock logic: count satisfied conditions per output.
Watch out: Duplicate edges make a counter reach its target too early or never, so each child must count once. Conditions with negation do not fit this scheme.
Seen in RE2: 0a38cba 2010-03-02 The first release merges equal nodes of all conditions into one tree-like graph and propagates matches upwards with counters held in sparse arrays. • 0c5616d 2022-03-30 Stores the parent lists as plain vectors.

### re2-027 — Drop filter terms that fire often and add little precision
Lens: algorithms · Source: RE2 · Also: Vectorscan
Principle: An AND condition stays safe if some of its terms are removed, since it only lets more candidates through. Remove terms shared by very many conditions when the remaining, rarer ones already narrow things enough.
Why it is faster: A common term causes an update in every condition that uses it, each time it occurs. Without it, that work vanishes, at the cost of an occasional extra full test later.
Applies elsewhere: Web / backend: Choose the most selective index conditions and check the others on the fetched rows. • Native / systems: Stop words in search engines; skipping common k-mers in sequence matching. • Audio / DSP / graphics: Test the most discriminating feature first and skip weak ones. • Embedded: Keep only the few header bytes that reject most packets.
Watch out: Never prune terms of an OR, which would lose matches. The estimate assumes independent terms, so check the real candidate counts. A large upper limit of a repeat is such a term: without it, the filter need not count so far.
Seen in RE2: 10099c8 2022-04-06 Prunes edges with a probability estimate computed in logarithms: a child is kept while the estimated number of triggered expressions is above one, and later children only if they have at most nine edges left. Only AND nodes are pruned. It replaces an older rule that removed whole nodes with more than eight parents. Credit goes to Daniel Keller. • Also seen in Vectorscan (vectorscan-041): 98eff64edf 2015-12-14 Turns upper bounds of more than 10000 into "no limit" when a pattern is reduced to a prefilter; the message says that this improves compile time and the chance of building the pattern at all.

### re2-028 — Remove implied terms by processing the strongest first
Lens: algorithms · Source: RE2
Principle: If finding one term makes another redundant, as a substring does for any longer string containing it, sort so that the implying terms come first. One forward pass then removes all implied ones.
Why it is faster: Fewer terms mean fewer patterns to search for and fewer triggers. Sorting by length allows the pass to skip comparisons between strings of equal length, which are distinct by construction.
Applies elsewhere: Web / backend: Remove redundant prefixes from allow lists and cache purge lists. • Native / systems: Subsumption in rule engines, range lists, include paths. • Audio / DSP / graphics: Drop triangles or regions covered by larger ones. • Embedded: Merge address filters that a wider mask already covers.
Watch out: The empty string is contained in everything and needs special treatment. The direction of implication differs between OR and AND sets.
Seen in RE2: 0a38cba 2010-03-02 The first release already had the simplification pass, with that gap. • d2836d1 2022-10-10 Orders the string set by length and then value. With the previous purely alphabetical order, {abcxyz, xyz} kept both strings, although only xyz is needed; the message adds that comparisons of strings of equal length can now be skipped.

### re2-029 — When uniting two sets you own, move the larger and insert the smaller
Lens: algorithms · Source: RE2
Principle: If both inputs are no longer needed afterwards, take over the larger one's storage and add only the elements of the smaller.
Why it is faster: No element of the larger set is copied or rehashed. Over a series of merges each element moves at most log n times, since its set at least doubles with every move.
Applies elsewhere: Web / backend: Merging tag sets, session maps or aggregation results of parallel workers. • Native / systems: Union-find, register coalescing, rope and heap merges. • Audio / DSP / graphics: Combine active-voice or visible-object lists. • Embedded: Swap buffer pointers rather than copy the bigger list.
Watch out: Requires ownership of both inputs. If equal keys may hold different values, swapping changes which one wins.
Seen in RE2: 96abaea 2022-10-06 When combining the exact strings of two alternatives, moves the larger set and merges the smaller one instead of copying both.

### re2-030 — Turn a predicate into a key range so an index can skip most rows
Lens: algorithms · Source: RE2
Principle: Work out the smallest and largest key that could possibly satisfy a predicate, scan only that range of the sorted data, and apply the predicate there.
Why it is faster: Two index seeks replace a scan over all keys. Even a loose range is correct, because the predicate is still tested on what remains.
Applies elsewhere: Web / backend: Rewrite prefix searches as range queries; prune partitions and files by their min and max. • Native / systems: Zone maps, B-tree scans, sorted symbol tables. • Audio / DSP / graphics: Limit candidate frames by a time-code range before analysis. • Embedded: Search only the flash pages that can hold the wanted record numbers.
Watch out: A truncated upper bound must be rounded up, or valid keys are lost. Collation of the index must match the comparison used for the bounds.
Seen in RE2: 0a38cba 2010-03-02 The first release offers PossibleMatchRange, which returns bounds for the strings an anchored expression can match, by following the smallest and largest transitions of the DFA. • a6f63b8 2017-10-10 Makes that call cheaper when a literal prefix gives most of the bound.

### re2-031 — Refine a partition through range boundaries instead of per-element labels
Lens: algorithms · Source: RE2
Principle: To find which values are treated alike by a set of ranges, keep only the ends of intervals and one colour per interval. Each new range splits at most two intervals and recolours those inside it.
Why it is faster: Work is proportional to the number of intervals, usually few, instead of the full domain for each range. Ranges that arrive as one batch can share a colour, so the final number of classes stays small.
Applies elsewhere: Web / backend: Merge price or time bands from many rules into minimal segments. • Native / systems: Lexer character classes, interval maps, memory-region attributes. • Audio / DSP / graphics: Find key zones in which the same set of samples applies. • Embedded: Derive the minimal set of address regions for a protection unit.
Watch out: Off-by-one errors at the range ends are the usual bug; compare with the per-element version. Very many overlapping ranges bring the cost back up.
Seen in RE2: 0bdee27 2016-07-04 Reworks the plain bitmap into a builder for the byte map. • eebe12e 2016-07-12 Improves the computation of the classes. • 1051d1c 2016-07-15 Improves it further three days later. • fb36443 2016-07-15 And again on the same day. • a7ff8e7 2019-03-08 Reuses the splitting and recolouring idea to find the nearest overlapping range in linear time.

### re2-032 — Let a failed lookup report the next entry so that callers can jump ahead
Lens: algorithms · Source: RE2
Principle: A binary search that misses knows where the next larger entry starts. Return that entry instead of "not found", so that a caller walking a range can skip the gap in one step.
Why it is faster: Walking a range then costs one lookup per table entry crossed rather than one per value. For sparse tables over large domains, that is a difference of orders of magnitude in steps.
Applies elsewhere: Web / backend: Cursor-style seeks in range queries; next free slot in a calendar. • Native / systems: Interval maps, page tables, sparse files, skip lists. • Audio / DSP / graphics: Find the next event at or after a time position. • Embedded: Walk a sparse memory map without probing each address.
Watch out: Callers must check whether the result actually contains the value. Name the function so that the difference from an exact lookup is plain.
Seen in RE2: 0a38cba 2010-03-02 The case-folding lookup in the first release returns the entry containing a character or, failing that, the one with the next higher start. Adding a folded range uses this to jump over characters without case variants.

### re2-033 — Build a huge transition table one visited edge at a time
Lens: laziness · Source: RE2
Principle: When a state machine could have exponentially many states but any one input visits few of them, start with an empty table and compute an edge the first time it is followed. An empty slot means "not computed yet"; a filled slot is final. It requires that the next state depends only on the current state and the input symbol.
Why it is faster: Building everything up front costs time and memory for the whole state space. Building on demand costs at most one construction per input symbol, and every repeat of an edge is a single load. The trade-off is a "computed yet?" test in the hot loop and a slow path whose cost shows up on cold input.
Applies elsewhere: Web / backend: Compile routing, permission or template state per path actually requested and keep it, instead of expanding every combination at start-up. • Native / systems: Lexers, protocol parsers and pattern matchers can determinise as they read; JIT compilers do the same with code versions. • Audio / DSP / graphics: Build shader or filter-graph variants when a parameter combination first appears. • Embedded: Fill a decode table as codes are met when boot time matters more than the first-use delay.
Watch out: Unbounded input can visit unbounded states, so pair it with a memory cap. Benchmark cold and warm runs separately; they measure different code.
Seen in RE2: 0a38cba 2010-03-02 The first release (re2/dfa.cc) builds DFA states during the search. Each state holds a next-pointer per input class, NULL means not computed, and the slow path simulates one step of the nondeterministic program and interns the result.

### re2-036 — Drop laziness for facts that are cheap or always needed
Lens: laziness · Source: RE2 · Also: Skia
Principle: A lazy field costs a guard and a check at every access. If nearly all users need the value, or computing it is trivial next to construction, compute it in the constructor and store it as a plain field.
Why it is faster: The access becomes an ordinary load, the object loses the guard storage, and the compiler can reason about an immutable value.
Applies elsewhere: Web / backend: Precompute sizes and flags when an object is parsed, not at each template render. • Native / systems: Store lengths and hashes next to immutable strings. • Audio / DSP / graphics: Compute block size and gain factors at stream open. • Embedded: Fold values known at build time into constants.
Watch out: This is the opposite of lazy construction, so decide by measured use rate and cost. An eager error may now fail construction where a lazy one never surfaced.
Seen in RE2: 2cf86e5 2018-12-24 Computes the number of capturing groups during initialisation, because every match uses it, and drops its once-flag. • 209319c 2020-04-23 Does the same for the required first byte of a program. • Also seen in Skia (skia-037): 3072db56bc 2026-11-09 Finds soft hyphens once in the constructor of a text cluster and makes the getter inline. The message says it is asked up to three times per cluster while lines are justified, and that the out-of-line call had left one benchmark 6.0% slower in builds without link-time optimisation.

### re2-037 — Append in place and grow by doubling, using the length itself as the trigger
Lens: amortization · Source: RE2
Principle: When items arrive one at a time, merge each into the previous container rather than create a new one. Double the storage when the length reaches a power of two, which needs no stored capacity.
Why it is faster: Growing by a constant step copies quadratically many elements; doubling copies fewer than two per element on average. Merging early also avoids creating a node per item.
Applies elsewhere: Web / backend: Collect fragments in a builder rather than concatenate repeatedly. • Native / systems: Small vectors in memory-critical objects without a capacity field. • Audio / DSP / graphics: Record events into a doubling buffer off the real-time thread. • Embedded: Prefer fixed capacity, or grow only at start-up.
Watch out: Without a stored capacity, any other operation that shrinks or presizes the array breaks the rule. Up to half of the space is unused.
Seen in RE2: 0a38cba 2010-03-02 While parsing, the first release merges adjacent literals into a string on the parse stack, reusing the freed node for the next literal. The string starts with 8 slots and doubles at powers of two.

### re2-038 — When a rebuildable cache fills up, drop all of it and keep only the live entries
Lens: caching · Source: RE2
Principle: If every entry can be recomputed and the working set shifts over time, skip per-entry recency tracking. On overflow, copy out the one or two entries in use, clear everything, and reinsert them. It needs a budget large enough to make useful progress between flushes.
Why it is faster: Recency lists or reference bits add a write to every hit. A full flush adds nothing to the hit path, frees memory in one sweep, and removes dangling links between entries without hunting for them. The cost is a burst of misses after each flush.
Applies elsewhere: Web / backend: Per-process caches of parsed queries or compiled templates that are cheap to rebuild. • Native / systems: Translation caches in emulators and JITs, where entries point at each other and single eviction needs unlinking. • Audio / DSP / graphics: Glyph or resampler-table caches that can be refilled within a frame. • Embedded: Fixed arenas: reset one pointer rather than manage a free list.
Watch out: A working set slightly larger than the budget flushes constantly. Measure progress between flushes and have another plan when it is poor. Count real allocator overhead, or the cap is not a cap.
Seen in RE2: 0a38cba 2010-03-02 The first release saves the start and current states, resets the whole state cache when the memory budget is spent, restores the two and carries on. Initialisation fails if the budget cannot hold about 20 states. • 4f47841 2016-07-03 Corrects the budgeting for pattern sets, whose states also carry match ids. • 4ac2e8f 2016-08-10 Raises the per-state overhead estimate to 40 bytes so the accounted size matches observed heap growth.

### re2-040 — Cache the set-up result per small context, not per call
Lens: caching · Source: RE2
Principle: If the initial state of a computation depends only on a handful of context bits, index a small table by those bits and fill each slot on first use.
Why it is faster: Set-up is a fixed cost that dominates short calls. With few contexts, the table is tiny, always warm, and turns set-up into one load.
Applies elsewhere: Web / backend: Keep a prepared request template per tenant tier or content type. • Native / systems: Pre-built stack frames, register sets or parser states per entry mode. • Audio / DSP / graphics: Cache filter warm-up state per sample rate and channel count. • Embedded: Store the ready register image for each power mode.
Watch out: The index must capture everything the set-up reads. Clear the table whenever the objects it points to are discarded.
Seen in RE2: 0a38cba 2010-03-02 The first release keeps eight cached start states, chosen by what precedes the text (its beginning, a line start, a word or a non-word character) and by anchoring. • 1f4b555 2010-05-10 Makes reading them lock-free after the first use.

### re2-041 — Index tables by symbol class instead of raw symbol
Lens: lookup-tables · Source: RE2 · Also: Lucene, Vectorscan
Principle: If many input values are treated identically by every rule, map each value to a small class number first and size all tables by the number of classes. The mapping is computed once from the rules.
Why it is faster: A row shrinks from 256 slots to however many classes exist, so far more rows fit in cache and each row costs less to allocate and clear. Unknown edges are also shared: one computed edge serves every value in the class. The price is one extra load from a 256-byte table per symbol.
Applies elsewhere: Web / backend: Group HTTP header bytes or URL characters by role before table-driven parsing. • Native / systems: Tokenisers, CSV and JSON scanners, and trie nodes keyed by class. • Audio / DSP / graphics: Quantise velocity, note or brightness into the bands the rules distinguish. • Embedded: Fit a protocol state machine into on-chip RAM.
Watch out: Every rule that can tell two symbols apart must split their class, including line ends, word boundaries and case folding. RE2 needed a follow-up fix to its class builder; test by brute force against the unmapped table. Measured for this catalogue on a Ryzen 9 7900X: with 20 states the full table fits in cache, and the extra class lookup ran at 0.72x to 0.78x. Rounding rows up to a power of two turns the index into a shift, at the price of unused entries.
Seen in RE2: 0a38cba 2010-03-02 The first release maps bytes to classes; the comment in re2/dfa.cc says this shrinks a state by roughly 5 to 10 times. • eebe12e 2016-07-12 Reworks how the byte map is computed so ranges that behave alike share a class. • 1051d1c 2016-07-15 Continues that work on the class builder. • Also seen in Lucene (lucene-075): b679816a70 2010-04-06 The runnable form of an automaton holds the start points of the character intervals, a map from character to interval and a table of states times intervals. • 5b74a4ec61 2010-05-03 The runnable form also exists for bytes, with an alphabet of 256. • Also seen in Vectorscan (vectorscan-094): 904e436f11 2015-10-20 Present in the import (src/nfa/mcclellan.c and mcclellancompile.cpp): a remap table and rows with a shift for the size of the alphabet. • 6898dc9864 2016-03-04 The analysis of skip schemes loops over the groups, not over 256 bytes. • 3b392d6b70 2017-08-11 The search for paths uses the reverse map from group to bytes too.

### re2-042 — Pack a small automaton so that a step is one load and one shift
Lens: lookup-tables · Source: RE2
Principle: If a machine has at most ten states, store for each input symbol a 64-bit word containing the next state for every current state, six bits each. Keep the state as a pre-multiplied bit offset, so stepping is a shift of the word by the state.
Why it is faster: The table load depends only on the input symbol, not on the state, so loads for several symbols can run in parallel. The serial chain is just a one-cycle shift per symbol instead of a multi-cycle load. The table costs 2 KB.
Applies elsewhere: Web / backend: Validate UTF-8 or escape sequences in request bodies. • Native / systems: Tokenisers and delimiter scanners with few states. • Audio / DSP / graphics: Track small gate or envelope state machines over sample classes. • Embedded: With 32-bit words, six states of five bits each fit; keep the table in fast memory.
Watch out: Shift amounts must be masked where the language leaves large shifts undefined. More states than fit means splitting the machine or truncating it to a filter, as RE2 does.
Seen in RE2: b2af9b3 2021-07-03 Adds this form for case-insensitive literal prefixes, using at most nine prefix bytes so that ten states fit in 64 bits. The builder credits Per Vognsen's "Shift-based DFAs" for the technique. A code comment says unrolling by eight gave a speed-up factor of two in rough Broadwell benchmarks.

### re2-043 — Give special states the smallest values so one comparison catches them all
Lens: branching-fast-paths · Source: RE2 · Also: Vectorscan
Principle: When a hot loop must notice several rare conditions carried in the same variable, number them so they all fall below one threshold. The loop tests once and only the rare branch works out which case it is.
Why it is faster: Two or three equality tests per element become one well-predicted comparison. The rare path pays the extra tests instead. It relies on ordinary values never falling in the reserved range.
Applies elsewhere: Web / backend: Reserve a low id range for error, pending and redirect results in a lookup table. • Native / systems: Tagged pointers, page-table entries and handle values with a reserved band. • Audio / DSP / graphics: Mark silent, ended and looped voices with low state codes. • Embedded: Order status codes so "needs attention" is a single compare.
Watch out: Real values must never enter the reserved range; assert it where they are created. Signed comparison or wrap-around breaks the scheme.
Seen in RE2: 0a38cba 2010-03-02 The first release represents the dead and full-match states as the pointer values 1 and 2 and checks "s <= SpecialStateMax" in the search loop. • Also seen in Vectorscan (vectorscan-071): 904e436f11 2015-10-20 Present in the import: limits for accelerated and accepting states in the 8-bit tables of src/nfa/mcclellan.c. The 16-bit tables carry the same facts in the top two bits of each entry. • 106667e24e 2016-11-25 Rewrote the loops around one test for "something interesting" and handles the details outside.

### re2-044 — Make the final state sticky and test for it once per block
Lens: branching-fast-paths · Source: RE2
Principle: If the accepting state maps to itself on every input, a match reached anywhere in a block is still visible at its end. Process a fixed block without tests, check once, and only then look back for the exact position.
Why it is faster: The loop trades one branch per element for one per block, and the straight-line body lets the processor overlap the work. The look-back runs only in the block with the match.
Applies elsewhere: Web / backend: Accumulate validation errors over a chunk and check at the end. • Native / systems: Checksum, UTF-8 and range validators; OR the error flags of a batch. • Audio / DSP / graphics: Accumulate a clip flag per audio block and inspect it afterwards. • Embedded: Read a sticky overflow flag after a block of saturating arithmetic.
Watch out: Reading ahead to the end of a block must be safe, and the elements after the match must have no side effects. Inspect the compiled loop: values kept only for the look-back may leak into it. Measured for this catalogue on a Ryzen 9 7900X: testing every 8 steps gained only 1.02x to 1.14x with a table machine, and nothing with a packed shift machine.
Seen in RE2: b2af9b3 2021-07-03 The shift-based prefix scanner handles eight bytes per iteration and tests once; the builder makes the final state "saturate" for this reason. • 4c0fad4 2021-07-06 Rewrites the look-back comparisons as differences from the last state, because Clang was keeping masked copies in the hot loop; the comment reports a speed-up factor of two. • cccbf46 2021-07-06 Turns the block loop into a do-while, since at least one block is known to exist.

### re2-045 — Do not record a provisional result that the next step will certainly replace
Lens: branching-fast-paths · Source: RE2
Principle: In a loop that keeps "best so far", test whether the next step is guaranteed to produce a better one. If so, skip saving the current one.
Why it is faster: Saving means several stores, repeated per element in runs where every position is a valid but not final answer. One look at the next action replaces them. The look-ahead costs a little where it never helps.
Applies elsewhere: Web / backend: Coalesce progress or presence updates when a newer one is already queued. • Native / systems: Dead-store elimination by hand in max-tracking and checkpoint loops. • Audio / DSP / graphics: Skip a parameter ramp that the next event overrides at once. • Embedded: Avoid writing flash for a value about to change again.
Watch out: The replacement must be certain, not likely, and must overwrite every field of the older result. Measure an unfavourable input as well.
Seen in RE2: 0a38cba 2010-03-02 The one-pass engine skips saving a match when the next byte certainly leads to another, better one. A comment reports about 45% less time in the loop for the DotMatch benchmark, a cost of about 10% where the test is useless, and about 10% better results from its goto form than from nested ifs.

### re2-046 — Continue with the last child directly instead of pushing and popping it
Lens: branching-fast-paths · Source: RE2
Principle: In a walk with an explicit stack, the item pushed last is popped at once. Assign it to the current variable and jump back to the top of the loop instead.
Why it is faster: It removes a store, a load and a stack-pointer update per node, and chains with one child run without touching the stack. At most one entry per branching node remains, so the stack can be half as large.
Applies elsewhere: Web / backend: Walking JSON, DOM or dependency trees with an explicit stack. • Native / systems: Tail calls by hand; quicksort recursing into the smaller half only. • Audio / DSP / graphics: Traverse a BVH by descending into the near child directly. • Embedded: Smaller worst-case stacks let traversal run in fixed RAM.
Watch out: Keep the original visiting order if it matters. The jump makes the control flow harder to read, so keep the loop small.
Seen in RE2: 4780965 2016-04-06 Applies this to the closure walks of the DFA and NFA; the DFA's preallocated stack drops from two entries per instruction to one. • 30200d4 2016-05-23 Does the same in the one-pass analysis.

### re2-050 — Turn a per-call division into a per-object limit
Lens: cpu-microopt · Source: RE2
Principle: A test such as "size × length must stay under a cap" has one operand fixed per object. Solve for the other operand once and compare against the stored limit.
Why it is faster: Integer division takes many cycles and is not needed per call when the divisor never changes. The stored limit makes the test one comparison and also avoids overflow in the product.
Applies elsewhere: Web / backend: Store "requests allowed per window" instead of deriving it per request. • Native / systems: Hash tables: store the grow threshold rather than compute the load factor. • Audio / DSP / graphics: Store samples per block and reciprocal step at configuration. • Embedded: Valuable on cores without a hardware divider.
Watch out: Recompute the limit when the object changes. Handle size zero when building, and keep the rounding of the original expression.
Seen in RE2: 0dade9f 2021-10-27 Stores the largest text the bit-state engine accepts when the program is compiled, so matching no longer divides.

### re2-052 — Fix a sentinel at a compile-time constant so the hot loop needs no register for it
Lens: compiler-build · Source: RE2
Principle: If a loop compares with a value that varies per instance only because of how things were numbered, change the numbering so the value is always the same constant.
Why it is faster: A constant can be an immediate operand. That frees a register, and in a tight unrolled loop one register less can remove spills to the stack.
Applies elsewhere: Web / backend: Generated parsers: reserve fixed ids for end and error. • Native / systems: Interpreters and scanners: fixed opcodes or token ids for exits. • Audio / DSP / graphics: Normalise filter coefficients so one of them is always 1. • Embedded: Cores with few registers benefit most; also align buffers so masks are constants.
Watch out: The gain depends on register pressure, so confirm it in the compiled code. The unused numbers in between must never be reachable.
Seen in RE2: baadb36 2021-07-06 Always numbers the final state of the shift-based scanner 9, whatever the prefix length; the message explains that this frees a register and avoids spills.

### re2-056 — While in the resting state, jump to the next interesting byte with a bulk search
Lens: simd · Source: RE2 · Also: Vectorscan
Principle: If only one input value can leave the initial state, there is no point stepping through the others. Call an optimised search for that value and resume the machine there.
Why it is faster: Library byte searches compare 16 to 64 bytes per step, while a table-driven machine does one dependent load per byte. The gain grows with the distance between candidates; when candidates are dense, call overhead can eat it.
Applies elsewhere: Web / backend: Scan logs or templates for a delimiter before parsing. • Native / systems: Lexers in comment or string bodies; protocol resynchronisation on a marker. • Audio / DSP / graphics: Skip silent or transparent runs with a vector test. • Embedded: Use a peripheral's address or character match to sleep until the marker.
Watch out: Pick a rare byte if there is a choice. In text where the byte is common the search returns at once every time; consider switching the skip off after many short hops. For several patterns, search for a small set of bytes that each one must have at the same fixed distance.
Seen in RE2: 0a38cba 2010-03-02 The first release uses memchr in the DFA start state when one byte alone leads out of it, and in the NFA when no thread is active. • 4744450 2016-04-15 Gives the bit-state backtracker the same skip. • eb69e91 2018-05-05 Replaces the DFA's own first-byte analysis with the program-wide one. • Also seen in Vectorscan (vectorscan-009): 904e436f11 2015-10-20 Present in the import (src/hwlm/hwlm.c): a skip step for inputs of at least 16 bytes, with a second, better filter for the case in which only certain groups are on. • 69933edf68 2016-06-30 Added the method for any byte class to this step. • c58424cab3 2016-07-01 Reduced the byte classes used for it. • d574557200 2016-07-18 Takes the part of a pattern mask that reaches beyond the string into account when the skip step is chosen. • 68a35ff3b8 2016-12-22 Gives the analysis longer literals than the matcher itself uses. • 1584da9025 2017-01-10 Leaves the step out in front of the matcher for a single string.

### re2-060 — Record only the head of a contiguous group and expand it when used
Lens: memory-layout · Source: RE2
Principle: If items always enter a set as whole contiguous groups, store the first id of each group. The members are implied by the layout and are walked when the set is processed.
Why it is faster: Keys get shorter, so hashing, comparing and copying them is cheaper, and more of them fit in a memory budget. Expansion is a sequential walk over adjacent items, which the prefetcher handles well.
Applies elsewhere: Web / backend: Send range or page ids instead of row ids between services. • Native / systems: Store extents rather than blocks; basic-block ids rather than instruction ids. • Audio / DSP / graphics: Reference a draw batch by its first index. • Embedded: Encode register groups by base address with an end marker.
Watch out: Works only if groups are always entered at the head. A jump into the middle needs its own head or the implied members are wrong.
Seen in RE2: 8eb6235 2016-03-16 Moves the execution engines to flattened programs in which alternatives sit next to each other in lists; DFA states then hold list heads rather than each instruction. • 5a982a6 2019-03-14 Applies the same observation to the backtracker by giving list heads their own dense ids.

### re2-061 — Pack a transition's target, conditions and side effects into one word
Lens: memory-layout · Source: RE2
Principle: Give each table entry a fixed bit layout holding the next state, the conditions to check and the effects to apply. Reserve an impossible combination as the "no transition" marker.
Why it is faster: One load brings everything the step needs, and "nothing special" is a single mask test on the common path. Parallel arrays would cost a load each and more cache lines.
Applies elsewhere: Web / backend: Pack permission bits and handler index into one route entry. • Native / systems: Bytecode operands, page-table entries, decode tables with length and value. • Audio / DSP / graphics: Encode next step, gain ramp and trigger flags per sequencer step. • Embedded: Command tables in flash with opcode, length and flags in one word.
Watch out: Field widths become hard limits; check them when building and fall back when exceeded. The entry count multiplies quickly with table width.
Seen in RE2: 0a38cba 2010-03-02 The one-pass engine in the first release packs the next node index, empty-width conditions and capture bits into 32 bits. "Impossible" is encoded as a pair of conditions that cannot both hold, so it needs no test of its own.

### re2-062 — Merge consecutive stack entries that differ only by a step
Lens: memory-layout · Source: RE2
Principle: A loop that pushes one alternative per input element fills a stack with entries of the same kind at successive positions. Store the first plus a repeat count, and unwind the count when popping.
Why it is faster: A long run takes one slot rather than one per element, so the stack stays in cache and rarely grows. Pushing becomes a compare and an increment.
Applies elsewhere: Web / backend: Coalesce queued events such as "item n changed" into ranges. • Native / systems: Undo logs, free lists of adjacent blocks, dirty-page lists. • Audio / DSP / graphics: Merge repeated note or tile commands with increasing index. • Embedded: Queue DMA descriptors as ranges, not single words.
Watch out: Check for an empty stack and for overflow of the counter. Entries that carry extra state must not be merged. Measured for this catalogue on a Ryzen 9 7900X: without mergeable entries it ran at 0.63x to 0.72x on 5000 or more entries; runs of 8 on 5000 entries gave 0.80x to 0.84x.
Seen in RE2: bc03e48 2019-03-05 Run-length encodes the backtracker's job stack and cuts its initial size from 4 KiB to 1 KiB. • 0f15a35 2019-03-05 Fixes a bug in the first version, which looked at the top entry even when the stack was empty.

### re2-063 — Share parallel candidates' data by reference count and copy only on change
Lens: memory-layout · Source: RE2 · Also: CRoaring, DataFusion
Principle: When many candidates carry the same record and few steps modify it, let them point to one shared record. Copy it only at the step that writes.
Why it is faster: Splitting a candidate becomes a counter increment rather than a copy whose size grows with the record. Shared records also occupy fewer cache lines. The cost is count maintenance and one indirection.
Applies elsewhere: Web / backend: Share request context between subtasks and clone on modification. • Native / systems: Persistent data structures, snapshots, interpreter environments. • Audio / DSP / graphics: Share sample buffers or envelopes among voices until one is edited. • Embedded: Pass message buffers by reference count between tasks.
Watch out: Every path must release its reference; leaks are easy with early exits. Atomic counts across threads can cost more than small copies. With one count per block, a write copies a single block, and a sole remaining owner copies nothing.
Seen in RE2: 881b7b8 2016-05-03 Makes NFA threads shared and effectively immutable, copying them only when a capture is recorded. The message argues that changing a counter is cheaper than copying at least two pointers, and expects better cache behaviour, with memory savings mainly at high fan-out. • Also seen in CRoaring (croaring-027): 22c4010f51 2016-05-06 Implemented copy-on-write at the container level. • 4e5b06a07a 2016-05-10 Made it an option per bitmap. • a4e0d476ac 2025-09-30 Added a call that makes all shared containers of a bitmap private again. • 5dc55bea5d 2023-05-08 Made the reference counts atomic. • Also seen in DataFusion (datafusion-107): db8796d24f 2026-08-21 Most of the session state moves behind an `Arc`, and changes go through `Arc::make_mut`. The part that changes for every query stays outside, so that it does not force a copy.

### re2-066 — Keep a field narrow and move rare large values to a side table
Lens: memory-layout · Source: RE2 · Also: Git
Principle: If a counter or length almost always fits in a small field, use the small field and reserve its maximum as "look in the side table". Only the rare overflow pays for the lookup.
Why it is faster: Every object gets smaller, and the common path adds just one comparison. The side table can be slow, even locked, as almost nothing reaches it.
Applies elsewhere: Web / backend: Store short strings inline and long ones by reference. • Native / systems: Object headers with inline hash or lock bits that inflate on demand. • Audio / DSP / graphics: 8-bit deltas with an escape code for large jumps. • Embedded: Variable-length counters in packed logs.
Watch out: The transitions in both directions need tests, particularly the exact boundary. Threads that share a node need the same protection as with a wide field.
Seen in RE2: 34d900b 2010-05-10 Narrows the reference count to 16 bits with an overflow map. This is part of the change that shrinks a regular-expression node from 104 to 40 bytes by removing and reordering fields. The message says that, together with the instruction change, a typical compiled object uses about 60% less storage. • 88d5583 2016-03-02 Creates the map and its lock only when the first overflow occurs. • Also seen in Git (git-118): ac77d0c370 2018-04-14 Shrinks the size field of each object in the packing list to 31 bits and a flag; a size above that is read back from disk. Comparisons with a limit answer from the flag alone. A test setting forces the slow path for nearly all objects.

### re2-067 — Flatten chains of branch nodes into one contiguous list
Lens: memory-layout · Source: RE2
Principle: Binary "try this, else that" nodes that only lead to other nodes carry no work. Place the real targets next to each other, in order, with an end marker on the last, and drop the branch nodes.
Why it is faster: The interpreter no longer dispatches on nodes that do nothing, and its queues no longer hold them. Trying the alternatives is a linear walk over adjacent memory.
Applies elsewhere: Web / backend: Compile nested conditionals in rule engines to flat ordered lists. • Native / systems: Decision trees, bytecode, AST interpreters. • Audio / DSP / graphics: Flatten nested effect chains or draw groups before playback. • Embedded: Turn linked menus or state tables into constant arrays with end flags.
Watch out: Targets shared by several branches get duplicated. RE2 needed later fixes for this; keep heavily shared targets as jumps and bound the output size.
Seen in RE2: a3637a0 2016-03-06 Implements the flattening pass that removes the branch instructions. • 8eb6235 2016-03-16 Switches it on and moves all engines to the flattened form. • d96fd05 2016-03-23 Fixes a performance bug in the pass soon after. • 7906344 2017-02-13 Limits duplication that made some programs grow far too large when lists were flattened. • ae9cb49 2017-03-03 Further work against the same growth.

### re2-068 — Keep the list of holes to patch inside the holes themselves
Lens: memory-layout · Source: RE2
Principle: While building linked code, fields whose target is not yet known are unused memory. Use them to store the next pointer of the list of such fields, and keep head and tail so that two lists join in constant time.
Why it is faster: No list nodes are allocated, and joining lists writes one field rather than walking the first list. Building long concatenations of alternatives thus avoids quadratic time.
Applies elsewhere: Web / backend: Collect placeholders in generated output and fill them at the end. • Native / systems: Assemblers, linkers and JITs with forward references; free lists in general. • Audio / DSP / graphics: Chain unresolved buffer references while building a graph. • Embedded: Free-block lists stored in the free blocks.
Watch out: A hole must be wide enough for the link and must be patched exactly once. An unpatched hole looks like a valid link, so verify at the end.
Seen in RE2: 0a38cba 2010-03-02 The first release threads its patch lists through the instruction fields awaiting a target, and appends by walking. • e9d5179 2020-06-14 Stores the tail as well, so appending takes constant time. • 63d22de 2020-06-15 Corrects the accompanying comment a day later.

### re2-069 — Repeat an immutable subtree by reference, not by copy
Lens: memory-layout · Source: RE2
Principle: If nodes never change after construction, the same child can appear in several places. Count references and turn the tree into an acyclic graph.
Why it is faster: Expanding a repetition then costs one pointer per copy instead of a full clone. With nested repetition, cloning grows as the product of the counts, while sharing grows as their sum.
Applies elsewhere: Web / backend: Reuse immutable component or template fragments; structural sharing in state stores. • Native / systems: Expression graphs in compilers, persistent trees, copy-on-write pages. • Audio / DSP / graphics: Instance one mesh or pattern many times. • Embedded: Reference a constant menu or macro block from several places.
Watch out: A plain recursive walk still visits shared nodes once per occurrence, so give walkers a memo or a visit limit. Changing a shared node in place affects all users.
Seen in RE2: 0a38cba 2010-03-02 Reference counts exist in the first release so that the simplifier can build graphs rather than trees; the comment says this avoids an exponential blow-up in space. • 34d900b 2010-05-10 Narrows the counter as part of the reduction of node size.

### re2-072 — Grow storage as a speculative analysis progresses instead of reserving the worst case
Lens: allocation · Source: RE2
Principle: If an analysis usually fails early, do not allocate its maximum output up front. Append to a growing buffer, and copy to an exact-size block once it succeeds.
Why it is faster: The common failing case then touches only the few entries it reached, rather than reserving and later releasing a large block. Success pays a few regrowth copies, which stay linear in total.
Applies elsewhere: Web / backend: Parse optional structured fields into growing buffers, not the largest allowed size. • Native / systems: Trace recording, vectorisation attempts and plan enumeration. • Audio / DSP / graphics: Allocate analysis frames as a feature detector advances. • Embedded: Build the table in shared scratch memory and copy out only on success.
Watch out: Growing can move the block, so refresh any pointer into it after an append; RE2 had to add exactly that. If success is common and the size known, reserving once is better.
Seen in RE2: 0a38cba 2010-03-02 The first release reserved the maximum number of nodes in advance. • f07ea7a 2010-05-10 Trims the finished table to its real size, saving about 30% of its storage. • 5835165 2016-07-22 Builds the one-pass table in a growing vector. The new comment asks why a large amount of memory should be allocated up front for a large program that is unlikely to be one-pass.

### re2-074 — Count what can be pushed and allocate the scratch stack once
Lens: allocation · Source: RE2
Principle: If the number of pushes is bounded by how many items of certain kinds exist, count those kinds at build time and size the scratch buffer from the counts.
Why it is faster: One exact allocation at set-up removes growth checks from the hot loop and is smaller than a blanket bound based on the total item count, which leaves more cache and budget for useful data.
Applies elsewhere: Web / backend: Size result buffers from a parsed schema's field counts. • Native / systems: Compiler passes and regex or template engines with preallocated work lists. • Audio / DSP / graphics: Derive the voice or node queue length from the loaded patch. • Embedded: Compute stack needs at build time and place the buffer statically.
Watch out: The bound must be proven, since there is no growth path. Changing which items push means changing the count; assert the limit in debug builds.
Seen in RE2: 309a015 2016-04-08 Keeps a count of lists and of instructions by opcode. The message says this gives a correct upper bound on the size of a DFA state and lets the stacks of the DFA and NFA engines be downsized safely. • d6c2a0f 2018-12-21 Uses uninitialised fixed arrays for these stacks.

### re2-075 — Skip clearing memory that the algorithm never trusts
Lens: allocation · Source: RE2
Principle: If every element is written before it is relied upon, or a stale value is detected by a cross-check, allocate without initialising. Tell memory checkers about it explicitly.
Why it is faster: Clearing makes allocation proportional to capacity rather than to use, and it pulls every cache line into the cache. For objects created per call, that can outweigh the actual work.
Applies elsewhere: Web / backend: Request pooled buffers without zeroing when the full body will be overwritten. • Native / systems: Containers with a "resize without init" option for plain data. • Audio / DSP / graphics: Do not clear an output block that the mixer overwrites. • Embedded: Place large scratch arrays in a section the start-up code does not zero.
Watch out: Reading an undefined value is an error in some languages even if the algorithm tolerates it, and stale memory can leak secrets. Never expose elements beyond the written count.
Seen in RE2: e1f1721 2016-08-12 Began initialising the sparse arrays to avoid undefined behaviour, which made allocation linear in size. • 6a6df53 2016-08-29 Undid this a few weeks later because the performance degradation was too much, and fills the arrays only in memory-checker builds. • 16dd885 2017-10-04 Replaces the vectors holding the dense part, which still initialised elements, to get constant-time allocation back. • 03ac475 2017-11-14 Adjusts the memory-checker handling. • 75c7788 2018-08-30 Introduces a small array type for plain data that does not initialise and frees with a known size. • 04452af 2018-12-18 Uses that type for the compiler's instruction array. • 9bbdf9b 2019-01-11 Uses it in the sparse array.

### re2-079 — Take the shared lock once per operation, not once per step
Lens: concurrency · Source: RE2
Principle: If a long loop only needs a structure not to be torn down underneath it, hold a reader lock across the whole operation and upgrade to exclusive only for the rare teardown.
Why it is faster: Locking costs an atomic update on a contended line; per step it dominates, per operation it is spread over the entire input. Readers still run in parallel because teardown is the only exclusive case.
Applies elsewhere: Web / backend: Pin a configuration snapshot for a whole request. • Native / systems: Hold an epoch or read guard across a scan rather than per item. • Audio / DSP / graphics: Lock a sample bank once per audio block. • Embedded: Mask an interrupt once around a short batch, not per byte.
Watch out: Long holds delay the writer, and a thread that keeps the write lock blocks everyone else. Many short operations on many cores still contend on the reader count itself.
Seen in RE2: 0a38cba 2010-03-02 Each search in the first release holds the cache lock for reading; resetting the cache swaps it for the write lock, which that thread then keeps to the end of the search. • 2da2cd1 2018-12-13 Tried a reader lock sharded by CPU so readers would not share a line. • 92a2604 2018-12-18 Reverted the sharded lock five days later, so it is not a gain to copy from this history. • bc40cde 2020-03-04 Uses the native slim reader-writer lock on Windows; the message mentions about a 2% improvement over a standard mutex in the author's text parser.

### re2-080 — Leave the cached fast path when it stops paying for itself
Lens: scheduling · Source: RE2
Principle: A cache-based algorithm is only fast while entries are reused. Measure work done per entry built, and when it falls below a threshold hand the job to a steadier algorithm that needs no cache. It needs a fallback that gives the same answer.
Why it is faster: With almost no reuse, each input element pays the full construction cost plus the caching overhead, which can be much worse than never caching. A cheap ratio, checked only when the cache is flushed, bounds the worst case and costs the hit path nothing.
Applies elsewhere: Web / backend: Stop consulting a result cache for a tenant or query shape whose hit rate stays near zero. • Native / systems: Tracing JITs, memoised solvers and adaptive sort or join operators can all switch when the reuse ratio drops. • Audio / DSP / graphics: Abandon incremental redraw for a full redraw when most tiles are dirty. • Embedded: Disable a small software cache in front of flash when access is random.
Watch out: Do not judge on the first fill: warm-up always looks bad. If there is no fallback, bailing out turns slowness into failure, which is why RE2 had to exempt sets.
Seen in RE2: 0a38cba 2010-03-02 After a reset, the first release gives up on the DFA if it processed fewer than 10 bytes per state built. The comment puts building a state per byte at about 0.2 MB/s against about 2 MB/s for the NFA it falls back to. • 848dfb7 2019-06-13 Turns the bail-out off for pattern sets, because there no other engine can produce the answer.

### re2-081 — Make tables constant and remove start-up constructors
Lens: platform · Source: RE2 · Also: ClickHouse
Principle: Declare lookup tables as constants of plain types so that they live in read-only memory, and create the few objects that need code on first use instead of before main.
Why it is faster: Read-only pages are loaded on demand and shared between processes. Global constructors run in every program that links the library, used or not, and touch pages at the worst moment.
Applies elsewhere: Web / backend: Move module-level initialisation out of cold-start paths in serverless functions. • Native / systems: Libraries, plug-ins and command-line tools with short run times. • Audio / DSP / graphics: Ship wavetables and window functions as constant data. • Embedded: Const tables stay in flash and free scarce RAM.
Watch out: Tables of pointers may still need relocation at load time; offsets avoid that. Objects built on first use put a guard check into each access. Enforce it with a linter; an object defined in a header is otherwise built once in every file that includes it.
Seen in RE2: 1deddeb 2012-08-21 Removes global constructors; the predefined option objects become plain enum values converted on use. • bbfe781 2014-01-09 Makes the Unicode and Perl class tables const, to help move them into the .rodata segment; the message mentions Chrome for Android. • 44c5d16 2016-03-02 Builds the shared empty objects through a once-call rather than under a global mutex. • 4be2407 2022-11-29 Places those objects in static storage constructed on first use, which avoids both global constructors and false leak reports. • Also seen in ClickHouse (clickhouse-029): 5cf711bb5a 2021-01-11 Lets the local tool run without system tables, which saved building the time zone table, tens of milliseconds. • a003f50c82 2026-05-23 Declares thread-local memory tracker flags as constant-initialized, since the compiler had inserted a call to an initialization routine at each access. • d8dd3ffde8 2026-11-19 Removes static initializers and adds lint rules for them. The changelog counts about 700 fewer at the start of every program.
