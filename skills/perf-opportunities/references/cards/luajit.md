# LuaJIT — technique cards (70)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### luajit-NNN " luajit.md

### luajit-001 — Hash a fixed number of samples from a long key
Lens: algorithms · Source: LuaJIT
Principle: Build the hash from the length and a few words taken at fixed relative positions (start, end, middle, quarter). The cost is then constant, whatever the length of the key.
Why it is faster: A hash over all bytes grows with the length, although a few words usually tell keys apart. Overlapping word reads cover short keys without a loop. The final comparison still looks at every byte, so correctness is not affected.
Applies elsewhere: Web / backend: Cache keys made from long URLs or JSON strings, if they come from a trusted source. • Native / systems: Symbol tables, file name caches, deduplication with a full comparison afterwards. • Audio / DSP / graphics: Look up presets or shader sources by a sampled hash, then compare. • Embedded: Constant time per key helps to bound the worst case.
Watch out: Keys that differ only at unsampled positions all collide. An attacker can produce them, so combine this with an escape such as a second, full hash. Measured for this catalogue on a Ryzen 9 7900X: with 64-byte keys that differed only at an unsampled byte, it ran at 0.38x to 0.39x of a bytewise hash; for 8-byte keys, whole-word hashing was 1.2x to 1.3x faster.
Seen in LuaJIT: 420124372b 2010-07-21 Replaces the string hash by one that reads four words at fixed relative positions, so its cost does not depend on the length. • d05873ee0a 2010-07-21 The rotation constants of the mixing step are tuned afterwards. • ff34b48ddd 2020-06-23 The redesign keeps a keyed sparse hash as the first choice. The message says "Up to 40% faster on hash-intensive benchmarks."

### luajit-002 — Use a cheap hash first and a strong one only for crowded buckets
Lens: algorithms · Source: LuaJIT · Also: .NET
Principle: Start with a fast hash. When one bucket grows past a limit, mark it and rehash only its entries with a slower hash that reads the whole key and is seeded with a secret.
Why it is faster: Normal data never pays for the strong hash, and hostile or unlucky data cannot degrade lookups to long linear scans. The mark sits in the bucket itself, so the test comes with a load that is needed anyway.
Applies elsewhere: Web / backend: In-memory maps that hold user-supplied keys. • Native / systems: Connection tables and symbol tables that need resistance against flooding. • Audio / DSP / graphics: Asset caches that mix short names and very long paths. • Embedded: Keep the small hash in fast memory and the strong one in flash.
Watch out: Each entry must record which hash it uses, or lookups and removals will miss it. The seed must not be visible from outside. Rehashing the whole table once with the strong hash needs no mark per entry and wins when almost every key collides.
Seen in LuaJIT: ff34b48ddd 2020-06-23 Chains with more than 32 collisions switch to a keyed dense hash, marked by the low bit of the chain pointer. Resizing decides again which chains need it. • Also seen in .NET (dotnet-011): 189e1aa8f9 2020-08-05 Extended this scheme of the string-keyed dictionary, until then used for the default comparer, to explicitly passed ordinal comparers with and without regard to case. • fe1607679b 2023-02-09 Introduced it in the concurrent dictionary for string keys. There the table is rebuilt under all of its locks.

### luajit-003 — Find free slots with one pointer that only moves down
Lens: algorithms · Source: LuaJIT
Principle: In a hash table that chains collisions through free slots of the same array, keep a "last free" pointer that starts at the end and only moves down. When it reaches the start, rebuild the table.
Why it is faster: The total scan over the life of the table is at most its size, so finding a slot takes constant time on average. No free list is stored, and the rebuild point also becomes the time to choose a new size.
Applies elsewhere: Web / backend: Slot allocation in fixed-size pools that are rebuilt or cleared as a whole. • Native / systems: Open hash tables, page slot directories, register or id allocation. • Audio / DSP / graphics: Voice allocation: continue from the last position rather than from voice zero. • Embedded: Flash logs that write downward and erase when full.
Watch out: Slots freed behind the pointer stay unused until the rebuild. A table with many deletions and insertions rebuilds often.
Seen in LuaJIT: 55b1695971 2009-12-08 Each table keeps a pointer with the comment "Any free position is before this position". The insertion routine moves it down and rebuilds the table when it runs out. • 361266518c 2010-03-22 The pointer moves into the first node, which saves space in the header of every table.

### luajit-004 — Choose an array size from a power-of-two histogram of the keys
Lens: algorithms · Source: LuaJIT
Principle: For a container with a dense array part and a hash part, count the integer keys per power-of-two range. Choose the largest size at which more than half of the slots would be used.
Why it is faster: One pass over the keys and about 30 counters are enough to decide. Dense keys land in the array, where access is one bounds check and one load, while sparse keys cannot force a huge array.
Applies elsewhere: Web / backend: Decide between an array and a map for id-indexed data after a quick scan. • Native / systems: Jump table or search tree decisions, bitmap or list containers. • Audio / DSP / graphics: Choose a dense or a sparse representation for automation points. • Embedded: Choose table sizes at build time from the real key set.
Watch out: The scan costs time proportional to the number of keys, so run it only on a rebuild. Remember to count the key that triggered the rebuild.
Seen in LuaJIT: 55b1695971 2009-12-08 lj_tab.c counts integer keys in power-of-two bins during a rebuild and picks the array size for which more than half of the slots are in use.

### luajit-008 — Search only items of the same kind, and stop where no match can be
Lens: algorithms · Source: LuaJIT · Also: Cycles
Principle: Link all items of the same kind from newest to oldest. To find a duplicate, walk that chain and stop as soon as the item is older than its operands, because no older item can use them.
Why it is faster: A search through all items is linear, but the chain skips other kinds, and the stop rule usually ends it after one or two steps. No hash table has to be maintained.
Applies elsewhere: Web / backend: Find the last event of a type in an append-only log with a "previous of same type" link. • Native / systems: Compilers, undo logs, match finders in compressors. • Audio / DSP / graphics: Search the previous note or key frame of the same channel. • Embedded: Linked records per type in a flash log.
Watch out: Without a natural limit the chain can be long. Add a maximum number of steps if a missed match is harmless.
Seen in LuaJIT: 55b1695971 2009-12-08 Common subexpressions are found through one chain per opcode, with the larger operand reference as the search limit. The source calls this "very fast due to the skip-list chains". • Also seen in Cycles (cycles-014): d335dd70ae 2015-12-29 The finished nodes are kept in one set per node name. The message says this saves orders of magnitude for 17,000 nodes, so that the whole process takes 0.01 s on a laptop, with a little more memory. This version had a bug and only processed nodes without connected inputs, so the time is not from a complete run. A fix in June 2016 (8f9e0ec31) added a separate set of all visited nodes and kept the sets per name for the comparison.

### luajit-009 — Generate in reverse so that unused work never appears
Lens: algorithms · Source: LuaJIT · Also: Mesa
Principle: If operations refer only to earlier ones, process them from last to first and mark operands as needed. An operation without a mark and without side effects is skipped at once.
Why it is faster: A single pass both finds dead work and does the real task, because all users of a value have been seen before the value itself. No use counts, work lists or repeated passes are needed.
Applies elsewhere: Web / backend: Compute only those derived fields that the response asks for, from the outputs back to the inputs. • Native / systems: Query planners, build systems, shader compilers. • Audio / DSP / graphics: Skip nodes of an audio or render graph that do not reach an output. • Embedded: Link-time removal of unused functions.
Watch out: Side effects need an explicit mark. Loops need more, since values can be used by an earlier position in the next round.
Seen in LuaJIT: 55b1695971 2009-12-08 Machine code is generated backwards. A result without a register or spill slot at that point is unused and is skipped: "Dead-code elimination can be soooo easy." • Also seen in Mesa (mesa-004): 325f627d88 2020-11-17 Dead code elimination in the shared shader representation replaces its work list by a bit set of live values and a walk in reverse order. The message gives -26.0263% compile time for this pass and -2.08541% overall. • 71a985d80b 2020-11-17 Instructions outside loops are now removed during the marking walk itself; inside loops they are still flagged first and removed later. The message gives -27.0751% for the pass and -1.82644% for the entire run.

### luajit-011 — Assume the common case and redo the pass when it fails
Lens: algorithms · Source: LuaJIT
Principle: If a pass rarely needs extra space or a different layout, run it without provision for that. If the assumption breaks, raise the reserve and run the whole pass again.
Why it is faster: A cheap assumption that holds nearly always beats a preparation that is paid every time. The expected cost is one pass plus a small fraction of a second one.
Applies elsewhere: Web / backend: Optimistic concurrency: write, and retry on a version conflict. • Native / systems: Formatting into a stack buffer first, then into a heap buffer of the reported size. • Audio / DSP / graphics: Render with the cached layout and redo it only after overflow. • Embedded: Try the short timeout or low power setting first.
Watch out: The pass must be repeatable without side effects. Make sure that each retry makes progress, and limit their number.
Seen in LuaJIT: a657fa0186 2016-05-22 One spare slot for register renames is reserved. The comment gives the numbers: "95% of all traces have zero RENAMEs", and the assembly must be redone "for only ~2%". • 55b1695971 2009-12-08 The assembler also restarts when a short loop turns out to deserve alignment.

### luajit-012 — Use simple facts to prove that two accesses are independent
Lens: algorithms · Source: LuaJIT
Principle: Before you treat an earlier write as a conflict, test cheap facts: different constant keys, different field sizes at fixed offsets, or a freshly created object that has not been stored anywhere.
Why it is faster: Every write that is proven independent allows a later read to reuse a known value instead of loading it again. The rules are constant-time tests or short scans, so they are cheap enough for a fast compiler.
Applies elsewhere: Web / backend: Invalidate only cached queries whose tables or keys overlap with the write. • Native / systems: Compilers, database lock granularity, out-of-order executors. • Audio / DSP / graphics: Schedule render passes in parallel if their resources differ. • Embedded: Allow parallel DMA transfers when the buffers are proven disjoint.
Watch out: A missed way for an object to escape gives wrong results. When in doubt, answer "may alias".
Seen in LuaJIT: 23b5c56d41 2010-09-21 "Disambiguate new allocations": two allocations never alias, and one that was not stored cannot alias another reference. • c9a0b9ea9e 2010-12-20 Extends the escape test to native data. • 74317fa0ef 2010-12-12 Adds alias analysis for native memory accesses, based on type and constant offset, and the removal of overwritten stores.

### luajit-013 — Look up before you insert if the insert may be redirected
Lens: algorithms · Source: LuaJIT
Principle: If a write might end up elsewhere, for example in a handler or a parent container, search for an existing entry first without changing anything. Insert only when the final target is known.
Why it is faster: An eager insert creates an empty entry, which can trigger growth and stays behind as garbage. Every later miss then has more to search.
Applies elsewhere: Web / backend: Do not create an empty cache entry before you know that the value is cacheable. • Native / systems: Overlay file systems, layered maps, copy-on-write trees. • Audio / DSP / graphics: Create an automation lane only when an event is really stored in it. • Embedded: Avoid flash writes for values that are forwarded elsewhere.
Watch out: A new key now costs two searches. If redirection is impossible, the combined operation is faster.
Seen in LuaJIT: a1f66abe4e 2011-04-10 "Avoid phantom stores to proxy tables": the store function searches first and creates a key only if no handler takes the write.

### luajit-014 — Keep memory pre-initialised instead of clearing it at each use
Lens: laziness · Source: LuaJIT · Also: Stockfish
Principle: Initialise a stack or pool once when it is created or grown, and define what stale content is allowed. Each use then only writes the slots that must have a defined value.
Why it is faster: Clearing a whole frame on every call costs time proportional to the frame size, while most slots are written before they are read. Moving the initialisation to growth makes it a one-time cost per slot.
Applies elsewhere: Web / backend: Reuse request scratch objects and reset only the fields that the next request reads. • Native / systems: Stack frames, arenas and connection buffers that are zeroed once per page. • Audio / DSP / graphics: Allocate cleared delay lines once and track how much of them is valid. • Embedded: Zero the memory pool at boot instead of at each allocation.
Watch out: Stale references can keep objects alive or leak data between users. A garbage collector must be told which slots are live.
Seen in LuaJIT: ab90b8fc2b 2010-02-11 The interpreter switches to pre-initialised stacks and drops the loop that cleared each new frame. Only missing parameters are still set. • 565eb39574 2010-02-11 The same clearing is removed from the exit handling and from the generated code. • Also seen in Stockfish (stockfish-034): 9fd5b44d60 2021-05-31 Writes the depth into all entries of the search stack at the start of a search instead of at every node. The message calls it "probably a tiny speedup".

