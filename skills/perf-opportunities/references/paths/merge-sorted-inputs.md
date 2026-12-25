# Merge sorted inputs

Problem: Merge sorted inputs into one list of places (input, row); equal keys come in the order of the inputs.

Search words: k-way merge, loser tree, cached key

## Versions

- **A**: the first rows of all inputs are looked at for each output row
- **B** `rocksdb-006`: a heap whose top is replaced in place
- **C** `rocksdb-006` + `scylladb-014`: the same heap; an input that has won three times stays out and is compared with the top alone
- **D** `rocksdb-006` + `rocksdb-003`: the same heap, but no merge at all if only one input has rows
- **E** `rocksdb-006` + `clickhouse-010`: a heap; all rows before the next input are taken at once
- **F** `clickhouse-009`: the inputs stand in a sorted array; the front one stays or moves to its place
- **G** `clickhouse-009` + `clickhouse-010`: the sorted array; all rows before the next input are taken at once
- **H** `tigerbeetle-003`: a tree of losers: one comparison for each level and row
- **I**: one list after the other is merged into the result
- **J** `dragonfly-013`: neighbours are merged in pairs, then the results in pairs, with two buffers
- **K** `croaring-086`: the two shortest lists are merged first, again and again

## Go straight to

- shape: rows of all inputs mixed one by one: **H** (`tigerbeetle-003`). Gain over A 1.00-20x, B 1.05-1.34x, C 1.15-1.40x, D 1.05-1.33x, E 1.04-1.44x, F 1.01-1.57x, G 0.92-1.75x, I 0.68-13x, J 0.79-1.20x, K 0.99-1.37x. Slower than I in "2 inputs, 30000 rows, mixed, one number" (compiled with AVX-512), J in "2 inputs, 30000 rows, mixed, one number" (compiled with AVX-512).
- shape: about 100 rows in turn from one input: **G** (`clickhouse-009` + `clickhouse-010`). Gain over A 1.30-355x, B 1.33-14x, C 1.24-5.8x, D 1.34-14x, E 0.94-1.19x, F 1.24-14x, H 1.25-24x, I 1.27-278x, J 1.12-31x, K 1.24-46x.
- shape: only one of the inputs has rows: **D** (`rocksdb-006` + `rocksdb-003`). Gain over A 2.5-69x, B 2.5-69x, C 2.6-16x, E 1.28-12x, F 2.6-69x, G 1.29-11x, H 7.1-44x, I 2.2-23x, J 1.78-81x, K 2.3-102x.
- Anything else: **G** (`clickhouse-009` + `clickhouse-010`), the best over all measured cases without special needs. Gain over A 0.76-355x. Slower than A in "2 inputs, 30000 rows, mixed, two numbers and a text" (compiled with AVX-512).

## Notes

- See the path `merge-runs-of-plain-numbers` if only the numbers themselves are merged.
- See the path `merge-blocks-that-rarely-overlap` if the rows lie in blocks of which most do not overlap.
- See the path `events-of-many-sources-in-order` if moving a source on is costly, because its state is loaded and stored each time.
- See the path `names-in-stacked-tables-with-deletions` if newer inputs hide or delete entries of older ones.
- See the path `merge-rows-of-many-columns` if the rows have many columns that must be copied.
- See the path `heads-of-text-columns-in-a-merge` if the keys are texts that lie behind an address.
- The tests for a single input and for long stretches can stand in front of any of the merges.
