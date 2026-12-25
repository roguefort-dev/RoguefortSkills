# Rows that match any condition

Problem: Find the rows of a column store that meet at least one of several conditions; one of them, a search in a text, costs far more than the others.

Search words: late materialization, selectivity, predicate ordering

## Versions

- **A**: every condition runs on all rows of a block, and the results are joined with OR
- **B**: row by row, until one condition matches
- **C** `duckdb-049`: each condition runs only on the rows that no condition before it has matched, bit by bit
- **D** `duckdb-049`: the same for the dear condition, but the cheap ones run on the whole block
- **E** `croaring-025`: every condition runs on the whole block, but it ends when all rows have matched
- **F** `duckdb-049`: the numbers of the undecided rows stand in a list that gets shorter
- **G** `duckdb-049` + `croaring-025`: the conditions are sorted once for a query, the dear one last; then as in D

## Go straight to

- order: the dear condition stands last; hits: up to 99% of the rows, or all rows in half of the blocks: **D** (`duckdb-049`). Gain over A 1.04-21x, B 1.70-7.3x, C 1.34-3.9x, E 0.94-21x, F 1.89-7.9x, G 0.94-1.03x.
- order: the dear condition stands last; hits: every row matches a cheap one: **E** (`croaring-025`). Gain over A 26-59x, B 8.4-21x, C 5.7-11x, D 1.02-1.12x, F 9.2-23x, G 1.03-1.12x.
- order: the dear condition stands first: **G** (`duckdb-049` + `croaring-025`). Gain over A 1.70-2.1x, B 3.8-4.2x, C 2.2-2.3x, D 1.74-1.82x, E 1.70-2.2x, F 3.0-3.6x.
- use: only cheap conditions: **A**. Gain over B 15-35x, C 5.1-11x, D 1.05-1.16x, E 1.03-1.05x, F 8.3-23x, G 1.05-1.16x.
- Anything else: **D** (`duckdb-049`), the best over all measured cases without special needs. Gain over A 0.86-53x. Slower than A in "1048576 rows, only cheap ones, 30%" (compiled with AVX-512).

## Notes

- See the path `filter-several-conditions` if all conditions have to hold.
- See the path `rows-with-any-partner` if a row has to match at least one row of another table.
- See the path `ids-in-any-of-two-large-sets` if the matches of each condition are stored sets already.
- See the path `order-of-conditions-learned` if all conditions must hold.
- The conditions must have no side effects and cannot fail, as most versions test rows that are decided already, and G changes the order.
- Measured with blocks of 1,024 rows; the search in a text cost about fifty times as much as a comparison.
- D stops as soon as no row of the block is undecided. G is the same code as D if the dear condition stands last already.
- With cheap conditions only, A and E do nearly the same work, and which one is first changed between runs.
