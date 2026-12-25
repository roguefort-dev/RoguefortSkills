# Tiny new parts in a view

Problem: Every second all threads hand over the rows they have collected, and a new view must show them to the queries.

Search words: lsm, memtable, materialized view, compaction

## Versions

- **A** `rocksdb-026`: the small part of each thread is shown as it is; a merge in the background joins ten parts of a size later
- **B** `lucene-131`: the new small parts are merged first and then shown; after 100 ms the view opens without waiting for the end
- **C** `lucene-131`: the same with a limit of 5 ms
- **D** `tigerbeetle-125`: all threads write into one buffer, which becomes one part. Not if the threads cannot write into one common buffer.

## Go straight to

- threads: one (fewest parts): **A** (`rocksdb-026`). Gain over B 1.00x, C 1.00x, D 1.00x.
- threads: 8 or 32; size: about 20 rows from each thread (fewest parts): **B** (`lucene-131`). Gain over A 1.47-3.1x, C 1.00x, D 1.00x.
- threads: 8 or 32; size: about 2,000 rows from each thread (fewest parts): **B** (`lucene-131`). Gain over A 1.52-3.7x, C 1.52-3.7x, D 1.00x.
- threads: 8 or 32; use: the rows that are written count, not the parts (fewest per new row): **D** (`tigerbeetle-125`). Gain over A 1.21-1.52x, B 1.25-1.34x, C 1.21-1.37x.
  - If the threads cannot write into one common buffer: **C** (`lucene-131`). Gain over A 1.00-1.21x, B 0.98-1.03x.

## Notes

- Nothing was timed: this is a counted model. Assumed: 1 us to merge a row, one new view in each second, ten parts of a size are joined in the background.
- The view opens later with B: by less than 1 ms for 20 rows from each thread, by 16 ms for 2,000 rows from each of 8 threads and by 64 ms with 32 threads. With 2,000 rows C gave up every time and gained nothing.
- The cost of the common buffer of D when many threads write at once is not in the count.
- Deletions that arrive while B merges must be applied to the merged part too.
