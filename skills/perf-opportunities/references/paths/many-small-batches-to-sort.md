# Many small batches to sort

Problem: Sort rows that arrive in many small batches.

Search words: lsm, merge sort, incremental sort, run, k-way merge

## Versions

- **A**: each batch is sorted, then all of them are merged
- **B** `sqlite-007`: batches are gathered up to 32,768 rows, sorted, and these runs are merged
- **C** `sqlite-007`: batches are gathered up to 262,144 rows, sorted, and these runs are merged
- **D** `rocksdb-004`: all batches go into one array, which is sorted once
- **E** `rayon-010`: each batch is sorted; neighbours whose ends are in order are joined to one run, and only the rest is merged

## Go straight to

- order: rows at random: **D** (`rocksdb-004`). Gain over A 1.21-4.7x, B 1.13-2.4x, C 1.06-1.80x, E 1.25-4.4x.
- order: each batch holds later keys than the one before: **E** (`rayon-010`). Gain over A 1.13-1.98x, B 1.22-2.5x, C 1.13-2.4x, D 1.03-2.2x.
- Anything else: **D** (`rocksdb-004`), the best over all measured cases without special needs. Gain over A 0.79-4.7x. Slower than A in "text of 24, 65536 rows in batches of 100, in time order" (compiled for plain x86-64).

## Notes

- The sorts are not stable: compare the row number too, and all versions give the same order.
- D needs room for all rows at once; sorted runs can wait on a disk.
- Not exactly the same result: within the order of rows with equal keys.
