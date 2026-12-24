# Stockfish — technique cards (20)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### stockfish-NNN " stockfish.md

### stockfish-007 — Note while writing which blocks are not empty
Lens: algorithms · Source: Stockfish
Principle: If the consumer of a buffer first has to find its nonzero parts, let the producer note them while the values are still in registers. A bit set with one bit per block is cheap to write and cheap to walk.
Why it is faster: The consumer does not load the buffer once more just for the search. The compare overlaps with the work of the producer, and the consumer can start with its real work at once.
Applies elsewhere: Web / backend: A writer that records non-empty partitions or columns for the reader. • Native / systems: Dirty bitmaps kept by the write path instead of a scan at flush time. • Audio / DSP / graphics: A voice that reports silence, a decoder that notes the last nonzero coefficient. • Embedded: A driver that notes which registers changed.
Watch out: Producer and consumer now share a format. If the consumer often does not run at all, the producer does the work in vain. Measured for this catalogue on a Ryzen 9 7900X: at 5-50% zeros it gave 0.92-1.03x of computing all blocks; it pays from about 85% zeros (1.35-1.78x). Choose the block as large as the unit that the multiply instruction consumes, and list the nonzero blocks first, because a hard to predict jump per block costs more than it saves.
Seen in Stockfish: fff35786bf 2026-05-19 Computes a bit set of nonzero blocks in the layer that produces them, instead of a list of indices in the layer that uses them. On a Neoverse V2 the average of three runs rose from 281,142,378 to 284,753,144 nodes per second; the message states about zero gain for the newest AVX-512 target. • Also seen in Stockfish (stockfish-006): 38e61663d8 2023-06-11 Processes the first dense layer by groups of four input bytes and skips groups that are zero. The message gives up to 10%, with +9.90% on a Ryzen 7 5700U. • a6d9a302b8 2023-08-01 Brings the scheme to 64-bit ARM; the measurements on five processors range from 8.2% to 27.1%. • 97f706ecc1 2023-09-12 Skips single zero inputs in the portable version, about 8.6% faster. • 1af972ef6e 2026-11-27 Uses pairs of inputs for the plain SSE2 build, where the multiply instruction takes two values: 11.82% more nodes per second, 95% interval 9.67% to 13.80%.

### stockfish-010 — Start from the few candidates and look at the gap
Lens: algorithms · Source: Stockfish
Principle: To find all items that stand alone between a fixed point and an attacker, do not expand from the fixed point twice. Take the few attackers that are on a line with it, look up the set of places between the two, and test whether exactly one is occupied.
Why it is faster: Expanding along lines is the costly operation and would be needed for each direction. The table of gaps is small and constant, and there are rarely more than one or two candidates.
Applies elsewhere: Web / backend: Precomputed paths between pairs of nodes in small networks. • Native / systems: Dominance or interval queries with precomputed ranges. • Audio / DSP / graphics: Shadow tests between a light and a point in tile maps. • Embedded: Precomputed routes in a small mesh of devices.
Watch out: A table over all pairs grows with the square of the number of places. The members of the gap must be tested against the current occupation.
Seen in Stockfish: 68e711aac6 2009-03-04 Rewrites the search for pinned and discovered-check pieces around a function for the squares between two others; the message calls the result super fast and also simpler.

### stockfish-011 — Build the condition into the generator
Lens: algorithms · Source: Stockfish
Principle: Instead of generating all candidates and discarding the invalid ones later, compute a mask of allowed results first and intersect it with the generator's sets. What is not allowed is then never created.
Why it is faster: Discarded items cost their creation, their check and their place in the list. The mask is computed once and applied to many items with one operation.
Applies elsewhere: Web / backend: Push filters into the query instead of filtering the result. • Native / systems: Predicate pushdown in scans, constraint propagation in solvers. • Audio / DSP / graphics: Generate only visible particles. • Embedded: Mask unavailable channels before scheduling conversions.
Watch out: The mask costs something even if no candidate is generated. In this commit it paid off partly because the same set was also used elsewhere.
Seen in Stockfish: 400c23f978 2026-10-11 Generates only legal moves with the help of a set of attacked squares that is kept for each position, and removes the later check: +2.20% ± 0.46 in a 60 second test. • 7c267587fc 2009-04-20 Searches for a mate threat only among moves that can give check instead of all legal moves, which reduces the moves to test more than ten times.

