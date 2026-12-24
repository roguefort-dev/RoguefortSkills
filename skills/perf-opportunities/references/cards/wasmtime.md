# Wasmtime — technique cards (25)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### wasmtime-NNN " wasmtime.md

### wasmtime-001 — Follow aliases to the original before you test for equality
Lens: algorithms · Source: Wasmtime
Principle: When entries can stand for other entries, compare what they finally point to, not the entries themselves. More of them turn out to be equal, and each match found creates another alias that helps the next comparison. The links must not form a cycle, or the walk needs a stop.
Why it is faster: A missed match costs a new record, plus all later work on that record. Resolving first costs a short walk along the links, usually zero or one step. The saving grows because items that merged early let later items merge as well.
Applies elsewhere: Web / backend: Redirect chains and merged customer accounts. • Native / systems: Symbolic links, union-find sets, copy propagation. • Audio / DSP / graphics: Instances that share one mesh or sample. • Embedded: Register names that refer to the same hardware register.
Watch out: Long chains make each resolve slow; shorten them by pointing entries directly at the end. Self references and cycles need separate handling. Measured for this catalogue on a Ryzen 9 7900X: found 66-70.3% instead of 34.1-46.5% of the needless joins, but ran at 0.11-0.35x the speed of one plain round
Seen in Wasmtime: 9715d91c50 2022-09-27 Where control flow joins, the function builder resolves aliases before it counts how many different definitions arrive. On pulldown-cmark the message reports 15.3% less memory at peak, 4.1% less allocated in total and 5.4% fewer instructions.

### wasmtime-002 — Number an ordered list with gaps and renumber everything when a repair gets long
Lens: algorithms · Source: Wasmtime
Principle: To answer "does A come before B?" in a linked list, give the items rising numbers with gaps. An insertion takes a number from the gap. When no number is left, push only the next few items along, and if that repair grows beyond a limit, renumber the whole list with fresh gaps.
Why it is faster: The order test becomes one integer compare. Local repairs are cheap while gaps are nearby. After many insertions in one place the crowded region gets longer with every insertion, so each repair walks further. A full pass costs one walk but restores all gaps, and many insertions pay for it together.
Applies elsewhere: Web / backend: Drag-and-drop order of rows in a database, without rewriting all rows. • Native / systems: Instruction lists, linked blocks, ordered log segments. • Audio / DSP / graphics: Layers and tracks with insertions between neighbours. • Embedded: Priority lists of tasks that change at run time.
Watch out: The numbers can overflow, so choose a type for the longest list times the step. Many insertions at one point remain quadratic in theory. The snippet leaves out the midpoint that the project takes when a gap is free. Measured for this catalogue on a Ryzen 9 7900X: 0.71-1.09x when new items land anywhere; blocks of 64 items were 88.9-98.4x against 20-21.4x with 4,000 at one place
Seen in Wasmtime: 91343f208d 2018-01-22 Local renumbering of instructions got a limit, after which the whole function is renumbered in steps of 10. The message reports 4826 s to 15.8 s for compiling a Python interpreter and 1257 s to 75 s for godot, while AngryBots1 went from 22.9 s to 23.1 s.

### wasmtime-003 — Test "is an ancestor of" with two integer compares
Lens: algorithms · Source: Wasmtime
Principle: Walk a tree once and give every node its visiting number, plus the largest number in its subtree. A node lies inside a subtree exactly when its number is in that range. The tree must stay unchanged, or the numbers must be computed again.
Why it is faster: Climbing from a node to the root costs one likely cache miss per level. The range test reads two small records and compares integers, whatever the depth. One linear walk prepares it.
Applies elsewhere: Web / backend: Category trees, comment threads and organisation charts in a table. • Native / systems: Process trees, scopes, class hierarchies. • Audio / DSP / graphics: Scene graph and layout tree queries. • Embedded: Menu trees stored in flash with fixed numbers.
Watch out: Every change of the tree makes the numbers wrong until they are computed again. Nodes that cannot be reached from the root need a mark of their own, or they look like the root. Measured for this catalogue on a Ryzen 9 7900X: 0.02-5.84x (middle 0.36x) when a new tree gets only 0.1 questions for each node, and 0.28-14.5x (middle 0.72x) at one question for each
Seen in Wasmtime: a888b2a6f1 2017-12-08 Added pre-order numbers for the dominator tree (the tree that tells which block every path to another block must pass through). • 3a14fa398e 2025-09-03 The numbers became part of the normal dominator tree, so alias analysis and other passes no longer need a second structure for the constant-time test.

