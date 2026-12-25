# Spread values over present rows

Problem: Spread packed values over the rows of a column, by a bitmap of the rows that have one; the others get a mark.

Search words: null bitmap, expand, scatter, pdep, parquet

## Versions

- **A**: the bit of each row tested; next packed value or mark
- **B**: length of the next run of ones or zeros counted inside a 64-bit word; ones copied, zeros filled as a block
- **C** `croaring-051`: runs of ones found across words with add and subtract; each copied as a block
- **D** `polars-116`: all rows set to the mark, then a loop over the set bits; full words copied as a block
- **E** `duckdb-095`: packed value always read, value or mark selected without a branch, place goes on by the bit
- **F** `duckdb-110` + `duckdb-095`: full words copied and empty words filled as a block, the others as in E

## Go straight to

- shape: all or nearly all rows present, or present and missing rows in long runs: **C** (`croaring-051`). Gain over A 2.6-8.4x, B 0.84-1.64x, D 1.41-3.0x, E 1.10-3.9x, F 0.94-2.0x. Slower than B in "2000000 rows, all present" (compiled with AVX-512).
- shape: present and missing rows mixed at random, about half of them each: **E** (`duckdb-095`). Gain over A 8.5-10x, B 6.8-8.3x, C 6.3-7.7x, D 0.98-1.46x, F 1.00-1.05x.
- shape: few rows present (about 1%): **D** (`polars-116`). Gain over A 5.0-13x, B 1.20-2.2x, C 1.03-1.80x, E 2.2-4.9x, F 1.61-3.1x.
- Anything else: **F** (`duckdb-110` + `duckdb-095`), the best over all measured cases without special needs. Gain over A 1.98-9.7x.

## Notes

- See the path `present-values-appended-to-an-output` if the packed values are to be taken out of the rows, or missing rows get no place.
- See the path `numbers-with-a-mark-added-up` if a column with a special value for "missing" is added up.
- E and F read a packed value before they know if it is needed: the packed array needs one more place at its end.
- C, D and F need zero bits behind the last row in the last word of the bitmap.
- E and F are fast only if the compiler keeps the selection free of a branch: look at the machine code.
