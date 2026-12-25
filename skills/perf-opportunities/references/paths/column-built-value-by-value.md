# Column built value by value

Problem: Build a column of values and a bitmap that says which ones are missing.

Search words: null bitmap, validity bitmap, nullable

## Versions

- **A**: a call for each value: test for room, write the value, write its bit
- **B** `duckdb-061`: the same, but the bitmap is made at the first missing value. Not if every reader needs a bitmap, also when nothing is missing.
- **C**: the values in one step, the flags into a list of bytes first, then bit by bit. Not if the values come one at a time and not as a list.
- **D** `ffmpeg-269`: room is made once; values without a test, flags packed eight at a time. Not if the values come one at a time and not as a list.
- **E** `ffmpeg-269` + `ffmpeg-092`: the same; if nothing is missing, values and bits are written as one copy and one fill. Not if the values come one at a time and not as a list.
- **F** `ffmpeg-269` + `ffmpeg-092` + `duckdb-061`: the same; if nothing is missing, no bitmap at all. Not if every reader needs a bitmap, also when nothing is missing. Not if the values come one at a time and not as a list.

## Go straight to

- hits: nothing is missing; size: up to about 10,000 values: **F** (`ffmpeg-269` + `ffmpeg-092` + `duckdb-061`). Gain over A 8.4-9.3x, B 6.3-7.4x, C 5.1-7.8x, D 2.1-3.0x, E 1.05-1.71x.
  - If every reader needs a bitmap, also when nothing is missing: **E** (`ffmpeg-269` + `ffmpeg-092`). Gain over A 5.3-8.0x, C 3.1-7.3x, D 1.28-2.8x.
    - If the values come one at a time and not as a list: **A**.
- hits: nothing is missing; size: about a million values: **D** (`ffmpeg-269`). Gain over A 2.6-2.7x, B 2.3-2.4x, C 1.73-1.76x, E 1.71-1.82x, F 1.54-1.60x.
  - If the values come one at a time and not as a list: **B** (`duckdb-061`). Gain over A 1.09-1.15x.
    - If every reader needs a bitmap, also when nothing is missing: **A**.
- hits: some or many values are missing: **D** (`ffmpeg-269`). Gain over A 2.7-11x, B 2.4-12x, C 1.70-3.0x, E 0.95-1.08x, F 0.86-1.07x. Slower than F in "100 values, missing: 1%" (compiled for plain x86-64).
  - If the values come one at a time and not as a list: **A**. Gain over B 0.85-1.24x. Slower than B in "10000 values, missing: one late" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `numbers-stored-in-the-smallest-width` if the numbers shall take 1, 2, 4 or 8 bytes each.
- See the path `aggregate-with-missing-values` if the column exists, and its values are added up.
- See the path `smallest-of-a-column-with-missing-values` if the column exists, and its smallest value is wanted.
- See the path `sums-per-group-with-rare-gaps` if the column exists, and a sum for each group is wanted.
- See the path `results-with-few-missing-values` if the values are results of a function over whole columns.
- See the path `rows-put-at-places-with-their-bits` if the values go to scattered places that are given.
- The place of a missing value gets a fixed value (0), so that equal columns have equal bytes.
- Not exactly the same result: within the bitmap: B and F leave it out if nothing is missing.
