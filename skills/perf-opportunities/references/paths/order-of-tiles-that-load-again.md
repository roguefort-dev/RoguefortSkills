# Order of tiles that load again

Problem: In a matrix product on a graphics processor each lane loads its rows and columns for itself; choose in which order the workgroups take the tiles of the result.

Search words: gemm, cache blocking, loop interchange, panel

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the number of the workgroup goes down a column of tiles first, so that each group needs other rows of the left matrix than the one before
- **B**: the number goes along a row of tiles first, so that neighbouring groups read the same rows of the left matrix
- **C** `eigen-048`: 4 rows of tiles (512 KB of the left matrix, inner side 1,024) are used for all columns, then the next 4
- **D** `eigen-048`: 16 such rows of tiles, 2 MB
- **E** `eigen-048`: 64 such rows of tiles, 8 MB
- **F** `eigen-048`: 4 rows of tiles with an inner side of 4,096, 2 MB
- **G** `eigen-048`: 16 such rows of tiles, 8 MB
- **H** `eigen-048`: 64 such rows of tiles, 32 MB

## Go straight to

- shape: all sides of about 1,000: **C** (`eigen-048`). Gain over A 1.60x, B 1.92x, D 1.33x.
- shape: a left matrix of 32 MB or more: **B**. Gain over A 2.2-2.3x, C 1.02x, D 1.08x, E 1.42x, F 1.01x, G 1.17x, H 1.77x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.84-2.3x. Slower than A in "1024x1024 by 1024x1024".

## Notes

- See the path `order-of-tiles-that-load-once` if each number is loaded once into shared memory, which was faster in every measured case.
- See the path `matrix-product` for the kernel itself.
- See the path `product-with-a-short-inner-size` if the processor does the work.
