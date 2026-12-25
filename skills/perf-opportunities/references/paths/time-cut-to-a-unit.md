# Time cut to a unit

Problem: Round a column of UTC time stamps in whole seconds down to the minute, the hour or the day.

Search words: date_trunc, multiply-high, floor, reciprocal, modulo

## Versions

- **A**: every time stamp is split into year, month, day, hour and minute, and these are joined again
- **B** `duckdb-022`: the remainder of a division by the unit is taken off; the unit is a variable in the loop
- **C** `duckdb-022` + `duckdb-109`: the same, but each unit has a loop of its own, in which it is a constant
- **D** `questdb-042` + `duckdb-022`: the start of the last unit is kept; only a time outside of it is divided
- **E** `duckdb-094` + `duckdb-022`: the last time stamp and its result are kept; only another time stamp is divided
- **F**: four time stamps at a time are multiplied as doubles by the reciprocal of the unit and rounded down; a quotient that is off by one is corrected. Needs AVX2. Not if a time stamp can be 2^51 or more away from 0.

## Go straight to

- order: rising by a second or two from row to row, or the same second many times: **F**. Gain over A 12-43x, B 4.4-4.5x, C 1.06-3.4x, D 0.96-1.80x, E 0.85-7.4x. Slower than E in "same second again and again, to the day: ns per time stamp" (compiled with AVX-512).
  - On a processor without AVX2: **D** (`questdb-042` + `duckdb-022`). Gain over A 23-28x, B 2.5-3.0x, C 1.85-2.2x, E 1.22-4.8x.
- order: any: **F**. Gain over A 12-43x, B 7.9-8.8x, C 1.06-3.4x, D 9.2-9.8x, E 8.3-9.4x.
  - On a processor without AVX2: **C** (`duckdb-022` + `duckdb-109`). Gain over A 12-15x, B 2.6-3.1x, D 2.8-3.4x, E 2.7-3.3x.
- Anything else: **C** (`duckdb-022` + `duckdb-109`), the best over all measured cases without special needs. Gain over A 10-15x.

## Notes

- See the path `totals-per-time-bucket` if a value is added up for each minute, hour or day.
- See the path `slot-of-a-size-known-late` if the size can be any number, and it may be a power of two.
- All of this needs units of fixed length, counted from the start of 1970 in UTC. For months, years or local time with a change of clocks keep both ends of the last unit and compute them by the calendar.
- Times before 1970 were measured too: the remainder of a negative number must be corrected, or the time is rounded up.
- D and E divide in nearly every row if the times come in any order.
- Counted in microseconds since 1970 a time reaches 2^51 in the year 2041; in nanoseconds it did so within the first month.
