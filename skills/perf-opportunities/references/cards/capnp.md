# Cap'n Proto — technique cards (24)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### capnp-NNN " capnp.md

### capnp-001 — Guard against cycles and overlaps with a work budget instead of a visited set
Lens: algorithms · Source: Cap'n Proto
Principle: To keep hostile linked data from causing endless or amplified work, charge the size of every object visited against a budget and stop when it runs out. The budget need not be exact, so concurrent readers may update it with plain relaxed loads and stores and lose some charges.
Why it is faster: A visited set needs a hash lookup and memory per node, and still misses overlapping pieces. A budget is one compare and one subtraction, on a value that stays in a register or a hot cache line. Avoiding an atomic read-modify-write keeps the check from becoming the bottleneck.
Applies elsewhere: Web / backend: Depth and cost limits for GraphQL, JSON, XML entities and regular expressions. • Native / systems: Loaders for file formats with internal offsets; filesystem checkers; interpreters with a step limit. • Audio / DSP / graphics: Walking a user-made node graph with possible feedback loops. • Embedded: Bounded descriptor-chain walks in drivers for untrusted devices.
Watch out: Reading the same object twice is charged twice, so legitimate heavy readers need a larger limit or a way to give budget back. Losing updates under races makes the limit approximate; never use that form for exact accounting. Measured for this catalogue on a Ryzen 9 7900X: on single chains it only tied with the two-pointer cycle test (0.7-1.15x), and with 2x slack it needed 4-8x longer to notice a real cycle
Seen in Cap'n Proto: 6a72d32413 2013-03-15 The read limiter's comment gives the reasoning: detecting overlaps would be time-consuming, so it only counts how many words have been dereferenced. • 104870608f 2015-02-27 Security fix: lists of zero-sized elements claimed huge lengths for free, so such lists are now charged one word per element. • c6593ccb7a 2021-04-06 The counter is read and written with relaxed atomics, not a read-modify-write; the comment notes this is the same as a plain access on ARM and x86.

### capnp-004 — Add a branch to the existing splitter instead of stacking another one on top
Lens: algorithms · Source: Cap'n Proto
Principle: When a consumer of a shared stream is itself split, attach the new consumer to the original splitter as a sibling and copy only the references to what is still buffered. Repeated splitting then gives one level with n branches rather than n levels.
Why it is faster: In a stack of splitters every block passes through each level, with a buffer, a wake-up and bookkeeping at each. Flat, a block is delivered to every branch in one step.
Applies elsewhere: Web / backend: Fan-out of a response body to cache, client and logger. • Native / systems: Broadcast channels, multi-subscriber logs, copy-on-write snapshots of snapshots. • Audio / DSP / graphics: Merging nested sends or buses into one mix point. • Embedded: One interrupt dispatcher with a list instead of chained handlers.
Watch out: Branches now share one limit and one failure state. The slowest branch determines how much stays buffered for all. Measured for this catalogue on a Ryzen 9 7900X: with two branches the flat version ran at 0.73-0.89x and with three at 0.91-1.30x; the gain starts at about eight
Seen in Cap'n Proto: 0bb9735169 2021-08-18 Creating a tee from a tee branch adds a branch to the existing tee, with a clone of the data buffered for that branch.

### capnp-009 — Once a placeholder has resolved, create new requests directly on the real target
Lens: laziness · Source: Cap'n Proto
Principle: A proxy for something not yet known has to accept requests in a general form. As soon as the target is known, let the proxy forward the creation of a request, not just its sending, so that the target can choose the best representation from the start. Where possible, tell waiting parties directly instead of through chains of intermediate promises.
Why it is faster: Otherwise a request is first built in the wrong form, then recognised as misdirected and copied in full into the right one. Direct notification also removes intermediate objects and extra turns of the event loop.
Applies elsewhere: Web / backend: Lazy service proxies, dependency-injection placeholders, connection pools during start-up. • Native / systems: Lazily bound symbols that patch the call site; path shortening between processes. • Audio / DSP / graphics: A stub instrument replaced by the real one when loading completes. • Embedded: Boot-time driver stubs replaced once the device is found.
Watch out: Requests started before and after resolution must still arrive in order; the commit notes that the change exposed a bug of this kind in the flow control of streams. Measured for this catalogue on a Ryzen 9 7900X: from 1024 fields on, the gain fell to 1.06-1.14x
Seen in Cap'n Proto: adc44bc5bb 2024-07-13 After a promised object has resolved, `newCall()` forwards directly to it, which avoids building an RPC request and copying the entire parameters into a new one. • 0030f344dd 2024-07-17 Promises and pipelines are resolved by calling the interested objects directly instead of chaining promise pairs: about 4% fewer allocations in the http-over-capnp benchmark, and many fewer trips through the event loop.

