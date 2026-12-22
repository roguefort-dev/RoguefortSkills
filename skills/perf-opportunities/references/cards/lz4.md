# LZ4 — technique cards (38)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### lz4-NNN " lz4.md

### lz4-001 — Copy a repeating pattern by doubling the already-written span
Lens: algorithms · Source: LZ4
Principle: To repeat a pattern over a long range, copy everything written so far instead of one period at a time. Each round doubles the span, so a run of any length takes a logarithmic number of block copies until a size cap.
Why it is faster: Every round is an ordinary non-overlapping block copy, which the platform routine performs with its widest registers. Re-reading only the last few bytes just written would instead serialise on store-to-load forwarding.
Applies elsewhere: Web / backend: Building a large body from a repeated fragment, or padding a buffer with a multi-byte sequence. • Native / systems: Filling an array of structs with one initial value. • Audio / DSP / graphics: Tiling a texture row or looping a short sample into a long buffer. • Embedded: Repeating a test pattern over a large RAM area with the block-copy engine.
Watch out: Do not let the span grow without limit: past the L1 cache, re-reading a nearby span beats re-reading everything. A period of 0 would loop forever, so handle it first.
Seen in LZ4: 2a997d35c9 2026-10-17 The exact copy used near the end of a block copies the whole repeated pattern at each round instead of a byte loop: x16 for period 3, +20% for runs of zeros. The distance stops growing at 2 KB, because larger copies of just-written data were slower.

### lz4-002 — Hash a little more than the minimum key length when wide registers make it free
Lens: algorithms · Source: LZ4
Principle: An index keyed on the shortest acceptable match returns many poor candidates. Keying on one or two more bytes gives up a few of the shortest hits, and in exchange the candidates are longer and collisions are rarer.
Why it is faster: On a 64-bit machine, loading 8 bytes and masking to 5 costs the same as loading 4. A more specific key returns fewer false or barely useful candidates, so less time goes to verification and to emitting tiny items.
Applies elsewhere: Web / backend: Search-as-you-type or deduplication indexes: 5-grams instead of 4-grams when lists get too long. • Native / systems: Match finders, rolling dedupe, prefix hash indexes. • Audio / DSP / graphics: Audio fingerprints: combine one more peak in the key to cut false hits. • Embedded: Stay with the shorter key on 32-bit cores, where a wider multiply costs several instructions.
Watch out: For small inputs the shortest matches matter more: LZ4 uses the 4-byte hash with its 16-bit table. The load reads more bytes than the key, so stop indexing earlier, before the end of the buffer.
Seen in LZ4: 6c69dc176c 2015-03-30 On 64-bit CPUs the fast compressor multiplies a machine word by a 40-bit prime, so that 5 bytes enter the hash; titled "faster compression in 64 bits mode".

### lz4-004 — Try the successor of the previous hit before a full lookup
Lens: algorithms · Source: LZ4 · Also: zlib-ng
Principle: Repeated content tends to continue. After a hit, the most likely location of the next one is right after it, so test that place directly, and only search when it fails.
Why it is faster: One comparison against a known address replaces a hash computation and a table lookup, or a whole search. When the guess holds, it also gives a better answer than the most recent occurrence would.
Applies elsewhere: Web / backend: Cursors and pagination: check whether the next requested key follows the last one returned. • Native / systems: Finger search in sorted arrays and B-trees, last-hit caches in TLB-like structures. • Audio / DSP / graphics: Envelope or automation lookup: test the next segment before searching the breakpoint list. • Embedded: Sequential register maps and command tables: try index + 1 first.
Watch out: On random access it is one wasted, badly predicted branch per lookup. When the same key can occur in several places, the shortcut can return a different one from the search, so decide which is right.
Seen in LZ4: 15d69c39eb 2011-09-13 After each match, immediately tests the next position, without going back to the scanning loop. • 4b45bb5e32 2026-10-21 First tests the position that follows the previous occurrence of the last byte: a 4 KB page with a short dictionary goes from 1543 to 49 bytes, and silesia is 0.6% smaller at about 1% lower speed. • Also seen in zlib-ng (zlibng-003): b4f54caa 2026-10-12 After a match of maximum length, keeps testing the same distance with no hash lookup. • feda830a 2026-10-12 Applied the same continuation test to the fast and middle strategies.

### lz4-005 — Reject candidates by first checking the position that would make them better
Lens: algorithms · Source: LZ4 · Also: zlib-ng, libdeflate
Principle: When looking for the longest match, a candidate only helps if it also agrees just beyond the current best length. Test that spot first, before measuring anything from the start.
Why it is faster: Two loads and one comparison dismiss nearly every candidate, instead of a full comparison that runs through a prefix they all share. The better the current best, the more selective the test.
Applies elsewhere: Web / backend: Longest-prefix route or locale matching: compare the character after the best prefix first. • Native / systems: Best-fit and top-k scans: test the bound of the current k-th result before full scoring. • Audio / DSP / graphics: Motion search and nearest-neighbour: check the term most likely to exceed the best so far. • Embedded: Table searches with long common prefixes: compare the distinguishing byte first.
Watch out: It is a filter, not proof: candidates that pass still need the complete comparison. The byte at the best length must be readable, hence the stop when the best already reaches the limit.
Seen in LZ4: 8dfb9d6159 2012-05-13 The first high-compression search already tests the byte at the current best length before anything else. • 2b674bf02f 2018-02-11 Tests two bytes, the last one of the current best and the one after it, in one 16-bit comparison: about +1-2%. • Also seen in zlib-ng (zlibng-018): cdbc9002 2019-08-11 Moved the check of the first bytes into the same rejecting loop as the check at the end, following a Cloudflare change. • b0a34612 2020-07-25 Chose a 16-, 32- or 64-bit comparison according to the best length found so far. • 18ecfceb 2020-08-19 Precomputed base + offset, so each candidate needs one addition less. • 36f3c6dd 2026-08-05 Seeded the search floor with the length below which a match would be discarded anyway, so the prefilter rejects those too. Filtered data at level 9 became 12-41% faster. • d87a9f96 2021-06-14 Merged the search refinements of the fast_zlib project into the shared template. • Also seen in libdeflate (libdeflate-034): 6a982b7ac7 2014-12-27 The first import (hc_matchfinder.h): the chain search compares the four bytes that end at the first position beyond the best length, then the first four bytes, and only then runs the full comparison. • 19816c5e26 2022-01-01 Used the same filter for the second entry of each bucket in the new hash table search.

