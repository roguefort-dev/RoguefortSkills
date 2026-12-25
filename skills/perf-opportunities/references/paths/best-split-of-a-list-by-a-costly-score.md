# Best split of a list by a costly score

Problem: Find the cuts of a sorted list into eight parts with the smallest total cost; the cost of a part holds powers of its size and of a length.

Search words: dynamic programming, cost model, sah

## Versions

- **A**: the powers are worked out for each part that is tried
- **B** `filament-022`: the powers of all sizes and of all lengths stand in two tables
- **C** `x264-032`: the finished cost of every pair of size and length stands in one table. Takes more memory.

## Go straight to

- size: about 40 items: **B** (`filament-022`). Gain over A 15-17x, C 0.98-1.06x.
- size: about 300 items: **C** (`x264-032`). Gain over A 16-19x, B 4.5-7.2x.
  - If memory is tight: **B** (`filament-022`). Gain over A 2.7-3.5x.
- Anything else: **B** (`filament-022`), the best over all measured cases without special needs. Gain over A 2.7-17x.

## Notes

- See the path `strings-shared-out-among-buckets` if the question is which split is good for a filter.
- The tables were made before; that time is not in the numbers.
