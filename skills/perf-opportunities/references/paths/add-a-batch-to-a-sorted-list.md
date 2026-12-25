# Add a batch to a sorted list

Problem: A batch of new entries, some of them known already, comes to a sorted list without duplicates.

Search words: insert

## Versions

- **A**: the batch is appended and all is sorted again with a stable sort that finds sorted runs
- **B**: the same with an unstable sort
- **C** `tigerbeetle-004`: only the batch is sorted, unless it is in order; then list and batch are merged
- **D** `tigerbeetle-004` + `croaring-076`: the same without a second array: the old entries are moved to the end of the array first, then merged to the front
- **E** `tigerbeetle-004` + `croaring-029`: entries that exist already are looked up in place; the merge starts at the first new one
- **F** `tigerbeetle-004` + `clickhouse-010`: for each new entry the end of the run of old ones before it is found by growing steps, and the run is copied as a block

## Go straight to

- size: a batch of up to about 1% of the list; order: anywhere in the list: **F** (`tigerbeetle-004` + `clickhouse-010`). Gain over A 4.3-21x, B 22-66x, C 3.8-13x, D 3.3-11x, E 0.91-8.3x.
- size: a batch of a quarter of the list or more; order: anywhere in the list: **C** (`tigerbeetle-004`). Gain over A 1.19-1.81x, B 1.41-6.0x, D 0.62-1.85x, E 0.91-3.0x, F 0.83-1.85x. Slower than D in "250 entries to 1000, at random, in order: ns per entry of both" (compiled for plain x86-64), F in "250 entries to 1000, at random: ns per entry of both" (compiled with AVX-512).
- size: any; order: the batch lies behind the end of the list: **E** (`tigerbeetle-004` + `croaring-029`). Gain over A 1.14-9.5x, B 1.37-9.3x, C 2.3-26x, D 2.1-21x, F 0.96-2.8x.
- Anything else: **F** (`tigerbeetle-004` + `clickhouse-010`), the best over all measured cases without special needs. Gain over A 0.42-21x. Slower than A in "1000 entries to 1000, behind the end, in order: ns per entry of both" (compiled for plain x86-64).

## Notes

- See the path `insert-a-sorted-batch-into-a-sorted-list` if the batch is sorted already and none of its entries is in the list.
- See the path `rows-slightly-out-of-order` if batches keep coming and most rows are newer than all stored ones.
- Entries that are equal must be the same in all parts: if they carry a value, say which one wins.