### lz4-006 — Stop the search when the result can no longer improve, and test that only when it changes
Lens: algorithms · Source: LZ4
Principle: If the quality of a result has a known maximum, reaching it ends the search. Put the test where the best value is updated, not in the loop condition, so that ordinary iterations do not pay for it.
Why it is faster: Candidates that tie with a perfect result defeat the usual quick rejection and are compared in full, which can turn a search quadratic on repetitive data. The early stop removes that case; placing the test in the rare update branch keeps one comparison and its registers out of the hot loop.
Applies elsewhere: Web / backend: Stop querying replicas or fallbacks once an exact match is returned. • Native / systems: Best-fit allocation: an exact fit ends the scan. Same for register allocation and scheduling heuristics. • Audio / DSP / graphics: Block matching: a zero-difference block ends the motion search. • Embedded: Antenna or gain selection: stop when the metric saturates.
Watch out: The result is only identical if ties never replace the current best. If a later equal candidate should win, for example a cheaper one, the early stop changes the output.
Seen in LZ4: 502b02b446 2026-10-13 Stops the chain search once a match reaches the maximum possible length: 8 MB of a two-byte pattern at level 12 goes from 23.9 s to 0.02 s with identical output. • ea619fe3ad 2026-12-09 Moves the test out of the loop condition to the place where the best length grows; with a specialised parser this gives +6.4 to +8.8% at levels 10-12 on an i7-9700K, +1.4 to +4.4% on Zen 4.

### lz4-007 — Treat a run of identical items as one candidate and jump over it
Lens: algorithms · Source: LZ4
Principle: Long runs create one nearly identical candidate per position. Recognise the run, measure it once, compute the best alignment arithmetically, and continue on its far side.
Why it is faster: Examining each start inside a run of length L costs L comparisons of up to L items. Measuring the run is one linear pass, and the best start follows from the two lengths, so a quadratic worst case becomes linear.
Applies elsewhere: Web / backend: Collapse identical consecutive log lines or events before searching or grouping. • Native / systems: Run-length-aware joins, regex engines on repeated characters, sparse bitmaps. • Audio / DSP / graphics: Skip silent stretches or flat spans as one unit in analysis and rasterising. • Embedded: Scan erased flash (all 0xFF) by blocks instead of byte by byte.
Watch out: Measuring runs costs time on data that only has short ones, so set a minimum length. Partial detection is worse than none: if the measured run stops at an artificial boundary, the search restarts inside it again and again.
Seen in LZ4: b9459faeb2 2017-10-08 High-compression search detects repeated patterns, measures them forwards and backwards, and jumps to the right place in the run. • 24b9c485db 2018-05-06 Records the length implied by the run directly and goes on to the chain that precedes it. • 7e97bf377d 2019-07-30 Follows a run across the boundary of an external dictionary: a slow fuzzer input drops from 12 s to 0.2 s. • e04b4e2a86 2026-12-03 Limits the analysis to runs of at least 24 bytes at levels 9-10, since short runs are common and cheaper to walk: level 9 is +6 to +18% on memory pages, +15 to +28% with a dictionary (Zen 4).

### lz4-008 — Search through the rarest feature of the target, not its first one
Lens: algorithms · Source: LZ4 · Also: zlib-ng
Principle: A match must contain every feature of the target, so any one of them can drive the enumeration. Choose the feature whose list is sparsest and verify the others on those few candidates.
Why it is faster: The work of a search is the number of candidates visited, and lists differ in length by orders of magnitude. A quick look at each list's density costs a few loads and can remove most of the visits.
Applies elsewhere: Web / backend: Inverted indexes and multi-tag filters: start from the shortest posting list. • Native / systems: Join ordering, set intersection, substring search keyed on the rarest byte. • Audio / DSP / graphics: Spatial queries: enumerate the least populated cell or axis. • Embedded: Message filters: match on the rarest identifier first.
Watch out: Choosing has a cost too. For shallow searches or very long targets the scan over features can exceed the saving, hence the restriction to deep levels and the accelerating step.
Seen in LZ4: 434ace7244 2018-05-03 Once a match is found, the search goes on along the chain, among all positions inside the match, whose next link jumps farthest. At level 12: calgary 4.3 to 9.0 MB/s, enwik7 10.2 to 13.3, silesia 4.0 to 8.7. • a4e918d7a6 2018-05-05 Enables it only for the optimal parser, the levels that search deeply. • 064adb2e8d 2019-07-31 Scans the match for the best chain with an accelerating step, so that long matches do not cost a full scan each time. • d3c23ca2e3 2026-10-12 Lets every improved match, even a short one, switch chains: attempts per search fall from 36 to 19 at level 12, with +7% speed there and +26% at level 11. • Also seen in zlib-ng (zlibng-002): d87a9f96 2021-06-14 Brought in the fast_zlib search by Konstantin Nosov, which switches to the most distant chain inside the match. • ef416b7e 2021-06-21 Split it into its own variant, so only the slow levels pay for the additional logic. • 435c787b 2026-09-04 Extended the offset search to the 4-byte hash of levels 7 and 8. Silesia on Apple M5: level 8 -26% geometric mean, level 7 -11% with 0.16% better ratio. • c69e75e9 2026-04-10 Fixed the offset used for one of the hash probes in this path, an off-by-two that had gone unnoticed.

### lz4-009 — Skip the expensive step at states that a cheaper neighbour already dominates
Lens: algorithms · Source: LZ4
Principle: In a forward dynamic program, an expensive expansion is only worth it from states that can lead to a better solution. If the next state is reachable at no greater cost, whatever starts here can start there instead.
Why it is faster: Expanding a state means a search costing hundreds or thousands of steps, while comparing two costs already in memory is almost free. The test removes most expansions, because inside a good match every position has the same cost.
Applies elsewhere: Web / backend: Query planners and route search: do not expand partial plans dominated by one already kept. • Native / systems: Text layout, segmentation, register allocation and other shortest-path style passes. • Audio / DSP / graphics: Rate-distortion decisions in encoders: skip modes when a cheaper neighbour covers the same block. • Embedded: Energy-aware schedulers: prune states with both higher cost and less progress.
Watch out: It is exact only if moves from the skipped state are also available from its neighbour. With a minimum jump length, as in LZ4, it becomes a heuristic that loses a little quality: measure how much.
Seen in LZ4: 890c0553d0 2017-11-03 The optimal parser skips the match search at a position when the next one costs no more; the highest level uses a stricter rule to lose fewer opportunities. • d3c23ca2e3 2026-10-12 Drops that stricter rule: it cost about 10% of speed at level 12 for about 0.004% of size.

