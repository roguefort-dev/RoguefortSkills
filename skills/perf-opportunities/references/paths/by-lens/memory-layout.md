# Problems: memory-layout (47)

Format: `page | problem`. The page is ../<page>.md.

- blur-both-ways | Blur a picture of 8-bit pixels with a row of weights, first along the rows, then along the columns.
- buffer-cut-into-files | Rows come in calls of 1 to 100 and are written as files of about 100 rows.
- buffers-at-equal-page-offsets | Several work buffers are read and written together in one loop, and all start at the same place of a memory page.
- certificates-of-many-sessions | Every session keeps the certificate of the other side to recognise it when it comes back.
- changes-since-the-last-look | A reader walks over many elements and wants those that were changed since its last look; writes and look are counted together.
- config-kept-in-each-object | Make many objects from a configuration and read a few of its fields later.
- copy-target-close-behind-source | A loop reads one buffer and writes another one on a different page; only the place of the target within its page can be chosen.
- count-per-hashed-key | Count the rows of each 64-bit key with one hash table on one thread.
- counts-of-hits-per-category | Count the hits of a query by category and give the used categories in order, each with its count.
- data-in-the-leaves | Read the triangles in a leaf of a tree and test a point against them.
- data-read-back-from-uncached-memory | Read a block that lies in write-combining memory, such as a mapped buffer of a graphics card.
- definitions-by-number | Keep one record for each value of a program (kind, type, two numbers) and find it by the number of the value.
- delay-of-a-few-or-many-samples | Delay a signal by D samples; D is at least 1 and stays the same.
- deleted-rows-out-of-matches | Take the deleted rows out of the matches of a query, which are one bit for each row.
- depth-cleared-beside-unused-bits | Clear a depth buffer that has 24 bits of depth and 8 more bits in each word.
- edges-to-a-shared-node | Keep for each node which parents point to it, and answer how many edges come in and whether there is more than one parent.
- entity-moved-to-another-table | Move an entity with its components to the table for its new set of components; each table has a column for each component.
- entries-of-a-saved-table | Open a saved table and look up entries in it.
- entries-of-different-length | Find the entry for a key in a sorted block of entries that have different lengths.
- entries-ordered-by-a-hash | Find a name in a long list that is sorted by the hash of the names.
- equal-records-stored-once | Store the records of the cells of a grid when many of them are equal.
- events-with-a-few-values-copied-into-a-queue | Copy events that hold a few values each into a queue, and free them when they leave it.
- every-version-once-from-its-bases | Build every version of a store once, each from its base, beginning with those that are stored whole.
- few-items-in-each-object | Give each object a list of its own that mostly holds one to a few items.
- fields-of-a-cache-entry | Look up entries of a cache by number: test the state, compare the key, read the value, sometimes change the weight.
- fields-of-the-same-records-in-and-out | Read one field of many records and write a result beside it; a batch routine may run only if no output lands on an input.
- filter-columns-with-borders | Filter an image across the rows; at the top and bottom the kernel is cut off and divided by the sum of the weights in use.
- first-state-from-a-plan | Bring the state of a machine back to its start: all zero except some bits.
- guest-memory-access | Read memory of an emulated machine at an address that the emulated program worked out.
- key-in-the-entry-and-in-the-object | Look up entries of a cache whose value lies in a second object that also holds the key.
- keys-of-a-table-that-is-filled-once | A table that is filled once and then only read.
- last-block-of-a-leaf | Store the items of a leaf in blocks as wide as the vector registers, although the last block is seldom full.
- phases-over-nested-parts-of-a-table | Several phases loop over nested parts of one table.
- product-with-symmetric-matrix | Multiply a symmetric matrix, of which only the lower half is stored, by a vector.
- queries-through-many-stages | Send a batch of yes-or-no queries through many stages; a query is done as soon as one stage says yes.
- rings-of-one-size-written-in-step | Write to many rings of the same size, a power of two, at the same place in each step.
- set-of-texts-behind-pointers | A set of texts that lie elsewhere, each behind a pointer with its length in front; ask whether a text is in the set.
- short-filter-over-blocks-of-a-stream | Run a filter (a weighted sum of neighbouring samples) over a stream that arrives in blocks; the first outputs of a block need samples of the block before.
- short-text-in-each-object | Each of many objects holds a text of its own, mostly a short one.
- states-saved-before-each-block | Walk over the blocks of a program with a state for each register, and go back to the start of a loop with the joined state until nothing changes.
- stored-reply-that-is-checked-again | A stored reply is a large body and a small record; when the server says "not changed", only the record gets new values.
- tables-with-rows-of-unequal-length | Keep many small tables whose rows have unequal lengths, and read all rows of a table.
- taps-of-a-signal-delayed-twice | A signal goes through a fixed delay and then a second delay line, and several outputs (taps) read that second line, half of them with the opposite sign.
- text-column-in-one-piece | Change the letters of every text of a column that lies in one block of bytes with a list of borders; the length of the texts stays.
- totals-by-a-short-key | Add up values by a key of 2 or 4 bytes.
- uneven-rectangle-into-tiles | A rectangle of a picture in rows is copied into a tiled picture, and its edges need not lie on whole tiles; the colours are changed on the way.
- users-of-each-value-that-change | Keep for each value the list of its uses while operands are replaced one by one, and visit all uses of a value now and then.

