# Needless plan steps

Problem: Add up a column of a table that is joined with another one whose columns nobody uses.

Search words: join elimination, semi-join, foreign key, query plan

## Versions

- **A**: the join is carried out, then the sum
- **B** `duckdb-043`: the join is left out. Not if a row can find several partners, or drops out because it finds none.

## Go straight to

- size: any: **B** (`duckdb-043`). Gain over A 4.8-5.2x.
  - If a row can find several partners, or drops out because it finds none: **A**.

## Notes

- See the path `count-over-a-sorted-subquery` if the needless step is a sort.
- See the path `different-values-of-a-unique-column` if the needless step is a search for duplicates.
- See the path `rows-above-the-average-of-their-group` if a subquery runs for each row.
- Every row finds exactly one partner, or stays without one, if the key is declared unique and either the join keeps rows without a partner or a rule of the database promises that there is one.
