# Problems: caching (53)

Format: `page | problem`. The page is ../<page>.md.

- aggregate-over-changing-values | Give the sum or the largest of an array on demand, while single values of the array change.
- area-inside-an-earlier-one | Answer requests for ranges of computed items, where a request often lies partly or wholly in ranges that were already computed.
- attribute-asked-for-a-few-nodes | A pass over a graph needs an attribute that is computed from the inputs of a node, but it asks only for some nodes.
- blocks-read-once-through-a-cache | Blocks are read and unpacked through a cache of limited size, and scans read many blocks that nobody asks for again.
- buffers-shared-out-among-memories | Place the buffers of a program into a small fast memory, a middle one and a large slow one.
- cache-by-identity-with-short-lived-objects | Results are kept in a cache of limited size under the number of their object, and many objects are made for one use only.
- cache-eviction-policy | A cache of limited size on one thread: which entry leaves when a new one comes?
- cache-file-in-regions | A cache file of some GB on a disk holds pieces of 64 KB to 8 MB; choose what leaves when a new piece comes.
- cached-entry-hit-path | Several threads read entries that are already cached: find the entry, take a reference, use it, give it back.
- class-of-a-character-in-any-script | Find the class of a character (letter, mark, digit, sign) for any code point.
- class-of-an-item-asked-again | Rules look at the class of the items of a sequence from several places; the class comes from the id of the item by a list of ranges.
- clock-for-each-item | Compare the time limits of many items with the present time.
- compiled-code-read-from-a-file | Load compiled code with its list of functions and its references to addresses from a file, then use it.
- conditions-combined-again-and-again | Combine conditions over yes/no inputs with "and", "or" and "not", and ask whether two are equal or can both be true.
- connections-lent-to-many-requests | Lend a few connections to many requests; a request that finds none waits until one comes back.
- control-value-read-by-its-name | Read values by name again and again, where each reader nearly always asks for the same name.
- copies-of-objects-with-shapes | Copy objects whose fields are described by a shared shape (hidden class).
- cost-needed-again-by-the-next-stage | One stage decides the numbers of a block and adds up their cost; a later stage needs the cost of the same block.
- cost-not-measured-yet | Decide what a query does with an operation of unknown cost, while many equal queries arrive before the first one has measured it.
- counts-over-parts-with-own-dictionaries | Count equal texts over many parts of a table, where each part stores codes and has its own sorted dictionary.
- cubic-curve-read-at-a-moving-place | Read a smooth curve through points at a place that moves from sample to sample.
- date-in-each-response | Write the current date as text into every response of a server.
- dates-in-a-given-pattern | Read a column of dates in one pattern that is given at run time, such as yyyy-MM-dd HH:mm:ss.
- designed-filters-shared-by-users | Hand out a filter that takes long to design; many users ask for the same ones, and they come and go.
- dictionaries-merged-into-one | Join parts of a column that each have codes and a dictionary of their own.
- dictionary-rows-in-small-batches | Work out something for each row (a hash, a length) of a dictionary column that comes in small batches.
- digest-over-many-values | Keep a digest of a row of values, to see whether two copies of the row are equal.
- disk-cache-trimmed-from-time-to-time | Remove old entries from a cache of build results on disk.
- doubles-that-are-mostly-whole-as-text | Write 64-bit floats as the shortest text that gives the same number again.
- drop-cached-results-of-group | Keep computed values in a cache, and drop those of a group when the input of that group changes.
- edges-for-many-modes | Try many prediction modes for one block; each mode wants the edge samples of the block plain or smoothed with one of three strengths.
- entries-not-used-for-a-while | A cache drops the entries that were not used for some time.
- expired-hot-key | Many threads ask for one cached value; it expires, and getting it again takes long.
- expired-rows-in-a-cache | A cache holds rows read from a disk; some of the rows have expired but are still on the disk.
- field-read-where-shapes-vary | Read a field by its name at one place in a program; the list of names belongs to the shape of the object.
- files-looked-for-in-many-folders | Find a module by name in a list of folders, each with five possible endings.
- filled-slots-in-table-order | Go through all filled slots of a hash table; one control byte for each slot tells whether it is filled.
- filter-bits-per-level | A store has several levels, each about ten times as large as the one above; share out the memory for the filters that save reads.
- find-equal-subtrees | Find for every node of expression trees the first node whose whole subtree is equal.
- group-by-two-dictionary-columns | Number the groups of rows by two text columns that are stored as codes and a dictionary in each block; every block has dictionaries of its own.
- new-keys-in-a-full-cache | A full cache gets a new key: does it go in, and which entry leaves for it?
- pairs-of-trees-equal-or-not | Tell for given pairs of nodes whether their subtrees are equal.
- pairs-of-trees-prepared-by-threads | Eight threads each prepare their own trees; afterwards one thread compares trees of different threads.
- record-of-an-id | From the id of an object to its record, when objects lie in groups and tables and an id may be gone.
- results-kept-over-many-rounds | A cache of results with small buckets serves one round of work after the other; many keys come again in the next round.
- room-for-powers-of-ten | Find how often all numbers of a block can be multiplied by ten before one leaves 63 bits.
- small-files-served-again-and-again | Answer requests for files, some of which are asked for again and again, with a head and the content in one output buffer.
- small-value-of-an-id | Find the small value of an id with a generation that must match, or notice that it has none.
- split-of-a-cache-for-changing-use | A cache with a part for new keys and a part for proven keys; how large should each be?
- stored-entry-decoded-under-a-lock | Several threads find an entry of some hundred bytes behind one lock and decode it.
- tiles-missing-in-a-batch | Many items need a few blocks (tiles) of data each from a slow store, and only some of the tiles are in memory.
- values-joined-to-an-index-list | Many tables hold a list of positions; for each table the values at its positions times the weights at the same positions are added up.
- voice-with-controls-that-settle | A smoothed control goes through a costly function (exponential, sine) for every sample.

