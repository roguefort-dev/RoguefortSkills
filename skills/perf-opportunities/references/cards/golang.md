# Go — technique cards (28)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### golang-NNN " golang.md

### golang-001 — Summarise each part of a bitmap by its first, longest and last free run
Lens: algorithms · Source: Go
Principle: To find a run of free units in a very large map, store three numbers per chunk: free units at the start, the longest free run inside, and free units at the end. Neighbouring summaries can be merged with a few additions, so they form a tree over the whole range.
Why it is faster: Most chunks are rejected by comparing one number, and runs that cross a border are found because end and start of neighbours are known. Without the summary every bit has to be scanned. An update costs one recomputed summary per level.
Applies elsewhere: Web / backend: Free time slots in a calendar or free seats in a row can be summarised per day or block in the same way. • Native / systems: Disk block allocators and address space managers find a contiguous range without walking the bitmap. • Data / databases: Segment trees for "longest run" queries use exactly this merge.
Watch out: Every change to the bitmap must refresh the summary of its chunk before others rely on it. The snippet merges the summaries of one level in a row; a tree of levels makes the search logarithmic. Measured for this catalogue on a Ryzen 9 7900X: slower than whole words (golang-002) in a small, half-used map: 0.41-0.42 and 0.46-0.48 times their speed for tree and single level; the tree wins on 4 million units
Seen in Go: 39e8cb0faa 2019-08-14 Adds the core of a new page allocator that is built on bitmaps; the message says that it is not yet connected to the runtime at this step. • cec01395c5 2019-09-25 Adds the summaries: three integers packed into one 64-bit word for each group of pages.

### golang-002 — Find the longest run of set bits in a word by shifting it onto itself
Lens: algorithms · Source: Go
Principle: `x & (x >> 1)` keeps a bit only where two set bits follow each other, so every run becomes one shorter. The number of steps until the word is zero is the length of the longest run. If a run of `m` is already known from other words, shrink all runs by `m` first and skip the word if nothing is left.
Why it is faster: The loop runs once per bit of the longest run instead of once per bit of the word, works on all runs at the same time and has no lookups. With a known best value most words are finished after a few operations.
Applies elsewhere: Web / backend: Finding the longest free stretch in an availability mask needs only a handful of word operations. • Native / systems: Allocators and schedulers can test for `n` adjacent free units with a few shifts instead of a scan. • Embedded: Runs in sampled digital lines, such as the longest pulse in a 32-bit capture, come out without a bit loop.
Watch out: Runs that cross word borders need the carried part, and a word with all bits set needs its own case. The helper `drop` shortens by one bit per step for clarity; doubling the shift reaches the same state in fewer steps. The snippet works on set bits, while the commit looks for clear bits. Measured for this catalogue on a Ryzen 9 7900X: slower than a walk run by run when runs and gaps are long: 0.45-0.60x its speed, and mimalloc-032 is faster there too
Seen in Go: 4e5ed83e8d 2020-07-03 Replaces a table lookup per byte with whole-word steps to find the longest free run in the page bitmap. The benchmark rows in the message improve by between 58.47% and 94.75%, depending on the bit pattern.

### golang-005 — Queue waiters under one entry per object they wait for
Lens: algorithms · Source: Go
Principle: A shared wait list for many locks or keys must find the next waiter of one certain key. Keep one entry per distinct key in the list, and hang all further waiters of that key on a second list at this entry.
Why it is faster: With one flat list, every wake-up walks over the waiters of all other keys, so two busy keys with `n` waiters each cost quadratic time. With two levels the walk is over distinct keys, and adding or taking a waiter at its entry takes constant time.
Applies elsewhere: Web / backend: Requests that wait for the same cache key belong to one entry with a list of callbacks. • Native / systems: Futex-like tables and condition variables share buckets, so the second level matters under load. • Data / databases: Lock managers group requests per row or page in this way.
Watch out: With many distinct keys in one bucket the first level is slow again and needs a tree or more buckets. The waiting order per key is kept, but an order across keys no longer exists. Measured for this catalogue on a Ryzen 9 7900X: with waiters spread over many locks only 0.65-0.96x as fast as a plain table by address (onetbb-025); a hash table wins with 20,000 locks
Seen in Go: 45c6f59e1f 2017-02-10 Changes the hashed wait lists for semaphores so that each address appears once and further goroutines for this address hang on that entry; with two contended locks in the same list, its length drops from O(n) to 2.

