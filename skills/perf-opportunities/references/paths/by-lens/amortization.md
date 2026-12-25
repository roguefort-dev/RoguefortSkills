# Problems: amortization (53)

Format: `page | problem`. The page is ../<page>.md.

- broadcast-to-subscribers | Send each published message to all subscribers of its topic.
- burst-flush-limit | Messages come in bursts to a queue; decide after how many of them they are sent in one write.
- changes-stored-in-a-slow-place | Bring changes of values into a slow store (disk, database, network) so that it holds the last value of each key.
- checksum-of-joined-blocks | Two blocks have a CRC-32 each; find the CRC-32 of both together without reading the bytes.
- cleaning-paid-by-those-who-take | Old room has to be looked through before it can be given out again; choose when this is done, while requests wait.
- clear-reused-hash-set | Count the different values of one group after the other with a hash set that is used again for each group.
- counters-that-decay | Count events in a large table where every counter loses half of its value in each time window.
- counts-that-give-a-vector-its-number | Give a vector of n whole numbers, whose magnitudes add up to k, its number among all such vectors.
- entries-of-a-new-period | Entries of an index are made anew for each day; do not make all of them in the same moment at midnight.
- equal-keys-from-several-inputs | Merge sorted inputs from producers with bounded buffers, and choose an input when several show the same key.
- event-list-that-came-back-full | An event loop asks for ready events with a list of limited length and has to decide when to ask again.
- flush-at-least-every-few-steps | Work must be flushed after at most 20 steps, and also when somebody asks for it.
- hand-items-to-other-thread | Pass items from one or several threads to one receiving thread that sleeps when there is nothing to do.
- handles-made-since-the-last-round | After each batch of new entries, visit the new ones, release those whose object is already dead, and leave the old entries alone.
- hash-table-churn-deletions | Keep an open-addressing table fast while entries are added and deleted all the time.
- heap-cleaned-or-grown | Decide in a heap with a copying collector whether to clean or to grow when it is full.
- history-moved-in-a-buffer | Keep the last W bytes of a stream in a buffer for a search for repeats, together with a table of positions.
- insert-while-the-table-grows | Insert new keys into a hash table that has to grow while it is in use, and look keys up afterwards.
- last-row-end-of-a-block | Find the end of the last complete row in a block of text, so that the rest goes to the next block.
- letters-drawn-from-an-alphabet | Make a random text, such as a password, from an alphabet; every letter has the same chance, and each call of the strong generator is expensive.
- longest-pause-of-a-collector | Free the dead objects of a heap when no free object is left.
- many-small-records-on-disk | Write, read and remove 300 small records.
- memory-reserved-from-a-shared-pool | For each chunk of work, a thread reserves the memory it needs from a pool with a limit that all threads share.
- memory-that-grows-in-small-steps | Open a reserved range of addresses step by step as a memory grows, and set it back for the next user.
- messages-of-a-handshake-in-packets | Send the messages of one flight of a conversation in sealed packets (the times here are worked out in a model, not measured).
- messages-of-several-threads-on-one-connection | Several threads send messages on one connection (the times here are worked out in a model, not measured).
- mix-buses-silent-at-each-block | Many sound buses must be silent at the start of each block, but only some are written in it.
- numbers-stored-in-the-smallest-width | Collect whole numbers in a column with 1, 2, 4 or 8 bytes for each, as many as the largest one needs.
- optional-work-while-a-program-starts | Optional work, such as better code or merging, appears while a program starts; choose when to do it.
- owner-of-each-item-in-a-batch | Each item of a batch names its owner by a number; add a value of the owner to each item.
- pictures-through-a-bounded-cache | Draw items whose finished pictures are kept in a cache with a limit in bytes.
- pointer-stores-reported-while-marking | While a garbage collector marks, every store of a reference must tell it the new target.
- rare-requests-to-a-hot-loop | Let a hot loop notice rare requests of other threads (stop, collect, a new version of its code).
- read-announcements-for-a-loaded-file | Tell the system which part of a mapped file will be read next, but without a system call for every read when the file is in memory anyway.
- references-held-in-variables | An interpreter copies counted references between variables, arguments and shared cells.
- reports-for-a-list-of-ids | Fetch the reports for 200 ids from a service far away, when only a few ids have one.
- requests-for-a-flush-from-many-callers | Many callers ask for the data written so far to be flushed; a flush takes seconds, and its result may serve several of them.
- response-replaced-while-the-sound-goes-on | Replace the long response of a convolution in blocks while sound runs through it, without a block that takes too long.
- rows-rewritten-by-late-rows | Sorted rows are kept in files while batches with some late rows arrive; write as few rows as possible a second time.
- rows-sent-to-several-consumers | Several threads take batches of rows apart and pass each row to one of many queues, which are read by other threads.
- shrink-during-many-deletes | Delete many keys of an open hash table in one go; the table is allowed to get smaller.
- sine-and-cosine-of-angles | The sine and the cosine of every angle of a list of 32-bit floats.
- single-loads-of-a-slow-source | Many callers each load one key from a slow source that can also answer for many keys in one call.
- small-records-to-file | Write many small records to a file, one after the other.
- small-records-written-to-a-new-file | Write many small records to a new file.
- speed-from-measurements | Say how fast something runs at the moment, from measurements of an amount and the time since the last one, each off by up to 30%.
- sum-of-two-parts-of-which-one-changes | Keep a sum of two parts, of which only one becomes invalid when the table of weights changes; the sum is read after each step.
- transformed-differences-of-two-sizes | Get the sums of the transformed differences of an 8 x 8 block both for its four 4 x 4 blocks and for the whole block.
- trips-to-a-shared-store | Each thread keeps a private stock of units from a shared store; decide how many units to fetch when the stock is empty.
- two-short-locks-in-a-row | At the end of a session, store it in a shared table, count it, and start a clean-up after every 255th.
- use-counts-in-little-memory | How often was each key asked for lately, answered roughly from little memory; four counters for each key, the smallest counts, and all are halved from time to time.
- utf-8-test-of-a-text-column | Test whether every text of a column, lying in one block of bytes with a list of borders, is valid UTF-8.
- when-to-flush-messages | Send small messages of 100 bytes to another machine over a stream.