### capnp-011 — Count deleted slots as load, and rebuild for the live size
Lens: amortization · Source: Cap'n Proto
Principle: In an open-addressing table, deletion markers lengthen probes exactly like live entries. Trigger the rebuild on live plus deleted slots, but choose the new size from the live count only, which also clears all markers.
Why it is faster: Without counting them, a table under steady insert and delete fills with markers and every miss scans long runs. Counting them bounds the probe length, and because a rebuild frees at least a constant fraction of the table, its cost per operation stays constant.
Applies elsewhere: Web / backend: Session or connection tables with constant churn. • Native / systems: Any open-addressing map; LSM tables and heaps with lazy deletion. • Audio / DSP / graphics: Voice or note tables with frequent on and off events. • Embedded: Flash key-value logs: count dead records when deciding to compact.
Watch out: A table that hovers around the threshold can rebuild often; the gap between trigger load and rebuilt load must be a constant factor. Backward-shift deletion avoids markers altogether when entries may move. Measured for this catalogue on a Ryzen 9 7900X: growing to twice the slots was 1.1-1.7x faster and shifting entries back 1.1-1.4x faster at 100 and 200,000 live entries
Seen in Cap'n Proto: 0d588721d8 2021-04-20 Counts erased slots towards the load factor. The commit reports the table benchmark 30% faster, going from 66% to 116% faster than `unordered_map`.

### capnp-013 — Build nested text as a tree of pieces and flatten it once
Lens: amortization · Source: Cap'n Proto
Principle: When functions return text that their callers embed in larger text, return a node holding the pieces and the total length. Only the outermost caller allocates the final buffer and copies each leaf once.
Why it is faster: With flat strings every level copies everything below it, so a leaf at depth d is copied d times. With the tree each byte is copied once, and because the total length is known, there is one exact allocation.
Applies elsewhere: Web / backend: HTML templating, SQL generation, log message formatting. • Native / systems: Code generators, pretty printers, linkers assembling sections. • Audio / DSP / graphics: Edit lists: keep references to clips and render once at export. • Embedded: Building a packet from fragments with scatter-gather.
Watch out: Pieces must stay alive until flattening. For two or three short strings, sizing and joining them directly is cheaper. Do not index into the tree form. Measured for this catalogue on a Ryzen 9 7900X: one growing buffer handed down the calls was up to 7x faster with short pieces; a tree of pieces was slower than the flat list
Seen in Cap'n Proto: 10697ea176 2013-08-06 Moves the compiler's text type into the library as `StringTree` and uses it for stringification; its header describes it as being for large text built from many small pieces, where repeated concatenation would waste copies.

### capnp-021 — Search a small sorted node with a fixed number of steps and no jumps
Lens: branching-fast-paths · Source: Cap'n Proto
Principle: For a node with 2^k - 1 sorted keys, do exactly k compare-and-add steps. Each comparison result, 0 or 1, is scaled and added to the position. Fill unused places with a value that compares as "greater".
Why it is faster: A classic binary search takes an unpredictable jump at every step, and a misprediction costs more than the comparison. Here the step count is fixed and compare results are plain data, so the pipeline never restarts. A node sized to a cache line needs only one memory fetch.
Applies elsewhere: Web / backend: Range partitioning of keys, sorted price or tariff tables. • Native / systems: B-tree and skip-list nodes; time-zone or Unicode range lookup. • Audio / DSP / graphics: Finding the segment of an envelope or a gradient with few stops. • Embedded: Calibration curves with 7 or 15 breakpoints, with constant execution time.
Watch out: `wanted` must not exceed the filler value. When the comparison itself is expensive, such as for strings, doing a fixed number of them can cost more. Check the generated code: compilers sometimes turn the selects back into jumps. Measured for this catalogue on a Ryzen 9 7900X: counting smaller keys with wide vectors was 1.6-2.4x faster up to 64 keys, and in-order lookups often favoured a linear or branchy search
Seen in Cap'n Proto: 8707e73193 2018-04-29 The B-tree index uses 64-byte nodes with 7 keys or 14 rows, and finds the fill level of a node by a fixed sequence of "is this slot used" tests multiplied by 4, 2 and 1.

