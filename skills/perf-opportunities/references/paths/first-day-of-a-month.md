# First day of a month

Problem: Replace each day number of a column by that of the first day of its month.

Search words: date_trunc, truncate, calendar, timestamp

## Versions

- **A**: a calendar object is made for each row, its day is set to 1, and it is turned back into a number
- **B** `ares-096`: integer divisions by constants, with years that begin in March
- **C** `duckdb-094`: if the day lies in the month of the row before, that result is used again; else the object
- **D** `duckdb-094` + `ares-096`: the same, but else the integer divisions
- **E** `duckdb-100` + `ares-096`: a table with one entry for each day of 200 years; the divisions for days outside

## Go straight to

- order: days of a few decades in no order: **E** (`duckdb-100` + `ares-096`). Gain over A 57-58x, B 1.71-6.3x, C 58-60x, D 18-19x.
- order: sorted days, about 20 rows for each: **E** (`duckdb-100` + `ares-096`). Gain over A 46-48x, B 1.81-6.9x, C 5.3-5.6x, D 1.95-2.2x.
- shape: most days lie outside the 200 years of the table: **B** (`ares-096`). Gain over A 8.9-34x, C 9.5-34x, D 3.0-11x, E 1.73-5.9x.
- Anything else: **E** (`duckdb-100` + `ares-096`), the best over all measured cases without special needs. Gain over A 5.2-58x.

## Notes

- See the path `rows-of-one-year` if the rows of one year are wanted.
- See the path `date-of-a-day-number` if year, month and day are wanted.
- See the path `day-number-of-a-date` if dates must become day numbers.
- The table takes about 300 KB and must be made first.
- C and D use the result again for the first 28 days of a month only.
- Years before 0 need divisions that round down, not toward zero.
- Close to the ends of the 32-bit numbers B overflows, and A refuses such days.