Pages in other lists that use a technique of this lens: answers-in-a-small-shared-cache, apply-many-rotations, backlog-under-a-lock, bases-kept-while-chains-are-read, batches-read-ahead-of-use, buffers-borrowed-by-several-threads, cache-that-fills-up, chain-of-array-operations, characters-of-a-set-in-16-bit-text, check-of-types-with-shared-parts, codes-for-a-picture-in-parts, columns-encoded-by-threads, constant-operand-in-a-batch, contexts-while-values-change, count-by-metric-name, count-per-hashed-key, curves-cut-by-a-window, date-of-a-day-number, date-of-a-request-header, day-number-of-a-date, decoded-blocks-in-a-small-cache, deep-copy-of-nested-data, descriptions-compared-again-and-again, device-buffers-made-and-freed-over-frames, dictionary-with-shared-endings, digest-of-a-growing-transcript, does-a-group-fit-on-the-line, due-work-for-one-thread, elements-read-from-a-shared-list, end-of-a-name-in-source-text, entity-moved-to-another-table, entries-of-a-saved-table, entries-of-different-length, equal-instructions-joined, export-called-through-a-handle, extremes-of-a-recording-for-each-pixel, factor-that-separates-all-subsets, facts-about-a-deep-tree, facts-asked-again-after-each-edit, facts-that-hold-along-branches, field-that-is-a-text-or-a-list, fields-of-a-tag-byte, fields-of-messages-found-by-name, fields-of-records-in-order, file-name-from-an-address, files-that-differ-between-folder-trees, first-byte-of-a-class, first-day-of-a-month, groups-by-two-small-keys, groups-that-have-all-keys, heights-of-a-tree-measured-again, line-of-a-step-in-packed-pairs, log-line-from-its-parts, names-same-as-last-time, nudge-values-of-a-small-grid, path-from-links-to-the-parent, prefilter-rows-by-join-keys, queue-between-two-threads, raise-a-block-to-a-common-exponent, readers-of-rarely-replaced-data, short-label-of-a-shared-graph, states-found-by-many-settings, time-of-a-log-line, tree-after-items-moved, use-counts-in-little-memory, words-within-a-small-distance
