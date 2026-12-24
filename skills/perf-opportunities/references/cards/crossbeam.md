# crossbeam — technique cards (31)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### crossbeam-NNN " crossbeam.md

### crossbeam-001 — Look at the head and take it only if it is ready
Lens: algorithms · Source: crossbeam
Principle: In a queue whose entries become ready in about the order of insertion, test the oldest entry in place and remove it only if the condition holds. Stop at the first entry that is not ready.
Why it is faster: Taking out and putting back would mean two contended writes and a lost position. The test in place is a read of a line that remains shared. Because the queue is nearly ordered by time, the first negative answer ends the search.
Applies elsewhere: Web / backend: Delayed-job queues: look at the earliest due job, do not take it out. • Native / systems: Timer lists, retransmission queues, deferred reclamation. • Audio / DSP / graphics: Event queue by time stamp: consume while the event falls in this block. • Embedded: Software timers in a sorted list: check only the first.
Watch out: The entry must stay valid while another thread may remove it. An entry that never becomes ready blocks everything behind it.
Seen in crossbeam: 7fc28132 2017-08-28 The garbage queue got try_pop_if; collection asks whether the oldest bag is two epochs old. • 9e584ba6 2017-11-29 Corrected the age test to a signed, wrapping difference.

### crossbeam-003 — Remember the highest level in use and start searches there
Lens: algorithms · Source: crossbeam
Principle: Multi-level structures reserve the maximum number of levels but use only about the logarithm of the size. Keep a hint for the highest level ever used, and limit new nodes so that they do not tower far above all others.
Why it is faster: With a maximum of 32 levels and a few hundred entries, more than 20 empty head links would be read first in each search. The hint is a single load. It may be too high without harm, so relaxed accesses suffice.
Applies elsewhere: Web / backend: Keep the depth of a comment tree or partition set instead of probing every level. • Native / systems: Skip lists, multi-level timer wheels, page-table walks, buddy allocators. • Audio / DSP / graphics: Mip levels: start at the smallest level that exists. • Embedded: Bitmap of non-empty priority levels.
Watch out: The hint must be raised before the higher link becomes visible, or searches lose speed there; correctness rests on the lowest level only. After large removals the hint stays too high, so the loop over empty levels is still needed.
Seen in crossbeam: 04b38a24 2018-02-25 Searches skip empty top levels, and the random height is reduced while the level two below it is still empty. • 762412be 2018-03-11 Added the max_height hint, so that the skipping starts near the top level really in use.

### crossbeam-007 — In long loops refresh the critical section, and write only if something has changed
Lens: laziness · Source: crossbeam
Principle: A long-running reader must let go of the old epoch now and then. Offer a refresh that compares the published epoch with the current one and stores only if they differ, instead of leaving and entering again.
Why it is faster: Leave and enter costs two shared stores and a full fence. The refresh is normally two loads and a comparison. According to the commit no full fence is required afterwards: if other threads see the new epoch late, reclamation is merely delayed.
Applies elsewhere: Web / backend: Renew a lease only when it is close to expiry. • Native / systems: Long scans under RCU or snapshot isolation, cooperative safepoints. • Audio / DSP / graphics: Long offline analysis that shares data with a live thread. • Embedded: Feed the watchdog or yield at fixed points in a long loop.
Watch out: All pointers obtained before the refresh are invalid afterwards. Test that the "unchanged" case really occurs: a wrong comparison costs speed but no correctness, so nobody notices.
Seen in crossbeam: 983b33c4 2017-11-27 Added repin: it stores only if the global epoch has moved on and explains why no full fence follows. • 04b38a24 2018-02-25 Clearing the skip list works in batches of 100 and refreshes the pin between batches. • 893a08d6 2018-11-05 Fixed the comparison: it had set an active epoch against an inactive one, was never equal, and therefore always stored.

### crossbeam-008 — Give up an optional global scan as soon as it cannot succeed or someone else is doing it
Lens: laziness · Source: crossbeam
Principle: If a task such as "check whether all threads have moved on" is only an attempt and will be repeated anyway, end it at the first counterexample. End it too if you notice that a competing thread is working on the same list.
Why it is faster: The scan touches one cache line for each registered thread, and other cores write to each of them. One laggard is enough to make the rest pointless. Two threads scanning at the same time do twice the work for a single result.
Applies elsewhere: Web / backend: Health aggregation that ends at the first failing dependency. • Native / systems: Quiescence checks, checkpoint eligibility, deadlock detection attempts. • Audio / DSP / graphics: Silence detection: stop at the first sample above the threshold. • Embedded: Sleep decision: the first busy driver ends the poll.
Watch out: Someone has to try again later. If each attempt is always disturbed, the global state never advances.
Seen in crossbeam: ff0f17c6 2017-08-15 The first epoch implementation returns at the first participant pinned in another epoch, and leaves the job to the rival if list iteration was aborted. • 40207d29 2017-09-30 Made the lost race an explicit result of the iterator.

### crossbeam-010 — Enter the expensive section only when the count really reaches zero
Lens: laziness · Source: crossbeam
Principle: Releasing a reference is a plain atomic decrement. Only the thread that drops the last reference needs the costly context for destruction, so create it inside that branch rather than for each release.
Why it is faster: Entering the protected section costs a full fence, whereas a decrement with release ordering costs a single atomic instruction. For objects with several holders almost all releases end after the decrement. The acquire fence is likewise required only in the last case.
Applies elsewhere: Web / backend: Open a transaction only when the last item of an order is removed. • Native / systems: Reference-counted buffers, file objects, copy-on-write pages. • Audio / DSP / graphics: Only the last release of a sample hands it to the clean-up thread. • Embedded: Switch off a shared clock or power domain only at count zero.
Watch out: After the decrement the object may only be touched by the thread that saw one. If a lock-free lookup can raise the count from zero again, the increment must refuse zero.
Seen in crossbeam: 3f1390d7 2019-03-01 "Optimization: pin the thread only when the reference count is 0". • 46c8b530 2019-03-01 Follow-up that checks the guard in the same function. • 4e0c17cb 2021-03-01 Range iteration also gives back the references of nodes it has passed.

