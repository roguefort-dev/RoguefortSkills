# Inputs that mostly fail a test

Problem: Decide for many inputs whether they show a pattern: six groups of 4 to 160 small tests each give a sum, and every sum must reach its limit.

Search words: cascade, classifier, early exit, object detection

## Versions

- **A**: all six groups are worked out for each input
- **B**: large groups first; an input is left at the first sum that fails
- **C** `x264-016` + `duckdb-045`: small groups first; an input is left at the first sum that fails
- **D** `sqlite-032` + `duckdb-045` + `duckdb-049`: small groups first, group by group: a list holds the inputs of a batch that are left, and is written without a branch

## Go straight to

- hits: up to about 10% of the inputs pass: **D** (`sqlite-032` + `duckdb-045` + `duckdb-049`). Gain over A 4.8-8.3x, B 2.5-3.9x, C 1.09-1.17x.
- hits: about half of the inputs pass: **C** (`x264-016` + `duckdb-045`). Gain over A 1.75-1.77x, B 1.31-1.33x, D 0.98-0.99x.
- hits: nearly all inputs pass: **A**. Gain over B 0.96-0.97x, C 0.94x, D 0.95x.
- Anything else: **C** (`x264-016` + `duckdb-045`), the best over all measured cases without special needs. Gain over A 1.07-7.3x.

## Notes

- See the path `filter-several-conditions` if the tests are single comparisons on the columns of a table.
- See the path `order-of-conditions-learned` if nobody knows before which test is cheap and turns most away.
- The gain comes from groups that are cheap and still turn inputs away. The smallest group let 44 to 100% of the inputs through, depending on the pattern.
- D worked on batches of 1,024 inputs and needs a number for each input of a batch.
