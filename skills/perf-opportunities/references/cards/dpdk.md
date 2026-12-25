# DPDK — technique cards (43)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### dpdk-NNN " dpdk.md

### dpdk-002 — Derive the second possible bucket from the first one and the stored signature
Lens: algorithms · Source: DPDK
Principle: A table with two possible buckets per key must be able to move an entry to its other bucket. If the other bucket is the current one xor-ed with the signature, the short signature alone is enough and the full second hash need not be stored.
Why it is faster: The xor is its own inverse, so the same formula works in both directions. Only 16 bits per entry remain, which brings a bucket of eight entries down to one cache line. A lookup then loads one line per bucket. Moving an entry needs neither its key nor a new hash computation.
Applies elsewhere: Web / backend: Approximate membership filters that support deletion use the same trick. • Native / systems: Compact cuckoo tables, flow tables, caches in network devices. • Audio / DSP / graphics: Hash grids for particles with two candidate cells. • Embedded: Lookup tables in small memories: 8-bit tags with 4-entry buckets.
Watch out: If the signature is zero in the masked bits, both buckets are the same and the key has only one choice. The number of buckets must be a power of two, and index and signature must come from different hash bits.
Seen in DPDK: c7d93df552 2018-10-22 Switched the cuckoo hash table to this scheme and quotes the paper it comes from. The memory of a bucket fell from two cache lines to one; the message states higher lookup speed without figures.
Where it doesn't help: for a small table in cache in which every key asked is found: use `abseil-081` (Filter hash table candidates with a dense array of 7-bit tags, a group at a time); tags of 7 bits, 16 at once, ran 1.05-1.09x faster and took 5.9 instead of 9.4 bytes per key

### dpdk-004 — Limit how far an insert may push entries around, and give overflow its own place
Lens: algorithms · Source: DPDK
Principle: In a cuckoo hash table an insert into a full bucket moves an entry to its other bucket, which may push out another one. Search in breadth for a short chain of moves, only up to a fixed limit, and move entries only when it is found. If none is found, report the table as full or use an overflow bucket.
Why it is faster: Near full load the chains become very long and can run in circles. The limit turns a rare insert of unbounded duration into one with a known worst case. Overflow buckets keep the table usable up to the last slot, while a lookup of ordinary keys still reads two buckets.
Applies elsewhere: Web / backend: Limit retries in any optimistic scheme and define what happens afterwards. • Native / systems: Open addressing with a maximum probe distance, rehash on overflow. • Audio / DSP / graphics: Voice stealing chains: at most a few steps. • Embedded: Tables with fixed worst-case insert time for real-time tasks.
Watch out: A too small limit reports a full table at moderate load. Choose the limit together with bucket size and planned load factor, and count failures in operation.
Seen in DPDK: 243e93a504 2016-10-12 Introduced a maximum number of pushes, because the recursive search could take very long and fill the stack. • be856325cb 2016-06-16 Added, for an optional mode with several writers and hardware transactions on x86, a breadth-first search over a small queue that changes the table only after a complete path is known; this keeps the transactions short. The other modes kept the recursive search until 2018. • 75706568a7 2018-10-22 Added optional overflow buckets linked to full ones, which allow the table to be filled completely.
Where it doesn't help: if the table is never more than half full: 0.97-0.99x, no gain over pushing out entries at random

### dpdk-005 — Keep the rules in a tree beside the lookup table and rewrite only what a change affects
Lens: algorithms · Source: DPDK
Principle: Hold two structures: a compact tree that knows all rules and answers questions about their nesting, and a flat table for fast lookup. When a rule changes, the tree tells which more specific rules lie inside it. Only the gaps between them are written to the table.
Why it is faster: The table alone does not know which rule wrote an entry. Changing it needs an extra field per entry and a test for each one, or a full rebuild. The tree lists the covered rules in order, so the writes become plain fills of whole ranges, and entries can use all their bits for the value. If the surrounding rule has the same value, there is nothing to write at all.
Applies elsewhere: Web / backend: Materialised permissions or feature flags beside the tree of rules that defines them. • Native / systems: Route tables, page tables, interval maps with a flat index. • Audio / DSP / graphics: Tile maps drawn from nested regions; key maps of a sampler with overlapping zones. • Embedded: Memory protection maps expanded from nested region definitions.
Watch out: Two structures cost memory and can drift apart. Change them in one function, and restore the tree when the table runs out of space.
Seen in DPDK: 5a5793a5ff 2019-11-01 Added the tree, a level-compressed binary trie for the control side with fast walks over the rules inside a prefix. The message names it as helper for the forwarding tables. • 7dc7868b20 2019-11-01 The forwarding table uses the tree on each change: it fills the gaps between the more specific rules, and skips the table when the parent rule has the same next hop. • a26aa0d5e2 2020-04-20 In the older table without the tree: adding a rule that already exists with the same next hop now returns before any entry is touched.
Where it doesn't help: rules cover few entries, as with routes: storing the length of the rule in each entry was 2.0-3.8x faster • rules cover 512 to 4,096 entries and the build uses the newest vector instructions: storing the length in each entry was 2.3-2.4x faster

### dpdk-006 — Note who owns each block so that a delete can undo its part instead of rebuilding all
Lens: algorithms · Source: DPDK
Principle: Give each block of a shared structure a small header with its owner entry and the number of rules that use it. A delete walks one path, lowers the counts, and frees blocks that reach zero.
Why it is faster: Without this information the safe way to delete is to clear everything and insert the remaining rules again. That costs time in proportion to all rules. With the counts the work depends only on the length of one path.
Applies elsewhere: Web / backend: Remove one item from a derived index without recomputing it. • Native / systems: Shared page tables, interned strings, reference-counted trie nodes. • Audio / DSP / graphics: Remove one light or occluder from a grid by its own list of cells. • Embedded: Release shared pin or clock settings only when the last user is gone.
Watch out: The counts must match exactly, also after a failed insert. A slow full rebuild is still useful in tests to compare against.
Seen in DPDK: e480688dce 2018-09-18 Replaced the full rebuild of the IPv6 table on delete: each block got a header with owner and reference count, and a rule is removed by updating only its own part. • 86b3b21952 2018-09-18 In the same series the rules moved from a linear list into hash tables, for rule sets as large as 50,000.
Where it doesn't help: a trie with 16 places for each node holds 100,000 rules: counting the taken places of each node was 1.13-1.23x faster • memory for nodes left behind does not matter: clearing only the value was 1.62-3.50x faster, but held 1.76-1.83x the nodes

### dpdk-007 — Let the caller give a memory budget and find the fastest structure that fits
Lens: algorithms · Source: DPDK
Principle: When a structure can be one large fast table or several small ones, do not fix the split by a constant. Build the fastest form first. If it exceeds the given size, build again with a stronger split until it fits.
Why it is faster: Fewer tables mean fewer walks per lookup, but the merged table can grow a lot. The right point depends on the rules and on the memory that the user can spare. Building is done rarely, so trying several forms is cheap compared with all later lookups.
Applies elsewhere: Web / backend: Choose index granularity or bundle splitting by a size limit instead of a constant. • Native / systems: Regular expression sets compiled to one or several automata; inlining limits. • Audio / DSP / graphics: Resolution of precomputed light or impulse tables by memory budget. • Embedded: Generate the largest lookup table that fits into the free RAM.
Watch out: Each attempt costs a full build with its own peak memory. Stop a build as soon as it passes the budget.
Seen in DPDK: 62945e029e 2015-01-20 Added the budget as a parameter. With about 10,000 rules a build without splitting gave tables up to 8 times larger and classification up to 80% faster. A budget of zero keeps a fixed limit as before (2048 instead of 2500 nodes). • c11f17d7f9 2015-01-20 Removed a heuristic that split rule sets by how general the rules are: about 50% faster on some sets of around 10,000 rules, no difference for smaller ones.
Where it doesn't help: there are only 32 rules: it tied with a fixed 32 rules for each table, 0.88-1.06x • memory is short: its tables were 1.73-7.13x as large as those of a fixed 32 rules for each table

