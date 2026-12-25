# Finished groups that stay

Problem: Build thousands of small sorted groups without double entries once, and keep them for the whole run.

Search words: arena, flat array, csr, set

## Versions

- **A**: each group is an ordered tree with room for 11 entries in each node
- **B** `rocksdb-004`: each group is a list of its own: all entries appended, sorted once, double ones removed; the spare room stays
- **C** `redis-080`: each group is built as a tree, then copied into an array of the exact size
- **D** `rocksdb-004` + `redis-080`: each group is sorted in one list that is used again, then copied into an array of the exact size
- **E** `rocksdb-004` + `sqlite-058` + `duckdb-079`: each group is sorted in that list and appended to one array for all groups; a second array holds the starts. Not if single groups must be freed or changed later.
- **F** `duckstation-243`: each group is built as a tree, then appended to one array for all groups. Not if single groups must be freed or changed later.

## Go straight to

- use: the time to build, walk or ask counts: **E** (`rocksdb-004` + `sqlite-058` + `duckdb-079`). Gain over A 1.37-4.7x, B 1.05-2.5x, C 1.03-6.3x, D 1.01-2.4x, F 0.98-4.2x.
  - If single groups must be freed or changed later: **B** (`rocksdb-004`). Gain over A 1.26-4.2x, C 0.92-3.4x, D 0.71-1.00x. Slower than D in "0 to 20 entries: build" (compiled for plain x86-64).
- use: memory counts (fewest bytes a group): **F** (`duckstation-243`). Gain over A 1.69-6.3x, B 1.30-2.7x, C 1.01-1.45x, D 1.01-1.45x, E 1.00x. E ends with the same arrays and builds them much faster.
  - If single groups must be freed or changed later: **C** (`redis-080`). Gain over A 1.67-4.4x, B 1.29-1.87x, D 1.00x.

## Notes

- See the path `sorted-index-from-entries-in-any-order` if there is one large index, not many small groups.
- The starts in E and F are 32-bit numbers here: enough for about four billion entries.
- Whole entries were compared. If only a part of an entry is the key, the tree keeps the first of equal ones: then use a stable sort and keep the first.
