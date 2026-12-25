# Most common value of a column

Problem: Find the most frequent value of a column of whole numbers, the smallest one among equals.

Search words: mode, group by, hash table

## Versions

- **A**: a hash table of the library with a count in the entry of each value
- **B**: a flat hash table that points to counts stored elsewhere
- **C** `clickhouse-064`: a flat hash table with the count in the slot beside the key
- **D** `arrow-011`: a sorted copy, whose runs of equal values are measured
- **E** `arrow-011`: a sorted copy; each value is compared with the one that stands as far behind it as the best run so far is long
- **F** `duckdb-001` + `clickhouse-064`: an array of counts indexed by the value if the range is small, else the flat table
- **G** `duckdb-001` + `arrow-011`: an array of counts if the range is small, else the sorted copy

## Go straight to

- shape: the range of the values is not larger than the number of rows: **F** (`duckdb-001` + `clickhouse-064`). Gain over A 1.85-14x, B 1.93-25x, C 1.42-7.0x, D 4.5-15x, E 3.0-15x, G 0.94-1.12x.
- shape: values far apart, each about 20 times or more: **A**. Gain over B 1.04-1.88x, C 1.05-1.29x, D 2.6-4.1x, E 2.6-4.2x, F 1.11-1.51x, G 2.7-4.3x.
- shape: a range larger than the number of rows, most values only once or a few times: **E** (`arrow-011`). Gain over A 2.0-3.9x, B 3.8-7.0x, C 1.92-3.9x, D 1.10-1.51x, F 1.92-3.8x, G 1.10-1.67x.
- Anything else: **G** (`duckdb-001` + `arrow-011`), the best over all measured cases without special needs. Gain over A 0.23-14x. Slower than A in "2000000 rows, 100 values, far apart" (compiled for plain x86-64).

## Notes

- See the path `groups-by-two-small-keys` if rows are grouped by two columns and a value is added up.
- The table of A was timed with a cheap hash. With a hash that resists chosen keys, which many libraries take by default, C is faster.