### golang-018 — Multiply large numbers by three products of half the size
Lens: algorithms · Source: Go
Principle: Split both numbers into an upper and a lower half. Instead of four products of halves, compute high times high, low times low, and the product of the two sums, from which the mixed part follows by subtraction. Use this recursively and change to the simple method under a measured size.
Why it is faster: Three products instead of four at every level reduce the growth from the square to about the power of 1.58. The extra additions grow only linearly, which is why the simple method wins for short numbers.
Applies elsewhere: Audio / DSP / graphics: Polynomial products and short convolutions can be split in the same way. • Native / systems: Big number, polynomial and matrix code (with seven instead of eight products). • Data / databases: Arithmetic on decimals with thousands of digits.
Watch out: The limit depends on the processor and must be measured again after changes to the simple method. The sums of halves need one more digit or a carry; the snippet keeps unresolved values instead. Measured for this catalogue on a Ryzen 9 7900X: below 32 words only 0.82-0.99x, and 1.00-1.06x for 1000 by 37 words; stop halving at 16 words and require similar lengths
Seen in Go: b2183701c0 2010-04-27 Adds this method for large integers from 30 words on, a limit found by measurement; the message gives about 35% for a mixed benchmark. • 1dc20e9124 2018-05-11 Adds a version for squares, where all three partial products are squares again; 1,000 words go from 245 to 207 µs. • d037ed62bc 2025-01-17 Allows parts of odd length instead of rounding down to a suitable size and repairing the rest; 1,000 words go from 230.4 to 220.2 µs.

### golang-019 — Convert long numbers by splitting them in the middle
Lens: algorithms · Source: Go
Principle: To print a very long number in decimal, do not peel off a few digits at a time. Divide by a power of ten with about half the digits, and convert quotient and remainder separately. Prepare the powers by repeated squaring.
Why it is faster: Peeling off digits passes over the whole number for each group, so the work grows with the square of the length. Halving turns it into a few large divisions, which profit from fast multiplication.
Applies elsewhere: Native / systems: Reading long numbers works in reverse with the same powers. • Data / databases: Hashing or merging long sequences in a balanced tree instead of one after the other. • Web / backend: Printing results of exact arithmetic with thousands of digits.
Watch out: Under a measured size the simple way is faster, so stop splitting there. Inner parts must keep their leading zeros. Measured for this catalogue on a Ryzen 9 7900X: no gain up to 32 words over 19 digits per pass (0.92-1.07x its speed); the ready powers also cost time
Seen in Go: 4c113ffe16 2011-11-27 Splits the conversion to text recursively with a table of squared powers; the message reports a factor of 30 as common for large numbers. • 194ae3236d 2019-04-14 Adds a recursive division that works with blocks and uses fast multiplication; 2,000,000 by 1,000,000 bits go from 311 to 54 ms, and printing large numbers improves with it. Sizes from 200 to 2,000 lose 5.27% to 8.82%.

### golang-020 — Run several steps on the leading digits and apply them together
Lens: algorithms · Source: Go
Principle: An algorithm on very long numbers, such as the greatest common divisor, needs only their first digits to know its next steps. Simulate the steps with machine words, collect them in a small matrix, and apply it to the long numbers in one pass.
Why it is faster: Each step on the long numbers is a pass over all their words. If a machine word determines many steps, one pass with a few multiplications replaces them all. When the leading digits are not enough to decide, one ordinary step is made.
Applies elsewhere: Native / systems: Exact fractions and cryptographic key generation. • Data / databases: Collect small transformations of long rows in one matrix and apply them in a single pass. • Audio / DSP / graphics: Several short filter steps can be merged into one block operation in the same way.
Watch out: The simulation must stop as soon as the unknown lower digits could change a quotient. The snippet leaves out this function, whose stopping rule comes from the literature.
Seen in Go: 1643d4f33a 2017-08-09 Uses Lehmer's method for the greatest common divisor; for two numbers of 1,000 bits it goes from 120 to 29 µs. The variant that also returns the factors did not use it yet and stays the same.

### golang-023 — Merge sorted runs in place by rotating blocks
Lens: algorithms · Source: Go
Principle: To merge two neighbouring sorted runs without a second array, find by binary search which parts of both runs must change places. Exchange them by rotating the block between them, and treat both sides recursively.
Why it is faster: The method keeps equal elements in order and needs only a logarithmic amount of stack. The number of comparisons is about as small as with an extra array, but there are more moves. It is the choice where memory is scarce or the elements can only be swapped.
Applies elsewhere: Embedded: Sorting records in RAM that is nearly full. • Native / systems: Merging adjacent sorted regions of a memory-mapped file. • Data / databases: Merge a small sorted delta into a large sorted segment.
Watch out: With enough memory, a merge through an extra array is faster. The snippet is a simplified variant that uses one pivot per call. Measured for this catalogue on a Ryzen 9 7900X: only 0.12-0.49x as fast as merging with a buffer for runs of equal length; a buffer of 64 items gave 0.37-0.98x
Seen in Go: 1135ef153f 2013-07-01 Adds stable sorting with this kind of merge. Memory grows only logarithmically; for a million integers it takes about 5 times as long as the unstable sort. • 6ca324f283 2019-04-26 Saves working memory in another way: the new construction of a suffix array uses the space of its result for intermediate data, which halves the memory, and gets 3 to 10 times as fast.

