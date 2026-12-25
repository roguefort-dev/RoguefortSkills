# Merge runs of plain numbers

Problem: Merge sorted runs of plain whole numbers into one sorted run.

Search words: k-way merge, loser tree, tournament

## Versions

- **A**: the heads of all runs are looked at for each number
- **B** `rocksdb-006`: a heap whose top is replaced in place
- **C**: a tree of winners; both children are read on the way up
- **D** `tigerbeetle-003`: a tree of losers with the heads in the tree; a run that has ended gets the largest number as head
- **E** `dragonfly-013`: neighbours are merged in rounds

## Go straight to

- shape: numbers of all runs mixed one by one: **D** (`tigerbeetle-003`). Gain over A 1.25-2.9x, B 1.38-1.97x, C 1.19-1.43x, E 0.99-1.95x.
- shape: about 100 numbers in turn from one run: **B** (`rocksdb-006`). Gain over A 1.16-5.5x, C 2.3-7.9x, D 1.97-5.4x, E 1.02-4.3x.
- Anything else: **B** (`rocksdb-006`), the best over all measured cases without special needs. Gain over A 0.87-5.5x. Slower than A in "8 runs of plain numbers, mixed" (compiled with AVX-512).

## Notes

- See the path `merge-sorted-inputs` if the place of each row is wanted.
- See the path `events-of-many-sources-in-order` if moving a source on is costly, because its state is loaded and stored each time.
- See the path `runs-of-uneven-length-merged` if the runs have to be found first and stand in one list.
- The largest number as a mark for the end works only if it cannot occur in the data.
