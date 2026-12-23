# hashbrown — technique cards (30)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### hashbrown-NNN " hashbrown.md

### hashbrown-004 — Step between groups by growing strides that still visit every group once
Lens: algorithms · Source: hashbrown
Principle: After a full group, jump by one group width, then two more, then three more. With a power-of-two table these triangular offsets reach every group exactly once before repeating.
Why it is faster: Linear probing makes long runs of full slots that slow every key landing in them. Growing strides leave a crowded area after a few steps, while the first steps stay near for the cache. The update is two additions and a mask, with no second hash.
Applies elsewhere: Web / backend: Open-addressing maps in managed languages can use the same two-line step. • Native / systems: Any hashed on-disk bucket scheme can try near pages first and still cover the file. • Audio / DSP / graphics: Scattering grains or voices over a power-of-two pool avoids clumps without a random generator. • Embedded: Two additions and a mask cost less than a second hash or a modulo.
Watch out: Full coverage needs a power-of-two number of slots and a stride unit that divides it. The order visited differs from linear probing by design. Measured for this catalogue on a Ryzen 9 7900X: with well-spread hashes at half load it tied with linear group steps; when start positions clustered, an odd step taken from the hash was mostly 1.2x to 2.7x faster.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: probes by triangular numbers; the comment says each group is visited exactly once. • 5831421163 2020-10-13 Turns the probe iterator into a plain structure with a step function, which removes an unwrap of a value that is always present. • efa26d7468 2026-07-04 Uses wrapping additions, because the sums may overflow before the mask is applied.

### hashbrown-006 — Copy a hash table by copying its layout, not by inserting again
Lens: algorithms · Source: hashbrown · Also: HarfBuzz
Principle: A copy with the same size and the same hash function can take over the metadata array byte for byte and put each element at the same index. If elements are plain data, copy that array in bulk as well.
Why it is faster: No hashing, no probing and no growth steps are needed. The metadata copy is a straight memory copy, and elements are visited in memory order. For plain elements the whole operation is two block copies.
Applies elsewhere: Web / backend: Copy-on-write configuration snapshots become a memory copy. • Native / systems: Forking a page table, symbol table or index for a reader works the same way. • Audio / DSP / graphics: Duplicate a preset or voice state as one block. • Embedded: A plain-data table can be saved to and restored from storage as an image.
Watch out: The copy must use the same hash seed. It also inherits the deleted markers and any oversize capacity. A growing vector of plain elements can use reallocation, which may extend the block without a copy.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: clone copies all tags in one pass and clones each element into the same index. • 4f905bdbc2 2020-03-16 Adds a specialised path that copies the element array as one block for plain-copy types. • 1fa1dcca99 2024-03-04 Fixes the unwinding path, which could destroy an element that had not been written yet. • 41e6a490a5 2025-11-17 Narrows that path to types whose clone is known to be a plain copy, not every type that merely allows one. • Also seen in HarfBuzz (harfbuzz-126): fd282dcfe7 2025-09-13 Copied the item array directly in the assignment of maps with trivial item types. • 29d49eced8 2023-11-01 Marked types that stay valid when reallocation moves them, and used the fast growth path for hash maps and variation tuples.

### hashbrown-010 — Take an entry out, transform it, and put it back in the same slot
Lens: algorithms · Source: hashbrown
Principle: To replace an entry with a value computed from the old one, remember its metadata, take it out, compute, and restore the metadata if there is a result. Since the key keeps its place, no new search is needed.
Why it is faster: It replaces a removal followed by an insertion. That saves a hash, a probe and possibly a rebuild, and leaves no deleted marker behind. While the callback runs the table is in a valid "removed" state, so a failure there does no harm.
Applies elsewhere: Web / backend: Compute-if-present in caches and state machines keyed by session. • Native / systems: Updating a node in a tree by moving the value out and in, without unlinking it. • Audio / DSP / graphics: Swap the processor in a graph slot without rebuilding the graph. • Embedded: Avoids a delete and insert pair with its extra writes.
Watch out: The callback must not touch the table, and the new entry must keep an equal key. Measured for this catalogue on a Ryzen 9 7900X: for a small value that can be changed where it lies, writing through the found slot was up to 3.2x faster than taking it out and putting it back.
Seen in hashbrown: 125c2c9399 2020-08-23 Adds replace_bucket_with for the entry functions that replace or remove depending on a callback.

### hashbrown-011 — Correct a running scan by one bit instead of starting it again
Lens: algorithms · Source: hashbrown
Principle: If a scan keeps a cached block mask and a count of remaining items, a removal can be passed on to it. Work out whether the slot lies behind, inside or ahead of the block, and adjust the mask and the count.
Why it is faster: The scan continues without a restart, a snapshot or a list of deferred deletions. Each correction is a position compare and at most one bit change, while a new scan would repeat all blocks already done.
Applies elsewhere: Web / backend: Cursors over a live session table can survive expiry of entries. • Native / systems: Incremental rehashing and background sweeps can run between ordinary operations. • Audio / DSP / graphics: Removing finished voices while walking the active mask is the same bit update. • Embedded: A sweep in the idle loop can go on while handlers remove entries.
Watch out: Every change has to be reported, and a growth of the table invalidates the scan. Entries added during the scan need a rule of their own. Measured for this catalogue on a Ryzen 9 7900X: when only the entry just visited is removed, erasing it directly in the group-mask loop was mostly as fast, with no mask or count to correct.
Seen in hashbrown: df9becf112 2020-07-03 Adds reflect_removal. A comment explains why the block is not reloaded: it might show other changes and count them twice. • cb707fffe4 2020-07-03 Adds the counterpart for insertions. • d162c6394f 2020-07-03 Merges both into one function with shared branches.