### lz4-014 — Cap the output of a speculative transform at the size where it stops being useful
Lens: laziness · Source: LZ4
Principle: A transform that is only kept if it shrinks the data should receive an output limit of just under the input size. It fails as soon as the limit is reached, and the original data is used instead.
Why it is faster: Incompressible data stops early instead of being processed completely and then thrown away. The limit also bounds the output buffer and guarantees that the result never grows beyond a small header.
Applies elsewhere: Web / backend: HTTP response compression: stop when the body does not shrink, and send it as is. • Native / systems: Compressed pages in databases and swap, speculative delta encoding. • Audio / DSP / graphics: Lossless audio and image blocks with a "verbatim" mode. • Embedded: Radio packets: send raw when encoding would not save a slot.
Watch out: The encoder must check its limit cheaply and never write past it. The receiver needs an explicit raw flag. Input that only compresses near its end may be given up too soon if the check is stricter than the real limit. In our benchmark the limit saved no time by itself; the sure benefit is the bounded output.
Seen in LZ4: eac83cd850 2014-09-09 Each frame block is compressed with a capacity of the block size minus one, and stored uncompressed with a flag when that fails. • a586208597 2014-09-12 Applies the same to the shorter last block in auto-flush mode.

### lz4-015 — Skip saving state for a successor that will not come
Lens: laziness · Source: LZ4
Principle: Streaming code saves its history after each unit for the benefit of the next. When the end is already visible, or when the caller promises to keep the data in place, that save is wasted.
Why it is faster: The save copies up to a full window whatever the size of the unit. For small units it can cost as much as the real work. Peeking at the next header is a single load.
Applies elsewhere: Web / backend: Do not persist a session or cursor after the final page has been sent. • Native / systems: Skip buffer compaction, checkpoints and look-ahead refills at end of stream. • Audio / DSP / graphics: Do not store filter or reverb tails for a voice that has just ended. • Embedded: Skip saving context before a planned reset.
Watch out: Only skip when the end is certain. If the marker has not arrived yet, save as usual. With caller-owned history, buffers that are freed or reused too early lead to corrupted output rather than an error.
Seen in LZ4: bd704cf70a 2014-09-13 Lets the caller declare its input stable: the last 64 KB are then no longer copied for the next block. • 8e3d272456 2026-10-29 Skips the save when the end mark directly follows the block: decoding with a dictionary drops from 3.16 to 1.57 us for 4 KB frames and from 6.91 to 5.37 us for 16 KB.

### lz4-018 — Choose between clearing and reusing a table from the job size
Lens: amortization · Source: LZ4
Principle: Reusing a dirty table is free up front and costs something per lookup; clearing has a fixed cost and makes each lookup cheaper. Measure where the lines cross and express the threshold relative to the table size.
Why it is faster: Clearing is a streaming store at tens of bytes per cycle. Rejecting leftovers is a badly predicted branch per lookup. A few hundred lookups are enough to pay for clearing 16 KB, far earlier than intuition suggests, and the break-even moves with the table size.
Applies elsewhere: Web / backend: Reused scratch maps in request handlers: clear when the request is large, use epochs when small. • Native / systems: Pooled hash tables, bitsets and allocators' free maps. • Audio / DSP / graphics: Clear the whole mix or depth buffer when most of it will be touched, otherwise only dirty tiles. • Embedded: Block-erase versus selective update of a RAM table.
Watch out: The threshold is a measurement, not a constant of nature: express it in terms of the table size, and measure again when that becomes configurable. Always clearing cost 49% on 64-byte frames in one of these commits.
Seen in LZ4: 96ac8d0600 2026-10-09 Lowers the clearing threshold from a fixed 4 KB to 1/16 of the table size: +4 to +28% on 1-3 KB inputs with the default 16 KB table, and more with a 4 KB one. • e13b541638 2026-10-09 Applies it to new streams: +16 to +94% between 1 and 64 KB on silesia and enwik9. • 4b7fd5d5c8 2026-10-09 Frames with linked blocks always start from a cleared table, faster except for tiny frames.

### lz4-020 — Pack several small results into one buffer before handing it to the next stage
Lens: amortization · Source: LZ4
Principle: If each item passed between threads or to the system costs the same whatever its size, let small results share a buffer up to a limit, with a short list that describes the slices inside.
Why it is faster: A hand-off costs a lock, a wake-up and often a system call. Tiny items make that cost dominate. A cap on the shared buffer keeps it inside the cache and bounds the added delay.
Applies elsewhere: Web / backend: Coalesce small responses, log lines or messages before a flush or publish. • Native / systems: Vectored writes, group commit, batched channel sends. • Audio / DSP / graphics: Batch small draw calls or event packets into one submission. • Embedded: Combine sensor readings into one radio frame.
Watch out: An incomplete batch must be flushed at the end, before an error is reported, and when the source goes idle. Without a time limit, batching trades latency for throughput.
Seen in LZ4: 5a5e9db9de 2026-12-13 Multithreaded decompression packs consecutive small frames into shared output buffers of up to 512 KB, with a list of slices for the hashing thread; a single slice is stored inline to avoid an allocation.

### lz4-022 — Record resume points at a minimum spacing while reading, to make backward seeks cheap
Lens: caching · Source: LZ4
Principle: A stream that can only be decoded forwards still has places where decoding can restart. Remember them while passing, at least a fixed distance apart, and start a backward seek from the closest one.
Why it is faster: Without them, each backward seek decodes everything from the beginning. With one point per span, the cost of a seek is bounded by the span plus one block, and memory stays proportional to the length divided by the span.
Applies elsewhere: Web / backend: Pagination tokens every N rows; snapshots in event sourcing. • Native / systems: Sparse indexes over logs and compressed columns, undo checkpoints, line-number indexes. • Audio / DSP / graphics: Seek tables for variable-bitrate audio, key frames in video and animation. • Embedded: Checkpoint positions in long flash logs to shorten the scan at boot.
Watch out: A point must hold everything needed to restart, which can be large. Streams whose blocks depend on earlier data have few valid points. Many points call for a binary search instead of the linear one shown.
Seen in LZ4: c137d7b949 2026-10-13 Adds seeking within compressed files: starts of frames, and of blocks in frames with independent blocks, are recorded while reading, at least 1 MB of decoded data apart.

### lz4-028 — Peel the first iteration out of a loop that usually runs once
Lens: branching-fast-paths · Source: LZ4
Principle: When a loop most often ends at its first test, write that first step as straight code with its own branch, and keep the loop for the rest. The rare long case still works; the common case never enters the loop.
Why it is faster: A loop branch shares one predictor history between "is the first step enough?" and "does the run go on?", two questions with different statistics. A separate first branch gets its own prediction, and the compiler can lay out the common exit as a fall-through.
Applies elsewhere: Web / backend: Varint decoding, retry loops and tokenizers where the first attempt nearly always succeeds. • Native / systems: Hash-table probing: test the home slot inline, loop only on a collision. • Audio / DSP / graphics: Iterative solvers and envelope followers that usually converge in one step. • Embedded: Polling a status register: check once in line before entering the wait loop.
Watch out: It duplicates the loop body, so keep the body small. If the first step is not special in the real data, it only adds code and one more branch.
Seen in LZ4: d51f046628 2017-11-06 Separates the first word comparison of the match-length count from its loop "to get dedicated prediction": 3-4% faster compression. • 629ba802c8 2023-11-09 Peels the first extension byte of a variable-length integer and returns directly when it is not 255.

