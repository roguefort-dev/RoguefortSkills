# Date of a day number

Problem: Turn a column of day numbers (days since 1970-01-01) into year, month and day.

Search words: calendar, civil, gregorian, timestamp

## Versions

- **A**: a loop over the years and then over the months, for each row
- **B** `ares-096`: a closed formula: eras of 400 years, the year begins in March, several divisions by constants
- **C** `velox-094`: the same calendar, but the divisions became multiplications and shifts, in a loop without a branch over blocks of 8 rows
- **D** `duckdb-100`: a table with the finished date of every day of 200 years; the formula for days outside of it. Takes more memory.
- **E** `duckdb-094` + `ares-096`: the day is compared with the row before and its date used again, else the formula
- **F** `duckdb-094` + `velox-094`: the same comparison, else the multiplications

## Go straight to

- order: the same day many times in a row: **F** (`duckdb-094` + `velox-094`). Gain over A 71-87x, B 3.9-11x, C 2.3-4.5x, D 1.61-1.80x, E 1.04-1.17x.
- order: days change from row to row; shape: all days inside the years of the table: **D** (`duckdb-100`). Gain over A 51-76x, B 2.0-7.0x, C 1.17-2.8x, E 10-12x, F 5.5-7.3x.
  - If memory is tight: **C** (`velox-094`). Gain over A 18-62x, B 1.69-2.5x, E 3.7-9.6x, F 2.3-5.7x.
- order: days change from row to row; shape: many days outside of the 200 years: **C** (`velox-094`). Gain over A 80-164x, B 1.70-2.5x, D 4.0-9.0x, E 4.3-9.4x, F 2.3-4.6x.
- Anything else: **C** (`velox-094`), the best over all measured cases without special needs. Gain over A 16-164x.

## Notes

- See the path `day-number-of-a-date` if dates are turned into day numbers.
- See the path `first-day-of-a-month` if only the first day of the month is wanted.
- The multiplications (C and F) count in unsigned 32-bit numbers: right from March of the year 0 to about the year 2.9 million. Test the smallest and the largest day of the column first, or take the formula if others can come.
- The table takes about 300 KB; build it once.