### hashbrown-017 — When a rebuild is needed near the limit, grow a full step instead of refitting
Lens: amortization · Source: hashbrown
Principle: A structure that fills with dead entries needs a rebuild now and then. If it is mostly live when that happens, move to the next size up, not to the size that just fits. Otherwise the next few operations trigger another rebuild.
Why it is faster: A rebuild costs time proportional to the size, so it must buy a proportional number of cheap operations. Refitting just under the limit buys almost none, and a steady insert and delete load turns every insert into a rebuild. Growing restores constant amortized cost at the price of some memory.
Applies elsewhere: Web / backend: Queues, log-structured stores and caches that compact at a threshold need the same gap between "compact" and "full". • Native / systems: Garbage collectors and slab allocators should leave headroom in proportion to live data. • Audio / DSP / graphics: Ring buffers that resize under load should jump a full step, so the audio thread does not meet a resize again soon. • Embedded: With fixed memory, start cleaning earlier so that every clean-up frees a set share of the space.
Watch out: Growth is driven by churn as well as size, so a table can end up one step larger than its peak length suggests. Measured for this catalogue on a Ryzen 9 7900X: at 40% live entries it tied with refitting; with a million slots, 85% live, cleaning in place up to 25/32 load was as fast without doubling the table.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: the version without the step, with the in-place path below half capacity. • afc20d7cdc 2019-06-03 Before this, a table just under its limit could rehash on every insert and removal. The commit measures insert_erase_std_serial with 895 entries: 9,875,585 ns before and 60,696 ns after, a factor of 162.71.

### hashbrown-018 — Find the slot first, and grow only if that slot would use up a free one
Lens: amortization · Source: hashbrown
Principle: A full budget does not always mean that there is no room. If the insertion lands on a slot that already counts against the budget, such as a deleted marker, the load does not rise and no growth is needed.
Why it is faster: It avoids an expensive rebuild in the case where the insert replaces a dead slot. In the usual case it costs one test of a tag that was just loaded, and the search is repeated only when the table really grows.
Applies elsewhere: Web / backend: Connection pools at their limit can reuse a dead entry before asking for more. • Native / systems: Free-space maps should look at holes before extending the file. • Audio / DSP / graphics: A full voice pool can take over a finished voice without a reallocation on the audio thread. • Embedded: Matters most when growth is impossible or needs a slow erase.
Watch out: The slot search needs at least one free or deleted slot to stop. Combined find-or-insert paths may still reserve up front to get that guarantee. Measured for this catalogue on a Ryzen 9 7900X: under constant insert and delete it gained little, mostly 1.02x to 1.10x over testing the budget first.
Seen in hashbrown: fb8508ab81 2019-04-25 Inserting on a deleted marker no longer grows the table; the reserve call moves behind the slot search. • ac65b9fc77 2021-01-18 Adds an insert that never grows and hands the value back on failure, using the same test.

### hashbrown-019 — Reserve half the expected count when many keys may already exist
Lens: amortization · Source: hashbrown
Principle: Before a bulk insert the source tells how many items will come, but not how many are new. Reserve the full number for an empty map and half of it otherwise.
Why it is faster: Reserving everything can double a table that then receives only updates. Reserving nothing causes a chain of rehashes. With half, the table resizes at most twice in the worst case, and does not jump far when most keys are repeats.
Applies elsewhere: Web / backend: Merging a batch of rows into an existing cache or index. • Native / systems: Merging symbol tables or string pools at link time. • Audio / DSP / graphics: Adding a block of events to a live event map without repeated growth. • Embedded: When memory is tight, half the hint is a safer first request.
Watch out: The hint may come from outside. Cap it, so that a wrong or hostile length cannot force a huge allocation. Measured for this catalogue on a Ryzen 9 7900X: with four times the capacity in repeated keys, reserving half ran at 0.40x to 0.67x of no reservation; with only new keys, a full reservation was faster.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: extend uses this rule, with the comment that the map "will only resize twice in the worst case". • b69131afd3 2018-11-19 Applies the same rule to the parallel version, where the total length is known after collection.

### hashbrown-020 — Move entries to a new table with a reduced insert, and set the counters once
Lens: amortization · Source: hashbrown
Principle: During a rebuild the target has no deleted markers, has enough room, and all keys are distinct. Use an insert that relies on all three, and update the totals after the loop.
Why it is faster: The loop does only what each entry needs: hash, first free slot, tag, copy. No capacity test, no key comparison and no counter update runs per entry. Elements move as raw bytes, without constructors.
Applies elsewhere: Web / backend: Bulk-load paths in databases can build indexes with constraints checked beforehand. • Native / systems: Compacting collectors and log rewriting move known-valid records without checking them again. • Audio / DSP / graphics: Rebuilding a wavetable or voice index at load time can skip the run-time checks. • Embedded: Fewer writes to counters kept in slow memory.
Watch out: If the loop can fail in the middle, the counters must never claim entries that are not there. Setting them last solves that. Measured for this catalogue on a Ryzen 9 7900X: with a cheap hash it was only 1.05x to 1.14x faster than checked inserts when doubling; placing unprobed entries directly was 1.3x to 2.3x faster than this.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: resize uses the reduced insert and sets the item count and budget for all entries at once. • b8c0e54240 2021-07-15 Turns the per-element move into a raw byte copy of a size given at run time. • 39d5838f5e 2023-08-05 Sets the counters after the loop, and skips free slots by group masks.

