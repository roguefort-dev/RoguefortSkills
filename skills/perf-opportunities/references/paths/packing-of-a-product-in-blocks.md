# Packing of a product in blocks

Problem: Multiply matrices in cache blocks, when the whole right matrix fits into one packed block.

Search words: gemm, panel, blas, inner block

## Versions

- **A**: the right matrix is packed again for each block of rows of the left one
- **B** `eigen-032`: it is packed in front of the loop over the blocks of rows, once

## Go straight to

- size: blocks of about 100 rows: **A**. Gain over B 0.93-1.00x.
- size: blocks of 12 to 24 rows: **B** (`eigen-032`). Gain over A 1.08-1.65x.
- Anything else: **B** (`eigen-032`), the best over all measured cases without special needs. Gain over A 1.00-1.65x.

## Notes

- See the path `wide-matrix-packed-in-slices` if the question is how much is packed before it is used.
- See the path `product-with-a-short-inner-size` if the inner size is only a few numbers.
- Test the number of inner blocks in front of the loops: with more than one, the buffer changes and must be packed again.