### capnp-022 — Mark list positions with permanent dummy nodes instead of nullable pointers
Lens: branching-fast-paths · Source: Cap'n Proto
Principle: A doubly linked list that always contains dummy nodes at its head, its tail and any named insertion point never has a null neighbour. Inserting and unlinking are then the same few stores in every case, including the empty list.
Why it is faster: The usual version tests for "first", "last" and "is this the insert point" on each operation, and must repair the insertion pointers when the element they refer to is removed. Dummies remove those branches, and removal no longer needs to reach the list object at all.
Applies elsewhere: Web / backend: LRU caches and timer lists. • Native / systems: Intrusive kernel-style lists, free lists with split points by priority. • Audio / DSP / graphics: Effect chains or voice lists edited while playing. • Embedded: Ready queues with one dummy per priority level.
Watch out: A walk must skip the dummies, and code that pops the first real element has to step over the ones in the middle. The dummies must not move in memory. Measured for this catalogue on a Ryzen 9 7900X: on one long list with random positions the gain was only 1.03-1.13x
Seen in Cap'n Proto: a7654b2041 2026-02-25 The event loop's queue uses sentinel nodes for head, depth-first insertion point, breadth-first insertion point and tail; events no longer need a pointer back to their loop to be unlinked.

### capnp-029 — Bind the release function to the type instead of storing or looking it up per object
Lens: compiler-build · Source: Cap'n Proto
Principle: A general owning pointer carries a second word that says how to release the object, and calls it indirectly. If a family of types is always released the same way, let the owning type name that function statically.
Why it is faster: The owner shrinks from two words to one, moves are cheaper, and the release is a direct call that can be inlined. A single virtual destroy remains only where the concrete type is really unknown.
Applies elsewhere: Web / backend: `Box<T>` rather than `Box<dyn Trait>` in hot structures. • Native / systems: `unique_ptr` with a stateless deleter type instead of a function pointer. • Audio / DSP / graphics: Node pools with one known release routine per graph. • Embedded: Avoiding function pointers makes stack-depth analysis possible.
Watch out: The static type must match how the object was really allocated. Conversion to a general owner has to add the second word again. Measured for this catalogue on a Ryzen 9 7900X: with one release function and a million objects the gain was only 1.01-1.37x
Seen in Cap'n Proto: a50be3e46e 2022-10-25 Promise nodes got a static disposer; the commit reports "a few percent" of performance and about 4% smaller binaries. • 7f21643e29 2025-09-18 Removes a virtual call when a reference-counted pointer releases its object. • 38322ff31a 2026-04-17 Uses the static disposer for the reference-counted pointer type.

### capnp-031 — Compile the protected call into the caller and share only the error translation
Lens: compiler-build · Source: Cap'n Proto
Principle: A helper that runs a callback and converts exceptions into a result is often built around an indirect call so that its code exists once. Turn it round: make the thin try-block a template that inlines the callback, and keep only the translation of the caught error in one shared function.
Why it is faster: Entering a try-block costs next to nothing with table-based exception handling, while the indirect call blocks inlining of the callback at every use. The bulky part, classifying the exception, is still not duplicated.
Applies elsewhere: Web / backend: Per-request error boundaries around small handlers. • Native / systems: Callback trampolines at language borders, task runners. • Audio / DSP / graphics: Wrapping plug-in process calls: guard per block, not per node. • Embedded: Applies to error-code wrappers and critical-section helpers too.
Watch out: Code size grows with the number of call sites. If callbacks are large, the indirect call is negligible and the shared form is better. Measured for this catalogue on a Ryzen 9 7900X: callbacks doing work on 16 items gained 0.99-1.19x and on 256 items nothing (0.98-1.04x)
Seen in Cap'n Proto: 7bb4cfb56c 2022-10-24 The exception-catching wrapper used by every promise continuation became an inline template; the commit reports a 10% gain in the KJ HTTP benchmark and about 15% in http-over-capnp.