### dpdk-010 — Interleave many Bloom filters so that one read tests all of them
Lens: algorithms · Source: DPDK
Principle: To find out which of up to 32 sets may contain a key, store bit i of all filters next to each other in one word. A lookup reads one word per hash function and combines them with "and". The bits left over name the candidate sets.
Why it is faster: With separate filters each set needs its own probes at its own addresses. In the interleaved form the number of memory reads depends only on the number of hash functions, not on the number of sets. Rounding the size to a power of two and deriving all positions from two hashes keeps the arithmetic cheap.
Applies elsewhere: Web / backend: Which shard, segment or tenant may hold a key: one probe for all. • Native / systems: Storage engines with several sorted files per level. • Audio / DSP / graphics: Which of 32 zones or lights affects a cell: one word per cell. • Embedded: Which of several filter lists matches a received identifier.
Watch out: All filters must have the same size, so sets of very different size waste space or give many false hits. Keys cannot be removed.
Seen in DPDK: 54b8edc07c 2017-10-03 Added this structure as "vector of Bloom filters". The message recommends it for a small number of sets, since each set needs its own filter bits.
Where it doesn't help: for only about 4 sets: use `tigerbeetle-067` (Make a filter probe touch one cache line and hash once, and delete the filter when cheaper ones cover it); one hash and one block of 32 bytes for each set ran at 0.96-1.23x of its speed

### dpdk-018 — Decide once at set-up whether a wider memory read is safe
Lens: laziness · Source: DPDK
Principle: If a hot loop could read four bytes instead of one, but only when the neighbours belong to the data, examine the layout when it is defined. Store the permitted read size and let the loop use it.
Why it is faster: A check for each element would cost as much as it saves, and always reading one byte is slow for vector code. The layout is known when the structure is built and does not change afterwards.
Applies elsewhere: Web / backend: Validate a schema once and pick a decoder without per-row checks. • Native / systems: Column formats, network parsers, vector gathers near the end of a buffer. • Audio / DSP / graphics: Decide once whether image rows are padded enough for wide reads. • Embedded: Check alignment of a buffer at init and select the word copy.
Watch out: The proof must cover the smallest input that is allowed, not the typical one. Repeat it when the layout changes.
Seen in DPDK: 6fba1c8ba0 2020-10-06 The build step of the classifier now examines the field definitions, and stores whether the first field can be read with 4 bytes. The 512-bit instruction set version uses that value.
Where it doesn't help: the wide read is one vector read of scattered places: reading eight single bytes was 1.05-1.32x faster • the build uses the newest vector instructions: plain code without vectors was 1.25-1.94x faster

### dpdk-024 — Do not wait for a confirmation that can only be positive
Lens: laziness · Source: DPDK
Principle: Find out which reasons for failure an operation has. If your own bookkeeping excludes all of them, for example because you count the reserved places, report success at once and do not fetch the answer.
Why it is faster: Waiting for the answer of a device or server takes a full round trip, many times longer than the request itself. Counting reserved places is an addition in local memory.
Applies elsewhere: Web / backend: Credits granted in advance instead of asking for each message. • Native / systems: Pipelined commands whose errors are collected later. • Audio / DSP / graphics: Upload space reserved once per frame. • Embedded: Peripheral queues with a known fill level.
Watch out: If hardware or protocol gets a new reason for failure, errors stay unnoticed. Keep an asynchronous check or counter.
Seen in DPDK: febc61d350 2020-07-18 Flow rules of a network card: for rules in the guaranteed part of the table the driver returns success directly, since the hardware reports only "no space left". For deletion it relies on its own list of rules. • 562250a6dd 2023-04-03 Related, in an event scheduler: enqueueing is guaranteed to succeed, so the all-or-nothing form is used and the result is no longer checked. This saves a handful of cycles per event.
Where it doesn't help: if the caller can undo work after a late refusal: up to 32 open requests cost the caller 0.25 instead of 0.15 us each in a model, without any reserved share • mostly above the reserved share: the caller still stood still for 534 of 1,000 requests, against 31 with one wait for each 32 requests; counted in a model. The gain of this card is counted work in a model, not measured time

### dpdk-027 — Process a burst first and replace all consumed buffers afterwards in one step
Lens: amortization · Source: DPDK
Principle: Do not allocate a new buffer for each one taken out of a queue. Count the gaps, and at the end of the call fill them with one bulk allocation and one position update. Do this once enough have gathered.
Why it is faster: An allocation per item puts pool code and its data between the packets, and repeats the fixed cost of the call. In bulk this cost is shared. The group should not be too large, though, or the refill itself pushes working data out of the first-level cache.
Applies elsewhere: Web / backend: Top up connection or object pools after a batch of requests. • Native / systems: Refill read-ahead buffers in one request. • Audio / DSP / graphics: Restock free voices after the audio block. • Embedded: Hand DMA buffers back in groups in the main loop.
Watch out: The queue must be long enough to survive without the missing buffers until the refill. Choose the group size by measurement.
Seen in DPDK: 8f23124745 2019-01-18 Replacing buffers in bulk after the packets have been processed raised the packet rate by about 25% on AMD platforms. • bcac5aa207 2018-12-20 The same batching in a virtual network driver, for taking out and refilling. • 48c0dc2f49 2026-10-26 The limit: a large refill at the start of a burst pushed the working set out of the first-level cache, and throughput for 256-byte packets fell by about 60%. The driver now refills a little at the end of each call.
Where it doesn't help: if bursts are small, such as 4 items, and the gaps are filled at the end of every call: 0.93-1.08x, no gain over a new buffer for each item; waiting until 64 are missing gave 1.09-1.40x

### dpdk-036 — Tie each queue position to a fixed slot so that the index array never changes
Lens: caching · Source: DPDK
Principle: If a queue consists of an index array and a slot array, use slot i at position i forever. Fill the index array once at the start. Then only slots and the head counter are written.
Why it is faster: An array that is written by one core and read by another has its lines moved with every use. If the contents stay the same, both cores keep a shared copy and no transfer is needed. Taking and returning free slots also disappears.
Applies elsewhere: Web / backend: Preallocated request slots addressed by sequence number. • Native / systems: Ring buffers with entries in place instead of pointers. • Audio / DSP / graphics: Fixed buffer per position between two audio threads. • Embedded: DMA descriptor rings whose addresses are written once.
Watch out: Slots can only be reused in order. If some items stay in use for long, the fixed scheme blocks the queue.
Seen in DPDK: b4ae9c505f 2015-10-29 Assigns a fixed descriptor to each entry of the available ring, which removes the cache transfer for this ring and the allocation of descriptors. • e928fd0bb0 2016-04-27 A softer form for the general path: the entry is written only if it changes. With descriptors reused in first-in first-out order it usually does not.
Where it doesn't help: if the format is your own and the position moves once for 32 items: use `aeron-003` (Pass messages between threads as inline records in a pre-allocated byte ring); a ring without the array of numbers was as fast, 0.93-1.09x, and is simpler

### dpdk-038 — Remember a property that all queued objects share in the queue instead of reading it from an object
Lens: caching · Source: DPDK
Principle: If all objects of a queue belong to the same pool, note the pool in the queue when the first one is released. Later releases use the note and never load the objects.
Why it is faster: When a buffer is released after the device has finished with it, its header has long left the cache. Reading one field from it costs a miss, only to learn what was the same last time. The queue’s own data is in the cache already.
Applies elsewhere: Web / backend: Tenant, type or shard noted per queue instead of per message. • Native / systems: Material or texture kept per batch of draw items. • Audio / DSP / graphics: Sample format per voice group, not per block. • Embedded: Peripheral settings noted per transfer queue.
Watch out: The promise must hold for the whole life of the queue. One object from another pool would be returned to the wrong place. Measured for this catalogue on a Ryzen 9 7900X: only if all buffers of a queue come from one pool, promised at the interface; reading the pool from every buffer to be sure ran at 0.11-0.38x
Seen in DPDK: 369014467b 2025-12-12 The shared code of several network drivers keeps the pool pointer in the send queue, in a cache line that is read anyway. Set on the first release, it also tells whether fast release is enabled. Prefetching the buffers became needless in this mode. • be8ff62108 2021-06-30 Brought the mode, which already existed, to the vector send path of one driver (i40e): if all buffers of a queue come from one pool and have a single owner, they are given back in bulk without looking at each. 18.4% and 23% more on two Arm processors, no change on x86.

