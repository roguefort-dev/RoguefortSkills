# Columns with gaps to rows

Problem: Turn many columns with missing values into a list of (column, value) for each row.

Search words: transpose, row format, unpivot, sparse

## Versions

- **A**: for each row all columns are asked
- **B** `velox-092` + `meshopt-078`: the values of each row are counted, the counts give the start of each row; then column by column, each place tested
- **C** `velox-092` + `meshopt-078` + `polars-116`: the same, but only the set bits of the bitmap are visited, a word at a time
- **D** `cmsisdsp-039` + `velox-092` + `meshopt-078` + `polars-116`: the same in blocks of 256 rows: all columns for one block, then the next block

## Go straight to

- hits: few values are there (about 3 in 100): **C** (`velox-092` + `meshopt-078` + `polars-116`). Gain over A 2.6-8.6x, B 5.0-16x, D 0.97-1.16x.
- hits: about half of the values are there: **D** (`cmsisdsp-039` + `velox-092` + `meshopt-078` + `polars-116`). Gain over A 2.8-4.7x, B 3.1-5.0x, C 0.99-1.50x.
- hits: nearly all values are there; size: up to about 100 columns: **A**. Gain over B 1.56-2.4x, C 1.39-2.6x, D 1.34-2.3x.
- hits: nearly all values are there; size: about 1,000 columns: **D** (`cmsisdsp-039` + `velox-092` + `meshopt-078` + `polars-116`). Gain over A 0.85-1.34x, B 1.52-2.3x, C 1.52-2.2x. Slower than A in "1000 columns, 1024 rows, 97% present: ns per cell" (compiled for plain x86-64).
- Anything else: **D** (`cmsisdsp-039` + `velox-092` + `meshopt-078` + `polars-116`), the best over all measured cases without special needs. Gain over A 0.43-8.7x. Slower than A in "100 columns, 16384 rows, 97% present: ns per cell" (compiled with AVX-512).

## Notes

- The bits behind the last row must be 0, or C and D write past the end. If the number of rows is no multiple of 64, the last word that is partly used must be visited too.
- The start of a row must fit into its type: 32 bits hold about four thousand million values in all.