### wasmtime-004 — In nested data, check each item only against its nearest enclosing one
Lens: algorithms · Source: Wasmtime
Principle: If items are visited in the order of a tree walk and a conflict with a distant ancestor would already have shown up at a nearer one, one check per item is enough. Keep the current chain of ancestors on a stack. This needs a property that passes along the chain.
Why it is faster: Comparing all pairs grows with the square of the group. Sorted by visiting number, the nearest ancestor is found by popping items from the stack that do not enclose the new one. Every item is pushed and popped at most once, so the whole pass is linear after sorting.
Applies elsewhere: Web / backend: Validating nested date ranges, price rules or HTML-like markup. • Native / systems: Scopes, lock hierarchies, nested memory regions. • Audio / DSP / graphics: Clip rectangles and nested groups. • Embedded: Checking nested protection regions at start-up.
Watch out: The shortcut holds only for properties that carry over along the chain; "enclosing rule has the same owner" does, "some ancestor has the same color" does not. In the snippet both sides agree on whether a conflict exists, not on how many are reported. Measured for this catalogue on a Ryzen 9 7900X: 1.05-1.1x flat and 0.01-0.69x (middle 0.42x) nested for a sorted forward scan over this card with 20,000 ranges
Seen in Wasmtime: c6bb7afa07 2018-01-22 The checker for groups of values that share a register looks for interference only with the nearest dominating member, and uses pre-order numbers for the tests. The message says this verification became about twice as fast.

### wasmtime-006 — Leave a scope by making its entries invalid, not by deleting them
Lens: algorithms · Source: Wasmtime
Principle: A map whose entries belong to nested scopes does not have to remove them at the end of a scope. Store with each entry the depth and a generation number. Every new scope gets a fresh generation for its depth, and an entry counts only if the generation at its depth is still the same.
Why it is faster: Leaving a scope is one pop, however many entries it held. Lookups pay for one extra compare. Old entries stay until the same key is inserted again and overwrites them in place, which also avoids the cost of deletion in the hash table.
Applies elsewhere: Web / backend: Nested translation or theme overrides. • Native / systems: Symbol tables of compilers, transaction-local caches. • Audio / DSP / graphics: Inherited style lookups while walking a scene. • Embedded: Nested configuration contexts without a heap.
Watch out: Dead entries hold memory until they are overwritten or the map is dropped. Generation numbers must not wrap around within one use. This form allows no shadowing: a key can have one valid entry at a time.
Seen in Wasmtime: 42af6d59bf 2017-09-20 Added a hash map with scopes for finding repeated computations; leaving a scope removed the elements inserted in it. • 2be12a5167 2022-10-11 The map changed to generation numbers per depth, so that entries of a closed scope are ignored and later replaced. • a18d7abdc6 2026-11-17 The depth of a block is now read from an array filled when the block is entered, instead of searching the list of open blocks for it.

### wasmtime-009 — Simplify each expression when it is created and look it up before adding it
Lens: algorithms · Source: Wasmtime
Principle: Build expressions through one function that first applies simplifying rules and then looks for an equal existing node. Operands are finished before the nodes that use them, so one pass sees everything in its best form. If several forms are worth keeping, link them and pick the cheapest at the end.
Why it is faster: Separate passes that each walk the whole program must be repeated, because one pass opens chances for another. With the rules at the point of creation, a node is written once, equal work appears once, and no list of users has to be updated.
Applies elsewhere: Web / backend: Query builders, template and rule compilers. • Native / systems: Compilers, symbolic math, build graphs. • Audio / DSP / graphics: Shader and audio graph compilers. • Embedded: Generators for state machines or tables.
Watch out: A rule can only use what is known at creation; facts that appear later are missed. Order the operands of commutative operations first, or a + b and b + a stay different. Linked forms can multiply, so limit their number.
Seen in Wasmtime: 2be12a5167 2022-10-11 Added this kind of optimizer to Cranelift: rules run as nodes are created, all forms of a value stay linked, and a single forward pass finds the cheapest one. • f980defe17 2022-12-06 It was rewritten to work directly on the normal program form, with one pass that simplifies and one that places the results. • 1faff8c2ce 2023-01-19 Switched on by default for optimized builds. • 82c0a09b54 2025-03-26 Results that are always better replace the original instead of being linked to it, which made a structure for merging classes unnecessary.

