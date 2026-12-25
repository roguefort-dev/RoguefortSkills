# One block against simple guesses

Problem: Compare one 8 x 8 block with simple guesses that are flat, or equal in each column or in each row, by the sum of the transformed differences.

Search words: dc, sad, satd, hadamard, encoder

## Versions

- **A**: each guess is written into a block, and the two blocks are compared
- **B** `svtav1-028`: no block is written: the value or the row of the guess stays in a register, and the difference to it is taken there
- **C** `x264-099` + `faiss-017`: the source is transformed once; for each guess only the few numbers in which its transform is not zero are corrected

## Go straight to

- size: one guess: **B** (`svtav1-028`). Gain over A 1.15-1.34x, C 1.41-1.48x.
- size: three guesses or more: **C** (`x264-099` + `faiss-017`). Gain over A 1.53-3.8x, B 1.21-2.3x.
- Anything else: **C** (`x264-099` + `faiss-017`), the best over all measured cases without special needs. Gain over A 0.77-3.8x. Slower than A in "one source against 1 simple predictions: ns per prediction" (compiled with AVX-512).

## Notes

- See the path `flat-guess-against-a-block` if plain differences without a transform are added up.
- See the path `transformed-difference-of-blocks` if the other block is a real picture and not a simple guess.
- See the path `transformed-differences-of-two-sizes` if one pair of blocks is compared, but in two sizes of the transform.
- Measured with 1, 3 and 16 guesses. All three ways use vector instructions of 16 bytes.
- C needs a transform without rounding, so that the difference of two transforms is the transform of the difference.