### lz4-029 — Select between two memory regions with a conditional move
Lens: branching-fast-paths · Source: LZ4 · Also: zlib-ng
Principle: When an index falls unpredictably into one of two regions, compute the base address with a data selection and do one load, instead of branching to two copies of the code. Express the offset relative to the boundary so that both cases share it.
Why it is faster: A branch that alternates at random costs a pipeline flush each time it is wrong. A conditional move costs about a cycle always, and leaves a single load that later work can overlap with. It gives up speculation: the load must wait for the comparison.
Applies elsewhere: Web / backend: Merging two sorted pages or tiers, where the winner is close to random. • Native / systems: LSM memtable versus block reads, ring buffers in two segments, small-buffer strings. • Audio / DSP / graphics: Reading a delay line that is split across the wrap point. • Embedded: Choosing between two calibration tables by a sign bit.
Watch out: When the outcome is predictable, the branch is better: the same commit lost 5 to 5.7% at 1-4 MB blocks, where the older region is out of reach, until a later one left that loop early. Clang already compiled the branch as a selection, so check the generated code of every compiler in use.
Seen in LZ4: 62659684a5 2026-10-27 Candidates alternate between dictionary and current block; with gcc the branch missed 0.26 times per byte at 16 KB against 0.11 without a dictionary. Selecting the pointer: 300 to 387 MB/s at 4 KB, 292 to 395 at 16 KB, 377 to 421 at 64 KB. • badbee0019 2026-12-15 Same selection in the decoder's 18-byte copy, rejecting only the few positions that straddle the boundary. • Also seen in zlib-ng (zlibng-020): dd9789fc 2026-11-27 Rewrote the distance-code lookup this way: conditional move for the index, then one load.

### lz4-030 — Skip a validity check on the path whose own condition already implies it
Lens: branching-fast-paths · Source: LZ4 · Also: hashbrown
Principle: A fast path often tests something stricter than the general validity rule. Test it first and run the validity check only on what falls through, instead of validating every item up front.
Why it is faster: A check that never fails is well predicted but still costs its instructions, a branch-predictor slot and a live bound on every item. Moved behind the fast path, it runs only for the minority of items that need it, with the same guarantees.
Applies elsewhere: Web / backend: Validate a request fully only when the cached, already-validated form does not match. • Native / systems: Pointer or handle checks: a hit in the current arena proves validity, only misses need the registry. • Audio / DSP / graphics: A buffer index inside the current block needs no wrap or range test. • Embedded: A value inside the normal band needs no separate sensor-fault test.
Watch out: Write the implication down as an assertion: a later relaxation of the fast condition silently removes the check. Nothing derived from an unchecked value may be used before one of the two tests. In a hash probe, a group without any reusable slot has no empty slot either, so nest the stop test.
Seen in LZ4: 64b5917736 2019-05-31 The first version of the fast loop checked every offset: 1,055,885 checks on dickens against 34,959 in the previous release. The check is moved after the fast path, and before the length extension that also depends on it. • Also seen in hashbrown (hashbrown-025): d021052c11 2025-02-27 "Skip match_empty after failed to find a insert slot in group": the change log lists it as an optimised insertion path.

### lz4-032 — Order the tests so that the predictable, selective one comes first
Lens: branching-fast-paths · Source: LZ4
Principle: When a candidate must pass several independent tests, start with the one that settles nearly every case the same way, even if it looks more expensive, and leave the coin-flip test for the few survivors.
Why it is faster: What a test costs is mostly its mispredictions. A distance test that fails half the time flushes the pipeline again and again, while a content comparison that almost always fails is nearly free. Once it runs first, the unpredictable one is evaluated only on real hits.
Applies elsewhere: Web / backend: Filter by the rare tag before the timestamp range that half the rows satisfy. • Native / systems: Broad-phase collision, tombstone checks, bloom-filter hits: reorder by predictability, not by instruction count. • Audio / DSP / graphics: Reject silent or masked items before testing their time window. • Embedded: Test the message identifier before the freshness counter.
Watch out: The reordered test must be legal to run on candidates the other one would have refused: reading a stale pointer is a bug, not an optimisation. The commit also found that code placement could hide the gain (-5% to +5%) until branches were aligned.
Seen in LZ4: 0621497b99 2026-10-26 Compares the candidate before checking its distance, when every candidate is known to lie within the input: level 1 is +0.7 to +6.6% over 12 compilers on an i7-9700K (average +3.7%) and +0.4 to +6.2% on Zen 4. • a3fefb733c 2026-11-29 Extends the order to linked blocks, after making every candidate readable: +2.9 to +4.1% on the i7-9700K, +2.2 to +2.5% on Zen 4.

### lz4-034 — Decide the end-of-input branch before loading the data it guards
Lens: cpu-microopt · Source: LZ4
Principle: If a check depends only on the read position, put it ahead of the load whose value it does not need. The processor can then resolve the branch from registers while the load is still in flight.
Why it is faster: A branch placed after the load and the field extraction sits behind them in program order, and is often merged with conditions that do need the loaded value. Tested first, it is resolved early from two registers, and the paths behind it need no further end test.
Applies elsewhere: Web / backend: Stream parsers: compare the cursor with the refill mark before reading the next tag byte. • Native / systems: Interpreters and codecs with a "near the end" exit: take it from the pointer, not after decoding the opcode. • Audio / DSP / graphics: Ring-buffer readers: test the remaining count before touching the sample. • Embedded: Check a DMA index register before reading the descriptor it points to.
Watch out: The exit is taken slightly earlier, so the careful path must accept every item the fast path now refuses, including those that would have fitted. In our benchmark it tied with the plain order.
Seen in LZ4: 93e8b693f4 2026-03-19 Moves the end-of-stream test of the decoder's fast loop before the use of the token's fields; +2 to +6% per silesia file on Neoverse-V2.

