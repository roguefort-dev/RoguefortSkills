# Day number of a date

Problem: Turn dates (year, month, day) into days since 1970-01-01.

Search words: calendar, civil, gregorian, epoch, timestamp

## Versions

- **A**: whole years with a formula, then a loop over the months before
- **B**: whole years with a formula, the days before the month from a table with 12 places, the leap day added
- **C** `ares-096`: the year begins in March: one formula for years and months, with divisions
- **D** `velox-094`: the same formula with the year moved up into the positive range, so that the divisions become multiplications and shifts
- **E** `duckdb-100`: a table with the first day of each month from 1970 to 2050; the formula for other years
- **F** `duckdb-094` + `ares-096`: the month of the last date and its first day are kept, else the formula

## Go straight to

- size: one date at a time: **D** (`velox-094`). Gain over A 1.39-1.64x, B 1.24-1.53x, C 1.13-1.50x, E 0.83-1.39x, F 1.15-1.48x. Slower than E in "1 dates, random, 1970 to 2050" (compiled for plain x86-64).
- size: thousands of dates or more; order: any; shape: all dates inside the years of the table:
  - Compiled for plain x86-64: **E** (`duckdb-100`). Gain over A 13x, B 8.2x, C 5.8x, D 1.62x, F 5.5-5.6x.
  - Compiled with AVX-512 allowed: **D** (`velox-094`). Gain over A 27-30x, B 16-18x, C 1.99-2.1x, E 2.2-2.3x, F 14x.
- size: thousands of dates or more; order: any; shape: many years outside of the table: **D** (`velox-094`). Gain over A 8.0-29x, B 5.1-18x, C 1.95-3.6x, E 3.4-13x, F 3.4-14x.
- size: thousands of dates or more; order: dates rise slowly, many in one month:
  - Compiled for plain x86-64: **F** (`duckdb-094` + `ares-096`). Gain over A 6.7-7.4x, B 6.1x, C 6.0-6.2x, D 1.36-1.67x, E 1.21-4.6x.
  - Compiled with AVX-512 allowed: **D** (`velox-094`). Gain over A 13-14x, B 13x, C 1.96-2.1x, E 2.3-9.7x, F 1.97-2.2x.
- Anything else: **D** (`velox-094`), the best over all measured cases without special needs. Gain over A 1.39-30x.

## Notes

- See the path `date-of-a-day-number` if day numbers are turned into dates.
- See the path `first-day-of-a-month` if only the first day of the month is wanted.
- The dates must be valid: no version tests month or day.
- D is right from March of the year -8,000 to about the year 2.9 million. For earlier years move the year up by more eras of 400 years.
