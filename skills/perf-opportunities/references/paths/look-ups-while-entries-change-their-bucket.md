# Look ups while entries change their bucket

Problem: Threads look up keys in a hash table that gives each key two possible buckets, while one writer moves entries from one bucket to the other; no present key may be missed.

Search words: cuckoo, lock-free, seqlock, read-write lock, acquire

## Versions

- **A**: one read-write lock for the table
- **B** `crossbeam-066`: a read-write lock for each reading thread, in a cache line of its own; the writer takes all of them
- **C** `postgresql-153`: a number that is odd while the writer works; every reader compares it before and after, and looks again if it changed. Not if a key can be removed and its memory used again while threads look.
- **D** `dpdk-115`: the writer copies the entry, raises a counter, then clears the old place; a reader looks again only if it found nothing and the counter changed; all places are read with ordered loads. Not if a key can be removed and its memory used again while threads look.
- **E** `dpdk-115` + `dpdk-114`: the same, but the 16-bit mark of a place is read with an ordinary load, and only an equal one is followed by the ordered load. Not if a key can be removed and its memory used again while threads look.
- **F** `dpdk-115` + `dpdk-114`: the same with a counter for each of 1,024 groups of keys. Not if a key can be removed and its memory used again while threads look.

## Go straight to

- rate: entries are moved every 10 us or more seldom: **B** (`crossbeam-066`). Gain over A 2.6-4.0x, C 0.96-1.02x, D 1.20-1.34x, E 0.94-1.01x, F 0.97-1.01x.
- rate: an entry is moved about every microsecond: **F** (`dpdk-115` + `dpdk-114`). Gain over A 3.1-4.4x, B 1.19-1.37x, C 1.09-1.11x, D 1.30-1.79x, E 1.00-1.02x.
  - If a key can be removed and its memory used again while threads look: **B** (`crossbeam-066`). Gain over A 2.4-3.7x.
- Anything else: **B** (`crossbeam-066`), the best over all measured cases without special needs. Gain over A 2.4-4.0x.

## Notes

- See the path `answers-in-a-small-shared-cache` if a reader may miss an entry, as in a cache.
- See the path `keys-looked-up-while-the-table-grows` if entries hang in chains and the table doubles.
- See the path `keys-with-two-possible-buckets` if nobody writes while keys are looked up.
- Three threads looked and one wrote. B needs a lock for each reader, and the writer pays for all of them.
- Nothing was run on ARM, neither for the times nor for a correct result: only x86-64 was tested, where an ordered load is an ordinary one. That it can cost more on processors with a weaker order is reasoning, not measured. The ordered loads for a look-up were counted: E needs 1 of them for a present key and nearly none for an absent one, D about 6 to 8 and 16.
- The number of C and the counter of D are not the same thing: the number must be even when the writer rests, the counter may stand at any value.
- One writer at a time: several writers need a lock among themselves.
- In A, B and C the readers wait while the writer is in the middle of a move; if it is stopped there, they all stand still. In D to F they do not wait.
- The locks of A and B were simple ones that spin, written for this test.