### capnp-035 — Fold ASCII case four or eight letters at a time with carry-free additions
Lens: simd · Source: Cap'n Proto
Principle: A range test on every byte of a word can be done with two additions, provided the top bit of each byte is cleared first so that no byte carries into its neighbour. Bytes that already had the top bit set are masked out at the end, so arbitrary input is safe.
Why it is faster: Adding a constant moves the lower bound of the range to the byte's top bit; a second constant does the same for the upper bound. Combining both gives a flag exactly on the upper-case letters, and shifting that flag right by two makes the 0x20 that turns them into lower case. There is no per-byte branch, so mixed-case input costs the same as uniform input.
Applies elsewhere: Web / backend: Case-insensitive header, tag and hostname lookup. • Native / systems: Keyword recognition in tokenizers; any "is each byte inside a..=b" classification. • Audio / DSP / graphics: Per-channel threshold masks on packed 8-bit pixels, where channels must not carry into each other. • Embedded: AT-command or protocol keyword matching on cores without vector instructions.
Watch out: This folds ASCII only. The bounds are `0x80 - 'A'` and `0x80 - 'Z' - 1`; test all 256 byte values in every lane after changing them. Measured for this catalogue on a Ryzen 9 7900X: on 4096 bytes compiler-vectorised loops were 4-10x faster, and at 8 bytes without wide vectors a signed compare loop was 1.3-1.5x faster
Seen in Cap'n Proto: c9caa1052e 2026-11-22 HTTP header names were hashed and compared one character at a time without regard to case; the new lookup lower-cases eight bytes per step with this arithmetic, both when hashing and when comparing.

### capnp-037 — Store each field as its difference from the default so a blank record is all zeros
Lens: memory-layout · Source: Cap'n Proto
Principle: Keep fields as `value XOR default`. A new record is then just zeroed memory, whatever the defaults are, and a getter costs one extra XOR with a constant known at compile time. Any reversible combination works; XOR needs no carry handling and suits every type's bits.
Why it is faster: Creating a record no longer copies a template that must be loaded into cache. Zeroed blocks often come free from the allocator or the operating system. Unset fields are zero on the wire, so zero-removing compression works on them, and the initialiser needs only the size, not the type.
Applies elsewhere: Web / backend: Settings or feature-flag records where most entries keep their default. • Native / systems: Shared-memory structures and snapshots that must be valid when freshly zeroed. • Audio / DSP / graphics: Preset banks: store parameters relative to the factory preset, then compress. • Embedded: Configuration in flash; choose the erased value (all ones) as the neutral pattern instead of zero.
Watch out: A default can never be changed later, because old data would decode differently. Raw dumps become harder to read. Measured for this catalogue on a Ryzen 9 7900X: when memory had to be cleared first, or fields were read many times, a template copy was up to 2.2x faster
Seen in Cap'n Proto: f966fc41a2 2013-04-09 Primitive fields are stored XORed with their default, so initialising a structure is plain zeroed allocation instead of copying a default instance. The encoding document adds that unset fields pack well and that fields missing from old messages decode to their default.

### capnp-047 — Allocate a block with spare room and build later wrappers in it
Lens: allocation · Source: Cap'n Proto
Principle: Objects that wrap one another in sequence, each owning the previous one, can share a single allocation. Reserve extra room with the first, let each wrapper take space from what is left, and let the outermost own the whole block. Fall back to a new block when it is full.
Why it is faster: A chain of n small steps costs one allocation and one release instead of n, and its members are neighbours in memory. Because the wrapper is always destroyed as the owner of what it wraps, no reference count is needed.
Applies elsewhere: Web / backend: Middleware stacks, iterator adaptors, query-plan operators. • Native / systems: Parser combinators, layered streams, error-context chains. • Audio / DSP / graphics: Building a per-voice processing chain in one block. • Embedded: Protocol headers prepended into head-room of one packet buffer.
Watch out: The block lives until the outermost object dies, so memory of finished inner stages is retained. Fixed room is wasted for chains of one stage. Measured for this catalogue on a Ryzen 9 7900X: with a single stage and 1000 chains alive it ran at 0.4-0.6x of one allocation per stage
Seen in Cap'n Proto: acf00a0fff 2022-10-25 Promise chains share one 1024-byte arena, filled backwards. The message gives `foo().then(bar).attach(bar).then(qux)` as an example that went from four heap allocations to one. • 8cb6cb24e1 2022-10-25 Extends this to the task object that a task set creates around each promise. • 6b3d6c8268 2024-01-02 A related merge: the descriptor observer's promise and its fulfiller become one object instead of two allocations.