### luajit-015 — Borrow input memory and copy only on the first write
Lens: laziness · Source: LuaJIT · Also: CPython
Principle: Let a buffer refer to existing immutable data with a "borrowed" mark. Reads work directly on it, and the first write that needs space makes a private copy.
Why it is faster: Consumers that only read, such as parsers and decoders, never pay for the copy. The mark is checked only in the growth path, because a borrowed buffer reports zero free space.
Applies elsewhere: Web / backend: Slices of an incoming body instead of copies per field. • Native / systems: Copy-on-write strings, views into mapped files. • Audio / DSP / graphics: Play from a shared sample and copy only when an edit occurs. • Embedded: Use strings in flash directly and copy to RAM on modification.
Watch out: The source must stay alive and unchanged. Forgetting the owner reference leads to reads of freed memory. In the other direction, hand out the internal buffer as the result and copy it only if the object changes later.
Seen in LuaJIT: 61990cef05 2021-06-01 Extended buffers get a copy-on-write flag. The decoder reads a string through such a buffer without copying it. • 394fb6267a 2021-06-01 Further groundwork for extended buffers on the same day. • Also seen in CPython (cpython-134): cc66a73d27 2014-07-29 In-memory binary files keep a reference to the given bytes and copy them only at the first change. • 87d0b45485 2015-02-03 Went further: the internal buffer is itself a bytes object, so that also the result can be given out without a copy as long as nobody changes the file.

### luajit-017 — Save only the slots that differ from what is already stored
Lens: laziness · Source: LuaJIT · Also: V8
Principle: For each point where execution may need to be restored, keep a sparse list of (slot, value) pairs for slots that were changed. Leave out unchanged slots and those that are dead after this point.
Why it is faster: Most exits happen rarely or never, so their description should be small and cost nothing at run time. Sparse lists reduce memory and also shorten the lifetimes of values, because nothing keeps dead ones alive.
Applies elsewhere: Web / backend: Store patches instead of full copies in undo histories. • Native / systems: Incremental checkpoints, deoptimisation tables, copy-on-write snapshots. • Audio / DSP / graphics: Store only automation changes per preset. • Embedded: Save only the registers that a handler modifies.
Watch out: Leaving out a slot that is needed after all gives wrong state long after the event. Test restores at every point.
Seen in LuaJIT: 67ca399a30 2010-01-26 Snapshots are stored in compressed form. The message states that this "Typically reduces storage overhead for snapshot maps by 60%". • 4c97cc7730 2011-02-22 Slots that are dead according to a data-flow analysis are removed from snapshots. • 02e58f5e56 2010-01-30 Values that only a snapshot needs are held as weak references. This "avoids pointless restores" into registers. • Also seen in V8 (v8-143): 392a0251d4 2021-02-05 A debugging table repeated the whole stack in every entry and took about 400 ms to build, while the compilation itself took 16 ms. It now stores only slots that changed, which took about 120 ms there; look-ups became slower. • e1b82b2de6 2019-01-21 Numbers in the data about skipped functions are stored with a variable number of bytes, because most fit into one.

### luajit-018 — Remove a guard when nobody needs what it protects
Lens: laziness · Source: LuaJIT
Principle: Mark guards that only protect a result, such as an overflow check, as removable. If the result is unused, drop both the operation and the guard.
Why it is faster: Guards usually count as side effects and keep their whole input chain alive. The distinction between "protects a value" and "protects the program" lets dead chains vanish.
Applies elsewhere: Web / backend: Validate only the fields of a message that a handler reads. • Native / systems: Lazy bounds checks and optional assertions in generated code. • Audio / DSP / graphics: Skip range checks for outputs that are not connected. • Embedded: Drop plausibility checks for sensors whose values are unused.
Watch out: Do not use this if the check has a visible effect, such as raising an error that the language requires.
Seen in LuaJIT: 5ff994fa37 2010-05-08 "Add weak guards", used first for table allocations. • 54978e481b 2011-03-07 "Make overflow guards weak."

### luajit-020 — Swap the meaning of a mark instead of clearing all marks
Lens: amortization · Source: LuaJIT · Also: SuperCollider
Principle: Use two values for "not visited in this round" and alternate between them. Changing the current value makes all old marks stale at once.
Why it is faster: Resetting a flag on every object needs a pass over all of them. Here the switch is one assignment, and the sweep repaints survivors while it visits them anyway.
Applies elsewhere: Web / backend: Generation numbers for cache invalidation: raise the global number instead of clearing the map. • Native / systems: Visited stamps in graph searches, epoch-based reclamation. • Audio / DSP / graphics: Frame counters as "drawn in this frame" marks. • Embedded: Alternating sequence bits in protocols and log sectors.
Watch out: Every old mark must be repainted before the value is used again. With counters, think about wrap-around. Measured for this catalogue on a Ryzen 9 7900X: with 1% of objects marked in a baseline build, it ran at 0.89x to 0.90x of clearing all marks; a generation number per object was 2.1x to 2.2x faster.
Seen in LuaJIT: 55b1695971 2009-12-08 Objects have two white colours. The collector flips the current one at the end of marking, so that objects created during the sweep are not mistaken for dead ones. • Also seen in SuperCollider (supercollider-021): f0d4f47a33 2002-09-06 Present since the import: object colours are byte values relative to the current black, and the flip adds four to it, so former black objects read as white. • 148ebcb61b 2004-08-01 Only the major flips advance the colours from then on; survivors of minor cycles stay black.

### luajit-021 — Record the changed container once, not each stored value
Lens: amortization · Source: LuaJIT · Also: V8
Principle: When an incremental scan must notice later changes, mark the whole container as "scan again" at its first write. Further writes see the mark and do nothing.
Why it is faster: Containers are often written many times in a row. One flag test per write replaces work per stored value, and the container is rescanned once at the end.
Applies elsewhere: Web / backend: Mark a component as dirty once and render it once per frame. • Native / systems: Card marking, dirty pages, incremental index maintenance. • Audio / DSP / graphics: Mark a parameter block as dirty and recompute the coefficients once per block. • Embedded: Set a "display changed" flag rather than redraw at each update.
Watch out: A container that is written all the time is rescanned in the final, uninterruptible phase. For single-value objects the forward variant is better.
Seen in LuaJIT: 55b1695971 2009-12-08 The collector uses a backward barrier for tables: the table turns from black to gray and is put on a list that is traversed again at the end of marking. • efcaef22bd 2011-04-10 The barrier is inlined into the interpreter and the generated code, since it runs on table stores. • Also seen in V8 (v8-144): edb6c5cc79 2024-04-19 New references from the C++ side were each added to a list. Now the blocks that contain them are listed. The CPU cycles for creating one fell by about 66% on Speedometer 3; going through young ones costs more, but neither the total of small collections nor the score got worse.

### luajit-022 — Keep one copy of each string and compare by address
Lens: caching · Source: LuaJIT · Also: Dragonfly, Bevy, Wasmtime
Principle: Look up each new string in a global table and reuse the existing object if it is there. Afterwards equality is a pointer comparison, and the stored hash can be reused by every table.
Why it is faster: Strings used as keys are compared far more often than they are created. The full comparison and the hash are paid once at creation, and each table lookup then touches only pointers.
Applies elsewhere: Web / backend: Intern column names, header names and enum-like strings from JSON. • Native / systems: Compilers and databases: map identifiers to small integers once. • Audio / DSP / graphics: Refer to parameters by interned id, not by name, inside the render loop. • Embedded: Replace string commands by ids directly after parsing.
Watch out: Every string creation pays for a lookup, so do not intern large one-time results. Interned objects need reference counts or a sweep to disappear again. Reference count, length and characters can share one block, so that each user stores a single pointer. The same works for large descriptions such as layouts; all creators must use one table, and an address gives no stable order between runs. Compute costly derived data, such as a calling convention, once for each number instead of at each use.
Seen in LuaJIT: 55b1695971 2009-12-08 All strings are interned, with the hash stored in the string object. Table lookups compare addresses. • c5feda2d53 2010-07-21 The remaining byte comparison during interning is sped up, because each string creation passes through it. • Also seen in Dragonfly (dragonfly-063): d46db62484 2026-01-29 Added a reference-counted block for JSON strings, as a base for interned strings. The message names a string pool per thread as the next step. • Also seen in Bevy (bevy-047): f9cc91d5a1 2024-03-01 Interns the vertex layouts of meshes and compares them by pointer; the message reports 28% for the queuing phase in many_cubes. • a830530be4 2023-10-25 Replaces boxed labels by interned ones that compare and hash by address, without allocation for simple labels. • Also seen in Wasmtime (wasmtime-027): f18a1f1488 2022-08-31 Cranelift computes the calling-convention data of each different signature once during lowering. The message reports 1.01 to 1.07 times faster compilation of pulldown-cmark, and no difference for bz2 and SpiderMonkey. • 1b5c4ae89b 2024-02-14 The Winch compiler caches resolved signatures. Together with the other steps of that commit, the message gives about 30% less compile time for modules with many calls.

### luajit-024 — Remember that an optional entry is missing
Lens: caching · Source: LuaJIT
Principle: If a lookup for an optional feature usually finds nothing, cache the absence in a bit on the object. Clear the bits when the object changes.
Why it is faster: A failed lookup is the most expensive kind, because it follows the whole chain. One bit test on an object that is loaded anyway replaces it.
Applies elsewhere: Web / backend: Cache "no override configured" per tenant or route. • Native / systems: Negative entries in directory, DNS and symbol caches; "no hook installed" flags. • Audio / DSP / graphics: Mark nodes without effects or automation, so that the graph walk skips them. • Embedded: Remember that an optional sensor did not answer.
Watch out: Every way to add the entry must clear the bit. A forgotten path makes the feature vanish without an error.
Seen in LuaJIT: 55b1695971 2009-12-08 Every table has a byte of flags for absent metamethods. The interpreter tests one bit before it handles a table access as special, and writes to the table clear the byte.

### luajit-028 — Store the compiled form of a source file
Lens: caching · Source: LuaJIT · Also: CPython
Principle: Save the output of the parsing step in a compact binary format, and load that instead of parsing the source again. Drop debug data that is not needed at run time.
Why it is faster: Loading becomes a sequential copy with little work per element, while parsing needs lexing, scope resolution and code generation. A stripped file is also smaller.
Applies elsewhere: Web / backend: Precompiled templates and server-side bytecode caches. • Native / systems: Precompiled headers, query plan caches, compiled regular expressions. • Audio / DSP / graphics: Pipeline and shader caches. • Embedded: Convert configuration to binary tables at build time.
Watch out: The format is tied to the program version, so store a version and check it. Do not load compiled files from an untrusted source. Store the size and time or a hash of the source in it, and write a temporary file that is then renamed.
Seen in LuaJIT: 4994fcc32c 2011-06-13 Adds saving and loading of bytecode. • ecab831ebf 2011-06-14 The documentation for it says that stripped bytecode "speeds up later bytecode loading and reduces memory usage". • e20157c6e6 2013-02-22 Built-in functions written in the scripting language are stored in the binary as bytecode. • Also seen in CPython (cpython-062): c405b7b2fa 1991-06-04 Compiled modules are saved in a second file with the time of the source; the time is first written as zero and corrected at the end. • 8279de4d74 2026-12-19 Finding a module in an archive now reads and checks only the header of the saved form and no longer loads it completely twice.