### dpdk-039 — Steer a linear hash to a wanted value by looking up the difference
Lens: lookup-tables · Source: DPDK
Principle: Hashes built only from xor are linear: changing input bits changes the output by a fixed pattern that does not depend on the rest. Build a table once that gives, for each wanted change in the low output bits, the input change that causes it.
Why it is faster: Without the table one tries values of a free field until the hash fits, computing a hash each time; for 9 output bits that is 512 attempts on average. With the table it takes one hash, one xor and one lookup.
Applies elsewhere: Web / backend: Choose ids for linear checksums so that related records land in the same shard. • Native / systems: Correct a CRC after a change: xor in the checksum of the difference instead of reading everything again. • Audio / DSP / graphics: Shift-register noise generators can jump ahead with the same algebra. • Embedded: Patch bytes so that a firmware image has a fixed checksum.
Watch out: It works only for linear functions; good general-purpose hashes are not linear. Anyone can steer such a hash, so do not use it for protection against attackers.
Seen in DPDK: 28ebff11c2 2021-04-19 Added functions that choose, for example, a source port so that the network card’s hash sends the packets of a connection to a wanted queue. The table is indexed by the xor of actual and wanted hash; a specially built hash key makes sure that all differences occur.

### dpdk-040 — Answer prefix lookups with a direct table that covers almost every rule in one read
Lens: lookup-tables · Source: DPDK
Principle: To find the longest matching prefix of a key, expand the rules into a table that is indexed by the first bits of the key. Choose the number of bits so that nearly all rules end there. Longer rules get a small second-level block, and the first table then holds the number of that block.
Why it is faster: Trying each prefix length costs up to one search per length. With the table the usual lookup is one memory read, and the rare long rule needs a second one. The price is memory and more work when a rule changes, because one rule may fill many entries. That is a good trade when lookups outnumber changes by far.
Applies elsewhere: Web / backend: Country or tenant by address range, routing by phone number prefix. • Native / systems: Route tables, page tables, Huffman decoding with a first-level table for short codes. • Audio / DSP / graphics: Find a segment of a curve from the high bits of the position. • Embedded: Decode opcodes by their first byte, with a small second table for prefixes.
Watch out: 2^24 entries of 4 bytes are 64 MiB, so a lookup may miss the cache and the address translation buffer. Use large memory pages, and keep entries narrow.
Seen in DPDK: af75078fec 2012-09-04 lib/librte_lpm/rte_lpm.h: 2^24 entries for the first 24 bits of an IPv4 address and blocks of 256 entries for the last 8 bits. An entry of the first table holds either the result or the number of a block. • 7dc7868b20 2019-11-01 A second implementation of the same layout whose entries can be 1, 2, 4 or 8 bytes wide, chosen when the table is created. The message names faster changes and more bits for user data as its reasons.
Where it doesn't help: if 32 to 64 MB are too much for up to 10,000 rules: use `nginx-009` (Longest-prefix match: radix tree, or a direct-index first level plus short range lists); an index of 16 bits with short lists of ranges took 257-372 KB, though the direct table was faster

### dpdk-052 — Assume that a whole batch goes to the same place, and hand it over without copying
Lens: branching-fast-paths · Source: DPDK
Principle: When sorting a batch by destination, guess that all items go where the last ones went. Only compare while the guess holds. If it holds for the whole batch, pass on the array itself by swapping pointers.
Why it is faster: Traffic and work come in runs. The general way writes each item into the list of its destination and updates a count. With the guess there is only one well-predicted comparison per item, or one for four items, and no copy.
Applies elsewhere: Web / backend: Partition records by shard or type when the input is clustered. • Native / systems: Pass a whole array on if a filter keeps everything. • Audio / DSP / graphics: Event routing where one listener gets nearly all. • Embedded: Forward received buffers by swapping two pointers.
Watch out: With well-mixed destinations the guess fails early and only adds work. Keep the general path fast.
Seen in DPDK: 0555f11c2e 2020-04-11 Route lookup stage: items that match the expected next stage are only counted. They are copied as a block when the guess fails, or handed over as a whole. • 16df6a2c66 2020-04-11 The version for Arm compares four results with the guess at once.
Where it doesn't help: if batches seldom go to one output as a whole: 0.84-1.16x, no clear gain over handing over item by item

### dpdk-056 — Feed a hash or checksum instruction the widest pieces it accepts
Lens: cpu-microopt · Source: DPDK
Principle: Hardware checksum instructions exist for several operand widths and take about the same time for each. Go through the data in 8-byte steps and use the narrow forms only for the rest.
Why it is faster: Each step depends on the result of the step before, so the total time is the number of steps times the latency. Doubling the width halves the chain. The result does not change if the pieces are fed in memory order.
Applies elsewhere: Web / backend: Pick library versions of checksums that use the CPU instruction. • Native / systems: Hash functions for table keys, storage checksums, deduplication. • Audio / DSP / graphics: Fingerprints of sample blocks or textures for caching. • Embedded: CRC units of microcontrollers: write words, not bytes, and mind the byte order.
Watch out: Hash values must be equal on all machines that exchange them, including the treatment of the rest. For long data, several independent chains that are combined at the end are faster still.
Seen in DPDK: 614289298d 2015-01-29 Changed the CRC-based hash function from 4-byte to 8-byte pieces; the rest is padded into one more step of 8 or 4 bytes. • 1d69e21925 2023-07-11 Used the CRC instructions of Arm for the key hash of the fragment table too, where only x86 had them, and a wide comparison for the 32-byte key.
Where it doesn't help: for inputs of 4 KB and more: use `rocksdb-120` (Use hardware checksum instructions, dispatched once, with independent streams); three chains at once, joined at the end, ran 1.66-2.48x faster • for keys of only 8 or 12 bytes: nothing gained: it ran at 0.83-1.01x of steps of 4 bytes

### dpdk-065 — Keep a running average in scaled integers and update it with shifts
Lens: cpu-microopt · Source: DPDK
Principle: For a weight of 1/2^n, store the average multiplied by 2^n. The update is then: subtract the stored value shifted right by n, and add the new sample. Convert to real units only when somebody reads it.
Why it is faster: An update is one shift, one subtraction and one addition, without floating point, division or conversion. The extra low bits keep the fraction, so small changes are not lost.
Applies elsewhere: Web / backend: Latency or load averages updated on every request. • Native / systems: Round-trip time estimates, adaptive spin counts. • Audio / DSP / graphics: Level meters and smoothed controls in fixed point. • Embedded: Filter of a noisy sensor without a floating-point unit.
Watch out: Only weights of 1/2^n are possible. Check the range of the scaled value, and use an arithmetic shift for signed samples.
Seen in DPDK: de3cfa2c98 2013-06-03 The optional congestion control of the scheduler, off by default in that version, keeps the average queue length this way, with the weight given as a power of two. • 5f415c2c12 2025-06-10 Latency statistics: cycles as integers and a scaled average with weight 1/4 instead of floating point. The average now starts with the first sample, because it took too long to settle before. • a3645b758e 2025-06-10 The commit just before it corrected the conversion to nanoseconds, which happens on reading: the factor was a whole number and is now a floating-point value calculated once, because the clock rate is not always a whole number of cycles per nanosecond.
Where it doesn't help: if the next average to update is a random one of 65,536: 64-bit floating point ran 1.05-1.10x faster • if an error of nearly one unit is too much: the average was off by up to 0.88, with 32-bit floating point by at most 0.0011