### capnp-052 — Let the releasing thread test each waiter's condition and hand over the lock
Lens: concurrency · Source: Cap'n Proto
Principle: Waiting threads register their condition as a function. Whoever is about to release the lock evaluates these functions, and if one is true, wakes only that thread and leaves the lock held on its behalf.
Why it is faster: With a plain condition variable every state change wakes all waiters; each is scheduled, fights for the lock, finds its condition false and sleeps again. Evaluating the condition in the thread that already holds the lock, with the data in its cache, replaces these context switches by function calls.
Applies elsewhere: Web / backend: Waiting for "queue has at least N items" or "all workers idle" with many different conditions. • Native / systems: Bounded queues, barriers, resource pools. • Audio / DSP / graphics: Non-real-time worker threads waiting for particular frames to finish. • Embedded: RTOS event groups, where the kernel tests the masks before waking a task.
Watch out: Predicates run on foreign threads under the lock, so they must be short, must not throw and must read only the guarded state. Each release costs time in proportion to the number of waiters. Measured for this catalogue on a Ryzen 9 7900X: with four threads passing a turn, waking all was 16-22x faster because threads rarely slept; a queue per condition tied or won by up to 2.4x
Seen in Cap'n Proto: d3f4e7ba2c 2017-07-20 `MutexGuarded::when()`: on releasing an exclusive lock, the thread checks each waiter's predicate and transfers ownership of the lock directly to the first one that is satisfied.

### capnp-053 — Keep a spare object or two per core and take it with one atomic exchange
Lens: concurrency · Source: Cap'n Proto
Principle: For expensive reusable objects, give each core a cache line with one or two slots. Taking swaps the slot with empty; returning swaps the object in and passes on whatever was there. The core number is only a hint, so being moved to another core in between is harmless.
Why it is faster: Threads on different cores touch different cache lines, so there is no contention. The object found was probably last used on this core and is still in its cache. An exchange needs no retry loop and has no ABA problem.
Applies elsewhere: Web / backend: Pools of parser states or compression contexts in a multi-threaded server. • Native / systems: Stack caches, buffer pools, connection objects. • Audio / DSP / graphics: Scratch buffers for parallel render jobs. • Embedded: Multi-core microcontrollers with one spare buffer per core.
Watch out: The repository gives no measured win, so benchmark under real contention first. Objects parked on idle cores are not available to others; thread-local caches are simpler if threads are pinned. Measured for this catalogue on a Ryzen 9 7900X: a per-thread cache was equal or up to 1.3x faster, and it gained nothing over a locked list with one thread or short-lived threads
Seen in Cap'n Proto: b6f5e8959a 2020-06-05 Optional core-local free lists for fiber stacks: two slots per 64-byte line, taken by atomic exchange, with the locked list behind them. The author notes not having been able to show any performance advantage running locally.

### capnp-056 — If the awaited work is next in line anyway, run it and carry on without suspending
Lens: scheduling · Source: Cap'n Proto
Principle: Before a task suspends on a result, check whether the event that would resume it is already the next one to run. If so, take it off the queue and continue directly. Precondition: nothing else is queued before it, so the visible order is unchanged.
Why it is faster: Suspending saves state, goes back through the scheduler and jumps to the resume point through a pointer. When the result is already there, all of that achieves nothing.
Applies elsewhere: Web / backend: Awaiting values that are often cached or already resolved. • Native / systems: Futures, fibers, green threads, actor mailboxes. • Audio / DSP / graphics: Streaming decoders where the next block is normally already buffered. • Embedded: Skip a context switch when the semaphore is already available.
Watch out: A long chain of ready results never returns to the scheduler, so I/O can starve; keep a limit. If the event is not first, continuing would change the execution order. Measured for this catalogue on a Ryzen 9 7900X: with two or more runnable tasks it was equal or up to 10% slower than always suspending
Seen in Cap'n Proto: 58b76b23c8 2020-11-25 `co_await` arms the event and, when it is next in the queue, disarms it and continues without suspending. • 2a49b3ae15 2025-11-14 The test moves into the "is it ready" step, before the coroutine is suspended at all.

