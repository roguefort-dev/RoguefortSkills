# Vectorscan — technique cards (41)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### vectorscan-NNN " vectorscan.md

### vectorscan-001 — Search for many strings at once with one table per distance and a few buckets
Lens: algorithms · Source: Vectorscan
Principle: Put the strings into a small number of buckets and keep one bit for each bucket. A table for each distance from the end says which buckets cannot have this byte there, and an OR over a few distances leaves the buckets that may end at this place.
Why it is faster: The work for each byte is a fixed number of lookups, shifts and ORs, however many strings there are. The price is false candidates, which a check must sort out, and tables that have to fit in the cache.
Applies elsewhere: Web / backend: Scan request bodies for hundreds of blocked terms in one pass. • Native / systems: Find any of a set of record markers in a memory dump. • Audio / DSP / graphics: Spot any of several event codes in a MIDI or control stream. • Embedded: Watch a serial line for a list of commands without a loop over the list.
Watch out: Short strings and large sets fill the tables with "possible" bits, and then nearly every place goes to the check. Watch the rate of false candidates, not only the loop. Measured for this catalogue on a Ryzen 9 7900X: with 1,000 strings on long text it ran at 0.08-0.22x of a look-up by the last two bytes, unless a hash checks the candidates
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (FDR in src/fdr): eight buckets, a table lookup for each position and a shifted state word that is combined with OR. • 313822c157 2015-11-17 Replaced the versions specialised for one table size with a mask that is read from the engine at run time. • 90216921b0 2017-01-23 Reworked the front end loop: table entries are loaded as 64-bit values and the positions are masked with an explicit and-not.

### vectorscan-002 — Check candidates with one hash of a masked word
Lens: algorithms · Source: Vectorscan
Principle: Take the last bytes of the candidate as one integer, keep the bits that all patterns of the bucket define, and multiply to get a slot. An empty slot ends the check, a filled one leads to a short list of masked word compares.
Why it is faster: One load, one multiply and one lookup reject most false candidates. A mask and a compare of whole words replace loops over bytes and also handle letters without case.
Applies elsewhere: Web / backend: Look up a short token by its bytes loaded as one integer. • Native / systems: Match opcodes with don't-care bits by mask and value. • Audio / DSP / graphics: Match fixed event headers in which some bits are channel numbers. • Embedded: Decode addresses with mask and value pairs.
Watch out: The word is loaded from in front of the end of the candidate, so the start of the buffer needs readable bytes or a copy. Lists in one slot must stay short: test the hash factor on the real set. Measured for this catalogue on a Ryzen 9 7900X: for 3 strings it ran at 0.58-1.46x of masked words compared in lanes (tigerbeetle-085)
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/fdr/fdr_confirm.h and fdr_confirm_compile.cpp): and-mask, multiplier and shift for each bucket. • f7cc8a618d 2016-09-13 Stored the size of an entry in one byte and removed the variable-length tail of the entry. • 07a6b6510c 2016-11-28 Limited the strings of the matcher to eight bytes, so that longer checks happen elsewhere. • 1b36594bda 2016-12-20 Simplified the check for fragments of at most 8 bytes.

### vectorscan-003 — Divide items among buckets by expected cost, not by number
Lens: algorithms · Source: Vectorscan
Principle: Sort the items by the property that drives the cost, define the cost of a bucket from its worst item and its size, and find the best cuts with dynamic programming. Hard items then sit in small buckets and easy ones in large buckets.
Why it is faster: A single short string makes a whole bucket fire often, so the cost is far from proportional to the count. The search runs once at build time and lowers the number of false candidates for every scan.
Applies elsewhere: Web / backend: Shard tenants by load, with the heavy ones in small shards. • Native / systems: Choose size classes of an allocator from a histogram of requests. • Audio / DSP / graphics: Divide voices among threads by cost of the patch. • Embedded: Assign tasks to timer slots by worst-case time.
Watch out: The result is only as good as the cost function; measure it with real input. The table grows with items times buckets, so put items into chunks first when there are thousands. Measured for this catalogue on a Ryzen 9 7900X: on text it ran at 0.82-2.44x of equal shares sorted by the last bytes: ahead with 40 strings of which some had one to three bytes, behind with 300 such strings, the same when all had four bytes or more
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/fdr/fdr_compile.cpp): literals sorted by length, a score of count and length, and a table of best scores. • 22edaad1dd 2016-12-06 Changed the score to a power of the count and a power of the length and corrected a small bug in the bucket assignment, according to the message.

### vectorscan-006 — Let the fast stage see only the last few bytes of long keys
Lens: algorithms · Source: Vectorscan
Principle: Cut every key to a short tail that the fast stage handles well. Keys with the same tail share one entry, and the heads are compared only after a hit.
Why it is faster: A fixed maximum length makes the stage simpler: keys fit in one machine word and tables shrink. The rare longer comparison moves to code that is not in the main loop.
Applies elsewhere: Web / backend: Index long URLs by a short suffix and compare the rest after a hit. • Native / systems: Compare the first 8 bytes of long keys inline and follow the pointer only if they are equal. • Audio / DSP / graphics: Match a long fingerprint by its last few frames first. • Embedded: Compare a short part of an identifier before reading the rest from slow memory.
Watch out: Many keys with one common tail turn one hit into a long list. Look at the largest shared entry before choosing the length. Measured for this catalogue on a Ryzen 9 7900X: it ran at 0.73-1.06x of one machine for the whole strings; it saves table size, 6.8x for strings of 30 to 60 bytes, hardly any for short ones
Seen in Vectorscan: 68bf473e2e 2016-09-07 Took long string handling out of the matcher, which from then on gets only strings shorter than 256 bytes. • 07a6b6510c 2016-11-28 Limited the string matcher to eight bytes and moved the confirmation of longer strings to the interpreter of the runtime. • 5fe524fbb3 2017-03-29 Lets strings that switch groups off share fragments too.

### vectorscan-007 — Store a place in a known pattern in place of the raw history
Lens: algorithms · Source: Vectorscan
Principle: When input arrives in pieces and long keys may cross the border, the saved history is almost always a prefix of a known key. Save which key and how far, found by a hash, and rebuild the bytes from the key.
Why it is faster: The state of a stream shrinks from the longest key to a few bits. A Bloom filter in front of the hash table ends the lookup for the usual case, in which no key is under way.
Applies elsewhere: Web / backend: Resume a multipart boundary search between network chunks. • Native / systems: Keep a dictionary reference in place of a copy of recent output. • Audio / DSP / graphics: Keep the position in a known sample, not the last samples. • Embedded: Save a table index across packets on a device with little memory.
Watch out: The hash must see enough bytes, and shorter starts need a small raw history. The lookup must return the longest match, or later bytes can be judged wrongly. Measured for this catalogue on a Ryzen 9 7900X: for strings of 50 to 100 bytes finding the place took longer than copying the bytes (0.53-0.93x); for strings of 300 to 2,000 bytes it was 2.26-7.69x faster if one piece in 100 ends in a string; if one in two does, it gained nothing in two runs of three (0.93-0.98x)
Seen in Vectorscan: 68bf473e2e 2016-09-07 Moved the hash table for long strings in streaming mode from the matcher to the runtime, with new instructions for the check. • 8869dee643 2016-09-22 Replaced it with a simpler table with linear probing and a Bloom filter in front, "to reduce time spent on false positives"; both are sized by a maximum load. • 927501175c 2017-05-29 Removed duplicate work from the build of this table.

