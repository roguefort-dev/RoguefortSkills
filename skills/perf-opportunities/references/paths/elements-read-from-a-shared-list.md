# Elements read from a shared list

Problem: Threads read elements of a list that another thread changes now and then.

Search words: rcu, copy-on-write, snapshot, epoch, read-write lock

## Versions

- **A**: a lock and a reference count for each read
- **B**: a lock for many readers, and a reference count
- **C** `varnish-118`: no lock: read, then check that nothing has changed
- **D** `filament-067` + `crossbeam-007`: no lock; memory is freed when all readers have passed the epoch. Not if a reader keeps the element after the read.
- **E** `embree-079`: a counter for each reader thread, checked by the writer. Not if a reader keeps the element after the read.
- **F** `duckdb-146` + `aeron-051`: the whole list is copied for a change, readers hold a counted snapshot
- **G** `nats-071`: a private copy for each reader, renewed when a generation number moves

## Go straight to

- threads: several readers, or one reader and very frequent changes: **D** (`filament-067` + `crossbeam-007`). Gain over A 7.6-362x, B 7.5-196x, C 4.0-25x, E 1.55-1.72x, F 1.81-11x, G 1.26-287x.
  - If a reader keeps the element after the read: **F** (`duckdb-146` + `aeron-051`). Gain over A 4.2-48x, B 4.1-22x, C 1.87-3.5x, G 0.19-25x. Slower than G in "4 readers, no changes" (compiled with AVX-512).
- threads: one reader; rate: changes seldom or never: **G** (`nats-071`). Gain over A 7.4-8.1x, B 7.2-7.8x, C 4.3-4.8x, D 1.07-1.21x, E 1.64-1.92x, F 1.09-1.27x.
- Anything else: **F** (`duckdb-146` + `aeron-051`), the best over all measured cases without special needs. Gain over A 4.2-48x.

## Notes

- See the path `readers-of-rarely-replaced-data` if the data is replaced as a whole and seldom.
- See the path `change-one-entry-of-a-published-table` if the question is how to make the next version of the list without copying all of it.
- See the path `list-that-only-grows-read-by-all` if nothing is ever taken away.
- See the path `table-that-many-threads-read` if keys are looked up.
- See the path `removed-items-readers-may-still-use` if the question is when the memory of a replaced item can be used again.
- D and E hold only while the reader stays inside its epoch: an element that is kept longer needs a count of its own.
- A reader of F sees the list as it was when it took the snapshot.
- F copies the whole list for each change: for a long list that changes often this costs more than the reads gain.
- C: a reader may still touch the count of an element that was dropped: use that memory again only for elements.
- D: one reader that stops inside its epoch keeps all old memory alive.
- Not exactly the same result: within the age of an element: a reader may still see one that was replaced a moment ago.