### hashbrown-022 — Let padding lanes match, and repair the result in the rare small case
Lens: branching-fast-paths · Source: hashbrown
Principle: If the structure can be smaller than the vector, padding lanes may look like valid hits. Instead of masking them out at every step, use the raw result and test once at the end whether it points to a valid place.
Why it is faster: The probe loop stays the same for all sizes and has no masking in it. The final check reads a tag that is about to be written anyway, and its branch is almost never taken. The second scan runs only in tables that fit in one group.
Applies elsewhere: Web / backend: Vectorised filters over short batches can read the padded tail and correct the count once. • Native / systems: Search in padded nodes or blocks: search all lanes, then clamp the result. • Audio / DSP / graphics: Fixed-width voice loops can process idle lanes and ignore their output instead of masking each stage. • Embedded: One rare correction is cheaper in code size than a second loop for small sizes.
Watch out: The repair relies on at least one real free slot. Without that guarantee, the second scan returns a padding lane. Measured for this catalogue on a Ryzen 9 7900X: masking the padding lanes behind a predictable size test was 1.05x to 1.3x faster in most cases, and 3x to 5x faster in full tables below one group.
Seen in hashbrown: 17be6d5c8f 2018-10-30 Fixes the first reported bug: a padding lane matched, and after masking the index it pointed to a full slot. The repair is a second scan from slot 0, which must meet a free slot before the padding. • b9d97a8b29 2021-04-13 Moves the repair into its own function, so that the combined find-or-insert loop runs it once at the end.

### hashbrown-027 — Express branch likelihood with an empty cold function
Lens: branching-fast-paths · Source: hashbrown
Principle: Where a language has no likely or unlikely marker, call an empty function marked as cold on the rare side. The compiler takes the hint and the call vanishes.
Why it is faster: The hint decides which side falls through and which code is moved away, so hot code is straight and dense. No instruction is left over. Whether it works depends on the compiler version, so it has to be checked in the output.
Applies elsewhere: Web / backend: Runtimes with profile-guided compilation find this alone; use hints in ahead-of-time builds. • Native / systems: Error checks in parsers and allocators are good candidates. • Audio / DSP / graphics: Mark denormal, clipping and silence cases as rare. • Embedded: On cores without branch prediction, the layout decides the cost directly.
Watch out: A wrong hint is worse than none. Look at the generated code again after compiler upgrades. Measured for this catalogue on a Ryzen 9 7900X: in a group-probing lookup it tied in both builds, 0.96x to 1.05x, for hits and misses.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: uses the compiler hint where available; a comment says it "consistently improves performance by 10-15%". • 55ea34dfff 2020-10-30 Adds the cold-function form for the stable compiler. • d677fd42df 2023-05-31 Removes it again, because it "didn't work" with the compiler of that time. • 64bd7db1d1 2025-07-26 Brings it back after a compiler change, having checked that branch weights appear in the intermediate code.

### hashbrown-028 — Tell the compiler that a scanned word is not zero
Lens: cpu-microopt · Source: hashbrown
Principle: Counting trailing zeros is undefined or special for zero on some instructions. If the code has just tested for zero, use the scan variant that assumes a non-zero input.
Why it is faster: The general version must define a result for zero, and on processors with only the older scan instruction this means an extra branch or conditional move. The test is already in the loop, so the second one is pure waste.
Applies elsewhere: Web / backend: Applies to compiled extensions and bit-set libraries. • Native / systems: Bitmap allocators, schedulers and set iterators all test before they scan. • Audio / DSP / graphics: Voice-mask loops can use the same variant. • Embedded: Helps where the scan is a library routine with its own zero test.
Watch out: With a zero input the result is garbage. Prefer a type or an assertion that proves the test was made. Measured for this catalogue on a Ryzen 9 7900X: in a loop over set bits it tied in both builds, 0.90x to 1.04x; the compiler already knew that the word was not zero.
Seen in hashbrown: 17be6d5c8f 2018-10-30 Introduces a scan for non-zero masks beside the general one. • 9f20bd0337 2023-05-31 Replaces the compiler-specific call with a number type that cannot be zero, so all compiler versions get it.