### stockfish-017 — Stop the recursion one level earlier
Lens: algorithms · Source: Stockfish
Principle: If the last level of a recursion only counts or returns a constant, handle it in the level above. Take the length of the list of children instead of calling the function for each of them.
Why it is faster: In a tree nearly all nodes are leaves. The calls, the state changes and their undoing for all leaves disappear.
Applies elsewhere: Web / backend: Count child documents with an aggregate instead of loading them. • Native / systems: Directory size with batch metadata, recursion cut-offs in general. • Audio / DSP / graphics: Leaves of a bounding volume tree tested in their parent. • Embedded: Avoids one stack frame per leaf.
Watch out: Side effects of the visit, such as statistics or checks, no longer happen for the leaves. Depth zero at the first call must be handled separately. Measured for this catalogue on a Ryzen 9 7900X: it gave 3.84-6.59x, but counting from the sizes of the target sets without building any list (ppsspp-137) gave 7.82-19.3x
Seen in Stockfish: 483a257618 2009-11-04 Counts the moves at the last level instead of making and taking back each of them. • 3a2cd37080 2010-08-06 Also drops scoring and sorting, which a count does not need; the speed more than doubles. • e215a88cdd 2013-06-21 Moves the test in front of the call, so that leaves cause no call at all, for almost 2%.

### stockfish-018 — Look up the difference of two hashes
Lens: algorithms · Source: Stockfish
Principle: With a hash built by exclusive or, the difference of two states equals the hash of the steps between them. Put the hashes of all possible single steps into a table. Whether one step leads from one state to another is then one lookup.
Why it is faster: Without the table, all possible steps would have to be generated and applied to see whether one reaches the other state.
Applies elsewhere: Web / backend: Find out which single flag differs between two hashed configurations. • Native / systems: Detect a single changed block with xor checksums. • Audio / DSP / graphics: Identify the one changed cell of a pattern. • Embedded: Locate a flipped bit with a syndrome table.
Watch out: A match of the hash is not a proof, so check the found step against the state. The table is only possible if the number of different steps is small.
Seen in Stockfish: 91a76331ca 2018-05-16 Detects that a move back to an earlier position is available without generating any moves. The keys of all reversible moves are stored in a cuckoo hash table at start; the algorithm comes from a paper by Marcel van Kervinck. • caff844556 2026-11-20 Replaces the cuckoo table by one with linear probing for this lookup, +1.15% ± 0.27. • d0401bd03d 2026-11-25 Stores how far back the comparison can reach at all, so that the limit is not computed from two counters each time.

### stockfish-020 — Restore saved values instead of computing them back
Lens: algorithms · Source: Stockfish
Principle: When a state is changed and later returned to its former value, keep the derived values of the old state in a small record per step. Undoing then only switches back to the previous record. Recompute backwards only what is large and cheap to reverse.
Why it is faster: Restoring is a pointer change or a short copy. Inverting each update would cost as much as the update itself, and some information cannot be recovered at all.
Applies elsewhere: Web / backend: Keep the previous version for rollback instead of inverse operations. • Native / systems: Backtracking solvers, undo logs, nested scopes in compilers. • Audio / DSP / graphics: Save the state of a filter before a look-ahead. • Embedded: Shadow registers restored after an interrupt.
Watch out: Each level needs memory, so keep the record small. Large parts, such as the board itself, are better reversed in place. Measured for this catalogue on a Ryzen 9 7900X: around 6 levels deep only 0.84-1.23x over reversing the change; writing the constant field once as well (luajit-014) gave 1.24-1.43x
Seen in Stockfish: 595c7d75a2 2009-05-21 Saves the key and two scores before a skipped turn and copies them back, instead of computing the reversal. • 1dc27f3232 2009-02-20 Puts the saved values into one struct that can be copied as a block, and drops the functions that copied field by field. • 13f90a30ef 2012-10-28 Copies only the leading part of this record to the next one, up to the first field that is computed anew. • 436a73c9f1 2026-11-21 Keeps the records in a ring buffer inside the position object instead of on the stack and in a separate container; the message calls this no functional change and gives no speed.

