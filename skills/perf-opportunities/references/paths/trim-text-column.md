# Trim text column

Problem: Remove the spaces at the beginning of every row of a column of texts that lie one after the other in one buffer.

Search words: string column, zero-copy, view, whitespace

## Versions

- **A**: the spaces are skipped byte by byte, and the rest of each row is appended to the output
- **B** `duckdb-102` + `ppsspp-170`: a row of up to 16 bytes is copied with one copy of fixed 16 bytes, and the end moves on by the true length. Not if you may not read 16 bytes behind the column and write 16 bytes past the end of the output.
- **C** `curl-088`: rows that change nothing are collected and copied as one run
- **D** `curl-088`: the same, and the spaces are skipped 16 at a time
- **E**: all rows are looked at first; if none begins with a space, the whole column is copied, else each row as in A

## Go straight to

- hits: no row begins with a space: **E**. Gain over A 1.55-11x, B 1.48-3.5x, C 1.01-1.99x, D 0.97-1.76x.
- hits: about 1 row in 100 begins with a space: **D** (`curl-088`). Gain over A 1.28-5.4x, B 1.17-4.0x, C 1.00-1.05x, E 1.58-6.0x.
- hits: about 1 row in 5 or more begins with a space; size: short rows of about 8 bytes with a few spaces: **B** (`duckdb-102` + `ppsspp-170`). Gain over A 1.78-2.6x, C 1.15-1.86x, D 1.13-1.86x, E 1.86-2.7x.
  - If you may not read 16 bytes behind the column and write 16 bytes past the end of the output: **C** (`curl-088`). Gain over A 1.02-2.3x, D 0.95-1.05x, E 1.06-2.4x.
- hits: about 1 row in 5 or more begins with a space; size: rows of about 100 bytes, or many spaces: **D** (`curl-088`). Gain over A 0.91-3.7x, B 0.94-3.7x, C 0.97-2.1x, E 0.98-4.0x.
- Anything else: **D** (`curl-088`), the best over all measured cases without special needs. Gain over A 0.91-6.2x.

## Notes

- Only the plain space is removed here. For other white space the test for one byte grows, not the copying.
- If the reader of the column can hold a start and a length for each row, nothing needs to be copied.
