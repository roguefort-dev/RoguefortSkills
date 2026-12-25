# Rows of one year

Problem: Mark the rows of a column of day numbers that lie in a certain year.

Search words: date, extract, range predicate, sargable

## Versions

- **A**: a calendar object is made for each row, and its year is compared
- **B** `ares-096`: the year of each row is worked out with integer divisions by constants, and compared
- **C** `duckdb-047`: the year is turned into its first day and that of the next year, once; each row is compared with both numbers

## Go straight to

- size: any: **C** (`duckdb-047`). Gain over A 214-639x, B 20-27x.

## Notes

- See the path `first-day-of-a-month` if a new date is wanted for each row.
- The end is the first day of the next year, not included.
