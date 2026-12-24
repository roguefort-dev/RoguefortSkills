# Elements read from a shared list

Problem: Threads read elements of a list that another thread changes now and then.

## Versions

- **A**: a lock and a reference count for each read
- **B**: a lock for many readers, and a reference count
- **C** `varnish-118`: no lock: read, then check that nothing has changed
- **D** `filament-067` + `crossbeam-007`: no lock; memory is freed when all readers have passed the epoch. Not if a reader keeps the element after the read.
- **E** `embree-079`: a counter for each reader thread, checked by the writer. Not if a reader keeps the element after the read.
- **F** `duckdb-146` + `aeron-051`: the whole list is copied for a change, readers hold a counted snapshot
- **G** `nats-071`: a private copy for each reader, renewed when a generation number moves

## Go straight to

- threads: several readers, or one reader and very frequent changes: **D** (`filament-067` + `crossbeam-007`). Gain over A 7.6-402x, B 7.5-274x, C 4.0-43x, E 1.44-1.66x, F 1.90-19x, G 1.26-328x.
  - If a reader keeps the element after the read: **F** (`duckdb-146` + `aeron-051`). Gain over A 3.6-43x, B 3.6-28x, C 1.04-4.4x, G 0.11-29x. Slower than G in "4 readers, no changes" (compiled with AVX-512).
- threads: one reader; rate: changes seldom or never: **G** (`nats-071`). Gain over A 7.0-8.1x, B 6.8-7.8x, C 3.4-4.6x, D 1.03-1.18x, E 1.68-1.92x, F 1.05-1.28x.
- Anything else: **F** (`duckdb-146` + `aeron-051`), the best over all measured cases without special needs.

## Notes

- See the path `readers-of-rarely-replaced-data` if the data is replaced as a whole and seldom.
- D and E hold only while the reader stays inside its epoch: an element that is kept longer needs a count of its own.
- A reader of F sees the list as it was when it took the snapshot.
- C: a reader may still touch the count of an element that was dropped: use that memory again only for elements.
- D: one reader that stops inside its epoch keeps all old memory alive.
- Not exactly the same result: within the age of an element: a reader may still see one that was replaced a moment ago.
