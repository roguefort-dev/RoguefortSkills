# Sort with a sorted first column

Problem: Sort rows by day and time; the rows already arrive in the order of their days.

Search words: partial sort, run, streaming, prefix sort

## Versions

- **A**: the library sort compares day, then time
- **B**: the stable sort of the library, which finds stretches in order, with the same comparison
- **C** `postgresql-079`: day and time are read as one 64-bit number, and the sort compares these
- **D** `duckdb-046` + `sqlite-019`: the end of each day is found row by row, and each day is sorted alone by time
- **E** `duckdb-046` + `sqlite-019`: the same; the end of a day is found with doubled steps and a binary search

## Go straight to

- shape: exactly one row for each day, so that all rows are in order already: **A**. Gain over B 1.00x, C 0.95-0.97x, D 1.11-1.15x, E 3.5-4.6x.
- shape: about 2 rows for each day or more: **D** (`duckdb-046` + `sqlite-019`). Gain over A 1.18-5.0x, B 1.39-5.7x, C 1.06-4.6x, E 0.95-1.27x.
- Anything else: **D** (`duckdb-046` + `sqlite-019`), the best over all measured cases without special needs. Gain over A 0.87-5.0x. Slower than A in "all: 16384 rows, exactly 1 for each day" (compiled for plain x86-64).

## Notes

- See the path `first-rows-when-the-first-column-is-sorted` if only the first rows of the result are wanted.
- D and E give a wrong order if a day comes back after another one. Test that the days rise if nothing guarantees it.
- No time occurred twice within a day here. Only B keeps the order of rows that are equal.
- Not exactly the same result: within the order of rows with the same day and time, which only B keeps.