### luajit-030 — Give equal constants the same index
Lens: caching · Source: LuaJIT · Also: V8
Principle: Look up a constant in a list of existing ones before you add it, and return the existing index. Equality of two operands is then equality of two small integers.
Why it is faster: Later passes compare operands very often, and an integer comparison needs no load. Identical expressions become bitwise identical, so one comparison of both operand fields detects duplicates.
Applies elsewhere: Web / backend: Normalised stores: refer to entities by id and compare ids. • Native / systems: Hash consing in compilers and theorem provers. • Audio / DSP / graphics: Deduplicate materials or pipeline states and compare handles. • Embedded: Deduplicate strings and constants at build time.
Watch out: Compare floats by their bits, or +0 and -0 will be merged and NaN will never be found. Measured for this catalogue on a Ryzen 9 7900X: with 64 constants the list scan took 35 to 43 ns per lookup; a small hash of recent positions took under 2 ns, but stored six to nine copies each.
Seen in LuaJIT: 55b1695971 2009-12-08 Constants in the intermediate code are interned "to facilitate reference comparisons. The same constant must get the same reference." • 05973ee440 2010-12-05 C types are interned in the same way, through a small hash table that stores 16-bit indices. • Also seen in V8 (v8-150): 24886f2d1c 2019-06-23 The constants in generated code are stored once per object on arm64 and x64. During an Octane run on arm64 they took 189 kB instead of 723 kB, and the score rose by about 2%.

### luajit-031 — Recompute a cheap value instead of saving and reloading it
Lens: caching · Source: LuaJIT · Also: Wasmtime, Mesa
Principle: When storage runs short, prefer to drop values that can be recreated from constants with one or two instructions. Derive a new constant from one that is still present if the difference is small.
Why it is faster: A spill costs a store, a load and stack space. An immediate load or an addition costs one cycle and no memory access. Values from inside the loop should stay, and constants can go first.
Applies elsewhere: Web / backend: Derive small view data on demand rather than storing it in state. • Native / systems: Recompute an offset or a hash rather than widening a structure. • Audio / DSP / graphics: Recompute interpolation factors in a shader when registers are scarce. • Embedded: Saves scarce RAM at the cost of a few instructions.
Watch out: Recomputing must be free of side effects and must see the same inputs. For values from slow memory, saving is better.
Seen in LuaJIT: 55b1695971 2009-12-08 Constants are rematerialised instead of spilled, and the comment notes that this "is cheaper than missing a hint". • aaba681056 2011-05-22 "Add rematerialization scheduler for constants" to the ARM back end, where large constants need several instructions. • Also seen in Wasmtime (wasmtime-045): 49fa381896 2026-11-25 Addresses of nearby functions are computed again in each block. For the start function of one large module the message reports 2.5 GiB instead of 4.9 GiB of memory during compilation. Both numbers already include a separate fix in the register allocator, without which the module did not compile within 12 GB. Generated code did not change for the other modules it lists. • 77d030cc57 2023-10-20 The decision to recompute a value is made when its use is placed, so that it no longer undoes moving expressions out of loops. • Also seen in Mesa (mesa-078): 61854009f3 2024-01-04 ACO makes constants again in every basic block. In the affected shaders (21.25% of the collection) the message gives -0.27% instructions and +0.66% for the number of threads that fit at once, but +1.12% code size. • f34f740b64 2020-06-01 The SPIR-V front end creates constants near their uses and drops the hash table that shared them. The message reports good savings of spills and fills on Intel hardware, with total instructions only -0.01%.

### luajit-032 — Widen the specialisation key when variants multiply
Lens: caching · Source: LuaJIT
Principle: Specialise on the exact object at first. If a small saturating counter shows that many different objects share the same code, specialise on the shared part instead.
Why it is faster: An exact key gives the fastest code for a stable target. For short-lived objects it would miss each time and compile another copy, so a wider key keeps one version useful for all.
Applies elsewhere: Web / backend: Cache by route pattern when caching by full URL gives no hits. • Native / systems: Prepared statements by query shape, not by literal text. • Audio / DSP / graphics: Key pipeline states by features, not by material instance. • Embedded: Share one handler for all channels once more than a few are in use.
Watch out: The wider version must read at run time what the narrow one had built in. Choose the limit by measurement.
Seen in LuaJIT: cecbe3c15f 2011-11-20 "Specialize to prototype for non-monomorphic functions. Solves the trace-explosion problem with closure-heavy programming."

### luajit-033 — Remember recent results of a recursive analysis in a few slots
Lens: caching · Source: LuaJIT · Also: .NET
Principle: When a recursive function visits a graph in which parts are shared, store recent answers in a small fixed array that is overwritten in turn. Even a few slots stop repeated walks.
Why it is faster: Without memory, shared nodes are visited once per path, which can grow exponentially. A tiny linear array is faster than a hash table and needs no clean-up beyond a reset.
Applies elsewhere: Web / backend: Memoise permission or layout computation within one request. • Native / systems: Alias queries, expression simplification, dependency checks. • Audio / DSP / graphics: Cache the last few computed window or filter tables. • Embedded: A few static slots in place of a map.
Watch out: A result that was cut off by the depth limit says nothing about the node, so do not store it as a final answer. Clear the cache when the graph changes.
Seen in LuaJIT: 55b1695971 2009-12-08 The narrowing pass remembers conversions it has already propagated in 16 slots that are filled round-robin. • 24402ede04 2010-03-15 The analysis of loop counters gets a cache entry with start, stop, step and direction, which other passes consult. • Also seen in .NET (dotnet-080): 81d3e24990 2026-09-24 A proof about vector masks in the compiler visited shared values once per path. Successful proofs are now stored for the length of a query, with a limit of 64 levels. For a chain of 25 steps, the median compile time fell from 5.59 s to about 0.29 ms. • 97c5d1f9a9 2026-07-14 The ahead-of-time compiler stores which method a virtual slot resolves to. A web API template project compiled in 6.2 instead of 7.4 s and a test for generic types in 2.09 instead of 2.45 s. • 1e95768041 2020-10-12 Stores the costly answer to whether the layout of a type is fixed, which is asked for the same type very often.

### luajit-036 — Match rewrite rules through a hash table computed at build time
Lens: lookup-tables · Source: LuaJIT
Principle: Encode the pattern of each rule (operation and operand kinds) as an integer key. Let a build step search for a hash function that puts all keys in a table with at most two probes.
Why it is faster: A long chain of comparisons becomes one multiplication or shift, one load and a comparison. The search for a good function may take long, because it runs only during the build.
Applies elsewhere: Web / backend: Route tables and keyword maps that are known at build time. • Native / systems: Keyword recognition, instruction decoders, protocol dispatch. • Audio / DSP / graphics: Dispatch of format pairs to conversion kernels. • Embedded: A constant table in flash without any set-up at start.
Watch out: Adding rules needs a new run of the generator. Keep the key comparison, because unknown keys hash to arbitrary slots.
Seen in LuaJIT: 55b1695971 2009-12-08 The build tool performs an "Exhaustive search for the shortest semi-perfect hash table" over the rules, and the optimiser probes two neighbouring slots per lookup.

### luajit-039 — Predict the common case from the source, run a fast version, revert if wrong
Lens: branching-fast-paths · Source: LuaJIT
Principle: When the shape of the code strongly suggests which case will occur, emit an operation specialised for it. Check the guess once at the start, and rewrite the operation to the general form if the guess fails.
Why it is faster: The specialised operation skips lookups and calls that the general form repeats for every element. One check per loop replaces one check per element, and a wrong guess costs a single rewrite.
Applies elsewhere: Web / backend: Query builders and serialisers: assume that all rows share the first row's shape and fall back on a mismatch. • Native / systems: Inline caches in interpreters, or devirtualised calls behind one pointer check. • Audio / DSP / graphics: Choose the interleaved stereo loop after one format check per buffer. • Embedded: Assume an aligned, contiguous buffer after one check, with a byte loop as fallback.
Watch out: The body may change the collection while it runs. Fast and general versions must allow the same changes.
Seen in LuaJIT: ac76493df1 2010-09-30 The parser guesses from the name that a loop uses the built-in iterator and emits specialised instructions. A wrong guess rewrites them at run time. The position lives in the hidden control variable, so no key lookup is needed. The message reports "Speedup: 3.5x."

### luajit-043 — Test at the bottom of the loop and enter through one check
Lens: branching-fast-paths · Source: LuaJIT · Also: Mesa
Principle: Turn "while" loops into one guard before the loop plus a test at the end of the body. The loop then has a single conditional backward branch.
Why it is faster: The naive form runs a conditional exit and an unconditional jump back per iteration. The rotated form runs one taken branch, which saves an instruction and a branch slot each time and gives a natural place for loop-invariant code after the guard.
Applies elsewhere: Web / backend: Mostly done by the engine; relevant in hand-written WebAssembly. • Native / systems: Hand-written assembly, code generators and small interpreters. • Audio / DSP / graphics: Inner kernels on DSPs with a hardware loop, which need a known entry check. • Embedded: Counting down to zero with the test at the bottom gives the shortest loop on simple cores.
Watch out: The guard must stay for loops that can run zero times. Measured for this catalogue on a Ryzen 9 7900X: tied at 0.97x to 1.05x in compiled code, because the compiler already moves the test to the bottom of the loop. If the test stands in the middle, move the work before it in front of the loop and repeat that work before the closing test.
Seen in LuaJIT: 55b1695971 2009-12-08 The code generator in lj_asm.c marks a loop branch as inverted when the last guard of the loop can become the backward branch. A test followed by a jump then becomes one conditional jump. • Also seen in Mesa (mesa-079): 6b4b044739 2024-03-11 Adds this transformation to the loop optimiser of the shared shader code for loops that contain a break after some work, with a check whether the first condition can be folded to a constant.

### luajit-048 — Return to the general path when a rare phase needs full state
Lens: branching-fast-paths · Source: LuaJIT · Also: CPython
Principle: If a specialised path would need a lot of extra code to support a rare event, let it leave to the general implementation, which already handles the event. Resume the fast path afterwards.
Why it is faster: Keeping all state synchronised for an event that hardly ever occurs costs time in each iteration. An exit costs more once, but the fast path stays short.
Applies elsewhere: Web / backend: Fall back from an incremental update to a full rebuild in complicated cases. • Native / systems: Fast path handlers in kernels that queue rare work for a slower thread. • Audio / DSP / graphics: Switch to the generic voice loop while a parameter ramp with special rules is active. • Embedded: Reset a peripheral completely instead of repairing each partial state.
Watch out: If the "rare" event becomes frequent, the exits dominate. Count them. For Base64 with line breaks, going back after each break gave 2-3x over staying in the general loop.
Seen in LuaJIT: 932cda0fe3 2010-04-18 "Need to sync GC objects to stack only during atomic GC phase." The code that synchronised frames is removed: "Force an exit to the interpreter and let it handle the uncommon cases." • Also seen in CPython (cpython-074): 92c0ec2b00 2026-01-29 The Base64 decoder tries the fast path again after each group that the slow path has decoded, which helps text with line breaks.

### luajit-049 — Index two related arrays around one midpoint
Lens: branching-fast-paths · Source: LuaJIT
Principle: Put items of kind A below a fixed bias and items of kind B above it in one index space. The kind then follows from one comparison, and both are read by the same address calculation.
Why it is faster: No separate flag is stored or loaded to see what an index refers to, and references fit in 16 bits. Order comparisons between references also tell which item was created first.
Applies elsewhere: Web / backend: Use negative ids for local, unsaved records and positive ids for stored ones. • Native / systems: Compiler value numbers, scene graph handles. • Audio / DSP / graphics: Negative indices for built-in presets and positive ones for user presets. • Embedded: Error codes below zero and lengths from zero up in one return value.
Watch out: Growing on the lower side moves the base, so do not keep raw pointers. The ranges limit how many items of each kind may exist.
Seen in LuaJIT: 55b1695971 2009-12-08 References to intermediate code are 16-bit numbers with a bias in the middle. Anything below the bias is a constant, and a single array holds both kinds.

### luajit-052 — Pass on what an earlier stage has already checked
Lens: branching-fast-paths · Source: LuaJIT
Principle: Let each stage record the highest limit it has verified. A following stage checks only if it needs more, and records the new maximum.
Why it is faster: A chain of stages that all check for space repeats the same test. Comparing two known numbers at build time removes most checks from the running code.
Applies elsewhere: Web / backend: Carry the authenticated and validated state along the middleware chain. • Native / systems: Nested calls with one stack probe, nested critical sections. • Audio / DSP / graphics: Verify the buffer size for the longest effect chain once. • Embedded: Compute the worst-case stack depth of a task at link time.
Watch out: It is valid only if the later stage can be reached in no other way than through the verified one.
Seen in LuaJIT: c1658ddcf1 2010-02-21 "Eliminate redundant stack checks": a side trace inherits the top slot its parent has verified and emits a check only for a higher slot.

