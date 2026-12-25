# Interleave many columns

Problem: Interleave 16 or more columns of a matrix into one buffer, row after row.

Search words: packing, gemm, tile, blocking

## Versions

- **A**: for each row, one item from every column
- **B**: one column after the other, each written with a step into the output
- **C** `openblas-056`: four columns for each pass over the output
- **D** `openblas-056`: four columns for each pass, in strips of 64 rows
- **E** `openblas-056`: eight columns for each pass, in strips of 64 rows
- **F** `cmsisdsp-039`: tiles of 4 x 4 items turned in registers, all columns before the next four rows
- **G** `cmsisdsp-039` + `openblas-056`: the same tiles, but four columns down a strip of 64 rows before the next four

## Go straight to

- shape: columns a large power of two of bytes apart (4 KB or more); size: up to about 1,000 rows: **G** (`cmsisdsp-039` + `openblas-056`). Gain over A 14-41x, B 5.0-5.9x, C 2.3-2.9x, D 2.3-2.9x, E 2.4-4.9x, F 1.79-8.9x.
- shape: columns a large power of two of bytes apart (4 KB or more); size: tens of thousands of rows: **G** (`cmsisdsp-039` + `openblas-056`). Gain over A 7.0-9.3x, B 1.91-3.8x, C 0.94-1.55x, D 1.39-1.69x, E 1.47-2.6x, F 1.21-1.54x.
- shape: columns close together, or with any other distance: **F** (`cmsisdsp-039`). Gain over A 1.25-7.3x, B 2.2-7.1x, C 1.02-3.4x, D 1.45-3.4x, E 1.58-5.2x, G 0.93-1.39x.
- Anything else: **G** (`cmsisdsp-039` + `openblas-056`), the best over all measured cases without special needs. Gain over A 1.06-41x.

## Notes

- See the path `lower-triangle-times-matrix` if one factor is a triangle, and the product itself is slow.
- See the path `multiply-large-matrices` if the whole product is to be made faster, not only the packing.
- If you choose the distance of the columns, add one cache line to a power of two (`dav1d-058`); that saves more than most steps on this page.
- F and G need code of their own for the last rows. C to G need it for a number of columns that is no multiple of four (eight in E).