### hashbrown-031 — Turn a flag bit per byte into full byte patterns with one shift and one add
Lens: cpu-microopt · Source: hashbrown
Principle: To rewrite every byte of a word according to its top bit, isolate the flags, invert them and add the flags shifted down to the lowest bit. Choose the constants so that no byte can carry into the next.
Why it is faster: Four integer operations transform 8 bytes with no multiplication and no loop. Safety comes from a per-byte argument: 0x7F + 1 = 0x80 and 0xFF + 0 = 0xFF, so nothing crosses a byte border.
Applies elsewhere: Web / backend: ASCII case mapping and validation in request parsers use the same masked shift-and-add pattern. • Native / systems: Bulk state changes in mark bitmaps, dirty maps and free lists can run a word at a time. • Audio / DSP / graphics: Expanding packed one-bit gates to full byte masks for mixing is the same operation. • Embedded: Useful on cores where a 64-bit multiplication is slow or absent.
Watch out: Two versions in a row were wrong here. Test every allowed byte value in every lane, with mixed neighbours, against the plain loop. Measured for this catalogue on a Ryzen 9 7900X: over a whole array the compiler's vectorised byte loop was as fast in a native build and 1.5x faster in a baseline build.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: used a multiplication by 0xFF, which gave 0x00 instead of 0x80 for full slots. • 92b431fe3b 2018-11-27 First repair: replaces the multiplication with an add and a shift, but shifts the unmasked complement, so stray bits move between bytes. • 431e7ac876 2018-11-28 Second repair, one day later: masks the flags before shifting and writes out the no-carry argument.

### hashbrown-032 — Count down one budget instead of recomputing the load
Lens: cpu-microopt · Source: hashbrown
Principle: Keep the number of fresh slots that may still be used. Decrease it only when an insert consumes an empty slot, and compare it with zero. Live entries and dead markers are then covered by a single number.
Why it is faster: The insert path needs one compare with zero in place of an addition, a multiplication and a compare, and the load rule lives only where the table is sized. The decrement can use a bit of the old tag directly, so it has no branch.
Applies elsewhere: Web / backend: Rate limiters and quotas are cheaper as a remaining count than as used against limit. • Native / systems: Buffers with several kinds of use can keep "bytes left" and test one value. • Audio / DSP / graphics: Count samples left until the next event, not elapsed against total. • Embedded: Compare with zero is free after a subtraction on most cores.
Watch out: Every path that frees a slot must give the budget back exactly once. Assert the relation to a full recount in debug builds. Measured for this catalogue on a Ryzen 9 7900X: in a fill loop it gained little over recomputing the load, 0.94x to 1.11x.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: the growth_left field is set when the table is created, and an insert subtracts the "is empty" bit of the tag it replaces. • 93ba7fea2f 2020-10-06 Keeps the same arithmetic when the shared, type-free part of the table takes over the counters.

### hashbrown-033 — Compute the table size from the wanted capacity in closed form
Lens: cpu-microopt · Source: hashbrown
Principle: Pick a load limit that is a simple fraction, such as 7/8, and a power-of-two size. The size for a wanted capacity is then one multiplication, one small division and a round-up, and every index is a mask.
Why it is faster: A mask costs one cycle where a general modulo costs many. Dividing by the constant 7 compiles to a multiplication, and rounding up to a power of two is a leading-zero count. The rounding error of the division disappears in the round-up.
Applies elsewhere: Web / backend: Size a map once from the expected row count instead of letting it double from the start. • Native / systems: Hash joins and block caches can compute their size at plan time. • Audio / DSP / graphics: Delay lines rounded up to a power of two wrap with a mask. • Embedded: A mask avoids a software division on cores without a divider.
Watch out: Check that the multiplication cannot overflow. A mask uses only the low bits, so the hash must mix well there.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: 87.5% load above 8 slots, one free slot below, and power-of-two sizes used with a mask. • 0df19c9b72 2020-06-17 Starts at 4 slots, because a table with 2 slots can hold only one entry.

### hashbrown-034 — Give containers a loop of their own instead of only a next() step
Lens: compiler-build · Source: hashbrown
Principle: An iterator that is asked for one item at a time must save and restore its state for each. If the caller hands over the loop body, the container can run its natural nested loops around it.
Why it is faster: In the nested form, the group mask and pointers stay in registers and the inner loop has a single exit. Chained or flattened sources test which part they are in once per part, not once per item.
Applies elsewhere: Web / backend: Offer a callback or batch interface next to cursors in data-access layers. • Native / systems: Tree and page walkers are much simpler and faster as visitors than as resumable iterators. • Audio / DSP / graphics: Process blocks per voice inside the container instead of pulling samples through an iterator chain. • Embedded: A nested loop needs less saved state, so less stack and RAM.
Watch out: Early exit needs a separate convention. The gain relies on the body being inlined; an opaque callback per item can cost more than next(). Measured for this catalogue on a Ryzen 9 7900X: over a single table with an inlined step it was no faster, 0.78x to 1.10x; two chained tables gained up to 1.47x.
Seen in hashbrown: e45b08d2c9 2019-04-05 Bulk insertion consumes its source with for_each, because chained and flattened sources otherwise test their state on every item. • deaf7eb2f4 2023-11-06 Adds a specialised fold to the table iterators; the message reports 5-8% faster iteration. • 7af86aba43 2024-09-20 Extends fold to the iterators of the lower-level table type.