### dpdk-066 — Extend 32-bit time stamps in software by watching for wrap-around
Lens: cpu-microopt · Source: DPDK
Principle: Read the full 64-bit clock once. For each following 32-bit stamp take the difference to the lower half of the last full time as a signed number and add it. Read the full clock again only after a long pause.
Why it is faster: Reading the full clock of a device costs a bus access that stops the processor. As long as stamps arrive in order and more often than the short counter wraps, the short ones hold all the information needed.
Applies elsewhere: Web / backend: Sequence numbers sent with few bits and rebuilt by the receiver. • Native / systems: Compact event logs with short time stamps. • Audio / DSP / graphics: Sample position from a wrapping hardware counter. • Embedded: Timers with 16 bits and a software upper half.
Watch out: A pause longer than one wrap goes unnoticed, so check another clock before trusting the state. Comparing only whether a stamp is smaller than the last one takes a late stamp for a wrap.
Seen in DPDK: f9c561ffbc 2021-10-29 First step: one register read per burst instead of per packet. • 5543827fc6 2022-02-28 Second step: only the order of the low halves is checked, and the full clock is read if the last update is too long ago. The message reports 50% to 70% better single-core performance on a server processor.
Where it doesn't help: for bursts of 32 items if one read of the clock for each burst is cheap: use `netty-020` (Read the clock once per batch, not once per item); one read for each burst ran 2.34-5.78x faster

### dpdk-068 — Keep the usage order of a small bucket as a permutation in one machine word
Lens: cpu-microopt · Source: DPDK
Principle: For four entries, store their numbers in four 16-bit fields, last used first. On a hit, move the number to the front with shifts and masks. The last field is the entry to replace.
Why it is faster: Time stamps need a write per hit, a clock and a search for the oldest entry. Linked lists need several pointer writes. The word lies next to the keys, and update and choice are a few operations on registers without a loop.
Applies elsewhere: Web / backend: Small associative caches in front of a slow lookup. • Native / systems: Memoisation with four or eight recent results. • Audio / DSP / graphics: Choice of the voice that was triggered longest ago. • Embedded: Software cache for external flash with few lines.
Watch out: Each hit writes to the bucket, which makes readers on several cores compete for the line. For more than about 16 entries the word no longer suffices.
Seen in DPDK: 8aa327214c 2014-06-04 Hash tables with four keys per bucket that replace the least recently used key. The order is one 64-bit word, updated with masks and shifts or with a byte shuffle. • 47e15e618a 2017-04-28 A vector version for Arm of a related method: the word holds four 16-bit ages instead of an order. Each access lowers all ages by one and sets that of the used key to the maximum; the key with the smallest age is replaced. • b9f15a731f 2026-07-30 The old table interface, and this code with it, was removed in 2026.
Where it doesn't help: for groups of 4 or 8 entries: a square of bits, one row and column for each entry, ran 1.19-2.94x faster • for one group in cache if the oldest entry is asked for only one time in ten: time stamps ran 1.49-1.96x faster

### dpdk-069 — Inline the hot function so that a constant count turns its copy loop into straight code
Lens: compiler-build · Source: DPDK
Principle: Library functions often receive a count that is a literal at the call site. If the function is inlined and its first branch covers the whole request with one simple loop over that count, the compiler can unroll the loop completely.
Why it is faster: A copy of exactly 32 pointers becomes a few wide moves without loop counter and tail handling. This only works if the loop length is the constant itself. A length such as the smaller of the request and the stock is a run-time value and brings the general loop back.
Applies elsewhere: Web / backend: Templates or generics with a compile-time size for batch reads. • Native / systems: Bulk get and put of queues and pools, small memory copies, fixed-width parsers. • Audio / DSP / graphics: Filter kernels with a fixed number of taps, block sizes known at build time. • Embedded: Register block copies with a constant length.
Watch out: Forced inlining at many call sites costs instruction cache. Look at the generated code: one value the compiler cannot prove constant is enough to lose the effect.
Seen in DPDK: 05a00c75c6 2023-04-18 Added a separate path to the pool for a count known at build time. The pool test with constant counts improved by 17% on average, 9.5% at least and 24% at most, on a Xeon E5-2620 v4 with GCC 9.4. • 80386ccf65 2026-02-16 Later removed the explicit test for a constant again: the path for requests that fit the cache is now the first branch for all callers, and the compiler unrolls it whenever the count is constant.
Where it doesn't help: if the compiler cannot rule out that source and target overlap, with a known count of 32: the loop became single moves of 8 bytes and ran 0.31-0.58x as fast; promise that they do not overlap

### dpdk-079 — Run many searches side by side and give a finished slot the next job at once
Lens: simd · Source: DPDK
Principle: Walk several independent searches in lockstep, one per vector lane or slot. When one ends, store its result and start the next input in the same slot. Slots without work stay on a harmless idle state that leads to itself.
Why it is faster: Searches differ in length. If a group must finish together, short ones leave their lane empty while the longest runs. Refilling keeps the lanes busy. The idle state means the inner step needs no test for empty slots.
Applies elsewhere: Web / backend: Keep a fixed number of requests in flight and start the next as soon as one ends. • Native / systems: Regular expression sets, trie walks, hash chains over many keys. • Audio / DSP / graphics: Ray traversal with lane refill, voices of different length in a vector mixer. • Embedded: Run several byte decoders interleaved on one core.
Watch out: Refilling costs scatter and gather work. With inputs of equal length it brings nothing. Results arrive out of order, so store each by its job number.
Seen in DPDK: dc276b5780 2014-06-13 The packet classifier walks 2, 4 or 8 slots at a time; a slot whose search reaches a match takes the next search, or points to an idle entry when none is left. • b64c2295f7 2020-10-06 The version for 16 searches at a time uses the idle node that the table has had from the start, an entry at a fixed position that points to itself; the commit gave it a name, so that unused lanes can be filled with it as a constant.
Where it doesn't help: if all inputs have the same length: groups of 8 that start and end together ran 1.06-1.44x faster

### dpdk-083 — Load values that are used as pointers or scalars with scalar loads, not through a vector
Lens: simd · Source: DPDK
Principle: In a vector loop, look at each loaded value: is it used in vector arithmetic at all? If only single elements are extracted, load them directly as scalars.
Why it is faster: Moving an element from a vector register to a general register takes several cycles on many processors. Scalar loads are cheap, and several can start per cycle. The vector load looks like fewer instructions but only adds a detour.
Applies elsewhere: Web / backend: Hash probes: compare signatures in vectors, load pointers as scalars. • Native / systems: Gather steps where the index comes from memory. • Audio / DSP / graphics: Table lookups per lane in audio oscillators. • Embedded: Vector code on small cores with slow register transfers.
Watch out: If the value takes part in vector arithmetic as well, one vector load can still win. Measure on the target processor.
Seen in DPDK: 04952bac8c 2020-01-11 A send loop for Arm: fields that need no vector operation are loaded with scalar loads. • e73f6d871c 2019-12-10 The same for the receive loop, where the first words of four completion entries are read as scalars.
Where it doesn't help: if the objects are not in the first cache, such as 8 MB of them: no gain, 0.94-1.02x • if the compiler already splits the vector load: a tie, 0.93-1.13x over that version • if the pointers are also needed in a vector, to store them with an offset: without a vector 0.82-1.06x; four pointers loaded at once as a vector gave 1.01-1.22x

### dpdk-086 — Pack small nodes densely instead of giving each its own cache line
Lens: memory-layout · Source: DPDK
Principle: Pools often round every object up to a cache line, and some add padding to spread objects over memory channels. That suits large buffers shared between cores or devices. Small tree nodes used by the CPU alone should be stored back to back.
Why it is faster: If a 40-byte node takes 192 bytes, most of the memory is padding: more pages, more address translation misses, and no chance that two nodes share a line. Densely packed, several neighbours arrive with one miss.
Applies elsewhere: Web / backend: Store millions of small records in one typed array instead of single objects. • Native / systems: Tree, graph and hash nodes; index structures of databases. • Audio / DSP / graphics: Scene graph or voice nodes of one thread. • Embedded: Pools in small memories: check the padding per block first.
Watch out: Nodes that different cores write need the alignment to avoid false sharing. Do not remove it from buffers that a device reads or writes.
Seen in DPDK: 981e8d946a 2026-10-30 Switched off alignment, channel spreading and contiguity for the pool of routing tree nodes. A node of 40 or 56 bytes had taken 192. For 2 million nodes the pool shrank from 390 to 128 MiB (IPv4) and 160 MiB (IPv6). With about one million IPv4 routes on an EPYC 7643, adding became 13% and deleting 29% faster; lookups and the small IPv6 test did not change. • 3f2d6766e3 2020-01-15 Limited the spreading over memory channels to x86. The message lists its cost in memory: nothing for some sizes, 50% in the worst case (two cache lines), 2.7% for 2304 bytes.
Where it doesn't help: for look-ups and replacements of single nodes that lie at random places, from 40,000 nodes on: use `haproxy-057` (Align buffers and pooled objects at the allocator, not in the type); nodes that each start on a cache line ran 1.04-1.15x faster than dense nodes of 48 bytes • for about a thousand nodes, which fit into the nearest caches: look-ups and replacements tied with padded nodes, 0.96-1.05x; only walks over neighbours gained

