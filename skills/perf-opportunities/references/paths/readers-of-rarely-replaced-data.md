# Readers of rarely replaced data

Problem: Many threads read data that is replaced seldom.

Search words: rcu, snapshot, read-write lock, epoch, copy-on-write

## Versions

- **A**: one shared count of readers
- **B** `embree-079`: a counter for each reader thread
- **C**: a mutex
- **D**: a read-write lock
- **E** `crossbeam-066`: a read-write lock for each thread, the writer takes all
- **F** `duckdb-146`: a counted snapshot taken for each read
- **G** `nats-071` + `varnish-109`: each thread keeps its own reference and compares a generation number
- **H** `lmdb-044`: each thread writes the version it reads into a slot of its own

## Go straight to

- rate: replaced seldom (after 20,000 reads or more) or never: **G** (`nats-071` + `varnish-109`). Gain over A 1.40-56x, B 1.27-2.1x, C 1.74-290x, D 2.0-132x, E 1.92-3.0x, F 3.6-404x, H 1.04-1.25x. With a garbage collector (Go, Java, C#): one atomic pointer to data that is never changed in place, `nginx-111`; not measured, see the note.
- threads: one reader; rate: replaced after a few hundred reads: **G** (`nats-071` + `varnish-109`). Gain over A 1.54-1.74x, B 1.50-1.60x, C 1.69-1.82x, D 1.95-2.1x, E 2.1-2.4x, F 3.5-3.9x, H 1.10-1.20x. With a garbage collector: as in the first case.
- threads: several readers; rate: replaced after a few hundred reads: **H** (`lmdb-044`). Gain over A 16-44x, B 1.33-2.0x, C 75-220x, D 35-97x, E 1.97-3.9x, F 78-258x, G 0.98-2.0x. With a garbage collector: as in the first case.
- Anything else: **H** (`lmdb-044`), the best over all measured cases without special needs. Gain over A 1.22-51x.

## Notes

- See the path `elements-read-from-a-shared-list` if single elements of a list are replaced.
- See the path `a-set-that-grows-while-threads-look` if threads add to the data and not only replace it.
- See the path `relation-asked-by-all-threads` if each reader works out an answer that it can keep.
- The old data lives until each thread has read again (G); with H the writer knows when it can go.
- In a language with a garbage collector (Go, Java, C#) and for data that is never changed in place, one atomic pointer to the current version is enough: readers load it, the writer stores a new one, the collector frees the old. This was not part of the measurements; see `nginx-111` and `netty-114`.
- A, B and H are written for one writer at a time: several need a lock among them.
- In H a reader that stays long in one version stops the writer when all places for versions are used.
- Not exactly the same result: within the age of the data: a reader may still see the version that was replaced a moment ago.
