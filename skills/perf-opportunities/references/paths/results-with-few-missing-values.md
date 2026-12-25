# Results with few missing values

Problem: Compute a column in which some results are missing, and a bitmap that says which ones are there.

Search words: validity bitmap, null bitmap, nullable, two pass

## Versions

- **A**: a bit is set or cleared for each row
- **B** `mgba-153`: all bits are set before the loop; the loop only clears the bit of a missing row
- **C** `duckdb-061`: there is no bitmap until the first row is missing; then one is made with all bits set
- **D** `ffmpeg-260`: the bits of 64 rows are collected in a register and stored as one word
- **E** `polars-071`: one loop computes the values of all rows, a second loop computes the bits

## Go straight to

- use: a costly function such as a division; rate: none to half of the results are missing: **B** (`mgba-153`). Gain over A 1.02-1.23x, C 1.00-1.31x, D 1.00-1.32x, E 1.21-1.76x.
- use: a costly function such as a division; rate: all results are missing: **D** (`ffmpeg-260`). Gain over A 1.20-2.8x, B 1.22-2.8x, C 2.8-6.0x, E 1.11-1.40x.
- use: a cheap function such as a sum; rate: at most 1 in 1,000 results is missing:
  - Compiled for plain x86-64: **C** (`duckdb-061`). Gain over A 2.4x, B 0.98-1.02x, D 1.54-1.62x, E 1.73-1.77x.
  - Compiled with AVX-512 allowed: **D** (`ffmpeg-260`). Gain over A 3.6-3.7x, B 1.66-1.76x, C 1.66-1.73x, E 1.12-1.35x.
- use: a cheap function such as a sum; rate: 1 in 10 results or more is missing: **D** (`ffmpeg-260`). Gain over A 1.69-17x, B 0.82-16x, C 1.22-20x, E 1.09-1.39x. Slower than B in "sum that may overflow, 1024 rows, 10% missing: ns per row" (compiled for plain x86-64).
- Anything else: **D** (`ffmpeg-260`), the best over all measured cases without special needs. Gain over A 0.84-17x. Slower than A in "division, 1048576 rows, 50% missing: ns per row" (compiled with AVX-512).

## Notes

- See the path `column-built-value-by-value` if the values come from outside, one by one or as a list.
- See the path `aggregate-with-missing-values` if the column is only read and added up.
- See the path `smallest-of-a-column-with-missing-values` if the column is only read for its smallest value.
- See the path `rows-put-at-places-with-their-bits` if existing items are copied to other places.
- See the path `sums-per-group-with-rare-gaps` if the values are added up for each group.
- C counts as the same result if no bitmap means that all rows are there. Readers of the column can then leave out their own tests; that was not timed.
- E runs the function on every row. Give it a harmless input where the real one is not allowed, such as 1 in place of a divisor of 0.
- In D the value of a missing row must be chosen without a branch. The compiler may turn the choice into a branch; look at the machine code if the missing rows lie at random.
- The last word of the bitmap has bits behind the last row; clear them if readers count bits.