### wasmtime-010 — Clean up the end of the output while you write it
Lens: algorithms · Source: Wasmtime
Principle: Many small improvements concern only the last few items written, such as a jump to the very next position. Remember the open items at the tail and fix them when the next one arrives. No second pass is needed.
Why it is faster: The data is still in cache and in registers, and removing something at the end is a change of the length. A later pass has to read everything again and move what follows each gap.
Applies elsewhere: Web / backend: Joining text pieces or patch operations while appending. • Native / systems: Assemblers, bytecode writers, log compaction. • Audio / DSP / graphics: Merging draw calls or MIDI events with the last one. • Embedded: Joining register writes in a command list.
Watch out: If something else already points into the tail, such as a label at the end of the dropped item, it has to move too; the project tracks these labels. In the snippet, an empty block gives several labels at one position, which is fine. Measured for this catalogue on a Ryzen 9 7900X: always a gain, but if the order of the blocks is known, looking at the next one before writing was faster: 1.89-5.5x against 1.73-4.76x with 300 blocks
Seen in Wasmtime: 72e6be9342 2020-05-16 The code buffer of Cranelift keeps track of the branches at its tail. While code is written it removes jumps to the next position, swaps the two directions of a branch and redirects labels of blocks that only jump.

### wasmtime-011 — Keep the earliest deadline of open references instead of measuring twice
Lens: algorithms · Source: Wasmtime
Principle: When short references may only span a limited distance, note for each open one the last position where it can still be repaired. Only the smallest deadline matters while writing. When it comes near, insert a relay and go on.
Why it is faster: The other way is to assume sizes, lay everything out, find references that are too long, enlarge them and repeat. The deadline test is one compare per block, output is final after one pass, and short forms are used wherever they fit.
Applies elsewhere: Web / backend: Little direct use; similar for batches with an oldest-item limit. • Native / systems: Assemblers, literal pools, linkers for fixed-width instructions. • Audio / DSP / graphics: Command buffers with limited jump distance. • Embedded: Thumb and similar code with short branches.
Watch out: The room estimate must be an upper bound, or a reference is lost. A block longer than the reach needs a check inside it. A jump around the relays is needed where control would run into them. Measured for this catalogue on a Ryzen 9 7900X: 0.65-0.8x with 30 blocks and 0.75-1.25x with 1,000 or more and near targets
Seen in Wasmtime: 72e6be9342 2020-05-16 Added relays to the code buffer, written just before a branch would go out of range, without a repeated layout. • 4f1b38f022 2023-08-07 References that remain open across such an island always got a relay there, so that they were not looked at again at every later island, which had been quadratic. Later the same month (f8c03d5acb) this was replaced: open references wait in a heap ordered by deadline, and only those that are due get a relay.

### wasmtime-013 — Move the survivors to a fresh area instead of releasing the dead
Lens: algorithms · Source: Wasmtime
Principle: If few objects survive, copy them to an empty area and reuse the old area as a whole. Leave the new address in the old object so that later references find it. The area itself serves as the list of objects still to be scanned.
Why it is faster: The cost depends on the survivors only; dead objects are not touched. Copies lie side by side, and free space is one piece, so allocation is only a pointer increase. The price is a second area of the same size.
Applies elsewhere: Web / backend: Rebuilding a map with only the valid entries. • Native / systems: Young generation of collectors, log compaction. • Audio / DSP / graphics: Defragmenting GPU or sample memory. • Embedded: Compacting a flash sector into a spare one.
Watch out: All references must be found and updated, including those held by foreign code. With many survivors, copying costs more than a free list. Half of the space stays unused between collections. Measured for this catalogue on a Ryzen 9 7900X: 1.77-1.8x (240 KB) and 26.3-26.9x (8 MB) with a third alive, where bump allocation inside free pieces gave 2-2.03x and 29.9-30.3x
Seen in Wasmtime: 2dd03bc19d 2026-04-29 Added a copying collector with two halves, which keeps the list of pending objects and the new addresses inside the heap. • f4f14d552c 2026-05-22 It became the default collector.