### lz4-036 — Issue the next pointer load before working on the current node
Lens: cpu-microopt · Source: LZ4
Principle: If the next address is already known, or will almost certainly be needed, load it before the comparison that decides whether to use it. The two cache accesses then overlap instead of queueing behind a branch.
Why it is faster: An out-of-order core runs independent loads in parallel, but a load written after a hard-to-predict branch is often started late or thrown away. Starting it first turns two latencies in sequence into roughly one. The cost is a load that is sometimes unused.
Applies elsewhere: Web / backend: Fetch the row and its likely follow-up key in one round trip instead of two dependent ones. • Native / systems: Linked lists, hash chains and tree descents over data larger than L1. • Audio / DSP / graphics: Read next-voice parameters while the current voice is being mixed. • Embedded: Start the next DMA or flash read before processing the current block.
Watch out: The early load must be safe to perform even when its result is unused, so the node has to be valid at that point. It takes memory bandwidth and a register; on structures that fit in L1 there is little to win.
Seen in LZ4: e8d1e99112 2011-09-15 Keeps the scan one step ahead: the hash of the next position is computed before the current candidate is compared. • d272d61324 2026-12-08 Reads the next chain distance at the top of the match search, as the 128 KB chain table and the 64 KB window exceed the L1 cache: +0.4 to +6.0% on an i7-9700K, +1.0 to +6.5% on Zen 4. • ec3fe4ccc1 2026-12-10 Computes both hashes and loads both 64 KB tables together, although the second is only used when the first fails.

### lz4-037 — Fold several validity conditions into one precomputed lower bound
Lens: cpu-microopt · Source: LZ4
Principle: If a range check combines terms that are constant for the whole loop, compute one bound before the loop, with an extreme value for "always valid", and compare once per item.
Why it is faster: Each extra term costs an instruction and, worse, a live register in a loop that is short of them. One comparison against one precomputed value also fuses into a single compare-and-branch.
Applies elsewhere: Web / backend: Pagination, time-window or tenant filters: derive one minimum key per request. • Native / systems: Garbage-collector and arena checks: one threshold address instead of two range tests. • Audio / DSP / graphics: Voice or particle culling: one precomputed distance instead of several conditions. • Embedded: Combine "enabled" and "limit" into a limit of 0 or its maximum.
Watch out: Computing the bound must not wrap: the original first rules out buffers located at very low addresses, where subtracting would pass zero. The bound must be recomputed whenever a term changes.
Seen in LZ4: badbee0019 2026-12-15 External-dictionary decoding validates each match address with one unsigned comparison against a floor computed once, which is 0 when the dictionary covers the whole reachable distance; the commit notes that no register is then needed for the dictionary size.

### lz4-039 — Merge the bounds of parallel cursors into one before the loop
Lens: cpu-microopt · Source: LZ4
Principle: When two cursors move in step, each with its own limit, whichever is closer decides. Compute that single limit up front and compare one counter.
Why it is faster: It removes one comparison and branch per iteration and frees the registers holding the second limit. The minimum is computed once.
Applies elsewhere: Web / backend: Zipping two arrays: loop to the shorter length, computed once. • Native / systems: Copy loops bounded by both source and destination space. • Audio / DSP / graphics: Mixing loops limited by both remaining input and output frames. • Embedded: Transfers bounded by FIFO space and remaining bytes: take the minimum first.
Watch out: Both limits must be constant during the loop. Take the differences in a signed type wide enough for the largest buffer.
Seen in LZ4: d3a13397d9 2018-02-11 Backward match extension compares its offset with one precomputed minimum instead of testing two pointers; the commit reports about +1% for the high-compression mode.

### lz4-040 — Emit a run of constant bytes with wide stores and one division
Lens: cpu-microopt · Source: LZ4
Principle: When a loop emits one constant byte per fixed amount of a value, such as an escape-coded length, write several constants at a time and compute the count and the remainder arithmetically.
Why it is faster: It replaces one store, one subtraction and one hard-to-predict exit per output byte by a single wide store and a division by a constant, which compiles to a multiplication. The store may write a few constants too many; the final byte and the next item overwrite them.
Applies elsewhere: Web / backend: Padding and indentation in text output: copy from a constant block, then advance by the count. • Native / systems: Unary and escape codes, varint continuation bytes, zero padding to alignment. • Audio / DSP / graphics: Fill whole spans with silence or a flat colour in vectors, then fix the last partial one. • Embedded: Emit preambles and stuffing bytes by words where unaligned stores are allowed.
Watch out: The unconditional first store needs room even when the run is empty. If typical runs are zero or one byte long, the simple loop is just as good. In our benchmark the simple loop was 1.2 to 2.2 times faster for short runs.
Seen in LZ4: 8938e10742 2016-06-29 Rewrites the match-length extension of the fast compressor in this form; titled "minor compression speed improvement".

### lz4-046 — Expand a short repeating pattern once in a register, then only store
Lens: simd · Source: LZ4 · Also: zlib-ng
Principle: A copy whose source is a few bytes behind its destination just repeats a small pattern. When the period divides the register width, build one register of the pattern and store it repeatedly instead of reading back what was just written.
Why it is faster: The naive copy forms a chain: every load waits for the store before it, and a load wider than that store cannot even be forwarded. A register-only pattern removes the loads entirely, leaving independent stores that the core can issue back to back.
Applies elsewhere: Web / backend: Fill a buffer with a delimiter or default record by repeating a prepared word. • Native / systems: Run-length decoding, memset-like fills of 2- or 4-byte elements, bitmap expansion. • Audio / DSP / graphics: Solid spans and two-pixel dither patterns: replicate into a vector, then store. • Embedded: Fill display lines or DMA buffers with a repeated 16-bit colour using 32-bit stores.
Watch out: Periods that do not divide the register width (3, 5, 6, 7) need another method, such as advancing by the largest multiple that fits. The last store overshoots, so a margin is required.
Seen in LZ4: 75fb878a90 2019-01-28 Offsets 1, 2, 4 and 8 fill an 8-byte value and store it in a loop; the commit puts byte runs at about 2-4x faster than before, since it avoids both the blocked load and the loads themselves. • Also seen in zlib-ng (zlibng-045): 49a6bb5d 2022-02-21 Repeats the bytes as often as they fit in a vector and advances by whole periods. Up to 60% and more on a highly compressible PNG. • ef0cf5ca 2022-04-10 Built the pattern with a permutation table indexed by distance, a large gain for long runs and no measurable cost elsewhere. • 1bcd15ea 2022-06-02 Same tables on NEON, with a vast improvement reported for very long runs. • fe8b3cf0 2017-02-27 Special-cased distance 1 as a memory fill, because it dominated the measured distances in PNG data (1,009,001 of the copies; the next was 64,500). 20% faster. • 969a2997 2026-05-10 Corrected the assumption that the library fill is always best: a broadcast store beats it for short lengths, by 29-58% on AVX-512, 15-26% on AVX2 and 33% on NEON at length 8. • 636f6b7f 2026-09-08 Fixed a duplicated condition so that a distance equal to the chunk size also takes this path, 5% faster for 16-byte periods.

