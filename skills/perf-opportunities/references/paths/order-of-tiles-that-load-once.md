# Order of tiles that load once

Problem: A matrix product on a graphics processor loads each tile once into shared memory; choose in which order the workgroups take the tiles of the result.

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

- shape: a left matrix of up to a few thousand rows: **A**. Gain over B 0.92-1.00x, C 0.99x, D 1.00x, F 0.92x, G 0.92x, H 0.92x.
- shape: a left matrix of tens of thousands of rows: **B**. Gain over A 1.86x, C 1.00x, D 1.00x, E 1.04x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-1.86x.

## Notes

- See the path `order-of-tiles-that-load-again` if each lane loads its rows and columns for itself.
- See the path `matrix-product` for the kernel itself.
- See the path `product-with-a-short-inner-size` if the processor does the work.
