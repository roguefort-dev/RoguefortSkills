# Keys looked up while the table grows

Problem: Threads look up keys in a table with chains while one writer adds keys and the table doubles.

Search words: concurrent hash table, rcu, lock-free, read-write lock

## Versions

- **A**: one lock for the table; all wait while it doubles
- **B** `crossbeam-066`: several read-write locks; a reader takes one, the writer takes all
- **C** `dragonfly-026`: 64 parts, each with a lock of its own, that double one at a time
- **D** `duckdb-146`: the writer builds the larger table from copies and swaps one pointer; readers take no lock, old tables are kept. Takes more memory.
- **E** `dotnet-233`: the old array of buckets points to the new one; a search that ends in a moved chain goes on there, without a lock

## Go straight to

- use: the time of a search counts, while the table grows or after it: **E** (`dotnet-233`). Gain over A 1.05-49x, B 0.73-28x, C 1.02-7.4x, D 0.57-1.44x. Slower than B in "1 readers, nobody writes: slowest group of 16 searches" (compiled for plain x86-64), D in "7 readers, the table grows: slowest group of 16 searches" (compiled with AVX-512).
- use: the time of an insertion counts: **C** (`dragonfly-026`). Gain over A 3.0-9.5x, B 5.0-20x, D 1.90-2.3x, E 1.59-1.95x.
- Anything else: **E** (`dotnet-233`), the best over all measured cases without special needs. Gain over A 1.05-49x.

## Notes

- See the path `a-set-that-grows-while-threads-look` if threads test and add ids and no single writer does it.
- See the path `table-that-many-threads-read` if any thread may add a key and tables without chains can be used.
- D and E may free an old array only when no reader uses it any more.
