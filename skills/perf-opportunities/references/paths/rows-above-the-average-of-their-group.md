# Rows above the average of their group

Problem: Return the rows whose value is above the average of their own group.

Search words: decorrelate, window function, correlated subquery, aggregate

## Versions

- **A**: for each row a subquery scans the table for the average of its group
- **B** `sqlite-029`: the averages of all groups are worked out once, then joined
- **C**: for each row a subquery finds its group through an index
- **D** `sqlite-029`: the averages of all groups once, then joined, though there is an index

## Go straight to

- shape: no index on the group; rate: some dozen rows are asked, or more: **B** (`sqlite-029`). Gain over A 19-30x.
- shape: an index on the group; rate: about 1 row in 100 is asked: **C**. Gain over D 15-16x.
- shape: an index on the group; rate: 1 row in 10 is asked, or more: **D** (`sqlite-029`). Gain over C 1.36-8.1x.

## Notes

- See the path `needless-plan-steps` if a step can be left out altogether.
- With an index the subquery is cheaper only while few rows are asked: its work grows with each row, the work for all averages does not.
- A count over an empty group is 0 in the subquery, but a missing value after a join.
