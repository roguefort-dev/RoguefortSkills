# Best groups by their maximum

Problem: Find the k groups with the largest maximum among many (group, value) rows.

Search words: top-k, group by, aggregation

## Versions

- **A**: a table with the maximum of every group; at the end all groups are sorted
- **B**: the same table, then a selection of the k best, and only these are sorted
- **C** `duckdb-006`: the same table, then a heap of k groups
- **D** `datafusion-021`: a heap and a table that hold only the k best groups; a value that does not beat the worst of them is dropped
- **E** `datafusion-021`: the same, and blocks of 256 values are first compared with the worst kept one

## Go straight to

- order: the values come at random or fall: **E** (`datafusion-021`). Gain over A 1.71-81x, B 1.57-52x, C 1.70-51x, D 1.07-3.8x.
- order: the values rise all the time; size: up to some 10,000 groups: **A**. Gain over B 0.91-1.00x, C 0.88-1.05x, D 10-20x, E 10-20x. Slower than C in "rising values, 10000 groups, k = 10" (compiled with AVX-512).
- order: the values rise all the time; size: hundreds of thousands of groups: **C** (`duckdb-006`). Gain over A 1.57-1.62x, B 1.00-1.02x, D 1.18-2.3x, E 1.16-2.4x.
- Anything else: **E** (`datafusion-021`), the best over all measured cases without special needs. Gain over A 0.05-81x. Slower than A in "rising values, 10000 groups, k = 1000" (compiled with AVX-512).

## Notes

- See the path `best-n-of-many-values` if each row stands for itself.
- D and E are right for a maximum (or, turned round, a minimum), which only gets better with more rows. They are wrong for sums, means and counts.
- If the choice among equal groups counts, add the number of the group to every comparison.
- Not exactly the same result: within which of several groups with an equal maximum is taken.
