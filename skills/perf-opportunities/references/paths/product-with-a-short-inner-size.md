# Product with a short inner size

Problem: Multiply matrices whose inner size is short, so that a packed panel fills only a corner of the first cache.

Search words: blocking, tile, gemm, cache blocking

## Versions

- **A**: the few rows of one tile walk over all panels, then the next few rows
- **B** `eigen-048`: as many rows as the first cache can hold stay on a panel before the next one
- **C** `eigen-048`: half as many rows
- **D** `eigen-048`: as many as fit, but at most 24 rows

## Go straight to

- shape: inner size of about 4: **D** (`eigen-048`). Gain over A 1.00-1.18x, B 1.01-1.12x, C 1.00-1.14x.
- shape: inner size of 16 or more: **A**. Gain over B 0.94-1.00x, C 0.95-1.00x, D 0.93-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `packing-of-a-product-in-blocks` if the same matrix is packed again and again.
- See the path `lower-triangle-times-matrix` if one factor is a triangle with zeros above it.
- With thousands of columns the many rows cost more than they save: keep the limit.