### hashbrown-036 — Keep element size a compile-time constant in small hot loops
Lens: compiler-build · Source: hashbrown
Principle: When you split generic code to save size, leave iteration and element access specialised. A size known to the compiler turns address arithmetic into shifts or built-in addressing modes.
Why it is faster: With the size as a run-time value, each step needs a multiplication, and the compiler can no longer combine the pointer update with the access. In a loop of a few instructions per element that is a large share.
Applies elsewhere: Web / backend: Specialise the row decoder per schema, but share the paging code. • Native / systems: Fixed-stride kernels beat a general stride parameter in copies and scans. • Audio / DSP / graphics: Compile the mixer for each channel count and keep the graph code common. • Embedded: Cores without a fast multiplier feel a run-time stride most.
Watch out: Measure each step of a size reduction separately, as this series did. Otherwise a regression in one step hides in the total. Measured for this catalogue on a Ryzen 9 7900X: for 16-byte elements in a group-mask scan it gained little over a run-time size, mostly 0.93x to 1.12x.
Seen in hashbrown: 933251a90e 2020-09-29 Splits the iterator into a shared part without the element type, to reduce generated code. • c83bf9d6a0 2020-10-02 "Restore performance of the RawIterRange": tries a different split, passing the element size as a value. • 8721c34a96 2020-10-05 "Revert the iteration to be generic again": puts the element pointer back into the typed part. • 93ba7fea2f 2020-10-06 Closes the series with a version that "does not regress performance": cold parts shared, iteration typed.

### hashbrown-037 — Build callbacks in one shared function so that generic code is compiled once
Lens: compiler-build · Source: hashbrown
Principle: In languages where every lambda has its own type, each call site that writes the same lambda creates a new copy of the generic function it calls. Make the lambda in one named helper and call that everywhere.
Why it is faster: Identical source text at five call sites produced five versions of the growth code per key and value type. With a helper there is one. That cuts compile time and code size, and changes nothing at run time.
Applies elsewhere: Web / backend: Mostly relevant to services in Rust or C++ with many container types and long builds. • Native / systems: C++ templates that take functors show the same growth with lambdas. • Audio / DSP / graphics: Plugin builds with many effect types shrink when callbacks share a type. • Embedded: Look for repeated copies of a function in the map file; they often come from this.
Watch out: A helper that captures more than the original lambda may keep a longer borrow or a larger object alive.
Seen in hashbrown: b7830cf7b0 2020-09-29 Its message explains that each closure caused "an entirely new reserve/resize function to be instantiated"; now there is one per key and value type. • 63832ed4e3 2020-09-29 Does the same for the key comparison in get, insert and remove.

### hashbrown-038 — Write thin wrappers in hot libraries as plain branches
Lens: compiler-build · Source: hashbrown
Principle: Small functional helpers and extra wrapper layers in heavily instantiated code all have to be generated and then optimised away again. Spell out the match or branch directly in such code.
Why it is faster: Each closure and helper adds intermediate code for every instantiation, which costs compile time. It also uses up inlining budget, so a hot path may lose an inlining step and run slower. Direct branches give the optimiser less to undo.
Applies elsewhere: Web / backend: In hot request paths of JIT languages, fewer tiny closures also mean fewer allocations. • Native / systems: Widely included headers and base libraries are where this pays. • Audio / DSP / graphics: Per-sample helper chains can exceed the inlining limit; flatten the inner one. • Embedded: Smaller debug builds may be the difference between fitting and not fitting.
Watch out: Do this only in code that is instantiated widely or proven hot. Elsewhere it is less readable for no gain.
Seen in hashbrown: e47bec1556 2020-08-07 Replaces small closures with explicit matches; several compiler benchmarks built up to 3.5% faster with it in the standard library. Each place gets a comment, so nobody tidies it back. • 9d23b422c8 2022-06-05 Rewrites the allocation helper in the same way to reduce intermediate code. • f1c039c1f6 2025-08-20 "Un-bloat get_inner functions to restore lookup performance": removes the shared helper and repeats its few lines in five lookup functions.

### hashbrown-039 — Choose inlining by measurement, and let users pick speed or build time
Lens: compiler-build · Source: hashbrown
Principle: Blanket inline hints make code fast to run and slow to compile. Remove them, add back those that profiles justify, and put the rest behind a build option.
Why it is faster: Tiny functions on the hot path must be inlined, because the call costs more than the work. For larger ones the hint copies code into every user, which costs build time and instruction cache. A switch lets big applications and small hot programs choose differently.
Applies elsewhere: Web / backend: Useful for shared libraries used by many services with different needs. • Native / systems: Offer a size-focused and a speed-focused build of a header library. • Audio / DSP / graphics: Force-inline per-sample functions, and leave set-up code to the compiler. • Embedded: Default to the small variant and enable hints per module.
Watch out: Microbenchmarks alone favour inlining. Also measure a large real program, its build time and its binary size.
Seen in hashbrown: 632990cf72 2018-10-31 "Inline ALL THE THINGS!": adds 91 hints, since hints change decisions for generic functions too. • 79c5b41e15 2019-04-15 Adds a hint to a one-line bit helper that had shown up by itself in a profile. • 6d20b6b866 2019-09-27 Removes nearly all of them (294 lines). The message reports up to 20% faster builds for map-heavy crates, regressions of 1-3% mostly on very short benchmarks, and mixed microbenchmarks. • 4e9e27dc9c 2019-10-08 Brings most of them back behind an optional feature. • 8b417e7498 2019-10-23 Turns that feature on by default and documents the trade-off. • f34830aa37 2021-02-23 Always inlines the scope-guard destructor, after its symbols appeared in a larger and slower production build.