### vectorscan-008 — Let a match report everything that it contains
Lens: algorithms · Source: Vectorscan
Principle: If one key ends with another key, a match of the longer one proves the shorter one. Record this relation when the set is built. Then compare only with the longest key of such a family: the number of bytes that agree decides all the others.
Why it is faster: Each contained key would cost its own check of the same bytes. Now it costs one compare of two numbers.
Applies elsewhere: Web / backend: A match for a full domain name settles the rule for its parent domain. • Native / systems: A page-aligned address satisfies the smaller alignment tests. • Audio / DSP / graphics: A detected chord settles the notes in it. • Embedded: A fault code that implies others sets all their bits at once.
Watch out: The order of reports can change. A key that ends several longer keys may belong to only one family, or it is reported twice. The project compares whole keys and clears the bits of the contained ones after a match; the snippet also uses the length of a partial match. Measured for this catalogue on a Ryzen 9 7900X: without contained strings it ran at 0.58-0.83x and for pairs at 0.85-1.22x of each string for itself; chains of 2,000 bytes that match as a whole ran at 0.65-0.84x
Seen in Vectorscan: 86c5f7feb1 2017-06-22 Compiles the matchers in two passes, gives longer literals the lower bucket numbers, and clears the buckets of included literals after a match; the program of the included literal is entered directly from that of its parent.

### vectorscan-010 — Look at every second or fourth place when the patterns are long enough
Lens: algorithms · Source: Vectorscan
Principle: If each pattern is longer than the key that the table uses, file it under several keys at neighbouring offsets. Then a lookup at every second or fourth place is sure to meet one of them.
Why it is faster: The number of lookups falls by the length of the step, and lookups are the main cost of the loop. The table holds more entries, so each lookup rejects a little less.
Applies elsewhere: Web / backend: Search long tokens with a table of 4-byte pieces at every fourth byte. • Native / systems: Sample a hash at aligned places for a delta encoder. • Audio / DSP / graphics: Test every second frame if the event lasts for at least three. • Embedded: Poll at half the rate if each pulse is longer than two periods.
Watch out: One short pattern forces the step back to 1 for the whole set. Give short patterns their own pass. Measured for this catalogue on a Ryzen 9 7900X: with 64 or 1,000 strings on text only 0.85-1.36x, as candidates dominate there
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import: the engine descriptions in src/fdr have a stride, which depends on the lengths of the literals. • 313822c157 2015-11-17 Kept strides of 1, 2 and 4 as separate loops when the other specialisation was removed. • 87d8b357a9 2025-11-12 Merged the three stride functions into one during a rewrite of the loop without macros.

### vectorscan-011 — Build a special matcher when the set of patterns is small
Lens: algorithms · Source: Vectorscan
Principle: Decide by the number and the length of the patterns which method to build. Keep the general one as the fallback and let the special ones state what they can take and how well they do.
Why it is faster: A single string needs only a search for two bytes; a few dozen fit in register tables. Only large sets need hash tables and pay for their cache misses.
Applies elsewhere: Web / backend: Use a plain compare for one route and a trie for hundreds. • Native / systems: Linear search for tiny maps, a hash table for large ones. • Audio / DSP / graphics: Use a direct filter for short responses and a transform for long ones. • Embedded: Choose a switch or a table by the number of commands.
Watch out: Each method needs its own tests, and all must give the same reports. Compare the methods near the limits of each, where a wrong choice costs most. Measured for this catalogue on a Ryzen 9 7900X: on text, nibble tables led up to 16 strings (1.2x) and lost from 20 on (0.56-0.64x); shift and OR with a key of 8 bits led up to about 48, with 12 bits beyond. The text matters too: on random bytes nibble tables still led with 128 strings (3.0-3.5x)
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import: src/hwlm uses the single-string engine for one literal, and src/fdr chooses among descriptions of small-set and large-set engines by score.

### vectorscan-012 — Choose the test for a set by the shape of the set
Lens: algorithms · Source: Vectorscan · Also: Go, .NET
Principle: Look at the set once when it is built. One value needs one compare, two values that differ in a bit need a mask and a compare, sets with structure need small tables, and only the rest needs the general method.
Why it is faster: The simplest test has the fewest instructions and constants in the loop. The analysis happens once, the loop runs for every byte.
Applies elsewhere: Web / backend: Turn a filter with one allowed value into an equality test. • Native / systems: Choose a bitmap, a range check or a list for a set of integers. • Audio / DSP / graphics: Use a simple copy when a mixing matrix is the identity. • Embedded: Compile a rule for an address range into one compare.
Watch out: Each case needs a test against the general method. A new instruction can change the order, so keep the choice in one place. Measured for this catalogue on a Ryzen 9 7900X: for one value, or two that differ in one bit, the compare with a mask was 1.05-1.50x as fast as two nibble tables
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/nfa/accelcompile.cpp): one character, then a pair that differs only in case, then the two-table method, then the general one. • b4727cf1ea 2016-03-21 Added a masked form for pairs of bytes as one more cheap case. • b54710d208 2021-06-28 Added a case for sets of up to 16 characters with an SVE2 instruction that compares each byte with 16 values, "at the same rate as vermicelli scans for one". • e1f0f6baf7 2021-06-28 Added the same for pairs. • Also seen in Go (golang-111): 0a569528ea 2025-08-26 Lets the compiler do this for pairs of constants whose difference is one bit, for equal and for unequal, also when the two tests were separate branches. • Also seen in .NET (dotnet-001): 8171bd0ed6 2022-11-21 Added a prepared searcher type for bytes and characters. Its factory picks a class for an empty set, one value, one contiguous range, a few single values, an all-ASCII set, and a general set; a comment ranks the range search between one and two values. The type was later renamed SearchValues. • 0fa747abd5 2025-04-16 Replaced the text encoder’s own vector code for finding the first character that needs escaping with such a prepared searcher over the allowed ASCII characters.

