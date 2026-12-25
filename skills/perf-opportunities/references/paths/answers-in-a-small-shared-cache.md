# Answers in a small shared cache

Problem: Several threads ask a small cache for answers that can always be worked out again.

Search words: lock-free, seqlock, read-write lock, direct-mapped

## Versions

- **A**: one lock around the whole cache for each question and each new entry
- **B** `crossbeam-066`: 8 read-write locks, each on its own cache line; a reader takes one, a writer takes all
- **C** `netty-120`: 64 locks chosen by the hash; a writer that finds one busy leaves without storing
- **D** `postgresql-153`: a version beside each entry, odd while it is written; a reader that sees a change reads again, a writer waits
- **E** `postgresql-153`: the same version, but a reader that sees a change calls it a miss, and a writer that finds an odd one leaves
- **F** `nats-071`: a cache for each thread, nothing is shared. Takes more memory.
- **G** `dolphin-125`: key and value packed into one word, read and written as a whole. Not if key and value do not fit into one 64-bit word.

## Go straight to

- threads: 1: **E** (`postgresql-153`). Gain over A 1.03-1.58x, B 1.07-2.1x, C 1.01-1.38x, D 1.00-1.09x, F 0.96-1.01x, G 0.94-1.00x.
- threads: 4 or more; use: an answer costs about as much as a question to the cache: **F** (`nats-071`). Gain over A 18-170x, B 7.7-90x, C 1.84-18x, D 1.09-2.5x, E 1.14-2.5x, G 0.99-1.97x.
  - If memory is tight: **G** (`dolphin-125`). Gain over A 16-87x, B 7.8-51x, C 1.62-9.0x, D 1.03-1.35x, E 1.01-1.35x.
    - If key and value do not fit into one 64-bit word: **E** (`postgresql-153`). Gain over A 16-69x, B 6.3-37x, C 1.61-7.1x, D 0.89-1.03x. Slower than D in "4 threads, 2,000 keys, 60 ns to work one out" (compiled with AVX-512).
- threads: 4 or more; use: an answer costs 1 us or more, and many questions miss: **E** (`postgresql-153`). Gain over A 1.02-5.4x, B 1.20-5.3x, C 1.02-1.12x, D 0.99-1.01x, F 0.93-1.00x, G 0.97-1.00x.
- Anything else: **E** (`postgresql-153`), the best over all measured cases without special needs. Gain over A 1.02-69x.

## Notes

- See the path `readers-while-an-entry-is-rewritten` if a reader must always get the present entry.
- See the path `relation-asked-by-all-threads` if a change makes all answers wrong at once.
- D and E read an entry while it may be written: load its parts as atomic values, use nothing before the version was compared, and follow no address in it.
- A writer that is stopped between its two steps leaves an odd version: in D everybody waits for it, in E the place is only dead for a while.
- The caches of F each fill on their own, and an answer that has become wrong must be dropped in all of them.
- G keeps part of the key or value only if the rest can be worked out from it.
