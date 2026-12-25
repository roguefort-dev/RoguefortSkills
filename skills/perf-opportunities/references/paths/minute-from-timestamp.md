# Minute from timestamp

Problem: Work out only the minute of the local time from seconds since 1970, for a column of rows and one time zone.

Search words: modulo, calendar

## Versions

- **A**: a table with the start of each local day and the change of the clock inside it; one lookup for each row
- **B** `duckdb-094`: the same, but the day of the last row is kept and tested first
- **C** `clickhouse-049`: a mark on the zone says that its offset only ever changed by whole hours: then the first offset is good for all rows, else the table

## Go straight to

- size: any: **C** (`clickhouse-049`). Gain over A 4.2-11x, B 2.0-19x.

## Notes

- See the path `hour-from-timestamp` if the hour is wanted too.
- A few zones had changes of half an hour or of some seconds, most of them long ago. The mark has to be worked out from the whole list of changes.
- The table covers a fixed span of years. Local times before 1970 need a remainder that is never negative.