### luajit-054 — Start fetching the next item while the current one is still finishing
Lens: cpu-microopt · Source: LuaJIT · Also: Brotli
Principle: Split the "get next item" step into parts and interleave those parts with the tail of the current item's work. The next item's address must not depend on the result still being computed.
Why it is faster: On an in-order core every load leaves idle slots until its value arrives. Filling those slots with the last instructions of the current item hides the load latency, and an early known jump target lets the front end fetch ahead. Out-of-order cores do much of this on their own.
Applies elsewhere: Web / backend: Request page N+1 while page N is being processed. • Native / systems: Interpreters, linked list walks and record scanners on in-order cores. • Audio / DSP / graphics: Load the next coefficient or sample before the multiply of the current one has finished. • Embedded: Cortex-M and similar in-order cores with multi-cycle flash or memory loads.
Watch out: store(result) must not change the item that was loaded early. Loading past the end must be guarded, as in the snippet.
Seen in LuaJIT: 9dc98280d2 2010-09-17 The PowerPC interpreter splits the instruction fetch into two halves so that the second half can be scheduled between the last instructions of the running operation. • 28b98acd75 2011-08-10 Tuning for the e300 core: the jump register is loaded early, so that the target is known when the branch is reached. • Also seen in Brotli (brotli-074): 94cd708 2015-08-10 Added `PreloadSymbol` and `ReadPreloadedSymbol`; the literal loop fetches the next first-level entry before writing the current literal. • c0ba6d6 2015-11-06 Kept the pair in the streaming decoder, with the preload skipped in the safe build because input may be missing.

### luajit-056 — Write a value with one store of the width that will be read
Lens: cpu-microopt · Source: LuaJIT · Also: V8
Principle: When a value is assembled from two halves and read back soon as one unit, combine the halves in a register and store them once. In the other direction, read a neighbouring field before writing part of the word.
Why it is faster: A load takes its data directly from a pending store only if one store covers the whole load. If the load spans two smaller stores, or one small store and older memory, it waits until the stores have reached the cache.
Applies elsewhere: Web / backend: Matters in WebAssembly and in code with typed array views of different widths. • Native / systems: Tagged values, packed headers, unions that are written by field and copied as a block. • Audio / DSP / graphics: Build a packed pixel in a register, not byte by byte in memory. • Embedded: Also halves the number of bus writes on simple cores.
Watch out: Combining costs a shift and an OR. It pays only if the value is read back within a few dozen instructions. Measured for this catalogue on a Ryzen 9 7900X: with 512 or more values written before the first read, it ran at 0.78x to 0.97x of two separate stores.
Seen in LuaJIT: 9d7bd04fae 2012-06-09 The collector reads the type byte of an object before it changes the neighbouring mark byte, to avoid potential store-forwarding stalls. • 14d8a7a27d 2026-07-18 A value is written with a single 64-bit store in place of two 32-bit halves. • b310887b78 2026-10-29 The same change at another place. • 55b1695971 2009-12-08 The optimiser combines two 16-bit operands into one 32-bit value before storing, with the comment "Avoid narrow to wide store-to-load forwarding stall". • Also seen in V8 (v8-103): e683e3db1b 2023-02-14 A small structure for an x64 operand had a length of one byte that was read back as part of eight. This one load had about 69% of the samples of a hot function. With a length of native width, and a layout that let the compiler drop its stack protection there, the samples in the function fell by 23%, and the fast WebAssembly compiler as a whole needed about 1% less time (1989 ms to 1970 ms).

### luajit-058 — Choose registers and constants that encode in fewer bytes
Lens: cpu-microopt · Source: LuaJIT · Also: PPSSPP
Principle: On machines with instructions of variable length, give the most frequent operands the registers, offsets and immediates that have short encodings. Keep the long forms for rare code.
Why it is faster: Shorter code raises the number of instructions per fetch block and per cache line. Decoders and instruction caches often limit code with many small handlers.
Applies elsewhere: Web / backend: Order object fields and locals by use in WebAssembly, where small indices take one byte. • Native / systems: Struct layout: put hot fields within the first 128 bytes. • Audio / DSP / graphics: Hand-written kernels that must fit the loop buffer. • Embedded: Thumb code: keep hot values in the low registers and use small offsets.
Watch out: The gain is small per instruction. Try it only for code that is limited by fetch or by cache size. On RISC-V and Thumb, let the emitter pick the 16-bit form whenever registers and constants fit.
Seen in LuaJIT: db29a8cb04 2009-12-17 The interpreter's register assignment on x64 is changed to get shorter instructions. • 7b7c6ed754 2009-12-28 A second pass over the register choice for the same reason. • 55b1695971 2009-12-08 The type tags in lj_obj.h are small negative numbers, chosen for a shorter encoding of type comparisons with an 8-bit immediate. • Also seen in PPSSPP (ppsspp-192): `RiscVEmitter` gained the `Opcode16` quadrants and the `C_*` funct3 encodings (C.LW, C.ADDI, C.BEQZ, C.J, …). It can optionally compress ordinary emitted instructions automatically when they qualify. 08d82ec15b 2022-08 “riscv: Emit compressed instructions.”

### luajit-059 — Align a small loop only when its final size justifies it
Lens: cpu-microopt · Source: LuaJIT · Also: .NET
Principle: Align the start of a loop to a fetch block if the loop is short, and leave long loops alone. A generator that learns the size only at the end can record the wish and run the emission again.
Why it is faster: A short loop that straddles two fetch blocks needs an extra fetch on each iteration. Alignment also lets the closing branch use its short form. Padding every loop would waste code space without a benefit.
Applies elsewhere: Web / backend: Not controllable in script code. • Native / systems: Code generators and assembly kernels; compiler flags for loop alignment of hot functions. • Audio / DSP / graphics: Inner loops of filters and mixers that are only a few instructions long. • Embedded: Align hot loops to the flash line width to save wait states.
Watch out: Padding that is executed costs cycles, so place it where control does not pass or use long no-ops.
Seen in LuaJIT: 55b1695971 2009-12-08 lj_asm.c remembers the wanted loop position when the loop is short enough for a short branch, forces a retry, and then emits an aligned loop. • Also seen in .NET (dotnet-117): 16c48d6a45 2021-01-11 Added alignment of inner loops to the compiler, with limits for the size and the weight of a loop. In its adaptive mode, the padding allowed depends on the number of blocks that the loop needs. • 4963df91bd 2021-09-30 On 64-bit ARM, methods that contain loops start at a 32-byte boundary, which the alignment of the loops builds on.

### luajit-060 — Compare strings one machine word at a time
Lens: cpu-microopt · Source: LuaJIT · Also: V8
Principle: XOR words from both strings and stop at the first non-zero result. For the last partial word, shift out the bytes beyond the end. For ordering, swap the bytes of a differing word so that the first byte is the most significant.
Why it is faster: One load and one branch handle four or eight bytes instead of one. Reading a little past the end is harmless if the read cannot cross into an unmapped page, or if the allocation is padded.
Applies elsewhere: Web / backend: Compare large buffers through 32-bit or 64-bit views. • Native / systems: Key comparison in sorted indexes and dictionaries. • Audio / DSP / graphics: Detect unchanged blocks between frames. • Embedded: Word access also saves bus cycles, but check the alignment rules.
Watch out: Memory checkers report the read past the end. For long strings the library's vector version is faster. Measured for this catalogue on a Ryzen 9 7900X: for equal strings of 200 bytes and more, the library comparison was 1.3x to 3.2x faster.
Seen in LuaJIT: c5feda2d53 2010-07-21 Interning compares four bytes at a time if the read cannot cross a page boundary, and calls the library function otherwise. • 55b1695971 2009-12-08 The ordering comparison in lj_str.c loads 32-bit words, swaps their bytes on little-endian machines and compares them as numbers. The comment notes "innocuous access up to end of string + 3". • Also seen in V8 (v8-129): 5e49215e5f 2023-02-27 The routine for ordering strings skips equal beginnings in pieces of 4 bytes. A benchmark that comes from a sorted Java map with string keys got about 50% faster.

### luajit-062 — Merge an operation into its user only if nobody else needs it
Lens: cpu-microopt · Source: LuaJIT
Principle: Combine a load with the arithmetic that uses it, or a shift with a mask, into one machine instruction. If the value has several users, compute it once and keep it.
Why it is faster: A combined instruction saves code size, a register and often a slot in the pipeline. With several users the merged form repeats the work for each, so the shared register is better.
Applies elsewhere: Web / backend: Relevant for WebAssembly code generators. • Native / systems: Instruction selection, intrinsics, bit-field helpers. • Audio / DSP / graphics: Fused multiply-add in filters, if exact reproducibility is not required. • Embedded: Bit-field instructions make register access shorter.
Watch out: No write to the same memory may happen between the load and its new place. Fused multiply-add rounds once, not twice.
Seen in LuaJIT: 3c78a7f468 2010-12-08 "Avoid fusing loads if there are multiple references." • 66a1006175 2011-04-05 Loads and stores of native data are merged more aggressively. • 3975b6c9f4 2016-12-08 Mask and shift pairs become single bit-field instructions on ARM64. • 2772cbc36e 2016-12-08 Multiplication and addition are merged into one instruction on ARM64. • de2e1ca9d3 2022-12-07 The merge of multiply and add becomes an option that is off by default, because it changes results.

### luajit-064 — Carry integers as integers next to a floating-point number type
Lens: cpu-microopt · Source: LuaJIT
Principle: In a system whose numbers are formally doubles, keep a separate integer representation for whole numbers and switch to doubles on overflow or on fractional results. It fits machines where floating point is slow or index conversions are frequent.
Why it is faster: Integer add and compare take one cycle, need no floating-point unit and can be used as an index directly. The overflow check is a flag test that is almost always predicted.
Applies elsewhere: Web / backend: Engines do this with small integers, so avoid writing fractions into arrays of whole numbers. • Native / systems: Decimal, currency and JSON number types with an integer fast path. • Audio / DSP / graphics: Keep sample positions as integers and only the fractional phase as float. • Embedded: Cores without a floating-point unit gain most.
Watch out: Negative zero cannot be stored as an integer, so an operation that produces it must return a float. Every operation now has two paths to test.
Seen in LuaJIT: bfce3c1127 2011-03-10 The compiler handles an integer type for values that the program sees as ordinary numbers. • cead25f928 2011-02-27 The interpreter core for x86 gets a mode with two number types. • 03946ac978 2011-02-17 Library functions follow, so that integers survive across calls.

### luajit-065 — Round to an integer by masking the bits of the float
Lens: cpu-microopt · Source: LuaJIT
Principle: Read the exponent of a double, derive which mantissa bits are fractional, and clear them with a mask. Handle numbers below one and numbers that are already whole as separate short cases.
Why it is faster: Without a rounding instruction the usual route is a chain of dependent floating-point additions and sign fixes, each with the full latency of the unit. Masks and shifts on integers take one cycle each. It needs a fast transfer between floating-point and integer registers.
Applies elsewhere: Web / backend: Rarely needed in managed code, where the built-in functions map to instructions. • Native / systems: Software floating point, old instruction sets, vector code without a rounding instruction. • Audio / DSP / graphics: Split a phase into whole and fractional parts with one mask. • Embedded: Cores without a floating-point unit, where every soft-float call is expensive.
Watch out: Where the hardware has a rounding instruction, that instruction wins. The transfer between register files can cost more than the masks save. Measured for this catalogue on a Ryzen 9 7900X: over arrays it ran at 0.35x to 0.91x of the plain version, which the compiler vectorised; on dependent values the library truncation was 1.9x to 2.0x faster.
Seen in LuaJIT: e9e7df5bfe 2010-09-08 Adds floor, ceil and trunc for PowerPC in integer code. Its comment puts the floating-point alternatives at "around 20-70 cycles" and the integer version at "~11cy/~6cy" on the e500v2. • a48058a791 2011-06-05 The same approach in assembly for ARM.