### golang-024 — Split groups by sorting on a key instead of comparing with one member
Lens: algorithms · Source: Go
Principle: To refine a group into classes of equal members, compute a key for each member, such as the classes of its inputs, sort the group by the key, and cut where the key changes.
Why it is faster: Comparing all with one chosen member separates only that member's class in each pass. If all are different, the passes add up to the square of the size. Sorting finds all classes in one go.
Applies elsewhere: Data / databases: Grouping by sorting is the standard method when hash tables do not fit. • Native / systems: Minimising automata and finding duplicate files by size, then by hash. • Web / backend: Group list items by a computed key in one pass.
Watch out: The order of the classes differs. If keys are cheap to hash, a hash table does the same in linear time. Measured for this catalogue on a Ryzen 9 7900X: a hash table from key to class was faster with 500 classes (0.58-0.67x its speed); reading each key inside the comparison gave only 0.32-0.71x of this form
Seen in Go: 30088ac9a3 2016-10-04 Changes the search for equal computations in the compiler to sorting by the classes of the arguments. Two problem cases go from 8 to 3 s and from 282 to 20 s; the message adds that an earlier commit had made the second one slower. • 3ea7cfabbb 2016-04-13 Sorts the members of each group so that the dominating one comes first, instead of searching for it in every round; a problem case goes from 86 to 52 s. • 77d374940e 2016-04-14 Uses this order to stop at the first member that cannot match any more, and marks removed members instead of shifting the rest; 52.6 to 22.0 s.

### golang-037 — Select the hot places by their cumulative share of the total
Lens: algorithms · Source: Go
Principle: To decide which places deserve special effort, sort them by weight and take the heaviest ones until together they cover, for example, 95% of the total. Do not use a fixed minimum share for each place.
Why it is faster: With a fixed minimum, a flat profile yields no place at all, although many medium ones together make up the time. The cumulative rule adapts to the form of the distribution and spends the budget where most of the work is covered.
Applies elsewhere: Web / backend: Decide which parts of an application belong into the first download. • Embedded: Choose the functions for the fast memory. • Data / databases: Choose values that get their own histogram entry.
Watch out: The two rules select different places, so results change. In a very flat profile nearly everything becomes hot, which needs an upper limit for the total cost. Measured for this catalogue on a Ryzen 9 7900X: flat profiles made 90-179,823 places hot, about 90% of all; an upper limit of 2,000 is needed there
Seen in Go: b07e845e76 2022-11-01 Replaces a threshold for each call by this rule when a profile decides which calls are inlined with a larger budget, with 95% as the default; the message expects it to suit a wider range of profiles and gives no measurement.

### golang-038 — Exclude most candidates with coarse bounds before computing exactly
Lens: algorithms · Source: Go
Principle: To find a minimum over a long series, first compute a lower bound for each larger section. Examine the sections in the order of their bounds, and stop as soon as the next bound is not smaller than the best exact value.
Why it is faster: A bound costs little because it uses a summary of the section that is made once. Often a few sections suffice, and the result is still exact. For short series the preparation costs more than it saves.
Applies elsewhere: Web / backend: Search the nearest element through bounding boxes first. • Audio / DSP / graphics: Find the loudest place with the peak values of the overview. • Data / databases: Minimum and maximum per block, to skip blocks in a query.
Watch out: The bound must never be higher than the true minimum of the section, also for windows that extend into the next one. If many sections have almost the same bound, nearly all are examined. The snippet uses a simpler bound than the cited change. Measured for this catalogue on a Ryzen 9 7900X: random values: only 0.37-0.68x of a sliding sum; checking bounds in their given order, without heap or sorting, was 0.72-7.61x as fast on quiet data
Seen in Go: 52ee654b25 2017-08-08 Divides a curve of processor use into 1,000 sections with their minimum, and takes the sections in the order of their bounds from a heap when it searches the worst time window. The message calls it slower for small records and clearly faster for large ones with 150,000 changes or more.