### hashbrown-040 — Turn facts about the element type into named compile-time constants
Lens: compiler-build · Source: hashbrown · Also: Tokio
Principle: Size, alignment, "needs a destructor" and similar facts never change for a type. Define them as constants, so they are evaluated once by the compiler and not called as functions in every body.
Why it is faster: Branches on such a constant disappear at once, even in builds with little optimisation, and less intermediate code reaches the optimiser. In release builds the machine code is often the same, so the gain is mainly in build time and debug speed.
Applies elsewhere: Web / backend: Precompute per-schema facts once at start-up instead of reflecting on each call. • Native / systems: Use constexpr traits in C++ templates and test them with compile-time branches. • Audio / DSP / graphics: Derive filter lengths and block sizes from constants, so loops unroll. • Embedded: Constants live in flash or vanish, and debug builds stay usable.
Watch out: Do not expect faster release code by default. Check whether the compiler had already folded the expression. If both arms of a test on such a constant start large generic code, use a form that the compiler decides before it generates code (an associated constant, a compile-time if), so that the other arm is never generated.
Seen in hashbrown: dc0b0def36 2020-04-05 Builds the repeated-byte word from a constant-size array instead of a chain of shifts, which the compiler folds. • 4e39290492 2022-10-11 Makes the table layout and the "needs drop" fact constants of the table type. • 3831650e31 2022-10-11 Does the same for the zero-size test. • f3fa26650b 2022-10-11 Does the same for the hash width. • Also seen in Tokio (tokio-061): 84c4a6d89f 2021-08-12 Background: `spawn` began boxing futures larger than 2048 bytes in debug builds to protect the stack, and da17c61464 2024-07-18 extended that to `block_on`, `spawn_local` and the builders (`BOX_FUTURE_THRESHOLD`). • decfd11566 2026-09-10 Introduced `struct AutoBox<T>` with `const SHOULD_BOX: bool = size_of::<T>() > BOX_FUTURE_THRESHOLD`, used across `Handle::spawn`/`block_on`, `Runtime`, `LocalRuntime`, `task::Builder` and the blocking spawner. The commit message says this halves generated task-harness code per spawned future type.

### hashbrown-041 — Depend on the smallest package that has the interface you need
Lens: compiler-build · Source: hashbrown · Also: BLAKE3
Principle: Large libraries are often split into a core with the interfaces and extras such as code generators. If you only implement the interfaces, depend on the core.
Why it is faster: Dependencies form a chain in the build. A heavy node near the start delays everything behind it, and every user of your package waits for it. The core compiles faster and lets dependent packages start sooner.
Applies elsewhere: Web / backend: Import the types-only or core package in shared libraries, and let the application choose the full one. • Native / systems: Include forward declarations or interface headers instead of umbrella headers. • Audio / DSP / graphics: Plugin projects can link the processing module without the user-interface module. • Embedded: Small dependencies also keep the image and the audit list small.
Watch out: The core package may need a newer minimum version. Check that public types stay the same for users. List the triggers of a build script exactly, or every environment change rebuilds the library and all its dependents.
Seen in hashbrown: e5a03d595f 2025-09-14 Switches the optional serialisation support to the core package, since no macros are used, "to speed up users' compile times". • Also seen in BLAKE3 (blake3-022): 648a060 2024-06-18 Switched from the full Rayon crate to its core crate for a faster build. • 84a4ec3 2024-07-08 Implemented the memory-clearing trait by hand, which removes the need for procedural macros. • eaf7eb9 2024-07-11 Turned off rebuilds on environment changes; a comment explains that editors, terminals and commit hooks with different settings had caused all downstream crates to be rebuilt.

### hashbrown-044 — Use the wide compare result as the mask instead of packing it
Lens: simd · Source: hashbrown
Principle: Not every vector unit can turn a compare into one bit per lane cheaply. Move the 64-bit result to an integer register as it is, and treat it as a mask with eight bits per lane.
Why it is faster: It saves the packing sequence, which needs several instructions on such machines. A bit scan gives the bit position, and a shift by three gives the lane. For iteration, keep one bit per lane, so that clearing the lowest set bit moves to the next lane.
Applies elsewhere: Web / backend: Relevant for WebAssembly and mobile builds of native parsers. • Native / systems: Ports of byte scanners from SSE2 to NEON should drop the emulated mask extraction. • Audio / DSP / graphics: Lane-activity masks from comparisons can be used unpacked. • Embedded: Small vector units often have no mask extraction at all.
Watch out: Code that counts bits or shifts by lane must know the stride. Put it in one mask type and test each width.
Seen in hashbrown: 7aa66f02f0 2018-10-30 Shows the other side: a mask type wider than the lanes gives wrong leading-zero counts. • 18ef2d7e13 2023-05-06 The NEON version works on 8 lanes and moves the compare result directly to an integer; the shared mask type gets a stride and a separate mask for iteration.

