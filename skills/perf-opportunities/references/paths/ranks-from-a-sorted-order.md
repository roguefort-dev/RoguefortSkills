# Ranks from a sorted order

Problem: Give each row its rank when the sorted order of the rows is known; equal values share a rank.

Search words: dense rank, window function, ties, permutation

## Versions

- **A**: for each kind of rank, each value is compared with the one before it in the order
- **B** `arrow-092`: one pass compares neighbours and sets the top bit of the row number if they are equal; the ranks look only at this bit
- **C** `pebble-044`: one pass compares neighbours and writes a list of bits; the ranks look only at these
- **D**: as at first, for numbers, but the value before is kept in a register and not read again

## Go straight to

- size: about 10,000 rows; use: one kind of rank: **A**. Gain over B 1.06-1.70x, C 1.10-1.94x, D 0.94-0.97x.
- size: about 10,000 rows; shape: numbers; use: several kinds of rank from one order: **A**. Gain over B 0.99-1.07x, C 1.16-1.22x, D 1.04-1.08x.
- size: about 10,000 rows; shape: texts; use: several kinds of rank from one order: **B** (`arrow-092`). Gain over A 1.94-2.3x, C 1.05-1.15x.
- size: millions of rows: **B** (`arrow-092`). Gain over A 1.08-3.2x, C 0.76-1.32x, D 1.07-2.5x. Slower than C in "3000000 numbers, 100 different, three ranks and the position" (compiled for plain x86-64).
- Anything else: **B** (`arrow-092`), the best over all measured cases without special needs. Gain over A 0.59-3.2x. Slower than A in "10000 numbers, every value once, dense rank" (compiled for plain x86-64).

## Notes

- The top bit needs row numbers below 2^31, and it is written into the order: clear it again before others use the order. `polars-054` uses the same bit for another mark, "seen by a probe".
- Test for an empty list first: the versions that keep the value or the row before read the first row at once.
- For millions of numbers with only 100 different values the bit in the row number and the list of bits are equally fast; which one led changed from run to run.