### dpdk-091 — Fold a second-level block back into its parent entry when all its values are equal
Lens: memory-layout · Source: DPDK
Principle: After a change to a block of a two-level table, test whether all entries are the same. If so, write the value directly into the first level and release the block.
Why it is faster: A lookup that ends in the first level saves one memory read, often a cache miss. The freed block can serve another range. The test costs one short scan per change, and it stops at the first difference.
Applies elsewhere: Web / backend: Collapse a nested configuration object whose children all agree. • Native / systems: Merge small memory pages into a large one, or a full bitmap container into a range. • Audio / DSP / graphics: Replace a voxel or tile block of one material by a single value. • Embedded: Drop second-level interrupt or protection tables that have become uniform.
Watch out: Changes that go back and forth can split and fold the same block again and again. Readers running at the same time may still use the block after it was unlinked.
Seen in DPDK: 7dc7868b20 2019-11-01 The new table tests a block after each change and folds it back when it is uniform; the current source does the same for all four entry sizes. • 8a9f8564e9 2020-07-10 Added optional delayed release for such blocks in the older table: if the program connects the table to the reader-state library, readers without locks never see a block that is being used for something else. Without that, blocks are still released at once.
Where it doesn't help: changes matter more than look-ups: keeping all blocks made a change 2.4-5.3x faster, giving a block back when its last rule goes 1.89-3.37x faster • 30% of the possible rules are set: it gained only 1.11-1.16x in look-ups

### dpdk-093 — Place the per-thread data of all modules together for each thread
Lens: memory-layout · Source: DPDK
Principle: Many modules keep a small record per thread. Instead of an array of padded records in each module, reserve one large area per thread and hand out offsets in it. The record of thread t is at base + t times area size + offset.
Why it is faster: Padded arrays put each small record on cache lines of its own, with mostly empty bytes. A thread that uses ten modules then touches ten or more lines. In a shared area these records are packed, and there is still no line that two threads write.
Applies elsewhere: Web / backend: One context object per worker instead of a map per feature. • Native / systems: Per-CPU areas in kernels, databases and allocators. • Audio / DSP / graphics: Put all state of a voice into one block instead of an array per effect. • Embedded: One structure per core in tightly coupled memory.
Watch out: The hardware may fetch neighbouring lines in pairs, so leave a gap between areas. Records written by other threads do not belong here.
Seen in DPDK: 5bce9bed67 2024-10-25 Added this kind of variable. The message compares it with the usual array of padded records per module: data of the same core is now close together, less padding is needed, and the caches hold less unused data. • 29c39cd3d5 2024-10-25 The random number generator moved its state per core into such a variable. • b24bbaedbb 2024-10-25 The service cores did the same with their state.
Where it doesn't help: with about ten modules whose arrays do not start at equal distances, and little other data between the uses: padded arrays in each module tied, 0.99-1.04x; the shared area then only saves memory

### dpdk-095 — Write results straight into the caller’s array and keep only the surplus in a side buffer
Lens: memory-layout · Source: DPDK
Principle: A function that works in fixed groups often finds more items than the caller wanted. Put the wanted ones into the caller’s array at once, and only the rest into the internal buffer.
Why it is faster: Putting everything into the internal buffer first and copying it out afterwards writes and reads each pointer twice. In the normal case the caller can take all of them.
Applies elsewhere: Web / backend: Readers that fill the user’s buffer directly and buffer only the tail. • Native / systems: Decoders that produce whole blocks for arbitrary request sizes. • Audio / DSP / graphics: Resamplers that keep only leftover samples. • Embedded: Drivers that receive fixed-size packets for smaller reads.
Watch out: Keep the order: leftover items of the last call come first. The caller’s array must not be read by others before the call returns.
Seen in DPDK: bfb15b0427 2022-03-24 Receive path with bulk allocation: up to 4% more in a forwarding test on an Arm server with one core, no difference on x86.
Where it doesn't help: if requests are several blocks long, or a block long and all blocks come full: no gain over a version that goes straight only if a whole block has room, 0.94-1.07x

### dpdk-100 — Keep free objects in their ready-to-use state
Lens: allocation · Source: DPDK
Principle: Most fields of a recycled object already hold their start value when it is given back. Define that free objects always have these fields reset, and repair the few that changed on release. Allocation then needs no initialisation of them.
Why it is faster: The release usually has the object in its cache, because the object was just used. The next allocation often does not, and writing a field in the second cache line of the object would cost a miss there. The work also gets smaller: checking for a rare state replaces writing every field every time.
Applies elsewhere: Web / backend: Object pools for requests: reset in the release call, check in debug builds in the get call. • Native / systems: Packet, block and task descriptors; thread stacks and arenas. • Audio / DSP / graphics: Voice objects: clear filter state when the voice ends, not when a note starts and time is short. • Embedded: Message buffers that an interrupt handler takes: prepare them in the main loop.
Watch out: A single release path that forgets the rule causes errors far away. Send all releases through one function and check the state in debug builds. Measured for this catalogue on a Ryzen 9 7900X: test the field in the second line only if the first line says that it was used: 1.08-1.26x for taking, use and return together, against 0.96-1.10x if each field is tested
Seen in DPDK: 8f094a9ac5 2017-04-04 Changed the rule for free packet buffers: reference count 1, one segment and no next pointer are set while the buffer is in the pool. This allows drivers to stop writing the next pointer, which lies in the second 64 bytes, on the early receive path; the drivers themselves were hardly changed here. The release updates the fields only when needed. • 508d60b518 2025-08-23 Added a bulk reset that relies on this rule and takes the remaining information from the pool instead of the buffer, so that it only writes to the buffers and never reads them.

### dpdk-101 — Sort free blocks into lists by size class so that each block in a list is large enough
Lens: allocation · Source: DPDK
Principle: Keep one doubly linked free list per range of sizes. Choose the borders so that common request sizes start a new class, and begin the search in the list whose blocks fit.
Why it is faster: A single list is searched from the front, past every block that is too small. With classes most of these are never seen. The position of the border matters: if a request equals the upper end of its class, the list fills with leftovers that are slightly too small, and each search walks past all of them. Double links let a neighbour be removed without a search.
Applies elsewhere: Web / backend: Pools of buffers by size, connection pools by capacity. • Native / systems: Heap allocators, disk extent maps. • Audio / DSP / graphics: Texture atlas space, delay line memory. • Embedded: Small RTOS heap: a few lists and a bit mask of those that are not empty.
Watch out: First fit inside a class wastes more memory than best fit over all. Measure with the real request sizes, including header and alignment.
Seen in DPDK: b0489e7bca 2014-06-23 Replaced one singly linked free list, searched in full for the best fit, by five doubly linked lists for size ranges; the search stops at the first block that is large enough. • f62f4a375f 2023-02-10 Moved the borders. In a test with repeated aligned 4 KiB requests the average time had risen from 15 to 44, 77 and 168 microseconds over four rounds, because the leftovers just under 4 KiB filled the list that was searched. • f881b3e626 2023-05-19 Correction to the new borders: elements of exactly 256 bytes had gone to the wrong list.
Where it doesn't help: with about 2,000 blocks held and requests of mixed sizes, so that each list grows long: use `jemalloc-001` (Replace one ordered container with an array of per-class buckets, a non-empty bitmap and cached minima); four classes for each doubling, with a bit for each class that is not empty, ran 2.83-4.34x faster • with only about 100 blocks held and requests of mixed sizes: one list and the first block that fits ran 1.02-1.23x faster