### vectorscan-014 — Replace a chain of states by one block compare
Lens: algorithms · Source: Vectorscan
Principle: Machines for long strings contain chains in which each state has one way forward and otherwise behaves like the others. Keep the string and one shared row and compare a whole block of input with it.
Why it is faster: A step per byte with dependent loads becomes a compare of 16 bytes. The rows of the inner states need not be stored.
Applies elsewhere: Web / backend: Match a fixed path prefix as one string in a router. • Native / systems: Compress paths in a radix tree. • Audio / DSP / graphics: Follow a fixed note sequence as one comparison. • Embedded: Compare a login sequence as a block.
Watch out: All states of the chain must agree on where they go for a wrong byte. A stream can end in the middle of the chain, so the place inside it is part of the state. Measured for this catalogue on a Ryzen 9 7900X: for strings that break off after a few bytes it ran at 0.42-0.50x
Seen in Vectorscan: c06d5e1c14 2018-12-19 Added "wide" states to the 8-bit and 16-bit machines: chains of at least 8 states are found at build time and compared up to 16 bytes at a time. • 805a550a0a 2018-12-24 Corrected this code for sanitizers and for states that accept.

### vectorscan-015 — Advance all active states of a machine with a few shifts
Lens: algorithms · Source: Vectorscan · Also: Stockfish
Principle: Keep one bit for each state and number the states so that most edges go up by a small distance. One shift and mask for each distance moves all states at once; the few other edges are handled one by one.
Why it is faster: The work for a byte depends on the number of distances, not on the number of active states. No table of state sets is needed, so patterns that would explode as a table still fit.
Applies elsewhere: Web / backend: Match wildcard rules by bit masks. • Native / systems: Approximate string search with a few errors. • Audio / DSP / graphics: Track several rhythm patterns at once in one integer. • Embedded: Debounce many inputs with bitwise counters.
Watch out: Good numbering is essential, because each exceptional edge costs a loop. Engines wider than a register need carries between words for some shifts. Measured for this catalogue on a Ryzen 9 7900X: on runs of one byte a table made on the way (re2-033) ran at 0.89-6.7x of its speed, on text and random bytes at 0.13-0.48x (means of six random machines). On a grid remove the members at the edge before the shift, so that none wraps into the next row.
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import as the "LimEx" engine (src/nfa/limex_*.c and limex_compile.cpp), with several fixed shift counts and a separate path for exceptions. • 9d2403e8bb 2016-04-21 Replaced engines specialised by the number of shifts with ones that take a variable list of shifts; the diff removes 695 lines and adds 266. • d55e8fdf94 2017-07-14 Cut repeated lookups of state numbers when this engine is built. • Also seen in Stockfish (stockfish-131): e2af0e775b 2008-10-19 Generates pawn moves from shifted sets. The commit replaces the shift functions, which were called through pointers, by templates, so that direction and side are resolved at compile time. • 5ea984ac35 2013-06-16 Computes the set of all squares attacked by the pawns of one side with two shifts of the whole set and keeps it with the pawn structure data.

### vectorscan-016 — Keep one timestamp where only one can matter
Lens: algorithms · Source: Vectorscan
Principle: For "between a and b steps since some start", look at which bounds exist. Without an upper bound the first start decides, without a lower bound the last one, and "zero or more" needs no memory at all beyond being on.
Why it is faster: The state falls from a list or a bitmap to one number. Updates and tests are single compares.
Applies elsewhere: Web / backend: "Active in the last hour" needs only the last visit. • Native / systems: Lease checks need only the latest renewal. • Audio / DSP / graphics: A hold stage needs only the last peak time. • Embedded: A watchdog needs only the last kick.
Watch out: With both bounds present, neither end is enough, and more starts have to be stored. A reset must also clear the kept value. Measured for this catalogue on a Ryzen 9 7900X: without an upper limit only 1.00-1.18x, since the first entry of a list decides just as soon
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/nfa/repeat_internal.h and repeatcompile.cpp): a type that keeps the first start and one that keeps the last. • 05beadf52f 2015-12-02 Added a type without state for repeats of zero or more inside an engine that already tracks whether they are on.

### vectorscan-018 — Let many counters share one scan of the input
Lens: algorithms · Source: Vectorscan
Principle: When several bounded counters wait for bytes of the same class, scan once for the first byte outside the class. The places where each counter fires follow by arithmetic from its start and that one position.
Why it is faster: The input is read once by a fast search, whatever the number of counters. Work for each counter depends on its reports, not on the length of the text.
Applies elsewhere: Web / backend: Evaluate several "n events in a row" rules over one log pass. • Native / systems: Compute the run length once for several thresholds. • Audio / DSP / graphics: Test several hold times with one search for the end of a gate. • Embedded: Time several timeouts from one captured edge.
Watch out: All counters must agree on the class. A backward search is allowed only if nobody needs the reports in between.
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import as the "Castle" engine (src/nfa/castle.c): one search for an escape byte serves all its repeats. • e065c4d60b 2015-12-02 Scans backwards for the last escape when only the final state is wanted, handles only the events after it, and checks only those repeats that can go stale.

### vectorscan-019 — Shorten the input from the end before running the machine
Lens: algorithms · Source: Vectorscan
Principle: If every match must end with a byte from a known small set, search for that set backwards from the end. Nothing after the last such byte can matter, and if the rest is too short, there is nothing to do.
Why it is faster: The backward search handles whole blocks and often rejects the input before the machine is set up.
Applies elsewhere: Web / backend: Ignore a request path without the final extension that is wanted. • Native / systems: Trim trailing zero pages before a scan. • Audio / DSP / graphics: Cut trailing silence before an analysis. • Embedded: Skip a frame whose last byte is not the end mark.
Watch out: It only works if the state after the end is not needed, as in block mode. Patterns that match at the very end need a check of their own. Measured for this catalogue on a Ryzen 9 7900X: no gain if end bytes occur up to the end (0.97-1.00x); searching backwards byte by byte ran at 0.47-1.07x, so use lanes
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/nfa/nfa_rev_api.h): a backward check with one or two bytes and an offset, followed by a test against the minimum width.

### vectorscan-023 — Prove that a machine is dead by counting bytes
Lens: algorithms · Source: Vectorscan
Principle: If a certain number of bytes from a class kills the machine wherever they stand, count them in the skipped text. Reaching the number is a proof, so the machine need not run.
Why it is faster: Counting needs a vector compare and a popcount per block and has no dependency from byte to byte. The search stops when the count is reached.
Applies elsewhere: Web / backend: Give up on a line with more than n separators without parsing it. • Native / systems: Reject text as binary once enough zero bytes are counted. • Audio / DSP / graphics: Declare a take clipped after a number of full-scale samples. • Embedded: Declare a line dead after a count of framing errors.
Watch out: A small count proves nothing, so the normal path must follow. The analysis has to show that the order of the bytes does not matter. Measured for this catalogue on a Ryzen 9 7900X: it ran at 0.84-1.03x if the bytes are too few to kill the machine
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/rose/counting_miracle.h): counts backwards over at most 256 bytes, with compare and popcount. • 91f5f10831 2021-07-02 Added an SVE version for byte classes. • d1e763c13b 2021-07-02 Added a version with SVE2 instructions.

