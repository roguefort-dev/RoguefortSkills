# List that only grows read by all

Problem: Many threads walk over a list to which entries are added now and then and from which none is removed.

Search words: rcu, copy-on-write, lock-free, append only, snapshot

## Versions

- **A**: each walk copies the list under a shared lock, then visits the copy
- **B**: each walk visits the entries under the shared lock
- **C** `crossbeam-066`: a lock for each reader; the writer takes all of them
- **D** `sqlite-179`: linked entries and a count that is stored last; readers take no lock and stop at the count they saw
- **E** `sqlite-179`: the same count, places in blocks of growing size that never move
- **F** `aeron-051` + `duckdb-146`: an array that never changes; each addition makes a new one and swaps the pointer. Not if old copies cannot be kept until no reader uses them.
- **G** `aeron-051` + `duckdb-146`: the same, with a use count; each reader takes the pointer and raises the count under a short lock

## Go straight to

- size: any: **E** (`sqlite-179`). Gain over A 1.17-36x, B 0.91-48x, C 0.92-2.8x, D 1.01-5.9x, F 0.81-2.2x, G 0.95-119x. Slower than F in "4 entries, 1 readers, no additions, a walk" (compiled for plain x86-64).

## Notes

- See the path `readers-of-rarely-replaced-data` if the data is replaced as a whole.
- See the path `a-set-that-grows-while-threads-look` if single ids are looked up and not the whole list visited.
- See the path `change-one-entry-of-a-published-table` if entries that are already there are changed too.
- See the path `readers-while-an-entry-is-rewritten` if an existing value is replaced.
- See the path `table-that-many-threads-read` if keys are looked up.
- See the path `elements-read-from-a-shared-list` if elements are also changed or taken away.
- Without that lock (G) the array can be freed between reading the pointer and raising the count.
- Not exactly the same result: within the moment: a walk sees the entries that were there when it began, or some newer ones.
