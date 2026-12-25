# Problems: amortization (54)

Format: `page | problem | search words`. The page is ../<page>.md.

- broadcast-to-subscribers | Send each published message to all subscribers of its topic. | fan-out, reference count, pubsub
- burst-flush-limit | Messages come in bursts to a queue; decide after how many of them they are sent in one write. | coalesce, writev, nagle
- changes-stored-in-a-slow-place | Bring changes of values into a slow store (disk, database, network) so that it holds the last value of each key. | write-back, debounce, coalesce, flush, dirty
- checksum-of-joined-blocks | Two blocks have a CRC-32 each; find the CRC-32 of both together without reading the bytes. | carry-less, matrix, concatenate
- cleaning-paid-by-those-who-take | Old room has to be looked through before it can be given out again; choose when this is done, while requests wait. | sweep, garbage collector, reclaim
- clear-reused-hash-set | Count the different values of one group after the other with a hash set that is used again for each group. | distinct, group by
- counters-that-decay | Count events in a large table where every counter loses half of its value in each time window. | limiter, saturating, clock, half-life
- counts-that-give-a-vector-its-number | Give a vector of n whole numbers, whose magnitudes add up to k, its number among all such vectors. | pvq, combinatorial number, enumeration, binomial, opus
- entries-of-a-new-period | Entries of an index are made anew for each day; do not make all of them in the same moment at midnight. | jitter, rollover, spread, daily, lock convoy
- equal-keys-from-several-inputs | Merge sorted inputs from producers with bounded buffers, and choose an input when several show the same key. | streaming, distinct, k-way merge
- event-list-that-came-back-full | An event loop asks for ready events with a list of limited length and has to decide when to ask again. | epoll, event batch, starvation, poll, io_uring
- flush-at-least-every-few-steps | Work must be flushed after at most 20 steps, and also when somebody asks for it. | coalesce, timer
- hand-items-to-other-thread | Pass items from one or several threads to one receiving thread that sleeps when there is nothing to do. | mpsc, wakeup, futex, eventfd, batching
- handles-made-since-the-last-round | After each batch of new entries, visit the new ones, release those whose object is already dead, and leave the old entries alone. | weak reference, garbage collector, young
- hash-table-churn-deletions | Keep an open-addressing table fast while entries are added and deleted all the time. | tombstone, open addressing, backward shift, linear probing
- heap-cleaned-or-grown | Decide in a heap with a copying collector whether to clean or to grow when it is full. | garbage collector, heap size, occupancy, semispace
- history-moved-in-a-buffer | Keep the last W bytes of a stream in a buffer for a search for repeats, together with a table of positions. | sliding window, ring buffer, lz77, deflate, match finder
- insert-while-the-table-grows | Insert new keys into a hash table that has to grow while it is in use, and look keys up afterwards. | incremental rehash
- last-row-end-of-a-block | Find the end of the last complete row in a block of text, so that the rest goes to the next block. | csv, memrchr, quote, newline
- letters-drawn-from-an-alphabet | Make a random text, such as a password, from an alphabet; every letter has the same chance, and each call of the strong generator is expensive. | rejection sampling, modulo bias, csprng, random number, bias
- longest-pause-of-a-collector | Free the dead objects of a heap when no free object is left. | sweep, garbage collector, free list
- many-small-records-on-disk | Write, read and remove 300 small records. | small object, sqlite
- memory-reserved-from-a-shared-pool | For each chunk of work, a thread reserves the memory it needs from a pool with a limit that all threads share. | memory accounting, quota
- memory-that-grows-in-small-steps | Open a reserved range of addresses step by step as a memory grows, and set it back for the next user. | commit, system call, realloc, mprotect
- messages-of-a-handshake-in-packets | Send the messages of one flight of a conversation in sealed packets (the times here are worked out in a model, not measured). | quic, datagram, coalesce, tls
- messages-of-several-threads-on-one-connection | Several threads send messages on one connection (the times here are worked out in a model, not measured). | combining, writev, corking, mutex
- mix-buses-silent-at-each-block | Many sound buses must be silent at the start of each block, but only some are written in it. | silence, zeroing
- numbers-stored-in-the-smallest-width | Collect whole numbers in a column with 1, 2, 4 or 8 bytes for each, as many as the largest one needs. | adaptive width, widen, narrow, builder
- optional-work-while-a-program-starts | Optional work, such as better code or merging, appears while a program starts; choose when to do it. | startup, idle, timer, delay
- owner-of-each-item-in-a-batch | Each item of a batch names its owner by a number; add a value of the owner to each item. | join, dictionary, run, broadcast
- pictures-through-a-bounded-cache | Draw items whose finished pictures are kept in a cache with a limit in bytes. | glyph cache, lru, eviction, texture atlas, sprite
- pointer-stores-reported-while-marking | While a garbage collector marks, every store of a reference must tell it the new target. | write barrier, concurrent mark, garbage collection, snapshot
- queue-with-holes-at-its-end | Items are added at the end of a queue, and the oldest one that fits the asker is taken, often from the middle. | deque, compaction, tombstone, task queue, vecdeque
- rare-requests-to-a-hot-loop | Let a hot loop notice rare requests of other threads (stop, collect, a new version of its code). | safepoint, interrupt, polling, page protection
- read-announcements-for-a-loaded-file | Tell the system which part of a mapped file will be read next, but without a system call for every read when the file is in memory anyway. | read-ahead, madvise, page cache
- references-held-in-variables | An interpreter copies counted references between variables, arguments and shared cells. | reference count, refcount, borrow
- reports-for-a-list-of-ids | Fetch the reports for 200 ids from a service far away, when only a few ids have one. | parallel requests, concurrency, bloom filter
- requests-for-a-flush-from-many-callers | Many callers ask for the data written so far to be flushed; a flush takes seconds, and its result may serve several of them. | group commit, fsync, coalesce, single flight
- response-replaced-while-the-sound-goes-on | Replace the long response of a convolution in blocks while sound runs through it, without a block that takes too long. | crossfade, partitioned convolution, reverb, real-time
- rows-rewritten-by-late-rows | Sorted rows are kept in files while batches with some late rows arrive; write as few rows as possible a second time. | compaction, write amplification, time series, late data
- rows-sent-to-several-consumers | Several threads take batches of rows apart and pass each row to one of many queues, which are read by other threads. | exchange, mutex
- shrink-during-many-deletes | Delete many keys of an open hash table in one go; the table is allowed to get smaller. | bulk delete, rehash, rebuild, tombstone
- sine-and-cosine-of-angles | The sine and the cosine of every angle of a list of 32-bit floats. | sincos, range reduction, trigonometry
- single-loads-of-a-slow-source | Many callers each load one key from a slow source that can also answer for many keys in one call. | dataloader, coalesce, n+1, multi get
- small-records-to-file | Write many small records to a file, one after the other. | buffered write, writev, system call
- small-records-written-to-a-new-file | Write many small records to a new file. | buffered write, mmap, preallocate
- speed-from-measurements | Say how fast something runs at the moment, from measurements of an amount and the time since the last one, each off by up to 30%. | moving average, ewma, throughput, bandwidth estimate
- sum-of-two-parts-of-which-one-changes | Keep a sum of two parts, of which only one becomes invalid when the table of weights changes; the sum is read after each step. | nnue, accumulator, incremental update, neural network
- transformed-differences-of-two-sizes | Get the sums of the transformed differences of an 8 x 8 block both for its four 4 x 4 blocks and for the whole block. | satd, hadamard, encoder
- trips-to-a-shared-store | Each thread keeps a private stock of units from a shared store; decide how many units to fetch when the stock is empty. | per-cpu, thread cache, refill, slow start, allocator
- two-short-locks-in-a-row | At the end of a session, store it in a shared table, count it, and start a clean-up after every 255th. | sharded, session cache, tls
- use-counts-in-little-memory | How often was each key asked for lately, answered roughly from little memory; four counters for each key, the smallest counts, and all are halved from time to time. | count-min sketch, tinylfu, aging, decay, doorkeeper
- utf-8-test-of-a-text-column | Test whether every text of a column, lying in one block of bytes with a list of borders, is valid UTF-8. | validate, columnar, char boundary, ascii
- when-to-flush-messages | Send small messages of 100 bytes to another machine over a stream. | tcp, nagle, coalesce, buffered write

Pages in other lists that use a technique of this lens: 124. The lines of ../../index/amortization.md name them.