### vectorscan-031 — Combine a run-time set with a mask made at build time
Lens: algorithms · Source: Vectorscan
Principle: If only some members are of interest for an operation, compute their mask when the data is built. Visit only the words in the mask and AND before looking at bits.
Why it is faster: Members without interest cost nothing, not even a load of their record to find out. If the mask is empty, the whole step disappears.
Applies elsewhere: Web / backend: Notify only connections that asked for this kind of event. • Native / systems: Walk open files with a "close on exec" bitmap. • Audio / DSP / graphics: Update only voices that react to this controller. • Embedded: Mask a pending register with the sources of one handler.
Watch out: The mask must be rebuilt whenever members are renumbered. For large masks with few hits, reading the mask is the cost, so give it a summary too. Measured for this catalogue on a Ryzen 9 7900X: if most words hold a wanted member, AND in every word is as fast or faster: it ran at 0.47-1.13x of that with one in 20 wanted
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import: src/util/multibit.h has a sparse iterator that walks a set against a tree of masks. • e065c4d60b 2015-12-02 Uses such an iterator for the repeats that can go stale. • b2a76e6e2b 2015-12-23 "Rather than checking all active outfix/suffix engines, use a sparse iterator to check only those engines that accept at EOD."

### vectorscan-032 — When a group splits, renumber the smaller part
Lens: algorithms · Source: Vectorscan
Principle: If members store the number of their group, let the larger part keep the old number and give the new one to the smaller part.
Why it is faster: Each time a member is renumbered, its group has at most half the size of before. So this happens at most log2(n) times for each member, and total work is n log n at most.
Applies elsewhere: Web / backend: Split a tenant shard and move the smaller part. • Native / systems: Union by size in disjoint sets, seen in reverse. • Audio / DSP / graphics: Split a voice group and reassign the smaller part. • Embedded: Split an address pool with few updates.
Watch out: It works only if nobody depends on which part keeps the number. The split itself has to be cheap too, or finding the members costs more than renumbering. Measured for this catalogue on a Ryzen 9 7900X: no gain if the marked part is the smaller one anyway (0.88-1.04x), as mostly when a table machine is minimised
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/util/partitioned_set.h, used by dfa_min.cpp): the smaller part goes into a new subset; ranges that cannot overlap are rejected by their first and last members. • 7fe53fec10 2017-08-16 Finds the next member of the splitter with a binary search, not with a step by step scan.

### vectorscan-034 — Hash a cheap property when an exact test follows
Lens: algorithms · Source: Vectorscan
Principle: A hash for grouping only needs equal values for equal things. Use a size or a kind that is at hand, with a few elements from fixed places, and leave the exact decision to the comparison that follows.
Why it is faster: A perfect hash that walks the whole object can cost more than all comparisons it avoids. A count already separates many objects, and a few elements separate those of the same size.
Applies elsewhere: Web / backend: Group files by size before hashing their content. • Native / systems: Compare lengths before strings. • Audio / DSP / graphics: Group sounds by length before comparing samples. • Embedded: Use the length and first byte as a hash of messages.
Watch out: If many objects share the summary, groups become large and the exact test is quadratic. Watch the largest group. The project uses counts only; the snippet adds a few elements. Measured for this catalogue on a Ryzen 9 7900X: the size alone was not enough for 1,000 small lists or 1,000 lists of one size (0.17-1.18x)
Seen in Vectorscan: 1267922ca7 2015-12-02 Replaced the full report set by simple counts in the hash of a role, since it "was very slow at scale".

### vectorscan-037 — Remove what is not wanted before copying, not while copying
Lens: algorithms · Source: Vectorscan
Principle: If a region of a graph is to be replaced by several copies, find out once which edges cross its border. Collect them in a list, or delete the edges inside first. The copies then need no test for each edge.
Why it is faster: The test for "is this edge inside" was a lookup and ran for many copies. Sorting out the edges once makes the loops shorter as well.
Applies elsewhere: Web / backend: Filter rows first, then join. • Native / systems: Prune dead code before inlining a function. • Audio / DSP / graphics: Remove silent parts before duplicating a clip. • Embedded: Drop obsolete records before compacting flash.
Watch out: No edge of the region may change while the copies are made. The list needs memory for the border. The project deletes the inner edges first, which needs no list but changes the graph; the snippet shows the list. Measured for this catalogue on a Ryzen 9 7900X: for a single copy no gain over a mark array asked for each edge (0.91-1.11x); deleting the inner edges first was up to 1.45x slower than the list
Seen in Vectorscan: b454ab6484 2017-07-04 Removes interior edges first: "This allows us to avoid looking them up while we're in copyOutEdges(), halves time on large cases."

### vectorscan-039 — Send many-to-many edges through one shared node
Lens: algorithms · Source: Vectorscan
Principle: If each of m sources connects to each of n targets and a rule for the targets can be put into one node, connect the sources to that node only.
Why it is faster: The number of edges falls from m times n to about m plus n. All later steps on the graph run over the edges, so all of them get faster.
Applies elsewhere: Web / backend: A topic between publishers and subscribers. • Native / systems: Hub nodes in a dependency graph. • Audio / DSP / graphics: Buses between channels and effects. • Embedded: A shared bus in place of direct wires.
Watch out: The shared node must not allow paths that did not exist before. Check with small cases that exactly the same inputs are accepted. Measured for this catalogue on a Ryzen 9 7900X: with 1 or 8 sources no clear difference for the running machine (mostly 1.00-1.14x); with 64 sources 1.32-3.45x
Seen in Vectorscan: 997c0c9efd 2015-12-15 Builds an optional repeat as an optional group around a repeat of one or more, "to avoid large fan-out from predecessors".

### vectorscan-040 — Build a machine for many strings from a prefix tree
Lens: algorithms · Source: Vectorscan
Principle: Put all strings into a prefix tree and add, in order of depth, a link from each node to the longest suffix that is in the tree. This gives the full table in one pass.
Why it is faster: The general way makes a machine for each string and forms products, with state sets that must be compared and hashed. The direct way does constant work for each entry of the table.
Applies elsewhere: Web / backend: Filter comments for a list of terms. • Native / systems: Find all known markers in one pass. • Audio / DSP / graphics: Recognise several note sequences at once. • Embedded: Match several commands with one generated table.
Watch out: It is for plain strings; classes and repeats need the general way. The number of states grows with the total length of the strings.
Seen in Vectorscan: d4c66e294b 2017-03-31 Builds the literals of the small-input engine with the Aho-Corasick method. • 42fca877a7 2017-04-11 Cuts this tree in cases where the main engine is good, so that small inputs of some lengths go there.

