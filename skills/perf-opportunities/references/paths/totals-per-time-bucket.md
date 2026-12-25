# Totals per time bucket

Problem: Add up a value for each time bucket, such as a minute or a month, over rows with a time stamp.

Search words: group by, run, date_trunc, time series, sorted

## Versions

- **A**: the bucket is computed for each row and looked up in a hash table
- **B** `duckdb-094`: the bucket is computed for each row, but looked up only if it is not the one of the row before
- **C** `questdb-042`: start and end of the last bucket are kept: a time between them needs no computation, only the look-up
- **D** `questdb-042` + `duckdb-094`: the same, and the place in the table is kept with them, so that the look-up is left out too
- **E** `questdb-010` + `duckdb-046`: no table: one running sum; the bucket of each row is computed and compared with the present one. Not if the times do not rise from row to row.
- **F** `questdb-010` + `questdb-042`: no table: one running sum; each time is compared with the end of the present bucket. Not if the times do not rise from row to row.

## Go straight to

- order: rising: **F** (`questdb-010` + `questdb-042`). Gain over A 1.98-52x, B 1.84-45x, C 1.59-6.0x, D 1.33-3.9x, E 1.59-33x.
  - If the times do not rise from row to row: **D** (`questdb-042` + `duckdb-094`). Gain over A 1.13-18x, B 1.03-16x, C 1.02-2.3x.
- order: nearly rising, about one row in 20 comes a little too late: **D** (`questdb-042` + `duckdb-094`). Gain over A 1.03-2.2x, B 1.30-2.1x, C 1.14-1.33x.
- order: any (measured with random times): **A**. Gain over B 1.00-1.04x, C 1.02-1.13x, D 1.14-1.59x.
- Anything else: **D** (`questdb-042` + `duckdb-094`), the best over all measured cases without special needs. Gain over A 0.63-18x. Slower than A in "50000 rows, minutes, 10 in each, random" (compiled with AVX-512).

## Notes

- See the path `time-cut-to-a-unit` if only the rounded time is needed and nothing is added up.
- With rows in any order all versions of a table come close to each other. A month costs more to compute than a minute, and that is most of the time then.
- E and F are wrong as soon as one row comes late. E writes its bucket out twice, and the two parts can be added afterwards. F adds the late row to the bucket it is in, and nothing shows the mistake. Test the order first.
- The width of the bucket was a variable. A constant width makes the division cheaper, but not the calendar.
