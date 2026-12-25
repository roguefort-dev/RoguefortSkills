# Dates in a given pattern

Problem: Read a column of dates in one pattern that is given at run time, such as yyyy-MM-dd HH:mm:ss.

Search words: strptime, format string, timestamp, compile

## Versions

- **A**: the pattern is walked again for each value
- **B** `ppsspp-008`: the pattern becomes a list of steps (field, place, length) once, and each value runs the steps
- **C**: a loop written for this one pattern, chosen once for the column; other patterns take the steps
- **D** `ppsspp-008` + `simdjson-089`: the places of the digits are found once; the digits are gathered in two 64-bit words and tested and joined eight at once
- **E** `polars-038`: a small table of texts already read, in front of the walk over the pattern
- **F** `polars-038` + `ppsspp-008`: the same table in front of the steps
- **G** `duckdb-094` + `ppsspp-008`: only the last text is kept, in front of the steps

## Go straight to

- order: the same text many times in a row: **G** (`duckdb-094` + `ppsspp-008`). Gain over A 4.1-5.3x, B 3.4-4.1x, C 1.59-2.2x, D 2.7-3.3x, E 2.7-3.2x, F 2.7-3.2x.
- order: texts change from row to row: **C**. Gain over A 1.88-4.2x, B 1.56-2.9x, D 1.41-1.98x, E 2.3-4.4x, F 2.2-3.3x, G 1.74-3.9x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 1.88-4.2x.

## Notes

- See the path `date-of-a-request-header` if the layout is fixed and single dates arrive.
- The gathered digits (D) are right only for a pattern with four digits for the year, two for each other field, no field twice, and up to 31 characters. Send other patterns to the steps.
- C needs a loop for each common pattern.
