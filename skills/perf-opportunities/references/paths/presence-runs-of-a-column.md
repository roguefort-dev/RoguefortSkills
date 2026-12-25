# Presence runs of a column

Problem: Write which rows of a column have a value, as runs of present or missing rows.

Search words: rle, parquet, definition level, run-length, null bitmap

## Versions

- **A**: a bitmap of all rows is made, then its runs are read word by word
- **B** `highway-003`: if the first 128 rows are alike, the rest is tested in blocks and the test ends early; otherwise the bitmap
- **C** `duckdb-110`: the present rows of the whole column are counted first; the bitmap is made only if some, but not all, are present
- **D** `croaring-050`: the bitmap is made; the borders of the runs are found by comparing each word with itself shifted by one
- **E**: no bitmap: from one border to the next, row by row

## Go straight to

- hits: all rows are present, or all are missing: **C** (`duckdb-110`). Gain over A 1.71-2.5x, B 1.12-1.36x, D 1.61-2.0x, E 1.44-5.6x.
- hits: about half of the rows are present, in no order: **D** (`croaring-050`). Gain over A 2.5-3.3x, B 2.5-3.3x, C 2.8-3.4x, E 3.7-7.0x.
- hits: about one row in a hundred is missing, or only the last one:
  - Compiled for plain x86-64: **E**. Gain over A 1.19-1.26x, B 1.24-2.1x, C 1.81-1.96x, D 1.06-1.16x.
  - Compiled with AVX-512 allowed: **D** (`croaring-050`). Gain over A 1.16-1.40x, B 1.31-1.83x, C 1.63-1.83x, E 2.4-2.8x.
- Anything else: **D** (`croaring-050`), the best over all measured cases without special needs. Gain over A 1.06-3.3x.

## Notes

- See the path `flags-stored-as-runs-to-a-bitmap` for the way back.
- See the path `page-with-levels-and-codes` if a page is read, and its values must be put in their places.
- See the path `repeats-of-the-last-value-decoded` if runs of values are decoded.
- If nothing is known about the columns, the count in front of the borders of the bitmap would join the best of both; this pair was not measured.
- Why the walk without a bitmap is several times slower where the compiler may use AVX-512 is not known.
