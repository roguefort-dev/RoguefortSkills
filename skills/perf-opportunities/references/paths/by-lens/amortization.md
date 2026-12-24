# Problems: amortization (7)

Format: `page | problem`. The page is ../<page>.md.

- broadcast-to-subscribers | Send each published message to all subscribers of its topic.
- burst-flush-limit | Messages come in bursts to a queue; decide after how many of them they are sent in one write.
- hash-table-churn-deletions | Keep an open-addressing table fast while entries are added and deleted all the time.
- letters-drawn-from-an-alphabet | Make a random text, such as a password, from an alphabet; every letter has the same chance, and each call of the strong generator is expensive.
- memory-reserved-from-a-shared-pool | For each chunk of work, a thread reserves the memory it needs from a pool with a limit that all threads share.
- use-counts-in-little-memory | How often was each key asked for lately, answered roughly from little memory; four counters for each key, the smallest counts, and all are halved from time to time.
- utf-8-test-of-a-text-column | Test whether every text of a column, lying in one block of bytes with a list of borders, is valid UTF-8.

Pages in other lists that use a technique of this lens: add-a-batch-to-a-sorted-list, add-many-ids-to-a-set, allocations-picked-for-a-profile, backlog-under-a-lock, best-pair-of-two-settings, best-sums-over-several-lists, blocks-appended-to-a-growing-array, buffers-borrowed-by-several-threads, cache-by-identity-with-short-lived-objects, cache-that-fills-up, checks-of-nested-headers, copy-of-a-whole-hash-table, decoded-text-of-unknown-size, documents-cut-from-a-stream, entries-between-two-clean-ups, entries-not-used-for-a-while, entries-with-own-lifetimes, files-that-differ-between-folder-trees, heights-of-a-tree-measured-again, insert-a-sorted-batch-into-a-sorted-list, keys-looked-up-while-the-table-grows, nested-lists-into-one-list, nested-text-assembly, nudge-values-of-a-small-grid, one-queue-for-all-workers, one-ring-for-several-senders, output-whose-size-can-be-guessed, packed-parts-one-after-another, parts-of-a-message-in-any-order, pivots-chosen-on-a-sketch, place-of-a-present-row, queue-between-two-threads, record-made-of-several-pieces, remove-many-from-an-ordered-list, search-that-finds-few-matches, sequences-joined-one-after-another, sine-and-cosine-of-every-angle, sums-over-image-windows, text-joined-piece-by-piece-then-read, threads-filter-into-one-array, tree-after-items-moved, uploads-of-changed-blocks, values-passed-down-a-tree
