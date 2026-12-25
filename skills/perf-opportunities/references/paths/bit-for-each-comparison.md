# Bit for each comparison

Problem: Compare two columns, write one bit for each row and count the rows that fail.

Search words: movemask, popcount, selection

## Versions

- **A**: a branch for each row that sets or clears the bit and counts
- **B** `arrow-001`: the same branch, but the ones are counted in the finished bitmap
- **C** `duckdb-095`: the bit is merged into the output byte without a branch, one row at a time
- **D** `duckdb-095`: the result of the comparison is shifted into a word of 64 rows, counted in the same loop
- **E** `arrow-098`: eight results in eight bytes, then packed into one byte with shifts; counted in the loop
- **F** `arrow-098` + `arrow-001`: the same, the ones counted in the finished bitmap
- **G** `meshopt-050` + `arrow-098` + `arrow-001`: eight results packed with one multiplication, counted at the end
- **H** `arrow-098` + `arrow-001`: 64 results in 64 bytes, then packed eight at a time with shifts, counted at the end
- **I** `meshopt-050` + `arrow-098` + `arrow-001`: 64 results in 64 bytes, packed eight at a time with one multiplication, counted at the end

## Go straight to

- size: any:
  - Compiled for plain x86-64: **F** (`arrow-098` + `arrow-001`). Gain over A 3.1-60x, B 3.2-61x, C 7.2-38x, D 1.34-15x, E 1.28-11x, G 1.01-3.4x, H 1.44-3.8x, I 1.13-2.1x.
  - Compiled with AVX-512 allowed: **I** (`meshopt-050` + `arrow-098` + `arrow-001`). Gain over A 2.8-180x, B 2.7-181x, C 6.6-121x, D 0.91-14x, E 2.2-35x, F 1.47-30x, G 3.2-31x, H 0.83-3.3x. Slower than H in "doubles, 4194304 rows, random" (compiled with AVX-512).

## Notes

- The loops have a fixed length of 8 or 64, so the compiler turns them into vectors.