### hashbrown-047 — Put two arrays in one block and grow them in opposite directions from one pointer
Lens: memory-layout · Source: hashbrown
Principle: Place the element array directly before the metadata array and keep a pointer to the border. Metadata is read at positive offsets and elements at negative ones, so one pointer serves both.
Why it is faster: The object loses a field, which makes it smaller to store, move and pass. A lookup needs one base register and one pointer load instead of two. There is one allocation and one free, and the padding goes to the front, where it does not affect addressing.
Applies elsewhere: Web / backend: Binary message formats can place a fixed index and a variable payload on both sides of one offset. • Native / systems: Slotted database pages grow the slot directory and the tuples towards each other in this way. • Audio / DSP / graphics: A voice block can hold its header at the pointer and the sample history behind it. • Embedded: One pointer saves RAM per object and a register per access.
Watch out: Bulk operations on the elements need their lowest address, which has to be computed. Alignment must hold at the border for both arrays. Measured for this catalogue on a Ryzen 9 7900X: lookups tied with two separate pointers in most cases, 0.90x to 1.15x, for one large table and for many small ones.
Seen in hashbrown: cdca6fba5e 2020-05-17 "Reduce size_of<HashMap>": removes the data pointer and reads the elements at negative offsets from the tags. • 8002c2c75d 2020-05-20 Drops the needless padding at the end of the block. • 46328d84ad 2020-05-22 Lets the internal element pointer mark the end of an element, so the arithmetic stays inside the block and needs no wrapping.

### hashbrown-048 — Keep in a handle only what later steps cannot get back cheaply
Lens: memory-layout · Source: hashbrown
Principle: A handle returned by a search often carries the inputs of the search. Store the small derived value that the next step really uses, or nothing if it can be read from the structure.
Why it is faster: A full hash widens every handle by eight bytes. For filling an already chosen slot, only the one-byte tag is needed, and an occupied slot has it in the table. Smaller handles are returned in registers more often, and unions of the two cases shrink.
Applies elsewhere: Web / backend: Cursor and pagination tokens can carry a position and leave out the query text. • Native / systems: Allocator or file handles need not repeat facts stored in the object header. • Audio / DSP / graphics: Voice handles can be an index and a generation number. • Embedded: Handles that fit in one or two registers avoid stack traffic.
Watch out: If the handle may outlive a growth, the full hash is needed to find the place again. Room must be reserved before such a handle is made. Measured for this catalogue on a Ryzen 9 7900X: shrinking the entry handle from 32 to 24 bytes gained little in insert-or-count loops, 1.01x to 1.09x.
Seen in hashbrown: 42d9377a3f 2025-10-23 Table entries hold a tag instead of the 64-bit hash, and occupied entries hold neither. The message adds that the union of both should then be as small as the vacant one.

### hashbrown-050 — Raise the smallest size until the elements fill the alignment padding
Lens: allocation · Source: hashbrown
Principle: When small allocations must be padded to an alignment, work out what the smallest sizes really cost. If the padding is larger than the payload, start with more elements, because they are nearly free.
Why it is faster: For one-byte elements with 16-byte aligned metadata, a table for 3 entries needs almost as many bytes as one for 14. The larger start removes several reallocations and rehashes while the set grows, for a few more bytes.
Applies elsewhere: Web / backend: Small arrays and strings: round the first capacity up to what the allocator hands out. • Native / systems: Slab and arena clients can choose the first size from the size classes of the allocator. • Audio / DSP / graphics: Allocate parameter or event lists in whole cache lines from the start. • Embedded: With a block allocator, use the whole block instead of a fraction.
Watch out: If a program holds millions of tiny sets, even a few extra bytes each count. Measure the total, not one instance. Measured for this catalogue on a Ryzen 9 7900X: for sets that stay at one to three one-byte elements it ran at 0.83x to 1.05x of the smaller start; seven or more gained.
Seen in hashbrown: 0df19c9b72 2020-06-17 Never creates the two-slot table, which holds a single entry. • b6ae4b7aca 2025-04-11 A table in the source shows 36 bytes for capacity 3 (12.0 bytes per item) against 48 bytes for capacity 14 (3.4 per item), for one-byte items with 16-byte groups. Items of 1 byte now start at 16 slots, items of 2 or 3 bytes at 8.

### hashbrown-052 — Refill an existing copy instead of building a new one
Lens: allocation · Source: hashbrown · Also: Rayon
Principle: Offer an assign operation beside clone. If the destination already has storage of the right size, clear its elements and reuse it. If not, replace the storage only.
Why it is faster: It saves an allocation and a release per copy, and the pages are already mapped and probably cached. The benefit is greatest for a snapshot that is refreshed again and again from a source of stable size.
Applies elsewhere: Web / backend: Refresh per-worker configuration or routing snapshots into the same object. • Native / systems: Double-buffered state in simulations and compilers can be assigned back and forth. • Audio / DSP / graphics: Copy state into a prepared buffer, so the audio thread never allocates. • Embedded: The normal way to work with static memory.
Watch out: If copying an element fails half-way, the destination must be left valid. Wrapper types often forget to forward the operation, which silently brings back the slow path.
Seen in hashbrown: e189d7060b 2020-03-16 Implements clone_from for the map so that the storage is reused when the slot counts agree. • 5d9e72aa6a 2020-04-25 Removes a further variant that reinserted into larger existing storage: the specialisation it relied on was unsound. • a458d9fce1 2025-11-29 Forwards clone_from for the lower-level table type, which until then had used the default clone and assign. • Also seen in Rayon (rayon-043): b45d887 2024-02-12 Changed the quicksort benchmark from assigning a clone to clone_from. • 0b8aa98 2024-02-13 Made the same change in the merge sort benchmark.