### vectorscan-042 — Remove paths that are too long for the limit
Lens: algorithms · Source: Vectorscan
Principle: If a structure is used only for inputs up to some length, compute for each node the shortest way from the start and to the end. Drop everything where the sum is over the limit, then minimise.
Why it is faster: The structure shrinks before the expensive steps, so building is faster and tables are smaller. Two breadth-first searches are enough for the analysis.
Applies elsewhere: Web / backend: Leave routes out that exceed the allowed number of stops. • Native / systems: Prune a search tree by depth plus lower bound. • Audio / DSP / graphics: Skip partials over the highest frequency. • Embedded: Generate only the table entries within the sensor range.
Watch out: The limit becomes a precondition of use: a longer input gives wrong answers. An off-by-one error here hides matches at exactly the limit. Measured for this catalogue on a Ryzen 9 7900X: the speed for a text stayed the same while both tables fit in the cache (0.97-1.05x); if no path is too long, building ran at 0.77-0.84x
Seen in Vectorscan: c67a361080 2016-10-11 Removes vertices that lie deeper than the largest input before the machine is built. • 054749f9ee 2016-10-11 Minimises the machine if something was removed. • 0dd8536c6e 2017-04-11 Looks for skip schemes only at the start states if the machine was built from literals only. • 29ad557b9c 2017-05-01 Adds the distance to the end to the test, so that more is removed.

### vectorscan-045 — Test "is anybody waiting for this" before checking a candidate
Lens: laziness · Source: Vectorscan
Principle: Give each candidate a bit mask of the consumers it could serve and keep a mask of consumers that are active now. If the two do not overlap, drop the candidate before any further work.
Why it is faster: An AND and a branch replace loads of the text and of the pattern. As the scan goes on, more consumers finish or are not yet ready, so the test gets better with time.
Applies elsewhere: Web / backend: Skip parsing of an event when no subscriber wants its type. • Native / systems: Test the mask of enabled log categories before formatting. • Audio / DSP / graphics: Skip the analysis of a band that no meter shows. • Embedded: Check the interrupt enable mask before decoding a status word.
Watch out: The mask must be reread after anything that can switch consumers on. Too few bits force unrelated consumers to share one, which weakens the test. Measured for this catalogue on a Ryzen 9 7900X: if every rule still waits, the extra test cost up to a third (0.67-1.07x)
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import: the confirm code tests the groups of a bucket against a control word (src/fdr) and the string matcher returns when no group is on (src/hwlm/hwlm.c). • c2496fbf76 2016-05-31 Works out at build time which groups are on and leaves out instructions that would set them again. • 575e8c06dc 2016-06-23 Gives the table for strings at any place only the groups that belong to it.

### vectorscan-047 — Pack and unpack only the counters that are in use
Lens: laziness · Source: Vectorscan
Principle: If a mask says which parts of a state are live, save and load only those. When the mask is empty, return at once.
Why it is faster: Packing costs work for each part, and most parts are off most of the time. The mask is at hand anyway.
Applies elsewhere: Web / backend: Write back only the fields of a session that have changed. • Native / systems: Save floating point registers only for threads that used them. • Audio / DSP / graphics: Store parameters only for active voices. • Embedded: Before sleep, save only the peripherals that are on.
Watch out: The parts that are not saved hold garbage after loading. Every reader has to check the mask, and the saved mask must match the saved parts. Measured for this catalogue on a Ryzen 9 7900X: slower if all counters are in use (0.74-0.86x)
Seen in Vectorscan: 8435f918d1 2016-07-04 Returns at once from saving and loading repeats when none of their states is on. • ae5e347778 2016-07-04 Saves only the active repeats. • aa54352a3a 2016-07-04 Switches off repeats that can no longer match while saving. • 19e79be87d 2016-07-04 Saves the repeats before the state, so that states switched off there are not stored as on.

### vectorscan-051 — Switch off candidates whose answer is already given
Lens: laziness · Source: Vectorscan
Principle: Count the open consumers of each group. When the last one is done, clear the bit of the group, and let all stages test this bit first.
Why it is faster: Rules that report once are finished after their first match, but the filter keeps finding candidates for them. The bit stops them before the check, and when no bit is left the whole scan can end.
Applies elsewhere: Web / backend: Stop reading results once all requested keys are found. • Native / systems: End a search when every goal has been reached. • Audio / DSP / graphics: Stop analysis of a file when all wanted tags are known. • Embedded: Disable an interrupt source after its single use.
Watch out: Consumers that share a group keep each other alive, so group by likely end. The counters have to be part of saved state. Measured for this catalogue on a Ryzen 9 7900X: with 300 or more groups, most of which stay open, only 0.96-1.15x
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import: a set of finished report keys, and a scan that stops when no group is left. • a1bc69f3dd 2017-03-23 Lets literals switch their group off also when they lead to reports, if all these reports are wanted only once.

### vectorscan-056 — Clear a large set by clearing one word
Lens: laziness · Source: Vectorscan
Principle: Let a summary bit mean "the word is valid", not "the word has members". Clearing the root makes everything invalid, and the first insert into a word overwrites it.
Why it is faster: Clearing takes one store, whatever the size of the set. The work moves to the first use of each word, and most words are never used.
Applies elsewhere: Web / backend: A visited set that is used for each request. • Native / systems: Sparse page tables with valid bits. • Audio / DSP / graphics: Per-block marks on a large parameter set. • Embedded: A valid word over a table in slow memory.
Watch out: Every read must go through the valid bit, or old content appears. Copying or comparing whole sets has to ignore the invalid words. Measured for this catalogue on a Ryzen 9 7900X: with many members it ran at 0.55-0.61x of clearing all; a list of the members (meshopt-009) was mostly faster (0.29-1.17x of its time), but gives no order
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/util/multibit.h): only the root is cleared, inserts initialise new blocks, and removals leave the levels over them as they are. • f2c0a66b6f 2016-04-04 Used this structure for the set of finished reports, because the plain bitmap "required an expensive memset() call at init for databases with a large number of exhaustion keys".