### wasmtime-016 — Leave a cheap note and build the full context only when someone asks
Lens: laziness · Source: Wasmtime · Also: CPython
Principle: If each call sets up a context that is hardly ever read, store only a few words that suffice to create it later. The first reader builds it. Everything the later construction needs must still be available and unchanged then.
Why it is faster: Setting up means allocation, table entries and matching clean-up for each call. The note is a few stores into the current stack frame, and leaving restores one pointer. Only calls that really need the context pay for it.
Applies elsewhere: Web / backend: Request-scoped loggers, transactions and user objects. • Native / systems: Debug names, exception context, trace spans. • Audio / DSP / graphics: State objects for effects that are usually bypassed. • Embedded: Fault context created only in the fault handler.
Watch out: Notes on the stack become invalid when the call ends, so a context that survives must not point to them. Errors and early exits have to restore the pointer as well. Measured for this catalogue on a Ryzen 9 7900X: 0.96-0.99x if every call asks; a stock of finished contexts was faster from one asking call in five: 4.37-6.4x against 1.41-2.99x
Seen in Wasmtime: 946f7633b3 2026-06-26 Calls between two components put a small record on the stack of the connecting code; the full thread object is made when the host needs it. • 0147096be6 2026-11-04 Lending a resource no longer forces that object into existence. In instructions executed, the message reports 8.49 times faster for cm-online-stats, a benchmark with very many such calls. Compiling took up to 1.03 times more instructions. • 3e0ee3fbfd 2026-11-09 More of the lending was moved into the connecting code; another 1.65 times by instructions on the same benchmark, with about 1.05 times more instructions for compiling. • Also seen in CPython (cpython-036): ae0a2b7562 2021-07-26 Calls work on a small internal frame; the frame object that programs can inspect is created only when something asks for it. • abb15420c1 2023-10-31 Computes the line number of an entry in an error trace when it is read, not when the entry is created. • 375c94c75d 2024-04-29 Computes the line number for trace functions only when it is asked for.

### wasmtime-024 — Choose between cleaning and growing by the size of the last survivors
Lens: amortization · Source: Wasmtime
Principle: When a heap or cache is full, compare its capacity with what was still alive after the last cleaning. If the capacity is more than twice that, clean first. Otherwise grow, by a factor and not by a fixed amount.
Why it is faster: Cleaning costs time in proportion to the live data. If much garbage can be expected, that time buys much space. If nearly everything is alive, cleaning brings nothing and would soon be needed again. With doubling, each cleaning is paid for by many allocations.
Applies elsewhere: Web / backend: Caches with expired entries, session tables. • Native / systems: Garbage collectors, log compaction, hash tables with deleted entries. • Audio / DSP / graphics: Cleaning up unused assets. • Embedded: Compacting flash storage.
Watch out: Before the first collection there is no value, so pick the start value on purpose; zero means "clean first". Real-time systems have to spread the cleaning over time. In the snippet a last collection before "out of memory" is missing when the heap was judged full of live data. Measured for this catalogue on a Ryzen 9 7900X: 0.48-0.53x if everything lives and 0.73-0.79x for short runs; with much garbage 0.8-1.17x, where the gain is a smaller heap
Seen in Wasmtime: db598c4927 2026-04-10 Added this rule for the garbage-collected heap, which had always grown to its limit first. The message explains it with programs that make much garbage but keep little, and with better use of the caches. • 9a0b0e0df8 2026-05-21 The reference-counting collector also starts when its list of stack references has doubled since the last collection. The message says that the sweep times from the related issue could not be reproduced on the author's machine.

### wasmtime-026 — Do not count references that live only on the stack
Lens: amortization · Source: Wasmtime
Principle: With reference counting, copies in local variables change counters all the time. Keep instead a list of objects that may be in use by running code, each with one count. Now and then compare the list with the real stack and release what is no longer there.
Why it is faster: A counter update is a read, a write and often a cache miss for an object that would not be needed otherwise. Entering an object in the list is one store. Checking the stack costs time in proportion to its depth and is spread over many operations.
Applies elsewhere: Web / backend: Native add-ons that hold script values. • Native / systems: Language runtimes, object caches, component systems. • Audio / DSP / graphics: Shared buffers used within one block. • Embedded: Rare; needs a way to find stack references.
Watch out: The walk must find every reference; a missed one is freed while in use. Objects are released later than with plain counting. When the table stays full after a sweep, it has to grow.
Seen in Wasmtime: f30ce1fe97 2020-06-15 Counts for references held by WebAssembly code change only when they are stored in a global or a table, or enter the list. A walk over the stack with precise maps finds the ones still in use.