### luajit-066 — Convert float to integer by adding a large constant
Lens: cpu-microopt · Source: LuaJIT · Also: V8
Principle: Add 2^52 + 2^51 to a double. The rounded integer value then stands in the low mantissa bits and can be read as an integer.
Why it is faster: One addition replaces a conversion instruction that is slow on some cores, or that needs a change of the rounding mode. The low 32 bits also wrap modulo 2^32 for larger inputs, which a plain conversion does not provide.
Applies elsewhere: Web / backend: Useful in WebAssembly kernels; script engines already do it internally. • Native / systems: Hashing or indexing by floating-point coordinates, vector code without a conversion for the wanted width. • Audio / DSP / graphics: Convert samples or phases to table indices inside a vector loop. • Embedded: The 32-bit version uses 2^23 + 2^22 and gives 22-bit integers.
Watch out: Excess precision, other rounding modes or a compiler with fast-math can break it. The result is rounded, not truncated. Adding only 2^52 lets one compare of the upper bits test range, sign and not-a-number together.
Seen in LuaJIT: 55b1695971 2009-12-08 The bit operations of the first release add this bias to normalise their arguments. • 201eec484c 2010-09-21 The PowerPC interpreter keeps the bias in a fixed register, because it is needed by every bit operation. • Also seen in V8 (v8-108): 5dbc1ba0f9 2017-01-17 The test whether a number is a 32-bit unsigned integer uses this: about 1.2 to 2 times faster in microbenchmarks, depending on the input. • db5660fe78 2024-01-04 On x86, the related test in one compiler now converts back and compares inside the vector registers, and goes through a 64-bit integer for unsigned values.

### luajit-067 — Convert once and let a sentinel carry the failure
Lens: cpu-microopt · Source: LuaJIT · Also: Wasmtime
Principle: To test whether a float is an exact integer in range and to use the integer afterwards, do both in one helper. It returns the integer on success and a value outside the valid range on failure, so that the later range check also catches the failure.
Why it is faster: A separate test and conversion does the conversion twice and adds branches. With a well-chosen sentinel, one comparison covers "not whole", "too large" and "not a number".
Applies elsewhere: Web / backend: Return -1 from a parse function when the caller tests for >= 0 anyway. • Native / systems: Index lookup keyed by floating-point numbers, dynamic language runtimes. • Audio / DSP / graphics: Validate a position once and get the integer index from the same step. • Embedded: Combine sensor range and plausibility tests into one comparison.
Watch out: The sentinel must fail every range test that callers use. Negative zero passes as zero here, so check it separately if the difference matters. Measured for this catalogue on a Ryzen 9 7900X: in a baseline build with half of the inputs invalid at random, it ran at 0.85x of the plain floor and range tests. A reference that is never null can return zero for an error, with the details kept elsewhere.
Seen in LuaJIT: f80b349d54 2025-11-27 Unifies the number to integer conversions. The helper returns the zero-extended integer, or a constant whose halves are both 0x80000000 on failure, which the source says "simplifies range checks". • Also seen in Wasmtime (wasmtime-050): b2e585cfa2 2025-03-21 Runtime functions that return a reference to a heap object return 0 for an error. Before, the 32-bit reference was packed into a 64-bit number whose negative values meant an error.

### luajit-070 — Fold chains of masks and shifts into one mask and one shift
Lens: cpu-microopt · Source: LuaJIT
Principle: Move constant masks through shifts so that neighbouring masks can be combined, and drop a mask that clears nothing any more. The same rules remove an OR whose bits a later AND clears.
Why it is faster: Each removed operation shortens a dependency chain by one cycle and frees a register. Packed field code written with helper functions often holds such redundant steps.
Applies elsewhere: Web / backend: Colour and flag unpacking in script code. • Native / systems: Header field extraction, instruction decoders, hash functions. • Audio / DSP / graphics: Pixel format conversion: combine channel masks over the whole pixel. • Embedded: Register field access through nested macros.
Watch out: Signed right shifts copy the sign bit, so the rule for b holds for unsigned shifts only.
Seen in LuaJIT: 455917fa0a 2011-10-25 Adds the rules (i & k1) shift k2 to (i shift k2) & (k1 shift k2), and the removal of a mask that a shift makes redundant. • cf8a5bea89 2017-04-30 Adds the rules for mixed AND and OR with constants.

### luajit-071 — Build a random float by filling the mantissa bits
Lens: cpu-microopt · Source: LuaJIT · Also: ispc, libjxl, SuperCollider
Principle: Put random bits into the mantissa of a double with a fixed exponent for [1, 2), then subtract 1. All results are equally spaced in [0, 1).
Why it is faster: It needs a mask, an OR and one subtraction, with no conversion from a 64-bit integer and no division. The conversion of unsigned 64-bit integers is a multi-instruction sequence on many machines.
Applies elsewhere: Web / backend: Fast noise in WebAssembly, or with typed array views of the same buffer. • Native / systems: Simulation and sampling loops. • Audio / DSP / graphics: Dither and noise generators; for 32-bit floats use 23 random bits. • Embedded: Avoids a soft-float division per random number.
Watch out: The result has 52 random bits, not 53. If the low bits of the generator are weak, use the high bits. Measured for this catalogue on a Ryzen 9 7900X: in a native build it tied with dividing the integer, 0.94x to 1.02x, and numbers drawn one by one gained nothing in either build.
Seen in LuaJIT: 1d1fed48a0 2009-12-08 The generator step returns a double in "the range 1.0 <= d < 2.0", made from 52 random bits, and the caller subtracts 1. • a44f53acf5 2020-06-15 The step moves to a shared module and returns the raw bit pattern, for use by the interpreter and by compiled code. • Also seen in ispc (ispc-017): a2996ed5d9 2011-08-03 Builds the random float from 23 random bits this way. Before, it converted 24 bits and divided, so the resolution drops by one bit. • Also seen in libjxl (libjxl-048): ff09371267 2019-12-27 `jxl/noise.cc` in the import makes its random image rows this way, a whole batch from the generator at a time. • Also seen in SuperCollider (supercollider-057): f0d4f47a33 2002-09-06 Present since the import: the random generator header builds its uniform, bipolar and coin values from exponent constants and the upper random bits.

### luajit-072 — Print integers from the front, in groups, by multiplication
Lens: cpu-microopt · Source: LuaJIT
Principle: Split the number into groups of four digits. Peel each digit from the top of its group with a multiplication by a scaled reciprocal, and jump to the first digit that is needed.
Why it is faster: One division per four digits replaces one per digit. Writing forward needs no temporary buffer and no reversal, so the text lands at its final place.
Applies elsewhere: Web / backend: Matters for encoders written in WebAssembly. • Native / systems: JSON, CSV and log writers. • Audio / DSP / graphics: Labels and counters that change on every frame. • Embedded: Avoids most divisions on cores without a divider.
Watch out: The constants hold only for the stated input range. Test the group routine for all 10000 inputs. Measured for this catalogue on a Ryzen 9 7900X: with lengths mixed evenly it ran at 0.64x to 0.81x of the plain digit loop, and splitting all digits inside one register was 3.4x to 3.7x faster.
Seen in LuaJIT: 59329cfbbf 2013-03-25 Introduces this integer printer with groups of four digits, scaled reciprocals and jumps to the first digit. • 8f90a1279e 2013-05-13 The routine moves to the formatting module, with the same shifts 23, 12 and 10.

### luajit-075 — Hold decimal big numbers in limbs of a large power of ten
Lens: cpu-microopt · Source: LuaJIT
Principle: For exact decimal conversion store the number as groups in base 10^9 (32-bit limbs) or base 100 (bytes), not as single digits. Each step then handles many digits.
Why it is faster: Base 10^9 needs one ninth of the steps of a digit array, and each group prints independently. Purely binary limbs would need a long division for every output group.
Applies elsewhere: Web / backend: Decimal arithmetic libraries for money. • Native / systems: Number formatting and parsing, big integer to text conversion. • Audio / DSP / graphics: Rarely needed, except for exact time code conversion. • Embedded: Base 10000 limbs fit 32-bit intermediate results.
Watch out: The intermediate product must fit the wide type. Leading groups need separate printing without zeros.
Seen in LuaJIT: 18f6aa97fd 2016-02-26 The formatter keeps the value in 64 groups of nine digits and multiplies by powers of two in large steps. • 4c882fe714 2012-08-25 The number parser packs two digits into each byte of a small ring buffer and scales by 64 per step.

### luajit-077 — Use known value ranges to remove conversions
Lens: cpu-microopt · Source: LuaJIT · Also: Mesa, Faust
Principle: If you can show that an index is never negative, or that a value was loaded from an unsigned 8-bit or 16-bit field, replace the sign extension by the free zero extension or by nothing.
Why it is faster: On many 64-bit machines each 32-bit operation clears the upper half for free, while a sign extension is an additional instruction in each address computation.
Applies elsewhere: Web / backend: Keep indices as small non-negative integers in script code. • Native / systems: Use pointer-sized unsigned indices in C and C++ loops. • Audio / DSP / graphics: Table lookups with 8-bit or 16-bit samples need no sign extension. • Embedded: Avoid repeated byte masks when the source is already an unsigned byte.
Watch out: The proof must cover the added offset too. An index that starts below zero breaks the replacement. The facts "whole number", "not negative" and "at most one" also remove rounding, absolute values and clamps. A fraction can round up to exactly one in single precision, so check the range after rounding before removing a clamp.
Seen in LuaJIT: 1d86090926 2010-12-09 "Strength-reduce 32 to 64 bit widening using scalar evolution analysis", when the lowest value of the loop index is not negative. • 4c74f70464 2011-02-06 The same for inputs loaded from unsigned 8-bit and 16-bit fields. • Also seen in Mesa (mesa-080): 5544b2cbbd 2018-01-23 The rule-based shader simplifier gets rules with conditions such as "is a whole number" or "is not negative" for floor, ceil, absolute value and saturation. The message gives -2.18% instructions and -3.10% cycles for the affected shaders on Ice Lake. • Also seen in Faust (faust-051): 7da2f9d4b5 2022-04-11 The generator for absolute value returned the argument itself when its range had no negative values, and minimum and maximum returned one operand when the two ranges did not overlap. • 1f5040bd02 2022-04-25 Switched these rules off two weeks later, because the computed ranges were wrong in some cases, for example for a noise source. They are still commented out in the current source. • 1aafc196ae 2026-10-06 A signal whose range is a single value is replaced by that value in the common backends, as the older C++ generator had done since 2024. One window function lost a cosine of zero. • 29150632ac 2026-10-14 A constant table read at a constant index within its size is replaced by the element. A piano program lost all its table reads for break points.

### luajit-078 — Collect constant parts of an address into one offset
Lens: cpu-microopt · Source: LuaJIT · Also: ispc
Principle: Rewrite base + (index + k) * size + field as (base + index * size) + (k * size + field). The constant part is computed once, and the variable part is shared by neighbouring accesses.
Why it is faster: One address computation serves several accesses, and the constant sum fits into the instruction's displacement field. Accesses to i-1, i and i+1 become comparable too, which helps to find duplicates.
Applies elsewhere: Web / backend: Precompute the row offset once per row in image loops. • Native / systems: Stencil codes, matrix kernels, struct arrays. • Audio / DSP / graphics: Neighbour texels or samples from one base pointer. • Embedded: Machines with few address modes gain most from one shared base.
Watch out: The rule needs wrap-around or overflow-free arithmetic. If i + k was meant to wrap at 32 bits, the result differs.
Seen in LuaJIT: 6a04591b7b 2010-12-08 Adds the rule (base+(idx+k)*sz)+ofs to (base+idx*sz)+(ofs+k*sz) for array access to native data. • bfeb1167cd 2016-12-07 The ARM64 back end makes better use of the address forms of the machine. • Also seen in ispc (ispc-029): a5b7fca7e0 2012-01-24 Extracts the constant parts of offset vectors and emits the address so that they end up inside the load or store instruction. The message gives about 15% on the stencil example and no change on other workloads. • ada66b5313 2012-06-12 Repeats the split in later passes, because simplification can expose more constants; this fixed a case where combining neighbouring reads did not happen. • 216ac4b1a4 2012-07-11 Stops the split on targets with a hardware gather, where a scale factor of the instruction is the more useful form.

