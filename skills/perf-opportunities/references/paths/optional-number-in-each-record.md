# Optional number in each record

Problem: Each record may name another one by its number, or none; follow the numbers, and fill in and drop such records.

Search words: sentinel, foreign key

## Versions

- **A**: the number lies in a block of its own, behind a pointer that may be null
- **B**: the number and a flag (an optional value of the language)
- **C** `esbuild-038`: the number is stored inverted, so that zero means "none". Not if every 32-bit number may occur.
- **D** `esbuild-038`: the largest number means "none". Not if every 32-bit number may occur.
- **E** `duckdb-061`: the number stands in the record without a mark, and a separate list of bits tells which ones are there; it is made only when the first one is missing, and only set bits are visited

## Go straight to

- use: all records are gone through and their numbers followed: **E** (`duckdb-061`). Gain over A 1.42-9.6x, B 1.14-8.6x, C 1.07-9.0x, D 1.01-8.4x.
- use: records are made empty, filled and freed: **C** (`esbuild-038`). Gain over A 3.7-60x, B 0.99-2.7x, D 0.92-1.44x, E 1.01-1.70x.
  - If every 32-bit number may occur: **E** (`duckdb-061`). Gain over A 3.1-42x, B 0.79-1.89x. Slower than B in "1000 records, none missing: make them empty, fill, free" (compiled for plain x86-64).
- Anything else: **E** (`duckdb-061`), the best over all measured cases without special needs. Gain over A 1.42-42x.

## Notes

- See the path `numbers-with-a-mark-for-missing` if the missing ones are marked by a special value and copied.
- See the path `two-columns-with-missing-values` if two such lists are joined.
- With C cleared memory is already right: all numbers are missing.
- E was timed for a walk over all records. For single records asked at random its two reads were not timed.
- With a test for each record (B to D) a walk took longest when half of the numbers were missing at random; E did not.
- With 95 of 100 numbers missing the order of A to D says little: the loops of A and of C have the same instructions in both builds, and yet their times differed by as much between the builds as the versions did among each other. The lead of E was the same in both.