### wasmtime-031 — Prefer the free slot that last held the same thing
Lens: caching · Source: Wasmtime
Principle: When slots keep part of their setup after use, choose for a new request the slot that last served the same kind. Limit how many unused slots may stay prepared, or in time every slot of the pool holds memory.
Why it is faster: A matching slot skips the expensive part of the setup and finds warm pages. Taking the most recently used one first improves the odds. Without a limit the memory in use grows to the size of the pool, not of the load.
Applies elsewhere: Web / backend: Database connections with prepared statements, warm function instances. • Native / systems: Thread pools with per-task caches, build workers. • Audio / DSP / graphics: Decoder instances already set to a sample rate. • Embedded: Radio or bus settings kept from the last transfer.
Watch out: Slots must be cleaned of private data even for the same kind. The lists have to stay consistent, since each slot is in more than one of them. Measured for this catalogue on a Ryzen 9 7900X: counted model: keeping slots by kind without a limit cost the same or less, but 10-484 prepared slots waited, against 10-249 with limit 100
Seen in Wasmtime: 6011420557 2022-02-02 Pool slots remember the module they last served, with one free list per module and constant-time updates; with a matching slot several mapping calls are avoided. • 8ffbb9cfd7 2023-02-01 The choice now has the three steps shown, with a configurable limit. The message explains that the former random choice in the no-match case led to every slot being used, so memory grew with the number of slots.

### wasmtime-034 — Put the default at the end of the table and clamp the index to it
Lens: branching-fast-paths · Source: Wasmtime
Principle: A table lookup with a default for unknown keys can do without its range branch. Store the default as the last entry and use the smaller of the key and the last position. Keys must be unsigned, or changed to unsigned first.
Why it is faster: The range check becomes a conditional move, which is never mispredicted. For a jump table only the one indirect jump remains. If keys are nearly always in range, the old branch was predicted well and the gain is small.
Applies elsewhere: Web / backend: Status code to message or category tables. • Native / systems: Interpreters, state machines, character classes. • Audio / DSP / graphics: Lookup tables with a border value. • Embedded: Command dispatch from a serial protocol.
Watch out: A signed negative key turns into the default only if it is read as unsigned. Entries that are data may be cached far apart, so a rare default can still cost a miss. Measured for this catalogue on a Ryzen 9 7900X: 0.99-1.53x if hardly any key is unknown, 0.22-0.85x if each key waits for the last answer, 0.87-0.92x for functions
Seen in Wasmtime: 7d790fcdfe 2023-02-24 Jump tables on x64 clamp the index with a conditional move and hold the default target as the last entry, so one branch is left. The effect was very small: SpiderMonkey 1.01 times faster by instructions with no significant change in cycles, and pulldown-cmark 1.01 times faster by cycles, while executing very slightly more instructions there.

### wasmtime-038 — Split scattered cases into runs, search the run, then index
Lens: branching-fast-paths · Source: Wasmtime
Principle: Many case values with gaps fit neither one table nor a chain of comparisons. Sort them, collect neighbouring values into runs, find the run by binary search and use a table inside it.
Why it is faster: One table over the full range wastes memory and cache on gaps. A chain of comparisons is linear in the number of cases. Runs give a few compares, which grow with the logarithm of the number of runs, and one indexed load.
Applies elsewhere: Web / backend: Error code tables, routing by numeric identifiers. • Native / systems: Interpreters, protocol parsers, Unicode property lookup. • Audio / DSP / graphics: MIDI controller maps, glyph coverage tables. • Embedded: Register maps with holes.
Watch out: Runs with a single member cost a table each; compare directly there. If a few values make up most of the traffic, test those first. Measured for this catalogue on a Ryzen 9 7900X: 0.95-1.54x with 3 runs and 0.73-2.35x with 200 single values; tables in two levels were 25.6-39.7x with 25 runs but larger
Seen in Wasmtime: 45efbf7973 2019-03-26 The switch helper of the function builder groups cases into runs, with a search over the runs and jump tables inside them. This commit documents these steps and removes comparisons that are always true when a run starts at 0.