### vectorscan-065 — Test membership in any set of bytes with small tables
Lens: lookup-tables · Source: Vectorscan
Principle: Store the 256 membership bits as two tables of 16 bytes, one for each value of the top bit. The low half of the byte picks a table entry, the other three bits pick a bit of it.
Why it is faster: The method has the same cost for every set, needs no analysis and stays in registers. It takes a little more work than two lookups and an AND, so it is the fallback for awkward sets.
Applies elsewhere: Web / backend: Validate user names against any allowed set of characters. • Native / systems: Membership in a set of small integers without a cache miss. • Audio / DSP / graphics: Test note numbers against the notes of a scale. • Embedded: A bitmap of 32 bytes replaces a table of 256.
Watch out: For classes that fit in two lookups the simpler test is cheaper. Check bytes from 128 up, where the choice of table changes. Measured for this catalogue on a Ryzen 9 7900X: for classes that fit two nibble tables it ran at 0.76-1.01x of those
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import as "truffle" (src/nfa/truffle.c and trufflecompile.cpp). • 68f6849687 2015-12-09 Added an AVX2 version. • 194c201fc7 2016-09-14 Added an AVX-512 version. • 7054378c93 2024-04-23 Uses one table of 32 bytes on machines with 256-bit SVE or with SVE2. The message gives up to 40% on Graviton3, from 12500 to 17000 MB/s in a microbenchmark, and around 25% for 128-bit vectors with SVE2 against normal SVE. • ed007b8599 2026-08-12 Extracts the high half in the NEON code with a shift for each byte.

### vectorscan-070 — Let bytes outside the buffer pass a word test
Lens: branching-fast-paths · Source: Vectorscan
Principle: If part of the word lies outside the available data and the check may give the benefit of the doubt, load what exists and clear the unknown bytes from the result. The compare itself stays the same.
Why it is faster: Range tests for each byte disappear; there is one test for the common case that everything is available. The unusual case costs a short load and a shift.
Applies elsewhere: Web / backend: Validate a partial message as far as it has arrived. • Native / systems: Compare the common part of two keys of different length. • Audio / DSP / graphics: Check a sync pattern at the edge of a buffer. • Embedded: Accept a frame prefix before the rest is received.
Watch out: "Unknown" must not become "true" in the final answer. If the bytes arrive later, a second check has to follow. Shifts by the full word width need care. Measured for this catalogue on a Ryzen 9 7900X: near the end only 1.07-1.23x over a loop over the bytes; with the bytes copied to a small buffer instead 0.81-0.92x
Seen in Vectorscan: 4d7469392d 2016-05-13 The eight-byte check builds a mask of valid bytes when the window reaches past the end of the data or in front of the history. • 04d79629de 2016-09-01 The versions with small tables use the same kind of mask for 16 and 32 bytes.

### vectorscan-077 — Handle the busy states in registers and the rest in a table
Lens: cpu-microopt · Source: Vectorscan
Principle: Find a small group of states in which the machine spends nearly all its time and which it seldom leaves. Run the group with shuffles and use the normal table for all other states.
Why it is faster: Most bytes get the short latency of the register form, while the total number of states has no small limit. The price is a change of method each time the group is left.
Applies elsewhere: Web / backend: Serve the few most used routes from a small array. • Native / systems: Interpreter with inline cases for frequent opcodes and calls for the rest. • Audio / DSP / graphics: Keep parameters of sounding voices in one compact block. • Embedded: Place the hot part of a table in fast memory.
Watch out: The choice rests on assumed input. If real data leaves the group often, the switch costs more than the table alone. Reports inside the group need their own handling. Measured for this catalogue on a Ryzen 9 7900X: if the group is left every 10 bytes, it ran at 0.65-0.79x
Seen in Vectorscan: e51b6d23b9 2016-12-01 Added a hybrid of the shuffle engine and the table engine; the group must have at least 6 and at most 16 states and an estimated rate of leaving of at most 0.05. • 1c8c7ea806 2020-09-08 Extended the shuffle part to 64 states.

### vectorscan-080 — Replace a list of compares by one mask and one compare
Lens: cpu-microopt · Source: Vectorscan · Also: V8, .NET
Principle: Find the bits in which the wanted values differ. If the list holds every combination of those bits, ignore them with a mask and compare the rest once.
Why it is faster: The number of compares falls from the length of the list to one. Combinations double with each free bit, so eight values may cost as much as one.
Applies elsewhere: Web / backend: Match a block of network addresses with one mask. • Native / systems: Test several enum values that differ in one bit. • Audio / DSP / graphics: Accept note-on and note-off for one channel with one compare. • Embedded: Decode a family of opcodes with mask and value.
Watch out: A list with one combination missing does not qualify; count the values as well. A looser mask is only good as a filter in front of an exact test. Measured for this catalogue on a Ryzen 9 7900X: for one or two pairs 2.2-3.5x over one compare for each pair in lanes, for more pairs 3.4-17x
Seen in Vectorscan: b4727cf1ea 2016-03-21 Added a search for pairs of bytes with a mask for each byte, and the analysis that finds when a set of pairs can be written so. • Also seen in V8 (v8-113): 954358d79f 2026-06-09 For classes of characters the quick test counted as exact only if one range filled the free low bits. Now the size of the class is compared with 2 to the number of ignored bits, so [aA] counts as exact, too. No figures. • Also seen in .NET (dotnet-152): 432397d5d1 2024-02-18 Used this for two values that differ by 0x20, and for pairs of such values, inside the packed character searches. • 80cd72e931 2023-05-01 Applied the OR with 0x20 to the two anchor characters of the case-insensitive substring search. • e4d7113909 2017-02-22 In the scalar case-insensitive comparison, compared the characters directly first and tested the OR-ed values and the letter range only when they differed.

### vectorscan-081 — Check eight bytes at once, some for equality and some for inequality
Lens: cpu-microopt · Source: Vectorscan
Principle: Put data, mask and expected values in one integer each. An XOR gives zero bytes where data is as expected; a second mask says for which bytes that is wanted and for which it is not.
Why it is faster: A few integer operations and one or two branches replace a loop with a branch for each byte. Adding 0x7F to the low seven bits finds nonzero bytes without a carry into the next one.
Applies elsewhere: Web / backend: Compare a header of 8 bytes with wildcards in one step. • Native / systems: Match a packet filter rule by words. • Audio / DSP / graphics: Test the format fields of a chunk header together. • Embedded: Check several status fields of a register block with one word.
Watch out: Byte order matters when words are built from text. If a byte must differ, its expected value has to be masked in the same way as the data. Measured for this catalogue on a Ryzen 9 7900X: against a compare in 8 lanes with a mask of the results (dav1d-046) 0.87-1.66x inside the data
Seen in Vectorscan: 4d7469392d 2016-05-13 Added instructions that check one byte or eight bytes with and-mask, compare value and a mask for negation (src/rose/validate_mask.h); the message calls them specialisations "for performance". • 04d79629de 2016-09-01 Added variants for 16 and 32 bytes that use small tables for classes. • 8436f95f24 2020-10-20 Added variants for 64 bytes.