### stockfish-021 — Send easy inputs to a smaller model
Lens: algorithms · Source: Stockfish
Principle: If a cheap measure separates easy inputs from difficult ones, train or tune a small model for the easy ones and use the large model only for the rest.
Why it is faster: The small model costs a fraction and is accurate enough in its narrow field. The average cost falls with the share of easy inputs.
Applies elsewhere: Web / backend: A small language model or rule set in front of a large one. • Native / systems: Fast path and full solver, cascaded classifiers. • Audio / DSP / graphics: Simple shading for distant objects, cheap resampling for quiet voices. • Embedded: Wake-word detection in front of the full recognizer.
Watch out: The selection must be much cheaper than the saving. Each improvement of the large model shifts the balance, so test from time to time whether the small one is still worthwhile. Measured for this catalogue on a Ryzen 9 7900X: changes 0.02-0.54% of the answers; if cheap terms decide 95% of the inputs, testing them first (meshopt-042, croaring-022) is exact and gave 12.9-40.8x
Seen in Stockfish: 584d9efedc 2023-12-02 Adds a second, much smaller network for positions with a large difference in material, trained only on such positions. It was judged by playing strength. • ab8f901d25 2026-05-04 Removes it in 2026. Speed falls by 2.5% in a local measurement, but the large network judges better, and only one kind of network has to be maintained.

### stockfish-023 — Order a fixpoint iteration so that results flow forward
Lens: algorithms · Source: Stockfish · Also: Wasmtime, .NET, Mesa
Principle: When values depend on each other and a table is swept until nothing changes, number the entries so that the easily decided ones come first and others depend on earlier entries. A sweep then uses values found in the same sweep.
Why it is faster: In an unfavourable order each sweep moves information by only one step. In a good order it passes through the whole chain at once, and the number of sweeps falls.
Applies elsewhere: Web / backend: Recalculate a sheet in order of dependencies. • Native / systems: Data-flow analysis in reverse postorder, iterative solvers. • Audio / DSP / graphics: Distance fields with sweeps in alternating directions. • Embedded: Order of steps in a propagation of constraints.
Watch out: The result must not depend on the order, which holds for monotone rules. If the dependencies have no cycles, one pass in topological order is enough. Measured for this catalogue on a Ryzen 9 7900X: a complete order with one sweep (box2d-001) gave 24.1-30.4x against 17.4-18.8x, not counting the time of ordering. On long dependency chains use an explicit stack for the ordering walk, because recursion can overflow. Fill a worklist in this order before the start; then only nodes in loops are visited again. For facts that travel from later to earlier code, such as which values are still needed, go from the last block to the first.
Seen in Stockfish: 15683034a7 2011-06-15 Decides more entries in the first pass and speeds up the initialization of a win and draw table by about 50%. • 10d29add18 2013-02-13 Reverses one part of the index so that the pawns near their goal come first: 26 instead of 30 sweeps. • e0dfb0bc34 2013-02-15 Visits the entries of the side with the easy wins first: 15 sweeps. • Also seen in Wasmtime (wasmtime-005): dde1ada5c3 2025-12-17 Choosing the cheapest form of each value now walks the values in dependency order once. The old loop usually needed one or two rounds plus a last one, with up to 14 rounds in pulldown-cmark. The message found no significant change in compile time on the default suite, and states the gain as a better worst case. • Also seen in Wasmtime (wasmtime-080): 8c84ad0aae 2026-09-08 Alias analysis fills its worklist with all blocks in post-order and takes them from the end. By instructions executed, the message reports faster compilation on 13 of 26 benchmarks, by up to 1.02 times, and up to 16.27 times on added benchmarks with 1000 different globals (up to 11.85 times by cycles). • Also seen in .NET (dotnet-040): e65ebc920e 2023-04-01 The compiler computes which blocks can reach which others in reverse postorder and needs fewer rounds. A new union operation on bit sets also returns whether the target changed. • Also seen in Mesa (mesa-011): b2c6ba0c4b 2015-06-08 The liveness analysis of the i965 compiler walks its blocks from the last to the first and updates the output set before the input set. The message explains the change from order n squared to n times the loop depth and gives -20.3501% compile time for one test shader.

