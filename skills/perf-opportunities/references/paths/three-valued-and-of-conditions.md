# Three valued and of conditions

Problem: Several conditions, each true, false or missing for a row, are joined by "and"; their values lie in bitmaps.

Search words: kleene, three-valued logic, bitwise, validity bitmap, sql

## Versions

- **A**: row by row with a branch; only the rows that are still undecided are asked for the next condition
- **B** `duckdb-095`: row by row without a branch
- **C** `duckdb-049`: a list of the undecided rows is kept and made shorter by each condition
- **D** `duckdb-101`: 64 rows at a time: "all true" and "one is false" are worked out with and, or on whole words

## Go straight to

- size: any: **D** (`duckdb-101`). Gain over A 54-674x, B 90-206x, C 51-370x.

## Notes

- See the path `three-valued-and-of-flag-bytes` if each value and each "missing" mark is a byte.
- "False" wins over "missing": keep one bitmap for "no condition is false" and one for "all are present and true".
- D works on whole words: the bits behind the last row have no meaning.
- Do not let large arrays that are written together all start at the same place in a page: at some distances the loop took up to 8x as long.