### dpdk-103 — Count what is really there before you allocate for a full burst
Lens: allocation · Source: DPDK
Principle: A function that may return up to n items should first look how many are available. Allocate exactly that many objects, not n with the rest given back.
Why it is faster: Polling loops usually ask for the maximum and often find little. Allocating and freeing the surplus costs more than a quick look at the flags of the next entries.
Applies elsewhere: Web / backend: Size result arrays from a count query or header, not from the page limit. • Native / systems: Batch consumers that poll with a large maximum. • Audio / DSP / graphics: Allocate voices or particles after counting the new events. • Embedded: Take buffers from the pool after reading the fill level.
Watch out: More items may arrive between the count and the read. Take only the counted ones and leave the others for the next call.
Seen in DPDK: 0567557989 2024-03-28 In a profile of traffic at about 17 Gbit/s, bulk allocation fell from 17.11% to 3.43% of the time and bulk freeing, 11.80% before, disappeared. • 543e64d244 2020-11-25 The same change for another receive path: the number of buffers follows the number of packets found. If allocation fails, the read position must be set back.
Where it doesn't help: if the full number of items is always there: taking all buffers at once without counting ran 1.08-1.12x faster • if mostly 0 to 3 items are found and the pool belongs to the thread: taking one buffer for each item found ran 1.05-1.33x faster

### dpdk-107 — Mark your part as done, then let one thread sweep up all finished parts
Lens: concurrency · Source: DPDK
Principle: Work that is taken in order but finishes out of order must often be passed on in order. Let each worker mark its own slot as finished and then try to become the sweeper. The one that succeeds moves the shared position over all finished slots; the others leave at once.
Why it is faster: No worker waits for an earlier one, and one thread moves the position over many slots in a single pass while the line is in its cache. It also matters who tries: if finishing workers always try, the position is mostly up to date when the next stage looks at it, so that stage does not have to join in and fight over the same lines.
Applies elsewhere: Web / backend: Commit offsets of a message consumer that handles messages in parallel. • Native / systems: Reorder buffer behind a parallel compressor or encryption stage. • Audio / DSP / graphics: Parallel frame encoder whose output must be written in frame order. • Embedded: DMA channels that complete out of order while the application expects order.
Watch out: The sweeper must check once more after giving up the flag, or a block that finished in between stays unpublished until somebody else comes along. A lagging oldest block still delays all others.
Seen in DPDK: b5458e2cc4 2024-12-06 Introduced a ring with several processing stages in which objects stay in place and keep their order while threads of one stage finish in any order. The position of a stage is moved by a sweep that any thread may do. • e639ca97a3 2026-05-05 Changed the release call to always try the sweep, not only when its block is the oldest one. Threads that lose the race return immediately. In the stress test with 8 or more workers this took 1.5 to 1.8 times fewer cycles, a forwarding-like load gained about 20%, and a small number of workers showed no serious change.
Where it doesn't help: with two or more writers that claim one place at a time: use `crossbeam-044` (Give every ring slot a turn number so producers and consumers claim slots without a lock); a turn number at each item ran 1.04-2.33x faster • with a single writer: announcing in the order of the claims ran 1.19-2.38x faster

### dpdk-114 — Reject with an unordered load first and use the ordered load only for candidates
Lens: concurrency · Source: DPDK
Principle: A lock-free reader needs ordered loads to read an entry safely. Most entries it looks at are not the right one. Compare the signature with an ordinary load first, and do the ordered load only when it matches.
Why it is faster: On weakly ordered CPUs an acquire load holds back all later loads until it is done. Eight of them per bucket make the scan sequential. If the unordered comparison sees an old signature, nothing breaks: the full key comparison after the ordered load decides.
Applies elsewhere: Web / backend: Check a cached flag before reading the authoritative value with a consistent read. • Native / systems: Lock-free tables and lists, double-checked initialisation. • Audio / DSP / graphics: Look at a plain change counter before fetching a new parameter set with order. • Embedded: Cores with weak memory order such as Arm; on others there is no difference.
Watch out: The unordered check may only be used to reject. If a stale value could wrongly reject an entry that was present all the time, the reader needs another safeguard, for example a change counter. Measured for this catalogue on a Ryzen 9 7900X: timed on x86-64 only, where the gain of 1.22-1.78x comes from fewer loads; for ARM the ordered loads were only counted, 0 or 1 instead of 6 to 16 for a look-up
Seen in DPDK: 4d9ca3ed21 2019-07-02 Reordered the search in the lock-free variant of the hash table in this way and explains in a comment why a stale signature is harmless. • 9eca8bd7a6 2018-11-10 Shows the cost of ordered loads: they had made lookups clearly slower for users who protect the table with a lock, so the lock-free and the locked lookup became separate functions.

### dpdk-115 — Let lock-free readers repeat a miss only if entries were moved meanwhile
Lens: concurrency · Source: DPDK
Principle: When an insert moves an entry between its two possible buckets, a reader may look into both at the wrong moments and miss it. The writer first copies the entry, raises a counter, and only then clears the old place. A reader that found nothing looks again if the counter has changed.
Why it is faster: Readers write nothing, so any number of them can run at full speed without a shared lock. A hit needs no check at all. Only misses compare the counter, and they repeat only when an insert has moved something in that short time. The writer pays with extra ordering.
Applies elsewhere: Web / backend: Optimistic reads: read a version, do the work, repeat if the version changed and the result was negative. • Native / systems: Cuckoo tables, tree nodes with sibling moves, resizable tables. • Audio / DSP / graphics: Voice tables that the control thread rearranges while audio reads them. • Embedded: Interrupt handler as the writer, main loop as the reader.
Watch out: Raising the counter before the copy or clearing before the raise breaks the scheme. Deleted entries must not be reused while a slow reader still holds a reference. Constant moves can delay a reader for a long time.
Seen in DPDK: e605a1d36c 2018-10-26 Added lock-free reading to the hash table with a table change counter for moved entries. It must be switched on when the table is created. • 769b2de7fb 2020-10-21 Later connected it to a memory reclamation library, so that deleted entries can be reused once no reader can still see them.
Where it doesn't help: when entries move rarely, every 10 microseconds or never: use `crossbeam-066` (Split a read-mostly lock into shards: read one, write all); nearly a tie, 0.99-1.08x of a lock for each reader, which is simpler and also covers deletes; tested on x86-64 only

### dpdk-125 — Load a group of flags in any order and count only the valid ones without a gap
Lens: concurrency · Source: DPDK
Principle: Read the entries of a group without barriers between them. Then find the first invalid flag and accept only the entries before it. Read the data of the accepted ones after a single ordering step.
Why it is faster: Forcing the loads into order with a barrier after each one stops out-of-order execution. If they may run freely, a later entry can seem valid while an earlier one does not. Counting up to the first gap makes this harmless, since the rest is seen again next time.
Applies elsewhere: Web / backend: Scan ready flags of a queue block with one wide load. • Native / systems: Consume runs of finished jobs. • Audio / DSP / graphics: Collect finished voices or tiles from flag words. • Embedded: Read several status words of a DMA ring in a burst.
Watch out: The data itself still needs the order "flag before content". Use one fence after the group, not none.
Seen in DPDK: 78b50591c8 2019-08-13 Removed the read barrier between descriptor loads in a vector receive path for Arm: 50% and 12.5% more in zero-loss tests on two server processors. An earlier change had made the counting safe against gaps. • 1380042489 2022-06-13 The same in another driver, with both changes together: 6% more in a routing test. • c4d3e8fbe4 2021-09-15 Shows the opposite risk: one loop read flag and content without order. The missing fence was added and cost nothing on two of three processors, but 22% on the third.
Where it doesn't help: if nearly every look finds nothing, on x86: testing one entry after the other ran 1.32-1.35x faster, even with a look at the first entry before the group • if 32 or more entries are always there, on x86: one entry after the other ran 1.07-1.19x faster

