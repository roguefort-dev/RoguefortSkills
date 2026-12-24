# Problems: caching (24)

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
- dictionaries-merged-into-one | Join parts of a column that each have codes and a dictionary of their own.
- dictionary-rows-in-small-batches | Work out something for each row (a hash, a length) of a dictionary column that comes in small batches.
- entries-not-used-for-a-while | A cache drops the entries that were not used for some time.
- group-by-two-dictionary-columns | Number the groups of rows by two text columns that are stored as codes and a dictionary in each block; every block has dictionaries of its own.
- new-keys-in-a-full-cache | A full cache gets a new key: does it go in, and which entry leaves for it?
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

Pages in other lists that use a technique of this lens: answers-in-a-small-shared-cache, apply-many-rotations, arithmetic-with-constant-columns, backlog-under-a-lock, bases-kept-while-chains-are-read, batches-read-ahead-of-use, buffers-borrowed-by-several-threads, cache-that-fills-up, characters-of-a-set-in-16-bit-text, codes-for-a-picture-in-parts, constant-for-an-array-argument, count-per-hashed-key, descriptions-compared-again-and-again, elements-read-from-a-shared-list, fields-of-messages-found-by-name, files-that-differ-between-folder-trees, groups-by-two-small-keys, groups-that-have-all-keys, heights-of-a-tree-measured-again, line-of-a-step-in-packed-pairs, log-line-from-its-parts, names-same-as-last-time, nudge-values-of-a-small-grid, path-from-links-to-the-parent, prefilter-rows-by-join-keys, queue-between-two-threads, raise-a-block-to-a-common-exponent, readers-of-rarely-replaced-data, short-label-of-a-shared-graph, states-found-by-many-settings, time-of-a-log-line, tree-after-items-moved, use-counts-in-little-memory, words-within-a-small-distance