### wasmtime-040 — Turn a list of rules into a decision tree
Lens: branching-fast-paths · Source: Wasmtime
Principle: If many rules test the same properties, do not try them one after another. Test a property once and follow the branch for its value to the rules that remain possible. Keep the order of precedence.
Why it is faster: Trying rules in sequence repeats the same loads and compares for each rule, and the cost grows with the number of rules. In a tree each test removes many rules, and a dense property can be a table jump.
Applies elsewhere: Web / backend: Routers, access rules, validation by field type. • Native / systems: Packet filters, pattern matching, instruction selection. • Audio / DSP / graphics: Event dispatch by type and channel. • Embedded: Command parsers in table form.
Watch out: Wildcard rules must be placed into every group they can match, at their place in the order. The tree has to be built again when rules change. Measured for this catalogue on a Ryzen 9 7900X: if the same combinations come again, answers kept by the whole key were faster: 1.8-2.27x with 12 rules, 97.4-195x against 9.26-14.7x with 1,500
Seen in Wasmtime: bfc6aad184 2023-01-23 The generator for Cranelift's matching rules was replaced by one that finds a more efficient order of tests. Compiling pulldown-cmark and SpiderMonkey takes 2% fewer instructions. • ed4c857082 2021-11-11 Its predecessor for a while merged branches with neighbouring precedences into ranges, so that more rules could share tests. This was removed in May 2022 (2af8d1e93c), because the generated code was the same without it.

### wasmtime-044 — Build on a result that is still needed anyway
Lens: cpu-microopt · Source: Wasmtime
Principle: When a value such as `a + b` is used on its own and also inside a longer expression, derive the longer one from the shorter one. Folding everything into one instruction looks shorter but keeps the old inputs alive.
Why it is faster: Processors have few registers. Reading `a` and `b` again means that both must stay in registers next to their sum, and in dense loops something else is then written to the stack and loaded back. One extra use of the sum costs nothing.
Applies elsewhere: Web / backend: Small effect; relevant in WebAssembly and typed-array kernels. • Native / systems: Ciphers, hashes, compression loops. • Audio / DSP / graphics: Filter kernels with many live values. • Embedded: Cores with 8 or 16 registers.
Watch out: If the sum is not needed elsewhere, folding it into the address is better. Integer wrap-around must be the same in both forms. Look at the generated code, since compilers rearrange such expressions. Measured for this catalogue on a Ryzen 9 7900X: 1-1.03x if the sum is used only for the load; compiled Rust was equally fast in both forms
Seen in Wasmtime: 24814d8b6c 2026-10-13 On x64, 32-bit sums that are shared are used as a base instead of being folded into the address calculation again. For a ChaCha20 loop on an AMD Ryzen AI Max+ 395 the message reports 163 to 141 instructions, 52 to 37 stack operations and 7.3% more throughput.

### wasmtime-058 — Check that a buffer holds one value by comparing blocks
Lens: simd · Source: Wasmtime
Principle: To test whether every byte of a buffer has the same value, compare it with a prepared block of that value through the library compare function. Go block by block, with a shorter compare for the rest.
Why it is faster: A loop over bytes with an early exit is hard for compilers to vectorise, and in builds without optimisation or with extra checks it runs one byte at a time. The library function is vectorised in every build and stops at the first difference.
Applies elsewhere: Web / backend: Zero-page detection before storing or sending blocks. • Native / systems: Checks of guard patterns, sparse file writing. • Audio / DSP / graphics: Detecting silence or empty tiles. • Embedded: Checking erased flash, which reads as all ones.
Watch out: The pattern block must fit in the cache together with the data. For a single value, comparing the buffer with itself shifted by one byte needs no block at all. Measured for this catalogue on a Ryzen 9 7900X: 0.37-0.68x for random bytes; comparing the block with itself one place on gave 0.64-1.1x there
Seen in Wasmtime: 48c6579c9a 2026-10-27 The check that freed heap memory still holds its fill pattern compares blocks of up to 4096 bytes with a constant block. It is used in checked and fuzzing builds; the message gives about 120 times faster for a test case that had timed out.