### luajit-079 — Compute in integers when only an integer result is needed
Lens: cpu-microopt · Source: LuaJIT · Also: Faust
Principle: If the final use converts to an integer index, move the conversion toward the inputs and do the additions in integers. Add an overflow check, or show that the values are too small to overflow.
Why it is faster: Floating-point additions take several cycles each and are followed by a conversion. The integer version takes one cycle per step and can merge into the address computation.
Applies elsewhere: Web / backend: Use integer loop counters, and apply |0 only where the input is not an integer yet. • Native / systems: Index calculations that arrive as doubles from a script or a spreadsheet. • Audio / DSP / graphics: Split the phase into integer and fraction once, then step both. • Embedded: Avoids soft-float calls in address computation.
Watch out: For fractional inputs, converting before the addition can round differently. Large values need the overflow check. Convert a fixed real limit once; above two to the 24th, single precision rounds whole numbers, so clamping in floats gave wrong places.
Seen in LuaJIT: 55b1695971 2009-12-08 lj_opt_narrow.c propagates a conversion backwards through additions and subtractions and uses integer arithmetic if few enough conversions remain. • 8c5935000d 2011-06-03 "Add narrowing of modulo operator." • Also seen in Faust (faust-039): 1bc60a9d2c 2026-11-23 Conversions to int of real values that were computed from integers are rewritten in integers when the proved ranges allow it: up to 2^24 in single precision and 2^31 - 1 in double. The read index of a fractional delay is one such case. The outputs are the same bit for bit; the code changed in 70 programs of the test corpus. On by default.

### luajit-080 — Write the small helper on the caller's side of the language boundary
Lens: compiler-build · Source: LuaJIT · Also: CPython
Principle: If the hot loop is in one language and calls a tiny function in another, move that function, or the loop, to the same side. For new interfaces let the managed side pull results in a loop rather than receive a callback for each one.
Why it is faster: No compiler inlines across the boundary, so every call pays for argument conversion and a state switch, and nothing can be hoisted out of the callee. On one side the function dissolves into its caller.
Applies elsewhere: Web / backend: Batch work per call between JavaScript and WebAssembly, or fetch a chunk of rows instead of one callback per row. • Native / systems: Python, Java or Go calling C: pass arrays, not single elements. • Audio / DSP / graphics: Fill a whole block in a plugin callback rather than calling the host per sample. • Embedded: Let the scripting layer poll a queue rather than being called from each interrupt.
Watch out: If the native side does heavy work per call, the boundary cost does not matter and the native code may still win. To replace a few signs in a script, call the native replace once per sign; in compiled code one pass is faster.
Seen in LuaJIT: 19d5651455 2013-02-22 The degree and radian conversions of the math library become built-in bytecode, so that the compiler can inline them. • 71d00a56db 2011-11-14 The documentation added with callbacks explains why they are slow and advises: "use pull-style APIs". • Also seen in CPython (cpython-105): 199d2f7997 2005-09-09 Quoting of addresses got one table per set of safe characters. • 6c01ebcc0d 2019-06-05 A counting function called for every element became a generator with a native counter, which the summing routine reads. • 8ba22b90ca 2022-08-30 The loop over the bytes became a call of the native mapping function that is given the table's lookup. • Also seen in CPython (cpython-176): 4603487dc9 2013-07-07 Escaping of HTML text uses a chain of replacements; the message calls it faster by an order of magnitude.

### luajit-081 — Merge neighbouring initialisations into one range operation
Lens: compiler-build · Source: LuaJIT
Principle: When statements each set one slot of a consecutive range to the same value, extend the previous operation instead of emitting another. A look at the last emitted operation is enough.
Why it is faster: One range operation needs one dispatch and one loop with simple stores, where N separate operations need N fetches and N jumps.
Applies elsewhere: Web / backend: Coalesce adjacent DOM or cache updates into one ranged update. • Native / systems: Combine adjacent writes to a file or socket into one vectored write. • Audio / DSP / graphics: Merge draw calls that use consecutive index ranges. • Embedded: Join consecutive register writes into one burst transfer.
Watch out: Never extend an operation when a jump can land between the two, because the skipped path would then change too.
Seen in LuaJIT: 8876704e05 2010-09-01 The parser joins a new nil initialisation with a preceding one when their register ranges touch.

### luajit-083 — Fuse a producer into its only consumer
Lens: compiler-build · Source: LuaJIT · Also: CPython
Principle: If a temporary result is created only to be passed to the next operation, replace the pair with a combined operation. A builder that sees another builder's finished result as its input can continue with the other one's steps.
Why it is faster: The temporary object, its registration and its copy vanish. This applies to strings, but also to lists that are built only to be iterated.
Applies elsewhere: Web / backend: Stream templates to the socket rather than build nested strings. • Native / systems: Iterator fusion, expression templates, combined copy and checksum. • Audio / DSP / graphics: Merge consecutive gain stages into one pass over the block. • Embedded: Write directly to the peripheral instead of through a temporary array.
Watch out: If the intermediate result is used elsewhere, keep it. Errors must still leave the output in a defined state. For a method called at once, let the look-up return function and receiver separately; build the bound object only if it is stored.
Seen in LuaJIT: 557391c3b7 2013-04-23 The creation of a string is fused into a following concatenation, and single characters are appended without a string. • 2cdf90f068 2013-04-23 Conversions from numbers to strings are fused into the append. • Also seen in CPython (cpython-083): 8c579b1cc8 2020-02-12 Inside comprehensions, `for y in [expr]` is translated to a plain assignment, without list and loop. • c3b595e73e 2023-05-09 List, set and dictionary comprehensions run inside the surrounding function instead of in a function of their own; the release notes in this commit say up to 2 times faster. • 2c8f329dc6 2025-03-28 Calls of `any`, `all` and `tuple` with a generator expression become a loop, after a check that the name still means the built-in function. • 74bb3ca1f8 2026-01-06 Extended this to `list` and `set`. • Also seen in CPython (cpython-122): 5566bbb8d5 2017-02-03 Extended the combined method load to methods written in C; the message says calling them is at most 10 % faster. • 516b98161a 2017-02-09 Special methods implemented in Python are called with the plain function and the object in front of the arguments; the message measured a 1.46 times faster index operation. • 47dd2f9fd8 2019-05-26 The C interface for calling a method uses the same lookup; a small benchmark became 1.7 times faster. • 0dc8b50d33 2023-04-24 Added an instruction for attribute access through `super()` that creates no helper object, around 85 % faster for a simple case according to the message.

### luajit-084 — Assign registers while emitting code backwards
Lens: compiler-build · Source: LuaJIT
Principle: Walk the operations from last to first and give a value a register at its last use, which is the first time you meet it. Free the register at the definition. Pass the wished register on to the operand as a hint.
Why it is faster: The end of each lifetime is known without a separate analysis, and fixed registers such as call arguments are known before the value is computed. Allocation, selection and emission share a single pass.
Applies elsewhere: Web / backend: Assign buffers in a processing pipeline from the output backwards. • Native / systems: Small compilers, expression evaluators, binary translators. • Audio / DSP / graphics: Reuse of temporary block buffers in an audio graph or frame graph. • Embedded: Static assignment of a few buffers to processing stages.
Watch out: Values that live around a loop need extra moves at the loop end. Quality in code with many branches is lower than with a global allocator.
Seen in LuaJIT: 55b1695971 2009-12-08 lj_asm.c implements this scheme with register hints, spills and rematerialisation, and swaps the operands of commutative operations when that saves a move. • 32309583e5 2010-03-02 "Improve register allocation on x64" by preferring registers that calls preserve.

### luajit-085 — Specialise straight-line code for the path that really runs
Lens: compiler-build · Source: LuaJIT · Also: CPython
Principle: Find hot loops with counters, record the operations of one actual iteration across all calls, and compile this linear sequence. Every assumption becomes a guard that leaves to the general version.
Why it is faster: A linear path has no joins, so simple passes are effective, calls disappear, and types are known. Cold branches cost one predictable guard and are never compiled.
Applies elsewhere: Web / backend: Keep hot functions monomorphic, so that the engine's own specialisation holds. • Native / systems: Query compilation, packet filters, superblock layout from profiles. • Audio / DSP / graphics: Generate one kernel per active effect chain. • Embedded: Build a special routine for the configuration in use.
Watch out: Code without a dominant path produces many side paths and little gain. Limits on their number are essential.
Seen in LuaJIT: 55b1695971 2009-12-08 The first release already has the recorder, the optimiser and the back end for such traces. • 5d0b65519c 2010-03-01 Recursive calls can be recorded as well. The message lists "fib 20x", "ack 23x" and "binary-trees 4.7x". • Also seen in CPython (cpython-099): 4fa80ce74c 2025-11-14 Replaced trace projection by recording in the experimental compiler; the message names about 1.7 % better geometric mean on the benchmark suite and 50 % more executed trace operations, and also lists benchmarks that got slower.

### luajit-086 — Extend the fast path where its exits are taken often
Lens: compiler-build · Source: LuaJIT
Principle: Count how often each guard fails. When one exit becomes hot, compile a path that starts with the state at that exit, and patch the exit to jump there directly.
Why it is faster: Only paths that matter get compiled. After patching, a second common path costs a branch instead of a state restore, a dispatch and slow execution.
Applies elsewhere: Web / backend: Add a fast path per frequent miss reason after looking at the metrics. • Native / systems: Polymorphic inline caches, adaptive query plans. • Audio / DSP / graphics: Add a variant for the second most frequent format. • Embedded: Optimise the error path only if it proves to be frequent.
Watch out: Values must be kept in the places that the parent left them. Limit the number of side paths per root.
Seen in LuaJIT: 55b1695971 2009-12-08 Exits have counters. A hot exit starts a side trace, and the exit branch in the parent code is patched to enter it. • 81259898ea 2016-11-24 The ARM64 back end uses compact exit stubs, so that rarely taken exits need little space.

### luajit-087 — Split a fast region around an unsupported operation
Lens: compiler-build · Source: LuaJIT
Principle: If a hot region contains one operation the fast path cannot handle, run that operation in the general path and continue with a second fast region behind it. Do not give up on the whole region.
Why it is faster: The cost of one slow operation plus two transitions is small compared to running all operations around it slowly.
Applies elsewhere: Web / backend: Hydrate a page in parts and leave one widget server-rendered. • Native / systems: Vectorise a loop in pieces around one scalar call. • Audio / DSP / graphics: Bounce one unsupported effect to the processor between two graphics passes. • Embedded: Hardware acceleration for most blocks, software for the odd one.
Watch out: Very short pieces do not pay for the transitions. Measure the length of the pieces.
Seen in LuaJIT: b5d741fa7e 2013-12-25 "Add trace stitching": a trace ends at a call it cannot compile, and a new one is started when that call returns.

### luajit-088 — Peel one iteration so that the rest can reuse its results
Lens: compiler-build · Source: LuaJIT · Also: V8
Principle: Run the first iteration separately, before the loop. All checks and loads that give the same result every time are then done once in the peeled copy, and the loop body can drop them.
Why it is faster: Moving code out of a loop is hard if it depends on earlier checks. In a peeled copy the original order is kept, so checks and dependent loads become redundant in the loop by plain duplicate elimination.
Applies elsewhere: Web / backend: Resolve configuration, shape and method once before a hot loop. • Native / systems: Any compiler or template with guarded loads; pointer chains in inner loops. • Audio / DSP / graphics: Read parameters and check formats on the first sample, then run the plain kernel. • Embedded: Validate a pointer or a peripheral state before a polling loop.
Watch out: The code of the body exists twice. Any write in the loop that could change the inputs makes the reuse invalid.
Seen in LuaJIT: 55b1695971 2009-12-08 lj_opt_loop.c re-emits the recorded operations with substituted operands through the normal optimiser pipeline. Its comment explains that hoisting alone fails with many guards, while here "all invariant guards can be hoisted, too". • Also seen in V8 (v8-118): b8c2035f26 2016-11-16 The optimising compiler of the engine turned this step on by default. The message has no measurements.

