# Last of packed differences

Problem: Get the last few values of a packed list that is stored in runs of zeros, bytes and 16-bit numbers.

Search words: rle

## Versions

- **A**: the whole list is decoded into a new array
- **B** `duckdb-078`: the whole list is decoded into an array that is kept
- **C** `harfbuzz-052`: only the heads of the runs are read, runs in front are stepped over by their length in bytes, and values are decoded from the first needed one on

## Go straight to

- size: about 50 values: **C** (`harfbuzz-052`). Gain over A 2.4-3.6x, B 1.62-2.1x.
- size: thousands of values: **C** (`harfbuzz-052`). Gain over A 3.1-9.5x, B 2.6-7.3x.
- Anything else: **C** (`harfbuzz-052`), the best over all measured cases without special needs. Gain over A 2.4-9.5x.

## Notes

- See the path `packed-differences-added-to-values` if all differences are needed.
- Test that each run ends inside the data before it is stepped over.