### crossbeam-012 — Batch small deferred frees, but push large ones out at once
Lens: amortization · Source: crossbeam
Principle: Deferred reclamation collects items in a thread-local bag by count. If a single item is large, hand the bag on immediately, so memory use depends on bytes and not only on the number of items.
Why it is faster: For small items batching spreads the cost of the shared queue. A single retired buffer of many kilobytes can be worth more than a full bag of nodes, and leaving it there until the bag fills keeps that memory unavailable for an unlimited time.
Applies elsewhere: Web / backend: Log batching: flush by count or by bytes, whichever comes first. • Native / systems: Epoch or RCU reclamation, remote-free lists in allocators, write-behind caches. • Audio / DSP / graphics: Release replaced sample banks at once, and small events in batches, always off the audio thread. • Embedded: Return large DMA buffers to the pool directly.
Watch out: If all items are large, the batching effect is gone; choose the threshold above the usual node size.
Seen in crossbeam: 30d63521 2017-11-05 The first version of the deque crate flushes the thread-local garbage when a replaced buffer reaches a threshold of 1 KiB.

### crossbeam-018 — Do not issue a second full fence when a neighbouring step has just executed one
Lens: cpu-microopt · Source: crossbeam
Principle: If an operation needs a full fence and a helper it calls contains one anyway, arrange the accesses so that this one fence serves both. Issue your own only on the path where the helper skips it.
Why it is faster: A full fence drains the store buffer and costs tens of cycles, more than all the loads around it. In nested sections the helper only counts up a counter and issues no fence, so that case has to be handled separately.
Applies elsewhere: Web / backend: Let a transaction's commit flush also cover the audit record written just before. • Native / systems: Lock-free structures on top of epoch or RCU schemes, doorbell writes after descriptor updates. • Audio / DSP / graphics: Publish several parameters and then one version store, not one fence each. • Embedded: One data synchronisation barrier after a group of register writes.
Watch out: The dependence on the helper's inner fence is invisible. Document it on both sides, or a later optimisation of the helper breaks the caller.
Seen in crossbeam: 30d63521 2017-11-05 Steal checks whether the thread is already pinned and issues an explicit fence only then; otherwise the fence inside pinning orders the two index loads.

### crossbeam-021 — Rely on address dependency instead of an acquire load when following a published pointer
Lens: cpu-microopt · Source: crossbeam
Principle: If all data you read after loading a pointer is reached through that pointer, ARM processors keep the order by themselves. A relaxed load plus a compiler barrier is then enough. Other targets, and tools that check races, get an acquire load.
Why it is faster: An acquire load on ARM forbids all later memory accesses to run ahead, including unrelated ones. The data dependency only orders what really depends on the pointer. In a list traversal the saving is repeated at each node.
Applies elsewhere: Web / backend: Not expressible in JavaScript or most managed languages. • Native / systems: RCU-style lists, routing tables, copy-on-write configuration. • Audio / DSP / graphics: Following a pointer to the current coefficient set. • Embedded: Multi-core Cortex-A; single-core parts need only the compiler barrier.
Watch out: The compiler can break the dependency, for example by comparing the pointer with a known one and using that. Memory models do not cover it formally. Data not reached through the pointer is not ordered.
Seen in crossbeam: daed549d 2018-03-06 Added load_consume to the utility crate. • 86246d0b 2018-03-11 Made it available for epoch-protected pointers. • 762412be 2018-03-11 The skip list uses it for its traversals. • 6b5af710 2023-07-16 Under the loom model checker the function falls back to acquire. • 3a01a288 2026-12-03 The deque's stealers load the buffer pointer this way.

### crossbeam-022 — Use the address of a live local object as a unique identifier
Lens: cpu-microopt · Source: crossbeam
Principle: If an identifier only has to be unique while an operation is running, take the address of an object that lives on the operation's stack. No counter and no registry are needed. Small values stay free for special states.
Why it is faster: A global counter is a contended atomic increment, and one more shared line, for each operation. Two live objects can never have the same address, so uniqueness is free, and the identifier can lead straight back to the object.
Applies elsewhere: Web / backend: Object identity as a map key instead of generating ids for in-flight requests. • Native / systems: Lock owner fields, wait-queue entries, parking-lot keys. • Audio / DSP / graphics: Identify a voice by its slot address. • Embedded: The task control block address as the owner id.
Watch out: The identifier is only unique during the object's lifetime: remove all registrations before returning. Zero-size objects may share an address. Do not log or persist such ids.
Seen in crossbeam: 76bd6a93 2018-05-20 Dedicated send and receive functions build their case id from the address of the local token. • 95b239db 2018-06-06 Renamed the constructor to hook and reserved the low values for waiting, aborted and closed.