### luajit-089 — Detect variables that are never reassigned and treat them as constants
Lens: compiler-build · Source: LuaJIT
Principle: Mark captured or global variables that are never written after their initialisation. Readers can then use the value directly instead of loading it each time.
Why it is faster: The load and its dependency check disappear. More importantly, everything computed from the constant can be folded, including the target of a call.
Applies elsewhere: Web / backend: Declare module-level bindings const, and avoid reassigning functions. • Native / systems: Final and const members, link-time constants, frozen configuration. • Audio / DSP / graphics: Compile shader variants with specialisation constants. • Embedded: Put parameters that do not change into flash as constants.
Watch out: The code is tied to one object, so many different closures need a wider key. Debug interfaces that write to such variables break the assumption.
Seen in LuaJIT: 3636a720a5 2012-07-20 "Turn loads from immutable upvalues into constants." The parser sets the flag, and the recorder uses the value for the closure it has specialised on.

### luajit-091 — Cache the namespace, not each function, when the engine resolves constants
Lens: compiler-build · Source: LuaJIT
Principle: Before you copy a function into a local variable to save lookups, check whether the engine resolves lookups on a constant object at compile time. If it does, the copy turns a direct call into an indirect one.
Why it is faster: A lookup with a constant object and a constant name can be folded into the final address. A value in a variable is unknown to the compiler, so the call goes through a register and must be guarded.
Applies elsewhere: Web / backend: Import namespaces statically rather than passing functions in objects. • Native / systems: Direct calls instead of function pointers in C++ templates. • Audio / DSP / graphics: Pass the filter as a type or template parameter, not as a pointer. • Embedded: Direct calls also help the static analysis of stack depth.
Watch out: This depends on the engine. In plain interpreters, a local variable for the function is still faster.
Seen in LuaJIT: 24c314e8fc 2011-02-09 The documentation on native calls states that caching the function is counter-productive, and that it "is useful to cache the namespace itself".

### luajit-094 — Count events in a small table indexed by a hash of the address
Lens: memory-layout · Source: LuaJIT
Principle: To find hot spots, hash the address of the site into a small fixed array of narrow counters instead of storing one counter per site. Collisions are accepted, because a wrong increment only makes a site look hot a little early.
Why it is faster: The array has a fixed small size and stays in cache, sites need no space of their own, and nothing must be allocated or initialised per site. Counting down and testing the result of the subtraction needs only one read-modify-write and one branch.
Applies elsewhere: Web / backend: Approximate rate limiting or hot key detection with a fixed array of counters. • Native / systems: Heat tracking for compilation tiers, page migration or cache admission. • Audio / DSP / graphics: Count how often each preset or shader variant is used without a map. • Embedded: Event statistics with a fixed memory budget.
Watch out: Two busy sites can share a slot. Use this only where a false trigger is harmless, and reset the slot after the trigger.
Seen in LuaJIT: 55b1695971 2009-12-08 lj_dispatch.h uses a small table of 16-bit counters indexed by the instruction address. The comment reads "Only 0.0015% overhead with maximum slot penalty." • 82eca898db 2011-06-29 Loops subtract 2 and calls subtract 1 from the same counters, and the trigger is now a borrow out of the subtraction, not a zero.

### luajit-096 — Store the pointer the hot path needs and derive the others from it
Lens: memory-layout · Source: LuaJIT
Principle: If a record holds a reference to an object and the hot path always follows it to reach a second address, store that second address instead. When both live in one allocation the first is a constant offset away.
Why it is faster: The hot path loses one dependent load. The rare user of the original object needs a subtraction, which is much cheaper than a cache access.
Applies elsewhere: Web / backend: Cache the final URL or handler in the route entry, not the object that leads to it. • Native / systems: Intrusive containers: link to the embedded node and recover the parent by offset. • Audio / DSP / graphics: Store the pointer to the sample data in the voice and find the header at a fixed offset before it. • Embedded: Task control blocks that sit at a fixed offset from the stack base.
Watch out: Debuggers, collectors and checkers must know the convention. The offset must stay constant for every object kind.
Seen in LuaJIT: bb0384c366 2010-02-10 Functions store the address of their bytecode instead of a reference to the prototype. Prototype fields are read at a negative offset. • d5a46621f9 2010-02-08 The separate bytecode pointer is dropped, because the bytecode directly follows its header. • 6194b1c896 2010-02-08 All arrays of a prototype are placed in one allocation, which makes these derived addresses possible.

### luajit-097 — Store the type tag inside the unused bit patterns of a double
Lens: memory-layout · Source: LuaJIT · Also: SuperCollider
Principle: A double has a huge number of not-a-number patterns, and hardware produces only one of them. Use the others to hold a type tag plus a pointer or small value, so that every value fits in 8 bytes.
Why it is faster: Values shrink from 16 bytes to 8, which halves the memory traffic for arrays and stacks. Numbers need no unpacking, because the bits already are the double, and one compare separates numbers from everything else.
Applies elsewhere: Web / backend: Dense typed arrays of doubles that mark missing or special entries with distinct NaN payloads. • Native / systems: Interpreters, spreadsheet cells and JSON trees that hold mixed values. • Audio / DSP / graphics: Mark "no automation value here" inside a float stream without a second array. • Embedded: The same idea fits 32-bit floats with 22 payload bits, for small indices.
Watch out: Inputs from outside can contain arbitrary NaN patterns, so canonicalise them first. Address spaces above 47 bits break the pointer encoding.
Seen in LuaJIT: 55b1695971 2009-12-08 lj_obj.h defines 8-byte values whose upper half is a type tag for all non-number types: "The FPU only generates one type of NaN". • cb481ddc8f 2015-01-03 Extends the scheme to 64-bit references: "Actually NaN tagging with 47 bit pointers and 13+4 bit tags." • Also seen in SuperCollider (supercollider-069): f0d4f47a33 2002-09-06 Present since the import: a slot is a union of a double and two 32-bit words, and tag values in the upper word lie in the range of NaN patterns. 64-bit builds used a separate tag field from 2009 (60bb2887fb) until 2025 (3aa5009397), when the tags inside NaN came to them too.

### luajit-101 — Store many small records as one flat typed array
Lens: memory-layout · Source: LuaJIT · Also: EnTT, .NET
Principle: Replace an array of small objects by a single block of fixed-layout records with the narrowest suitable field types. Access becomes base plus index times size.
Why it is faster: Each small object carries a header, a key table or pointers, and its own allocation. A flat block removes these, the collector sees one object, and neighbouring records are neighbours in the cache.
Applies elsewhere: Web / backend: Typed arrays or one binary buffer instead of arrays of objects. • Native / systems: Arrays of values, not arrays of pointers. • Audio / DSP / graphics: Pixels, vertices, particles, sample frames. • Embedded: Packed records in one static buffer.
Watch out: Narrow fields truncate and wrap. If loops touch only one field, separate arrays per field may be better still.
Seen in LuaJIT: e985aeda84 2011-01-20 The documentation compares both forms for a 400 x 400 pixel image. Memory falls from 22 Megabytes to 640 Kilobytes ("35x less"), and the time of the compiled code from 9.57 seconds to 0.48 seconds, "a factor of 20x faster". • Also seen in EnTT (entt-063): ab3abf23ed 2022-08-20 "avoid allocations for meta_template_node": the optional node became a plain member, and an arity of zero means it is absent. • 991f66e1a3 2025-06-16 The scheduler's vector holds its handlers by value instead of shared pointers, which removes one allocation for each attached process. • Also seen in .NET (dotnet-190): c3bc3ed219 2026-08-31 Address corrections in Windows object files are now values of 12 bytes in the list and no longer objects of their own. According to the message, the compiler can hold tens of millions of them for a large file. The order and the output format stay the same.

### luajit-104 — Carry neighbouring values across iterations in locals
Lens: memory-layout · Source: LuaJIT · Also: CRoaring
Principle: If an iteration reads an element that the previous one has read or written, keep it in a local variable. Reload only the new element.
Why it is faster: The load, its address computation and the possible wait for the preceding store vanish. In recurrences the value travels through a register with no delay.
Applies elsewhere: Web / backend: Running totals and deltas over typed arrays. • Native / systems: Stencils, prefix sums, dynamic programming rows. • Audio / DSP / graphics: Recursive filters and envelope followers keep their state in locals. • Embedded: Avoid a second access to slow external memory.
Watch out: The array must not be changed by anyone else during the loop. A recurrence still limits vectorisation. Measured for this catalogue on a Ryzen 9 7900X: tied at 0.95x to 1.01x in compiled code, because the compiler already kept the previous value in a register. When merging adjacent ranges, hold the last output range in a local and flush it after the loop.
Seen in LuaJIT: dbab6cf511 2010-12-20 Offsets are rearranged across the loop so that a[i-1] is recognised as the value of the previous round. The message shows a SciMark table with a composite score of 651.2 on x86 for the new version with native arrays. • Also seen in CRoaring (croaring-032): c943807ec1 2016-04-23 The run append functions take the previous run as a parameter, and a separate function handles the first run.

### luajit-107 — Feed the observed final size back to the place that allocates
Lens: allocation · Source: LuaJIT
Principle: When a container grows right after creation, record the size it reached at its allocation site. Later allocations from the same site start at that size.
Why it is faster: Most sites create containers of similar size, so one observation removes the growth steps of all later ones. The site knows better than a global default.
Applies elsewhere: Web / backend: Remember the typical response size per endpoint and presize the buffer. • Native / systems: Per-site size hints in arenas and string builders. • Audio / DSP / graphics: Remember the largest voice count or vertex count per scene. • Embedded: Log high-water marks and use them as sizes in the next build.
Watch out: One huge instance must not inflate all later ones, so cap the value or let it decay. The switch-off shows that patching shared code for this has its own risks. Measured for this catalogue on a Ryzen 9 7900X: with 1 in 16 containers 64 times larger than the rest (160,000 elements), it ran at 0.78x to 0.82x of growing from 4 elements.
Seen in LuaJIT: b82fc3ddc0 2015-05-19 The recorder watches tables that grow and patches the size field of the instruction that created them. • fe565222a1 2015-06-13 The feature is switched off for the time being a few weeks later.

### luajit-110 — Halve an oversized buffer on each maintenance cycle
Lens: allocation · Source: LuaJIT · Also: CPython
Principle: Let a shared buffer grow on demand and reduce it by half at a regular event such as a collection cycle. Stop at a small minimum size.
Why it is faster: Growth stays immediate, but one huge request cannot hold its memory forever. Halving takes only logarithmically many steps and avoids the grow and free cycle that an immediate release would cause.
Applies elsewhere: Web / backend: Trim pools and caches step by step on an idle timer. • Native / systems: Allocator trimming, hash table shrinking with separate limits for growth and shrinkage. • Audio / DSP / graphics: Release scratch memory between songs or scenes. • Embedded: Give back buffers after start-up peaks.
Watch out: Run it only when the buffer is not in use. Shrink and growth limits must be far apart, or the size will oscillate. Lists of spare objects can even be emptied whole in the rare full collection, whose cost hides the refilling.
Seen in LuaJIT: 7b629b7bcf 2013-04-21 The temporary buffer shrinks in the atomic phase of the collector, once per cycle. • 116cdd7e9a 2013-02-27 The shrink step in the buffer module halves the size when it exceeds twice the minimum. • 55b1695971 2009-12-08 The string table shrinks by half only when at most a quarter of it is used. The gap to the growth limit prevents repeated resizing. • Also seen in CPython (cpython-050): 3b718a79af 2008-02-14 Cleared the lists of spare objects at the end of a collection of the oldest generation. • 9a812cbc89 2011-11-15 Included the lists for list and dictionary objects, which had been forgotten. • 093ce9cd8c 2011-12-16 And the one for sets.