### lz4-047 — Raise stale entries in one vectorised pass so that the main loop needs no staleness test
Lens: simd · Source: LZ4
Principle: If an index may hold entries that are too old to use, sweep it once and replace them by a harmless value: readable, yet still rejected by a test the loop performs anyway. The per-lookup guard disappears.
Why it is faster: A sweep is a straight loop of maximum operations, which the compiler vectorises, at a few entries per cycle and with no misprediction. The guard it removes sat in the hottest loop, once per lookup. The trade pays once the number of lookups is large compared with the table.
Applies elsewhere: Web / backend: Purge expired entries of a cache snapshot once per batch rather than testing expiry per lookup. • Native / systems: Weak-reference and entity tables: compact once per frame, then iterate without liveness tests. • Audio / DSP / graphics: Clamp a whole parameter buffer before the inner loop instead of clamping per sample. • Embedded: Sanitise a table in RAM once at start-up, then trust it.
Watch out: The sweep costs time proportional to the table, not to the work, so it needs a size threshold. The neutral value has to fail a test that still exists; if that test is removed later, stale entries come back to life.
Seen in LZ4: 4db6b03fce 2014-05-20 Earlier use of a whole-table pass: positions are rescaled in one loop when stream offsets grow too large, instead of handling overflow at each lookup. • a3fefb733c 2026-11-29 For inputs of at least twice the table size (32 KB by default), entries older than the guaranteed 64 KB of history are raised to its start. They remain out of reach, so the output is unchanged, and candidates can be compared directly.

### lz4-048 — Use narrower table entries when the input is small enough to allow it
Lens: memory-layout · Source: LZ4
Principle: If every position in the input fits in 16 bits, store 16-bit entries and use the same memory for twice as many slots. Select the variant once per job, from its size.
Why it is faster: Table memory is limited by the cache, not by the address space. Halving the entry doubles the number of slots in the same cache lines, which means fewer collisions, better hits and an equal load cost. Distance tests also vanish when no position can be out of range.
Applies elsewhere: Web / backend: Short-lived indexes over a page of results: 16-bit row numbers instead of object references. • Native / systems: Per-block indexes in databases, small graphs, string tables under 64 K entries. • Audio / DSP / graphics: 16-bit vertex indices for small meshes. • Embedded: 8-bit links when a pool has fewer than 256 nodes.
Watch out: The size limit must be checked in one place: a single position above 65535 wraps silently and points to wrong data. Two code paths also mean two sets of tests.
Seen in LZ4: da9037238c 2011-09-29 Adds a special mode for inputs of up to 64 KB with 16-bit entries and one more hash bit, which "improves both compression ratio and speed". • 27efcd4d45 2013-08-12 Merges the variants into one source function specialised on the table type.

### lz4-049 — Store links as short distances in a ring sized to the window
Lens: memory-layout · Source: LZ4
Principle: If only the last W items can ever be referenced, a chain needs no absolute positions: store, in a ring of W entries, how far back the previous item with the same key lies. A clamped maximum distance marks the end.
Why it is faster: Distances within a 64 K window fit in 2 bytes, half the size of an absolute 32-bit position, and the ring keeps memory constant whatever the stream length. Smaller, denser links mean fewer cache misses when walking a chain.
Applies elsewhere: Web / backend: Session or event histories with a sliding window: per-key back-links in a fixed ring. • Native / systems: Time-series blocks, undo logs, LZ match finders, intrusive lists in a pool. • Audio / DSP / graphics: Linking the last grains or notes of the same pitch in a ring of recent events. • Embedded: Two-byte or one-byte links in statically allocated queues.
Watch out: An entry is only meaningful while its position is inside the window, so test the distance before reading the link. The heads must start far enough in the past, so that the first delta is clamped. It saves memory, not time: up to 13% slower in our benchmark when everything fits in cache.
Seen in LZ4: 8dfb9d6159 2012-05-13 The high-compression mode enters the main repository with a chain table of 65536 16-bit deltas, indexed by the position modulo 64 K and clamped to the maximum distance.

### lz4-051 — Copy a small input next to its history so that one contiguous loop suffices
Lens: memory-layout · Source: LZ4
Principle: Working with history in one buffer and new input in another needs a two-region loop. If the input is small, copy it directly behind the history and use the contiguous version.
Why it is faster: A short copy is far cheaper than choosing a region at every reference. If the data had to be saved as history afterwards anyway, the copy is not even additional: it only happens earlier.
Applies elsewhere: Web / backend: Parsers of chunked streams: append the chunk to the carried-over tail, and parse one buffer. • Native / systems: Tokenizers, LZ codecs and regular-expression engines working across buffer boundaries. • Audio / DSP / graphics: FIR and delay lines: state followed by the new block in one linear array. • Embedded: Linearise a wrapped ring buffer before running a fixed-point filter.
Watch out: It only pays for small inputs; beyond the window size, work in place and switch loops when history is out of reach. The buffer needs room for the history plus the largest such input, and a policy for sliding it.
Seen in LZ4: ec487d3265 2022-08-11 Decoding linked blocks favours the contiguous form: decompressing enwik9 with 64 KB blocks goes from 0.89 s to 0.52 s. • bd8782c339 2026-10-28 Copies small auto-flushed updates behind the saved history: 1 KB updates of silesia are 13% smaller and 50% faster at level 1. • fa8cf34320 2026-12-14 Extends it to all linked updates of up to 64 KB: +12 to +21% on silesia, +32 to +57% on incompressible data, with no more copying than before.

### lz4-052 — Expand in place by loading the input at the end of the output buffer
Lens: memory-layout · Source: LZ4
Principle: Put the compact input at the end of a buffer slightly larger than the result, and expand forwards from the beginning. The writer never catches up with the reader if the format bounds its worst-case local expansion.
Why it is faster: One buffer replaces two, which halves peak memory and touches fewer cache lines and pages. The required margin follows from the format: how far the encoded form can exceed the decoded one over any suffix, plus any over-copy.
Applies elsewhere: Web / backend: Unpack cached or transferred blobs without a second allocation. • Native / systems: Loading compressed assets, pages or executables with a tight memory budget. • Audio / DSP / graphics: Widening 16-bit samples to float in one buffer: start with the input at the end. • Embedded: Unpack a firmware image or configuration in RAM that barely exceeds the unpacked size.
Watch out: An underestimated margin corrupts silently, on rare inputs only. The formula was revised twice here, so prove it from the format and test the worst case. A decoder that over-copies needs that amount added, and invalid input must not break memory safety.
Seen in LZ4: b17f578a91 2019-05-29 Documents in-place decompression and adds macros for the buffer size and margin. • 676d46df27 2019-05-30 Makes the margin proportional to the input size, to cover the local expansion of incompressible data. • 3d5c810178 2026-11-13 Enlarges the constant part from 32 to 65 bytes, the exact bound once the decoder copies 64 bytes at a time.

