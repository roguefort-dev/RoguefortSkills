# Page with levels and codes

Problem: Decode a page of a column: a flag for each row says whether there is a value, and codes for the values are looked up in a dictionary; flags and codes are stored as runs and packed groups.

Search words: parquet, rle, dictionary encoding, definition level

## Versions

- **A**: one row after the other: the next flag, then the next code, a test and a look-up
- **B** `ffmpeg-092`: whole runs are decoded into lists of flags and codes first, then a loop over the rows
- **C** `ffmpeg-092` + `arrow-100`: the same, and the largest code is tested once for a group, not each code
- **D** `arrow-100` + `arrow-169` + `croaring-051`: flags go straight into the bitmap, and the values are spread by copying runs of ones
- **E** `arrow-100` + `arrow-169` + `polars-116`: flags straight into the bitmap, values spread word by word, full and empty words as a whole
- **F** `arrow-100` + `arrow-169` + `polars-116` + `duckdb-074`: the same, and a run of codes becomes a run of values without a list of codes
- **G** `arrow-100` + `arrow-169` + `polars-116` + `duckdb-074` + `mesen2-099`: the same, and the values are decoded into the end of the output and spread from there

## Go straight to

- order: codes in runs; hits: half of the rows or more have a value:
  - Compiled for plain x86-64: **G** (`arrow-100` + `arrow-169` + `polars-116` + `duckdb-074` + `mesen2-099`). Gain over A 2.2-9.8x, B 1.40-5.2x, C 1.64-6.6x, D 1.05-2.7x, E 1.07-2.9x, F 0.98-1.41x.
  - Compiled with AVX-512 allowed: **F** (`arrow-100` + `arrow-169` + `polars-116` + `duckdb-074`). Gain over A 2.2-7.2x, B 1.53-4.1x, C 1.57-4.9x, D 1.07-2.1x, E 1.06-2.1x, G 0.81-1.06x. Slower than G in "1024 rows, missing: none, 1000 words, codes in runs" (compiled with AVX-512).
- order: codes at random; hits: half of the values are missing: **E** (`arrow-100` + `arrow-169` + `polars-116`). Gain over A 1.93-2.2x, B 1.25-1.44x, C 1.47-1.57x, D 1.21-1.30x, F 0.99-1.02x, G 0.98-1.05x.
- order: codes at random; hits: nearly all rows have a value, or the gaps come in runs: **D** (`arrow-100` + `arrow-169` + `croaring-051`). Gain over A 1.83-4.1x, B 1.13-2.2x, C 1.41-2.9x, E 0.87-1.29x, F 0.86-1.41x, G 0.73-1.47x. Slower than E in "262144 rows, missing: none, 1000 words, codes at random" (compiled with AVX-512), F in "262144 rows, missing: none, 60000 words, codes at random" (compiled for plain x86-64), G in "262144 rows, missing: none, 60000 words, codes at random" (compiled for plain x86-64).
- hits: 99% of the values are missing: **D** (`arrow-100` + `arrow-169` + `croaring-051`). Gain over A 3.7-8.1x, B 2.5-4.1x, C 2.6-7.2x, E 1.50-2.3x, F 1.38-2.1x, G 1.47-2.2x.
- Anything else: **D** (`arrow-100` + `arrow-169` + `croaring-051`), the best over all measured cases without special needs. Gain over A 1.59-8.1x.

## Notes

- See the path `present-values-appended-to-an-output` if the values are only packed together.
- See the path `flags-stored-as-runs-to-a-bitmap` if only the flags are decoded.
- See the path `presence-runs-of-a-column` if the flags are written, not read.
- In a file from outside, test first that there are as many codes as rows with a value: D to G spread the values without a test.
