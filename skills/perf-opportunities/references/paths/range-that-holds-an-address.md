# Range that holds an address

Problem: Find which of many ranges, sorted and one behind the other, holds an address.

Search words: memory map, interval, page table

## Versions

- **A**: binary search over the starts of the ranges
- **B**: binary search without branches: the half is chosen with a conditional move
- **C** `rocksdb-014`: the place is guessed from the address and the first and last start, then tried again in the part that is left
- **D** `golang-072`: a table with the first range of each 256 bytes; binary search between two entries. Not if a few ranges lie scattered over a wide address space, so that a table over the whole space is too large.
- **E** `golang-072`: a table with the first range of each 256 bytes; from there a walk to the right range. Not if a few ranges lie scattered over a wide address space, so that a table over the whole space is too large.
- **F** `golang-072`: the same in two steps: a number for each 4 KB and one byte for each 256 bytes in it. Not if a few ranges lie scattered over a wide address space, so that a table over the whole space is too large.
- **G** `jemalloc-005`: a table with two levels for each 4 KB; binary search among the ranges of that page. Not if a few ranges lie scattered over a wide address space, so that a table over the whole space is too large.
- **H** `jemalloc-006`: a small table with the last answers by address, 256 places, before the binary search
- **I** `jemalloc-006`: 8 groups of 2 last answers before the binary search
- **J** `jemalloc-006`: two small caches of whole ranges before the binary search

## Go straight to

- order: addresses from anywhere: **E** (`golang-072`). Gain over A 9.1-15x, B 2.5-8.0x, C 6.4-28x, D 1.08-1.63x, F 1.14-1.23x, G 1.61-5.2x, H 9.6-16x, I 9.3-16x, J 9.4-16x.
  - If a few ranges lie scattered over a wide address space, so that a table over the whole space is too large: **B**. Gain over A 1.84-3.6x, C 1.26-3.6x, H 1.99-3.8x, I 1.83-3.7x, J 1.79-3.9x.
- order: about 60 places again and again, as in stack traces: **E** (`golang-072`). Gain over A 6.8-11x, B 2.7-8.4x, C 6.2-16x, D 1.00-1.73x, F 1.17-1.24x, G 1.34-5.0x, H 1.60-3.1x, I 6.3-10x, J 5.7-8.8x.
  - If a few ranges lie scattered over a wide address space, so that a table over the whole space is too large: **H** (`jemalloc-006`). Gain over A 3.4-5.2x, B 1.66-3.9x, C 3.9-5.7x, I 3.3-4.2x, J 2.9-3.9x.
- use: a table is wanted, but as small as possible (fewest bytes): **G** (`jemalloc-005`). Gain over E 4.0-16x, F 1.25-5.0x. The searches without a table need no further memory at all.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.33-3.6x.

## Notes

- See the path `last-entry-not-behind-an-address` if the entries have only a start and are searched in rising order.
- See the path `ranges-added-first-then-asked` if the ranges are collected anew for a few questions.
- See the path `region-of-each-buffer-in-a-batch` if there are at most some dozens of ranges with gaps between them.
- Test before that the address does not lie behind the last range. The tables must be made anew when ranges change.
- One byte in the second step is enough for at most 255 ranges in 4 KB. The ranges here have 16 bytes or more: with smaller ones the walk behind the table gets long, so take the binary search between two entries. The small caches belong to one thread and must be emptied when ranges change.