### crossbeam-025 — Pack a flag below a counter and compare counters by wrapping signed distance
Lens: cpu-microopt · Source: crossbeam
Principle: Shift a counter left by one and use the lowest bit for a flag. Differences of two such words, computed with wrapping subtraction and an arithmetic shift, ignore the flag and stay correct when the counter overflows.
Why it is faster: Both values travel in one atomic load or store, so they always match each other. The distance needs a mask, a subtraction and a shift, with no branches and no unpacking. The wraparound no longer needs special treatment.
Applies elsewhere: Web / backend: Sequence numbers in protocols with limited width. • Native / systems: TCP-style sequence comparison, ring indices, version tags. • Audio / DSP / graphics: Sample clocks that overflow during long sessions. • Embedded: Millisecond tick counters that wrap after 49 days.
Watch out: Only valid if the true distance stays far below half the range. Flags in both operands need care: mask at least the one being subtracted.
Seen in crossbeam: ff0f17c6 2017-08-15 The global epoch advances in steps of two, leaving the lowest bit free. • 9e584ba6 2017-11-29 Fixed the distance: a signed wrapping difference replaced the smaller of two absolute differences.

### crossbeam-026 — Let the compiler choose a native atomic by size and alignment and fall back to a lock only otherwise
Lens: compiler-build · Source: crossbeam
Principle: In a generic atomic container, test at compile time whether the type has the size and at least the alignment of an integer atomic. If so, treat its bytes as that integer. Zero-size types need no operation at all.
Why it is faster: The tests are constants and vanish from the binary, leaving a single load or exchange instruction for most real types. Flags, enums, indices and small pairs get lock-free access without a special version for each type.
Applies elsewhere: Web / backend: Choose a typed-array atomic for values that fit an integer, messages otherwise. • Native / systems: Generic atomics, memcpy with constant sizes, small-value paths in containers. • Audio / DSP / graphics: Two 32-bit floats packed in one 64-bit atomic give a consistent stereo pair. • Embedded: Offer a compile-time error instead of the lock fallback if interrupts use the cell.
Watch out: Bytewise comparison sees padding bytes and different encodings of equal values, so compare-and-swap must loop when values are equal but bytes are not. Missing alignment silently selects the slow path; expose an "is lock-free" query.
Seen in crossbeam: 6756505c 2018-07-29 Added AtomicCell, which uses native instructions where possible and locks otherwise. • 2b7634ea 2019-01-27 Support for 128-bit integers. • 11fbf059 2019-12-18 Uses the 8-, 16-, 32- and 64-bit integer atomics so that types of these sizes become lock-free on stable compilers as well. • 62885087 2026-02-17 Raised the alignment of the timer value to 16 so that it qualifies for the 128-bit form.

### crossbeam-031 — Store the variant tag in the handle and point straight at the concrete object
Lens: memory-layout · Source: crossbeam
Principle: If a public handle hides several implementations, make the handle a tag plus a pointer to the concrete object instead of a pointer to a wrapper that contains a tag. Best when handles are copied and dispatched often and the variant never changes.
Why it is faster: The branch on the variant no longer needs a memory load, and each concrete object has exactly its own size and alignment instead of that of the largest variant. The handle stays at two words and passes in registers.
Applies elsewhere: Web / backend: Pick the storage driver once and keep the bound functions in the client object. • Native / systems: File or socket abstractions, allocator front ends, tagged references in interpreters. • Audio / DSP / graphics: Sample sources (memory, disk, synth) behind one handle. • Embedded: Driver handles with the device type in the handle instead of in slow external memory.
Watch out: Handles that were one word grow to two, and two-word handles cannot be swapped with an ordinary single-word atomic. With many variants the switch costs code size.
Seen in crossbeam: 12b839d9 2018-12-30 "Reduce the size of Receiver": handles became an enum of pointers to typed channels. The merge 4de4325e gives the sizes: Receiver 32 to 16 bytes, Sender 8 to 16 bytes.

### crossbeam-034 — Store a small constant in the low bits of the reference count
Lens: memory-layout · Source: crossbeam
Principle: If an object carries a small number that never changes, such as a height or size class, place it in the low bits of an atomic count and count in steps above it. One word then answers both questions.
Why it is faster: It saves a field plus padding in each node and often a cache line, and one load yields both values. Increments and decrements by the step leave the low bits alone, so no additional masking is needed when counting.
Applies elsewhere: Web / backend: Compact flags plus counter in one integer column updated atomically. • Native / systems: Object headers, page descriptors, handles with generation and index. • Audio / DSP / graphics: Voice id with generation in one word. • Embedded: Saves RAM in structures that exist in large numbers.
Watch out: The count loses bits; test for overflow, since a carry out of the top or a borrow into the low bits destroys both. The small value must really be constant.
Seen in crossbeam: 04b38a24 2018-02-25 Skip list nodes keep height and reference count in a single atomic: five bits for the height, the count above. • 762412be 2018-03-11 Writes count and height together when a node is created and checks for overflow when incrementing.

### crossbeam-036 — Let the slot bits decide which reader frees a shared block
Lens: allocation · Source: crossbeam
Principle: Give each slot a "read done" bit and a "destroy" bit. The reader of the last slot walks over the others; if one is still being read, it leaves the destroy bit there and stops, and that late reader continues the walk when it finishes. Every slot must be read exactly once.
Why it is faster: General schemes such as epochs or hazard pointers need a full fence per operation and delay the free. Here the bookkeeping rides on an atomic the slot needs anyway. Memory returns to the allocator the moment the last reader is done, so blocks are reused while still in cache.
Applies elsewhere: Web / backend: Free a shared request buffer when the last handler finishes, with the handler itself doing the work instead of a sweeper. • Native / systems: Block-based queues, shared receive buffers, batched I/O completions. • Audio / DSP / graphics: Release a shared audio buffer after the last consumer node has read it. • Embedded: Return a packet buffer with several fragments to its pool without a garbage task.
Watch out: It relies on each slot being consumed exactly once and on nobody loading the block pointer after its last slot was claimed. The free may land on a latency-critical reader.
Seen in crossbeam: 05554e65 2018-12-28 Introduced the read and destroy bits in the unbounded channel; its merge (bb51468b) names eager reclamation as a goal. • 3f7be954 2019-01-09 The injector queue uses the same destruction hand-off. • 74113a9a 2019-01-17 SegQueue dropped epoch reclamation for this scheme; the merge (5226b171) explains that no pin and no full fence per operation are needed and reports mpmc 0.336 to 0.186 s, mpsc 0.261 to 0.206 s and spsc 0.201 to 0.115 s.
Where it doesn't help: with 4 to 12 consumers: freeing blocks by epochs ran 1.10-1.89x faster, and a plain count of finished reads for each block was up to 1.5x faster