### dpdk-130 — Visit waiting stages in dependency order so that merging stages get full batches
Lens: scheduling · Source: DPDK
Principle: Number the stages of a processing graph so that each stage comes after its inputs. Mark stages with waiting items in a bitmap, and always run the lowest marked one.
Why it is faster: With a first-in first-out list, a stage where branches meet may run after the first branch and again after the second. Each visit has a fixed cost and brings code and tables into the cache for half a batch. In dependency order all inputs have arrived before the stage runs.
Applies elsewhere: Web / backend: Run dirty nodes of a dependency graph or build in topological order. • Native / systems: Reactive user interfaces: recompute a derived value once after all its sources. • Audio / DSP / graphics: Audio graphs with branches that are mixed again. • Embedded: Order of processing blocks in a dataflow program on a small processor.
Watch out: Graphs with loops need a rule for edges that point backwards. Early stages with constant supply could starve later ones, so limit new input per walk.
Seen in DPDK: 9fd5a79a0d 2026-10-15 Replaced the circular list of waiting nodes in the graph library. In a test where branches meet again, the merging node runs once with 256 objects instead of twice with 128, about 10% more throughput (about 1064 instead of 970 million objects per second). Linear and tree-shaped graphs showed no measurable loss. A separate measurement with perf stat on a server processor showed about 7% more instructions at about 7% more instructions per cycle, so cycles and elapsed time stayed the same. • 40d4f51403 2020-04-11 The earlier form, which ran nodes in the order in which they received their first items.
Where it doesn't help: if 256 items enter at once, so that all batches are large anyway: 0.90-1.09x, no clear gain over the order of arrival

### dpdk-132 — Adjust each polling interval until a call finds the wanted amount of work
Lens: scheduling · Source: DPDK
Principle: Let every polling job report how much it found. If it is less than the target, extend its interval by a small step. If it is more, shorten it by a larger step. Keep it between a minimum and a maximum.
Why it is faster: A fixed interval is wrong for most loads: too short means many empty calls, too long means overflow and delay. The control brings each call close to a full batch. Unequal steps make it react quickly to rising load and slowly to pauses.
Applies elsewhere: Web / backend: Polling of queues, mailboxes or remote services. • Native / systems: Background work in a game loop. • Audio / DSP / graphics: Disk reader threads for streaming audio. • Embedded: Sensor or bus polling on a small processor.
Watch out: With bursty load the interval is long just when a burst comes, so buffers must cover the maximum interval. Many jobs with the same steps can fall into step with each other.
Seen in DPDK: 597b0f74e2 2015-02-24 A small library measures the running time of jobs and adjusts their periods. By default the period grows by a small step if the result is below the target, and shrinks by its own step if it is higher.
Where it doesn't help: if bursts come after long pauses: use `memcached-099` (Pace background work adaptively: short sleeps while productive, exponential backoff when idle or stuck); 511 of 1,000 items were lost before the interval was short again, against none (counted). The gain of this card is counted work in a model, not measured time

### dpdk-135 — Work out a translated address from the known region instead of asking the system each time
Lens: io · Source: DPDK
Principle: If objects come from regions whose translation is known, compute the result from region start and offset. Ask the operating system only when a region is created.
Why it is faster: A lookup through a system interface costs several system calls and text or table parsing per object. Inside one contiguous region the difference between both addresses is constant, so one subtraction and one addition are enough.
Applies elsewhere: Web / backend: Build many signed or prefixed URLs locally instead of one service call each. • Native / systems: User-to-device address translation, file offset to page mapping. • Audio / DSP / graphics: Offsets into one large GPU buffer instead of a query per object. • Embedded: Bus address of a DMA buffer from a fixed offset per memory bank.
Watch out: The region must really be contiguous in both address spaces. Repeat the query if the region can be moved.
Seen in DPDK: 82caa339e1 2024-02-16 Creating a pool of cryptographic operations became more than 90% faster: the physical address now comes from the state of the pool, not from a lookup in the process file system.
Where it doesn't help: if the memory consists of small pages at unrelated places: it asked once for each page, as often as a table of the pages seen. The gain of this card is counted work in a model, not measured time

### dpdk-138 — Touch device registers once per burst, and never read one in the hot path
Lens: io · Source: DPDK
Principle: Fill all queue entries in memory first and then write the new tail position once. Get state from memory that the device updates, or from a copy kept at set-up, instead of reading a register.
Why it is faster: A register read stops the program until the answer has come back over the bus, often hundreds of cycles. A write is cheaper, but still needs ordering and bus traffic. Divided by the size of the burst both nearly vanish.
Applies elsewhere: Web / backend: Batch system calls and kernel queue submissions the same way. • Native / systems: Submit many draw or copy commands with one queue submit. • Audio / DSP / graphics: Read hardware state from shadow variables. • Embedded: Write the peripheral’s tail pointer once after filling several descriptors.
Watch out: Entries must be visible to the device before the tail write. With very long bursts write in between, or the device runs idle.
Seen in DPDK: 9a6d2fae26 2020-03-02 A clean-up call that reads the consumer register cost 150 to 200 cycles even with nothing to clean. It is now made once per burst instead of per packet. • f9c561ffbc 2021-10-29 Time stamps: a register read per packet became one per burst. • 34f7414bfe 2023-10-13 A capability register that had slipped into the send path is read once at start-up and kept in memory. • 5cf7a75b2c 2020-01-09 Instead of asking a register how many entries are ready, the receive loop looks at the valid bit in each entry in memory.
Where it doesn't help: for bursts of 256 entries and more, in a model with assumed costs: a write after every 64 entries on the way finished the entries 1.8-2.7x earlier than one write for the burst • for bursts of 1 to 4 entries that nobody waits for, in the same model: use `dolphin-237` (Submit work to the device only once a batch is big enough); announcing only once 32 entries wait needed 6.0-31.7x fewer register accesses. The gain of this card is counted work in a model, not measured time

### dpdk-140 — When a queue is full, collect all finished entries and try again before giving up
Lens: io · Source: DPDK
Principle: If no slot is free, first take back everything that is already finished, ask for progress if necessary, and repeat the attempt. In regular clean-up, take all finished entries too, not just as many as you need now.
Why it is faster: Completion queues are limited as well. If they are left nearly full, the other side cannot report anything and stops working. Dropping happens although slots have long been finished and only not been collected.
Applies elsewhere: Web / backend: Asynchronous file interfaces: empty the completion queue completely. • Native / systems: Pools that sweep finished requests before refusing. • Audio / DSP / graphics: Reuse finished upload buffers before allocating new ones. • Embedded: DMA descriptor rings: reclaim all, then report "full".
Watch out: Collecting on each call costs time when little is finished. Use a threshold for normal operation and full collection for shortage.
Seen in DPDK: a63d4fca68 2020-06-23 Four changes to a driver on top of a kernel interface, among them: pull all entries from the completion ring, and try again after a failed reservation. Together the rate at which 0.01% of the packets are lost rose from about 0.1 to about 3 Gbit/s.
Where it doesn't help: if the list of finished entries is as long as the queue itself: use `jolt-013` (Clean up finished entries only when an allocation finds the pool empty); cleaning up only on shortage dropped equally few entries and looked at the list 71 instead of 881 times in 1,000 steps; counted in a model • if more arrives than the device can send: 12.0% instead of 12.5% were dropped; only a call that asks the device for progress helped. The gain of this card is counted work in a model, not measured time

