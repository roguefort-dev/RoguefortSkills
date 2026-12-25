# Filter on one side of a join

Problem: Join two tables on a key and keep only the rows with one certain key.

Search words: bloom filter, hash join, min/max, pushdown

## Versions

- **A**: the filter is tested on the first table only; the look-up table holds all rows of the second one
- **B** `duckdb-030`: the filtered first table becomes the look-up table; all rows of the second one look into it
- **C** `duckdb-030` + `duckdb-031`: the same, and rows of the second table outside the smallest and largest key of the look-up table are dropped first
- **D** `questdb-022`: the key must be the same on both sides, so the filter is tested on the second table too
- **E** `questdb-022`: the same, and the rows of the second table come from an index. Not if the second table has no index by the key.

## Go straight to

- size: the second table has about as many rows as the first or more: **E** (`questdb-022`). Gain over A 4.0-422x, B 1.33-118x, C 1.27-96x, D 1.18-64x.
  - If the second table has no index by the key: **D** (`questdb-022`). Gain over A 2.1-6.6x, B 1.13-1.84x, C 1.08-1.50x.
- size: the second table is far smaller than the first: **A**. Gain over B 1.01x, C 1.00-1.01x, D 0.99x, E 0.99-1.00x. The scan of the first table is nearly all of the time in each version.
- Anything else: **D** (`questdb-022`), the best over all measured cases without special needs. Gain over A 1.01-6.6x.

## Notes

- See the path `prefilter-rows-by-join-keys` if no single key is given; rows without a partner are dropped by a filter made from the join table.
- D and E work only for a filter on the key itself, and only if equal keys are equal for the filter too (mind text with ignored case, or -0 and 0).
- In an outer join the filter may only go over to the side that can be left out.
- Not exactly the same result: within the order of the pairs: B and C give them in the order of the second table, the others in that of the first.
