# Sort by several columns

Problem: Sort the rows of a table by a small whole number, then a 32-bit float, then a text of at most 8 bytes without zero bytes; missing floats (NaN) come last. The result is a list of row numbers.

Search words: normalized key, memcmp, argsort, row format

## Versions

- **A**: row numbers are sorted; a comparison reads the columns one after the other until two values differ
- **B** `postgresql-011`: the first column stands beside the row number; the other columns are read only on a tie
- **C** `duckdb-005`: the three values of a row are written as 14 bytes that sort like the row, one column after the other; row numbers are sorted by comparing these bytes
- **D** `duckdb-005` + `kfr-012`: the same bytes, written for 1,024 rows at a time
- **E** `duckdb-005` + `kfr-012`: the same bytes, and they are moved together with the row number while sorting
- **F** `duckdb-005` + `postgresql-011`: the first 8 bytes as one 64-bit number beside the row number; on a tie the text is read
- **G** `dolphin-125` + `meshopt-015`: all three values in one number of 128 bits beside the row number
- **H** `dolphin-125` + `meshopt-015` + `tigerbeetle-005`: the same numbers, sorted by counting passes from the last byte; a byte that is the same in all rows gets no pass

## Go straight to

- size: 1,000 rows; shape: 3 different values in the first column: **C** (`duckdb-005`). Gain over A 1.70-2.6x, B 1.26-2.2x, D 1.08-1.12x, E 1.16-1.21x, F 1.03-1.20x, G 0.99-1.11x, H 1.10-1.19x.
- size: 1,000 rows; shape: 1,000 different values in the first column, or more: **B** (`postgresql-011`). Gain over A 1.58-1.68x, C 1.48-1.90x, D 1.54-2.1x, E 1.74-2.3x, F 1.55-2.1x, G 1.60-2.1x, H 1.80-2.3x.
- size: 50,000 rows or more; shape: 3 different values in the first column: **H** (`dolphin-125` + `meshopt-015` + `tigerbeetle-005`). Gain over A 1.98-6.1x, B 1.44-5.4x, C 1.23-2.1x, D 1.24-2.1x, E 1.18-1.72x, F 1.09-4.3x, G 1.12-1.25x.
- size: 50,000 rows; shape: 1,000 different values in the first column:
  - Compiled for plain x86-64: **F** (`duckdb-005` + `postgresql-011`). Gain over A 1.76x, B 1.12x, C 1.27x, D 1.27x, E 1.24x, G 1.15x, H 1.07x.
  - Compiled with AVX-512 allowed: **B** (`postgresql-011`). Gain over A 1.57x, C 1.07x, D 1.07x, E 1.03x, F 0.95x, G 1.00x, H 0.92x.
- size: 50,000 rows; shape: 60,000 different values in the first column: **B** (`postgresql-011`). Gain over A 1.81x, C 1.79-1.90x, D 1.82-1.90x, E 1.73-1.86x, F 1.51-1.60x, G 1.69-1.73x, H 1.57-1.61x.
- Anything else: **G** (`dolphin-125` + `meshopt-015`), the best over all measured cases without special needs. Gain over A 0.81-4.9x. Slower than A in "1,000 rows, 60,000 values in the first column, many different floats" (compiled for plain x86-64).

## Notes

- See the path `sort-by-many-number-columns` if all columns are whole numbers.
- See the path `sort-by-a-costly-comparison` if the fields lie in records behind pointers or are long.
- See the path `order-by-score-then-name` if there is a score and a name of any length.
- See the path `search-by-score-then-name` if one row is looked up in the sorted list.
- The row number is the last criterion in every version, so equal rows keep their order.
- Longer texts do not fit into the keys of C to H. Then the text must be read on a tie.
- The float is turned into a whole number that sorts the same way: all bits are flipped if it is negative, else only the first one. This puts -0 before 0. A missing float (NaN) gets the largest number.
- H needs a second array of the same size.