### dpdk-142 — Join small items of the same flow before a stage whose cost is per item
Lens: networking · Source: DPDK
Principle: Collect items that belong together for a short time, for instance one burst. Chain neighbours to one large item and hand that on. Limit size and waiting time.
Why it is faster: Table lookups, headers, locks and calls cost the same for a large and a small item. After joining, the expensive stage runs once per group. Chaining buffers instead of copying the data keeps the joining cheap.
Applies elsewhere: Web / backend: Combine small writes or messages for one key before a database or broker call. • Native / systems: Coalesce adjacent disk requests or free blocks. • Audio / DSP / graphics: Merge draw calls with the same state. • Embedded: Join small sensor records into one radio frame.
Watch out: Waiting adds latency, so flush at the end of the burst or after a deadline. Items out of order or with other flags must close the group.
Seen in DPDK: e996506a1c 2017-07-09 Added the framework for joining received packets, with one mode that works on a single burst and one that keeps packets in tables across bursts until they are flushed. • 0d2cbe59b7 2017-07-09 The TCP version: an array of flow keys that point to chains of packets, so a packet is compared only with packets of its own flow. • 1ca5e67408 2020-09-24 The UDP version; the message describes traffic between virtual machines as the case that gains.
Where it doesn't help: if a burst holds one flow only and the stage behind is cheap: use `h2o-027` (Group a received batch by destination before dispatching); comparing only with the item right before ran 1.14-1.32x faster • if every item of a burst belongs to another flow: handing on each item alone ran 1.00-1.11x faster

### dpdk-143 — Split a large item late, with new small headers that point into the shared data
Lens: networking · Source: DPDK
Principle: Carry one large buffer through all stages. At the end create the small pieces: each gets its own copy of the header and a reference to its part of the original data. Count references to know when the data can be freed.
Why it is faster: All earlier stages run once instead of once per piece. Only the short headers are written; the payload is never copied and not even loaded into the cache.
Applies elsewhere: Web / backend: Send slices of one buffer with a gathering write instead of building strings. • Native / systems: Scatter-gather lists for disk and network requests. • Audio / DSP / graphics: Several voices play different regions of one shared sample. • Embedded: DMA descriptor pairs: header in RAM, data from flash.
Watch out: Each piece needs two transfer descriptors, and the device must support them. For very small pieces a copy is faster. Measured for this catalogue on a Ryzen 9 7900X: cutting late brought most of the gain for small pieces (1.36-19.0x alone), pointing alone 1.00-2.83x; both together 2.62-28.3x; the work of the device was not timed
Seen in DPDK: ec51443cc9 2017-10-07 Added the interface and defined the layout: each output packet is a small buffer with a copied header, chained to an indirect buffer that points into the input packet. The splitting itself came with the next commit. • 119583797b 2017-10-07 The TCP version. The library gave up its own reference to the original buffer, so the buffer was freed after the last piece; since 2020 the caller must release that reference itself, because the automatic way leaked external buffers.

### dpdk-145 — Describe a request of several parts in a side table and use only one queue slot
Lens: networking · Source: DPDK
Principle: If a request consists of several pieces, such as header and data, write the list of pieces into a small table. Put a single entry with a reference to the table into the queue.
Why it is faster: With one slot per piece, a queue of 256 slots holds only 128 packets with two parts. Under short disturbances it overflows earlier. With one slot each, the queue covers twice the time. The price is an additional load of the table for the receiver.
Applies elsewhere: Web / backend: Queue one job with a list of parts instead of many entries. • Native / systems: Vectored writes as one request. • Audio / DSP / graphics: Chords or parameter groups as one event. • Embedded: Linked DMA lists started by one queue entry.
Watch out: For requests with one piece the detour is a loss; put those directly into the slot. The tables have to live until the request is finished.
Seen in DPDK: 2304dd73d2 2016-09-27 Virtual network device: a packet takes only one ring slot, however many pieces it has. The rate without loss rose by 50% for 64-byte packets. A pure send or receive test lost 1% to 4%, so the function can be switched off.
Where it doesn't help: if the queue can simply be made longer: a ring of four times the places dropped no more requests, needed 16 instead of 20 KB and ran at 0.95-1.96x of its speed • for requests of one or two parts between two threads: a place for each part ran 1.61-1.69x faster with one part, 1.20-1.37x with two

### dpdk-147 — Slide a duplicate window by clearing whole words of a bit ring
Lens: compression · Source: DPDK
Principle: To reject repeated sequence numbers, keep one bit per number in a ring of 64-bit words. Moving the window forward only clears the words that come into use. Nothing is shifted.
Why it is faster: Shifting a window of 1024 bits touches all 16 words for each new number. In the ring a step inside the current word clears nothing, and a step into the next word clears one. Word and bit follow from the number by shift and mask. The price is one extra word, since the window moves in whole words.
Applies elsewhere: Web / backend: Drop repeated message ids from an at-least-once queue with rising numbers. • Native / systems: Replay protection, selective acknowledgement, recent block tracking. • Audio / DSP / graphics: Which of the last n frames or tiles were already handled. • Embedded: Duplicate filter for radio packets with a few words of RAM.
Watch out: A jump farther than the ring must clear every word once. The numbers must not wrap, so extend short counters first.
Seen in DPDK: 4d7ea3e145 2019-01-10 Implemented the replay window of IPsec this way with 64-bit words; a comment names the published method it follows.
Where it doesn't help: if memory does not matter: use `boringssl-090` (Keep a small window of numbered messages in an array indexed by the number); a ring of whole numbers ran at 2.83-20.3x of a hash set, the bits at 2.53-12.3x, but it needs 22 to 32 times the memory • for a window of 64 numbers: use `boringssl-128` (Track recently seen sequence numbers as bits relative to the highest one); shifting one word is simpler and tied: 2.55-11.7x of a hash set against 2.53-12.3x

### dpdk-150 — Register memory with a device in whole large pages
Lens: platform · Source: DPDK
Principle: When giving a device access to a memory pool, round the start down and the end up to the boundary of the large pages that back it. Do not register it with the small system page size.
Why it is faster: The device or its address translation unit has a small cache for translations. Registered in 4 KB pieces, a pool needs hundreds of entries where one per large page would do. Each miss is an additional memory access per packet.
Applies elsewhere: Web / backend: Register buffers for asynchronous input and output as one large-page region. • Native / systems: Pinned transfer buffers for graphics cards. • Audio / DSP / graphics: One large mapping for a sample library. • Embedded: Memory protection regions as few large blocks.
Watch out: The device may then reach neighbouring data in the same large page. Do not do this if that page is shared with something else.
Seen in DPDK: 5fd8449837 2026-11-05 With address translation for devices switched on, a forwarding test on an Arm server was about 30% slower on the near memory node, because the pool there had been registered with the small page size. Its own memory ranges are now aligned to the large pages; memory supplied from outside is registered as before.
Where it doesn't help: if the device keeps enough translations and the last freed buffer is used first: no misses with pieces of 4 KB either (counted) • if the pool can have large pages of its own: no misses at all, and no memory of others within reach of the device, against up to 2 MB (counted). The gain of this card is counted work in a model, not measured time

### dpdk-152 — Let a polling function report that it found nothing, and leave such calls out of the load figure
Lens: observability · Source: DPDK
Principle: A polling loop is always busy, so its CPU time says nothing about load. Let each poll return whether it did work, and add its time to the counter only then.
Why it is faster: Idle polls are short but very frequent, and together they look like high load. With the return value the figure shows the real use, which helps to decide about more cores or a lower clock. It also saves the second clock read and two counter updates per idle call.
Applies elsewhere: Web / backend: Report event loop use as time in handlers, not as process CPU time. • Native / systems: Polling storage and network engines, spin-then-park workers. • Audio / DSP / graphics: Measure render time per block without the wait for the device. • Embedded: Derive the duty cycle of a main loop from passes with work.
Watch out: A service that forgets to report idle calls distorts the figure. Many tiny useful polls still carry the cost of the clock reads.
Seen in DPDK: 809bd244a1 2022-10-05 A service may now return "try again" when it had nothing to do; its cycles are then not counted. The message explains that idle cores looked busy before, and that the value could also be used to sleep or lower the frequency. • e075ca1d2a 2024-09-18 A related step for tracing: empty and non-empty receive calls became separate trace points, so that tracing does not fill its buffer with empty polls. • 4689c579e7 2022-10-05 An idle software scheduler was shown with 48% load until it reported "nothing done"; at 7% of its capacity it needs about 15%.
Where it doesn't help: every poll finds work: it gained nothing, 0.99-1.01x • a clock reading is slow and a rough load is enough: measuring one call in 16 was 1.06-5.70x faster