### capnp-064 — Relay the raw bytes when both ends speak the same encoding
Lens: io · Source: Cap'n Proto
Principle: A relay that decodes messages from one side and encodes them again for the other can skip both steps if the byte representation would be identical. Check the conditions once at the start, flush what is already buffered on both sides, and join the two raw streams.
Why it is faster: Parsing, allocating a message, and formatting a header per message are all avoided, and the raw streams may offer a kernel-level transfer. The relay's cost then depends on bytes rather than on the number of messages.
Applies elsewhere: Web / backend: gRPC or WebSocket gateways, compressed bodies passed on with their original encoding. • Native / systems: Database replication that forwards log pages unmodified. • Audio / DSP / graphics: Remuxing media packets without decoding; bit-exact pass-through of digital audio. • Embedded: Bus bridges that forward frames when speed and format agree.
Watch out: The relay can no longer inspect, count or limit messages, or react to control frames. Start only at a message boundary. Measured for this catalogue on a Ryzen 9 7900X: from 4000-byte messages on it tied (0.88-1.1x) with re-framing that builds no message object; measured in memory only
Seen in Cap'n Proto: c0f3fd59a8 2021-01-10 Pumping between two raw WebSockets becomes a raw stream pump, after sending a pending pong and the buffered data, "this way we don't have to parse -- and allocate memory for -- each frame that passes through". It applies when one side is a client and the other a server, so that the masking rule matches. • 1f08fc9e98 2025-01-27 The same idea for WebSockets tunnelled over RPC, when no extensions are in use.

### capnp-066 — Write long constant fills by listing one static block many times
Lens: io · Source: Cap'n Proto
Principle: A vectored write takes a list of addresses, and nothing prevents the same address from appearing repeatedly. To output a long run of zeros or any repeating pattern, point many entries at one small read-only block.
Why it is faster: No large buffer is allocated or filled, and the source block stays in the first-level cache while the kernel copies it. The number of system calls falls by the number of entries per call.
Applies elsewhere: Web / backend: Padding in archive downloads; constant keep-alive or filler chunks. • Native / systems: Pre-allocating files, wiping regions, aligning sections in a linker. • Audio / DSP / graphics: Writing silence into a file or a device buffer. • Embedded: One DMA descriptor with a fixed source address for a fill.
Watch out: Where the file system supports punching holes or zeroing ranges, that is cheaper still. The shared block must never be written to.
Seen in Cap'n Proto: 3ad2d3678a 2017-12-02 Zeroing part of a file writes one static 4 KiB block of zeros, repeated in the vector.

### capnp-068 — Flush early at a small limit that doubles while the burst lasts
Lens: networking · Source: Cap'n Proto
Principle: A fixed batch limit is either too large for modest load or too small for heavy load. Start with a low limit, double it each time the queue fills, up to a maximum, and return to the low value when the sender goes idle.
Why it is faster: The first messages of a burst leave early, so the receiver can work in parallel. A long burst of n messages is still written with about log n calls until the maximum is reached. No tuning per workload is needed.
Applies elsewhere: Web / backend: Streaming rows or server-sent events; producers in message brokers. • Native / systems: Read-ahead that starts small and doubles; growing I/O sizes in copy tools. • Audio / DSP / graphics: First audio chunk small for a quick start, later chunks larger. • Embedded: Radio links: send early, then aggregate when traffic persists.
Watch out: More writes than pure idle flushing, so it costs CPU when the receiver could not have started earlier anyway. In the repository it is off unless a limit is set. Measured for this catalogue on a Ryzen 9 7900X: in a simulation, bursts of 10-100 messages with costly writes finished up to 2.8x later than with flushing only when idle
Seen in Cap'n Proto: 795b854789 2026-11-27 Adds an adaptive write trigger. The message explains that a fixed limit "has no good value", and that a connection sending n messages in one burst makes about log(n) writes while one that sends a few is written early. • 3225c09725 2026-11-27 Uses the trigger so that sender and receiver can overlap; otherwise the two peers work in turn.