### crossbeam-038 — Hand over a message through the waiting thread's own stack
Lens: allocation · Source: crossbeam
Principle: When a sender and a receiver meet, one of them is asleep. Place the transfer slot on the sleeper's stack, publish its address in the wait queue and let the peer read or write it directly. The sleeper must not return before the peer sets a ready flag.
Why it is faster: No heap packet, no copy into a shared buffer and no lock around the message: pairing up already gives the peer exclusive use of the slot. The message is moved once, between the two threads that need it.
Applies elsewhere: Web / backend: Resolve a waiting consumer's promise directly with the value instead of storing and re-reading it. • Native / systems: Synchronous channels, futures joined by a blocked thread, direct switch IPC. • Audio / DSP / graphics: An offline render thread waiting for a block can offer its own buffer as the destination. • Embedded: Rendezvous messages between tasks without a message pool.
Watch out: If the wait is cancelled, the sleeper has to be sure that no peer is about to touch the slot before it returns; otherwise the peer writes into a dead stack frame. Setting the flag must be the peer's final access.
Seen in crossbeam: 130d7732 2018-05-20 "Speed up the zero case": put the wait lists under one lock with the channel state. • 3293c1a0 2018-06-05 "Optimize zero-capacity flavor": removed the mutex around the message in the packet, since pairing already guarantees exclusive access.

### crossbeam-039 — Put both sides' counts and the shared state into one allocation, and let the second side free it
Lens: allocation · Source: crossbeam
Principle: An object with two groups of owners, such as senders and receivers, needs one count per group so that each group's end can be noticed. Keep both counts and a destroy flag in the same block as the object; when a group reaches zero it swaps the flag, and whichever group finds it already set frees the block.
Why it is faster: A general shared pointer around an object that holds two more counts updates two counters per clone and per drop. With the counts built in, clone and drop touch one word, the handle is a single pointer, and no third count is required.
Applies elsewhere: Web / backend: A stream shared by a reader and a writer half: the half that closes last releases the socket. • Native / systems: Channels, pipes, split sockets, shared memory segments. • Audio / DSP / graphics: Ring buffer shared by an engine and a plugin side with separate lifetimes. • Embedded: Buffers shared by two tasks: a single flag replaces a count.
Watch out: The free may only happen after the swap, never on the strength of the disconnect call, because the other side may still be inside its own disconnect.
Seen in crossbeam: 12b839d9 2018-12-30 Moved sender and receiver counts into a counter object that wraps the channel; the merge 4de4325e mentions less reference counting. • 9178ce15 2019-05-21 Added the destroy flag, fixing a race in which the disconnect result alone decided who frees.

### crossbeam-044 — Give every ring slot a turn number so producers and consumers claim slots without a lock
Lens: concurrency · Source: crossbeam · Also: Valkey, QuestDB, .NET, LMAX Disruptor
Principle: Store in each slot of a bounded ring the ticket it is waiting for. A thread compares the slot's number with its own index: equal means the slot is ready for it, so one compare-and-swap on the index claims it. The ring must have a fixed capacity and items must be movable in one step.
Why it is faster: A lock makes every operation wait for the whole critical section of every other one, and a preempted holder stops everybody. With turn numbers the only shared write between two producers is one compare-and-swap; the copy of the item happens outside any exclusion, in a slot that nobody else may touch. The cost is one extra word per slot.
Applies elsewhere: Web / backend: Bounded in-process work queues between request handlers and a worker pool. • Native / systems: Multi-producer multi-consumer rings for loggers, buffer pools and packet descriptors. • Audio / DSP / graphics: Command queues from several UI or game threads into a render or audio thread that must not take a lock. • Embedded: Interrupt-to-task rings on multi-core parts, with capacity fixed at build time.
Watch out: A thread that stalls between claiming and publishing blocks that one slot, so the structure is not strictly lock-free. Counters must be wide enough not to come round to the same value while a thread sleeps; compare wrapped counters by difference, not with a plain less-than. If only one thread produces, it needs no compare-and-swap, only a store of the slot number. For a queue without a limit, freeze the full ring and link a larger one; no item is copied. Places claimed by fetch-and-add and marked per slot were 1.8-6.1x faster than announcing in turn, for 2 to 7 senders without a pause.
Seen in crossbeam: 3711f6ce 2018-04-15 The bounded channel works on per-entry lap numbers: compare the entry's lap, advance the index with a weak compare-and-swap, write the message, then publish by storing the new lap with release ordering. • 3c93458e 2018-12-28 Reworked the scheme so that a written slot carries index + 1 and a read slot carries index + one lap, which makes the readiness test a plain equality. • Also seen in Valkey (valkey-099): a3a839972f 2026-04-13 Replaces one single-consumer queue per thread by this shared ring from the main thread to the I/O threads. The message reports 8% to 17% more throughput for the whole redesign, which has further parts. • 5abf79e0e3 2026-04-23 Allocates the cell array on a cache-line boundary, because the plain allocator does not promise that in every build. • Also seen in QuestDB (questdb-081): 0acc614fe0 2024-09-27 Added a queue without a limit, a reduced port of the .NET `ConcurrentQueue` as its comments say: rings with a sequence number in each slot, padded head and tail, and a new ring of double size when one is full. • Also seen in .NET (dotnet-218): 1a7d6c601b 2016-12-06 Rewrote the concurrent queue as a linked list of such ring segments. A segment is reused as long as it does not fill up. • d0ab26a4de 2018-11-27 Read the array reference of the segment into a local variable once per operation; the message reports about 10% more throughput. • Also seen in LMAX Disruptor (disruptor-029): 4ec64e2687 2011-04-25 The first code uses the waiting form: a producer spins until the published position is just before its own. • 4f41351d8e 2012-07-16 The third version marks slots instead. The mark was a single bit that flips on every trip round the ring. • c6d74ced69 2012-08-24 Producers no longer advance a published position after marking; the shared position now says how far slots are claimed, and the marks say what is filled. • a072c2f4f0 2012-09-03 The mark became the full round number, in a plain integer array with ordered access. • 6e49c36bda 2013-04-12 The consumer looks once per wait for the last position of the unbroken run, and then reads the records without a check for each.
Where it doesn't help: for quick items with many threads on both sides: use `folly-130` (Assign queue slots by fetch-and-add tickets); tickets by fetch-and-add were 2.0-2.1x faster with 6 senders and 6 receivers, and 1.6-3.0x with 3 or 7 workers • when several threads send to one reader without a pause: use `seastar-110` (One single-producer/single-consumer ring per pair of cores); a ring of its own for each sender was 16-32x faster • when several threads send to one thread that has a deadline: use `supercollider-082` (Serialise the producers with a lock so that the critical consumer reads a simple ring); a lock among the senders before a simple ring gave the receiver 0.82-5.41x over one lock for all, this 0.36-2.27x

