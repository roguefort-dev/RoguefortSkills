# Parents in a sparse elimination

Problem: Find for each column of a symmetric sparse matrix the first later column that its elimination changes (its parent).

Search words: elimination tree, cholesky, path compression, symbolic

## Versions

- **A**: from each entry the finished parents are followed up to the top
- **B** `eigen-023`: a second list holds shortcuts: each walk sets the columns it passes to point to the current one

## Go straight to

- shape: anything but a chain: **B** (`eigen-023`). Gain over A 3.5-1240x.
- shape: each column is linked only to the next one: **A**. Gain over B 1.26-1.41x.
- Anything else: **B** (`eigen-023`), the best over all measured cases without special needs. Gain over A 0.71-1240x. Slower than A in "parents, chain, 100000 columns" (compiled with AVX-512).

## Notes

- See the path `order-of-a-sparse-elimination` for the factorization itself.