### hashbrown-056 — Hand out several mutable entries at once after one overlap check
Lens: concurrency · Source: hashbrown
Principle: When code needs to change several entries together, look them all up first, check that they are distinct, and return all references. The caller needs no copying out and writing back.
Why it is faster: Each key is hashed and probed once instead of twice or more. For a small, fixed number of keys, comparing all pairs of addresses is a few integer compares. If the caller guarantees distinct keys, even that can be skipped.
Applies elsewhere: Web / backend: Transfers between two in-memory accounts or counters without a double lookup. • Native / systems: Graph algorithms that update both ends of an edge. • Audio / DSP / graphics: Cross-fading or linking two voices held in one map. • Embedded: Avoids temporary copies on a small stack.
Watch out: The pairwise check grows with the square of the number of keys; use a sort or a mark for long lists. The references are valid only until the next growth.
Seen in hashbrown: afce0976eb 2021-02-15 First version of mutable access to several keys, with a check that no entry appears twice. • c9c361a529 2021-09-01 Reworks it: compares each entry address with the earlier ones, and adds an unchecked variant. • a2b8f184fa 2023-09-22 Offers the same for the lower-level table with hashes supplied by the caller.

### hashbrown-057 — Choose the word size by what the machine computes natively, not by pointer width
Lens: platform · Source: hashbrown
Principle: Word-parallel code should use the widest integer the target handles in single instructions. Pointer width is a poor guide, because several platforms have 32-bit pointers and 64-bit registers.
Why it is faster: With a 64-bit word a group holds 8 bytes instead of 4, so probes and scans need half as many steps. On a true 32-bit machine the wider word would be emulated with register pairs and carries, which costs more than it saves.
Applies elsewhere: Web / backend: Bit sets, checksums and parsers compiled to WebAssembly should use 64-bit words. • Native / systems: Check bitmap and copy loops that derive their word size from size_t. • Audio / DSP / graphics: Bit-packed gate and event masks gain the same factor of two. • Embedded: On 32-bit cores keep 32-bit words; do not copy 64-bit tricks blindly.
Watch out: Alignment and serialised formats must not depend on the chosen word. Test both widths in continuous integration.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: already makes this exception for 32-bit pointer modes of x86-64 and AArch64. • 9c3ab23b1c 2021-05-27 WebAssembly has 32-bit pointers but native 64-bit integers, so its groups become 64 bits wide.

### hashbrown-058 — Convert byte order at the last step where it matters
Lens: platform · Source: hashbrown
Principle: Operations that treat all bytes alike give the same result in any byte order. Do them on the word as loaded, and swap only when positions are read from it, or fold the swap into the bit scan.
Why it is faster: A swap is needed only when a mask is made, not on each load and store. On cores that find the lowest bit by reversing bits and then counting leading zeros, a byte swap followed by the count gives the same byte index in one step fewer.
Applies elsewhere: Web / backend: Mostly relevant to portable parsers in native add-ons. • Native / systems: Protocol code can compare fields with pre-swapped constants instead of swapping each input. • Audio / DSP / graphics: Apply gain or masks to raw samples first and convert once at the output. • Embedded: Saves instructions on cores without a trailing-zero instruction.
Watch out: Subtractions and additions with carries between bytes are not order-neutral. A match that can carry into a neighbour needs extra care on big-endian machines.
Seen in hashbrown: 2e2e827538 2018-10-29 First import: words stay in native order and are converted only when a mask is created. ARM finds the lowest byte by a swap and a leading-zero count. • 9f20bd0337 2023-05-31 Keeps the ARM swap when moving to the non-zero scan, as swapping cannot make a value zero. • f770c59330 2023-10-18 Switches the new NEON version off on big-endian targets, because the vector intrinsics of the standard library were wrong there.

### hashbrown-059 — Benchmark at sizes just below the thresholds, with constant-size churn
Lens: observability · Source: hashbrown
Principle: Structures with load limits behave differently just before a limit than just after it. Pick benchmark sizes on both sides, include misses, and keep the size constant while inserting and removing.
Why it is faster: A round number such as 1000 may lie far from any threshold and hide the bad case. Growing-only tests never create deleted markers. Constant-size churn shows how often the structure cleans itself, and its cost per operation.
Applies elsewhere: Web / backend: Load-test caches at full capacity with evictions, not while they fill up. • Native / systems: Test allocators, B-trees and log-structured stores in the steady state after long churn. • Audio / DSP / graphics: Measure the worst block with voices starting and stopping, not the average. • Embedded: Worst-case time at a nearly full table is the figure a deadline needs.
Watch out: Report the size with the result. A gain measured at a threshold does not hold for typical sizes.
Seen in hashbrown: 594a2a766f 2019-05-31 Runs the suite for several key distributions. • 8783490447 2019-06-03 Changes the insert and erase benchmark to keep the table size constant, to create many deleted markers and periodic rehashing. • afc20d7cdc 2019-06-03 Reports its gain at a size of 895 entries, one below the limit of a 1024-slot table. • 4b21bc6ede 2021-01-27 Adds a benchmark for the in-place rehash alone. • e1b6030fb7 2025-08-18 Adds hit and miss lookups at a series of load factors.
