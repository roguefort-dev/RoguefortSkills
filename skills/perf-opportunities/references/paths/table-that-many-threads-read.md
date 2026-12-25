# Table that many threads read

Problem: Several threads look up keys in one shared table, and now and then one of them adds a key. Nothing is removed.

Search words: concurrent map, rcu, read-write lock, lock-free

## Versions

- **A**: one table behind a lock
- **B**: one table behind a read-write lock
- **C**: 64 tables chosen by the hash, each with a lock of its own
- **D** `golang-171`: a tree over the bits of the hash with 16 children for each node; readers take no lock, a writer locks one node
- **E** `victoriametrics-076`: a frozen table without a lock, and a small one for new keys under a lock; now and then both are joined into a new frozen table
- **F** `duckdb-146`: 256 tables; an addition copies its table, changes the copy and swaps the pointer, readers take no lock

## Go straight to

- threads: 1; rate: at most 1 addition in 1,000 look-ups: **E** (`victoriametrics-076`). Gain over A 1.25-1.36x, B 1.25-1.38x, C 1.24-1.90x, D 1.39-2.2x, F 0.88-1.36x. Slower than F in "1000000 keys, 1 threads, 0% additions" (compiled for plain x86-64).
- threads: 1; rate: about 5 additions in 100 look-ups; size: up to about 10,000 keys: **B**. Gain over A 1.00-1.32x, C 1.14-1.34x, D 1.63-1.83x, E 1.39-1.52x, F 2.0-3.6x.
- threads: 4 to 8; rate: at most 1 addition in 1,000 look-ups: **E** (`victoriametrics-076`). Gain over A 11-161x, B 2.9-89x, C 1.46-11x, D 1.06-2.3x, F 0.80-1.46x. Slower than F in "100 keys, 8 threads, 0.1% additions" (compiled with AVX-512).
- threads: 4 to 8; rate: about 5 additions in 100 look-ups; size: up to about 10,000 keys: **D** (`golang-171`). Gain over A 18-49x, B 7.9-43x, C 1.41-3.7x, E 2.2-8.9x, F 2.5-13x.
- threads: 1 to 4; rate: about 5 additions in 100 look-ups; size: about a million keys: **E** (`victoriametrics-076`). Gain over A 1.16-11x, B 1.21-4.7x, C 1.27-1.53x, D 2.0-2.3x.
- threads: 8; rate: about 5 additions in 100 look-ups; size: about a million keys: **D** (`golang-171`). Gain over A 16-17x, B 12x, C 1.18-1.21x, E 1.95-1.96x.
- Anything else: **E** (`victoriametrics-076`), the best over all measured cases without special needs. Gain over A 0.66-161x. Slower than A in "100 keys, 1 threads, 5% additions" (compiled for plain x86-64).

## Notes

- See the path `a-set-that-grows-while-threads-look` if most ids are tested once and missing ones are added at once.
- See the path `keys-looked-up-while-the-table-grows` if one writer adds keys to a table with chains.
- See the path `settings-read-by-all-threads` if nothing changes after the start of the program.
- See the path `list-that-only-grows-read-by-all` if the threads walk over all entries.
- See the path `shared-map-read-write-mix` if entries are changed too, not only added.
- See the path `elements-read-from-a-shared-list` if elements are read by their place, not looked up by a key.
- Every key that was looked up was there. In E a missing key also takes the lock while new keys wait to be joined.
- In D, E and F old nodes and tables may be freed only when no reader uses them any more. Here they stayed until the end, so this work is not in the times.
- With 4 and 8 threads the times of B differed much from run to run, but it was never near the fastest version there.
- F was not measured with a million keys and additions: each addition copies a table of about 4,000 keys.
- With one thread and 5 additions in 100 look-ups A and B take the same time in most runs. The lock of B gains only with several readers.
