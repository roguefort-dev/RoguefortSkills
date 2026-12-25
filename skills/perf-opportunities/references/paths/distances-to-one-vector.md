# Distances to one vector

Problem: Compute the cosine distances of one vector to all rows of a table.

Search words: cosine similarity, norm, dot product, embedding, knn

## Versions

- **A**: for each row one loop with three sums: the product, the squares of the query and the squares of the row
- **B**: the squares of the query are summed once, before the rows
- **C**: the same, the sums of a row are split over 16 lanes
- **D** `x264-065`: four rows in one loop, one lane for each row
- **E** `x264-065`: four rows in one loop, a register of 8 lanes for each row
- **F** `faiss-016`: the sum of squares of each row is stored; only the product is computed, in 16 lanes. Not if rows change between two searches.
- **G** `faiss-016` + `x264-065`: stored sums, and four rows in one loop with a register for each. Not if rows change between two searches.

## Go straight to

- size: rows of about 4 numbers:
  - Compiled for plain x86-64: **D** (`x264-065`). Gain over A 1.57-1.58x, B 1.23-1.25x, C 2.3-2.4x, E 1.82-1.84x, F 0.99-1.00x, G 1.21-1.24x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 1.34-1.35x, C 3.0x, D 1.39-1.53x, E 2.1x, F 1.64-1.66x, G 1.21-1.23x.
- size: rows of 32 numbers or more; use: the table fits in the cache: **G** (`faiss-016` + `x264-065`). Gain over A 6.7-22x, B 6.0-22x, C 1.65-2.6x, D 2.6-16x, E 1.35-1.98x, F 1.25-1.49x.
  - If rows change between two searches: **E** (`x264-065`). Gain over A 3.4-16x, B 3.1-16x, C 0.98-1.45x, D 1.33-11x.
- size: rows of about 32 numbers; use: the table is much larger than the cache:
  - Compiled for plain x86-64: **G** (`faiss-016` + `x264-065`). Gain over A 6.5x, B 5.9x, C 2.2x, D 2.6x, E 1.91x, F 1.28x.
    - If rows change between two searches: **E** (`x264-065`). Gain over A 3.4x, B 3.1x, C 1.14x, D 1.35x.
  - Compiled with AVX-512 allowed: **F** (`faiss-016`). Gain over A 5.1x, B 4.4x, C 1.78x, D 4.6x, E 1.32x, G 1.23x.
    - If rows change between two searches: **E** (`x264-065`). Gain over A 3.9x, B 3.3x, C 1.34x, D 3.5x.
- size: rows of 128 numbers or more; use: the table is much larger than the cache: **F** (`faiss-016`). Gain over A 6.1-9.6x, B 5.7-9.4x, C 1.00-1.47x, D 3.3-21x, E 1.94-3.9x, G 1.72-3.2x.
  - If rows change between two searches: **C**. Gain over A 4.2-8.8x, B 3.9-8.6x, D 2.5-15x, E 1.78-2.7x.
- Anything else: **E** (`x264-065`), the best over all measured cases without special needs. Gain over A 0.66-16x. Slower than A in "4 dimensions, 1024 rows (16 KB)" (compiled with AVX-512).

## Notes

- See the path `distances-to-listed-rows` if only some rows, given by a list, are compared.
- A row or a query of zeros gives a division of zero by zero in every version.
- F and G need 4 bytes more for each row, written together with the row.
- From memory, D, E and G lose at 128 numbers or more in a row: the processor fetches one long run of addresses ahead much better than four short ones. Prefetch instructions hardly helped.
- Not exactly the same result: within rounding.