### golang-054 — Save the state after a common prefix and continue from there
Lens: caching · Source: Go
Principle: If many inputs begin with the same block, such as a padded key, process this block once and store the inner state. Each further run starts from a copy of the state.
Why it is faster: A hash function works through its input in blocks, so the state after the first block is all that later blocks need. For short messages, the fixed first blocks are half of the work or more.
Applies elsewhere: Web / backend: Precompile the fixed head of a template or a prompt and append only what changes. • Native / systems: Parsers can save their state after common headers, and test programs after start-up. • Audio / DSP / graphics: Render the common part of several versions once and continue each from a copy.
Watch out: The saved state is as secret as the key. It must be copied, not shared, and it is only valid for exactly this prefix. Measured for this catalogue on a Ryzen 9 7900X: no gain with a new key for each message (0.98-1.01x) and 1.03-1.04x for messages of 4 KB
Seen in Go: 97240d546c 2016-08-16 Stores the state of the inner and the outer hash after the key block and restores it for the next message, which saves two block computations each time; with 32-byte messages, repeated use gets 27.67% to 38.87% faster. Rows that create a new object for each message change by -1.07% to +1.97%. • c2e76efa44 2026-09-27 Encodes a curve point once and uses the result at both places of a signature, where it had been encoded twice; signing goes from 19.55 to 16.33 µs on an M1 Max.

### golang-062 — Trim a cache when it has grown and remove entries that were never reused
Lens: caching · Source: Go
Principle: Start the clean-up of a disk cache when its size has grown by a share of the size after the last clean-up, and not only by the clock. Remove entries first that were used only shortly after their creation, and keep those that were used again later.
Why it is faster: The effort follows the amount of new data: a burst is answered quickly, and a pause costs nothing. Many entries are never needed again after their first minutes, so one mark for later use separates them from the valuable ones.
Applies elsewhere: Web / backend: Caches of a browser application with a limited quota. • Native / systems: Compiled shaders and thumbnails on disk. • Data / databases: Local copies of remote blocks.
Watch out: The estimate of the size drifts if other programs write into the same directory. Set a minimum time between two clean-ups. The two methods keep different entries; the snippet leaves out the daily clean-up that the cited change keeps beside the new one. Measured for this catalogue on a Ryzen 9 7900X: at equal average size, oldest use first made fewer things again without large bursts: 0-127 against 7,770-10,215 MB
Seen in Go: 654fc41762 2026-11-22 Adds this method to the build cache, as an experiment at first. Nothing used in the last 60 minutes is deleted, the first clean-up by size comes at 5 GiB, and the next target is 1.5 times the remaining size, or 1.25 times if more than 20 GiB remain. The clean-up after 24 hours stays.

### golang-064 — Give each place in the code its own small cache for type decisions
Lens: caching · Source: Go · Also: V8
Principle: If a place in the program must find out by search how a type is handled, let this place remember the results in a small table of its own. Add only a sample of the results, and more rarely as the table grows.
Why it is faster: One place usually sees few types, so its table stays tiny and nearly always hits. Because the table is replaced as a whole, readers need no lock. The sampling avoids work and memory for places that run only a few times.
Applies elsewhere: Web / backend: Remember the handler for a kind of event at the component. • Native / systems: Pipeline states for each place that draws. • Data / databases: Conversion functions for each column of a query.
Watch out: The decision must stay the same for a type as long as the program runs. A place that sees very many types gains little; limit its table. Types that occur rarely always take the slow way. Measured for this catalogue on a Ryzen 9 7900X: slower than an array indexed by a type number (entt-010): 0.03-0.90x its speed; many types per place gain nothing (0.93-1.00x) unless 1 of 16 misses is noted
Seen in Go: 39263f34a3 2023-09-06 Gives each selection over interface types its own hash table, which about one in 1,000 misses extends, and larger tables more rarely; the benchmarks take 2.5 instead of 25.8 ns for one type and 11.2 instead of 37.5 ns for changing types. • Also seen in V8 (v8-064): 0bfabaf174 2017-03-07 The common cases of this look-up moved into the interpreter's own code for reading a field, without a call and, where one of the first two saved shapes fits, without setting up a stack frame. Local runs showed up to 6% on SunSpider with the new compiler pipeline of that time switched on.

### golang-072 — Find the range that contains an address through a table of buckets
Lens: lookup-tables · Source: Go
Principle: For many ranges sorted by start, divide the address space into equal pieces and store for each piece the first range that touches it. A look-up reads the entry and then goes on by a few ranges at most.
Why it is faster: A binary search over thousands of ranges causes about a cache miss per step. The table needs one access plus a short walk. Two levels with small differences in the second one keep the table compact.
Applies elsewhere: Native / systems: Find the module or symbol for an address in a profiler. • Audio / DSP / graphics: Find the segment of a tempo or volume curve for a time. • Data / databases: Sparse index over sorted blocks.
Watch out: Many tiny ranges in one bucket make the walk long; the cited change therefore gives each function at least 16 bytes. If the ranges change while the program runs, the table must be updated. Measured for this catalogue on a Ryzen 9 7900X: needs 157,968-3,183,464 bytes for 20,000 to 400,000 ranges, a fixed tree over pages (jemalloc-005) 10,240-199,680, but that one is slower
Seen in Go: 63116de558 2014-12-27 Replaces the binary search for the function that contains a code address by a table with two levels, made by the linker: one entry for 4,096 bytes and 16 small differences for 256 bytes each. The look-up itself is about 2.5 times as fast, and copying stacks takes 13.35% less time. The table adds about 0.5% of the size of the code.