### stockfish-028 — Produce candidates in stages and stop when one suffices
Lens: laziness · Source: Stockfish
Principle: If the consumer usually stops after a few candidates, do not create, score and sort all of them first. Hand out the most promising ones first, in stages: a remembered candidate, then a small good group, then the rest. Start a stage only when the previous one is used up.
Why it is faster: Most of the work belongs to the large later stages, and these are often never reached. The test for the next stage lies at the end of a stage, not at each candidate.
Applies elsewhere: Web / backend: Try the cache, then the replica, then the slow service. • Native / systems: Query plans with a limit, lazy iterators, candidate generation in schedulers. • Audio / DSP / graphics: Test the last hit object first in ray casting. • Embedded: Try the last known channel before a full scan.
Watch out: Stages must not hand out the same candidate twice, so remembered ones have to be skipped later. If the consumer nearly always needs everything, one pass is simpler and faster. Measured for this catalogue on a Ryzen 9 7900X: if any or no candidate is accepted it gave 0.76-0.87x with trials of 4 ns and 0.93-1.08x with 75 ns
Seen in Stockfish: 6cf28d4aa7 2009-08-27 Lets the function that returns the next move start the following stage itself when the current list is empty, so that callers need no check of the result. The message reports 3.2% from this patch. • 297c40291a 2019-06-17 Skips generation, scoring and sorting of the quiet moves when the caller has already decided not to look at them. • 17a0e6648c 2026-10-24 Restructures the stages in 2026: the kind of the picker is stored once, and stages for remembered moves and initialization are merged.

### stockfish-035 — Step back once to give the parent the expensive result
Lens: caching · Source: Stockfish
Principle: If the first of many siblings has to be computed from scratch, derive the data of the common parent from it with one small backward step and store it there. All further siblings then need only their own small change.
Why it is faster: One full computation serves the whole family. Without the backward step each sibling meets the same missing parent and starts from scratch again.
Applies elsewhere: Web / backend: Store a cached parent page or aggregate when a child request had to build it anyway. • Native / systems: Incremental builds and layout trees, where siblings share a base state. • Audio / DSP / graphics: Several variants of one effect chain rendered from the same input. • Embedded: Sensor models tested with several small parameter changes.
Watch out: The change must be reversible without loss. The backward step is wasted if the parent has no further children to be evaluated. Measured for this catalogue on a Ryzen 9 7900X: if all states are asked or the walk is one deep line, it gave 0.80-1.22x of walking back to a computed state (mesen2-152)
Seen in Stockfish: e9997afb1c 2025-02-03 After a computation from scratch, applies the changes backwards to earlier positions of the line, so that later siblings find a computed parent. It replaced a separate function that prepared the parent in advance. The message reports game tests, not a speed. • 2046d5da30 2020-10-20 Introduced the older scheme, which also refreshed the layer of the position before the current one, because its other children are likely to be needed next.

### stockfish-036 — Refresh from the last state seen in the same bucket
Lens: caching · Source: Stockfish
Principle: Sometimes one key changes the meaning of all terms, so that the previous sum is useless. Keep one stored state per value of this key: its set of items and its sum. A refresh compares the current set with the stored one and applies only the differences.
Why it is faster: States in the same bucket are usually similar, so most terms cancel. The cost is one stored set and sum per bucket and thread, and a comparison of the sets.
Applies elsewhere: Web / backend: Rendering per tenant or per locale: patch the last output of the same tenant. • Native / systems: Glyph atlases or register state per mode, updated by difference on a mode switch. • Audio / DSP / graphics: Filter states per sample rate, light lists per camera cell. • Embedded: Display buffers per screen page, repainted only where they differ.
Watch out: The stored entry must be updated together with its item set. Rarely used buckets hold old states whose difference may be larger than the current set. Measured for this catalogue on a Ryzen 9 7900X: with 32 tables only 0.33-0.98x, with 8 tables and 4 changes 0.49-1.07x of a full sum; with 2 tables updating all of them (melonds-049) is faster
Seen in Stockfish: 49ef4c935a 2024-04-20 Keeps for each thread a table with one entry per king square. When the king moves into another bucket, the sums are updated from the entry by the differences of the piece sets and copied back, instead of adding every piece. • 940a3a7383 2024-04-25 Extends the cache to the second, smaller network of that time, so that the old path from scratch could be deleted. • e608eab8dd 2024-05-12 Combines each removal with an addition and writes the cache entry and the result in one pass.