### vectorscan-084 — Filter for many strings with 16-entry tables that live in registers
Lens: simd · Source: Vectorscan · Also: .NET
Principle: Group the strings, and for each of the first few bytes store which groups allow this low half and which allow this high half. An AND of the lookups leaves the groups that may match, for a whole block of positions at once.
Why it is faster: A byte shuffle does 16 or more lookups in one instruction without touching memory. Each further byte of the strings adds two shuffles and an AND and removes many false candidates.
Applies elsewhere: Web / backend: Find any of 30 header names in a block of text. • Native / systems: Look for several magic numbers in a file image. • Audio / DSP / graphics: Find any of a few sync words in a packed audio stream. • Embedded: Works with 16-byte shuffles on small vector cores.
Watch out: With many strings the groups allow almost every byte and the filter stops filtering. Limit the number of strings for each group and keep a second method for large sets. Measured for this catalogue on a Ryzen 9 7900X: with 1,000 strings on long text it ran at 0.03-0.05x of a look-up by the last two bytes; for up to 32 pairs of bytes it gave 1.1-7.8x over one compare for each pair in lanes, but a mask (vectorscan-080) was 1.7-2.8x faster where it fits
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import as Teddy (src/fdr/teddy.c), with variants for one to four bytes and for 8 or 16 buckets. • dbd3f66e87 2017-01-22 Reworked the filter for AVX2 with a one-byte approach based on shifts and ORs. • 68e08d8e18 2017-07-05 Added a version with 64-byte registers. • 8da2d13baa 2017-07-13 Added a 64-byte version for 16 buckets; e665e959a0 went back to the AVX2 one. • 43204dda48 2019-11-05 Added a version that uses the AVX512 VBMI instructions. • e665e959a0 2020-04-14 Reverted the 16-bucket version from AVX-512 to AVX2. • Also seen in .NET (dotnet-154): 899461780a 2023-08-20 Added a prepared searcher for sets of strings. It uses this scheme, known as Teddy, with nibble tables and results carried over from the previous vector, and an Aho-Corasick automaton for sets it does not suit. • b613202168 2026-02-24 Let regular expressions with several fixed prefixes use that searcher when the possible first characters are frequent.

### vectorscan-089 — Do two small lookups in one wide register
Lens: simd · Source: Vectorscan
Principle: When a block is only half as wide as the register, put the index for the first table in one half and the index for the second in the other. One lookup instruction with both tables then does the work of two.
Why it is faster: On short input there is no second block to fill the wide register. The spare half does the second lookup, and the tables take one register, not two.
Applies elsewhere: Web / backend: Hash a key with two seeds in the two halves of a register. • Native / systems: Test one block against two sets at once. • Audio / DSP / graphics: Process left and right gains of a short block side by side. • Embedded: Pack two 16-bit operations into a 32-bit register.
Watch out: Joining and splitting registers has a cost of its own, often a few cycles between halves. For input that fills the wide register, separate lookups on more data are better. Measured for this catalogue on a Ryzen 9 7900X: over two separate look-ups 1.09-1.12x without AVX code around it and 0.95-0.97x in a build for the machine with rare hits, 0.85-0.95x with frequent hits
Seen in Vectorscan: c3b5efefb6 2016-08-22 The short form of the class search does the lookups for both halves of the byte in one AVX2 register. • 5a842caaf1 2016-09-13 Shifts the high lanes in the narrow register before both are joined; the subject line calls it "slightly faster".

### vectorscan-092 — Use the variable form of an instruction, not a switch over constants
Lens: simd · Source: Vectorscan
Principle: Some instructions take a constant only, so wrappers often hold a switch with one case for each value. If a variant exists that takes the count from a register, use it whenever the count is not known at compile time.
Why it is faster: A switch costs an indirect jump, often a wrong prediction, and hundreds of bytes of code at each use. The variable form costs one broadcast and one instruction.
Applies elsewhere: Web / backend: Pass a parameter to a query, do not build one query for each value. • Native / systems: Shift by a register, not through a jump table. • Audio / DSP / graphics: Variable delay by a computed index, not a case for each length. • Embedded: One routine with a parameter saves flash.
Watch out: Where the count is a constant, the fixed form is still better, so test for that at compile time. Check what each form does for a count of zero and for counts of the full width. Measured for this catalogue on a Ryzen 9 7900X: for 64 registers with one count, a switch outside the loop did as well: it ran at 0.62-1.73x of that
Seen in Vectorscan: 9716197623 2020-12-07 Earlier step in the other direction: byte shifts through the align instruction with constants, and a switch over them where the count is not known, in place of a variable byte shift. • 4b41c5fe25 2022-09-12 Replaced such switches for lane shifts and byte alignment in the ARM wrapper with variable shifts; the diff removes 275 lines and adds 41.

### vectorscan-093 — Run a small state machine with register shuffles
Lens: simd · Source: Vectorscan
Principle: With at most 16 states, store for each input the vector of next states. The state is the index of a shuffle, and the shuffle gives the next state.
Why it is faster: In a normal table the address of each load depends on the load before, which costs the full cache latency for each byte. Here the address depends on the input only, and the dependent step is one instruction with a latency of a cycle or so.
Applies elsewhere: Web / backend: Validate UTF-8 or a number format byte by byte. • Native / systems: Tokenise input with a small lexer. • Audio / DSP / graphics: Run a small sequencer pattern over an event stream. • Embedded: Decode a line code with few states.
Watch out: The method ends at a hard limit of states. Tables take 16 bytes or more for each input value. Tests for special states inside the loop can eat up the gain. Measured for this catalogue on a Ryzen 9 7900X: for 8 states it ran at 0.50-1.04x of states packed into a 64-bit word (re2-042)
Seen in Vectorscan: 6331da4e29 2016-03-10 Added this kind of engine for up to 16 states ("a new shuffle-based DFA engine"). • 2cde84c96d 2018-11-01 Extended it to 32 states with wider shuffles, for processors with AVX512 VBMI. • cfd3b0bf4e 2020-07-10 Extended it to 64 states. • 7bd488922a 2020-07-20 Orders the choices: the 16-state engine first, then the hybrid with a table, then the 32-state one. • b839bc3033 2024-04-04 Enabled the versions for 32 and 64 states on ARM processors with SVE; an earlier attempt had been reverted.