### golang-080 — Stop a carry loop as soon as nothing is carried
Lens: branching-fast-paths · Source: Go
Principle: Adding a small value to a long number changes the first word and rarely more. Leave the loop when the carry is zero. If source and target are different arrays, copy the rest as a block; if they are the same, nothing is left to do.
Why it is faster: With random contents, the carry ends after the first word nearly always, so an addition in place takes constant time. The block copy is faster than a loop that adds zero to each word.
Applies elsewhere: Native / systems: Counters with many bytes, such as the block counter of a cipher. • Web / backend: Version vectors and sort keys that are incremented as text. • Data / databases: Updating a prefix sum or a tree upwards can stop when nothing changes any more.
Watch out: The time now depends on the data, which must not happen with secret numbers. In the worst case, a chain of all ones, the additional test makes it slower. Measured for this catalogue on a Ryzen 9 7900X: 0.41-0.50x if the carry runs through 32 words or more, and 0.39-0.56x for one word into another array
Seen in Go: a11643df8f 2025-04-07 Replaces several assembly versions by one in the high-level language that stops when the carry ends and copies the rest. The message says that an addition in place takes constant instead of linear time, and accepts a loss for the rare case where the carry runs through the whole number.

### golang-108 — Keep residues in a scaled form so that reductions need no division
Lens: cpu-microopt · Source: Go
Principle: For long chains of multiplications modulo an odd number `m`, multiply all values once by a power of two `R`. The product of two such values is reduced by adding a multiple of `m` that makes the low part zero and then shifting, which divides by `R`.
Why it is faster: The shift replaces a division by `m` in every step. The conversion into the scaled form and back costs a few operations, which vanish in an exponentiation with hundreds or thousands of steps.
Applies elsewhere: Native / systems: Prime tests, hash functions over a prime and number-theoretic transforms. • Data / databases: Polynomial hashes modulo a prime over long strings. • Embedded: Signature checks on cores without a divider.
Watch out: The modulus must be odd. The final subtraction depends on the data, so secret values need a version without branches. The table for reading several bits must not leak which entry is used either. Measured for this catalogue on a Ryzen 9 7900X: for a single product from 16 words on only 0.57-0.91x, because the change of form costs a division; in powers the gain falls to 1.09-1.22x at 64 words
Seen in Go: 9279684908 2015-04-22 Adds this multiplication to the modular exponentiation of large numbers; decrypting with a 2,048-bit RSA key goes from 6.70 to 3.07 ms. • 73f11171b4 2012-10-17 Earlier reduces the number of products by reading 4 bits of the exponent at a time, with a table of 16 powers; the same benchmark goes from 17.1 to 11.2 ms.

### golang-109 — Divide a long number once by the product of several small divisors
Lens: cpu-microopt · Source: Go
Principle: To test a long number for small factors, multiply three primes to a divisor that still fits into one word. Compute the remainder of the long number once, and test this small remainder with each of the primes.
Why it is faster: The pass over the long number is the expensive part, and three primes share it. The tests on the remainder are operations on single words. Candidates with a small factor are dropped before the costly prime test.
Applies elsewhere: Native / systems: Checks of long inputs against several moduli, such as check digits or shards. • Data / databases: Compute one wide hash of a value and derive several bucket numbers from it. • Embedded: One pass over a message can deliver several small checksums.
Watch out: The gain falls with each further prime, since larger primes divide fewer numbers; choose the count by measurement. Results of the test on secret candidates are only harmless if the rejected ones are thrown away.
Seen in Go: 19d0b3e81f 2025-01-03 Replaces a computation with the product of all test primes by such divisions with 255 primes; generating a 2,048-bit key goes from 124.19 to 39.93 ms on a Ryzen and from 136.49 to 47.97 ms on an M2. According to a comment in the change, these primes catch 84.9% of the composite numbers.