Pages in other lists that use a technique of this lens: add-a-batch-to-a-sorted-list, add-many-ids-to-a-set, allocations-picked-for-a-profile, backlog-under-a-lock, best-pair-of-two-settings, best-sums-over-several-lists, blocks-appended-to-a-growing-array, blocks-given-back-to-their-owner, buffers-borrowed-by-several-threads, cache-by-identity-with-short-lived-objects, cache-that-fills-up, changes-to-keys-in-steps, check-of-types-with-shared-parts, check-sum-over-binary-polynomials, check-sum-with-powers-made-when-needed, checks-of-nested-headers, class-of-each-sample-by-a-tree, common-ancestors-in-a-history, common-versions-over-a-network, copy-of-a-whole-hash-table, counts-for-small-batches-of-blocks, counts-of-small-keys-in-short-calls, decoded-text-of-unknown-size, delay-memory-that-starts-silent, delay-of-a-few-or-many-samples, documents-cut-from-a-stream, end-of-a-head-that-arrives-in-pieces, entries-between-two-clean-ups, entries-not-used-for-a-while, entries-with-own-lifetimes, everything-reached-from-a-few-nodes, factor-that-separates-all-subsets, few-random-bytes-at-a-time, files-that-differ-between-folder-trees, folders-above-sorted-names, freed-numbers-shared-by-threads, gains-between-two-speakers, heap-where-most-objects-die, heights-of-a-tree-measured-again, id-in-one-of-many-packs, insert-a-sorted-batch-into-a-sorted-list, items-reached-from-roots, keys-looked-up-while-the-table-grows, launch-a-group-and-wait, leaves-emptied-by-deletes, line-ends-before-a-changing-cut, list-filled-by-appending, load-seen-by-all-cores, loads-repeated-in-straight-code, many-passes-over-one-input, median-of-the-last-samples, mirror-of-a-changing-table, names-gathered-in-a-chained-table, nearest-item-of-a-kind, nested-lists-into-one-list, nested-text-assembly, next-entry-that-is-still-open, noise-from-rows-at-halving-rates, norms-of-shrinking-columns, nudge-values-of-a-small-grid, numbers-below-a-bound-from-a-byte-stream, objects-marked-through-a-graph, objects-of-a-list-each-once, objects-that-reach-into-the-next-page, offsets-refreshed-after-each-change, one-queue-for-all-workers, one-ring-for-several-senders, one-timer-for-many-deadlines, output-whose-size-can-be-guessed, output-with-a-known-bound, packed-parts-one-after-another, parts-of-a-message-in-any-order, pivots-chosen-on-a-sketch, place-of-a-present-row, places-in-old-pages-to-look-at-again, polynomial-check-sum-of-a-message, quantiles-of-a-stream, questions-to-a-distant-source, queue-between-two-threads, random-identifiers-for-each-row, random-waiting-times, random-words-from-a-block-generator, rare-events-with-a-random-size, record-made-of-several-pieces, remove-many-from-an-ordered-list, repeat-short-pattern, repeated-operations-in-straight-code, requests-allowed-per-key, rest-of-a-private-buffer, results-stored-in-a-full-cache, rows-slightly-out-of-order, scopes-where-a-name-is-live, search-that-finds-few-matches, search-that-may-need-preparation, send-a-reply-of-many-pieces, sequences-joined-one-after-another, set-cleared-for-each-scan, several-filters-one-after-another, several-quantiles-of-one-list, shadow-of-a-box, sine-and-cosine-of-every-angle, sine-and-cosine-of-small-angles, size-of-the-young-area, size-table-before-fill, starts-of-words-in-a-text, steps-of-a-transaction-that-may-fail, sums-along-a-walk-through-a-tree, sums-over-image-windows, table-cleared-for-every-input, take-from-front-of-buffer, text-joined-piece-by-piece-then-read, threads-filter-into-one-array, three-steps-over-a-picture, tree-after-items-moved, uploads-of-changed-blocks, upright-edges-of-a-clip, uses-moved-to-another-value, uses-noted-by-many-readers, values-passed-down-a-tree, values-stored-until-the-rest-fits, versions-ahead-and-behind, work-list-of-limited-size, yield-from-long-work
