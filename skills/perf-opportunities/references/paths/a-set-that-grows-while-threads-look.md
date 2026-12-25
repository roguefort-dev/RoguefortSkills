# A set that grows while threads look

Problem: Threads test ids against one shared set and add those that it lacks.

Search words: concurrent set, read-write lock, snapshot, visited set

## Versions

- **A**: one set behind a mutex that every look-up takes
- **B**: one set behind a read-write lock
- **C** `victoriametrics-076`: a frozen set behind an atomic pointer, read without a lock; new ids go into a small pending set under a lock, and both are merged now and then
- **D** `duckdb-146`: the set is cut into parts; a writer copies one part, changes the copy and swaps the pointer, readers take no lock
- **E**: 64 sets chosen by the hash of the id, each with its own lock
- **F** `crossbeam-066`: several read-write locks; a reader takes the one of its thread, a writer takes all of them

## Go straight to

- threads: 1: **C** (`victoriametrics-076`). Gain over A 1.10-1.66x, B 1.10-1.66x, D 1.39-2.3x, E 1.27-1.73x, F 1.23-1.99x.
- threads: 4 or more; hits: no new ids come any more: **C** (`victoriametrics-076`). Gain over A 90-230x, B 27-110x, D 1.52-1.83x, E 4.0-13x, F 1.32-1.58x.
- threads: 4 or more; hits: some ids are still new (one in 1,000 or more): **D** (`duckdb-146`). Gain over A 22-128x, B 8.2-64x, C 7.9-30x, E 1.34-8.5x, F 0.97-15x.
- Anything else: **D** (`duckdb-146`), the best over all measured cases without special needs. Gain over A 0.48-137x. Slower than A in "1 threads, 1 of 10 is new" (compiled for plain x86-64).

## Notes

- See the path `table-that-many-threads-read` if nearly all keys are there and a value is looked up.
- Each merge of the pending set (`victoriametrics-076`) holds a second copy of the whole set for a moment.
- C and D may free an old copy only when no reader uses it any more.