### golang-113 — Note pending clean-up steps in a bit mask instead of a list
Lens: compiler-build · Source: Go
Principle: If a function has a fixed small number of clean-up steps, each reached at most once, set one bit in a local variable when a step is registered. At the end, test the bits in reverse order and call the steps directly.
Why it is faster: A general mechanism allocates or links a record for each step and calls it through a pointer. The mask needs one operation to register, and the direct calls can be inlined. Steps inside loops can be registered many times and need the general way.
Applies elsewhere: Web / backend: Undo steps of a short transaction can be remembered as flags. • Native / systems: Labels for clean-up in C, or drop flags, do the same. • Embedded: Track which peripherals were switched on in one byte and switch them off from it.
Watch out: If the function can be left by an exception, the mask must be readable for the handler, which then has to run the pending steps. Clear each bit before its step runs, so that a failure inside does not repeat it. Measured for this catalogue on a Ryzen 9 7900X: with 4 steps, clean-up written out at each exit was as fast or faster (0.83-1.07x its speed); optional arguments instead of the bits were often slightly faster (0.96-1.32x)
Seen in Go: 8f296f59de 2019-06-08 Places the record of a deferred call on the stack instead of the heap. This is the second landing after a revert that was due to two other problems. • be64a19d99 2019-06-24 Compiles deferred calls in functions without loops around them into direct calls at the exits, guided by a bit variable that remembers which ones were reached; functions with too many of them keep the old way. An earlier landing had been reverted.

### golang-127 — Keep objects without references in blocks of their own
Lens: memory-layout · Source: Go
Principle: When a pass over memory only has to look inside some objects, for example a garbage collector that follows pointers, put the others into separate blocks at allocation time. The property then belongs to the block, and no object has to be asked. The kind must be known when the object is created and must not change.
Why it is faster: In mixed blocks every object needs a look at its own description before it can be skipped, and the objects that matter are spread thinly over the pages. Sorted blocks give one flag for hundreds of objects and pack the interesting data densely, so fewer cache lines and address translations are touched. The price is twice as many kinds of partly filled blocks.
Applies elsewhere: Web / backend: Keep large byte buffers and strings out of object pools that a collector or serializer has to walk. • Native / systems: Give arenas a flag "contains no owning pointers" so that teardown can drop them without running destructors. • Data / databases: Store variable-length payloads apart from the rows that hold offsets, so that a check of the offsets never reads payload pages.
Watch out: With few objects per kind the additional half-empty blocks can cost more memory than the scan saves. The snippet assumes that the allocator already placed each object by its kind; the visiting order between blocks can therefore differ from the mixed layout. Measured for this catalogue on a Ryzen 9 7900X: with 5,000 objects marks in the headers were mostly faster (0.66-0.93x their speed, in one run 1.26x); with 1 million objects the gain over the same bits alone was 1.28-1.42x
Seen in Go: 1a033b1a70 2016-02-09 Splits every size class of memory blocks into one for objects with pointers and one for objects without. The message expects a simpler check and denser pages for the collector and says that the speed is to be measured after follow-up changes; the heap size of the garbage benchmark did not change.

### golang-139 — Let a text point into the end of a longer text that contains it
Lens: memory-layout · Source: Go
Principle: If texts often appear in pairs of which one is the end of the other, store only the longer one. The shorter one becomes a position and a length inside it.
Why it is faster: This catches a large part of the possible savings with a simple rule at creation time. A general search for equal pieces in all texts needs much more time and finds little more.
Applies elsewhere: Web / backend: Views into one long text instead of many small ones. • Embedded: Messages with a common end in read-only memory. • Data / databases: Paths and addresses that share their last part.
Watch out: Texts that end with a zero byte can only share their end, texts with a stored length can share any part. The long text stays in memory as long as one of its parts is in use. Measured for this catalogue on a Ryzen 9 7900X: no smaller if no text ends another; sorting all texts by their ends finds other pairs too, but building took 5.68-30.4x as long
Seen in Go: 21af2d39c2 2016-03-07 Stores the name of a type as the end of the name of its pointer type and aligns texts to one byte. This replaces most of the effect of a linker pass that merged texts; without the pass the linker is 30 to 35% faster, and the program in the message grows by 0.6% instead of 2.5%.

### golang-162 — Keep two local buffers so that the border is not crossed again and again
Lens: concurrency · Source: Go
Principle: A worker that exchanges full and empty buffers with a shared list can swing around the border: one push fills the buffer, one pop empties the next. Hold two buffers and go to the shared list only when both are full or both are empty.
Why it is faster: With one buffer, alternating push and pop at the edge costs a shared operation every time. The second buffer gives slack of a full buffer, so each shared operation is paid by at least one buffer of local work.
Applies elsewhere: Web / backend: Two local batches per worker smooth the traffic to a shared queue. • Native / systems: Magazine allocators use the pair "loaded" and "previous" for the same reason. • Embedded: Double buffering between an interrupt and the main loop gives the same slack.
Watch out: The worker can hide up to two buffers of work from others, so give them away when others are idle. The order in which items come back changes, as the snippet shows when several workers share the list. Measured for this catalogue on a Ryzen 9 7900X: steady numbers only: when the number swings around the block size, a local list with a shared one (jemalloc-021) was 2.8-2.9x as fast; two blocks also keep twice as much
Seen in Go: b6c0934a9b 2015-10-16 Gives each collector worker two work buffers of 2 KB instead of one of 4 KB. On the garbage benchmark the highest rate of writes to the global list falls from 32K to 25K per second and the median from 6K to 5K; the time changes by -1.18%, while other rows of the table show small gains and losses.

