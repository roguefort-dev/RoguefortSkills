# Problems: allocation (53)

Format: `page | problem`. The page is ../<page>.md.

- 16-bit-text-to-utf-8-in-a-new-buffer | Turn 16-bit text into UTF-8 in a new buffer of the right size.
- allocate-from-fixed-region | Hand out and take back blocks of many sizes from one fixed region of memory.
- ancestors-that-match-a-pattern | For every node of a tree: does the path from the root to it match a pattern (kinds that must follow each other from the outside in, with others between them, the last one being the node)?
- append-to-rows-of-a-packed-table | Items arrive for rows in any order; collect them by row, then read the table row by row.
- attempts-that-are-undone | A parser tries a reading, reports errors into a list, and takes the attempt back with all its errors if it fails.
- bit-sets-of-every-block | Give every block of a program three sets of bits of one size, all cleared.
- blocks-appended-to-a-growing-array | Threads make blocks of data and append them to one array that grows.
- blocks-from-a-source-that-runs-low | Take many blocks from a source that gives neighbouring blocks for one request, or nothing if it has no run of that length.
- buffers-borrowed-by-several-threads | Threads borrow buffers of a few sizes for a short time from a common pool and give them back.
- buffers-for-a-chain-of-steps | A block of numbers goes through a chain of steps, and each step writes its result into a buffer.
- buffers-of-mixed-sizes | Jobs of very different size take a buffer and give it back later, many at the same time.
- buffers-of-waiting-connections | A server holds thousands of open connections that wait for the next message, and needs a buffer when one arrives.
- bytes-passed-between-two-ends | Pass data from a file or connection on to another one without a change.
- call-as-the-last-step-of-a-function | An interpreter runs functions that end with a call of another function, and the frame of the caller waits only to hand the result on.
- calls-between-interpreted-functions | The main loop of an interpreter meets a call: arguments go to the called function, which needs room for its values.
- certificates-read-into-records | Read a certificate (nested elements with tag and length) and use some or all of its fields.
- change-element-of-shared-list | Replace one element of a packed list (length byte and text for each element) that others may still hold in its old state.
- children-in-order-of-a-key | Walk a tree and visit the children of each node in the order of a key that changes from time to time.
- chunks-of-items-from-a-source | Hand out the items of a source in chunks of a size that the caller gives; the source may end early.
- codec-state-of-connections | Compress messages of many connections, where each message stands alone.
- commands-recorded-and-played | Record commands of different sizes in a list and carry them out later in the same order.
- compressor-called-for-small-inputs | Compress many inputs, one call for each; every call needs a table, room for the input and room for the output.
- compute-then-write-strips | Compute a result strip by strip and write each strip to a file.
- contexts-that-are-rarely-read | Give each nested call a context that depends on all its callers, although hardly any call reads it.
- decode-to-scratch-buffer | Decode a message whose decoded length is not known and hand it over in one piece.
- decoded-text-of-unknown-size | Decode a text (base64 with line breaks) into memory when the exact length of the result is not known.
- delete-all-entries | Empty a cache with a hash table and a list by age, whose entries were allocated one by one.
- destination-that-lends-its-memory | Produce blocks and hand them to a destination that is known only through an interface.
- device-buffers-made-and-freed-over-frames | Give a program the device buffers that it makes and frees in every frame.
- drained-pages-given-back | Read a table of many megabytes once from front to back, and give its memory back to the system.
- entry-that-is-mostly-there | Several threads ask a shared map for an entry and add it if it is missing; most of the time it is there.
- feed-library-that-reads | Hand received data to a library that reads through a stream object of its own.
- first-characters-of-each-text | Take the first n characters of every UTF-8 text of a column.
- first-in-first-out-queue | Elements of 8 to 64 bytes are added at the end of a queue and taken from its front, sometimes also from its end.
- free-many-results | Free a large result of 8 parts, each made of many small allocations; what counts is how soon the caller can go on.
- guesses-at-whole-offsets | Take a block from a reference picture at an offset that is often a whole number of pixels, and measure its error.
- history-of-changing-values | At the start of each round, make the previous value of every item equal to its current one; some of the items have changed.
- implementation-chosen-by-its-properties | Among many implementations, find those with a certain property and create them.
- integer-with-its-length-in-front | Write whole numbers as text with its length in front, as in "$3\r\n123\r\n".
- items-of-a-source-into-one-array | Collect all items of a source, seen only through "give me the next one", in one array of the right size.
- memory-of-many-results-back-soon | Free a large result of 8 parts, each made of many small allocations; what counts is when all memory is free.
- message-in-pieces | Send a message that lies in memory in several pieces.
- nested-lists-into-one-list | Turn nested lists of numbers into one flat list.
- nested-text-assembly | Build a text with nested functions, where each puts the results of the inner ones into its own text.
- nested-wrapper-allocation | Build a chain of small objects in which each one wraps and owns the one before, then release it.
- output-of-a-join-as-runs | Write the rows of a join whose output is ranges of the left input beside repeated rows of the right one.
- output-whose-size-can-be-guessed | Unpack a body block by block into memory when the size of the result is not known for sure.
- packed-parts-one-after-another | Unpack a file that holds several packed parts one behind the other, when only the decoder finds the end of a part.
- path-from-links-to-the-parent | Build the path of a node ("$.orders.items.price") when each node knows only its name and its parent.
- record-made-of-several-pieces | Encrypt a record that is made from several pieces in different buffers, and sum it, into an output.
- small-number-added-to-a-long-one | Add a small number to a whole number of many 64-bit digits, into a new number.
- text-joined-piece-by-piece-then-read | A text grows piece by piece and is then read in one part.
- two-long-numbers-added | Add two whole numbers with the same number of 64-bit digits, into a new number.

Pages in other lists that use a technique of this lens: addresses-that-may-change-in-an-update, base64-text-decoded-over-itself, bases-kept-while-chains-are-read, broadcast-to-subscribers, chain-of-array-operations, change-one-entry-of-a-published-table, close-objects-during-events, codes-of-zeros-and-low-bits-written, constant-operand-in-a-batch, copy-of-a-whole-hash-table, depth-first-order-of-a-graph, dictionaries-merged-into-one, distinct-values-per-group, dot-segments-of-a-path, draw-list-in-groups, elements-read-from-a-shared-list, equal-instructions-joined, equal-values-in-nested-scopes, events-with-a-few-values-copied-into-a-queue, expired-rows-in-a-cache, factor-that-separates-all-subsets, far-letters-behind-percent-signs, few-items-in-each-object, fields-deleted-by-name-from-a-list, finished-groups-that-stay, group-items-by-key, links-of-consumed-nodes, list-that-only-grows-read-by-all, log-line-from-its-parts, page-with-levels-and-codes, present-values-appended-to-an-output, spare-room-of-several-heaps, take-rows-by-a-list-of-numbers, unescape-into-a-new-text, write-that-reaches-a-read
