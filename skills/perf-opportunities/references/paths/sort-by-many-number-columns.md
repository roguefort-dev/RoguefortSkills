# Sort by many number columns

Problem: Give the order of rows by several columns of whole numbers.

Search words: argsort, lexicographic, composite key, radix sort, sort key

## Versions

- **A**: one stable sort; each comparison goes through the columns until they differ
- **B** `arrow-017`: rows sorted by the first column, then each range of equal values by the next
- **C** `arrow-017` + `highway-006`: the same, and while a column is sorted its value stands beside the row number
- **D** `highway-006`: one sort of pairs of first column and row number; the other columns are read only on a tie
- **E** `duckdb-005`: all columns joined to one key that compares in order; key and row number are moved. Takes more memory.
- **F** `duckdb-005`: the same keys stay in place, only row numbers are moved. Takes more memory.

## Go straight to

- shape: first column with many different values, hardly a tie: **D** (`highway-006`). Gain over A 1.46-1.88x, B 1.10-1.49x, C 1.16-1.34x, E 1.37-4.2x, F 1.77-3.6x.
- shape: each value of the first column stands in about 10 rows: **D** (`highway-006`). Gain over A 1.42-1.49x, B 0.97-1.10x, C 1.08-1.26x, E 1.08-1.78x, F 1.57-1.80x.
- shape: each value of the first column stands in hundreds of rows or more: **B** (`arrow-017`). Gain over A 1.65-3.7x, C 1.30-5.5x, D 1.42-7.5x, E 1.28-6.6x, F 1.59-3.5x.
- Anything else: **B** (`arrow-017`), the best over all measured cases without special needs. Gain over A 1.23-3.7x.

## Notes

- See the path `sort-by-several-columns` if one of the columns is a float or a short text.
- See the path `sort-long-byte-keys` if the key is already one long row of bytes.
- See the path `version-numbers-in-order` if the parts are version numbers of one to five parts.
- See the path `sort-a-column-in-parts` if one column decides, and it lies in several parts.
- Equal rows keep their order only if the sort is stable, or if the row number is the last thing compared, as in C to E.