### golang-171 — Use a tree over the hash bits for maps that many threads read
Lens: concurrency · Source: Go
Principle: Take a few bits of the hash per level to choose a child in a small array of atomic pointers. Readers follow the pointers without a lock. A writer locks only the node it changes and splits it where two hashes meet, so the structure grows without moving the existing entries.
Why it is faster: Readers never write shared memory, so they scale with the number of processors. Writers in different subtrees do not disturb each other, and there is no moment at which the entire table is copied. A lookup follows more pointers than in a flat table.
Applies elsewhere: Web / backend: Session and routing tables that all threads read benefit from reads without a lock. • Native / systems: Symbol tables and intern tables of parallel compilers. • Data / databases: Tries over hash bits also allow cheap snapshots, because only a path has to be copied.
Watch out: Freed nodes must not be reused while a reader can still see them, so without garbage collection a scheme for delayed release is needed. Bad hash values make long paths. The snippet shows only the lookup. Measured for this catalogue on a Ryzen 9 7900X: on one thread 0.42-0.99x of one lock; for reads alone a frozen table (victoriametrics-076) was faster: 1.37-2.95x with 4 or 8 threads
Seen in Go: fa470f6245 2024-03-23 Adds such a map for frequent successful lookups and rare changes. The message reports that loads scale perfectly up to the 24 cores of the test machine, while combined "load or store" operations scale less well. • aecb8faa91 2024-08-26 Makes it the default implementation of the general concurrent map after it was faster in almost every benchmark; at first behind a switch. • 5bba5b256c 2024-03-15 Replaces a table with a fixed number of buckets in the tracer, which became slow after some thousands of entries, by a simple tree that only grows.

### golang-181 — Run the task that was just woken next, within the same time slice
Lens: scheduling · Source: Go
Principle: When a running task wakes another one and then blocks itself, the two usually work as a pair, such as a request and its answer. Put the woken task into a special slot that is looked at before the queue, and let it use up the rest of the current time slice.
Why it is faster: The partner starts at once with the data still in the cache, instead of waiting behind everything else in the queue. Inheriting the time slice keeps the pair from running forever, because together they get no more than one slice.
Applies elsewhere: Web / backend: In an event loop, run the continuation of a just finished promise before older queue entries. • Native / systems: Hand-off between producer and consumer in user-space schedulers and actor systems. • Audio / DSP / graphics: After a decoder fills a buffer, run the waiting mixer task directly.
Watch out: Two tasks that wake each other could keep the processor if each wake-up started a new slice. The scheduler must therefore count the time over the pair and look at the queue when the slice ends. The order of tasks changes on purpose. Measured for this catalogue on a Ryzen 9 7900X: no gain when other workers take the woken task at once: 9.25 against 9.25 us a round (golang-182 repairs this)
Seen in Go: e870f06c3f 2015-04-22 Lets a goroutine that was made ready run next on the same processor with the rest of the time slice. The message explains the case of two goroutines that talk through a channel next to one that never pauses: the pair now gets half of the processor time instead of very little.

### golang-182 — Do not steal a task that its owner is about to run
Lens: scheduling · Source: Go
Principle: An idle worker that finds only the one freshly woken task of a neighbour should wait for a few microseconds first, because the neighbour probably blocks soon and runs it itself. Wait only if that neighbour is running at all.
Why it is faster: Taking the task away moves its data to another cache, and the pair then bounces between processors. If the neighbour does not run, nobody else will start the task, so any waiting is pure delay. The length of the wait has to fit the time of a typical hand-off.
Applies elsewhere: Web / backend: A scheduler for connections can leave a freshly readable socket to the thread that owns it for a moment. • Native / systems: Thief threads in a pool should prefer long queues to the last task of a busy owner. • Audio / DSP / graphics: Keep the follow-up task of a voice on the core that holds its state.
Watch out: Short sleeps are inexact: a request for 3 µs can take 50 µs or more on some systems. Measure the real length before choosing the number. Measured for this catalogue on a Ryzen 9 7900X: no difference when all workers are busy: 14.4 us a round with and without the wait
Seen in Go: 3b246fa863 2016-03-18 Shortens the wait from 100 to 3 µs and replaces it on Windows, where the shortest sleep is 1 to 15 ms, by giving up the time slice; the benchmark ChanSyncWork gets 5.13% faster while its processor use rises from 107% to 125%. • 868c8b374d 2017-11-15 Waits only if the other processor is running. According to the message, the wait had delayed woken goroutines by about 60 µs in the other case, and the time falls to about 7 µs.

