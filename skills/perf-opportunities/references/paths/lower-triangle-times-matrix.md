# Lower triangle times matrix

Problem: Add the product of a lower triangular matrix and a rectangular one to a third matrix.

Search words: gemm, blocking, tile

## Versions

- **A**: for each row a loop of another length over its nonzero steps
- **B**: the small triangles on the diagonal row by row, the rectangles below them with a kernel for tiles
- **C**: the same, but the triangles, 12 wide, go through the kernel one row at a time
- **D**: the same with triangles 48 wide
- **E** `eigen-076`: each triangle, 12 wide, is copied into a buffer with zeros in the other half and goes through the kernel for tiles
- **F** `eigen-076`: the same with triangles 48 wide
- **G**: tiles of rows over all steps, zeros included
- **H** `openblas-004`: tiles of rows that leave out the steps known to be zero for the whole tile

## Go straight to

- size: up to about 60 rows: **C**. Gain over A 0.83-2.7x, B 0.81-2.8x, D 0.94-1.17x, E 1.06-2.7x, F 1.35-11x, G 1.26-2.9x, H 0.92-2.9x. Slower than A in "4 rows, 8 columns" (compiled for plain x86-64), B in "4 rows, 8 columns" (compiled for plain x86-64).
- size: 300 rows or more: **H** (`openblas-004`). Gain over A 1.35-4.4x, B 1.07-1.52x, C 1.07-1.51x, D 1.04-1.39x, E 1.06-1.62x, F 1.01-1.25x, G 1.79-2.0x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.81-4.2x. Slower than A in "4 rows, 8 columns" (compiled for plain x86-64).

## Notes

- See the path `interleave-many-columns` if columns are packed into one buffer, and nothing is multiplied yet.
- See the path `product-with-a-short-inner-size` if no factor is a triangle, and the inner size is short.
- Not exactly the same result: within rounding: the products are added in another order.