### crossbeam-045 — Read the other side's index only when the slot itself suggests full or empty
Lens: concurrency · Source: crossbeam · Also: .NET
Principle: A ring push usually loads the consumer index to test for full, and a pop loads the producer index to test for empty. If each slot already says whether it is ready, take that as the normal test and look at the opposite index only when the slot is not ready.
Why it is faster: The opposite index is written on every operation by the other side, so reading it pulls a modified cache line from another core each time. The slot has to be touched anyway. In steady state the queue is neither full nor empty, and the expensive load and the fence that must precede it disappear from the common path.
Applies elsewhere: Web / backend: Check a local "probably has room" hint before querying the shared rate-limit or quota counter. • Native / systems: Single-producer rings, descriptor rings and log buffers where head and tail live on different cores. • Audio / DSP / graphics: Sample FIFOs between a decoder thread and the audio callback. • Embedded: DMA rings: test the ownership bit in the descriptor before reading the controller's index register over a slow bus.
Watch out: The slow path needs the fence. Without it a stale opposite index can report full on a ring that has already been drained, and a thread may go to sleep on that wrong answer.
Seen in crossbeam: 7d3f7f05 2018-12-25 The array channel moved the load of the opposite index, now relaxed behind a sequentially consistent fence, onto the path where the slot stamp already hints at full or empty. • 05554e65 2018-12-28 The block-based channel does the same for receivers: tail is loaded behind a fence only if the block being read may be the last one. • Also seen in .NET (dotnet-219): e424fbb097 2017-10-25 Brought a single-producer single-consumer queue into the library with the channels; it links such rings and grows. • 2c87bd2b64 2026-07-20 Used such a queue as the pool of reusable segment objects of a pipe, so that reader and writer work at different ends of it.
Where it doesn't help: for one quick sender and one quick receiver on a large ring, such as 65,536 slots: use `aeron-066` (Check against a local snapshot of another thread's value, and refresh it only when exhausted); a local copy of the other side's index was 1.3-1.4x faster • when one side is slower by about 60 ns for each item: all forms of the ring tied, 0.97-1.04x

### crossbeam-048 — Choose the wait according to why the attempt failed
Lens: concurrency · Source: crossbeam
Principle: Separate two kinds of failure. If a compare-and-swap lost, another thread succeeded and the state is already good, so pause briefly and retry. If the state shows a peer halfway through an operation, nothing will change until that peer runs, so escalate to yielding.
Why it is faster: After a lost race the retry normally succeeds within nanoseconds and a yield would throw away a whole scheduling round. When a peer was preempted in mid-operation, no amount of spinning helps and only giving up the processor lets it finish.
Applies elsewhere: Web / backend: On a version conflict retry at once; on "locked by another job" back off for longer. • Native / systems: Any lock-free structure in which a claimed slot can be observed before it is filled. • Audio / DSP / graphics: Distinguish a contended voice pool from a voice that is still being released by a slower thread. • Embedded: Bus arbitration lost versus device busy.
Watch out: The classification must be right. Pure spinning on an unfinished peer turns into a stall as long as a full time slice when threads outnumber cores.
Seen in crossbeam: 56db0970 2018-09-16 "Optimize backoff": split the single backoff into a pure spin and a snooze that starts yielding, and chose one per failure site. • 31c2e7c5 2018-09-17 Revised which sites of the list channel spin and which snooze. • 7d3f7f05 2018-12-25 The array channel spins after a lost exchange and snoozes when the stamp shows an unfinished peer.
Where it doesn't help: with far more threads than processors, such as 72 on 24: yielding after every failure was 2.2-2.5x faster, and one staged policy for all failures ran 1.03-1.18x faster