### capnp-069 — Set the amount in flight from measured bandwidth and round-trip time
Lens: networking · Source: Cap'n Proto
Principle: A sender needs about bandwidth times round-trip time in flight: less leaves the link idle, more only fills queues. Estimate it from acknowledgements, multiply by slightly more than one so the estimate can grow, limit the change per step, and do not shrink when the application, not the window, was the limit.
Why it is faster: A fixed window caps throughput at window divided by round-trip time, which is severe on long paths, and wastes memory on short ones. The measured window follows the path without configuration.
Applies elsewhere: Web / backend: Upload and streaming APIs over long distances; concurrency limits for a remote service. • Native / systems: Replication, block-device queue depth, prefetch distance. • Audio / DSP / graphics: Network audio or video senders; remote rendering. • Embedded: Transfer windows over radio links with changing delay.
Watch out: Acknowledgements here include the receiver's processing time, so a slow application looks like a slow link, which is desired for back-pressure but not for measuring the network. Differs from the fixed window by design.
Seen in Cap'n Proto: 767d86179d 2026-02-07 Adaptive flow control for RPC streams: growth of 2 per round trip at the start and 5/4 later, shrinking by at most 7/8, between 64 KiB and 1 GiB, leaving the start phase after three rounds without real growth. • 7a0e0fd0b4 2019-05-23 The fixed 64 KiB window it can replace; its comment already warned that this "may constrain throughput" where the bandwidth-delay product is high. • 1c7e511018 2026-02-08 Adds a process-wide switch for the adaptive controller.

### capnp-070 — Let the reply state that no clean-up message will be needed
Lens: networking · Source: Cap'n Proto
Principle: Protocols often end an exchange with a message that releases state on the other side. If the responder already knows there is nothing to keep, it can release its state at once and say so in the reply, and the requester omits the final message.
Why it is faster: This removes one message per call, with its share of bandwidth, packets and system calls, and shortens the life of the table entry. The flag costs one bit in a message that is sent anyway.
Applies elsewhere: Web / backend: Session clean-up calls, explicit acknowledgements, cursor close requests. • Native / systems: Lease protocols, RPC systems, two-phase commit for read-only participants. • Audio / DSP / graphics: Device protocols: skip "note off" for one-shot sounds. • Embedded: Radio links where each saved frame saves energy.
Watch out: Both sides must understand the flag; an old peer that still sends the message must be tolerated. In error cases it is often simpler to keep the full exchange.
Seen in Cap'n Proto: d8efac8788 2022-11-08 A return without capabilities is flagged so that the caller sends no `Finish`. The message says the benchmark hardly gains because it does not write to a socket, but expects savings in bandwidth, system calls and packets in real use. • 7e6cc64ad2 2022-11-23 A related protocol change for HTTP over RPC drops a helper object from each request: about 10% fewer allocations in the benchmark and a few messages fewer.

### capnp-071 — Carry a small payload inside the opening message instead of opening a stream for it
Lens: networking · Source: Cap'n Proto · Also: Polars
Principle: A stream needs messages to open, write, acknowledge and close. If the whole payload is small and already available, put it into the first message. Wait for it no longer than until the sender would go idle, then fall back to streaming.
Why it is faster: The fixed cost of a stream is several messages, and more at each relay on the way. For a body of a few hundred bytes it exceeds the cost of the data. The short wait costs nothing measurable, because it ends as soon as no other work is runnable.
Applies elsewhere: Web / backend: Inline small attachments, early data with the first request, server push of tiny resources. • Native / systems: Small files stored in the directory entry, small values stored in index pages. • Audio / DSP / graphics: Short samples embedded in the event instead of a separate buffer. • Embedded: Data in the first frame of a transport protocol, as in CAN single frames.
Watch out: Order against other calls must be kept while a request is held back. Peers that do not know the inline form need the old one, so announce support first. For uploads in parts, buffer the first part and send one plain request if the data ends before it is full.
Seen in Cap'n Proto: 9bf79af54d 2026-12-13 Request bodies of known size up to 16 KiB travel in the request call. The message counts six messages saved for a body of a few hundred bytes; a body that is not ready gets one turn of the event loop. • 31b60aaf90 2026-11-27 Response bodies are carried in the call that starts the response, if the application has written them by the time the loop goes idle. • 943f42074a 2026-12-13 Goes further and returns a small complete response as the result of the request call, so that a request without a body takes one call and its reply. • Also seen in Polars (polars-115): 65a649b4e1 2026-10-01 Cloud writers send a single PUT when the whole object fits in the first part.