### vectorscan-095 — Store a table row as a few differences from another row
Lens: memory-layout · Source: Vectorscan
Principle: Rows that differ from a full parent row in a few entries keep only those entries. A lookup compares the input with the short list and falls back to the parent row.
Why it is faster: Large tables with similar rows shrink a lot, which keeps the hot rows in the cache. The list fits in one vector compare; the price is a more complex lookup in those states.
Applies elsewhere: Web / backend: Store tenant settings as differences from a default. • Native / systems: Prototype chains and copy-on-write pages. • Audio / DSP / graphics: Store a preset as changes to a base patch. • Embedded: Keep device variants as patches of one configuration.
Watch out: Allow only one level of parents, or lookups turn into chains. States that see many bytes should keep full rows. Measured for this catalogue on a Ryzen 9 7900X: it saves space, not time: tables 2.3x to 4.5x smaller, speed 0.33-0.88x of full rows
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/nfa/mcclellan.c and mcclellancompile.cpp) as "Sherman" states with a parent state. • 6f8bfa1854 2020-06-18 Uses the method only if the alphabet has more than 16 classes; smaller rows are not worth it.

### vectorscan-097 — Store distances with an upper limit, not absolute positions
Lens: memory-layout · Source: Vectorscan
Principle: If only the distance to the present matters and all distances over some limit behave alike, store the distance and stop at that limit.
Why it is faster: A 64-bit position becomes a value of one or two bytes. The size follows from the pattern and not from the length of the stream.
Applies elsewhere: Web / backend: Store "days since last login, at most 90" in one byte. • Native / systems: Ages of cache lines with a few bits. • Audio / DSP / graphics: Samples since the last trigger, limited by the longest tail. • Embedded: Tick differences in a short counter.
Watch out: Each save must happen at a known position, or the distance is wrong. The value for "older than the limit" must be larger than every distance that still counts. Measured for this catalogue on a Ryzen 9 7900X: it saves space, not time: store and load ran at 0.71-0.95x
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/nfa/repeat.c): positions are packed relative to the current offset, with the horizon of the repeat as limit.

### vectorscan-100 — Turn initialisation into a list of stores that is made in advance
Lens: memory-layout · Source: Vectorscan
Principle: Run the initialisation once when the rules are built, and record which words have to hold what. At run time go through the list and store.
Why it is faster: A few stores of known values replace a clear of the whole state and a sequence of bit updates. Guarded words are left out of the list.
Applies elsewhere: Web / backend: Prepare the default row once and copy it. • Native / systems: Relocation tables in executables. • Audio / DSP / graphics: Load a patch as a list of register writes. • Embedded: Board set-up as a table of address and value.
Watch out: The plan has to be rebuilt when the layout changes. For a small dense state one copy of a template is simpler and as fast. Measured for this catalogue on a Ryzen 9 7900X: with a third or more of the words open it ran at 0.08-0.44x from 16 KB, and up to 1 KB at 0.16-1.05x of a template (ppsspp-047)
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/util/scatter_runtime.h, src/rose/init.h and src/util/multibit_build.cpp): the initial state is written from a plan with items of 8, 4, 2 and 1 bytes.

### vectorscan-105 — Reuse a table that already exists as part of another one
Lens: memory-layout · Source: Vectorscan
Principle: When constant tables are written to one block, look for the new content among what is there, whole or as a part. Return the old position if it is found.
Why it is faster: A smaller block means fewer cache lines and pages for the same data. The search is a build-time cost.
Applies elsewhere: Web / backend: Deduplicate configuration blocks by content. • Native / systems: Merge string constants that are suffixes of others. • Audio / DSP / graphics: Share loops that are parts of longer samples. • Embedded: Overlap constant tables in flash.
Watch out: Tables must be read-only and have the same alignment needs. The plain search is quadratic, so put an index in front for large blocks. Measured for this catalogue on a Ryzen 9 7900X: it saves space, not time: building with an index of blocks ran at 0.24-0.85x of a hash for whole equal tables, and without tables inside others the size is the same
Seen in Vectorscan: 10cda4cc33 2015-12-18 Added a cache of programs for this purpose at compile time. • beec5e59df 2016-05-27 Searches the list of written entries for the wanted sequence and keeps a cache for exact repeats; it "allows us to reuse more lookaround entries". • a2d2f7cb95 2017-02-16 Shares equal programs for anchored literals and removes repeated records. • a97cdba8cc 2017-08-09 Removes duplicates also among engines that need no stream state.

### vectorscan-115 — Serialise a sparse structure block by block, valid ones only
Lens: io · Source: Vectorscan
Principle: When a structure knows which of its blocks are valid, write the summary and then only those blocks, in order. The reader rebuilds the places from the summary.
Why it is faster: The size follows the content, and no general compressor has to run over empty memory. Both directions are a walk over set bits.
Applies elsewhere: Web / backend: Snapshot only the used pages of a cache. • Native / systems: Core dumps that leave out untouched pages. • Audio / DSP / graphics: Save only the used pattern slots of a project. • Embedded: Write only the changed sectors to flash.
Watch out: In this model blocks that are valid but empty are dropped as well, a simplification that is right only if "valid and zero" means the same as "not valid". Check the input length before expanding untrusted data. Measured for this catalogue on a Ryzen 9 7900X: if all blocks are valid it saves nothing; store and load ran at 0.82-0.95x then
Seen in Vectorscan: 952f0aad21 2017-02-14 Added functions that compress and expand the state of a stream. • 205a5bc98f 2017-05-08 Writes multi-level bit sets as a sequence of valid blocks; sets that are flat are copied, and an empty tree takes one word. • a847b4307a 2017-08-07 Made the functions available in the build with several processor versions.

### vectorscan-117 — Pack state by gathering only the bits that can be set
Lens: compression · Source: Vectorscan
Principle: If it is known for each word which bits can be on when it is saved, move just those bits together and write them. The same masks spread them out again on loading.
Why it is faster: Memory for each stream falls to the information it holds. Where the processor has gather and scatter instructions for bits, each word costs one instruction in each direction.
Applies elsewhere: Web / backend: Store a set of flags for each user without the unused ones. • Native / systems: Pack fields into page table entries. • Audio / DSP / graphics: Save switches of a patch as a bit string. • Embedded: Fit the state into a few backup registers.
Watch out: Without hardware support, gathering bits is slow, so measure. If a bit outside the mask is on, it is lost silently: assert this in tests. Measured for this catalogue on a Ryzen 9 7900X: it saves space, not time: with a hardware instruction for gathering bits, store and load ran at 0.53-0.85x
Seen in Vectorscan: 904e436f11 2015-10-20 Present in the import (src/util/state_compress.c and pack_bits.h): state words are compressed with a mask and stored with as few bytes as needed. • ace6cd15f2 2021-07-02 Uses the SVE2 bit deposit instruction for expanding words and loading compressed state.
