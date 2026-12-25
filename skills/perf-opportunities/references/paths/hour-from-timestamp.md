# Hour from timestamp

Problem: Work out hour and minute of the local time from seconds since 1970, for a column of rows and one time zone.

Search words: calendar

## Versions

- **A**: a table with the start of each local day and the change of the clock inside it; one lookup for each row
- **B** `duckdb-094`: the same, but the day of the last row is kept and tested first
- **C** `duckdb-094`: the span with a constant offset is kept from the last row and tested first; then plain arithmetic
- **D**: the list of clock changes is searched by halves for each row
- **E** `clickhouse-049`: a mark on the zone says that its offset never changed: then plain arithmetic in 64 bits, else the table
- **F** `clickhouse-049`: the same in 32 bits, if the largest row leaves room for the offset

## Go straight to

- shape: the offset of the zone never changes: **F** (`clickhouse-049`). Gain over A 4.2-19x, B 2.7-31x, C 3.6-15x, D 5.1-20x, E 2.6-3.7x.
- shape: a zone with summer time; order: neighbours fall on the same day: **B** (`duckdb-094`). Gain over A 1.30-1.68x, C 1.12-1.42x, D 4.2-5.3x, E 1.30-1.68x, F 1.30-1.68x.
- shape: a zone with summer time; order: neighbours fall on different days: **A**. Gain over B 1.22-1.64x, C 0.99-3.5x, D 2.8-3.1x, E 1.00-1.01x, F 1.00x.
- Anything else: **F** (`clickhouse-049`), the best over all measured cases without special needs. Gain over A 1.00-19x.

## Notes

- See the path `minute-from-timestamp` if only the minute is wanted.
- The mark must be true for all times that can come, not only since the last change of the rule.
- The table covers a fixed span of years. Times before and after it need another way.
- Local times before 1970 need a remainder that is never negative.
