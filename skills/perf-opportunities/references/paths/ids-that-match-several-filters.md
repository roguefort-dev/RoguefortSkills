# Ids that match several filters

Problem: Find the rows that match all filters of a query, with an index from each value of a column to its sorted row numbers.

Search words: inverted index, posting list, intersection, composite index

## Versions

- **A**: the row list of every filter is made in the order in which the query names them, and intersected step by step
- **B** `duckdb-045`: the same, but equalities first, then patterns, then negations; it stops when no row is left
- **C** `duckdb-153`: the filters sorted by the steps that each took in an earlier run. Not if the filters of this query were not measured in an earlier run.
- **D** `duckdb-153` + `postgresql-017`: the same order, and the intersection skips ahead in the longer list with doubling steps. Not if the filters of this query were not measured in an earlier run.
- **E** `sqlite-032` + `clickhouse-016`: sorted by the known number of matches; a filter whose list is long against the rows that are left is tested on these rows
- **F** `sqlite-032` + `duckdb-153`: the same, but sorted by the steps of an earlier run. Not if the filters of this query were not measured in an earlier run.
- **G** `clickhouse-016` + `duckdb-045`: a filter stops collecting when its list passes a fixed limit, and is tested on the rows at the end
- **H** `clickhouse-016` + `rocksdb-105`: the same, and the query remembers which filters passed the limit, so they are not tried again. Not if the filters of this query were not measured in an earlier run.
- **I** `kafka-049`: lists for each pair of a name and a value of another column; the pair is looked up, patterns and negations are tested on its rows. Takes more memory.

## Go straight to

- shape: two equalities, one of them on the column that the pairs begin with: **I** (`kafka-049`). Gain over A 355-25974x, B 157-4900x, C 154-4935x, D 65-2564x, E 3.9-123x, F 3.8-123x, G 3.8-200x, H 3.7-200x.
  - If memory is tight: **E** (`sqlite-032` + `clickhouse-016`). Gain over A 2.9-1226x, B 2.9-781x, C 2.9-783x, D 1.62-347x, F 0.92-1.00x, G 0.96-2.5x, H 0.94-2.5x.
- shape: one rare equality and a pattern that few values match: **E** (`sqlite-032` + `clickhouse-016`). Gain over A 56x, B 56x, C 56x, D 56x, F 0.98x, G 56x, H 56x, I 0.96-0.98x.
- shape: patterns and a frequent equality, but no equality on the column that the pairs begin with: **H** (`clickhouse-016` + `rocksdb-105`). Gain over A 23-26x, B 22-24x, C 17-19x, D 12x, E 54-55x, F 1.08x, G 1.78-1.88x, I 53-56x.
  - If the filters of this query were not measured in an earlier run: **G** (`clickhouse-016` + `duckdb-045`). Gain over A 13-14x, B 12-13x, E 29-31x, I 30x.
- Anything else: **E** (`sqlite-032` + `clickhouse-016`), the best over all measured cases without special needs. Gain over A 0.43-1226x. Slower than A in "wide pattern, common job, instance pattern, 182 rows found" (compiled with AVX-512).

## Notes

- See the path `order-of-conditions-learned` if there is no index and every condition is tested on the rows.
- The filters must be tests without side effects, or another order changes more than the time.
- The limit of G and H and the switch of E and F depend on how much slower a test on a row is than a step in a list; here one test counted as four steps and the limit was one row in 20.
