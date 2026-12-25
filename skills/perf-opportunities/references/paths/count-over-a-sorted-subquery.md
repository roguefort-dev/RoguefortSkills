# Count over a sorted subquery

Problem: Count the rows of a subquery that asks for an order.

Search words: query plan, distinct, order by

## Versions

- **A**: the subquery sorts its rows, then they are counted
- **B** `duckdb-043`: the sort is left out, because nobody sees the order

## Go straight to

- size: any: **B** (`duckdb-043`). Gain over A 24-29x.

## Notes

- See the path `needless-plan-steps` if the needless step is a join.
- If the rows are used for more than a count, keep the sort where the subquery also has a limit, or where a function above it depends on the order.