Pages in other lists that use a technique of this lens: absent-keys-and-table-fill, add-a-batch-to-a-sorted-list, any-entry-taken-until-none-is-left, append-to-rows-of-a-packed-table, array-of-small-numbers-from-a-file, arrays-of-any-step-added, base64-text-decoded-over-itself, bases-kept-while-chains-are-read, best-hits-by-score-and-number, best-setting-for-each-class, bit-filter-for-an-unknown-number-of-keys, bounded-cache-asked-then-filled, box-with-soft-borders, bright-colours-in-32-bits, buffers-for-a-chain-of-steps, buffers-for-a-graph-of-units, buffers-of-waiting-connections, busy-nodes-together, bytes-as-hexadecimal-with-separators, bytes-gathered-into-blocks, bytes-of-numbers-in-streams, bytes-times-a-full-matrix, calls-replaced-by-their-bodies, certificates-read-into-records, changes-wanted-by-two-scans, checksum-of-fields-that-are-read, child-of-a-tree-node, children-in-order-of-a-key, class-of-each-sample-by-a-tree, close-objects-during-events, codec-state-of-connections, codes-for-a-picture-in-parts, column-built-value-by-value, column-in-16-bit-units, column-of-mostly-defaults, columns-copied-for-one-expression, columns-with-gaps-to-rows, common-keys-of-groups, compiled-code-read-from-a-file, completion-to-object-and-kind, copies-out-of-a-repeating-base, covariance-of-a-few-channels, decode-to-scratch-buffer, decoded-blocks-in-a-small-cache, deep-copy-of-nested-data, dictionaries-merged-into-one, dictionary-rows-in-small-batches, dictionary-with-shared-endings, differences-to-a-clamped-gradient, different-values-of-one-list, directions-in-few-bytes, distinct-values-per-group, dot-of-four-floats, dot-of-halved-floats, draw-list-in-groups, encode-a-block-of-numbers, ends-of-nested-blocks, entries-between-two-clean-ups, entries-of-different-age-in-a-side-table, equal-texts-in-an-arena, equality-of-short-texts, exact-key-in-sorted-texts, factor-positive-definite-matrix, facts-that-hold-along-branches, feed-library-that-reads, few-fields-by-name, few-records-for-many-numbers, few-texts-as-keys-of-a-map, fields-deleted-by-name-from-a-list, filter-rows-with-borders, finished-groups-that-stay, first-in-first-out-queue, first-of-each-equal-record, first-row-of-a-long-product, first-use-of-large-buffer, fixed-delay-with-feedback, fixed-table-with-a-default, flags-of-changed-parts, folders-left-empty, formula-over-boxed-numbers, functions-checked-now-and-built-later, grid-visited-along-any-axis, group-items-by-key, groups-by-two-small-keys, guesses-at-whole-offsets, handler-for-address, handles-made-since-the-last-round, hash-table-nearly-full, heads-of-text-columns-in-a-merge, history-of-changing-values, insert-a-sorted-batch-into-a-sorted-list, items-of-each-key-read-in-order, items-through-several-stages, join-two-key-columns, last-entry-not-behind-an-address, line-of-a-step-in-packed-pairs, line-of-a-text-position, lines-of-positions-without-an-index, many-delay-lines-with-feedback, map-from-small-codes, merge-rows-of-many-columns, most-common-value-of-a-column, mostly-zero-bytes-times-a-small-matrix, names-same-as-last-time, nearest-of-a-few-centres, nearest-pattern-of-a-grouping, nested-unions-made-into-one, objects-found-by-a-counted-number, order-of-short-texts, output-of-a-join-as-runs, packet-numbers-seen-before, place-of-a-present-row, points-at-the-same-place, queries-for-some-kinds-of-items, quoted-length-of-a-text-column, record-of-an-id, remove-many-from-an-ordered-list, rows-picked-from-many-batches, rows-with-any-partner, sequences-joined-one-after-another, settings-tried-on-a-picture, short-text-keys-in-a-table, small-map-with-one-value-changed, small-value-of-an-id, sum-of-number-objects, table-ordered-by-level, two-columns-that-step-alike, two-columns-with-missing-values, value-at-an-exact-position, values-joined-to-an-index-list, vector-with-gaps-read-many-times, waiting-requests-that-are-cancelled, what-came-and-what-left, writes-that-may-change-nothing