### wasmtime-065 — Clear the first part of a buffer by hand and give the rest back
Lens: memory-layout · Source: Wasmtime
Principle: To reset a reused memory region to zero, overwrite a limited first part and return only the pages behind it to the system. Set the limit to what typical users touch.
Why it is faster: Returned pages cost a system call, a flush of address translations on the cores involved, and a page fault at the next touch. Overwriting a few pages costs a fraction of that and keeps them present. For large, mostly untouched regions the return is cheaper and frees memory.
Applies elsewhere: Web / backend: Large pooled buffers in servers. • Native / systems: Thread stacks, arenas, sandbox memory. • Audio / DSP / graphics: Scratch buffers for effects with rare long tails. • Embedded: No paging there; clear only the part that was used.
Watch out: Clearing touches pages that were never used and makes them resident, so a high limit wastes memory with many slots. If the region starts with an image instead of zeros, copy the image back. Measured for this catalogue on a Ryzen 9 7900X: 0.98-1.03x with 64 KB kept of 64 MB, 0.98-1.11x with 900 pages written; 1 MB kept gave 0.77-2.31x with 4 MB
Seen in Wasmtime: d3a6181939 2022-11-04 Added settings that keep a first part of pooled memories, tables and stacks resident by clearing it. Defaults did not change in that commit. • 65c5190557 2026-09-26 An embedder can release the kept memory of idle slots, because it otherwise follows the highest load ever seen.

### wasmtime-067 — Put a small description of the contents into the object header
Lens: memory-layout · Source: Wasmtime
Principle: If a pass over many objects has to know where their references are, store that as bits in the header of each object. Objects that do not fit the short form carry a mark that sends the reader to the full table.
Why it is faster: The header is loaded anyway, so the description comes free. A lookup by type costs a hash and one or two cache misses per object. Walking the set bits takes one step per reference, with no work for other fields.
Applies elsewhere: Web / backend: Type tags in serialised messages. • Native / systems: Collectors, deep copy, serialisers. • Audio / DSP / graphics: Scene nodes with a mask of dynamic properties. • Embedded: Records with a presence mask for optional fields.
Watch out: The bits must be set when the object is created and stay correct if its type can change. Header bits are scarce, so check who else uses them.
Seen in Wasmtime: 16933ffc81 2026-05-27 The copying collector stores a bitmap of 23 fields, or the kind of array, in spare bits of the header. The splay benchmark ran 1.07 to 1.08 times faster. • b2788afe82 2026-05-07 Before that, the descriptions of types were already entered into the heap when a module is started or the host prepares a type for allocation, not at each allocation.

### wasmtime-082 — Store with fast compression and improve entries that prove useful
Lens: scheduling · Source: Wasmtime
Principle: Write new cache entries with a cheap setting and count how often they are read. A background thread with low priority compresses frequently used entries again with a strong setting.
Why it is faster: Strong compression takes much longer than fast compression, and many entries are never read again. Spending the time only on entries with several hits puts it where smaller files help. The writer never waits for it.
Applies elsewhere: Web / backend: Static assets: fast at first, strong for popular files. • Native / systems: Log archives, build caches, database pages. • Audio / DSP / graphics: Texture compression with a quick first version. • Embedded: Repacking stored logs when the device is idle.
Watch out: Two processes may improve the same entry, so use a lock file or accept double work. Uses that are not counted only delay the improvement. Levels and thresholds in the snippet are examples. Measured for this catalogue on a Ryzen 9 7900X: counted model: callers wait as long in all as with the quick setting alone (31.8-283 against 31.8-291 s); the gain is disk space
Seen in Wasmtime: 479592f8c5 2019-08-23 Files in the compilation cache are compressed, with a level that can be set. • febb0cb693 2019-09-18 Added a background worker that counts uses, compresses an entry again once a configurable threshold is reached, and cleans up old entries. • eeeebcc8f5 2026-11-30 Lowering the priority with `nice` affected the whole process on some systems. It is now used only where it acts on a single thread, with other calls on macOS and Windows.

### wasmtime-092 — Ask the system which pages changed and restore only those
Lens: platform · Source: Wasmtime
Principle: Some systems can list the pages of a range that were written since it was set up. Reset these and leave the rest alone. Without that support, keep a mark per block in your own write path.
Why it is faster: Scanning the page tables is one call and far cheaper than touching all memory. Pages that were not written need neither clearing nor discarding, so they stay mapped and shared.
Applies elsewhere: Web / backend: Dirty flags per block in in-memory stores. • Native / systems: Snapshots, checkpoints, virtual machine migration. • Audio / DSP / graphics: Partial texture upload by dirty rectangles. • Embedded: Writing only changed sectors to flash.
Watch out: A page that is overlooked leaks data, so test with many small runs and with swapping. When nearly all pages are written, one plain copy is faster.
Seen in Wasmtime: b500820efe 2025-08-08 Added use of the Linux call that scans page tables, to reset only dirty pages of pooled memories and tables. • 698028ceb4 2025-08-14 Made it a setting that is off by default, for a slow introduction. • a2e2d86247 2026-09-23 The scan goes on when its buffer is full. Before, everything after the first 32 runs was returned to the system, and the message reports 95 to 315 page faults per request with a QuickJS guest. Pages that were swapped out are now included; missing them had shown old data to the next user.