### stockfish-038 — Age cache entries with a small generation counter
Lens: caching · Source: Stockfish
Principle: Store in each entry the number of the round in which it was written. A new round only increments the counter; nothing is cleared. When a slot is needed, replace the entry with the lowest value, which is its worth minus a penalty for each round of age.
Why it is faster: Old entries stay useful for lookups and still give way to new ones. Starting a new round costs one addition instead of a pass over the table.
Applies elsewhere: Web / backend: Caches with a generation per deployment or tenant. • Native / systems: Buffer pools and clock algorithms with a few age bits. • Audio / DSP / graphics: Texture or glyph caches with the frame number. • Embedded: Few bits are enough on small systems, if the subtraction wraps.
Watch out: A counter of few bits wraps around, so compute the age with a masked subtraction. Very old entries can then look young again. Measured for this catalogue on a Ryzen 9 7900X: if all keys are new in each round it gave 0.96-0.99x; at 1% new, never clearing is as fast (2.20-3.97x)
Seen in Stockfish: d47aa639bd 2024-04-18 Measures the age per entry instead of refreshing entries on each lookup, so that a store prefers new data over old for the same key. • 573f0e364f 2021-02-11 Names the bits and the cycle length of the counter; the arithmetic that handles its wrap-around was already present. • 9451419912 2021-12-08 Tunes the replacement rule so that entries of important positions replace old ones more easily.

### stockfish-041 — Store the expensive part before the whole result is ready
Lens: caching · Source: Stockfish
Principle: If a cache entry consists of a costly intermediate value and a final result that comes later, store the intermediate value as soon as it is known. Mark the final part as missing, and accept such partial entries in lookups.
Why it is faster: Between the two moments the work may be cut short, or the same key may be needed again. The costly value is then already there.
Applies elsewhere: Web / backend: Cache a parsed document before rendering is finished. • Native / systems: Store symbol information before code generation, checkpoint long jobs. • Audio / DSP / graphics: Keep a decoded sample while later effects are still computed. • Embedded: Save the raw calibrated value before filtering.
Watch out: Each reader must check which parts are valid. The early store must not replace an entry that already holds a more valuable result.
Seen in Stockfish: e2c0b5f995 2010-07-20 Stores the static evaluation of a position as soon as it is computed, without a search result, for 0.8%. • 226bd54064 2010-05-22 Before that, had made the static evaluation a field of every entry instead of saving it only in some cases, for around 5%.

### stockfish-052 — Find a multiplier that turns scattered bits into an index
Lens: lookup-tables · Source: Stockfish
Principle: A function depends only on a few scattered bits of a word. Mask them, multiply by a constant and take the top bits as an index into a table of results. Search the constant by trial at start-up or offline, and accept it if no two inputs with different results share a slot.
Why it is faster: One "and", one multiplication, one shift and one load replace a loop. The work of finding the constant is done once.
Applies elsewhere: Web / backend: Keyword recognition with a perfect hash. • Native / systems: Instruction decoders with scattered opcode fields, bit scan with a de Bruijn constant. • Audio / DSP / graphics: Lookup by a pattern of neighbouring pixels. • Embedded: Decoding scattered port bits without a loop.
Watch out: The table can be large and compete for cache; here it was finally replaced by arithmetic. The trial has to compare results, not only indices. Measured for this catalogue on a Ryzen 9 7900X: a bit-gather instruction (ppsspp-186) gave 11.0-31.7x against 9.94-21.7x; with other data read between only 1.31-1.77x, since the tables leave the cache
Seen in Stockfish: d632e77058 2011-06-07 Finds the multipliers for the attack tables of line-moving pieces by a search at program start. The message calls the search very fast for the 32-bit variant and not yet satisfying for 64 bits. • 4c9d570e43 2011-06-14 Speeds up filling these tables with a faster walk over all possible inputs. • 821e0960b5 2026-11-21 Retires this method in favour of an arithmetic one on all platforms.