### crossbeam-050 — Record a fact that can no longer change in your own word and skip the shared check
Lens: concurrency · Source: crossbeam
Principle: If a costly look at another thread's state establishes something that stays true for the next N operations, store it as a bit in the word your side already uses. Later operations test the bit and skip the look. The fact must be monotonic until a known boundary at which you clear the bit.
Why it is faster: In a queue made of blocks, once a consumer has seen that the producer moved on to a later block, the current block can never be empty in front of it. One observation pays for a whole block of receives that need neither the fence nor the load of a line the producers keep modifying.
Applies elsewhere: Web / backend: After seeing that a later page exists, stop asking for the total count until the page boundary. • Native / systems: Segmented logs: once a newer segment exists, the older one is sealed and needs no length check. • Audio / DSP / graphics: Streaming decoders: once the next chunk is queued, skip the underrun check inside the current one. • Embedded: Double buffering: a "next buffer ready" bit makes the per-sample check local.
Watch out: The bit has to be cleared at the boundary, together with the index change, or a consumer runs into unwritten slots.
Seen in crossbeam: 05554e65 2018-12-28 The rewritten unbounded channel keeps a bit in the head index meaning "this is not the last block", so receivers skip the fence and the tail load for the rest of the block. • 3c93458e 2018-12-28 Gave the mark bit one shared constant used for both ends of the channel. • 74113a9a 2019-01-17 SegQueue uses the same bit after its rewrite.

### crossbeam-052 — Finish a stalled peer's last step instead of waiting for it
Lens: concurrency · Source: crossbeam
Principle: Split an update so that its second half can be done by anyone, for example linking a node and then moving the tail pointer. A thread that finds the first half done performs the second half itself with a compare-and-swap and goes on.
Why it is faster: Waiting for a preempted thread costs up to a full time slice. Helping costs one compare-and-swap, and whichever thread comes second sees a harmless failure. Progress no longer depends on any particular thread being scheduled.
Applies elsewhere: Web / backend: A worker that finds a half-completed two-step job finishes the idempotent second step instead of waiting for a lease to expire. • Native / systems: Linked queues, resizable hash tables with cooperative migration. • Audio / DSP / graphics: Any thread that needs the next graph version completes the pointer swap. • Embedded: A task that finds a half-done log rotation finishes it.
Watch out: The second half must be idempotent, and nodes must not be freed and reused while helpers may hold them. Helpers all hitting one word add contention, so back off between attempts.
Seen in crossbeam: a93ebace 2015-12-16 The first linked queue calls it helping: if the node taken as the tail already has a successor, the pusher moves the tail pointer forward. • 030a3f58 2018-09-12 "Move the tail pointer forward instead of spinning" applied it to the list channel. • 89ec83d6 2018-09-16 Receivers that hit the end of a block help to install the next block rather than waiting for it.

### crossbeam-054 — Let one compare-and-swap decide which of many events wakes a waiter
Lens: concurrency · Source: crossbeam
Principle: A thread that waits on several sources registers one shared state word with all of them. Whoever wants to complete the wait must change the word from WAITING to its own identifier. Exactly one succeeds; all others move on to the next waiter.
Why it is faster: Without the word, sources must share a lock or a waiter must sort out double completions afterwards. The single exchange gives an exclusive claim with no lock held across sources, and carries the winner's identity in the same write. Timeouts and cancellation use the same word.
Applies elsewhere: Web / backend: First response wins: hedged requests settle one promise and cancel the rest. • Native / systems: Select or epoll-like multiplexers, futures joined with a timeout. • Audio / DSP / graphics: A voice that is to be stolen or released: whichever request claims it first acts. • Embedded: A task that waits for "data or timeout or abort" gets one unambiguous reason.
Watch out: The state must be reset between waits, and a late claimant may still hold a reference to it. Unregister from the losing sources before reusing the object.
Seen in crossbeam: bcd588de 2017-07-27 Selection is a compare-and-swap of a per-thread select_id from zero to the winning case. • 95b239db 2018-06-06 Split the word's values into waiting, aborted, closed and case number, so closing and timing out are claimed the same way.

### crossbeam-055 — Claim the next tick with one atomic step, then sleep without holding anything
Lens: concurrency · Source: crossbeam
Principle: For a shared periodic event, keep only the next due time in an atomic word. A receiver advances it by one period first, thereby owning the old time, and then sleeps until that time. Late receivers advance from the present so that missed ticks do not pile up.
Why it is faster: A mutex held during the check serialises all receivers, and sleeping first wakes the whole crowd for one tick. Claiming first gives each sleeper its own due time, so every thread wakes once and no wake-up is wasted.
Applies elsewhere: Web / backend: Shared rate limiting: reserve the next free time slot, then delay the request until then. • Native / systems: Pacing of network sends, periodic jobs shared by a pool. • Audio / DSP / graphics: Reserve sample positions on a timeline from several sequencer threads. • Embedded: Tasks that share one periodic bus slot.
Watch out: A receiver that claims a tick and is then cancelled has consumed it. If the caller has a timeout, compare it with the due time before claiming.
Seen in crossbeam: ac4b83d9 2018-12-21 Replaced the mutex around the tick channel's due time by an atomic cell. • 9b67a8ae 2019-12-24 Receivers advance the due time first and sleep afterwards; the merge 833ec650 describes this as the fix for tick drift. • 62885087 2026-02-17 Aligned the time value to 16 bytes so that platforms with 128-bit atomics handle it without a lock.