### wasmtime-094 — Let neighbours serve as each other's guard zone
Lens: platform · Source: Wasmtime
Principle: Large unmapped guard zones between regions waste address space. If the processor can assign keys to pages and a thread may open only one key, regions with different keys can be placed inside each other's guard zones.
Why it is faster: A guard zone only has to fault for the wrong user. Memory with another key does. With k usable keys, up to about k times as many regions fit into the same address space, and changing the key is a register write, not a system call.
Applies elsewhere: Web / backend: Isolation of many small sandboxes in one process. • Native / systems: Address space planning, colored heaps, tagged memory. • Audio / DSP / graphics: Little direct use. • Embedded: Protection units with several regions per task.
Watch out: Any thread that opens more than one key loses the protection. The number of keys is small, commonly 15 usable ones. System calls may ignore the keys in some cases. The snippet shows the idea of the spacing; the project handles alignment and limits in more detail. Measured for this catalogue on a Ryzen 9 7900X: counted: regions open to one user do not increase; 2,184 instead of 16,383 with regions of 4 GB
Seen in Wasmtime: b7c0eae6dd 2023-09-28 Added such stripes to the pooling allocator, using protection keys on x86-64 Linux. The setting is off by default. A store can use only slots with its own key, so with 15 keys only a fifteenth of them. • 03a14ac64f 2023-12-01 Corrected the spacing, which had been too careful; about 15 times more slots were expected. A first attempt (043e4cef69) had been reverted.

### wasmtime-095 — Capture a stack trace once and pass it along with the error
Lens: observability · Source: Wasmtime
Principle: If an error travels through several layers and each layer adds a trace, mark the error as already having one. Only the place where it starts captures the stack.
Why it is faster: Capturing walks all frames that are active. Repeating it at every layer makes the cost grow with the square of the depth. A flag or an optional field makes it linear again.
Applies elsewhere: Web / backend: Error wrapping in web frameworks and promise chains. • Native / systems: Exceptions that are caught and thrown again. • Audio / DSP / graphics: Errors from nested graph evaluation. • Embedded: Fault records passed from driver to application.
Watch out: Errors that are kept and reused would show an old trace. Layers may still add short context such as a name, as long as they do not walk the stack. Measured for this catalogue on a Ryzen 9 7900X: 0.94-1.23x if no call fails
Seen in Wasmtime: a2f846f124 2022-10-13 A trap that passes through host frames on its way out captures its trace only if the error does not carry one. The message describes the old cost as quadratic in the depth of alternating host and guest calls.

### wasmtime-096 — Walk only your own frames through a simple chain
Lens: observability · Source: Wasmtime
Principle: If you control how your code lays out its stack frames, keep a chain of frame pointers and note where control enters and leaves your code. A trace then follows this chain and jumps over all foreign frames.
Why it is faster: A general unwinder has to find and interpret tables for each frame, sometimes under a global lock, and it visits frames you will throw away. The chain needs two loads per frame. The cost is one register or stack word per frame while running.
Applies elsewhere: Web / backend: Request context chains instead of parsing text stack traces. • Native / systems: Interpreters, coroutines, sampling profilers. • Audio / DSP / graphics: Nested effect or node evaluation records. • Embedded: Crash records on cores without unwind tables.
Watch out: All of your code must follow the convention, including hand-written assembly. A damaged chain can lead the walk anywhere, so check the bounds if it runs in a crash handler. The address of the instruction that failed itself has to be added from the fault data. Measured for this catalogue on a Ryzen 9 7900X: 1-1.21x if no call fails
Seen in Wasmtime: 46782b18c2 2022-07-28 Stack traces of WebAssembly code follow frame pointers and skip host frames through a list kept by the entry and exit code. The message names frequent traps, including the normal exit call of short programs, as the reason. Calls between host and WebAssembly became about 2 to 10 nanoseconds slower.