### lz4-053 — Do not initialise memory that another table guards
Lens: allocation · Source: LZ4
Principle: If a location is always written before anything can lead to it, its initial contents are irrelevant. Clear only the entry points, such as list heads or counts, and leave the bulk as it is.
Why it is faster: Clearing touches every cache line and faults in every page of memory that a small job may never use. Skipping it saves the writes, the cache pollution and, on fresh memory, the page faults.
Applies elsewhere: Web / backend: Unzeroed buffer allocation in runtimes that offer it, for buffers that are filled completely. • Native / systems: Sparse sets, arena nodes, adjacency lists, hash chains. • Audio / DSP / graphics: Voice and particle pools: reset the active count, not the pool. • Embedded: Keep large work buffers in a no-init section to shorten start-up.
Watch out: The guarantee has to hold on every path, including shared or attached states, one of which had to be changed here. Memory checkers will report reads that depend on it, and leftover contents must never reach the output.
Seen in LZ4: efc419a6d4 2018-01-26 Replaces zeroing allocations by plain ones where the memory is initialised later anyway. • bdd7af6f71 2018-04-04 Clears only the hash table of working contexts when offsets restart, not the chain table. • cedf9cd57f 2022-09-07 Allocates the frame buffer without zeroing it, and keeps it for the next frame. • 7c44563ea1 2026-12-14 Stops initialising, and for level 2 copying, the 128 KB chain table: +7 to +79% on 0.5-4 KB blocks on an i7-9700K; on cold pages +34 to +65%, with 124 KB less resident memory and 32 fewer page faults.

### lz4-057 — Make a sequential stream parallel by priming each segment with the preceding window
Lens: concurrency · Source: LZ4
Principle: If the state at any point depends only on the last W items, a segment can start anywhere: rebuild its state from the W items before it, and then process the segment. Adjacent segments no longer wait for each other.
Why it is faster: The dependency chain through the whole stream is replaced by a short warm-up per segment. With segments much longer than the window, the duplicated work is small and the speed-up is nearly linear.
Applies elsewhere: Web / backend: Moving averages, session windows or deduplication over partitions, with an overlap of one window. • Native / systems: Parallel LZ compression, stencil and convolution chunks, lexers restarted from a safe point. • Audio / DSP / graphics: FIR filters exactly, IIR filters approximately, with a warm-up as long as the decay. • Embedded: Split a scan between two cores with overlapping ranges.
Watch out: It is exact only when the memory is really finite. In compression the output changes slightly, so fix the segment size, independently of the thread count, or the results will vary between machines. Small segments drown in warm-up.
Seen in LZ4: ed4d7d19bd 2024-07-08 Lets linked blocks (-BD) use several threads: each job first compresses the 64 KB before it into a scratch output, only to fill its tables, and then its own data. • 59dd8551e4 2026-11-24 Uses jobs of 512 KB; restarting each with 64 KB of history costs little compression, 0.014% in the case given.

### lz4-058 — Start workers only when a job finds all existing ones busy
Lens: concurrency · Source: LZ4
Principle: The requested thread count is an upper limit, not a target. Begin with none, and add one when a submitted job finds nobody idle, together with the memory that worker needs.
Why it is faster: Creating a thread costs tens of microseconds, plus its stack and its working state. Short inputs finish before most of the workers would have had anything to do. Growing on demand makes the cost follow the real load.
Applies elsewhere: Web / backend: Connection pools, lambda-style workers and thread pools with a zero core size. • Native / systems: Libraries called with "use all cores" on inputs of unknown size. • Audio / DSP / graphics: Background asset decoders: a second worker only if the queue backs up. • Embedded: Create optional tasks at first use to save their stacks.
Watch out: The first jobs see start-up latency, so services with strict deadlines may prefer to warm up in advance. Creation can fail later, in the middle of the work: continue with the workers that exist.
Seen in LZ4: 196e7dbb55 2023-12-30 Creates the thread pools only when a file needs them: many small files go from 5.5 s to 4.5 s. • 1ecbddd7d6 2026-10-25 Starts library workers, their states and the output buffers on demand: 10 MB with a limit of 128 uses 10 threads and 10 MB instead of 128 threads and 259 MB. • 6d5ee52af8 2026-11-21 Creates the hashing thread only for a frame that exceeds one output buffer, so that small files do not each create one.

### lz4-060 — Give a sequential stage its own thread next to the parallel one
Lens: concurrency · Source: LZ4
Principle: Some stages must see the data in order, such as a stream checksum, and cannot be split. Run such a stage on a dedicated thread, in parallel with the stages that use the same buffers, and release a buffer when all its users are done.
Why it is faster: On the coordinating thread, the serial stage delays the feeding of the workers, so it limits throughput however many there are. On its own thread, it only limits throughput when it is itself the slowest stage.
Applies elsewhere: Web / backend: Hash or audit uploads on a separate worker while they are being stored. • Native / systems: Write-ahead logging, encryption MACs, index building next to data writing. • Audio / DSP / graphics: Meter or loudness analysis on a separate thread, sharing read-only blocks. • Embedded: Let the CRC peripheral run over a buffer while the CPU encodes it.
Watch out: It uses one more core, and it shares buffers: they must be read-only until the last user is done. Keep a fallback that does the stage inline if the thread cannot be created.
Seen in LZ4: bbe8819b58 2026-11-18 Decompression checks the content checksum on its own thread, in parallel with writing the same buffer. • 5390ffb250 2026-11-19 Compression hashes the jobs in order on a dedicated thread; a job is complete once it is both compressed and hashed.

### lz4-061 — Derive the worker count from a memory budget by searching a cost model
Lens: concurrency · Source: LZ4
Principle: Each worker brings buffers and state, so on machines with many cores the core count is a poor default. Write a function that estimates the memory for w workers and take the largest w within the budget.
Why it is faster: Paging, or simply overflowing the shared cache, costs far more than the last few workers bring. As the estimate only grows with w, a binary search finds the limit in a few evaluations, whatever the shape of the formula.
Applies elsewhere: Web / backend: Worker processes per container: derive them from the memory limit, not only from CPUs. • Native / systems: Parallel sorts, builds and compactions with a memory cap. • Audio / DSP / graphics: Number of simultaneous decode streams or render threads for a given memory pool. • Embedded: Number of connections or tasks from the free heap at start-up.
Watch out: The estimate must follow the code, so test it against real usage when buffers change. Inside containers the detected core count can be wrong. If even one worker exceeds the budget, run with one and say so.
Seen in LZ4: bfd8019c02 2026-10-19 Limits the automatic number of workers by a budget (4 GB, or 1 GB on 32-bit systems) estimated from job slots, buffers and states, and by the number of jobs in the file: 3 threads for 10 MB on a 166-core machine instead of 145. • ee46a25d18 2026-11-19 Leaves one core plus a quarter of the others to the rest of the system by default.