### luajit-112 — Add up all lengths first, then fill one buffer
Lens: allocation · Source: LuaJIT · Also: esbuild, .NET, CPython
Principle: To join N pieces, first compute the total length, then allocate once and copy each piece to its place.
Why it is faster: Joining in pairs copies the first piece N-1 times, which gives quadratic work. Two passes copy each byte once and allocate once.
Applies elsewhere: Web / backend: Collect the parts in an array and join them once. • Native / systems: Path building, message assembly, serialisers with a sizing pass. • Audio / DSP / graphics: Concatenate sample slices into one new buffer. • Embedded: One exact allocation instead of a series of growing ones.
Watch out: The pieces must not change between the passes. Check the sum of the lengths for overflow. If the consumer can take the pieces one at a time, stream them and skip the join.
Seen in LuaJIT: df94b81b2d 2013-03-25 Concatenation takes all adjacent strings and numbers together, sums the lengths and writes them into one buffer, without intermediate strings for the numbers. • 5f1781a127 2013-04-21 The same operation is compiled to buffer operations. • Also seen in esbuild (esbuild-042): 9d525f1933 2020-05-20 Added a joiner that records string and byte pieces with their offsets, measures the total and allocates once; the subject line reads "5x speedup to source map joining". • 67019709ba 2020-05-20 Used the same joiner for the JavaScript output, and advanced the line and column offset per piece instead of rescanning. • 5088c198b5 2025-09-17 Replaced repeated `+=` on a string with a string builder. • Also seen in .NET (dotnet-199): 8cfbf28f0c 2018-11-28 Formatted combined flag values this way: collect the indices of the names, sum the lengths, fill one string, and return the cached name if there is only one. • f1de95ede6 2020-11-01 Sent lists of strings through the existing exact-size join for arrays. • 7a4bdd9b90 2026-07-10 Added a fast path for lists to the concatenation of a sequence of strings. • Also seen in CPython (cpython-017): 19fe14e76a 2001-01-19 The join of strings was rewritten with two passes; the message calls it simpler and faster. • 6f7b0da6bc 2012-10-20 An empty separator gets a loop of its own. • ea525a2d1a 2016-09-06 Text with embedded expressions collects all parts on the stack and joins them with one instruction. • fc3cd8e3f5 2026-10-05 The first part is copied before the loop, which removes a test from it. • a7c5099797 2026-11-22 The first pass got rid of its branches: it adds the separator for every part and takes one off at the end.

### luajit-115 — Move allocations to the path where the object escapes
Lens: allocation · Source: LuaJIT · Also: .NET
Principle: If an object is only read and written locally, keep its fields in variables. Build the real object on the rare path that needs it.
Why it is faster: Short-lived objects cost an allocation, initialising stores and collector work, and force values through memory. Fields in registers cost nothing extra, and arithmetic on them can be optimised.
Applies elsewhere: Web / backend: Avoid tuples and temporary objects in hot reducers. • Native / systems: Return small structs by value, reuse iterators. • Audio / DSP / graphics: Keep vectors and complex numbers as scalars inside loops. • Embedded: Avoids heap use in control loops.
Watch out: Object identity must not matter. If the object is stored anywhere or passed to unknown code, it must exist.
Seen in LuaJIT: 0af3f47ba0 2012-07-02 Adds allocation sinking and store sinking to the compiler. Exits recreate the objects from the snapshot. • d1236a4caa 2023-12-10 Preallocated tables with constant sizes can be sunk too. • Also seen in .NET (dotnet-212): 78fe54aaf7 2018-10-29 Added a first conservative analysis to the compiler for objects without references, behind a setting that was off by default until 2024. It does not look into called functions and treats a reference stored in any object as escaped. • 53a8a01fe1 2024-07-01 Turned it on by default and extended it to boxed values. The message gives 0.4-0.7 % more compile time and estimates that about 90 % of the boxes escape, against 99.8 % of the other objects. • 7d758783e7 2025-01-23 Added small arrays of fixed length without references, up to 528 bytes each. • f6c74b8df8 2025-02-04 If an object escapes only where a guess about a type fails, the compiler duplicates the code so that the good path has no escape.

### luajit-116 — Undo speculative work by cutting back an append-only log
Lens: allocation · Source: LuaJIT · Also: Oxc, uv
Principle: If all state of an attempt is in append-only arrays, remember their lengths before you start. On failure, reset the lengths and unlink the chain heads that point beyond them.
Why it is faster: No copy is made in advance, so a successful attempt costs only a few saved integers. The undo is proportional to the work of the failed attempt.
Applies elsewhere: Web / backend: Optimistic updates that keep a log and revert on an error. • Native / systems: Parsers with backtracking, arenas with a reset point, transactions. • Audio / DSP / graphics: Speculative layout of glyphs or particles in a vertex buffer. • Embedded: Abandon a half-written record by moving the write position back.
Watch out: Changes in place are not covered, so log them or forbid them. Caches filled during the attempt may refer to removed items.
Seen in LuaJIT: 55b1695971 2009-12-08 lj_ir_rollback() removes instructions back to a given reference and restores the opcode chains. The loop optimiser uses it when unrolling fails. • Also seen in Oxc (oxc-004): 1da970fe81 2026-12-04 Looks ahead with the state of the lexer only where the state of the parser is not touched. • dd9af34d3b 2026-11-16 Makes the checkpoint of the parser a plain value by storing the number of errors instead of a copy of the list. It completes two earlier steps. • c794002134 2025-09-15 Second step, with about 1% reported. • 3ead0dd608 2025-09-02 First step. • 349d395389 2025-07-07 Adds a cheap way to look at the next token without a full checkpoint. • Also seen in uv (uv-070): 384d963326 2026-10-21 First step: the copy for a waiting branch is made only when the branch runs. For a project with 7,777 packages peak memory fell by 9.4% and 7.1%, while median time rose by 2.7% and 1.9%. • d3524d245d 2026-10-21 The branches then share one store and go back to checkpoints, which needs no copy. Against the step before, memory fell by 5.9% for a new resolution and 4.6% for an upgrade, and both ran faster, by 2.6% and 2.3%.

### luajit-118 — Raise the retry cost after a failure, add randomness, then give up
Lens: scheduling · Source: LuaJIT · Also: V8, CPython
Principle: After a failed attempt at an expensive optimisation, increase the number of events needed for the next attempt and add a few random bits. Beyond a limit, exclude the site for good.
Why it is faster: Doubling bounds the total wasted effort to a constant factor. The random part breaks patterns in which the same unlucky starting point is chosen each time, and exclusion ends the counting overhead.
Applies elsewhere: Web / backend: Exponential back-off with jitter for failing upstream services, with a circuit breaker at the end. • Native / systems: Lock spinning, adaptive prefetching, compilation tiers. • Audio / DSP / graphics: Retry a failed device format rarely, not on each buffer. • Embedded: Reconnect attempts of battery-powered nodes.
Watch out: Exclusion for good is wrong if the cause can vanish. Offer a reset or let the penalty decay. Runs left and exponent fit into one 16-bit cell; cap the exponent so that a changed place is still noticed.
Seen in LuaJIT: 8ae2f9feaa 2010-02-23 "Randomize penalties for aborts and add blacklisting." • Also seen in V8 (v8-199): bc5ca9388b 2024-08-23 Functions whose code from the middle compiler was discarded early wait for 600 calls more than usual, 1100 in all with the defaults of that time (1600 on Android). On Speedometer 3 the score rose by about 0.8%, the number of these compilations fell by 6.3% and that of discarded code by about 35%. It belongs to an option that has been on by default since May 2024. • cded757d07 2024-07-14 Functions that had never reached the best compiler in the profile wait longer for it: the message reports about 0.3% on Speedometer 3 and about 4% fewer of these compilations. It landed on 22 July and was reverted three days later in 6e40534d06, to test a suspected loss on the same benchmark. • 220105bd1a 2024-04-29 If a function was compiled a second time without ties to one closure, a bit makes later compilations general from the start. Speedometer 3 gained 0.4%, its chart.js part 1.4% on one Windows test machine. • Also seen in CPython (cpython-081): eb618d5ff0 2022-05-31 Introduced the scheme for the specialising instructions: 12 bits of waiting time and 4 bits of exponent in a 16-bit cell of the instruction stream. • 060a96f1a9 2024-04-04 Made one counter type of it and used the same type for the decision when to compile a trace.

### luajit-119 — Weight the triggers so that the better candidate fires first
Lens: scheduling · Source: LuaJIT
Principle: When several events compete to start an optimisation and one gives better results, let it count faster. Both kinds can share the same counter and limit.
Why it is faster: In a loop that calls a function, both get hot at the same rate, and the function might win by chance. Starting at the loop lets the call be inlined into it, which gives one compact unit.
Applies elsewhere: Web / backend: Weight cache admission by the cost of a miss, not only by frequency. • Native / systems: Choosing inlining roots or merge candidates. • Audio / DSP / graphics: Prefer to pre-render the longest effect chain. • Embedded: Weighted scores for selecting the next maintenance job.
Watch out: Weights are heuristics. Check them with programs that behave differently from your main benchmark.
Seen in LuaJIT: 82eca898db 2011-06-29 "Prefer recording loops over calls. Hotcounts are decremented by 2 for loops and by 1 for calls."

### luajit-122 — Test or gather a property of all bytes with one multiplication
Lens: compression · Source: LuaJIT
Principle: Pick one bit from each byte with a mask, then use a multiplication to spread or collect those bits. This checks or converts all eight bytes of a word at once.
Why it is faster: A multiplication by 0xFF or by a pattern of ones performs many shifts and additions in one instruction. The byte loop with its branches disappears.
Applies elsewhere: Web / backend: Compare or fill packed flags with 64-bit integers in WebAssembly. • Native / systems: Memory fill, mask expansion, encoding checks in assemblers. • Audio / DSP / graphics: Expand 1-bit masks to byte masks for blending. • Embedded: Fill display buffers one word at a time.
Watch out: The multiplication must wrap at 64 bits. In languages with 53-bit numbers use two 32-bit halves.
Seen in LuaJIT: 6f834087d0 2024-08-15 Tests in this way whether a constant fits an instruction that encodes one bit per byte, then collects the eight bits with a second multiplication. • a7d1dbacb1 2012-10-09 Inlined memory fill spreads the fill byte over a word by multiplying with 0x01010101.

### luajit-123 — Encode small numbers in one byte and dispatch on the first byte
Lens: compression · Source: LuaJIT · Also: Go
Principle: Use a prefix code in which the first byte tells the whole length: small values directly, a middle range in two bytes, and the rest in a marker plus a fixed 32-bit field. Handle the one-byte case inline.
Why it is faster: Small tags and lengths dominate, so nearly all numbers take a single predictable compare. The length is known after one byte, unlike codes with a continuation bit in each byte, which need a loop.
Applies elsewhere: Web / backend: Binary WebSocket protocols with many small fields. • Native / systems: Log records, index files, RPC framing. • Audio / DSP / graphics: Delta times in event streams. • Embedded: The decoder is tiny and has no loop.
Watch out: The first byte leaves little room for new forms later. Reject truncated input before you read the long field. Measured for this catalogue on a Ryzen 9 7900X: for random values below 8000 it ran at 0.38x to 0.63x of the plain 7-bit loop, and it tied when decoding values that all fit one byte. If the first byte gives the byte count, 128 to 255 take two bytes, but 256 to 16,383 take three instead of two.
Seen in LuaJIT: 4c6b669c41 2021-03-25 The serialisation format uses this code for tags, lengths and counts, with the long forms in a separate function. • Also seen in Go (golang-201): b85147cd70 2009-07-28 Changes the unsigned integers of the gob format from groups of 7 bits to this form; the message gives simpler overflow checks and easier, faster reading as the reasons.

### luajit-125 — Profile with a timer that only sets a flag
Lens: observability · Source: LuaJIT
Principle: Let a timer increment a counter and request a hook. The running program takes the sample at its next safe point, where its state is consistent.
Why it is faster: The interrupt does almost nothing, so it cannot disturb locks or half-updated data. Between samples, normal code runs with no extra work or with a single flag test.
Applies elsewhere: Web / backend: Sampling hooks in request loops instead of timing every function. • Native / systems: Runtimes, databases and servers with their own safe points. • Audio / DSP / graphics: Count missed deadlines in the audio callback, and report from another thread. • Embedded: A timer interrupt that stores one word, evaluated in the main loop.
Watch out: Samples appear at safe points only, which shifts blame away from long stretches without one. The count covers the time in between.
Seen in LuaJIT: 4dce22c40d 2013-09-02 "Add low-overhead profiler", first for the interpreter, using a timer signal or a thread. • d1194a82eb 2013-09-08 Compiled code tests the profiling flag at chosen places.
