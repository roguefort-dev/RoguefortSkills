# Names in stacked tables with deletions

Problem: List all living names from several sorted tables, where newer tables hide or delete names of older ones.

Search words: lsm, k-way merge, tombstone, iterator

## Versions

- **A**: a heap of the tables; for each name the top is taken out and put in again
- **B** `rocksdb-006`: the top is replaced and sinks in one step
- **C** `rocksdb-006` + `clickhouse-010`: the same; a name from the same table as the one before is not compared with it, and the last table that is left is read without the heap
- **D** `clickhouse-010`: as long as one table is ahead of the second one, a whole piece of it is taken; its end is found by doubling steps and halving

## Go straight to

- shape: each table covers a range of names of its own: **D** (`clickhouse-010`). Gain over A 28x, B 12x, C 8.9x.
- shape: the names of the tables lie mixed: **D** (`clickhouse-010`). Gain over A 1.50-2.4x, B 1.00-1.30x, C 0.91-1.13x.
- Anything else: **D** (`clickhouse-010`), the best over all measured cases without special needs. Gain over A 1.50-28x.

## Notes

- See the path `merge-sorted-inputs` if no input hides or deletes entries of another one.
- See the path `merge-blocks-that-rarely-overlap` if the inputs are blocks that mostly do not overlap.
- See the path `one-name-in-stacked-tables` if single names are asked for.
- See the path `events-of-many-sources-in-order` if nothing is hidden, and moving a source on is costly.
- Between equal names the newest table must come first, also in the short ways.
- The versions with short ways need tables that hold each name only once.
- The version that takes whole pieces looks at all tables to find the first two; five tables were measured. With many tables a heap must find them.