### lz4-064 — Hand work to others before doing your own share of the bookkeeping
Lens: scheduling · Source: LZ4
Principle: When a thread has both something to delegate and something to do itself, delegate first. The two then run at the same time instead of one after the other.
Why it is faster: Work that waits behind the producer's own task adds that task's duration to its latency. Swapping two statements costs nothing and starts the workers earlier by exactly that amount.
Applies elsewhere: Web / backend: Send the downstream request, then write the audit log or metrics. • Native / systems: Issue the read-ahead before processing the current page. • Audio / DSP / graphics: Submit GPU commands before CPU-side statistics. • Embedded: Start the DMA transfer, then update counters and prepare the next buffer.
Watch out: After submission, the job belongs to the worker: the remaining task may only touch data that nobody modifies. Decide what happens if the bookkeeping fails once the work is already under way.
Seen in LZ4: 1977272d01 2026-10-26 Submits a full job before hashing its last piece, so that the workers start while the calling thread hashes; the output is unchanged.

### lz4-065 — Process the complete items of an unfinished block as they arrive
Lens: scheduling · Source: LZ4
Principle: Waiting for a full block delays the first result by the time it takes to receive it. If the content consists of small self-contained items, process those already complete and keep the unfinished one for the next arrival.
Why it is faster: Reception and processing overlap instead of taking turns, so the time to the first byte depends on the item size, not on the block size. A processor that can stop by itself in front of an incomplete item needs no separate scan to find the boundary.
Applies elsewhere: Web / backend: Streaming JSON, CSV or server-sent events: handle each complete record at once. • Native / systems: Pipeline stages in shells and ETL jobs that care about the first result. • Audio / DSP / graphics: Start playback or progressive display before the whole file has arrived. • Embedded: Parse frames byte by byte from a UART instead of waiting for a full buffer.
Watch out: Output leaves before a checksum over the whole block has been verified; LZ4 excludes blocks with their own checksum for that reason. Items emitted before a later error cannot be taken back.
Seen in LZ4: b500a23c15 2026-11-20 Decodes the first block of a frame progressively. Complete sequences are first located by a scan costing about 85% of the decoding, hence an option limited to the first block. • 0d7b66d987 2026-11-20 Uses it in the command-line tool with 256 KB reads: at 1 Gb/s the first byte comes 3 ms after the input's instead of 40 ms. • 8c022bcfa4 2026-11-20 Replaces scan and decode by one pass that stops before the first incomplete sequence: 200 files of 1 MB go from 187 to 151 ms, faster than without progressive decoding (170 ms).

### lz4-067 — Keep buffer addresses and file positions equal modulo the page size
Lens: io · Source: LZ4
Principle: After reading a small header, the following large reads start at an odd file position. Make the first read shorter so that later ones end on multiples of the buffer size, and place each byte at an address congruent to its file position.
Why it is faster: The kernel copies page by page from its cache. If source and destination differ by a few bytes modulo 4096, some processors run that copy several times slower, because they suspect overlaps. Aligned reads also bypass the user-space buffer completely instead of splitting into a large and a small one.
Applies elsewhere: Web / backend: Range requests and proxy buffers: align chunk boundaries with storage blocks. • Native / systems: Direct I/O, database page readers, log tailers. • Audio / DSP / graphics: Stream long sample files with reads aligned to the file system block. • Embedded: SD card and flash reads aligned to sectors, directly into the final buffer.
Watch out: The benefit depends on the processor and the kernel copy routine: an i7-9700K gained 15% of kernel time, and small files showed no change. The buffer needs aligned allocation, and the short first read needs its own length test.
Seen in LZ4: 8dfa04c057 2026-11-21 Aligns the input reads of the decompressor: from a file, CPU time 168 to 136 ms and kernel cycles 166M to 69M; from a pipe, 229 to 190 ms (Zen 4). The copy was about 4x slower when the destination was 1 to 15 bytes after the source modulo 4096.

### lz4-068 — Map the input file so that workers read it in place
Lens: io · Source: LZ4 · Also: x264
Principle: With a pool of workers, a central reader copies everything twice: into its buffer, then into the job's buffer. Mapping the file lets it pass only addresses, and the data goes from the page cache straight to the core that needs it.
Why it is faster: The reading thread is a serial bottleneck, and its copies fill its own cache with data that another core will use. With a mapping, page faults occur in the workers, in parallel.
Applies elsewhere: Web / backend: Parallel parsing or hashing of large local files, for example log analysis. • Native / systems: Search tools, compilers and build caches that read many regular files. • Audio / DSP / graphics: Random access to large sample libraries or textures. • Embedded: Execute in place, or read constant assets directly from memory-mapped flash.
Watch out: If the file is truncated during the run, access raises a fatal signal instead of an error, so provide a switch to turn mapping off. Pipes and special files need the read path. On 32-bit systems address space is short. Ask the system to prefetch the next region before its first access.
Seen in LZ4: bb777cdb47 2026-10-17 Compresses regular files from a memory mapping: silesia.tar at level 1 with 16 threads takes 82 ms, against 118 for the earlier tool and 162 for the new one without mapping. • Also seen in x264 (x264-088): 3d972062c8 2015-10-26 Mapped raw input files to avoid copies; on average 5-10% faster with the ultrafast preset. • aae177c551 2016-07-28 Asked Windows to prefetch the mapped range; up to 40% faster with ultrafast and up to 20% with veryfast if the file is not yet in the page cache.

### lz4-069 — Pack two usually small fields into one byte, with an escape for large values
Lens: compression · Source: LZ4
Principle: When two numbers are nearly always small, give each half a byte and reserve the top value to mean "more bytes follow". The common record header is then one byte, read with one load.
Why it is faster: Smaller records mean less memory traffic, and one load followed by a shift and a mask yields both fields. The two escape tests are predictable, since large values are rare.
Applies elsewhere: Web / backend: Compact binary logs, event encodings and tagged values with short lengths. • Native / systems: Tagged small integers, instruction encodings, type and length in one header byte. • Audio / DSP / graphics: Event lists: channel and small delta time in one byte, like running formats for note data. • Embedded: Frame headers on slow links: type and length share a byte.
Watch out: Choose the split from a real histogram. Extension by repeated 255 is compact for moderate values but linear in the value, so very long fields want another code, and a hostile stream can make the sum overflow.
Seen in LZ4: 3610461005 2011-04-24 First import: each sequence starts with one byte holding a 4-bit literal length and a 4-bit match length, where 15 announces extension bytes that add up until one is below 255.