### golang-184 — Hand the processor over when a release makes somebody else the owner
Lens: scheduling · Source: Go
Principle: If the release of a lock already gives it to a certain waiter, everybody else stays blocked until that waiter runs. Then switch to it directly instead of only marking it as ready.
Why it is faster: Between the release and the start of the new owner the lock is held but no work is done. With frequent use, this idle time is longer than the protected work itself and limits the whole program. The switch costs the releasing thread a delay.
Applies elsewhere: Web / backend: When a connection pool gives a connection to a waiting request, continue that request at once. • Native / systems: Ticket locks and fair mutexes gain most, because no other thread may enter in the meantime. • Audio / DSP / graphics: A control thread that hands a buffer to the render thread should yield if both share a core.
Watch out: Use it only when the ownership is really transferred. With locks that anyone can grab, the switch wastes time, because the releasing thread could simply have gone on. Measured for this catalogue on a Ryzen 9 7900X: no gain in throughput when all operations come at once: 1.74-1.78 against 1.74-1.77 us per operation
Seen in Go: 6fb89cf0c5 2026-11-28 Lets the last reader of a read-write lock give its processor to the waiting writer. In an open-loop test at 140,000 operations per second on a 32-processor Graviton5, the 99th percentile of the wait for the write lock falls from 655 to 2.6 µs. The message also names a loss: benchmarks with one goroutine per processor and frequent writes regress.

### golang-185 — Register with the parent instead of starting a task that only waits
Lens: scheduling · Source: Go
Principle: To react to an event of a parent object, add yourself to a list that the parent walks when the event happens. Start a separate waiting task only if the parent is of a kind you cannot attach to. Look through wrappers to find an attachable parent.
Why it is faster: A waiting task costs a stack, scheduler state and a wake-up, for each child. A list entry costs two pointers, and the event reaches all children in one loop.
Applies elsewhere: Web / backend: Use one timer wheel or one watcher for all requests, not a task per timeout. • Native / systems: Callbacks on completion replace threads that only join other threads. • Embedded: Each sleeping task needs its own stack, so a list of handlers saves scarce memory.
Watch out: Children must remove themselves when they end, or the list of a long-lived parent grows without limit. Handlers run in the thread of the parent and must be short.
Seen in Go: 0ad368675b 2019-09-19 Finds the underlying cancelable context also through user-written wrappers, so that no goroutine has to be started to watch it. Attaching to known kinds directly was present before. • 5c51011e82 2026-09-11 Lets the serving goroutine of an idle HTTP/2 connection end and starts it again when something arrives, so that an idle connection keeps one goroutine instead of two.

### golang-210 — Give each sampled event the weight of the events that it stands for
Lens: observability · Source: Go
Principle: If short events are recorded only with a certain probability, count each recorded one as 1 divided by this probability. Add the duration with the same factor.
Why it is faster: Sampling keeps the cost of a profile low although there are millions of events. Without the weight, long events that are always recorded seem more important than many short ones, and the effort for improvements goes to the wrong place.
Applies elsewhere: Web / backend: Timing reports that only some visits send. • Embedded: Statistics about interrupts with little memory. • Data / databases: Estimates of totals from a sample of rows.
Watch out: Single results vary more the larger the weight is; only sums over many events are reliable. Store the count as a floating-point number and round only in the output.
Seen in Go: 0ae9c3b98b 2021-02-26 Corrects the profile of blocking events in this way: a short event that is recorded adds the rate to the time and rate divided by duration to the count. The mean duration per event stays correct.

### golang-211 — Choose the distance to the next sample at random and without memory
Lens: observability · Source: Go
Principle: To record on average one event per given amount of bytes or time, draw the distance to the next sample from an exponential distribution. Count down, and take a sample when the counter reaches zero.
Why it is faster: Between two samples only a subtraction and a comparison are needed. A regular distance can run in step with a pattern of the program and then always hit or miss the same place. With this distribution the chance for each event can be calculated from its size, so the totals can be estimated without bias.
Applies elsewhere: Native / systems: Sampling of locks or cache misses. • Embedded: Record one packet out of many with a counter. • Data / databases: Random samples of rows without a random number for each row.
Watch out: The approximation of the logarithm must not return zero or infinity; limit the random number accordingly. Each thread needs its own counter, otherwise they compete for it. The snippet shows a regular distance as the plain method. Measured for this catalogue on a Ryzen 9 7900X: counts of objects were less exact (10.4% error) than with a random number of events (jemalloc-026, 3.36%); bytes were more exact
Seen in Go: 27ee719fb3 2015-09-14 Changes the sampling of memory allocations from evenly distributed random distances, which led to wrong totals after scaling, to this distribution. For it, a fast approximate logarithm with a small table is added.
