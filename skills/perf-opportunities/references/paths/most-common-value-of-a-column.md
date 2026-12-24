# Most common value of a column

Problem: Find the most frequent value of a column of whole numbers, the smallest one among equals.

## Versions

- **A**: a hash table of the library with a count for each value
- **B**: a flat hash table that points to counts stored elsewhere
- **C** `clickhouse-064`: a flat hash table with the count in the slot beside the key
- **D** `arrow-011`: a sorted copy, whose runs of equal values are measured
- **E** `arrow-011`: a sorted copy; each value is compared with the one that stands as far behind it as the best run so far is long
- **F** `duckdb-001` + `clickhouse-064`: an array of counts indexed by the value if the range is small, else the flat table
- **G** `duckdb-001` + `arrow-011`: an array of counts if the range is small, else the sorted copy

## Go straight to

- shape: the range of the values is not larger than the number of rows: **F** (`duckdb-001` + `clickhouse-064`). Gain over A 8.7-17x, B 8.8-30x, C 1.66-6.5x, D 4.6-16x, E 3.1-16x, G 0.96-1.25x.
- shape: values far apart, each about 20 times or more: **C** (`clickhouse-064`). Gain over A 2.5-3.7x, B 3.4-4.1x, D 2.3-3.5x, E 2.3-3.5x, F 1.04-1.22x, G 2.5-3.8x.
- shape: a range larger than the number of rows, most values only once or a few times: **E** (`arrow-011`). Gain over A 2.5-4.6x, B 4.5-8.1x, C 1.80-3.9x, D 1.11-1.51x, F 1.81-3.9x, G 1.07-1.68x.
- Anything else: **G** (`duckdb-001` + `arrow-011`), the best over all measured cases without special needs.

## Notes

- See the path `groups-by-two-small-keys` if rows are grouped by two columns and a value is added up.
