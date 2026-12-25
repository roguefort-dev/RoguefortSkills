# Rows with a larger partner

Problem: Of a sorted list "left", find the rows that are larger than no row of a second list (a join on left > right that keeps rows without a partner).

Search words: anti-join, outer join

## Versions

- **A**: a mark for each left row; each right row searches its first match and marks all rows behind it
- **B**: the same with 64 marks in a word
- **C** `duckdb-013`: the right rows are sorted, one sweep over both lists, each mark is set once
- **D** `datafusion-004`: one shared number for the first marked row; each right row lowers it with an atomic minimum
- **E** `datafusion-004`: the same, but the minimum of a whole batch is worked out first and stored with one atomic operation
- **F** `datafusion-005`: the smallest right row is found, then one binary search for it. Not if each right row is searched for anyway, to write the pairs.

## Go straight to

- size: up to about 10,000 left rows: **F** (`datafusion-005`). Gain over A 37-308x, B 41-192x, C 23-43x, D 27-52x, E 25-46x.
  - If each right row is searched for anyway, to write the pairs: **C** (`duckdb-013`). Gain over A 1.30-7.4x, B 1.43-4.6x, D 1.12-1.51x, E 1.03-1.25x.
- size: about a million left rows: **F** (`datafusion-005`). Gain over B 93-2831x, C 42-229x, D 62-209x, E 57-181x.
  - If each right row is searched for anyway, to write the pairs:
    - Compiled for plain x86-64: **E** (`datafusion-004`). Gain over B 1.63-16x, C 1.26-2.6x, D 1.03-1.08x.
    - Compiled with AVX-512 allowed: **C** (`duckdb-013`). Gain over B 2.2-40x, D 1.46-3.5x, E 1.34-3.1x.
- Anything else: **C** (`duckdb-013`), the best over all measured cases without special needs. Gain over A 1.30-7.4x.

## Notes

- See the path `pairs-with-a-larger-left-value` if the matches themselves are wanted.
- Leave out NULL and NaN first: they match nothing and must not become the smallest value.
- The marked rows are always the end of the sorted list, so its first one says everything. That holds for one comparison with <, <=, > or >=, not for a further condition on the pair.