### crossbeam-056 — When a full ring should drop its oldest item, overwrite it in one combined step
Lens: concurrency · Source: crossbeam
Principle: If only the latest N items matter, provide an operation that advances head and tail together and swaps the new item with the oldest one. That beats a loop of failed push, pop and push again.
Why it is faster: The emulation needs at least three contended operations, and between the pop and the second push another producer can take the free slot, so under pressure it loops. The combined step claims the slot once and leaves the ring full throughout.
Applies elsewhere: Web / backend: Live dashboards and price feeds that only need the newest states. • Native / systems: Flight-recorder traces, telemetry buffers. • Audio / DSP / graphics: Metering and scope data from the audio thread to the UI. • Embedded: Sensor histories where fresh samples matter more than complete ones.
Watch out: Items are lost by design; count them if anyone may care. The evicted value has to be destroyed by someone, so return it to the caller.
Seen in crossbeam: bd75c3c4 2022-02-15 Added force_push to ArrayQueue. The merge 0081fcc5 compares it with the emulated loop: with 8 producers, 8 consumers and capacity 1 the time fell by 28.8% (throughput +40.4%), with 15 producers and 1 consumer by 43.9% (+78.4%); no change was detectable at capacity 16.
Where it doesn't help: when about 12 threads push at once: a single mutex around the ring was 1.3-1.5x faster • with one thread: it tied with a pop and a push, 0.95-1.03x

### crossbeam-057 — Use an expensive exchange only when owner and thief could meet on the last item
Lens: concurrency · Source: crossbeam · Also: oneTBB
Principle: In a double-ended queue the owner works on one end and thieves on the other. As long as more than one item is left they cannot collide, so the owner pops with plain writes, one fence and a comparison, and needs a compare-and-swap only for the last item.
Why it is faster: A read-modify-write on the index thieves use pulls a contended line and serialises the core. Popping one's own newest task is by far the most frequent operation, and it nearly always finds more than one item.
Applies elsewhere: Web / backend: Local job lists per worker, with coordination only when another worker takes over jobs. • Native / systems: Task schedulers, parallel garbage collectors, per-CPU free lists with stealing. • Audio / DSP / graphics: Per-core render job queues. • Embedded: Two-ended buffers with a task at one end and an interrupt at the other.
Watch out: The fence between the store of back and the load of front is essential even on x86. A thief must read front first, fence, then back, and must claim before it trusts the item it read. In a simpler variant all thieves hold a lock, and the owner takes that lock only when the two ends touch.
Seen in crossbeam: 6e382b95 2015-12-11 Added the Chase-Lev work-stealing deque, in which only the pop of the last element needs a compare-and-swap. • 977bbb7f 2016-02-02 Weakened its orderings according to the published version for weak memory models: relaxed owner accesses plus one full fence in pop. • Also seen in oneTBB (onetbb-033): 51c0b2f7 2020-09-25 Source import. src/tbb/arena_slot.cpp: get_task does "T = --tail" with a full fence, compares head with T, and locks the pool only when head has passed T. • f9955004 2025-12-19 Reworked get_task and steal_task so that the near-empty path interacts better with the scheduler's out-of-work check. • 01badbeb 2026-03-25 Reverted that rework three months later. • 00eb0fe3 2026-08-27 Reapplied the rework.
Where it doesn't help: for one task at a time and no thieves: a first-in first-out ring with a compare-and-swap was 1.2-1.3x faster

### crossbeam-059 — Cut a batch at the block boundary so that one exchange claims all of it
Lens: concurrency · Source: crossbeam
Principle: When consuming from a queue made of blocks, limit the batch to the items left in the current block. The whole range is then claimed by a single compare-and-swap on the head index and copied from one piece of memory.
Why it is faster: One contended operation is shared by dozens of items. No loop crosses into the next block, so no pointer that may not have been published yet is needed inside the claim, and the copy runs over contiguous memory.
Applies elsewhere: Web / backend: Reserve a range of ids or offsets with one update and work through it locally. • Native / systems: Log readers, ring drains, page-wise allocation of free slots. • Audio / DSP / graphics: Read from a circular buffer in at most two contiguous copies. • Embedded: DMA from a ring: one transfer up to the wrap, then the next.
Watch out: After the claim each slot may still be in the middle of being written; wait for each slot's ready bit. The claim of the last slot also brings the duty to move on to the next block.
Seen in crossbeam: 3f7be954 2019-01-09 The injector's batch steal advances the head index over several slots at once, never beyond the end of the block. • 39ffb85b 2022-08-30 Kept that rule when the batch limit became a parameter.
Where it doesn't help: for requests of about 200 items on 4 to 12 threads: one claim that may cross block borders was 1.6-1.9x faster

### crossbeam-061 — After a failed unlink go on from the link you were given instead of restarting
Lens: concurrency · Source: crossbeam
Principle: When a traversal helps to remove a dead node and loses the race, the compare-and-swap returns the current link. If this shows that the predecessor is still alive, continue there; go back to the start only if the predecessor itself has been removed.
Why it is faster: Restarting makes the cost of a disturbance proportional to the distance already covered, and under contention long lists may never be completed. Continuing costs nothing extra, because the needed pointer has already been returned.
Applies elsewhere: Web / backend: Resume pagination from the last valid cursor after a conflict, not from page one. • Native / systems: Lock-free lists, B-link trees, directory walks with concurrent renames. • Audio / DSP / graphics: Rarely relevant; the same applies when walking node lists that a UI thread edits. • Embedded: Shared linked lists of timers or connections.
Watch out: The new link may again be a marked node, so the loop has to test it like any other. Callers that rely on having seen each element exactly once still need the restart signal.
Seen in crossbeam: 4399c72b 2019-05-14 "Reduce stall in list iteration": the iterator uses the returned link and restarts only if the predecessor is marked as deleted. • 2db6d988 2019-06-16 Review follow-up on the same code path.

