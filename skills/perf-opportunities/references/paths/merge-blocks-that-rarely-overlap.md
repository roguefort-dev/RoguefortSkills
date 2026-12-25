# Merge blocks that rarely overlap

Problem: Merge sorted lists whose rows lie in blocks; long stretches may come from one list.

Search words: k-way merge, zone map

## Versions

- **A**: a heap; each row is popped and the next one of its list pushed
- **B** `rocksdb-006`: the top of the heap is replaced in place, row by row
- **C** `clickhouse-010`: the number of rows before the head of the next list is found by halving, and they are copied at once
- **D** `clickhouse-010`: the last row of the block is tested first; if it still comes before the next list, the whole block is copied, else halving
- **E** `clickhouse-010`: the last row is tested first, else the rows are counted from the front
- **F** `clickhouse-009` + `clickhouse-010`: the lists stand in a sorted array and not in a heap, rows are copied in batches
- **G** `croaring-038`: four rows at a time while the fourth comes before the head of the next list
- **H** `clickhouse-017`: a sweep over the first and last times of all blocks; blocks that touch no other one are copied, only the rest is merged

## Go straight to

- shape: blocks that do not overlap, or only at their ends: **D** (`clickhouse-010`). Gain over A 5.6-45x, B 1.34-5.7x, C 0.95-1.06x, E 0.99-1.57x, F 0.99-1.56x, G 0.92-1.49x, H 1.00-1.20x.
- shape: about 8 rows in turn from one list: **G** (`croaring-038`). Gain over A 4.2-7.0x, B 1.13-2.1x, C 1.49-1.87x, D 1.48-1.89x, E 1.11-1.57x, F 1.10-1.56x, H 1.51-1.99x.
- shape: rows of all lists mixed one by one: **B** (`rocksdb-006`). Gain over A 1.12-1.41x, C 1.39-1.73x, D 1.38-1.71x, E 1.08-1.20x, F 1.04-1.28x, G 1.09-1.17x, H 1.38-1.74x.
- Anything else: **G** (`croaring-038`), the best over all measured cases without special needs. Gain over A 1.02-30x.

## Notes

- See the path `merge-sorted-inputs` if the output is a list of places, or an input can be empty.
- See the path `merge-rows-of-many-columns` if each row has many columns.
- See the path `events-of-many-sources-in-order` if moving a source on is costly, because its state is loaded and stored each time.
- See the path `names-in-stacked-tables-with-deletions` if newer lists hide or delete entries of older ones.
