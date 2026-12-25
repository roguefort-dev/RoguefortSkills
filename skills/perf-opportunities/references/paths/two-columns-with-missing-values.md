# Two columns with missing values

Problem: Two columns, each with a bitmap of the rows that have a value, are joined by an operation; a row without both values gets none.

Search words: validity bitmap, bitwise, columnar, null propagation

## Versions

- **A**: both bits are tested for each row
- **B** `duckdb-101`: words of both bitmaps are joined with and; a full word gets a loop without tests, an empty one is skipped, a mixed one is tested row by row
- **C** `duckdb-101` + `polars-116`: the joined bitmap is made first, then as B
- **D** `croaring-051`: the joined bitmap is read as runs of ones, each run gets a loop without tests; the ends are found by counting zeros
- **E** `croaring-051`: the same, the runs are found by filling and clearing with add and subtract
- **F** `polars-116`: the set bits of a mixed word are taken one by one, a full word gets a loop
- **G** `polars-071`: all rows are worked out without a look at the bitmaps, the joined bitmap is made in a loop of its own. Not if the operation may fail or do harm on a row without a value.
- **H** `duckdb-095`: all rows are worked out, the bit is a mask on the result. Not if the operation may fail or do harm on a row without a value.
- **I** `duckdb-061` + `duckdb-101`: a column without missing values has no bitmap; then one loop without tests, else as B

## Go straight to

- hits: no value is missing: **B** (`duckdb-101`). Gain over A 1.10-11x, C 0.99-1.39x, D 1.03-1.38x, E 1.03-1.33x, F 1.01-1.34x, G 1.00-2.6x, H 1.17-14x, I 0.75-1.02x. Slower than I in "sum, 1000 rows, missing: none" (compiled for plain x86-64).
- use: a cheap operation such as a sum; hits: 1 in 100 rows missing, or long runs: **E** (`croaring-051`). Gain over A 6.4-9.9x, B 0.69-2.2x, C 0.78-2.6x, D 1.00-1.05x, F 1.69-2.5x, G 0.72-3.8x, H 7.6-19x. Slower than B in "sum, 1000 rows, missing: 1%" (compiled with AVX-512), C in "sum, 65536 rows, missing: 1%" (compiled with AVX-512), G in "sum, 1000 rows, missing: 1%" (compiled with AVX-512).
- use: a cheap operation such as a sum; hits: about half of the rows missing: **G** (`polars-071`). Gain over A 10-30x, B 0.95-7.5x, C 1.01-7.6x, D 7.2-21x, E 5.5-14x, F 1.32-3.3x, H 4.3-12x.
  - If the operation may fail or do harm on a row without a value:
    - Compiled for plain x86-64: **F** (`polars-116`). Gain over A 6.9-8.1x, B 5.0-5.7x, C 5.0-5.7x, D 5.0-5.6x, E 3.8-4.3x.
    - Compiled with AVX-512 allowed: **B** (`duckdb-101`). Gain over A 16-30x, C 1.02-1.21x, D 10-21x, E 7.1-14x, F 1.80-3.3x.
- use: a dear operation such as a division; hits: 1 in 100 rows missing, or long runs: **E** (`croaring-051`). Gain over A 1.11-2.2x, B 0.97-1.21x, C 0.98-1.22x, D 1.00-1.01x, F 0.99-1.03x, G 0.98-3.4x, H 1.15-4.2x.
- use: a dear operation such as a division; hits: about half of the rows missing: **F** (`polars-116`). Gain over A 4.8-5.0x, B 3.4-3.9x, C 3.4-3.8x, D 3.4-3.6x, E 2.3-2.4x, G 1.86-1.92x, H 2.2-2.5x.
- hits: nearly all rows missing: **E** (`croaring-051`). Gain over A 15-18x, B 1.62-6.6x, C 1.77-7.0x, D 1.37-1.81x, F 1.02-1.19x, G 1.65-25x, H 20-33x.
- Anything else: **F** (`polars-116`), the best over all measured cases without special needs. Gain over A 1.07-17x.

## Notes

- See the path `present-values-appended-to-an-output` if the values that are present are written without gaps.
- See the path `spread-values-over-present-rows` if the values lie without gaps and must go to their rows.
- See the path `three-valued-and-of-conditions` if the columns hold only true and false.
- See the path `rows-put-at-places-with-their-bits` if the items of one column go to other places.
- For a division, G and H need a divisor that is not zero in the empty rows, for example the larger of the divisor and 1.
- The bits behind the last row in the last word must be zero: else B, C, E, F and I work on rows past the end.