### crossbeam-062 — Delete by setting a spare pointer bit, and unlink during later traversals
Lens: concurrency · Source: crossbeam
Principle: Aligned addresses have zero low bits. Set one of them in the node's next pointer to mark the node as removed; that is a single atomic step without searching for the predecessor. Traversals that pass by unlink marked nodes.
Why it is faster: Deletion becomes constant time instead of a search. Mark and successor are in the same word, so nobody can insert behind a removed node by accident. Unlinking shares cache misses with traversals that happen anyway.
Applies elsewhere: Web / backend: Soft-delete column plus removal during the next compaction. • Native / systems: Lock-free lists, open-addressing tables, log-structured storage. • Audio / DSP / graphics: Mark voices as finished and remove them during the next mixing pass. • Embedded: Mark connection entries as dead; the main loop tidies up.
Watch out: Without traversals nothing is freed. Memory can only be released once no reader can hold the node. Every use of the pointer must mask the bit.
Seen in crossbeam: 206d662a 2017-07-25 The participants registry marks an entry as deleted with an atomic OR on its next pointer when a thread exits. • 04b38a24 2018-02-25 The skip list marks all levels of a node's tower in this way and unlinks during searches.

### crossbeam-064 — Do not raise the version when a locked section changed nothing
Lens: concurrency · Source: crossbeam
Principle: If a thread takes the write side of a versioned lock but in the end does not modify the data, for example after a failed compare or a fallback read, let it restore the old version on release.
Why it is faster: Raising the version makes every reader that is currently copying throw its work away. Restoring it tells them the truth, namely that their copy is valid. Failed exchanges are common under contention, so this avoids a chain of needless retries.
Applies elsewhere: Web / backend: Do not bump an entity's version or invalidate caches when an update leaves it equal. • Native / systems: Seqlocks, MVCC rows, dirty flags on pages. • Audio / DSP / graphics: Do not recompute filter coefficients if the parameter message carries the old value. • Embedded: Skip the flash write and the sequence number if the record is unchanged.
Watch out: Only correct if really nothing was written, not even temporarily. Write and undo still needs a new version.
Seen in crossbeam: 5123ec49 2018-08-09 The write guard has an abort method that puts the old stamp back; it is used by the locked read and by failed exchanges. • b309d2f6 2020-05-19 Added a test that an aborted write leaves the stamp as it was.
Where it doesn't help: when the check for a change needs no lock: comparing with a lock-free read before locking was up to 16x faster • in most other loads: it tied with always raising the version, 0.8-1.6x

### crossbeam-066 — Split a read-mostly lock into shards: read one, write all
Lens: concurrency · Source: crossbeam
Principle: Use several complete reader-writer locks, each on its own cache line. A reader locks only the shard belonging to its thread; a writer locks all in a fixed order. Worthwhile if reads far outnumber writes.
Why it is faster: Even without any conflict, taking a read lock increments a counter that all readers share, and that line moves from core to core. With shards most readers write only to lines of their own. Writes become more expensive by the number of shards.
Applies elsewhere: Web / backend: Route tables and feature flags read by each worker, replaced rarely. • Native / systems: Global registries, mount tables, plugin lists. • Audio / DSP / graphics: Read-mostly routing data for worker threads, not for the callback itself, which should not lock. • Embedded: One reader lock per core.
Watch out: Dense small thread indices are needed for even distribution; reuse those of finished threads. Frequent writes make this slower than one lock. A reader must unlock the same shard that it locked.
Seen in crossbeam: 2860dd39 2018-10-01 Added ShardedLock: readers choose a shard from their thread index, writers lock each shard in succession. • 6877244b 2020-09-06 Builds the array of shards in one allocation of exact size.
Where it doesn't help: with about 12 threads and one write in 10 accesses: a single lock ran 2.13-5.26x faster • when the data is rarely replaced: use `embree-079` (Give each reader thread its own counter and let the writer check them all); a counter for each reader was 1.1-2x faster, and cached snapshots 4-9x • for a set that grows, with one new id in 10 questions: use `duckdb-146` (Copy-on-write snapshots so maintenance does not block readers or writers); replacing parts by copies gave 9.51-28.7x over one lock, this 0.38-3.77x

### crossbeam-071 — Report a lost race to the caller instead of retrying inside
Lens: scheduling · Source: crossbeam
Principle: Give a try-operation three results: got something, nothing there, or lost a race. The caller, which knows about alternatives, decides whether to try the same source again or go to the next.
Why it is faster: Looping inside the operation keeps threads on the most contended victim, exactly where they do most harm. Going to another victim turns the same time into useful work. The separate retry result also prevents a scheduler from going to sleep although work was available.
Applies elsewhere: Web / backend: Answer "busy, try another replica" instead of queueing on the hot shard. • Native / systems: Work stealing, trylock on sharded structures, allocator arenas. • Audio / DSP / graphics: If a voice is locked, take the next one. • Embedded: Non-blocking drivers that return "busy" separately from "no data".
Watch out: Callers who treat retry as empty can sleep with work pending. Make the result hard to ignore.
Seen in crossbeam: 6e382b95 2015-12-11 The first deque already distinguished empty, abort and data. • ce8ca4ab 2018-08-08 Extended the retry result to the owner's pop. • 3f7be954 2019-01-09 With the injector, the merge 73a15526 describes combinators that search all sources and repeat only if one of them answered retry.