### stockfish-095 — Sort a short list by counting larger items
Lens: simd · Source: Stockfish
Principle: For a short list, compute the rank of each item directly: the number of items that are larger, plus the number of equal items before it. Then write the item to the place given by its rank. All comparisons for one item are one or a few vector compares.
Why it is faster: There are no branches that depend on the data. The number of comparisons grows with the square, but vectors do many of them at once and the processor never has to guess.
Applies elsewhere: Web / backend: Ranking a few numbers in a typed array kernel. • Native / systems: Sorting networks and small sorts inside larger sorts. • Audio / DSP / graphics: Median filters over small windows. • Embedded: Cores with predication but without branch prediction.
Watch out: The number of vector steps grows with the list, so process only as many vectors as the length needs. The rank must count equal items consistently, or two items get the same place. Measured for this catalogue on a Ryzen 9 7900X: mostly 0-3 records, or 2-16 with 90% zeros or nearly in order: 0.36-0.63x of the library sort (16 lanes)
Seen in Stockfish: 88fe5abc36 2026-12-12 Sorts lists of up to 32 moves in this way on targets without AVX-512. In the message's table the gain is +0.21% to +1.82% with AVX2 and −0.86% to +1.23% on plain x86-64 for different compilers, with 3.9 to 4.8 million fewer mispredicted branches per benchmark. • 3ce968faa8 2026-12-20 Counts the comparison results on AVX2 with a sign mask and a population count instead of adding up lanes.

### stockfish-096 — Insert into a sorted vector with one compare and one shift
Lens: simd · Source: Stockfish
Principle: Keep a short sorted list in vector registers. To insert a value, compare it with all lanes at once, shift the smaller part by one lane and put the value into the gap. Both follow from one compare mask, without a loop.
Why it is faster: The inner loop of the insertion sort, whose length is hard to predict, becomes a fixed sequence. The sorted part is not loaded and stored again for each item.
Applies elsewhere: Web / backend: Top results per query in WebAssembly with shuffles. • Native / systems: Top-k operators, nearest neighbour lists. • Audio / DSP / graphics: Sorted lists of the strongest peaks or lights. • Embedded: Small sorted windows for median filters.
Watch out: Lists longer than the registers need a second method for the rest. Unused lanes must hold a value that sorts last and never occurs as a key. Measured for this catalogue on a Ryzen 9 7900X: mostly 0-3 records, or 2-16 nearly in order or with 90% zeros: 0.51-0.88x of the library sort; 20-64 records 0.69-1.02x
Seen in Stockfish: 04ce2c04d7 2026-05-04 Keeps up to 16 moves and their scores in two registers and inserts with a compare and an expand: +2.85% in a local test. • 32619a0294 2026-07-03 Enables the code for all AVX-512 builds instead of only the newest kind.

### stockfish-098 — Merge two running arrays that are only read as a sum
Lens: memory-layout · Source: Stockfish
Principle: If two arrays are updated separately but every reader adds them element by element, keep only the sum and let both kinds of updates change it directly.
Why it is faster: Half of the memory is touched per update, one load and store per element disappears, and the reader no longer adds. The smaller footprint also helps when several threads share a cache.
Applies elsewhere: Web / backend: One balance instead of credits and debits that are always netted. • Native / systems: Merge separate counters when only the total is reported. • Audio / DSP / graphics: One accumulation buffer for direct and ambient light if no pass reads them separately. • Embedded: A single error integral instead of two partial ones.
Watch out: It is no longer possible to recompute one part alone. Clamping or rounding of the parts before the addition would give another result. Measured for this catalogue on a Ryzen 9 7900X: in the native build (AVX-512 processor) it only tied with adding two arrays at each read: 0.91-1.05x
Seen in Stockfish: 7c7fe322ea 2026-06-10 Merges the separate sums for piece positions and for threats into one array per side. The author gives about 2.5% on a local machine and names the halved cache footprint and the saved loads and stores.