### capnp-074 — Give the two extreme cases a run count so long uniform stretches bypass the encoder
Lens: compression · Source: Cap'n Proto
Principle: A per-group code has two symbols that mean "nothing here" and "everything here". Follow each with a count of further groups that can be skipped or copied raw. The encoder leaves the slow per-element path on exactly the data where that path achieves nothing.
Why it is faster: All-zero stretches shrink to two bytes and are produced by a fill. Incompressible stretches become one bulk copy instead of a tag per group, which bounds the size overhead and runs at copy speed on both sides.
Applies elsewhere: Web / backend: Sparse matrices, bitmaps and document diffs with long unchanged parts. • Native / systems: Page compression, core dumps, copy-on-write snapshots with many zero pages. • Audio / DSP / graphics: Silence and incompressible noise blocks in lossless audio. • Embedded: Firmware images padded with erased flash.
Watch out: Stop a raw run when it would start to waste more than its tag saves; a run that swallows compressible groups enlarges the output. Cap the count in the decoder against the space left. Measured for this catalogue on a Ryzen 9 7900X: words mixing zero and nonzero bytes encoded 1.1-1.8x slower than with plain tags, and alternating zero and full words took 20% more space
Seen in Cap'n Proto: 53cc6ec801 2013-03-28 In the packed format a 0x00 tag is followed by a count of additional zero words, and a 0xFF tag by a count of words stored uncompressed, which are copied in bulk. A word joins the raw run while it has fewer than two zero bytes.

### capnp-075 — Pack constant descriptors into one string so the loader has nothing to patch
Lens: platform · Source: Cap'n Proto
Principle: A static record of pointers to strings must be patched at load time in position-independent programs. If the fields are only read on rare paths, store them back to back in a single constant with separators, and find them by scanning when needed.
Why it is faster: Each pointer costs a relocation entry, work at start-up and a private dirty memory page. A packed constant lives in read-only pages that processes share, and is not touched until it is used.
Applies elsewhere: Web / backend: Large constant tables in native modules loaded by many short processes. • Native / systems: Error-code tables, option tables, reflection data: offsets into one string pool. • Audio / DSP / graphics: Plug-ins scanned at host start-up benefit from fast loading. • Embedded: Position-independent firmware modules without a relocation pass.
Watch out: Total size may grow, because identical strings inside packed constants are no longer merged. Not for data that is read often.
Seen in Cap'n Proto: 5cd35df109 2026-11-13 A check's location record became one string literal. In the project's HTTP benchmark binary, relocated data shrank by 26 KB and relocation entries by 54 KB (2,252 fewer), while read-only data grew by 38 KB.

### capnp-077 — Let the structure detect that its performance assumption is broken and say so once
Lens: observability · Source: Cap'n Proto
Principle: A hash table is fast only while the hash function is good. Measure the assumption at a moment when the cost is already being paid, such as during a rebuild, and report the first violation. Allow a constant plus a proportional amount so that small tables do not raise false alarms.
Why it is faster: The check adds one counter to a loop that is already linear, so normal operations pay nothing. It turns an invisible quadratic slowdown into a message that names the cause.
Applies elsewhere: Web / backend: Cache hit rates, retry counts or queue lengths checked at rotation time. • Native / systems: Allocator fragmentation measured during a sweep; branch counters in a JIT. • Audio / DSP / graphics: Count late blocks and report the first overrun with its cause. • Embedded: Record worst-case stack or queue depth at idle time.
Watch out: Do not check on the hot path. An attacker who can trigger the message must not be able to flood the log, hence the single report. Measured for this catalogue on a Ryzen 9 7900X: the check itself saves no time; its cost during a rebuild was within noise (0.91-1.10x)
Seen in Cap'n Proto: 2fedce2d04 2019-10-28 Detects excessive collisions while rehashing and logs a warning once, when they exceed 16 plus four times the number of entries.