### stockfish-099 — Reorder elements so that zeros fall into the same block
Lens: memory-layout · Source: Stockfish
Principle: When blocks can be skipped only if all their elements are zero, the order of the elements decides how often that happens. If the order is free, record which elements are active together on typical data and choose a permutation that gives the fewest nonzero blocks. Permute the constant data once, offline.
Why it is faster: The same number of zero elements produces more zero blocks, and the program itself does no extra work.
Applies elsewhere: Web / backend: Group columns that are usually null together in one page. • Native / systems: Order struct fields or basic blocks by joint use, pack rarely set flags in one word. • Audio / DSP / graphics: Order partials or bands so that silent ones form whole vectors. • Embedded: Arrange coefficients so that whole flash blocks need not be read.
Watch out: The permutation fits the data that was recorded. Everything that refers to the elements by index, on both sides, has to be permuted together.
Seen in Stockfish: 32d3284df5 2023-06-13 Permutes the neurons of the network with a greedy algorithm: position by position it takes the neuron that gives the fewest nonzero groups of four on recorded activations. Measured gain: +1.13%. • 38e61663d8 2023-06-11 The commit that introduced the skipping already contained a network with reordered weights for this reason.

### stockfish-122 — Let threads run the same search and share a cache
Lens: concurrency · Source: Stockfish
Principle: If a search is hard to divide, let all threads work on the whole problem with slightly different order or depth. They share only a table of results without locks. A thread that meets a finished part takes it from the table.
Why it is faster: Dividing work needs waiting, locks and good guesses about sizes. Here nobody waits. Some work is done twice, but this loss grows more slowly than the waiting would with many threads.
Applies elsewhere: Web / backend: Several workers explore variants and share a result cache. • Native / systems: Portfolio solvers that share learned clauses. • Audio / DSP / graphics: Progressive renderers that share an irradiance cache. • Embedded: Only sensible with a fast shared memory.
Watch out: Results differ from run to run, which makes debugging harder. Reported speed in steps per second overstates the progress, since threads repeat work of others. Measured for this catalogue on a Ryzen 9 7900X: with 14 moves at the root a queue of root moves with one shared table gave 1.45-2.40x against 1.21-2.35x; with 3 root moves it wins from 4 threads
Seen in Stockfish: ecc5ff6693 2015-10-06 Replaces the division of work at common nodes by this scheme and removes the locks and the idle time. The message says that it scales better with many threads, as measured by games with 20 threads. • 38adb487ca 2015-12-18 Gives the helper threads different depth patterns. • 66818f2e85 2019-03-20 Removes these patterns again after tests showed no need for them.

### stockfish-129 — Step through all subsets of a mask with one subtraction
Lens: compression · Source: Stockfish
Principle: To visit each subset of the set bits of a mask, start with the empty set and compute the next subset as (s - mask) & mask. The sequence ends when it returns to zero.
Why it is faster: Each step is two instructions. Building each subset from a counter needs a loop over the bits of the mask.
Applies elsewhere: Web / backend: Enumerating feature flag combinations in tests. • Native / systems: Dynamic programming over subsets, filling tables indexed by masked bits. • Audio / DSP / graphics: Precomputing lookup tables for neighbour patterns. • Embedded: Testing all combinations of a group of pins.
Watch out: The number of subsets doubles with every bit. The subtraction must wrap around, so use unsigned numbers. Measured for this catalogue on a Ryzen 9 7900X: if the list is stored, doubling (faiss-037) gave 8.20-49.8x against 5.64-18.4x; it needs no memory and no special instruction
Seen in Stockfish: 4c9d570e43 2011-06-14 Replaces a function that spread the bits of a counter over the mask by this step, while filling the attack tables at start.
